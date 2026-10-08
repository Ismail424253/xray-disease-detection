"""Append one row per experiment to results/experiments.csv.

Every training or evaluation run should call `log_experiment()` once at the end,
so that all numbers in the report can be traced back to a logged run.

Example:
    from src.experiment_log import log_experiment
    log_experiment(
        name="densenet121_xrv_384",
        params={"model": "densenet121", "weights": "xrv", "img_size": 384, "lr": 1e-4, "epochs": 20},
        metrics={"val_auroc": 0.871, "val_sensitivity": 0.86, "val_specificity": 0.74},
        notes="Baseline with chest X-ray pretrained weights.",
        author="Eray",
    )
"""

from __future__ import annotations

import csv
import json
import os
import subprocess
from datetime import datetime, timezone
from pathlib import Path

DEFAULT_LOG = Path(__file__).resolve().parents[1] / "results" / "experiments.csv"
FIELDS = ["timestamp_utc", "name", "author", "git_commit", "params_json", "metrics_json", "notes"]


def _git_commit() -> str:
    """Return the short commit hash of the code that produced the run, if available."""
    try:
        out = subprocess.run(
            ["git", "rev-parse", "--short", "HEAD"],
            capture_output=True, text=True, check=True, cwd=Path(__file__).resolve().parent,
        )
        return out.stdout.strip()
    except Exception:
        return os.environ.get("GIT_COMMIT", "unknown")


def log_experiment(
    name: str,
    params: dict,
    metrics: dict,
    notes: str = "",
    author: str = "",
    log_path: str | Path = DEFAULT_LOG,
) -> dict:
    """Append one experiment record and return it.

    Params and metrics are stored as JSON so that new keys never break the CSV schema.
    """
    log_path = Path(log_path)
    log_path.parent.mkdir(parents=True, exist_ok=True)
    row = {
        "timestamp_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "name": name,
        "author": author,
        "git_commit": _git_commit(),
        "params_json": json.dumps(params, sort_keys=True),
        "metrics_json": json.dumps(metrics, sort_keys=True),
        "notes": notes,
    }
    new_file = not log_path.exists() or log_path.stat().st_size == 0
    with log_path.open("a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        if new_file:
            writer.writeheader()
        writer.writerow(row)
    return row


def load_experiments(log_path: str | Path = DEFAULT_LOG):
    """Load the log as a pandas DataFrame with params and metrics expanded into columns."""
    import pandas as pd

    df = pd.read_csv(log_path)
    params = pd.json_normalize(df["params_json"].map(json.loads)).add_prefix("param_")
    metrics = pd.json_normalize(df["metrics_json"].map(json.loads)).add_prefix("metric_")
    return pd.concat([df.drop(columns=["params_json", "metrics_json"]), params, metrics], axis=1)
