"""Acceptance test of the application's inference core on a laptop CPU.

Checks, on the 20 test images packed by notebook 10 (extracted into data/acceptance/):

* FR-03  preprocessing: the 512 x 512 image equals the one notebook 03 stored.
* FR-04, FR-06  probabilities and decisions match notebook 09.
* FR-07  every image gets a heatmap (an empty map, where no region supports pneumonia, is still
         a heatmap and is counted); on pneumonia images the map is empty exactly when notebook 09's
         was, and otherwise its peak is where notebook 09 found it.
* NFR-05 every analysis (file bytes -> probability and heatmap) takes 10 s or less.
* NFR-08 the same image analysed 5 times gives identical outputs.

Run from the repository root:
    python scripts/acceptance_test.py
Writes results/app/acceptance.json and exits with code 1 if any check fails.
"""

from __future__ import annotations

import argparse
import json
import platform
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
import torch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from app import inference as inf  # noqa: E402

PROB_TOL = 0.005      # notebook 09 ran in float16 on a GPU; the laptop runs float32 on a CPU
PEAK_TOL_PX = 4       # Grad-CAM peak distance at 384 x 384 (about 1% of the width)
MAX_SECONDS = 10.0    # NFR-05
REPEATS = 5           # NFR-08


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--sample", type=Path, default=ROOT / "data" / "acceptance")
    ap.add_argument("--model", type=Path, default=inf.MODEL_FILE)
    ap.add_argument("--expected-sha256", default=inf.MODEL_SHA256)
    ap.add_argument("--out", type=Path, default=ROOT / "results" / "app" / "acceptance.json")
    args = ap.parse_args()

    expected = pd.read_csv(args.sample / "expected.csv")
    refs = np.load(args.sample / "ref_512.npz")
    print(f"{len(expected)} images from {args.sample}")

    t0 = time.perf_counter()
    model = inf.load_model(args.model, args.expected_sha256)
    load_seconds = time.perf_counter() - t0
    print(f"Model loaded and SHA-256 verified in {load_seconds:.1f} s")

    rows = []
    for r in expected.itertuples():
        data = (args.sample / r.file).read_bytes()
        start = time.perf_counter()
        img, meta = inf.read_image(data, r.file)
        res = inf.analyse(model, img)
        seconds = time.perf_counter() - start

        ref = refs[r.patientId]
        img512 = inf.to_store_size(img)
        pix_diff = int(np.abs(img512.astype(int) - ref.astype(int)).max())

        borderline = abs(r.prob_nb09 - inf.THRESHOLD) < PROB_TOL
        empty_app = res.peak_yx is None
        empty_nb09 = None if r.target != 1 else bool(str(r.empty_map_nb09).strip().lower() == "true")
        peak_dist = None
        if r.target == 1 and not empty_app and not empty_nb09:
            peak_dist = float(np.hypot(res.peak_yx[0] - r.peak_y_nb09, res.peak_yx[1] - r.peak_x_nb09))
        peak_ok = None
        if r.target == 1:
            peak_ok = (empty_app == empty_nb09) and (peak_dist is None or peak_dist <= PEAK_TOL_PX)
        rows.append({
            "patientId": r.patientId, "view": r.view, "target": int(r.target),
            "prob_app": res.probability, "prob_nb09": float(r.prob_nb09),
            "prob_abs_diff": abs(res.probability - r.prob_nb09),
            "decision_app": int(res.suspected), "decision_nb09": int(r.predicted_nb09),
            "decision_borderline": bool(borderline),
            "max_pixel_diff_512": pix_diff,
            "heatmap_valid": bool(res.heatmap.shape == (inf.INPUT_SIZE, inf.INPUT_SIZE)
                                  and np.isfinite(res.heatmap).all()),
            "heatmap_empty": bool(empty_app),
            "heatmap_empty_nb09": empty_nb09,
            "peak_distance_px": peak_dist,
            "peak_ok": peak_ok,
            "seconds": seconds,
            "dicom_view": meta.get("ViewPosition"),
        })
        print(f"{r.patientId[:8]} {r.view} t={r.target} app={res.probability:.4f} nb09={r.prob_nb09:.4f} "
              f"pix={pix_diff} peak={'-' if peak_dist is None else f'{peak_dist:.1f}'} {seconds:.2f}s")
    per = pd.DataFrame(rows)

    # NFR-08: the first image, five more times
    first = expected.iloc[0]
    data = (args.sample / first.file).read_bytes()
    outs = [inf.analyse(model, inf.read_image(data, first.file)[0]) for _ in range(REPEATS)]
    identical = all(o.probability == outs[0].probability and np.array_equal(o.raw_heatmap, outs[0].raw_heatmap)
                    for o in outs[1:])

    pos = per[per["target"] == 1]
    decided = per[~per["decision_borderline"]]
    checks = {
        "FR-03_preprocessing_matches_training": bool((per["max_pixel_diff_512"] == 0).all()),
        "FR-04_probabilities_match": bool((per["prob_abs_diff"] <= PROB_TOL).all()),
        "FR-06_decisions_match": bool((decided["decision_app"] == decided["decision_nb09"]).all()),
        "FR-07_heatmap_for_every_image": bool(per["heatmap_valid"].all()),
        "FR-07_peak_matches_nb09": bool(pos["peak_ok"].astype(bool).all()),
        "NFR-05_every_analysis_within_10s": bool((per["seconds"] <= MAX_SECONDS).all()),
        "NFR-08_repeat_runs_identical": bool(identical),
    }
    summary = {
        "passed": all(checks.values()),
        "checks": checks,
        "tolerances": {"probability": PROB_TOL, "peak_px_at_384": PEAK_TOL_PX, "seconds": MAX_SECONDS,
                       "repeats": REPEATS},
        "images": int(len(per)),
        "max_prob_abs_diff": float(per["prob_abs_diff"].max()),
        "max_pixel_diff_512": int(per["max_pixel_diff_512"].max()),
        "decision_mismatches": int((per["decision_app"] != per["decision_nb09"]).sum()),
        "borderline_images": int(per["decision_borderline"].sum()),
        "empty_heatmaps": int(per["heatmap_empty"].sum()),
        "max_peak_distance_px": None if pos["peak_distance_px"].isna().all() else float(pos["peak_distance_px"].max()),
        "seconds": {"median": float(per["seconds"].median()), "max": float(per["seconds"].max()),
                    "model_load_once": load_seconds},
        "model": {"file": args.model.name, "sha256_verified": args.expected_sha256 is not None,
                  "expected_sha256": args.expected_sha256},
        "machine": {"system": platform.system(), "release": platform.release(),
                    "processor": platform.processor() or platform.machine(),
                    "python": platform.python_version(), "torch": torch.__version__,
                    "torch_threads": torch.get_num_threads()},
        "per_image": per.to_dict(orient="records"),
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(summary, indent=2), encoding="utf-8")

    print()
    for name, ok in checks.items():
        print(f"{'PASS' if ok else 'FAIL'}  {name}")
    print(f"max |prob diff| {summary['max_prob_abs_diff']:.5f} | max pixel diff {summary['max_pixel_diff_512']} | "
          f"seconds median {summary['seconds']['median']:.2f}, max {summary['seconds']['max']:.2f}")
    print("Written:", args.out)
    return 0 if summary["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
