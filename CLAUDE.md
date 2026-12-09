# CLAUDE.md - worm-wireless-connectome

## Goal and research question

**Question:** Does the "wireless" neuropeptide connectome of *C. elegans*
improve prediction of measured signal propagation beyond the wired
(chemical synapse + gap junction) connectome?

**Data**
- Wired connectome: Cook et al. 2019 and/or Witvliet et al. 2021.
- Neuropeptide ("wireless") connectome: Ripoll-Sánchez et al., *Neuron* 2023.
- Measured signal propagation atlas: Randi et al., *Nature* 2023.

(DOIs and data URLs are verified and recorded in notes/lit_review.md and
scripts/download_data.py; nothing is cited before its link has been opened.)

**Approach**
1. Build network models of the nervous system from the wired connectome,
   with and without an added neuropeptide layer.
2. Simulate stimulation of each neuron and predict the responses of the others.
3. Compare predictions with the measured responses in the signal propagation
   atlas.
4. Ablate individual peptide-receptor pairs to find which ones carry the
   improvement (if any).

**Compute:** Kaggle Notebooks.

## Rules

1. **No invented content.** Never invent data, numbers, results or citations.
   If a download fails or a host is blocked, stop and tell the user which
   host. Do not substitute synthetic data unless the user asks for it.
2. **Citations.** Every cited paper must have a DOI or an arXiv/bioRxiv link
   that was actually opened. Mark preprints as **[preprint, unreviewed]**.
3. **Reproducibility.** Every result must be reproducible from a script with a
   fixed random seed. Record the exact command in notes/research_log.md.
4. **Nulls and held-out data.** Compare every model against null models
   (e.g. shuffled / degree-preserving rewired connectomes, shuffled
   peptide-receptor assignments). Whenever parameters are added or fitted,
   evaluate on held-out data (e.g. held-out stimulated neurons or held-out
   pairs), never only on the data used for fitting.
5. **End of each work phase:** update notes/research_log.md (what was done,
   results with numbers, open questions, next step), then commit and push.
6. **Language.** Explain reasoning and results to the user in Persian. Keep
   code, comments, notes and the paper in English.
7. **All computation runs on Kaggle, not in the Claude Code session.** Claude
   Code writes code, job files and notes; it may run only quick checks
   (syntax, imports, a few-second test on toy input). Real runs go through
   jobs/current.json and the Kaggle runner; Claude reads the results from
   GitHub (results/runs/<run_id>/).
8. **Use the hardware fully.** Loops over independent tasks (stimulated
   neurons, ablations, null samples, folds) use `wwc.compute.parallel_map`
   (all CPU cores, per-task seeds). Large batches of the same linear algebra
   use torch on `wwc.compute.torch_device()` (GPU if usable, float64).
   Every result file stores `run_info()` (device, cores, versions, commit).

## Folder layout

```
data/              raw downloads (gitignored; rebuilt by scripts/download_data.py)
  raw/<source>/    one folder per registered source
  MANIFEST.json    URLs, DOIs and SHA-256 of downloaded files
scripts/           runnable entry points (download, preprocess, simulate, evaluate)
  download_data.py the only way data enter the project
  kaggle_run.py    runs jobs/current.json on Kaggle, pushes results to GitHub
  smoke_test.py    checks cores, parallel speed-up, reproducibility, GPU
src/wwc/           reusable package (pip install -e .)
  compute.py       n_cpus, parallel_map, torch_device, seed_everything, run_info
  io.py            results_dir, write_json (adds provenance to every result)
jobs/current.json  the job the next Kaggle run executes
notebooks/
  kaggle_runner.ipynb  thin Kaggle bootstrap: clone, run job, push results
results/           small result tables (csv/json) kept in git
  runs/<run_id>/   per Kaggle run: run.json (job, commit, env, steps, exit
                   codes, timings), log.txt, pip_freeze.txt
  figures/         figures produced by scripts
notes/
  lit_review.md    papers read, each with an opened DOI/link
  research_log.md  per-phase log: what, exact commands, numbers, next step
  decisions.md     analysis decisions and why
paper/             manuscript draft
requirements.txt   pinned Python dependencies (torch: Kaggle's preinstalled build)
pyproject.toml     makes src/wwc installable
```

Conventions:
- Scripts take a `--seed` argument (default fixed, e.g. 0) and write outputs
  under results/ with the seed in the filename or metadata.
- Figures are produced only by scripts, never edited by hand.
- Large outputs (.npy, .npz, .h5, .pkl, ...) are gitignored; small tables and
  figures are committed.

## How to run

### Kaggle workflow (all real computation)

1. Claude writes/updates scripts and sets the job in `jobs/current.json`
   (name, description, steps; every step has an explicit `--seed`), commits
   and pushes to the working branch.
2. The user opens the Kaggle notebook (imported from
   `notebooks/kaggle_runner.ipynb`) and clicks *Save Version -> Save & Run
   All (Commit)*. It runs in the background (browser can be closed).
3. The notebook clones the branch and runs `scripts/kaggle_run.py`, which:
   installs requirements + `src/wwc`, runs each step, and after **every**
   step commits `results/` and pushes to the same branch (pull --rebase,
   retries). Files > 45 MB are not committed; they stay in the Kaggle
   notebook output and are listed in run.json.
4. Claude fetches the branch (`git fetch origin <branch> && git merge
   --no-edit FETCH_HEAD`), reads `results/runs/<run_id>/run.json`,
   `log.txt` and the result files, and records the run in
   notes/research_log.md.

One-time Kaggle setup:
- Notebook settings: Internet on; Accelerator GPU only for jobs that need it
  (saves GPU quota).
- GitHub fine-grained token: repository access = this repository only,
  permission *Contents: Read and write*. Store it as a Kaggle Secret named
  `GITHUB_TOKEN` and attach it to the notebook. The runner never prints it
  and the job steps never see it.
- Kaggle's "Link to GitHub" is only for importing/saving the notebook file;
  pushing results needs the token above.

### Local checks only (Claude Code session)

```bash
pip install -r requirements.txt && pip install -e . --no-deps
python scripts/smoke_test.py --seed 0                       # seconds
python scripts/kaggle_run.py --branch X --no-push --skip-install  # dry run
```

## Status

Phase 1 (novelty check) done; see notes/lit_review.md (Verdict). Next: user picks the sharpened question, then Phase 2 (data + Creamer 2024 baseline). See notes/research_log.md.
