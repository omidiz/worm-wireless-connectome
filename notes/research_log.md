# Research log

One entry per work phase, newest at the bottom. Each entry has:
what was done, exact commands (with seeds), results with numbers,
open questions, next step, and the commit hash.

---

## 2026-12-09 - Phase 0: project setup

**What was done**
- Created repository layout (data/, scripts/, src/, notebooks/,
  results/figures/, notes/, paper/), CLAUDE.md, .gitignore, requirements.txt.
- Added scripts/download_data.py with an empty, verified-only source registry.
- Checked that all pins in requirements.txt install together
  (Python 3.13, fresh venv) and import without errors.

**Commands**
- `pip install -r requirements.txt` (sanity check of pins; no seed needed)

**Results**
- None (no research done yet).

**Open questions**
- Python version on Kaggle notebooks: several pins require Python >= 3.12.
- Exact download URLs and file formats for the three core datasets.

**Next step**
- Phase 1: open the three core papers, verify DOIs and data URLs, fill in
  scripts/download_data.py, download and inspect the data.

---

## 2026-12-09 - Phase 0b: Kaggle runner and compute helpers

**What was done**
- Added src/wwc (compute.py: n_cpus, parallel_map, torch_device,
  seed_everything, run_info; io.py: results_dir, write_json with
  provenance), pyproject.toml, scripts/kaggle_run.py,
  scripts/smoke_test.py, notebooks/kaggle_runner.ipynb, jobs/current.json.
- Local tests of the runner against a local bare git remote (not GitHub):
  normal run; remote changed during run (pull --rebase worked); 50 MB file
  (excluded, listed in run.json); failing step (later steps skipped, exit
  code 1, logs still pushed). Token string never appeared in any file.

**Commands**
- `python scripts/kaggle_run.py --branch claude/ecstatic-cray-l3jkyz` (local copy, local remote)
- `python scripts/smoke_test.py --seed 0`

**Results (this container, not Kaggle; infrastructure only)**
- 4 usable cores; 64 eigenvalue tasks (300x300): serial 1.86 s, 4 workers
  0.71 s (2.6x); serial and parallel outputs identical.
- No GPU here; GPU path untested until the first Kaggle run.

**Open questions**
- Kaggle Python version vs. pins (numpy 2.5.5 needs >= 3.12).
- Whether Kaggle's GPU passes the torch_device() test.

**Next step**
- User runs the smoke-test job on Kaggle (GPU on) to validate the pipeline.
- Phase 1: literature / novelty check.

---

## 2026-12-09 - Phase 1: novelty check (literature)

**What was done**
- Harvested all works citing Randi 2023 and Ripoll-Sanchez 2023 (+ preprint)
  from OpenAlex; keyword-flagged and hand-screened all titles.
- Keyword searches: OpenAlex (6 queries), Europe PMC (4), arXiv (2), PubMed
  abstracts; lab-by-lab screen (Leifer, Schafer, Beets, Zimmer; 2023-2026).
- Read full texts of Randi 2023, Ripoll-Sanchez 2023, Creamer 2024,
  Dvali 2025, Sunil 2026, Reyner-Fuentes 2026, Li 2026, Kinger 2026,
  Ortega de Farias 2025; abstracts for the rest. Wrote notes/lit_review.md.

**Commands**
- `python scripts/lit_citing_works.py` (network only, no randomness;
  output results/lit/citing_works.csv, retrieved 2026-12-09)

**Results**
- 320 unique citing works (189 cite Randi, 184 Ripoll-Sanchez, 21 the
  preprint); 111 keyword candidates.
- Closest prior work: Creamer, Leifer & Pillow 2024 (bioRxiv, unreviewed):
  wired-connectome-constrained LDS reaches relative correlation 0.92
  (model-data STAM r = 0.15 vs. train-test r = 0.16); an all-to-all model
  does not improve on average but improves on 56 extrasynaptic pairs
  (p = 0.011). They never use the neuropeptide connectome itself.
- Randi 2023: anatomy-model R^2 < 0; 53 unc-31-dependent candidate pairs.
- No paper found that adds the Ripoll-Sanchez peptide layer to a dynamical
  model and tests it on held-out atlas data, ablates peptide-receptor
  couples, or uses unc-31 data as a model control.
- Blocked hosts: scholar.google.com (403), www.biorxiv.org (403);
  Semantic Scholar API rate-limited (429); Europe PMC intermittent 503.

**Open questions**
- Which sharpened question (lit_review.md, Verdict) to adopt (user decision).
- Sale 2026 and Lee 2026 full texts unread (bioRxiv blocked).
- Where the atlas data live (OSF E2SYT vs DANDI 001075) and whether the
  unc-31 recordings are included.

**Next step**
- User chooses the question; then Phase 2: verify data URLs, fill
  scripts/download_data.py, reproduce the Creamer 2024 baseline on Kaggle.
