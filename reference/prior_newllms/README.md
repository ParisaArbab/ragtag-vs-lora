Raw numbers of the earlier zero-shot and RAGTAG runs described in docs/PRIOR_RESULTS.md.

- `test_eval_log.csv`: test-set macro F1. `zs` = zero-shot and `rag` = RAGTAG at the selected k, both from parsed generated text; `zsc` and `ragc` = the same runs scored with the label-only prediction.
- `*_curve.csv`: validation results per k for each model.

These come from the old protocol (per-project retrieval pool, 8,192-token cap). They are sanity references, not results of the new study.
