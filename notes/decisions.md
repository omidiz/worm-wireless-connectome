# Decisions

One entry per decision that affects results: date, decision, alternatives
considered, reason, and what would make us revisit it.

---

## 2026-12-09 - Data are never committed
- Decision: data/ is gitignored; all data come from scripts/download_data.py
  with recorded SHA-256 checksums.
- Reason: reproducibility and repository size.

## 2026-12-09 - Pinned dependency versions
- Decision: pin latest PyPI releases as of 2026-12-09 (see requirements.txt).
- Alternative: rely on Kaggle's preinstalled packages (not reproducible).
- Revisit if: Kaggle's Python is < 3.12 or the pins conflict with its image.
