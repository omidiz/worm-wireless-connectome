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
