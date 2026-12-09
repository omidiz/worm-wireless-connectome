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

## 2026-12-09 - All computation on Kaggle; results returned via git
- Decision: Claude Code only writes code and runs second-scale checks. Jobs
  are listed in jobs/current.json and run on Kaggle by
  notebooks/kaggle_runner.ipynb -> scripts/kaggle_run.py, which pushes
  results/ to the working branch after every step.
- Reason: keep Claude Code usage low (user request); Kaggle provides 4 CPU
  cores and a GPU.
- Details: push auth via a fine-grained token in Kaggle Secrets
  (GITHUB_TOKEN), passed as an HTTP header, never printed, hidden from job
  steps. Files > 45 MB are not committed (GitHub limit 100 MB).

## 2026-12-09 - Parallelism and GPU policy
- Independent tasks -> joblib/loky processes, one per core, 1 BLAS thread
  each; seeds from SeedSequence(seed).spawn(n) so results do not depend on
  the number of workers (verified: identical serial vs 4-worker output).
- Batched linear algebra -> torch on GPU in float64, used only after a test
  computation succeeds on the GPU; otherwise numpy on CPU.
- torch is not pinned: Kaggle's preinstalled CUDA-matched build is used and
  its version is recorded in each result's provenance.
- The CPU baseline in smoke_test.py uses numpy, not torch-CPU: the
  MKL-based torch CPU wheel hung in batched torch.linalg.solve in a local
  test (repeated "oneMKL ERROR ... DLASWP").

## 2026-12-09 - Research question to be sharpened (PROPOSED, awaiting user)
- Finding: the naive question ("does adding the peptide layer improve overall
  prediction?") is close to Creamer et al. 2024's all-to-all test, which was
  null on average; the aggregate peptide network has density 0.34-0.44.
- Proposal: (1) specificity of the peptide prior vs density-matched nulls,
  (2) WT vs unc-31 double dissociation, (3) couple-level and diffusion-range
  ablations. See notes/lit_review.md, Verdict.
- Baseline to reproduce first: Creamer et al. 2024 connectome-constrained LDS.
