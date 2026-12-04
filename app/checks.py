"""Input suitability checks, layer 1 (rules only).

The model was trained and tested on frontal (PA or AP) adult chest radiographs from the
RSNA dataset. These rules reject inputs that are clearly outside that scope and warn when
the scope cannot be confirmed. They do not use the model.
"""

from __future__ import annotations

import io
import re
from dataclasses import dataclass, field

import numpy as np
from PIL import Image

ACCEPTED_MODALITIES = {"CR", "DX", "DR"}
LATERAL_VIEWS = {"LL", "RL", "LAT", "LATERAL", "LLD", "RLD"}
FRONTAL_VIEWS = {"PA", "AP"}
CHEST_WORDS = ("CHEST", "THORAX", "LUNG", "TORAX", "GOGUS", "GÖĞÜS")
MIN_SIDE = 256            # pixels; the model input is 384 x 384
MAX_ASPECT = 1.6          # the image is stretched to a square before analysis
MIN_CONTRAST_STD = 5.0    # 8-bit grey levels
COLOUR_LIMIT = 12.0       # mean |R-G| + |G-B| above this means a real colour image
ADULT_AGE = 18


@dataclass
class CheckResult:
    errors: list[str] = field(default_factory=list)     # the image is not analysed
    warnings: list[str] = field(default_factory=list)   # analysed, with a visible warning
    view: str | None = None                             # "PA", "AP" or None if unknown

    @property
    def ok(self) -> bool:
        return not self.errors


def _age_in_years(value: str | None) -> float | None:
    if not value:
        return None
    m = re.fullmatch(r"\s*(\d{1,3})\s*([DWMY]?)\s*", str(value).upper())
    if not m:
        return None
    n, unit = int(m.group(1)), m.group(2) or "Y"
    return n / {"D": 365.25, "W": 52.18, "M": 12.0, "Y": 1.0}[unit]


def _colourfulness(data: bytes) -> float:
    try:
        im = Image.open(io.BytesIO(data))
        if im.mode in ("L", "1", "LA", "I", "I;16", "I;16B", "I;16L", "F"):
            return 0.0
        rgb = np.asarray(im.convert("RGB"), dtype=np.int16)
    except Exception:
        return 0.0
    return float(np.mean(np.abs(rgb[..., 0] - rgb[..., 1]) + np.abs(rgb[..., 1] - rgb[..., 2])))


def check_input(img: np.ndarray, meta: dict, data: bytes) -> CheckResult:
    """Layer-1 checks on the decoded 8-bit image, its metadata and the raw file bytes."""
    r = CheckResult()
    h, w = img.shape[:2]

    # Image content (all formats)
    if min(h, w) < MIN_SIDE:
        r.errors.append(f"The image is too small ({w} x {h} pixels). At least {MIN_SIDE} pixels "
                        "on each side are needed.")
    if float(img.std()) < MIN_CONTRAST_STD:
        r.errors.append("The image is almost uniform (blank or nearly one grey level).")
    if max(h, w) / max(min(h, w), 1) > MAX_ASPECT:
        r.warnings.append(f"The image is far from square ({w} x {h}). It is stretched to a square "
                          "before analysis, which the model did not see in training.")

    if meta.get("format") == "DICOM":
        modality = (meta.get("Modality") or "").upper()
        body = (meta.get("BodyPartExamined") or "").upper()
        view = (meta.get("ViewPosition") or "").upper().strip()
        age = _age_in_years(meta.get("PatientAge"))

        if modality and modality not in ACCEPTED_MODALITIES:
            r.errors.append(f"The DICOM modality is '{modality}'. Only radiographs (CR, DX, DR) are supported.")
        elif not modality:
            r.warnings.append("The DICOM file has no modality tag; it could not be confirmed to be a radiograph.")

        if body and not any(word in body for word in CHEST_WORDS):
            r.errors.append(f"The DICOM body part is '{body}'. Only chest radiographs are supported.")
        elif not body:
            r.warnings.append("The DICOM file has no body part tag; it could not be confirmed to be a chest image.")

        if view in LATERAL_VIEWS:
            r.errors.append(f"The view is lateral ('{view}'). Only frontal (PA or AP) images are supported.")
        elif view in FRONTAL_VIEWS:
            r.view = view
        else:
            r.warnings.append("The DICOM file does not say whether the image is PA or AP. Make sure it is a "
                              "frontal chest radiograph.")

        if age is not None and age < ADULT_AGE:
            r.warnings.append(f"The patient age in the file is {age:.0f}. The application is intended for adults; "
                              "the model was not evaluated separately on children.")
    else:
        if _colourfulness(data) > COLOUR_LIMIT:
            r.errors.append("This is a colour image. Chest radiographs are grayscale; please upload the "
                            "original radiograph.")
        r.warnings.append("PNG and JPEG files carry no information about the body part or the view. Make "
                          "sure this is a frontal (PA or AP) adult chest radiograph. Results on exported "
                          "images were not evaluated; the model was tested on DICOM files.")
    return r
