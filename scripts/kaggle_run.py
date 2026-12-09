#!/usr/bin/env python3
"""Run a job (a list of commands) on Kaggle and push its results to GitHub.

Called by notebooks/kaggle_runner.ipynb from the root of a fresh clone:

    python scripts/kaggle_run.py --job jobs/current.json --branch <branch>

What it does
1. Installs requirements.txt and this package (src/wwc) unless the job says
   "install": false.
2. Runs each step of the job from the repository root, streaming its output
   to the notebook and to results/runs/<run_id>/log.txt.
3. After every step, commits results/ (results of the steps + the run record)
   and pushes to <branch>, so a session that is killed later still leaves
   its finished steps on GitHub.
4. Files larger than --max-file-mb are not committed (GitHub rejects files
   over 100 MB); they stay in the Kaggle notebook output and are listed in
   run.json.

Job file (JSON):
    {
      "name": "smoke-test",
      "description": "why this job is run",
      "install": true,
      "continue_on_error": false,
      "steps": ["python scripts/smoke_test.py --seed 0"]
    }

Push credentials: a GitHub token in the environment variable GH_PUSH_TOKEN
(the notebook reads it from Kaggle Secrets). The token is never printed.
Commit identity: GIT_AUTHOR_NAME / GIT_AUTHOR_EMAIL / GIT_COMMITTER_NAME /
GIT_COMMITTER_EMAIL, set in the notebook.

Standard library only: it must run before requirements are installed.
"""

from __future__ import annotations

import argparse
import base64
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TOKEN_ENV = "GH_PUSH_TOKEN"


def utcnow() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def redact(text: str) -> str:
    tok = os.environ.get(TOKEN_ENV)
    if tok:
        text = text.replace(tok, "***")
        text = text.replace(base64.b64encode(f"x-access-token:{tok}".encode()).decode(), "***")
    return text


class Runner:
    def __init__(self, args: argparse.Namespace):
        self.args = args
        self.job = json.loads((ROOT / args.job).read_text())
        slug = re.sub(r"[^A-Za-z0-9_-]+", "-", self.job.get("name", "job")).strip("-")
        self.run_id = datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S") + "_" + slug
        self.run_dir = ROOT / "results" / "runs" / self.run_id
        self.run_dir.mkdir(parents=True, exist_ok=True)
        self.log = (self.run_dir / "log.txt").open("a", encoding="utf-8")
        self.record = {
            "run_id": self.run_id,
            "job_file": args.job,
            "job": self.job,
            "branch": args.branch,
            "code_commit": self.git("rev-parse", "HEAD").stdout.strip(),
            "started_utc": utcnow(),
            "finished_utc": None,
            "status": "running",
            "environment": self.environment(),
            "steps": [],
            "not_committed_large_files": [],
            "push": [],
        }
        self.save_record()

    # ------------------------------------------------------------ utils --
    def say(self, msg: str) -> None:
        line = f"[kaggle_run {utcnow()}] {msg}"
        print(line, flush=True)
        self.log.write(line + "\n")
        self.log.flush()

    def git(self, *a: str, check: bool = True, extra: list[str] | None = None):
        cmd = ["git", *(extra or []), *a]
        p = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True,
                           env={**os.environ, "GIT_TERMINAL_PROMPT": "0"})
        if check and p.returncode != 0:
            raise RuntimeError(f"git {a[0]} failed: {redact(p.stderr.strip())}")
        return p

    def environment(self) -> dict:
        env = {
            "python": sys.version.split()[0],
            "executable": sys.executable,
            "cpu_count_reported": os.cpu_count(),
            "kaggle_run_type": os.environ.get("KAGGLE_KERNEL_RUN_TYPE"),
            "gpus": None,
        }
        try:
            env["cpus_affinity"] = len(os.sched_getaffinity(0))
        except AttributeError:
            pass
        if shutil.which("nvidia-smi"):
            p = subprocess.run(
                ["nvidia-smi", "--query-gpu=name,memory.total,driver_version",
                 "--format=csv,noheader"], capture_output=True, text=True)
            env["gpus"] = [l.strip() for l in p.stdout.splitlines() if l.strip()]
        return env

    def save_record(self) -> None:
        (self.run_dir / "run.json").write_text(json.dumps(self.record, indent=2) + "\n")

    # ------------------------------------------------------------ steps --
    def run_step(self, cmd: str, kind: str = "step") -> int:
        argv = shlex.split(cmd)
        if argv and argv[0] in ("python", "python3"):
            argv[0] = sys.executable
        entry = {"kind": kind, "command": cmd, "started_utc": utcnow()}
        self.record["steps"].append(entry)
        self.save_record()
        self.say(f"$ {cmd}")
        env = {**os.environ, "PYTHONHASHSEED": "0", "MPLBACKEND": "Agg",
               "PYTHONUNBUFFERED": "1"}
        env.pop(TOKEN_ENV, None)  # steps never see the push token
        t0 = time.perf_counter()
        proc = subprocess.Popen(argv, cwd=ROOT, env=env, stdout=subprocess.PIPE,
                                stderr=subprocess.STDOUT, text=True, bufsize=1)
        assert proc.stdout is not None
        for line in proc.stdout:
            print(line, end="", flush=True)
            self.log.write(line)
        self.log.flush()
        rc = proc.wait()
        entry.update(exit_code=rc, seconds=round(time.perf_counter() - t0, 2),
                     finished_utc=utcnow())
        self.say(f"exit code {rc} after {entry['seconds']} s")
        self.save_record()
        return rc

    def install(self) -> int:
        rc = self.run_step(f"{sys.executable} -m pip install -q -r requirements.txt", "install")
        if rc == 0:
            rc = self.run_step(f"{sys.executable} -m pip install -q --no-deps -e .", "install")
        freeze = subprocess.run([sys.executable, "-m", "pip", "freeze"],
                                capture_output=True, text=True).stdout
        (self.run_dir / "pip_freeze.txt").write_text(freeze)
        return rc

    # ------------------------------------------------------ commit/push --
    def commit_and_push(self, message: str) -> None:
        # Decide which changed files under results/ are small enough to commit.
        limit = self.args.max_file_mb * 1024 * 1024
        status = self.git("status", "--porcelain", "-uall", "--", "results").stdout
        small, large = [], []
        for line in status.splitlines():
            path = line[3:].strip().strip('"')
            if " -> " in path:
                path = path.split(" -> ", 1)[1]
            f = ROOT / path
            if f.is_file() and f.stat().st_size > limit:
                large.append(path)
            else:
                small.append(path)
        for p in large:
            if p not in self.record["not_committed_large_files"]:
                self.record["not_committed_large_files"].append(p)
                self.say(f"NOT committed (> {self.args.max_file_mb} MB): {p}")
        self.save_record()
        self.log.flush()

        run_rel = str(self.run_dir.relative_to(ROOT))
        to_add = sorted(set(small) | {f"{run_rel}/run.json", f"{run_rel}/log.txt"})
        to_add = [p for p in to_add if (ROOT / p).exists()]
        if to_add:
            self.git("add", "--", *to_add)
        if self.git("diff", "--cached", "--quiet", check=False).returncode == 0:
            self.say("nothing new to commit")
            return
        self.git("commit", "-q", "-m", message)

        if self.args.no_push:
            self.say("--no-push: committed locally only")
            return
        token = os.environ.get(TOKEN_ENV)
        if not token:
            raise RuntimeError(f"{TOKEN_ENV} is not set; cannot push. Add the Kaggle secret.")
        header = base64.b64encode(f"x-access-token:{token}".encode()).decode()
        auth = ["-c", f"http.https://github.com/.extraheader=AUTHORIZATION: basic {header}"]
        branch = self.args.branch
        last_err = ""
        for attempt, wait in enumerate([0, 2, 4, 8, 16], start=1):
            time.sleep(wait)
            pull = self.git("pull", "--rebase", "-q", "origin", branch, check=False, extra=auth)
            if pull.returncode != 0:
                self.git("rebase", "--abort", check=False)
                last_err = redact(pull.stderr.strip())
                self.say(f"pull --rebase failed (attempt {attempt}): {last_err}")
                continue
            push = self.git("push", "-q", "origin", f"HEAD:{branch}", check=False, extra=auth)
            if push.returncode == 0:
                sha = self.git("rev-parse", "--short", "HEAD").stdout.strip()
                self.say(f"pushed {sha} to {branch}")
                self.record["push"].append({"utc": utcnow(), "commit": sha, "ok": True})
                return
            last_err = redact(push.stderr.strip())
            self.say(f"push failed (attempt {attempt}): {last_err}")
        self.record["push"].append({"utc": utcnow(), "ok": False, "error": last_err})
        raise RuntimeError(f"could not push to {branch}: {last_err}")

    # -------------------------------------------------------------- main --
    def run(self) -> int:
        self.say(f"run {self.run_id} on commit {self.record['code_commit'][:10]}")
        self.say(f"environment: {json.dumps(self.record['environment'])}")
        failed = False
        try:
            if self.job.get("install", True) and not self.args.skip_install:
                if self.install() != 0:
                    failed = True
                    self.say("install failed; not running the job steps")
            steps = [] if failed else self.job["steps"]
            for i, cmd in enumerate(steps, start=1):
                rc = self.run_step(cmd)
                ok = rc == 0
                failed |= not ok
                self.commit_and_push(
                    f"Kaggle run {self.run_id}: step {i}/{len(steps)} "
                    f"{'ok' if ok else f'FAILED (exit {rc})'}"
                )
                if not ok and not self.job.get("continue_on_error", False):
                    self.say("stopping after failed step")
                    break
        except Exception as e:  # noqa: BLE001 - record any crash, then re-raise
            failed = True
            self.record["error"] = redact(str(e))
            self.say(f"ERROR: {redact(str(e))}")
            raise
        finally:
            self.record["status"] = "failed" if failed else "succeeded"
            self.record["finished_utc"] = utcnow()
            self.save_record()
            try:
                self.commit_and_push(f"Kaggle run {self.run_id}: {self.record['status']}")
            except Exception as e:  # noqa: BLE001
                self.say(f"final push failed: {redact(str(e))}")
                failed = True
            self.log.close()
        print(f"\nRun {self.run_id}: {self.record['status']}")
        print(f"Record: results/runs/{self.run_id}/run.json")
        return 1 if failed else 0


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--job", default="jobs/current.json")
    ap.add_argument("--branch", required=True, help="branch to push results to")
    ap.add_argument("--max-file-mb", type=float, default=45.0)
    ap.add_argument("--skip-install", action="store_true")
    ap.add_argument("--no-push", action="store_true", help="commit locally, do not push")
    sys.exit(Runner(ap.parse_args()).run())


if __name__ == "__main__":
    main()
