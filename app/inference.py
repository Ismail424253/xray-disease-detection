"""Inference core shared by the Streamlit application and its acceptance test.

Every step mirrors the notebooks that produced the tested model:

* ``to_uint8``: copied unchanged from notebook 03 (DICOM decoding, MONOCHROME1
  inversion, scaling to 8 bits).
* Resizing to 512 x 512 with ``cv2.INTER_AREA``: notebook 03.
* Resizing 512 -> 384 with ``cv2.INTER_AREA``, division by 255, three channels and
  ImageNet normalisation: notebooks 05 and 09.
* ``PneumoniaNet`` and Grad-CAM: notebook 09.

Do not change any of these steps without re-running the acceptance test
(``scripts/acceptance_test.py``); the application must reproduce the probabilities
of notebook 09.
"""

from __future__ import annotations

import hashlib
import io
from dataclasses import dataclass
from pathlib import Path

import cv2
import numpy as np
import pydicom
import torch
import torch.nn as nn
import torch.nn.functional as F
import torchvision
from PIL import Image, ImageOps, UnidentifiedImageError

STORE_SIZE = 512          # notebook 03
INPUT_SIZE = 384          # notebook 05, selected model
THRESHOLD = 0.2344        # Youden threshold on validation (notebooks 07-09)
MODEL_SHA256 = "a0b30db880e711b962cd076c5637742ca7c9c977ee98f6f9b391b69ca6950753"  # notebook 09
MODEL_FILE = Path(__file__).resolve().parents[1] / "models" / "densenet121_imagenet_384_best.pt"

IMAGENET_MEAN = torch.tensor([0.485, 0.456, 0.406]).view(1, 3, 1, 1)
IMAGENET_STD = torch.tensor([0.229, 0.224, 0.225]).view(1, 3, 1, 1)

DICOM_SUFFIXES = {".dcm", ".dicom"}
RASTER_SUFFIXES = {".png", ".jpg", ".jpeg"}


class InputError(ValueError):
    """Raised for files the application cannot analyse; the message is shown to the user."""


# ---------------------------------------------------------------------------
# Reading files
# ---------------------------------------------------------------------------

def to_uint8(ds):
    """Notebook 03, unchanged."""
    img = ds.pixel_array.astype(np.float32)
    if getattr(ds, "PhotometricInterpretation", "MONOCHROME2") == "MONOCHROME1":
        img = img.max() - img
    if ds.pixel_array.dtype != np.uint8 or img.max() > 255:
        lo, hi = float(img.min()), float(img.max())
        img = (img - lo) / max(hi - lo, 1e-6) * 255.0
    return np.clip(img, 0, 255).astype(np.uint8)


def _looks_like_dicom(data: bytes) -> bool:
    return len(data) > 132 and data[128:132] == b"DICM"


def read_dicom(data: bytes) -> tuple[np.ndarray, dict]:
    try:
        ds = pydicom.dcmread(io.BytesIO(data), force=True)
        img = to_uint8(ds)
    except Exception as exc:  # pydicom raises many different errors for broken files
        raise InputError("The DICOM file could not be read. It may be damaged or use an "
                         "unsupported compression.") from exc
    if img.ndim != 2:
        raise InputError("The DICOM file does not contain a single grayscale image.")
    meta = {"format": "DICOM"}
    for tag in ("Modality", "BodyPartExamined", "ViewPosition", "PhotometricInterpretation",
                "PatientAge", "Rows", "Columns"):
        value = getattr(ds, tag, None)
        meta[tag] = str(value) if value not in (None, "") else None
    return img, meta


def read_raster(data: bytes) -> tuple[np.ndarray, dict]:
    try:
        im = Image.open(io.BytesIO(data))
        im.load()
    except (UnidentifiedImageError, OSError) as exc:
        raise InputError("The image file could not be read. It may be damaged or not a "
                         "PNG or JPEG image.") from exc
    fmt = im.format
    im = ImageOps.exif_transpose(im)
    meta = {"format": fmt, "mode": im.mode, "Rows": im.height, "Columns": im.width}
    if im.mode in ("I;16", "I;16B", "I;16L", "I", "F"):
        # 16-bit or float grayscale: scale to 8 bits like notebook 03 does for DICOM.
        arr = np.asarray(im, dtype=np.float32)
        lo, hi = float(arr.min()), float(arr.max())
        img = np.clip((arr - lo) / max(hi - lo, 1e-6) * 255.0, 0, 255).astype(np.uint8)
    else:
        meta["was_colour"] = im.mode not in ("L", "1", "LA")
        img = np.asarray(im.convert("L"), dtype=np.uint8)
    return img, meta


def read_image(data: bytes, filename: str) -> tuple[np.ndarray, dict]:
    """Return the 8-bit grayscale image at its original size and some metadata."""
    if not data:
        raise InputError("The file is empty.")
    suffix = Path(filename).suffix.lower()
    if suffix in DICOM_SUFFIXES or (suffix == "" and _looks_like_dicom(data)):
        return read_dicom(data)
    if suffix in RASTER_SUFFIXES:
        return read_raster(data)
    raise InputError(f"Unsupported file type '{suffix or 'none'}'. Please upload a PNG, JPEG "
                     "or DICOM (.dcm) file.")


# ---------------------------------------------------------------------------
# Preprocessing
# ---------------------------------------------------------------------------

def to_store_size(img: np.ndarray) -> np.ndarray:
    """Original -> 512 x 512 uint8, as stored by notebook 03."""
    return cv2.resize(img, (STORE_SIZE, STORE_SIZE), interpolation=cv2.INTER_AREA)


def to_input(img512: np.ndarray) -> tuple[torch.Tensor, np.ndarray]:
    """512 x 512 uint8 -> normalised 1 x 3 x 384 x 384 tensor (notebooks 05 and 09)."""
    small = cv2.resize(img512, (INPUT_SIZE, INPUT_SIZE), interpolation=cv2.INTER_AREA)
    x = torch.from_numpy(small).unsqueeze(0).unsqueeze(0).float() / 255
    x = ((x.expand(-1, 3, -1, -1) - IMAGENET_MEAN) / IMAGENET_STD).contiguous()
    return x, small


# ---------------------------------------------------------------------------
# Model
# ---------------------------------------------------------------------------

class PneumoniaNet(nn.Module):
    """Notebook 09, unchanged."""

    def __init__(self, features):
        super().__init__()
        self.features = features
        self.head = nn.Linear(1024, 1)

    def forward(self, x):
        f = F.relu(self.features(x))
        f = F.adaptive_avg_pool2d(f, 1).flatten(1)
        return self.head(f).squeeze(1)


def sha256_of(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def load_model(path: Path = MODEL_FILE, expected_sha256: str | None = MODEL_SHA256) -> PneumoniaNet:
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f"Model file not found: {path}. Copy densenet121_imagenet_384_best.pt "
                                "into the models folder.")
    if expected_sha256 is not None:
        found = sha256_of(path)
        if found != expected_sha256:
            raise ValueError(f"Model file SHA-256 is {found}, expected {expected_sha256}. "
                             "This is not the tested model.")
    model = PneumoniaNet(torchvision.models.densenet121(weights=None).features)
    model.load_state_dict(torch.load(path, map_location="cpu", weights_only=True))
    return model.eval()


# ---------------------------------------------------------------------------
# Analysis
# ---------------------------------------------------------------------------

@dataclass
class Result:
    probability: float        # 0-1
    suspected: bool           # probability >= THRESHOLD
    heatmap: np.ndarray       # INPUT_SIZE x INPUT_SIZE, float32, 0-1 (all zeros if empty)
    raw_heatmap: np.ndarray   # INPUT_SIZE x INPUT_SIZE, float32, unnormalised Grad-CAM
    peak_yx: tuple[int, int] | None
    image: np.ndarray         # INPUT_SIZE x INPUT_SIZE uint8 image the model saw


def analyse(model: PneumoniaNet, img: np.ndarray) -> Result:
    """Probability and Grad-CAM for one 8-bit grayscale image of any size."""
    x, small = to_input(to_store_size(img))
    with torch.no_grad():
        A = F.relu(model.features(x)).float()
    A.requires_grad_(True)
    logit = model.head(F.adaptive_avg_pool2d(A, 1).flatten(1)).squeeze(1)
    grads, = torch.autograd.grad(logit.sum(), A)
    w = grads.mean(dim=(2, 3), keepdim=True)
    cam = F.relu((w * A).sum(1, keepdim=True))
    up = F.interpolate(cam, size=(INPUT_SIZE, INPUT_SIZE), mode="bilinear", align_corners=False)
    raw = up[0, 0].detach().numpy().astype(np.float32)

    prob = float(torch.sigmoid(logit.detach()).item())
    peak = float(raw.max())
    if peak > 0:
        heat = raw / peak
        py, px = np.unravel_index(int(np.argmax(raw)), raw.shape)
        peak_yx = (int(py), int(px))
    else:
        heat, peak_yx = np.zeros_like(raw), None
    return Result(prob, prob >= THRESHOLD, heat, raw, peak_yx, small)
