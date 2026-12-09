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

## Folder layout

```
data/              raw downloads (gitignored; rebuilt by scripts/download_data.py)
  raw/<source>/    one folder per registered source
  MANIFEST.json    URLs, DOIs and SHA-256 of downloaded files
scripts/           runnable entry points (download, preprocess, simulate, evaluate)
  download_data.py the only way data enter the project
src/               reusable code (loading, models, simulation, metrics, nulls)
notebooks/         Kaggle / exploratory notebooks; they call src/ and scripts/
results/           small result tables (csv/json) kept in git
  figures/         figures produced by scripts
notes/
  lit_review.md    papers read, each with an opened DOI/link
  research_log.md  per-phase log: what, exact commands, numbers, next step
  decisions.md     analysis decisions and why
paper/             manuscript draft
requirements.txt   pinned Python dependencies
```

Conventions:
- Scripts take a `--seed` argument (default fixed, e.g. 0) and write outputs
  under results/ with the seed in the filename or metadata.
- Figures are produced only by scripts, never edited by hand.
- Large outputs (.npy, .npz, .h5, .pkl, ...) are gitignored; small tables and
  figures are committed.

## How to run

Locally:

```bash
pip install -r requirements.txt
python scripts/download_data.py          # all sources; --list, --only NAME
python scripts/<step>.py --seed 0        # each analysis step
```

On Kaggle (Notebook with Internet enabled in the notebook settings):

```python
!git clone https://github.com/omidiz/worm-wireless-connectome.git
%cd worm-wireless-connectome
!python --version                    # several pins need Python >= 3.12
!pip install -q -r requirements.txt
!python scripts/download_data.py
!python scripts/<step>.py --seed 0
```

- Kaggle's file system is temporary: copy results you need into the repo
  (results/) and commit, or save them as a Kaggle output/dataset.
- If a pinned version cannot be installed on Kaggle, change the pin in
  requirements.txt and record the reason in notes/decisions.md.

## Status

Phase 0 (setup) done. Research has not started. See notes/research_log.md.
