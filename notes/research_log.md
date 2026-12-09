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
