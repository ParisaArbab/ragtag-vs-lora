#!/usr/bin/env python3
"""Merge run_llm.py shard parts (lab machine, after pull_nm.sh) into
gen/<tag>_<run>.parquet, one row per (uid, k).
Plus a .json with the summed GPU compute time (per-item, excludes model load), the shards'
metadata and the peak memory. Asserts completeness: every expected item exactly once.

  python merge_parts.py qw35_9b val_sweep
  python merge_parts.py qw35_9b test_k0
"""
from __future__ import annotations

import json
import sys

import pandas as pd

from nm_common import NM_GEN, NM_RAW, VAL_FILE, K_GRID, load_pool

EXPECTED = {  # run -> (query uids, ks)
    "val_sweep": ("val", K_GRID),
    "test_k0": ("test", [0]),
}


def expected_items(run, kstar=None):
    pool = load_pool()
    if run.startswith("test_k") and run != "test_k0":
        uids, ks = pool.uid[pool.role == "test"], [int(run[len("test_k"):])]
    else:
        roles, ks = EXPECTED[run]
        uids = pd.read_csv(VAL_FILE)["uid"] if roles == "val" else pool.uid[pool.role.isin(roles.split(","))]
    return {(int(u), int(k)) for u in uids for k in ks}


def main():
    tag, run = sys.argv[1], sys.argv[2]
    d = NM_RAW / tag / run
    dones = sorted(d.glob("done_*.json"))
    metas = [json.load(open(f)) for f in dones]
    assert metas, f"no done markers in {d}"
    nsh = metas[0]["nshards"]
    assert len(metas) == nsh and all(m["nshards"] == nsh for m in metas), f"{len(metas)} of {nsh} shards done"
    want = expected_items(run)
    info = {k: v for k, v in metas[0].items() if k not in ("shard", "n_items", "n_parts", "gpu_peak_mb", "finished",
                                                          "node", "slurm_job", "load_s")}
    summary = dict(info, n_shards=nsh, gpus=sorted({m["gpu"] for m in metas}),
                   gpu_peak_mb=max(m["gpu_peak_mb"] for m in metas),
                   load_s_per_shard=[m["load_s"] for m in metas], shards=metas)

    df = pd.concat([pd.read_parquet(f) for f in sorted(d.glob("part_*.parquet"))], ignore_index=True)
    got = set(zip(df.uid.astype(int), df.k.astype(int)))
    assert len(df) == len(got) == len(want) and got == want, (len(df), len(got), len(want))
    df = df.sort_values(["k", "uid"]).reset_index(drop=True)
    NM_GEN.mkdir(parents=True, exist_ok=True)
    df.to_parquet(NM_GEN / f"{tag}_{run}.parquet", index=False)
    summary.update(n=int(len(df)), compute_s=float(df.time_s.sum()),
                   per_k={int(k): {"n": int(len(g)), "compute_s": float(g.time_s.sum()),
                                   "mean_prompt_tokens": float(g.prompt_tokens.mean()),
                                   "invalid_rate": float((g.predicted_label == "invalid").mean()),
                                   "truncated": float(g.truncated.mean())} for k, g in df.groupby("k")})
    json.dump(summary, open(NM_GEN / f"{tag}_{run}.json", "w"), indent=1)
    print(f"{tag} {run}: n={len(df)} compute={summary['compute_s']:.0f}s peak={summary['gpu_peak_mb']:.0f}MB "
          f"gpus={summary['gpus']}")
    for k, v in summary["per_k"].items():
        print(f"   k={k:2d} n={v['n']} tok={v['mean_prompt_tokens']:.0f} invalid={v['invalid_rate']:.3f} "
              f"trunc={v['truncated']:.2f} compute={v['compute_s']:.0f}s")


if __name__ == "__main__":
    main()
