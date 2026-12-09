#!/usr/bin/env python3
"""Check the compute environment (CPU cores, parallelism, GPU, reproducibility).

This is an infrastructure test, not research: it uses random matrices only to
time the hardware. Output: results/smoke_test/smoke_test.json

    python scripts/smoke_test.py --seed 0
"""

from __future__ import annotations

import argparse
import time

import numpy as np

from wwc.compute import n_cpus, parallel_map, run_info, seed_everything, torch_device
from wwc.io import results_dir, write_json

N = 300  # roughly the number of neurons in the C. elegans hermaphrodite


def cpu_task(_item, rng: np.random.Generator) -> float:
    """CPU-bound work of realistic size: spectrum of a random N x N matrix."""
    a = rng.standard_normal((N, N))
    return float(np.abs(np.linalg.eigvals(a)).max())


def time_parallel(n_tasks: int, n_jobs: int, seed: int) -> tuple[float, list]:
    t0 = time.perf_counter()
    out = parallel_map(cpu_task, range(n_tasks), seed=seed, n_jobs=n_jobs)
    return time.perf_counter() - t0, out


def gpu_benchmark(seed: int) -> dict:
    """Batched linear solves: numpy on the CPU vs torch on the GPU (float64).

    The CPU baseline uses numpy (our CPU code path), not torch-CPU, whose
    batched solver hung in a local test with the MKL-based CPU wheel.
    """
    rng = np.random.default_rng(seed)
    a = rng.standard_normal((256, N, N))
    b = rng.standard_normal((256, N, 1))

    t0 = time.perf_counter()
    x_cpu = np.linalg.solve(a, b)
    res: dict = {"batched_solve_256x300x300_numpy_cpu_s": time.perf_counter() - t0}

    dev = torch_device()
    res["torch"] = dev is not None
    res["device"] = str(dev) if dev is not None else None
    if dev is None or dev.type != "cuda":
        return res
    import torch

    ta = torch.from_numpy(a).to(dev)
    tb = torch.from_numpy(b).to(dev)
    torch.linalg.solve(ta, tb)  # warm-up
    torch.cuda.synchronize()
    t0 = time.perf_counter()
    x_gpu = torch.linalg.solve(ta, tb)
    torch.cuda.synchronize()
    t_gpu = time.perf_counter() - t0
    res["batched_solve_256x300x300_torch_gpu_s"] = t_gpu
    res["gpu_speedup_vs_numpy"] = res["batched_solve_256x300x300_numpy_cpu_s"] / t_gpu
    res["max_abs_diff_gpu_vs_cpu"] = float(np.abs(x_gpu.cpu().numpy() - x_cpu).max())
    return res


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--tasks", type=int, default=64)
    args = ap.parse_args()
    seed_everything(args.seed)

    cores = n_cpus()
    print(f"cores usable: {cores}")
    t1, out1 = time_parallel(args.tasks, 1, args.seed)
    tn, outn = time_parallel(args.tasks, cores, args.seed)
    reproducible = out1 == outn
    print(f"serial {t1:.2f}s | {cores} workers {tn:.2f}s | speedup {t1 / tn:.2f}x")
    print(f"identical results for 1 and {cores} workers: {reproducible}")

    gpu = gpu_benchmark(args.seed)
    print(f"gpu: {gpu}")

    path = write_json(
        results_dir("smoke_test") / "smoke_test.json",
        {
            "note": "Infrastructure benchmark on random matrices; not research data.",
            "cpu": {
                "tasks": args.tasks,
                "serial_s": t1,
                "parallel_s": tn,
                "workers": cores,
                "speedup": t1 / tn,
                "identical_results_serial_vs_parallel": reproducible,
            },
            "gpu": gpu,
        },
        seed=args.seed,
    )
    print(f"wrote {path}")
    if not reproducible:
        raise SystemExit("Parallel results differ from serial results.")


if __name__ == "__main__":
    main()
