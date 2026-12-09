# jobs/

`current.json` is the job the Kaggle runner executes on its next run
(notebooks/kaggle_runner.ipynb -> scripts/kaggle_run.py).

Fields: `name`, `description`, `install` (pip install requirements first),
`continue_on_error`, `steps` (commands run from the repo root; `python` means
the notebook's Python). Every step must take an explicit `--seed`.

Finished jobs are recorded in results/runs/<run_id>/run.json, which includes a
copy of the job, so old job files do not need to be kept.
