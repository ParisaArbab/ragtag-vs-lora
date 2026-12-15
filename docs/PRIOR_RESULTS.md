# Earlier results on three of the four models

In September and October 2026 three of the study's models were run with zero-shot prompting and RAGTAG. These results are not results of the new study and must not appear in the paper as such. They are here for two reasons: to give you numbers to check your implementation against, and to pass on the technical problems that were already solved.

Raw files are in `reference/prior_newllms/`: the validation curves per model and the log of test evaluations.

## How the earlier runs differ from the new protocol

| | Earlier runs | New study (SPEC.md) |
|---|---|---|
| Retrieval pool | Per project only: the test issue's own project | All projects pooled |
| Validation pool | The older 70 training issues per cell of the same project | All 2,805 `train_core` issues |
| Validation queries | The same 495 issues as `role == val` | The same |
| Context cap | 8,192 tokens | 16,384 tokens |
| k grid | 1, 3, 5, 7, 9, 10, 12, 15 | 3, 6, 9, 12, 15 |
| k selected on | Parsed generated text | Label-only prediction |
| Models | 4-bit NF4, plain `transformers`, greedy | The same |

Zero-shot prompting uses no retrieval, so the earlier zero-shot results should reproduce almost exactly. They are gate G2 in SPEC 12.3. The RAGTAG results should land in the same region but will not match.

## Numbers

Test set, 3,300 issues, macro F1.

| | Qwen3.5-9B | Gemma 4 12B | Ministral 3 8B |
|---|---|---|---|
| Zero-shot, label-only prediction | 0.6839 | 0.6988 | 0.6375 |
| Zero-shot, parsed generation | 0.6841 | 0.6963 | 0.6376 |
| RAGTAG at the selected k, label-only prediction | 0.7506 | 0.7799 | 0.7387 |
| RAGTAG at the selected k, parsed generation | 0.7516 | 0.7741 | 0.7388 |
| Selected k | 9 | 12 | 15 |
| Invalid generated outputs, zero-shot / RAGTAG | 0.03% / 0.03% | 0.70% / 1.24% | 0.03% / 0.03% |

Validation macro F1 by k (parsed generation, per-project pool):

| k | 0 | 1 | 3 | 5 | 7 | 9 | 10 | 12 | 15 |
|---|---|---|---|---|---|---|---|---|---|
| Qwen3.5-9B | 0.713 | 0.732 | 0.762 | 0.763 | 0.776 | 0.786 | 0.784 | 0.780 | 0.776 |
| Gemma 4 12B | 0.736 | 0.758 | 0.777 | 0.778 | 0.796 | 0.795 | 0.794 | 0.806 | 0.793 |
| Ministral 3 8B | 0.656 | 0.683 | 0.698 | 0.720 | 0.719 | 0.731 | 0.735 | 0.734 | 0.741 |

What these runs showed:

- Retrieval helped every model, by 7 to 10 points over zero-shot on test.
- The curve is flat from about k = 7 for Qwen and Gemma. On 495 validation issues, neighbouring values of k cannot be told apart.
- Validation scores were up to about 3 points higher than test scores for the prompting methods (0.786 against 0.752 for Qwen3.5, 0.806 against 0.774 for Gemma 4, 0.741 against 0.739 for Ministral 3). Expect a similar gap.
- Zero-shot sends many questions to `bug`: 46 to 63% of test questions. Retrieval reduces this to 26 to 40%.
- At the 8,192 cap, 44% of prompts were truncated at k = 9 and 73% at k = 15 (Ministral). This is why the cap was raised.

Results of the old paper with the Qwen2.5 family, for orientation only: LoRA trained on all 3,300 issues scored 0.762 at 7B and 0.785 at 14B, and RAGTAG scored 0.718 and 0.732 at the same sizes (k chosen on test).

## Cost of the earlier runs

OSC A100 40 GB, batch size 1, 4-bit, 8,192 cap. Times exclude model loading.

| | Qwen3.5-9B | Gemma 4 12B | Ministral 3 8B |
|---|---|---|---|
| Weights in memory | 7.3 GB | 7.2 GB | 5.8 GB |
| Peak GPU memory | 8.7 GB | 10.9 GB | 7.8 GB |
| Zero-shot on 3,300 issues | 15 min | 26 min | 13 min |
| RAGTAG at the selected k on 3,300 issues | 42 min | 107 min | 45 min |
| Validation sweep, 9 values of k on 495 issues | 47 min | 106 min | 45 min |

Runs were split into 4 to 12 shards and finished in 15 to 20 minutes of wall-clock time on the preemptible partition, with no job cancelled.

## Technical problems already solved

All of these are handled in `legacy/scripts/experiments/newllms/`. Keep the handling when you change the code.

1. **Qwen3.5 tokenizer.** `AutoTokenizer` maps Qwen3.5 to an older tokenizer class that splits some characters differently. The runner checks every tokenizer against the model's `tokenizer.json` and falls back to the exact one.
2. **Beginning-of-sequence token.** The Gemma and Ministral chat templates already add this token. The rendered prompt must be tokenized without adding special tokens again. The smoke test checks that there is exactly one.
3. **Thinking off.** The rendered zero-shot prompt must end with `<think>\n\n</think>\n\n<label>` for Qwen3.5, `<|channel>thought\n<channel|><label>` for Gemma 4, and `[/INST]<label>` for Ministral 3. Granite 4.2 has not been run; its thinking mode is on by default and its switch may have a different name.
4. **Label tokens.** After the prefill `<label>`, each of the three label words starts with a single, distinct token on all three models. The runner verifies this at start-up.
5. **Stop strings.** `generate(stop_strings=...)` rebuilds its matcher on every call, which cost 1 to 2 seconds per prompt. The runner builds the matcher once.
6. **Qwen3.5 kernels.** Its attention kernels compile and tune themselves on first use, about 12 seconds per new input shape. Exclude warm-up from timing. On OSC Ascend the compiler variable must be set (see `docs/COMPUTE.md`, section 3.4).
7. **Unsloth for prompting.** In an earlier study, Unsloth's patched base model did not apply the causal attention mask correctly to prompts without padding, which changed the outputs. This is why prompting uses plain `transformers`. LoRA inference goes through Unsloth, so take the smoke test of SPEC 12.2 seriously.
8. **Numerical noise.** With bf16 computation the label log-probabilities move by 0.1 to 0.25 when the context changes slightly. The predicted label did not change in the checks. Keep all runs of one model on one GPU type.

## Library versions that worked

Python 3.12, torch 2.10.0 with CUDA 12.8, transformers 5.17.0, bitsandbytes 0.50.2, flash-linear-attention 0.5.2, on an A100 with driver 580.
