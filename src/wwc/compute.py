"""Compute helpers: use every CPU core, use the GPU when useful, stay reproducible.

Typical use in a script::

    from wwc.compute import parallel_map, torch_device, run_info

    # One task per stimulated neuron / ablation / null sample. Each task gets
    # its own child seed derived from `seed`, so results do not depend on
    # the number of workers or on scheduling order.
    results = parallel_map(simulate_one, neuron_ids, seed=0)

    # Batched linear algebra on the GPU when one works, else on the CPU.
    dev = torch_device()          # None if torch / CUDA is unavailable

Guidelines
- Loops over many independent tasks -> parallel_map (processes, 1 BLAS
  thread each, all cores busy).
- One big matrix operation -> plain numpy/scipy; BLAS uses all cores itself.
- Large batches of the same matrix operation (e.g. thousands of
  simulations of a 300-neuron linear system) -> torch on the GPU, float64.
- Record run_info() in every result file so the device is known.
"""

from __future__ import annotations

import math
import os
import platform
import subprocess
import sys
from importlib import metadata
from pathlib import Path
from typing import Any, Callable, Iterable, Sequence

import numpy as np

ROOT = Path(__file__).resolve().parents[2]


# ---------------------------------------------------------------- CPU ------
def _cgroup_cpu_limit() -> float | None:
    """CPU quota imposed by the container (cgroup v2 or v1), if any."""
    try:
        quota, period = Path("/sys/fs/cgroup/cpu.max").read_text().split()
        if quota != "max":
            return int(quota) / int(period)
    except (OSError, ValueError):
        pass
    try:
        q = int(Path("/sys/fs/cgroup/cpu/cpu.cfs_quota_us").read_text())
        p = int(Path("/sys/fs/cgroup/cpu/cpu.cfs_period_us").read_text())
        if q > 0 and p > 0:
            return q / p
    except (OSError, ValueError):
        pass
    return None


def n_cpus() -> int:
    """Number of CPU cores this process may actually use.

    Takes the minimum of the CPU affinity mask and the container's cgroup
    quota (os.cpu_count() alone can report the host's cores, not ours).
    Override with the environment variable WWC_N_JOBS.
    """
    if os.environ.get("WWC_N_JOBS"):
        return max(1, int(os.environ["WWC_N_JOBS"]))
    try:
        n = len(os.sched_getaffinity(0))
    except AttributeError:
        n = os.cpu_count() or 1
    limit = _cgroup_cpu_limit()
    if limit is not None:
        n = min(n, max(1, math.floor(limit)))
    return max(1, n)


def task_seeds(seed: int, n: int) -> list[np.random.SeedSequence]:
    """Independent, reproducible child seeds, one per task."""
    return np.random.SeedSequence(seed).spawn(n)


def _call_with_rng(func: Callable, item: Any, ss: np.random.SeedSequence | None):
    if ss is None:
        return func(item)
    return func(item, np.random.default_rng(ss))


def parallel_map(
    func: Callable,
    items: Sequence | Iterable,
    seed: int | None = None,
    n_jobs: int | None = None,
    verbose: int = 0,
) -> list:
    """Run func over items on all cores, results in input order.

    - seed=None: calls func(item).
    - seed=int:  calls func(item, rng) with a per-task numpy Generator from
      SeedSequence(seed).spawn(len(items)); identical results for any n_jobs.

    Workers are separate processes (joblib/loky), each limited to one BLAS
    thread so the cores are not oversubscribed. func must be importable
    (defined at module level in src/ or in the script).
    """
    from joblib import Parallel, delayed, parallel_config

    items = list(items)
    seeds = task_seeds(seed, len(items)) if seed is not None else [None] * len(items)
    n_jobs = n_jobs or n_cpus()
    if n_jobs == 1:
        from threadpoolctl import threadpool_limits

        with threadpool_limits(limits=1):
            return [_call_with_rng(func, it, ss) for it, ss in zip(items, seeds)]
    with parallel_config(backend="loky", inner_max_num_threads=1):
        return Parallel(n_jobs=n_jobs, verbose=verbose)(
            delayed(_call_with_rng)(func, it, ss) for it, ss in zip(items, seeds)
        )


# ---------------------------------------------------------------- GPU ------
_DEVICE_CACHE: dict[str, Any] = {}


def torch_device(prefer_gpu: bool = True):
    """Return a working torch.device ('cuda' or 'cpu'), or None without torch.

    The GPU is only returned after a small float64 test computation succeeds
    on it (some Kaggle GPUs are not supported by every torch build). Set
    WWC_DEVICE=cpu to force the CPU.
    """
    key = f"{prefer_gpu}-{os.environ.get('WWC_DEVICE', '')}"
    if key in _DEVICE_CACHE:
        return _DEVICE_CACHE[key]
    try:
        import torch
    except ImportError:
        _DEVICE_CACHE[key] = None
        return None
    dev = torch.device("cpu")
    if prefer_gpu and os.environ.get("WWC_DEVICE", "").lower() != "cpu":
        try:
            if torch.cuda.is_available():
                x = torch.ones(8, 8, dtype=torch.float64, device="cuda")
                if float((x @ x).sum().item()) == 512.0:
                    dev = torch.device("cuda")
        except Exception as e:  # noqa: BLE001 - any CUDA failure -> CPU
            print(f"[wwc.compute] GPU present but unusable, using CPU: {e}", file=sys.stderr)
    torch.set_num_threads(n_cpus())
    _DEVICE_CACHE[key] = dev
    return dev


def seed_everything(seed: int) -> np.random.Generator:
    """Seed numpy, python and torch (if installed); return a numpy Generator."""
    import random

    # Needed for deterministic cuBLAS; must be set before CUDA is initialised.
    os.environ.setdefault("CUBLAS_WORKSPACE_CONFIG", ":4096:8")
    random.seed(seed)
    np.random.seed(seed)  # legacy API, for third-party code
    try:
        import torch

        torch.manual_seed(seed)
        torch.use_deterministic_algorithms(True, warn_only=True)
    except ImportError:
        pass
    return np.random.default_rng(seed)


# ------------------------------------------------------------ metadata -----
def _version(pkg: str) -> str | None:
    try:
        return metadata.version(pkg)
    except metadata.PackageNotFoundError:
        return None


def git_commit() -> str | None:
    try:
        return subprocess.run(
            ["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True,
            text=True, check=True,
        ).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return None


def run_info() -> dict:
    """Where and with what a result was computed. Store it with every result."""
    info: dict[str, Any] = {
        "python": sys.version.split()[0],
        "platform": platform.platform(),
        "cpus_used": n_cpus(),
        "cpu_count_reported": os.cpu_count(),
        "kaggle": bool(os.environ.get("KAGGLE_KERNEL_RUN_TYPE")),
        "git_commit": git_commit(),
        "packages": {
            p: _version(p)
            for p in ["numpy", "scipy", "pandas", "networkx", "scikit-learn",
                      "joblib", "torch"]
        },
        "device": None,
        "gpu_name": None,
    }
    dev = torch_device()
    if dev is not None:
        info["device"] = str(dev)
        if dev.type == "cuda":
            import torch

            info["gpu_name"] = torch.cuda.get_device_name(0)
            info["gpu_count"] = torch.cuda.device_count()
            info["cuda"] = torch.version.cuda
    return info
