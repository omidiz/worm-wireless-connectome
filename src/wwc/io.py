"""Small helpers for writing results reproducibly."""

from __future__ import annotations

import json
import sys
from datetime import datetime, timezone
from pathlib import Path

from .compute import ROOT, run_info

RESULTS = ROOT / "results"


def results_dir(name: str) -> Path:
    """results/<name>/, created if needed. Scripts write only under results/."""
    d = RESULTS / name
    d.mkdir(parents=True, exist_ok=True)
    return d


def write_json(path: Path, payload: dict, seed: int | None = None) -> Path:
    """Write payload with provenance: command, seed, time, run_info()."""
    out = {
        "provenance": {
            "command": " ".join([Path(sys.argv[0]).as_posix(), *sys.argv[1:]]),
            "seed": seed,
            "utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            **run_info(),
        },
        **payload,
    }
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(out, indent=2, default=str) + "\n")
    return path
