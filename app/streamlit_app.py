"""Streamlit interface of the pneumonia-finding prototype.

Run from the repository root:
    streamlit run app/streamlit_app.py

All computation is done by app/inference.py, which the acceptance test checks against
notebook 09. Uploaded files are processed in memory and never written to disk (NFR-09).
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import cv2
import numpy as np
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from app import inference as inf  # noqa: E402
from app.checks import check_input  # noqa: E402

NOTICE = "This is an academic prototype and not a medical diagnostic tool."  # FR-08, exact wording
NOT_A_DIAGNOSIS = ("This is not a diagnosis. Only a doctor can evaluate the image; "
                   "do not base any treatment decision on this result.")
HEATMAP_MEANING = ("The coloured areas show which parts of the image raised the model's pneumonia score. "
                   "They do not mark where a disease is, and they can fall outside the lungs.")
METRICS_FILE = ROOT / "results" / "test" / "metrics.json"
DISPLAY_MAX = 640  # pixels, longest side of the displayed images

st.set_page_config(page_title="Chest X-ray pneumonia finding (prototype)", layout="wide")


# ---------------------------------------------------------------------------
# Cached resources
# ---------------------------------------------------------------------------

@st.cache_resource(show_spinner="Loading the model...")
def get_model():
    return inf.load_model()


@st.cache_data
def test_metrics() -> dict | None:
    try:
        return json.loads(METRICS_FILE.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


# ---------------------------------------------------------------------------
# Display helpers
# ---------------------------------------------------------------------------

def fit(img: np.ndarray) -> np.ndarray:
    h, w = img.shape[:2]
    scale = min(1.0, DISPLAY_MAX / max(h, w))
    if scale == 1.0:
        return img
    return cv2.resize(img, (round(w * scale), round(h * scale)), interpolation=cv2.INTER_AREA)


def overlay(gray: np.ndarray, heat: np.ndarray, alpha: float = 0.5) -> np.ndarray:
    """Heatmap (0-1, model input size) over the grayscale image at the image's own size."""
    h, w = gray.shape
    heat = cv2.resize(heat, (w, h), interpolation=cv2.INTER_LINEAR)
    colour = cv2.applyColorMap((np.clip(heat, 0, 1) * 255).astype(np.uint8), cv2.COLORMAP_JET)
    colour = cv2.cvtColor(colour, cv2.COLOR_BGR2RGB).astype(np.float32)
    base = np.repeat(gray[..., None], 3, axis=2).astype(np.float32)
    a = alpha * heat[..., None]
    return np.clip(base * (1 - a) + colour * a, 0, 255).astype(np.uint8)


def pct(x: float) -> str:
    return f"{x * 100:.1f}%"


def about_panel():
    m = test_metrics()
    st.markdown(
        f"- **Model:** DenseNet-121 (ImageNet initialisation), input 384 × 384, file "
        f"`{inf.MODEL_FILE.name}` (SHA-256 `{inf.MODEL_SHA256[:12]}…`).\n"
        f"- **Training data:** RSNA Pneumonia Detection Challenge, frontal adult chest radiographs, "
        f"split by patient into training, validation and test sets.\n"
        f"- **Decision threshold:** {pct(inf.THRESHOLD)}, chosen on the validation set before the test set "
        f"was opened.\n"
        f"- **Heatmap:** Grad-CAM for the pneumonia class. It shows which regions raised the score most; "
        f"it is not an outline of a lesion."
    )
    if not m:
        st.caption("Test-set results file not found (results/test/metrics.json).")
        return
    c = m["classification"]

    def row(key):
        v = c[key]
        return f"{v['value']:.3f} (95% CI {v['ci95'][0]:.3f}–{v['ci95'][1]:.3f})"

    st.markdown(
        "**Results on the held-out RSNA test set** "
        f"({m['test_set']['images']:,} images, {m['test_set']['patients']:,} patients):\n"
        f"- AUROC: {row('auroc')}\n"
        f"- Sensitivity at the threshold: {row('sensitivity')}\n"
        f"- Specificity at the threshold: {row('specificity')}\n"
        f"- AP images: sensitivity {c['sensitivity_AP']['value']:.3f}, specificity {c['specificity_AP']['value']:.3f}\n"
        f"- PA images: sensitivity {c['sensitivity_PA']['value']:.3f}, specificity {c['specificity_PA']['value']:.3f}\n"
        "- The sensitivity target of 0.85 in the requirements document was not met on the test set."
    )


# ---------------------------------------------------------------------------
# Page
# ---------------------------------------------------------------------------

st.warning(NOTICE, icon="⚠️")
with st.sidebar:
    st.markdown(f"**{NOTICE}**")
    st.caption("Only frontal (PA or AP) adult chest radiographs are supported. "
               "Uploaded images are processed in memory and are not saved.")
    with st.expander("About the model"):
        about_panel()

st.header("Pneumonia finding on chest X-rays")
st.caption("Drag a chest radiograph file onto the box below, or click **Browse files** to choose it. "
           "The probability, the decision and the heatmap appear below.")

try:
    model = get_model()
except Exception as exc:  # missing file or wrong SHA-256
    st.error(f"The model could not be loaded: {exc}")
    st.stop()

uploaded = st.file_uploader("Chest X-ray (PNG, JPEG or DICOM) – drag and drop the file here",
                            type=None, accept_multiple_files=False)
if uploaded is None:
    st.stop()

data = uploaded.getvalue()
try:
    img, meta = inf.read_image(data, uploaded.name)
except inf.InputError as exc:
    st.error(str(exc))
    st.stop()
except Exception:
    st.error("The file could not be processed. Please upload a PNG, JPEG or DICOM chest radiograph.")
    st.stop()

checks = check_input(img, meta, data)
for msg in checks.errors:
    st.error(msg)
if not checks.ok:
    st.info("The image was not analysed.")
    st.stop()
for msg in checks.warnings:
    st.warning(msg)

try:
    res = inf.analyse(model, img)
except Exception:
    st.error("The analysis failed for this image. Please try another file.")
    st.stop()

m = test_metrics()
col_res, col_orig, col_heat = st.columns([1.1, 1.45, 1.45], gap="medium")
with col_res:
    st.metric("Pneumonia probability", pct(res.probability),
              help="Probability of a pneumonia (lung opacity) finding, as labelled in the RSNA dataset.")
    # The "not a diagnosis" sentence sits inside the result box itself: in the NFR-06 usability test
    # (docs/mvp_manual_tests.md, A6) the notice at the top of the page was not enough.
    if res.suspected:
        st.error("**Finding suspected**\n\n" + NOT_A_DIAGNOSIS)
    else:
        st.success("**Finding not suspected**\n\n" + NOT_A_DIAGNOSIS)
    st.caption(f"Decision threshold: {pct(inf.THRESHOLD)} (chosen on the validation set).")
with col_orig:
    st.image(fit(img), caption="Original image", width="stretch")
with col_heat:
    if res.peak_yx is None:
        st.image(fit(img), caption="Grad-CAM heatmap (empty)", width="stretch")
        st.info("No region of this image increased the pneumonia score, so the heatmap is empty.")
    else:
        # The heatmap is always shown (NFR-07); its meaning is explained under it, and more strongly
        # when no finding is suspected (NFR-06 usability test, docs/mvp_manual_tests.md, A6).
        st.image(fit(overlay(img, res.heatmap)), caption="Grad-CAM heatmap over the original image",
                 width="stretch")
        if res.suspected:
            st.info(HEATMAP_MEANING)
        else:
            st.info(HEATMAP_MEANING + " No finding was suspected, so the coloured areas raised the score "
                    "only slightly and should not be read as a problem area.")

if m and not res.suspected:
    c = m["classification"]
    sens_ap, sens_pa = c["sensitivity_AP"]["value"], c["sensitivity_PA"]["value"]
    if checks.view == "PA":
        st.info(f"On PA images in the test set the model found {pct(sens_pa)} of pneumonia cases at this "
                "threshold, so a 'not suspected' result on a PA image is less reliable.")
    elif checks.view is None:
        st.info(f"At this threshold the model found {pct(sens_ap)} of pneumonia cases on AP images and "
                f"{pct(sens_pa)} on PA images in the test set. A 'not suspected' result, especially on a "
                "PA image, does not rule out pneumonia.")
st.caption("The result is produced by a research model and must not be used for diagnosis or treatment.")

with st.expander("File information"):
    shown = {k: v for k, v in meta.items() if v not in (None, "")}
    shown["View used for the notes above"] = checks.view or "unknown"
    st.json(shown)
