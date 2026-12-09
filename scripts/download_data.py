#!/usr/bin/env python3
"""Download all raw data for the project into data/raw/.

Every dataset used in the project must be listed in SOURCES below, so that
data/ can be deleted and rebuilt from scratch with:

    python scripts/download_data.py            # download everything
    python scripts/download_data.py --list     # show the registry
    python scripts/download_data.py --only NAME [NAME ...]

Rules (see CLAUDE.md):
- A source is only added after its URL has been opened and checked by hand;
  the paper DOI it comes from goes in the "doi" field.
- After the first successful download, paste the printed SHA-256 into the
  "sha256" field so later downloads are verified byte for byte.
- If a download fails, the script stops and names the host. It never falls
  back to synthetic or substitute data.

The registry is empty on purpose: the sources are filled in during the first
research phase, once each URL has been verified.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlparse

import requests

ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "data" / "raw"
MANIFEST = ROOT / "data" / "MANIFEST.json"

# Each entry:
#   "name": {
#       "url": "https://...",          # direct download link, opened and checked
#       "filename": "file.ext",        # saved as data/raw/<name>/<filename>
#       "doi": "10.xxxx/...",          # paper the data belongs to
#       "description": "...",
#       "sha256": None,                # fill in after first verified download
#   }
SOURCES: dict[str, dict] = {}


def sha256sum(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def download(name: str, src: dict, force: bool) -> dict:
    out_dir = RAW_DIR / name
    out_dir.mkdir(parents=True, exist_ok=True)
    out = out_dir / src["filename"]
    host = urlparse(src["url"]).hostname

    if out.exists() and not force:
        print(f"[skip] {name}: {out.relative_to(ROOT)} exists")
    else:
        print(f"[get ] {name}: {src['url']}")
        tmp = out.with_suffix(out.suffix + ".part")
        try:
            with requests.get(src["url"], stream=True, timeout=60) as r:
                r.raise_for_status()
                with tmp.open("wb") as f:
                    for chunk in r.iter_content(chunk_size=1 << 20):
                        f.write(chunk)
        except requests.RequestException as e:
            tmp.unlink(missing_ok=True)
            sys.exit(
                f"\nDOWNLOAD FAILED for '{name}' from host '{host}'.\n"
                f"Error: {e}\n"
                "Stopping. Do not substitute other data; report this host."
            )
        tmp.rename(out)

    digest = sha256sum(out)
    expected = src.get("sha256")
    if expected and digest != expected:
        sys.exit(
            f"\nCHECKSUM MISMATCH for '{name}' ({out}).\n"
            f"expected {expected}\n"
            f"got      {digest}\n"
            "Stopping. The upstream file may have changed; investigate first."
        )
    if not expected:
        print(f"       sha256 (record this in SOURCES): {digest}")

    return {
        "name": name,
        "url": src["url"],
        "doi": src.get("doi"),
        "path": str(out.relative_to(ROOT)),
        "sha256": digest,
        "bytes": out.stat().st_size,
    }


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("--only", nargs="+", metavar="NAME", help="download only these")
    p.add_argument("--force", action="store_true", help="re-download existing files")
    p.add_argument("--list", action="store_true", help="list registered sources")
    args = p.parse_args()

    if not SOURCES:
        sys.exit(
            "No data sources registered yet in scripts/download_data.py.\n"
            "Add each source after verifying its URL (see CLAUDE.md)."
        )

    if args.list:
        for name, src in SOURCES.items():
            print(f"{name:30s} {src['url']}  doi:{src.get('doi')}")
        return

    names = args.only or list(SOURCES)
    unknown = [n for n in names if n not in SOURCES]
    if unknown:
        sys.exit(f"Unknown source(s): {unknown}. Known: {list(SOURCES)}")

    entries = [download(n, SOURCES[n], args.force) for n in names]

    manifest = {}
    if MANIFEST.exists():
        manifest = json.loads(MANIFEST.read_text())
    manifest.setdefault("files", {})
    for e in entries:
        manifest["files"][e["name"]] = e
    manifest["updated_utc"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
    MANIFEST.write_text(json.dumps(manifest, indent=2) + "\n")
    print(f"\nWrote {MANIFEST.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
