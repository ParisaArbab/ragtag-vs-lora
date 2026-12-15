# De Vito et al., TOSEM 2026: "Advancing LLM-Based Issue Report Classification with Explained Few-Shot Learning, Intent Extraction, Ensemble, and Summarization" (doi 10.1145/3815577)

All 49 pages were read with `pdftotext -layout`. Page numbers are PDF pages.

## 1. Datasets
- **NLBSE'23 only.** The source is the NLBSE'23 challenge set: "1.4 million publicly-available issue reports" labelled "bug, feature, question, or documentation" (p.12). NLBSE'24 appears only in related work (p.5).
- **Primary set (p.13–14, Table 1).** It starts from Colavito et al.'s manually verified 200 train / 200 test subset [15]. The authors add 400 more stratified train issues, which two of them re-label (κ=0.93, 22 disagreements). Final split: **600 train / 200 test**. There are **4 classes plus a "Discarded" label**. After re-labelling, the test set has Bug 53, Doc 32, Feature 55, Question 47 and 13 discarded. The annotation rule puts intent first: "Edge cases where technical problems were presented alongside help-seeking language were classified as Questions, prioritizing user intent over technical content" (p.14).
- **Test-set characterisation (p.14, Fig. 11).** The test set is annotated for "detailed descriptions, logs, and stack traces" (κ=0.85). "Detailed description" is defined by the presence of "environment, steps to reproduce, expected and actual results". This is a content flag. It is not used as a template feature.
- **Long-issues set (p.14–16).** It has 60 issues (5 × 4 labels × 3 length bands from 4k to 15k+ tokens). Twelve were discarded, leaving 48 (κ=0.95). In the audit, the 3 issues with no documentation features "corresponded to cases where a large amount of boilerplate template text content was present" (p.16). This is the only other place templates come up.
- **No temporal split.** The train set is the reference pool for synthetic examples; the LLMs are not trained.

## 2. Methods
- **Long-report handling, MapReduce (§3.1, p.7–8).** The text is split into 4,000-token chunks. An "Extract Prompt" runs on each chunk and returns `<<NONE>>` for irrelevant chunks. A "Reduce Prompt" then summarises recursively (Fig. 3: "Your task is to shorten the following texts up to {tokens} tokens…"). This runs only when an issue exceeds 4k tokens.
- **Method 1, Intent Extraction and Classification (§3.2, p.8–10).**
  - Step 1 is an LLM intent summary (Fig. 5, p.9). The prompt steers the summary's opening words: "If the issue involves unexpected behavior… but there is an explicit request or question for assistance, start your summary with: 'The user is asking questions…' For other bugs, start your summary with: 'The user is reporting a bug where…'". It also says "Answer only with the summary, not the classification."
  - Step 2 classifies the summary with hierarchical rules (Fig. 6, p.10), for example "If the user is explicitly asking questions… the classification must be 'Question', even if the user mentions bugs, errors…".
  - Output classes are Bug, Feature, Question, Documentation and **Unknown**.
- **Method 2, Ensemble (§3.3, p.8–9).** Five Method-1 instances vote by majority. Ties are broken by "the first occurrence of the most frequent classification".
- **Method 3, Explained Few-Shot (§3.4, p.9–13).**
  - **The examples are fixed and synthetic. They are not retrieved.** The authors randomly drew a stratified sample of 15 per class (60 in total) from Colavito et al.'s training set. GPT-4o then generated "a similar issue along with an explicit classification rationale" for each one ("co-prompt engineering", p.11).
  - Two authors rated clarity on a 1–5 scale and kept examples scoring ≥4 (50 left, κ=0.78). Near-duplicates (cosine >0.85 with text-embedding-3-small) were pruned, leaving **33 static exemplars: 2 Bug, 12 Question, 7 Feature, 12 Doc** (p.12).
  - Despite the 33 fixed examples, the prompt calls them "examples of issues similar to the new issue" (Fig. 10, p.13).
  - Example rationale (p.13): "**Classification:** Bug **Explanation:** 'The user classified the issue as a "bug" because the nested button's inability to receive touch events when the outer button is disabled is an unintended behavior that needs to be fixed.'"
  - **Rationales appear in the demonstrations only, after the label. At inference the model writes only the label:** "Follow the examples and answer only with the classification." (Fig. 10). Table 8 confirms this: output tokens are 1–5 per issue (p.27).
  - A Summarizer (Fig. 9) is applied only to issues over 4k tokens.
- **Perplexity ensemble (p.21, p.28–29).** Among the five ensemble members, the prediction with the lowest class perplexity is chosen. Table 10 (weighted F1): GPT-3.5 goes from 0.85 to 0.86; GPT-4o stays at 0.92.
- **Adaptive routing (p.41–43, Fig. 17, Table 18).** There are two versions:
  - Privacy-sensitive: use Qwen-2.5 with M3, but switch to M1 for text-only issues over 150 tokens. Weighted F1 rises from 0.92 to 0.94.
  - Unconstrained: escalate to GPT-4o only when the issue is under 500 tokens and Qwen predicts Question (34 issues). This reaches 0.95 at half the cost.

## 3. Models, baselines, results
- **Models (p.17–18).** GPT-4o, GPT-3.5-turbo and Qwen-2.5-32B (run locally in LM Studio). Extra open models are reported only in the replication package.
- **Baselines (p.18).** The NLBSE'23 RoBERTa model [26], SetFit [15], and "the ChatGPT-based approaches proposed in [16]" (Colavito et al. 2024, GPT-3.5 few-shot). All were trained or used with the 600-issue training set.
- **Metrics.** Macro F1 is said to be computed (p.19), but every table reports **weighted F1. No macro F1 is printed.**
- **Table 4 (T=0, p.23): Question F1 / weighted F1**

| Configuration | Question F1 | Weighted F1 |
|---|---|---|
| RoBERTa | 0.82 | 0.81 |
| GPT-3.5 [16] | 0.79 | 0.82 |
| SetFit | 0.90 | 0.87 |
| M1 GPT-3.5 | 0.70 (recall 0.54) | 0.80 |
| M2 GPT-3.5 | 0.84 | 0.86 |
| M3 GPT-3.5 | 0.80 | 0.86 |
| M1 Qwen | 0.89 | 0.89 |
| M2 Qwen | 0.89 | 0.89 |
| M3 Qwen | 0.89 | 0.92 |
| M1 GPT-4o | 0.90 | 0.92 |
| M2 GPT-4o | 0.90 | 0.92 |
| M3 GPT-4o | 0.94 | 0.95 |

- **Temperature (Table 3).** Qwen with M3 drops from 0.92 to 0.71 at T>0.
- **Long issues (Tables 6–7).** MapReduce beats truncation and also beats full-context GPT-4o (M3: 0.94 vs 0.85 vs 0.89).

## 4. Consistency (RQ2, p.21–22, 30–31)
- **What was measured.** Raw agreement and Fleiss' κ across 5 runs, at 4 temperatures. This is label stability across repeated runs. It is not a measure of rationale consistency.
- **Result at T=0.** "All methods achieve near-perfect consistency" (κ 0.93–1.00, Table 11).
- **Qwen with M3 at T>0.** κ falls to 0.73–0.76, described as "architectural incompatibility" (p.31).

## 5. Ablations
- **The only formal ablation is on intent extraction** (Table 5, p.25). Removing it gives M1 GPT-3.5 0.80→0.73 and M2 GPT-3.5 0.86→0.71, with gains of 1–4 points for the other models.
- **Related comparisons** cover long-input processing (MapReduce vs truncation vs direct ingestion) and voting rules.
- **Not ablated:** whether the explanations themselves help M3. There is no run of M3 without rationales.

## 6. Misclassification analysis and taxonomy (RQ3)
- **Protocol (p.22).** Only issues "for which the classification was incorrect in all repetitions" are analysed. Two authors coded 20 jointly, then the rest independently (κ=0.92, p.35).
- **Confusion counts (p.33–35).** Question→bug is the dominant error:
  - GPT-3.5 M1: 9 Q→bug and 8 Q→feature. GPT-3.5 M3: 11 of 12 question errors go to bug.
  - Qwen M1/M2: 4 Q→bug and 2 bug→Q. Qwen M3: 1 Q→bug but 4 bug→Q.
  - GPT-4o M1/M2: 6 and 5 **bug→Q**. GPT-4o M3: 2.
- **The five categories, verbatim (p.35–37):**
  - **"Class overlap"**: "issues exhibit characteristics that align with multiple classes". Example 2 is "Does MPRIS expose Genre? If so it'd be nice to be able to filter on genre".
  - **"Ambiguity"**: "Ambiguous issue reports lack sufficient detail, contain vague or misleading language." Example 3 opens "Hi, I want to report a bug" but is really a question. **The paper's only template statement is here:** "This is also sometimes due to the use of incorrect issue templates, as shown in Example 4, where a user reports a bug, but leaves the default template for asking questions on top of the issue report". Example 4 is `## Ask your Question <!-- Ask your question -->` placed above a bug description (p.35–36). Note the direction: **a leftover question template pushes a bug toward question.**
  - **"Complexity"**: "long, technical descriptions (including snippets of code or execution logs)… Complexity-related misclassifications often involve confusion between question and bug, as some issues start by describing unintended behavior or errors… and then proceed to ask a question". Example 5 is a 400 error followed by "can you please tell me how can I fix this?". The paper says the models "concentrate their attention on the first part" (p.36). This is an attention claim made without any measurement.
  - **"Implicit intent"**: correct classification "depends on the model's ability to read between the lines". Example 6 is OTP "cryptic 'no agencies' error", which is really a feature.
  - **"Other"**: "misclassified for no clear reason… possibly indicating inherent model limitations". It accounts for about half of all errors.
- **Table 13 counts (p.37), order M1/M2/M3:**

| Category | GPT-3.5 | Qwen | GPT-4o |
|---|---|---|---|
| Class overlap | 3/3/0 | 2/2/1 | 2/2/0 |
| Ambiguity | 4/5/3 | 5/5/4 | 4/4/3 |
| Complexity | 4/1/6 | 1/1/2 | 0/0/0 |
| Implicit intent | 5/6/5 | 4/4/3 | 3/3/2 |
| Other | 13/12/7 | 9/9/5 | 7/7/5 |
| Total | 29/27/21 | 21/21/15 | 16/16/10 |

- **Combined analysis (p.38).** "The most frequent confusion, i.e., the one between question and bug, is strongly associated with causes like implicit intent and complexity". GPT-3.5 and Qwen "misinterpret technically detailed inquiries as bug reports". GPT-4o shows "heightened sensitivity to conversational cues" (bug→Q). M3's bug→Q errors are "likely due to the influence of few-shot examples that overemphasize inquiry patterns". Table 19 adds: "Symptom-vs-intent tension drives bug-question confusions" (p.45).
- **Error footprint (Tables 14–17, p.39–41).** Errors cluster in short reports (<90 tokens is 35% of the test set but 65% of complete failures). "no complete failures occur in issues that include logs or stack traces". The ensemble "consolidates" errors: 33 of M1's 43 errors persist in M2.
- **There is no label-noise category.** Label quality is handled only up front, by manual re-labelling.

## 7. Rationales: evaluated or only produced?
- **Only produced, and only for the 33 demonstrations.** The single quality check is a human clarity rating of the synthetic examples (κ=0.78), whose criteria include "lack of logical connections between the report content and the classification rationale" (p.12).
- **The model under test never produces a rationale** ("answer only with the classification"). So there is nothing whose faithfulness could be tested, and no faithfulness, counterfactual or human study of model explanations.
- **Explanation claims are assertions, not results:**
  - "This explanatory component guides the model's reasoning process and helps establish clear decision boundaries between classes" (p.12).
  - "Examples with explanations move the decision boundary from pattern matching to rule-like reasoning" (Table 19, p.45).
  - "transparent rationales" (abstract).
  - "more adaptive and trustworthy deployment strategies" (p.4, referring to perplexity).

## 8. Confidence, robustness, leakage and related issues
- **Perplexity used as confidence.** It is described as "class-level perplexity as a reliable predictor of classification confidence" (p.4). Results by model and method (p.28):
  - GPT-4o M3: d = −1.93.
  - GPT-3.5 M3: not significant.
  - GPT-3.5 M2: not significant.
- **Contradiction in the paper.** p.44 says "Method 3 produces more variable perplexity signals, making it impossible to calibrate trustworthy confidence thresholds", while p.29 says few-shot "creates more calibrated confidence estimates in advanced models".
- **Abstention.** Mentioned only as an implication: "automatically trigger abstention and fallback logic for uncertain cases" (p.30).
- **Not done:** formal calibration metrics (ECE) and temporal splits.
- **Contamination.** Acknowledged only as a threat (p.46).
- **Prompt-sensitivity analysis.** Listed as future work.

## 9. Related work (p.4–6)
- **Cited:** Antoniol 2008, Zhou 2016, Ticket Tagger (Kallis 2019/2021), NLBSE'23 [26] and '24 [27], Colavito 2022/2023/2024, Aracena 2024 (fine-tuned GPT-3.5), Rejithkumar 2024 (T5), Alhindi (ALBERT Jira), Izadi 2022, and Herzig 2013 (misclassification).
- **Bug-report-quality papers** (Bettenburg 2008, Chaparro 2019 on steps-to-reproduce, Soltani 2020) are cited only to justify long issues.
- **Not cited:** retrieval-augmented few-shot work, Schulte et al., and Heo & Lee.

## 10. Threats to validity and future work (verbatim excerpts)
- **Threats (p.46):**
  - "the manual verification of the issue report labels… may have been influenced by annotators' bias".
  - "For the RoBERTa and SetFit baseline models, we used the same hyperparameters… which may not necessarily be optimal".
  - "the inability to verify whether the issue reports in the test set were included in the training data for GPT-3.5, GPT-4o, and Qwen 2.5".
  - "our results are based on a relatively small dataset of GitHub issue reports".
- **Future work (p.47):**
  - "expanding the dataset".
  - "refine our MapReduce-based approach".
  - "incorporating user feedback mechanisms".
  - "reformulating the issue classification task as a multi-label problem".
  - "explore prompt sensitivity analysis by systematically evaluating the impact of semantically similar but differently phrased prompts".
  - p.44 adds "flagging such low-information cases for human review" and fine-tuned open models for short issues.

## 11. Replication package
Reference [18] (p.48): https://figshare.com/s/ebef53fca65adcedfd24, a "private link" with the note "Public DOI will be made available upon acceptance". The package is titled after an earlier working title of the paper ("Beyond Few-Shot Learning: …").

## How it differs from our study
- **Examples.** Their few-shot examples are 33 fixed synthetic demonstrations with written rationales. They are not retrieved, and every issue sees the same ones.
- **Classes and metric.** They use four classes (bug, feature, question, documentation) on an NLBSE'23 subset of 600 train and 200 test issues, and report weighted F1.
- **Models.** GPT-4o, GPT-3.5-turbo and Qwen-2.5-32B. Their trained baselines are RoBERTa and SetFit.
- **Fine-tuning.** No LLM is fine-tuned, so there is no comparison with LoRA.
- **Split.** There is no temporal split.

## Could not determine
- Macro F1 values (computed per p.19 but never printed); class-level ablation numbers (said to be in the replication package).
- Exact clarity scores per exemplar; the full list of the 33 exemplars (only #1 and #33 are printed).
- The class descriptions substituted into the `{description of … classification}` slots in Figs. 5–6, and what "{A Few examples}" in the Method 1 prompt contains.
- How "Unknown" predictions and "Discarded" gold labels enter the metrics.
- Per-category totals of question→bug errors broken down by cause (Fig. 16 shows bars only, with no extractable numbers).
- Results for the additional open models (replication package only).
- Whether the replication link is now public.
