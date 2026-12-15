"""Shared configuration for the new-model prompting runs.

RAGTAG prompting on three open LLMs, with K tuned on a validation split carved from train.

Layout (lab machine; OSC mirrors it):
  results/issues11k/exploration/newllms/
      splits/val495.csv     validation queries (uid, proj): newest 15 per (project, label) of dev
      raw/<tag>/<run>/      GPU runner parts (run_llm.py)
      gen/<tag>_<run>.parquet merged RAGTAG generations
Read-only inputs (see ../rag_next): splits/pool.csv, features/nb_PS_raw_{dev,test}.npz.
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "rag_next"))
sys.path.insert(0, str(HERE.parents[2]))  # repo root: llm_labeler, evaluate

from common import (FEATS as RN_FEATS, LAB2ID, LABELS, RES, boot_diff,  # noqa: E402,F401
                    load_pool, macro_f1, per_class_f1)

NM = RES / "exploration" / "newllms"
NM_SPLITS = NM / "splits"
NM_RAW = NM / "raw"
NM_GEN = NM / "gen"
VAL_FILE = NM_SPLITS / "val495.csv"

VAL_PER_GROUP = 15
K_GRID = [0, 1, 3, 5, 7, 9, 10, 12, 15]
MAX_SEQ = 8192          # the paper's context
MAX_NEW = 50            # the paper's llm_labeler --max_new_tokens (prompt budget = ctx - 50 - 20)

MODELS = {
    "qw35_9b": {"hf": "Qwen/Qwen3.5-9B", "name": "Qwen3.5-9B"},
    "gm4_12b": {"hf": "google/gemma-4-12B-it", "name": "Gemma-4-12B-it"},
    "mi3_8b": {"hf": "mistralai/Ministral-3-8B-Instruct-2512-BF16", "name": "Ministral-3-8B-Instruct-2512"},
}
