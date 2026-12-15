# Legacy code

This is the code of the previous study, copied as it was. It is a starting point and a reference. It implements the old protocol in several places, so it must not be run unchanged. Put new code in `src/` and import or copy from here as needed.

## Files

| File | What it is | Use in the new study |
|---|---|---|
| `llm_labeler.py` | The RAGTAG prompt: `SYSTEM_PROMPT`, `build_chat_messages`, truncation, label parsing | Use the prompt builder as is, after the one-line truncation fix below |
| `scripts/experiments/newllms/run_llm.py` | Runner for the new model families: plain `transformers`, 4-bit NF4, chat template with thinking off, `<label>` prefill, greedy generation, label log-probabilities, sharded and resumable | The base for all prompting runs. Use `--mode gen` |
| `scripts/experiments/newllms/nm_common.py` | Constants and paths: `K_GRID`, `MAX_SEQ`, `MODELS` | Must be updated (below) |
| `scripts/experiments/newllms/select_k.py` | Chooses k on validation | Must be updated (below) |
| `scripts/experiments/newllms/smoke.py` | Per-model checks: tokenizer, prompt tail, label tokens, parse rate | Run for every model; add Granite |
| `scripts/experiments/newllms/merge_parts.py`, `make_test_csvs.py` | Merge shards and write prediction files | Reference for shard merging |
| `scripts/experiments/newllms/posthoc_test.py` | McNemar test and project-level bootstrap | Reuse the project bootstrap (SPEC 9) |
| `scripts/experiments/newllms/osc/` | Slurm job scripts for OSC and the relaunch loop for preemptible jobs | Reuse the pattern. Paths contain the placeholder `YOUR_OSC_USER` |
| `scripts/experiments/rag_next/common.py` | `load_pool`, `macro_f1`, `per_class_f1`, `boot_diff` | Reuse the metric functions. `boot_diff` accepts a `strata` argument and ignores it |
| `scripts/experiments/rag_next/neighbors.py` | MiniLM embedding and exact cosine search | The base for the retrieval script (SPEC 7.1) |
| `build_11k_index.py` | Older FAISS index builder | Reference for the retrieval text format |
| `fixed_fine-tune.py` | The LoRA recipe (Unsloth) | The recipe must stay unchanged; see SPEC 7.8 for what changes around it |
| `evaluate.py` | Per-label and macro metrics | Reuse |
| `vtag.py` | The old neighbour-vote method | Reference only; the vote rule to use is in SPEC 7.7 |
| `openai_labeler.py` | Old synchronous OpenAI caller | A sketch only; see SPEC 7.9 |
| `requirements.txt` | The Unsloth environment of the old LoRA runs (unsloth 2026.4.4, transformers 5.5.0) | Starting point for the LoRA environment |
| `scripts/experiments/newllms/osc/requirements-nm.txt` | The environment of the new-model prompting runs (transformers 5.17.0, bitsandbytes 0.50.2, torch 2.10.0) | Starting point for the prompting environment |

The prompting runner and the LoRA script need different environments. Keep them in two separate virtual environments.

## What is stale and must change

Each item is a place where a coding agent that reuses the code unchanged would silently run the old protocol.

1. **Data loading.** `load_pool` reads the old `splits/pool.csv` with the roles `inner`, `dev` and `test`. Point it at `data/issues.csv`, whose roles are `train_core`, `val` and `test` (SPEC 5). The old validation index was the older 70 issues per cell of the same project. The new one is all 2,805 `train_core` issues.
2. **Neighbour files.** The runner reads `.npz` neighbour files that were built per project (`nb_PS_raw_*.npz`). Those files are not shipped and must not be recreated. Read examples from files in the format of `data/examples/` instead, for retrieved neighbours and for the random baselines alike.
3. **Context cap.** `nm_common.py` has `MAX_SEQ = 8192`. Set it to 16,384. In `run_llm.py`, `max_prompt_tokens` is `runner.max_seq - MAX_NEW - 20`; change it to `runner.max_seq - 70 - 20 * k` (SPEC 7.3).
4. **Truncation.** In `llm_labeler.build_chat_messages`, change `query_reserve = int(budget * 0.3)` to `query_reserve = min(test_tokens, int(budget * 0.3))` (SPEC 7.3).
5. **k grid.** `K_GRID` is `[0, 1, 3, 5, 7, 9, 10, 12, 15]`. The new grid is `[0, 3, 6, 9, 12, 15]`.
6. **k selection.** `select_k.py` selects on the parsed generated text (`P[k]`). Select on the label-only prediction (`Pc[k]`, the argmax of the three label log-probabilities) (SPEC 7.4, 7.5).
7. **Models.** `MODELS` has three entries. Add `ibm-granite/granite-4.2-8b`.
8. **Thinking off.** `Runner.render` passes `enable_thinking=False`. A chat template that names this argument differently ignores it without an error. For each model, assert the expected tail of the rendered prompt (SPEC 12.1). This matters most for Granite.
9. **Effective configuration.** The runner does not write the configuration fields that SPEC 12.1 requires. Add them, and add the pool-size assertion.
10. **LoRA inference.** `fixed_fine-tune.py` generates with sampling and parses text. Replace that block with the label-only rule of SPEC 7.8. Do not change the training part.
11. **LoRA seeds.** The seed 3407 is hard-coded in two places in `fixed_fine-tune.py`. Make it an argument.
12. **Cluster paths.** The files under `osc/` point at one user's home directory and at old run names. Replace `YOUR_OSC_USER` and rewrite the run lists for the runs in `RUN_REGISTRY.csv`. `prefetch_nm.sbatch` writes its logs and downloads under `/fs/ess/PCS0289/rag_next`, which is another person's directory. Point its `ROOT` at a directory of your own, and only read the existing weight cache.

## What is known to work

The runner, the tokenizer handling and the job scripts were used on OSC for `Qwen/Qwen3.5-9B`, `google/gemma-4-12B-it` and `mistralai/Ministral-3-8B-Instruct-2512-BF16`. The pitfalls found then are listed in `docs/PRIOR_RESULTS.md`. Granite 4.2 and LoRA on any of the four models have not been run by us.
