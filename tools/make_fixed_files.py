#!/usr/bin/env python3
"""Build the frozen data files of this package. Standard library only.

The files under data/ are the source of truth and are already built. This script is kept for
provenance. Do not re-run it to "refresh" the data: every experiment must use the shipped files
(check them against data/SHA256SUMS).

Step 1 (needs the two source files of the original repository, not shipped here):
    python3 tools/make_fixed_files.py issues --pool pool.csv.gz --val val495.csv.gz
Step 2 (needs only data/issues.csv):
    python3 tools/make_fixed_files.py derived
"""
import argparse
import csv
import gzip
import hashlib
import random
from collections import defaultdict
from pathlib import Path

DATA = Path(__file__).resolve().parents[1] / "data"
K_GRID = [3, 6, 9, 12, 15]
SEEDS = [1, 2, 3]
LABELS = ["bug", "feature", "question"]
csv.field_size_limit(10**9)


def read_csv(path):
    opener = gzip.open if str(path).endswith(".gz") else open
    with opener(path, "rt", newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def build_issues(pool_path, val_path):
    pool = read_csv(pool_path)
    val = {r["uid"] for r in read_csv(val_path)}
    assert len(pool) == 6600 and len(val) == 495
    cols = ["uid", "repo", "proj", "label", "created_at", "split", "role", "title", "body"]
    with open(DATA / "issues.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        for r in pool:
            role = "test" if r["split"] == "test" else ("val" if r["uid"] in val else "train_core")
            w.writerow({"uid": r["uid"], "repo": r["repo"], "proj": r["proj"], "label": r["label"],
                        "created_at": r["created_at"], "split": r["split"], "role": role,
                        "title": r["title"], "body": r["body"]})


def load_issues():
    rows = read_csv(DATA / "issues.csv")
    assert len(rows) == 6600
    cells = defaultdict(lambda: defaultdict(int))
    for r in rows:
        assert r["label"] in LABELS
        cells[(r["proj"], r["label"])][r["role"]] += 1
    assert len(cells) == 33
    for c, d in cells.items():
        assert d == {"train_core": 85, "val": 15, "test": 100}, (c, dict(d))
    return rows


def write_examples(name, seed, draw, test):
    """One row per (query, k). example_uids are in prompt order (first = first example shown)."""
    path = DATA / "examples" / f"{name}_seed{seed}.csv"
    with open(path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["query_uid", "k", "example_uids"])
        for q in test:
            for k in K_GRID:
                ex = draw(q, k, seed)
                assert len(ex) == k and len(set(ex)) == k
                w.writerow([q["uid"], k, ";".join(ex)])


def build_derived():
    rows = load_issues()
    train = [r for r in rows if r["split"] == "train"]
    test = [r for r in rows if r["split"] == "test"]
    all_train = sorted((r["uid"] for r in train), key=int)
    by_label = {l: sorted((r["uid"] for r in train if r["label"] == l), key=int) for l in LABELS}
    by_proj = defaultdict(list)
    for r in train:
        by_proj[r["proj"]].append(r["uid"])
    by_proj = {p: sorted(v, key=int) for p, v in by_proj.items()}
    label_of = {r["uid"]: r["label"] for r in rows}

    def d_random(q, k, seed):
        # a uniform draw without replacement from the 3,300 training issues; k examples = prefix
        return random.Random(f"random|{seed}|{q['uid']}").sample(all_train, 15)[:k]

    def d_ownproject(q, k, seed):
        return random.Random(f"ownproject|{seed}|{q['uid']}").sample(by_proj[q["proj"]], 15)[:k]

    def d_balanced(q, k, seed):
        ex = []
        for l in LABELS:
            ex += random.Random(f"balanced|{seed}|{q['uid']}|{l}").sample(by_label[l], 5)[: k // 3]
        random.Random(f"balanced|{seed}|{q['uid']}|order|{k}").shuffle(ex)
        assert sorted(label_of[u] for u in ex) == sorted(LABELS * (k // 3))
        return ex

    (DATA / "examples").mkdir(exist_ok=True)
    for seed in SEEDS:
        write_examples("random", seed, d_random, test)
        write_examples("ownproject", seed, d_ownproject, test)
        write_examples("balanced", seed, d_balanced, test)

    # nested label-budget subsets of the training set, stratified by (project, label)
    cell_train = defaultdict(list)
    for r in train:
        cell_train[(r["proj"], r["label"])].append(r["uid"])
    with open(DATA / "label_budget.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["uid", "in_10pct", "in_25pct", "in_50pct"])
        out = {}
        for (p, l), uids in sorted(cell_train.items()):
            perm = random.Random(f"budget|{p}|{l}").sample(sorted(uids, key=int), 100)
            for i, u in enumerate(perm):
                out[u] = [int(i < 10), int(i < 25), int(i < 50)]
        for u in all_train:
            w.writerow([u] + out[u])

    # fixed timing subset: 10 test issues per (project, label)
    cell_test = defaultdict(list)
    for r in test:
        cell_test[(r["proj"], r["label"])].append(r["uid"])
    with open(DATA / "timing_subset.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["uid"])
        pick = []
        for (p, l), uids in sorted(cell_test.items()):
            pick += random.Random(f"timing|{p}|{l}").sample(sorted(uids, key=int), 10)
        for u in sorted(pick, key=int):
            w.writerow([u])

    files = sorted(p for p in DATA.rglob("*") if p.is_file() and p.name != "SHA256SUMS")
    with open(DATA / "SHA256SUMS", "w") as f:
        for p in files:
            f.write(f"{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.relative_to(DATA)}\n")
    print(f"train {len(train)}, test {len(test)}, files {len(files)}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("step", choices=["issues", "derived"])
    ap.add_argument("--pool")
    ap.add_argument("--val")
    a = ap.parse_args()
    if a.step == "issues":
        build_issues(a.pool, a.val)
        load_issues()
    else:
        build_derived()
