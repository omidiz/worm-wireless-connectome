#!/usr/bin/env python3
"""Harvest works citing the two anchor papers from OpenAlex and flag candidates.

Anchors (OpenAlex IDs):
  W4388126567  Randi et al. 2023, Nature, doi:10.1038/s41586-023-06683-4
  W4388424601  Ripoll-Sanchez et al. 2023, Neuron, doi:10.1016/j.neuron.2023.09.043
  W7111957106  Ripoll-Sanchez et al. 2022, bioRxiv preprint, doi:10.1101/2022.10.30.514396

Writes results/lit/citing_works.csv with one row per citing work and keyword
flags (X = extrasynaptic/neuromodulatory terms, M = modelling terms,
P = propagation/perturbation/connectome terms). Candidates are rows with M and
(X or P); every row was also screened by title by hand (notes/lit_review.md).

Citation counts change over time, so a re-run on a later date will differ.

    python scripts/lit_citing_works.py
"""

from __future__ import annotations

import csv
import json
import re
import time
import urllib.parse
import urllib.request
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results" / "lit" / "citing_works.csv"
ANCHORS = {"randi2023": "W4388126567", "ripoll2023": "W4388424601", "ripoll2022pre": "W7111957106"}

X = re.compile(r"neuropeptid|peptid|monoamin|extrasynap|wireless|neuromodulat|serotonin|"
               r"dopamin|tyramin|octopamin|volume transmission|neurochemical", re.I)
M = re.compile(r"\bmodel|simulat|predict|dynamical|computational|in silico|inferr|infer\b|"
               r"linear|recurrent|biophysic|emulat|digital twin", re.I)
P = re.compile(r"propagation|stimulat|perturb|optogenet|causal|functional connect|"
               r"whole-brain|connectome", re.I)


def get(url: str) -> dict:
    req = urllib.request.Request(url, headers={"User-Agent": "lit-review-script"})
    for i in range(4):
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                return json.load(r)
        except Exception:  # noqa: BLE001 - retry, then re-raise
            if i == 3:
                raise
            time.sleep(2 * (i + 1))
    raise RuntimeError("unreachable")


def abstract(w: dict) -> str:
    inv = w.get("abstract_inverted_index") or {}
    return " ".join(t for _, t in sorted((p, t) for t, ps in inv.items() for p in ps))


def citing(openalex_id: str) -> list[dict]:
    out, cursor = [], "*"
    while cursor:
        q = urllib.parse.urlencode({"filter": f"cites:{openalex_id}", "per-page": 200, "cursor": cursor})
        d = get(f"https://api.openalex.org/works?{q}")
        out += d["results"]
        cursor = d["meta"].get("next_cursor") if d["results"] else None
    return out


def main() -> None:
    rows: dict[str, dict] = {}
    for name, oid in ANCHORS.items():
        ws = citing(oid)
        print(f"{name}: {len(ws)} citing works")
        for w in ws:
            r = rows.setdefault(w["id"], {"w": w, "cites": set()})
            r["cites"].add(name)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", newline="") as f:
        wr = csv.writer(f)
        wr.writerow(["openalex_id", "year", "type", "title", "doi", "first_author",
                     "venue", "cites", "flag_X", "flag_M", "flag_P", "candidate", "retrieved"])
        for r in sorted(rows.values(), key=lambda r: (-(r["w"]["publication_year"] or 0), r["w"]["title"] or "")):
            w = r["w"]
            text = (w.get("title") or "") + " " + abstract(w)
            x, m, p = bool(X.search(text)), bool(M.search(text)), bool(P.search(text))
            au = w.get("authorships") or []
            venue = ((w.get("primary_location") or {}).get("source") or {}).get("display_name")
            wr.writerow([w["id"].split("/")[-1], w["publication_year"], w["type"], w["title"],
                         w.get("doi"), au[0]["author"]["display_name"] if au else None, venue,
                         ";".join(sorted(r["cites"])), int(x), int(m), int(p),
                         int(m and (x or p)), date.today().isoformat()])
    print(f"unique citing works: {len(rows)}; wrote {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
