# Study specification: retrieved few-shot prompting (RAGTAG) versus LoRA fine-tuning for issue report classification

This document defines the whole study: the research questions, every experiment, how results are analysed, and what the paper may claim. It is written so that you, working with a coding agent, can carry it out without further design input. Read it fully once before starting. Section 14 gives the order of work.

Words used with a fixed meaning: **must** is a requirement of the protocol, **may** is your choice, and **gate** is a check that has to pass before the next phase starts.

---

## 1. Background and goal

The task is to classify a GitHub issue as `bug`, `feature` or `question`. The previous paper, "Retrieval-Augmented Few-Shot Prompting for Issue Report Classification: An Empirical Study", was rejected at SANER 2027 with two weak rejects and one weak accept. Its sources are in `paper/SANER2027_rejected/` and the reviews are in `reviews/SANER2027_reviews.txt`. Read both.

The reviewers did not reject the idea. They rejected how it was evaluated and what was claimed. The main problems were these.

- The number of examples k and the data setting were chosen on the test set.
- There was no few-shot baseline with randomly chosen examples.
- All four models came from one family (Qwen2.5).
- The paper claimed the method was "statistically indistinguishable" from LoRA, which a non-significant difference does not show.
- The practical claims ("11x less labeled data", "33% less GPU memory") were overstated.
- The method was only shown to work with labeled issues from the same project.

The new study is a simpler and stricter version of the same comparison. It studies one method, RAGTAG, and compares it with prompting baselines and with LoRA fine-tuning on several recent model families. Every setting is chosen on a validation set, and the paper reports whatever the results are.

**RAGTAG** in one sentence: for each issue to classify, retrieve the k most similar labeled issues from the training set and put them in the prompt as examples.

## 2. How the study answers each reviewer point

| Reviewer point | Raised by | Answer in this study | Section |
|---|---|---|---|
| k and the data setting chosen on test | R1, meta | k chosen on a validation set; one data setting only; every test run listed in advance | 5, 7.5, 8 |
| No few-shot baseline at the same k and context budget | R1, R3, meta | Random, class-balanced random and own-project random few-shot at the same k and cap | 7.6 |
| Benefit of similarity versus benefit of any examples | R1 | Same baselines, plus a neighbour label-vote row | 7.6, 7.7 |
| One model family; no frontier model | R2, R3, meta | Four open families plus one OpenAI model | 6 |
| "Statistically indistinguishable" is not equivalence | R1, meta | Differences with intervals and corrected p-values; no equivalence wording | 9, 15.3 |
| Results with and without fallback are confusing | R1, R3 | Label-only decoding; no invalid outputs and no fallback | 7.4 |
| Variability over repetitions not reported | R1 | Deterministic prompting; three seeds for LoRA and random baselines; one repeated API run | 7.6, 7.8, 7.9 |
| "11x less labeled data" overstated | R1, R2, meta | Claim removed; replaced by a measured label-budget curve | 8.4 |
| Memory saving is training-only | R1, meta | Training and serving cost reported separately | 10 |
| RAG may not be cheaper; not always faster | R2, R3 | One-off and per-issue cost, batched throughput, break-even | 10 |
| Needs same-project labels; cross-project and cold start | R2, meta | Leave-one-project-out ablation | 8.3 |
| Model swap gives no guarantee | R2 | Per-model k and score spread reported; claim removed | 15.3 |
| Research gap not established | R2 | Introduction rewritten | 15.2 |
| Limited novelty; how it differs from existing techniques | R2, R3 | Framed as an empirical comparison; related work extended | 15.2 |
| Must discuss the explained few-shot paper | R1 | De Vito et al., TOSEM 2026, added to related work | 15.2 |
| Too many metrics | R3 | One main table per question; macro F1 is the primary metric | 9, 15.4 |
| More detail on retrieval and on choosing k | R3 | Retrieval setup stated in full; choosing k is RQ1 | 7.1, 8.1 |
| Only three categories | R3 | Stated as a limitation | 15.5 |
| Struggles on question and bug | R2 | Per-class table and one error-pattern figure | 11 |

## 3. Fixed decisions

These were decided by your supervisor. Do not change them. If you believe one of them blocks the study, write it in `DECISIONS.md` and ask before acting.

1. RAGTAG is the only method under study. BRAGTAG and VOTAG from the old paper are not part of the study. A plain neighbour vote appears as one reference row (7.7).
2. There is one pooled training set of 3,300 issues for every method. The old project-specific and project-agnostic settings are gone.
3. Four open models (section 6) and one OpenAI model. The old Qwen2.5 models are not rerun.
4. The LoRA training recipe of the old paper is kept unchanged (7.8).
5. Encoder baselines such as SetFit and RoBERTa are out of scope.
6. Nothing is selected on the test set.

## 4. Research questions

**RQ1. How does the number of retrieved examples affect RAGTAG, and which k does validation select for each model?**
Report the validation curve and the selected k for each model. Report the test curve over the same grid as a description, with the selected k marked. Report how far the selected k is from the best test k.

**RQ2. How does RAGTAG compare with zero-shot prompting, few-shot prompting with unretrieved examples, and LoRA fine-tuning?**
Report macro F1 on the test set for every method and model, with the difference to RAGTAG and its interval. Report per-class F1 for zero-shot, RAGTAG and LoRA.

**RQ3. How do RAGTAG and LoRA depend on the labeled data?**
Two parts. Part (a) asks whose labels matter: remove the target project's training issues and re-evaluate. Part (b) asks how many labels matter: use 10%, 25%, 50% and 100% of the training set.

**RQ4. What do RAGTAG and LoRA cost?**
Report one-off cost and per-issue cost separately, the break-even number of issues, and the dollar cost of the API model.

## 5. Data

Everything is in `data/`. These files are frozen. Never regenerate, reorder or edit them. Verify them with `cd data && sha256sum -c SHA256SUMS` before the first run and record the result.

| File | Content |
|---|---|
| `issues.csv` | All 6,600 issues: `uid, repo, proj, label, created_at, split, role, title, body` |
| `examples/random_seed{1,2,3}.csv` | Random few-shot examples for every test issue |
| `examples/balanced_seed{1,2,3}.csv` | Class-balanced random examples |
| `examples/ownproject_seed{1,2,3}.csv` | Random examples from the test issue's own project |
| `label_budget.csv` | Nested 10%, 25%, 50% subsets of the training set |
| `timing_subset.csv` | 330 test issues used for all timing measurements |

Facts about `issues.csv`:

- 11 projects, 3 labels, 200 issues per (project, label) cell. `uid` is the only identifier to use anywhere.
- `split` is `train` (3,300) or `test` (3,300). Within each cell the 100 newest issues are test and the 100 older ones are train. This is our own temporal split of the benchmark of Heo and Lee. It is not their split, so their published numbers are not comparable with ours.
- `role` refines `split`. `val` marks the 15 newest training issues of each cell (495 issues). `train_core` marks the other 85 per cell (2,805 issues). `test` is the test set.
- Read the file with `pd.read_csv(path, keep_default_na=False)`. Some titles and bodies are strings such as "NA" or are empty.

The three sets of labeled issues a method may use:

| Phase | Queries | Labeled pool |
|---|---|---|
| Validation | `role == val` (495) | `role == train_core` (2,805) |
| Test | `split == test` (3,300) | `split == train` (3,300) |
| Ablations (8.3, 8.4) | `split == test` | A stated subset of `split == train` |

The example files have one row per (test issue, k) for k in {3, 6, 9, 12, 15}. The column `example_uids` lists the examples separated by `;` in the order they must appear in the prompt.

## 6. Models

| Tag | Hugging Face id | Size | Notes |
|---|---|---|---|
| `qw35_9b` | `Qwen/Qwen3.5-9B` | 9B | Has a thinking mode; must be off |
| `gm4_12b` | `google/gemma-4-12B-it` | 12B | Has a thinking channel; must be off. The checkpoint includes vision parts that are not used |
| `mi3_8b` | `mistralai/Ministral-3-8B-Instruct-2512-BF16` | 8.4B | |
| `gr42_8b` | `ibm-granite/granite-4.2-8b` | 8B | Reasoning model, thinking on by default; must be off. Not run by us before |
| `gpt62sol` | `gpt-6.2-sol`, pinned to a dated snapshot | API | Prompting methods only (7.9) |

Rules for the open models:

- Load the official weights and quantize on load to 4-bit NF4 with bitsandbytes (double quantization, bf16 compute). `legacy/scripts/experiments/newllms/run_llm.py` already does this. The same quantized base is used for prompting and for LoRA.
- Record the exact repository revision hash of every model in each run's config.
- If a model cannot be run after the steps in 7.8 and 16, replace it with another open instruction model that is from a different family than the remaining three, has 7 to 12 billion parameters, was released in 2025 or later and has a permissive licence. Record the reason in `DECISIONS.md`. The study needs at least four open families.

Why these models. They are recent, mid-sized and from four vendors, and they can be both prompted and fine-tuned on one GPU. Meta and Microsoft had no current model in this size range in December 2026.

## 7. Methods

### 7.1 Retrieval

- Embedding model: `sentence-transformers/all-MiniLM-L6-v2` with default settings.
- Text: `title + " " + body` with runs of whitespace collapsed to one space. The model reads only about the first 256 word pieces of this text. State this in the paper.
- Vectors are L2-normalized. Similarity is the inner product (cosine). Search is exact.
- Neighbours are ordered by descending similarity. Ties are broken by the smaller `uid`.
- Store neighbours in the same format as the files in `data/examples/`, plus a file with the similarity scores. Compute 15 neighbours per query, and take the first k for a given k.
- One index per labeled pool: 2,805 issues for validation, 3,300 for test, 3,000 for each leave-one-project-out fold, and 330, 825 and 1,650 for the label budgets.

### 7.2 Prompt

Use the existing RAGTAG prompt without changes: `legacy/llm_labeler.py`, function `build_chat_messages`, with `SYSTEM_PROMPT` (not the thinking variant). It produces a system message and one user message that holds the k examples followed by the issue to classify. The prompt is rendered with each model's chat template with thinking off, followed by the prefill `<label>`.

Examples appear in the order of the examples file. For RAGTAG this is descending similarity, so the most similar example comes first. This order is fixed and is not tuned.

Zero-shot is the same prompt with no examples.

### 7.3 Context budget and truncation

- The context cap is 16,384 tokens for every prompting method and every k. Set `MAX_SEQ = 16384`.
- The prompt budget passed to `build_chat_messages` is `16384 - 70 - 20 * k` tokens. The `20 * k` term covers the per-example scaffold text that the old budget ignored.
- Fix one flaw in the truncation code before any run. Where `build_chat_messages` computes `query_reserve = int(budget * 0.3)`, change it to `query_reserve = min(test_tokens, int(budget * 0.3))`. Without this, examples are cut harder than needed when the query is short.
- After rendering, assert that the prompt fits the cap. The hard cut in `Runner.encode` must fire on fewer than 0.5% of prompts in any run. If it fires more often, the budget is wrong; stop and fix it.
- For every run, record the share of prompts that were truncated and the mean prompt length in tokens. These go in the paper next to the results, because all few-shot methods must be compared at the same k and the same cap.

A cap of 16,384 does not remove truncation. Expect roughly 6 to 9% of prompts truncated at k = 9 and 16 to 23% at k = 15. That is acceptable because it applies equally to RAGTAG and to the random baselines.

### 7.4 Decoding

There are no invalid outputs and there is no fallback in this study.

- The prediction is the label whose first token has the highest log-probability at the position right after the prompt, among the three labels only. `Runner.set_label_ids` finds the three token ids and already checks that they are distinct. The runner already stores `lp_bug`, `lp_feature`, `lp_question`.
- Decoding is greedy and deterministic. There is no sampling anywhere.
- The runner also generates text. Keep the generated text in the output and report, in one sentence of the paper, the share of issues where the parsed generated label equals the label-only prediction. Do not use the generated text for any result.
- `select_k.py` currently selects k from the generated text. Change it to select from the label-only prediction.

### 7.5 Choosing k (RQ1)

- Grid: k in {3, 6, 9, 12, 15}. Zero-shot (k = 0) is run on validation as a reference but cannot be selected.
- For each model, run RAGTAG on the 495 validation issues with the 2,805-issue pool at every k.
- The selected value k* is the k with the highest validation macro F1. Ties go to the smaller k. There is no extension of the grid, even if k* is 15.
- Write k* for each model into `DECISIONS.md` with the date before any test run of that model starts. From then on k* is fixed for every experiment of that model, including the ablations.

### 7.6 Few-shot baselines without retrieval

All three use the same prompt, cap, truncation and decoding as RAGTAG and the same k* as the model's RAGTAG. They differ only in which examples are shown. Use the shipped example files, with the rows for k = k*.

| Baseline | Examples | Files |
|---|---|---|
| Random | k* training issues drawn uniformly | `random_seed{1,2,3}.csv` |
| Balanced random | k*/3 training issues of each class, in shuffled order | `balanced_seed{1,2,3}.csv` |
| Own-project random | k* training issues from the test issue's own project | `ownproject_seed{1,2,3}.csv` |

Open models run all three seeds. The API model runs seed 1 only.

What each one shows. Random measures the benefit of having any labeled examples. Balanced random removes any effect of the label mix. Own-project random measures the benefit of same-project examples that are not selected by similarity. The gap from own-project random to RAGTAG is the benefit of similarity itself.

### 7.7 Neighbour label vote (reference row)

For each test issue, take the same k* neighbours that RAGTAG shows to the model. Sum the cosine similarities per label and predict the label with the largest sum. A tie goes to the label of the most similar neighbour. This needs no LLM and no GPU.

Report it as one row in the RQ2 table. Also report the share of test issues where RAGTAG and the vote agree, and RAGTAG's accuracy on the issues where they disagree. This shows whether the model does more than copy the majority label of its examples.

### 7.8 LoRA fine-tuning

The recipe is the one in `legacy/fixed_fine-tune.py` and must stay as it is.

| Setting | Value |
|---|---|
| Library | Unsloth, 4-bit base |
| Rank, alpha, dropout | 16, 16, 0 |
| Target modules | `q_proj, k_proj, v_proj, o_proj, gate_proj, up_proj, down_proj` |
| Learning rate and schedule | 2e-4, linear decay, 5 warm-up steps |
| Epochs | 3 |
| Batch | 1 with gradient accumulation 16 |
| Optimizer, weight decay | `paged_adamw_8bit`, 0.01 |
| Max sequence length | 2,048 |
| Prompt | `PROMPT_TEMPLATE` in the script, for training and inference |

What does change around the recipe:

1. **Seeds.** The main run is repeated with seeds 3407, 3408 and 3409. Pass the seed to both `random_state` in `get_peft_model` and `seed` in `TrainingArguments`. The ablations use seed 3407 only.
2. **Reading the answer.** Replace the sampled generation at inference with the rule of 7.4. Build the prompt with an empty response slot, run one forward pass, and take the label whose first token has the highest log-probability among the three labels at the first response position. Check once per model that the three first tokens are distinct in that context.
3. **Base weights.** Load the official model id of section 6 with `load_in_4bit=True`, so that LoRA and prompting share the same quantized base. Do not use a differently quantized community checkpoint.
4. **Training data.** The main run trains on all 3,300 training issues. LoRA uses no validation set because nothing about it is tuned.
5. **Truncation report.** Record how many training and test issues are cut at 2,048 tokens.

The script was written for Qwen2.5 and may not run on a new model as it is. Before any real run, do the smoke test of 12.2 for each model. If the unchanged script fails for a model, apply the first of these steps that makes it work, and nothing more:

1. Update Unsloth and its dependencies to a version that supports the model.
2. Adjust the target module names to the model's layer names, covering the same attention and MLP projections of the language model only. Never adapt a vision or audio tower.
3. Reimplement the same recipe with plain `transformers` and `peft`, with every value in the table unchanged.
4. If 4-bit training is not possible for the model, run that model in bf16 for both prompting and LoRA.
5. Replace the model (section 6).

Unsloth's own guide advises against 4-bit LoRA on Qwen3.5, so `qw35_9b` is the model most likely to need step 3 or 4. Every step taken must be written in `DECISIONS.md` and reported in the paper's setup section. Log the number of trainable parameters for every model.

### 7.9 API model

The API model runs only the prompting methods. OpenAI has closed fine-tuning to new users, which the paper can state as the reason.

Read the current OpenAI documentation before writing this code. `legacy/openai_labeler.py` is old and synchronous; treat it as a sketch. The requirements are these.

- Use a dated snapshot id of `gpt-6.2-sol`, not the moving alias, and record it.
- The API has no assistant prefill. Use this system prompt, and the same user message as the open models:

  ```
  Classify the GitHub issue into exactly one category.

  Rules:
  1. Read the issue title and body.
  2. Choose one label: bug, feature, or question.
  3. Respond with ONLY the label.
  ```

- Restrict the answer to the three labels with structured output (an enum), or the closest feature the API offers.
- Use the lowest reasoning effort the model offers and temperature 0 if the model accepts it. Record what was actually set.
- Apply the same cap and truncation as 7.3, counting tokens with the tokenizer OpenAI documents for the model.
- Use the Batch API. Give each request the issue `uid` as its custom id. After each batch, assert that there is exactly one result per query. Re-submit failures once.
- A refusal or any answer outside the three labels counts as a wrong prediction. Report how many there were.
- Run RAGTAG at k* on the validation set twice and report the share of issues whose label differs between the two runs. This is the API model's variability figure.
- Store the raw responses and the token usage of every request.

Budget. The planned API runs are the validation sweep, the repeated validation run, and six test runs (8.2 and 8.3). Expect 140 to 220 million input tokens, which is about $140 to $220 at the batch price of $1 per million input tokens that was listed in December 2026. Before submitting each batch, count its tokens and add them to a running total in `DECISIONS.md`. Stop and ask if the projected total exceeds $230.

The key is read from the environment variable `OPENAI_API_KEY`. Never write it to a file in the repository. Send nothing to the API except the prompts defined here.

The issues are public and date from 2016 to 2023, so the API model and the open models may have seen them in training. State this in the threats section.

## 8. Experiments

`RUN_REGISTRY.csv` lists every run of the study with a fixed id. Fill in its `status` column as runs finish. A test-set run that is not in the registry must not be executed. If you need one, add it to the registry with a reason in `DECISIONS.md` first, and label it as unplanned in the paper.

### 8.1 RQ1: validation and test curves

For each model:

- Validation: RAGTAG at k in {0, 3, 6, 9, 12, 15}, 495 queries, 2,805-issue pool. This selects k* (7.5).
- Test, open models only: RAGTAG at every k in the grid, 3,300 queries, 3,300-issue pool. The run at k* is the result used in RQ2. The other four are descriptive and select nothing.

### 8.2 RQ2: main comparison on the test set

| Method | Open models | API model |
|---|---|---|
| Zero-shot | 1 run | 1 run |
| RAGTAG at k* | 1 run | 1 run |
| Random at k* | 3 seeds | seed 1 |
| Balanced random at k* | 3 seeds | seed 1 |
| Own-project random at k* | 3 seeds | seed 1 |
| Neighbour vote at k* | CPU | CPU |
| LoRA | 3 seeds | not run |

### 8.3 RQ3a: leave one project out

For each of the 11 projects, remove its 300 training issues from the pool and predict its 300 test issues. Concatenate the 11 folds into one prediction file of 3,300 issues.

- RAGTAG at k*, retrieving from the remaining 3,000 issues. All open models and the API model.
- LoRA trained on the remaining 3,000 issues with the unchanged recipe and seed 3407. That is 11 fine-tunes per open model.
- Zero-shot does not use the pool, so its RQ2 result is the reference line.
- The random baselines are not rerun. A random draw from the full pool already comes from other projects 91% of the time.

Report the drop for each method, defined as the full-pool score minus the leave-one-out score. For LoRA the full-pool score is the seed-3407 run. Also report, for the full pool, the share of the k* retrieved neighbours that come from the query's own project.

Present the prompting results for each model as one small table that crosses how examples are chosen with where they come from:

| | Own project only | All projects | Other projects only |
|---|---|---|---|
| Similar examples | not run | RAGTAG | RAGTAG, leave one project out |
| Random examples | Own-project random | Random | not run (Random is already 91% other-project) |

### 8.4 RQ3b: label budget

Use the nested subsets in `data/label_budget.csv`: 330, 825 and 1,650 training issues (10%, 25%, 50%), stratified by project and label. The 100% point is the RQ2 result. Open models only.

- RAGTAG at k* with the pool restricted to the subset. k* is not re-tuned; state this.
- LoRA trained on the subset with the unchanged recipe (3 epochs), seed 3407.

Report one figure: macro F1 against the number of labeled issues, with one line each for RAGTAG and LoRA, and zero-shot as a horizontal line.

### 8.5 RQ4: cost runs

See section 10. The timing runs use the 330 issues in `data/timing_subset.csv`.

### 8.6 Size of the study

| Per open model | Count |
|---|---|
| Prompting runs on validation (495 issues) | 6 |
| Prompting runs on test (3,300 issues) | 19 |
| LoRA fine-tunes | 17 |

Expect roughly 200 to 300 A100 GPU-hours in total for the four open models. The earlier runs of three of these models took 13 to 26 minutes for zero-shot and 42 to 107 minutes for RAGTAG on the test set at an 8,192 cap. Prompts are longer now.

## 9. Statistics

**Primary metric.** Macro F1 over the 3,300 test issues, computed once on the concatenated predictions. Never average per-project scores. Report it as a percentage with one decimal.

**Secondary metrics.** Per-class precision, recall and F1, in one table, for zero-shot, RAGTAG and LoRA only.

**Methods with several seeds.** Report the mean and the standard deviation over seeds, and list the per-seed values in the appendix or replication package.

**Intervals.** For every difference between two methods on the same model, use a paired bootstrap over test issues with 10,000 resamples and a fixed random seed, and report the 95% percentile interval. For a method with several seeds, compute the metric per seed inside each resample and average over seeds. State in the paper that these intervals reflect test-set sampling only.

**p-values.** For every such difference, run a paired permutation test: swap the two methods' predictions per issue with probability one half, 10,000 times, two-sided. For a method with several seeds, test each seed and keep the largest p-value.

**Multiple comparisons.** The primary family is RAGTAG against each of zero-shot, random, balanced random, own-project random, the vote and LoRA, on each model. That is 29 comparisons. Apply Holm's correction over the family. Intervals are reported unadjusted and labelled as such.

**Project structure.** Issues from one project are not independent. As a robustness check for the RAGTAG-versus-LoRA and RAGTAG-versus-random comparisons, also report a bootstrap that resamples the 11 projects, and the number of projects on which each method scores higher. `legacy/scripts/experiments/newllms/posthoc_test.py` has a project bootstrap to start from.

**RQ3.** For each model, report each method's drop with its interval, and the difference between RAGTAG's drop and LoRA's drop with its interval.

**No equivalence testing.** Do not define a margin and do not test for equivalence or non-inferiority.

## 10. Cost protocol (RQ4)

All measurements must come from one GPU type, named in the paper. Use the OSC Ascend A100 40 GB unless you have a reason not to. A timed job must not share its GPU and must not have been interrupted.

**One-off cost.**
- LoRA: training time and peak GPU memory of the main run (mean of the three seeds).
- RAGTAG: time to embed the 3,300 training issues and build the index, and the time of the validation sweep that selects k.

**Per-issue cost,** measured on the 330 timing issues for zero-shot, RAGTAG at k* and LoRA inference:
- Mean input tokens per issue.
- Latency per issue at batch size 1, excluding model loading and the first 10 warm-up prompts. For RAGTAG include the time to embed the query and search the index.
- Throughput in issues per second at the largest batch size that fits in memory, trying 1, 2, 4, 8, 16 and 32.
- Peak GPU memory during inference.

**Break-even.** With C the one-off cost in GPU-seconds and t the per-issue time at the best batch size:

`N* = (C_LoRA - C_RAGTAG) / (t_RAGTAG - t_LoRA)`

N* is the number of classified issues after which LoRA has been the cheaper choice. Report it with and without RAGTAG's validation sweep in C_RAGTAG. If `t_RAGTAG <= t_LoRA` there is no break-even and RAGTAG is cheaper at any volume; say so.

**API model.** Report dollars per 1,000 issues for zero-shot and RAGTAG, from the logged token usage and the list price on the day of the run.

Do not report any saving as a single headline percentage.

## 11. Analyses from saved predictions

These need no new runs. Produce one figure with panels and at most one small table.

1. RAGTAG accuracy minus zero-shot accuracy, by quartile of the similarity of the most similar neighbour.
2. The same difference by the share of own-project issues among the k* neighbours.
3. RAGTAG accuracy and LoRA accuracy by issue length tercile, and separately for the issues that LoRA truncates at 2,048 tokens and those it does not.
4. Confusion matrices for zero-shot, RAGTAG and LoRA, pooled over open models, with the question-to-bug rate stated.
5. Complementarity of RAGTAG and LoRA: the share of issues where both are right, only one is right, and neither is right.

## 12. Checks and gates

### 12.1 Start-up checks in every prompting run

- The data checksums match.
- The pool has the expected size: 2,805, 3,300, 3,000, 330, 825 or 1,650.
- No query `uid` is in the pool, and no pool issue has `split == test`.
- The rendered zero-shot prompt ends with the expected tail for the model. For the three known models the tails are `<think>\n\n</think>\n\n<label>` (Qwen3.5), `<|channel>thought\n<channel|><label>` (Gemma 4) and `[/INST]<label>` (Ministral 3). For Granite, find the thinking-off form from its model card, confirm that generated text contains no reasoning, and then fix the expected tail in the code.
- The three label tokens are distinct.
- The run writes its effective configuration next to its predictions: model id and revision, quantization, cap, k, examples file and its hash, pool size, seed, GPU name, library versions and git commit.

### 12.2 Smoke tests, once per model, before real runs

- Prompting: run `legacy/scripts/experiments/newllms/smoke.py` after adding the model. It checks the tokenizer, the prompt tail, the label tokens and the parse rate on 10 issues.
- LoRA: train on 64 training issues for 10 epochs and predict those same 64 issues with the rule of 7.8. Accuracy must be at least 0.95. A lower value means the training text and the inference prompt do not match, or the adapter is not applied.

### 12.3 Gates

| Gate | Condition | If it fails |
|---|---|---|
| G1, after smoke tests | All checks of 12.1 and 12.2 pass for a model | Fix or follow 7.8 and 16 |
| G2, after test zero-shot | Macro F1 is within 0.01 of the earlier result: 0.684 (Qwen3.5), 0.699 (Gemma 4), 0.638 (Ministral 3) | The prompt, tokenizer or quantization differs from the earlier runs; find out why before going on |
| G3, after the validation sweep | k* is written in `DECISIONS.md`; validation F1 at k* is above validation zero-shot | If retrieval does not help on validation, check the neighbour files first |
| G4, after each test run | 3,300 predictions, one per test `uid`; no class has fewer than 5% of predictions | A collapsed or incomplete run is a bug, not a result |
| G5, after LoRA main runs | The three seeds are within 0.03 macro F1 of each other | Inspect the training logs of the outlier |

Granite has no earlier result, so G2 does not apply to it. Earlier RAGTAG results (0.751, 0.780 and 0.739 for the three known models) used a different pool and cap. New results should be in that region but are not gated on it. See `docs/PRIOR_RESULTS.md`.

A result that is surprising but passes the gates is a result. Report it.

## 13. Outputs and logging

```
runs/<model_tag>/<run_id>/
    preds.csv       uid, gold, pred, lp_bug, lp_feature, lp_question, generated, prompt_tokens, truncated, time_s
    config.json     effective configuration (12.1)
    metrics.json    macro F1, per-class metrics, truncation rate, mean tokens
neighbors/          retrieved-neighbour files and similarity scores
analysis/           scripts that turn runs/ into every table and figure
DECISIONS.md        dated log: k*, deviations, API spend, anything decided
RUN_REGISTRY.csv    status of every planned run
```

- `preds.csv` holds no issue text. Commit `runs/` to git. Do not commit model weights or adapters.
- Every number, table and figure in the paper must be produced by a script in `analysis/` from the files in `runs/`. No number is typed into the paper by hand.
- New code goes in `src/`. The code in `legacy/` is the starting point and a reference; see `legacy/README.md` for what is stale in it.

## 14. Order of work

1. **Access and setup.** Get the accounts in `docs/COMPUTE.md`. Build the environments. Verify the data checksums.
2. **Code changes.** Apply the changes listed in `legacy/README.md`. Add Granite. Write the retrieval script and the API runner.
3. **Smoke tests** for each model, prompting and LoRA. Gate G1.
4. **Retrieval.** Build all neighbour files (7.1).
5. **Zero-shot on test** for the open models. Gate G2.
6. **RQ1 validation sweep.** Select and record k*. Gate G3.
7. **RQ1 and RQ2 test runs** for prompting methods. Gate G4.
8. **LoRA main runs,** three seeds. Gates G4 and G5.
9. **RQ3** ablations.
10. **RQ4** timing runs.
11. **API model:** validation sweep, repeat run, test runs, leave-one-out run.
12. **Analysis:** statistics (9), figures (11), tables (15.4).
13. **Writing** (15).

Steps 8 to 11 do not depend on each other and may run in parallel.

## 15. The paper

### 15.1 Venue and format

The venue is decided with your supervisor. Write the experiments so that they do not depend on a page limit. If the venue is double-blind, note that a 2026 master's thesis describing the earlier version of this work is public; check the venue's policy on prior theses.

### 15.2 What to keep and what to rewrite

| Part of the old paper | Action |
|---|---|
| Motivation for issue classification | Keep |
| Introduction | Rewrite. State the gap before the study: prior work compares prompting and fine-tuning without controlling how examples are chosen, on one model family, or without matched data. Then state the questions and findings |
| Related work | Keep and extend. Add De Vito et al., "Advancing LLM-Based Issue Report Classification with Explained Few-Shot Learning, Intent Extraction, Ensemble, and Summarization", ACM TOSEM 2026, doi:10.1145/3815577 (notes in `reference/devito_tosem2026.md`); they use fixed synthetic examples, four classes, and no LoRA. Position against Dinç and Tüzün, "Judge the Votes", AIware 2025, the closest retrieval few-shot study |
| Approach | Rewrite around RAGTAG only. Remove VOTAG and BRAGTAG as methods. Give the full retrieval setup (7.1) and the prompt |
| Setup | Rewrite from sections 5 to 10 of this document |
| Results | New, one subsection per research question |
| Discussion | New, from the results |
| Threats | Rewrite (15.5) |
| Data availability | Keep the statement; build a new replication package from this repository |

Statements in the old paper that are wrong and must not be carried over:

- "We ran the experiments three times and report the average." There was one run per configuration.
- That all experiments ran on one NVIDIA L40. The hardware was mixed.
- Any wording that implies the split is the one of Heo and Lee.
- The failure analysis percentages in the old discussion (wrong template 77%, hybrid intent 13%, label noise 9%). They were not blind-coded and a later check did not reproduce them.

### 15.3 Claims

Write claims as measured differences. Use this form: "RAGTAG trails LoRA by 2.1 points (95% interval 0.9 to 3.3) on Qwen3.5-9B", or "RAGTAG leads random few-shot on all five models".

Do not use the words "indistinguishable", "equivalent", "comparable", "on par" or "matches" for any pair of methods. A difference whose interval includes zero is reported as "no significant difference", with the interval.

Removed claims: "11x less labeled data", "33% less GPU memory", and "the model can be swapped without retraining". In place of the last, report that k* and the score differ by model, with the numbers.

The paper must be written so that either outcome is a result. The earlier study suggests that LoRA on the pooled data will lead RAGTAG by a few points, and that RAGTAG will lead the random baselines and zero-shot. If that happens, the paper says so and the contribution is the controlled comparison, the data-dependence results of RQ3 and the cost results of RQ4. Do not tune anything to change the outcome.

### 15.4 Tables and figures

| Item | Content |
|---|---|
| Table, RQ1 | k* per model, validation F1 at k*, test F1 at k*, best test k and its F1 |
| Figure, RQ1 | Validation and test curves over k, one panel per model |
| Table, RQ2 (main) | Rows are methods, columns are the five models; macro F1, and the difference to RAGTAG with its interval |
| Table, RQ2 per class | Per-class F1 for zero-shot, RAGTAG and LoRA |
| Table, RQ3a | Full pool, leave one project out, and the drop, for RAGTAG and LoRA; own-project neighbour share |
| Figure, RQ3b | Label-budget curve (8.4) |
| Table, RQ4 | One-off cost, per-issue cost, break-even, API dollars |
| Figure, analysis | The panels of section 11 |

### 15.5 Threats and limitations to state

- Three labels and one benchmark of 11 projects.
- One embedding model, which reads only the start of long issues.
- The split is temporal within each project and label. In this benchmark the labels of a project were sampled from different periods, so creation date carries label information. This can inflate the value of own-project examples in RQ3a.
- The issues are public and may be in the training data of every model, including the API model.
- LoRA uses one fixed recipe and was not tuned. RAGTAG's k was tuned on validation.
- LoRA sees at most 2,048 tokens of an issue, while prompting sees more. Report the affected share (analysis 3).
- The validation set has 495 issues, so nearby values of k are not separable; the test curve of RQ1 shows how much the choice matters.
- Intervals reflect test-set sampling, not training randomness, except where seeds are reported.

## 16. When something goes wrong

- A failed gate is never worked around. Find the cause.
- You may change code freely to make the protocol run. You may not change the protocol: the data, the grid, the selection rule, the prompts, the LoRA recipe, the statistics, or the list of runs. The only permitted deviations are the ladders in 6 and 7.8.
- Every deviation, however small, gets a dated line in `DECISIONS.md` with the reason, and a sentence in the paper's setup section.
- Ask your supervisor before: replacing a model, exceeding the API budget, adding a test-set run, or dropping an experiment.
- Never invent, estimate or copy a number that a run did not produce. A missing result is reported as missing.

## 17. Out of scope

BRAGTAG, VOTAG as a method, project-specific indices, the Qwen2.5 models, encoder baselines, other embedding models, prompt engineering, tuning of LoRA hyperparameters, class-balanced retrieval and combining LoRA with retrieved examples. Do not add them.
