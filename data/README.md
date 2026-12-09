# data/

Everything in this folder except this file is gitignored.
Re-create it with:

    python scripts/download_data.py

Each download is checked against the SHA-256 recorded in
scripts/download_data.py, and a manifest is written to data/MANIFEST.json.
