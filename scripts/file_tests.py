"""MVP file tests of the application: FR-01 (accepted formats), FR-02 (bad files) and NFR-09
(nothing is written to disk).

Starting from one real DICOM file of the acceptance sample, the script builds about 35 test
files in memory: valid PNG, JPEG and DICOM variants, files that must be analysed with a
warning, and files that must be rejected with a message. Each file goes through the same
steps as app/streamlit_app.py:

    read_image  ->  InputError = rejected with a message
    check_input ->  errors     = rejected with a message
    analyse     ->  analysed (warnings, if any, are shown next to the result)

Any other exception is a crash and fails the test. Files that hold the same pixels as the
DICOM file (lossless PNG, RLE-compressed DICOM, ...) must give the same probability.

NFR-09: the repository folder and a fresh temp folder used by this process are listed before
and after the run; no file may appear or change. The app source is also scanned for file-writing calls.

Run from the repository root:
    python scripts/file_tests.py
Writes results/app/file_tests.json and exits with code 1 if any check fails.

    python scripts/file_tests.py --save-files test_files
only writes the generated files into test_files/ (for trying a few of them in the browser)
and runs no tests. Do not commit that folder.
"""

from __future__ import annotations

import argparse
import copy
import io
import json
import os
import platform
import re
import shutil
import sys
import tempfile
import time
from pathlib import Path

import numpy as np
import pydicom
from PIL import Image
from pydicom.uid import ExplicitVRLittleEndian, JPEGBaseline8Bit, RLELossless

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from app import inference as inf  # noqa: E402
from app.checks import check_input  # noqa: E402

SAME_PIXELS_TOL = 1e-6   # identical pixels must give the identical probability
LOSSY_TOL = 0.02         # JPEG at quality 95 changes the pixels slightly


# ---------------------------------------------------------------------------
# Building the test files
# ---------------------------------------------------------------------------

def dicom_bytes(ds) -> bytes:
    buf = io.BytesIO()
    ds.save_as(buf, enforce_file_format=True)
    return buf.getvalue()


def with_tags(ds, **tags) -> bytes:
    d = copy.deepcopy(ds)
    for name, value in tags.items():
        if value is None:
            if name in d:
                delattr(d, name)
        else:
            setattr(d, name, value)
    return dicom_bytes(d)


def raster_bytes(arr: np.ndarray, fmt: str, **kw) -> bytes:
    buf = io.BytesIO()
    Image.fromarray(arr).save(buf, format=fmt, **kw)
    return buf.getvalue()


def png16_bytes(arr16: np.ndarray) -> bytes:
    buf = io.BytesIO()
    Image.fromarray(arr16.astype(np.uint16)).save(buf, format="PNG")
    return buf.getvalue()


def rle_dicom(ds):
    d = copy.deepcopy(ds)
    d.compress(RLELossless)
    return dicom_bytes(d)


def jpeg_dicom(ds, img8: np.ndarray) -> bytes:
    """8-bit JPEG baseline inside DICOM, as some hospital systems export."""
    from pydicom.encaps import encapsulate
    d = copy.deepcopy(ds)
    d.PixelData = encapsulate([raster_bytes(img8, "JPEG", quality=95)])
    d["PixelData"].VR = "OB"
    d.BitsAllocated, d.BitsStored, d.HighBit, d.PixelRepresentation = 8, 8, 7, 0
    d.PhotometricInterpretation = "MONOCHROME2"
    d.file_meta.TransferSyntaxUID = JPEGBaseline8Bit
    return dicom_bytes(d)


def build_cases(dcm_path: Path) -> list[dict]:
    raw = dcm_path.read_bytes()
    ds = pydicom.dcmread(io.BytesIO(raw))
    if ds.file_meta.TransferSyntaxUID.is_compressed:
        ds.decompress()
    ds.file_meta.TransferSyntaxUID = ExplicitVRLittleEndian
    img8, _ = inf.read_dicom(raw)               # the pixels the app sees for the original file
    h, w = img8.shape
    rng = np.random.default_rng(42)

    def case(cid, group, req, name, make, expect, text=None, same_as_dicom=None, note=""):
        return {"id": cid, "group": group, "requirement": req, "file": name, "make": make,
                "expect": expect, "text": text, "same_as_dicom": same_as_dicom, "note": note}

    noise_colour = rng.integers(0, 256, size=(512, 512, 3), dtype=np.uint8)
    wide = np.ascontiguousarray(np.tile(img8, (1, 2))[:, : 2 * w])
    no_pixels = copy.deepcopy(ds)
    del no_pixels.PixelData

    return [
        # --- FR-01: accepted formats, analysed --------------------------------------------
        case("A01", "valid", "FR-01", "xray.dcm", lambda: raw, "analysed", same_as_dicom="exact",
             note="the original DICOM file (reference probability)"),
        case("A02", "valid", "FR-01", "XRAY.DCM", lambda: raw, "analysed", same_as_dicom="exact",
             note="upper-case extension"),
        case("A03", "valid", "FR-01", "xray.dicom", lambda: raw, "analysed", same_as_dicom="exact"),
        case("A04", "valid", "FR-01", "xray", lambda: raw, "analysed", same_as_dicom="exact",
             note="DICOM without extension (recognised by its header)"),
        case("A05", "valid", "FR-01", "xray_rle.dcm", lambda: rle_dicom(ds), "analysed",
             same_as_dicom="exact", note="RLE lossless compressed DICOM"),
        case("A06", "valid", "FR-01", "xray_jpeg.dcm", lambda: jpeg_dicom(ds, img8), "no_crash",
             note="JPEG-compressed DICOM: analysed or rejected with a message, never a crash"),
        case("A07", "valid", "FR-01", "xray.png", lambda: raster_bytes(img8, "PNG"), "analysed",
             same_as_dicom="exact", note="8-bit grayscale PNG with the same pixels"),
        case("A08", "valid", "FR-01", "XRAY.PNG", lambda: raster_bytes(img8, "PNG"), "analysed",
             same_as_dicom="exact"),
        case("A09", "valid", "FR-01", "xray.jpg", lambda: raster_bytes(img8, "JPEG", quality=95),
             "analysed", same_as_dicom="lossy", note="JPEG quality 95"),
        case("A10", "valid", "FR-01", "xray.jpeg", lambda: raster_bytes(img8, "JPEG", quality=95),
             "analysed", same_as_dicom="lossy"),
        case("A11", "valid", "FR-01", "xray_rgb.png",
             lambda: raster_bytes(np.dstack([img8] * 3), "PNG"), "analysed", same_as_dicom="exact",
             note="grey picture saved as RGB (common screenshot or export)"),
        case("A12", "valid", "FR-01", "xray_alpha.png",
             lambda: raster_bytes(np.dstack([img8, np.full_like(img8, 255)]), "PNG"), "analysed",
             same_as_dicom="exact", note="grayscale PNG with an alpha channel"),
        case("A13", "valid", "FR-01", "xray_16bit.png",
             lambda: png16_bytes(img8.astype(np.uint16) * 257), "analysed",
             note="16-bit PNG (rescaled to 8 bits like DICOM)"),
        case("A14", "valid", "FR-01", "xray_large.png",
             lambda: raster_bytes(np.array(Image.fromarray(img8).resize((3000, 3000))), "PNG"),
             "analysed", note="3000 x 3000 pixels"),

        # --- analysed with a warning ----------------------------------------------------
        case("W01", "warning", "FR-01", "noview.dcm", lambda: with_tags(ds, ViewPosition=None),
             "analysed", text="PA or AP"),
        case("W02", "warning", "FR-01", "child.dcm", lambda: with_tags(ds, PatientAge="010Y"),
             "analysed", text="intended for adults"),
        case("W03", "warning", "FR-01", "nomodality.dcm", lambda: with_tags(ds, Modality=None),
             "analysed", text="no modality tag"),
        case("W04", "warning", "FR-01", "nobodypart.dcm",
             lambda: with_tags(ds, BodyPartExamined=None), "analysed", text="no body part tag"),
        case("W05", "warning", "FR-01", "wide.png", lambda: raster_bytes(wide, "PNG"), "analysed",
             text="far from square"),
        case("W06", "warning", "FR-01", "plain.png", lambda: raster_bytes(img8, "PNG"), "analysed",
             text="carry no information"),

        # --- FR-02: rejected with a message ----------------------------------------------
        case("R01", "rejected", "FR-02", "empty.png", lambda: b"", "rejected", text="empty"),
        case("R02", "rejected", "FR-02", "text.png", lambda: b"this is not an image\n" * 20,
             "rejected", text="could not be read"),
        case("R03", "rejected", "FR-02", "half.png",
             lambda: (lambda b: b[: len(b) // 2])(raster_bytes(img8, "PNG")), "rejected",
             text="could not be read", note="PNG cut in half (interrupted download)"),
        case("R04", "rejected", "FR-02", "half.jpg",
             lambda: (lambda b: b[: len(b) // 3])(raster_bytes(img8, "JPEG", quality=95)),
             "rejected", text="could not be read"),
        case("R05", "rejected", "FR-02", "cut.dcm", lambda: raw[:300], "rejected",
             text="could not be read", note="only the DICOM header"),
        case("R06", "rejected", "FR-02", "nopixels.dcm", lambda: dicom_bytes(no_pixels),
             "rejected", text="could not be read", note="DICOM without pixel data (e.g. a report)"),
        case("R07", "rejected", "FR-02", "text.dcm", lambda: b"not a dicom file" * 50, "rejected",
             text="could not be read"),
        case("R08", "rejected", "FR-02", "report.pdf", lambda: b"%PDF-1.4\n%fake\n", "rejected",
             text="Unsupported"),
        case("R09", "rejected", "FR-02", "xray.gif", lambda: raster_bytes(img8, "GIF"), "rejected",
             text="Unsupported"),
        case("R10", "rejected", "FR-02", "xray.bmp", lambda: raster_bytes(img8, "BMP"), "rejected",
             text="Unsupported"),
        case("R11", "rejected", "FR-02", "notes.txt", lambda: b"hello", "rejected",
             text="Unsupported"),
        case("R12", "rejected", "FR-02", "random", lambda: rng.bytes(5000), "rejected",
             text="Unsupported", note="no extension, not DICOM"),
        case("R13", "rejected", "FR-02", "photo.png", lambda: raster_bytes(noise_colour, "PNG"),
             "rejected", text="colour image"),
        case("R14", "rejected", "FR-02", "tiny.png",
             lambda: raster_bytes(np.array(Image.fromarray(img8).resize((100, 100))), "PNG"),
             "rejected", text="too small"),
        case("R15", "rejected", "FR-02", "blank.png",
             lambda: raster_bytes(np.full((512, 512), 128, np.uint8), "PNG"), "rejected",
             text="almost uniform"),
        case("R16", "rejected", "FR-02", "ct.dcm", lambda: with_tags(ds, Modality="CT"),
             "rejected", text="modality is 'CT'"),
        case("R17", "rejected", "FR-02", "knee.dcm", lambda: with_tags(ds, BodyPartExamined="KNEE"),
             "rejected", text="body part is 'KNEE'"),
        case("R18", "rejected", "FR-02", "lateral.dcm", lambda: with_tags(ds, ViewPosition="LL"),
             "rejected", text="lateral"),
    ]


# ---------------------------------------------------------------------------
# Running one file exactly as the Streamlit app does
# ---------------------------------------------------------------------------

def run_app_steps(model, data: bytes, name: str) -> dict:
    out = {"outcome": None, "errors": [], "warnings": [], "probability": None, "crash": None}
    try:
        try:
            img, meta = inf.read_image(data, name)
        except inf.InputError as exc:
            out["outcome"], out["errors"] = "rejected", [str(exc)]
            return out
        checks = check_input(img, meta, data)
        out["warnings"] = list(checks.warnings)
        if checks.errors:
            out["outcome"], out["errors"] = "rejected", list(checks.errors)
            return out
        res = inf.analyse(model, img)
        out["outcome"], out["probability"] = "analysed", res.probability
    except Exception as exc:  # anything else would crash the app
        out["outcome"], out["crash"] = "crash", f"{type(exc).__name__}: {exc}"
    return out


# ---------------------------------------------------------------------------
# NFR-09 helpers
# ---------------------------------------------------------------------------

SKIP_PARTS = {".git", "__pycache__", ".venv", "venv", ".pytest_cache", ".vscode", ".idea",
              ".antigravity", ".gemini"}


def snapshot(folder: Path, exclude: set[Path]) -> dict[str, tuple[int, int]]:
    files = {}
    try:
        paths = folder.rglob("*")
        for p in paths:
            try:
                if any(part in SKIP_PARTS for part in p.parts) or p in exclude or not p.is_file():
                    continue
                st = p.stat()
                files[str(p)] = (st.st_size, st.st_mtime_ns)
            except OSError:
                continue
    except OSError:
        pass
    return files


WRITE_PATTERNS = [r"open\([^)]*['\"][wax]b?['\"]", r"\.save\(", r"imwrite\(", r"\.to_csv\(",
                  r"\.tofile\(", r"np\.save", r"write_bytes\(", r"write_text\(", r"NamedTemporaryFile",
                  r"mkstemp", r"torch\.save"]


def scan_app_for_writes() -> list[str]:
    hits = []
    for f in sorted((ROOT / "app").glob("*.py")):
        for i, line in enumerate(f.read_text(encoding="utf-8").splitlines(), 1):
            code = line.split("#", 1)[0]
            if any(re.search(p, code) for p in WRITE_PATTERNS):
                hits.append(f"{f.relative_to(ROOT).as_posix()}:{i}: {line.strip()}")
    return hits


# ---------------------------------------------------------------------------

def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dicom", type=Path, default=None,
                    help="DICOM file to start from (default: first file in data/acceptance/dicom)")
    ap.add_argument("--model", type=Path, default=inf.MODEL_FILE)
    ap.add_argument("--expected-sha256", default=inf.MODEL_SHA256)
    ap.add_argument("--out", type=Path, default=ROOT / "results" / "app" / "file_tests.json")
    ap.add_argument("--save-files", type=Path, default=None)
    args = ap.parse_args()
    sha = None if str(args.expected_sha256).lower() == "none" else args.expected_sha256

    dcm = args.dicom or sorted((ROOT / "data" / "acceptance" / "dicom").glob("*.dcm"))[0]
    cases = build_cases(dcm)

    if args.save_files:
        args.save_files.mkdir(parents=True, exist_ok=True)
        for c in cases:
            (args.save_files / f"{c['id']}_{c['file']}").write_bytes(c["make"]())
        print(f"Wrote {len(cases)} files to {args.save_files}")
        return 0

    print(f"Start file: {dcm.relative_to(ROOT) if dcm.is_relative_to(ROOT) else dcm}")
    model = inf.load_model(args.model, sha)

    # A fresh, empty temp folder for this process: anything the app steps write through the
    # temp mechanisms of Python, PyTorch or pydicom lands here. (The system temp folder itself
    # is not used because other programs write to it during the run.)
    tmp = Path(tempfile.mkdtemp(prefix="xray_file_tests_"))
    tempfile.tempdir = str(tmp)
    for var in ("TMP", "TEMP", "TMPDIR"):
        os.environ[var] = str(tmp)
    exclude = {args.out.resolve()}
    before_repo, before_tmp = snapshot(ROOT, exclude), snapshot(tmp, exclude)

    rows = []
    for c in cases:
        try:
            data = c["make"]()
        except Exception as exc:  # the test file itself could not be built on this machine
            rows.append({"id": c["id"], "group": c["group"], "requirement": c["requirement"],
                         "file": c["file"], "expect": c["expect"], "outcome": "not_built",
                         "messages": [f"{type(exc).__name__}: {exc}"], "probability": None,
                         "pass": None, "note": c["note"]})
            continue
        t0 = time.perf_counter()
        r = run_app_steps(model, data, c["file"])
        seconds = time.perf_counter() - t0
        messages = r["errors"] + r["warnings"] + ([r["crash"]] if r["crash"] else [])
        if c["expect"] == "no_crash":
            ok = r["outcome"] in ("analysed", "rejected")
        else:
            ok = r["outcome"] == c["expect"]
        if ok and c["text"]:
            ok = any(c["text"].lower() in m.lower() for m in messages)
        rows.append({"id": c["id"], "group": c["group"], "requirement": c["requirement"],
                     "file": c["file"], "bytes": len(data), "expect": c["expect"],
                     "outcome": r["outcome"], "messages": messages,
                     "probability": r["probability"], "seconds": round(seconds, 3),
                     "pass": bool(ok), "note": c["note"], "same_as_dicom": c["same_as_dicom"]})

    # Same pixels -> same probability
    ref = next(r["probability"] for r in rows if r["id"] == "A01")
    for r in rows:
        kind = r.get("same_as_dicom")
        if kind and r["probability"] is not None and ref is not None:
            diff = abs(r["probability"] - ref)
            r["prob_diff_vs_dicom"] = diff
            limit = SAME_PIXELS_TOL if kind == "exact" else LOSSY_TOL
            if diff > limit:
                r["pass"] = False
                r["messages"].append(f"probability differs from the DICOM file by {diff:.6f} (limit {limit})")

    after_repo, after_tmp = snapshot(ROOT, exclude), snapshot(tmp, exclude)
    changed_repo = sorted(k for k in after_repo if before_repo.get(k) != after_repo[k])
    changed_tmp = sorted(k for k in after_tmp if before_tmp.get(k) != after_tmp[k])
    if not changed_tmp:
        shutil.rmtree(tmp, ignore_errors=True)
    write_calls = scan_app_for_writes()
    # the only allowed read-only open() is the model hash in inference.py
    nfr09_ok = not changed_repo and not changed_tmp and not write_calls

    # Report
    print(f"\n{'id':4} {'file':18} {'expect':9} {'outcome':9} {'prob':>7}  pass  message")
    for r in rows:
        p = "" if r["probability"] is None else f"{r['probability']:.4f}"
        msg = r["messages"][0][:70] if r["messages"] else ""
        flag = {True: "PASS", False: "FAIL", None: "----"}[r["pass"]]
        print(f"{r['id']:4} {r['file']:18} {r['expect']:9} {str(r['outcome']):9} {p:>7}  {flag}  {msg}")

    def group_ok(req):
        sel = [r for r in rows if r["requirement"] == req]
        return all(r["pass"] for r in sel), sum(bool(r["pass"]) for r in sel), len(sel)

    fr01, n01, t01 = group_ok("FR-01")
    fr02, n02, t02 = group_ok("FR-02")
    crashes = [r["id"] for r in rows if r["outcome"] == "crash"]
    not_built = [r["id"] for r in rows if r["outcome"] == "not_built"]
    checks = {
        "FR-01 accepted formats analysed (incl. warnings)": {"pass": fr01, "passed": n01, "total": t01},
        "FR-02 bad files rejected with a message": {"pass": fr02, "passed": n02, "total": t02},
        "no crash on any file": {"pass": not crashes, "crashes": crashes},
        "NFR-09 no file written": {"pass": nfr09_ok, "new_or_changed_in_repo": changed_repo,
                                   "new_or_changed_in_temp": changed_tmp,
                                   "write_calls_in_app_source": write_calls},
    }
    print()
    for name, c in checks.items():
        print(f"{'PASS' if c['pass'] else 'FAIL'}  {name}")
    if not_built:
        print(f"note: test files not built on this machine: {not_built}")

    args.out.parent.mkdir(parents=True, exist_ok=True)
    out = {"start_file": dcm.name, "platform": platform.platform(), "python": platform.python_version(),
           "pydicom": pydicom.__version__, "checks": checks, "cases": rows,
           "all_pass": all(c["pass"] for c in checks.values())}
    args.out.write_text(json.dumps(out, indent=2, default=str), encoding="utf-8")
    print(f"\nWrote {args.out.relative_to(ROOT) if args.out.is_relative_to(ROOT) else args.out}")
    return 0 if out["all_pass"] else 1


if __name__ == "__main__":
    sys.exit(main())
