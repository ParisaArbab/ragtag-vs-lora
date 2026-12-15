# RAGTAG versus LoRA for issue report classification: handover package

This repository is everything you need to redo the study and write the paper. The previous version of the paper was rejected at SANER 2027. The study has been redesigned to answer the reviews, and the design is fixed in [SPEC.md](SPEC.md). Your job is to implement it, run it, analyse the results and write the paper.

You are expected to work with a coding agent such as Claude Code or Codex. [AGENTS.md](AGENTS.md) holds the rules the agent must follow; Claude Code reads the same rules through [CLAUDE.md](CLAUDE.md).

## Read in this order

1. [reviews/SANER2027_reviews.txt](reviews/SANER2027_reviews.txt): what the reviewers said.
2. [paper/SANER2027_rejected/](paper/SANER2027_rejected/): the rejected paper. A compiled PDF is in the folder.
3. [SPEC.md](SPEC.md): the study. This is the document that matters.
4. [docs/COMPUTE.md](docs/COMPUTE.md): the machines and the access you need to request.
5. [legacy/README.md](legacy/README.md): the existing code and what must change in it.
6. [docs/PRIOR_RESULTS.md](docs/PRIOR_RESULTS.md): earlier results on three of the four models, used as sanity checks, and the technical pitfalls already found.

## What is in the package

| Path | Content |
|---|---|
| `SPEC.md` | Research questions, protocol, every experiment, statistics, cost protocol, checks, and what the paper may claim |
| `RUN_REGISTRY.csv` | Every planned run with a fixed id; you fill in the status |
| `DECISIONS.md` | Log for the selected k, deviations and API spend |
| `data/` | The 6,600 issues with the frozen split, the random-baseline example draws, the label-budget subsets and the timing subset. Frozen; verify with `SHA256SUMS` |
| `tools/make_fixed_files.py` | How the files in `data/` were built. For provenance; do not re-run |
| `legacy/` | Code of the previous study: prompt builder, model runner, LoRA script, evaluation, cluster job scripts |
| `paper/SANER2027_rejected/` | LaTeX sources of the rejected paper, to reuse text from |
| `reviews/` | The three reviews and the meta-review |
| `reference/` | Notes on the paper Reviewer 1 asked us to discuss, and raw numbers of the earlier runs |
| `docs/` | Compute guide and prior results |

What is deliberately not here: the old result files, the Qwen2.5 runs, and side studies that are out of scope. You do not need them.

## First week

1. Request the access listed in section 1 of [docs/COMPUTE.md](docs/COMPUTE.md). Some of it takes days, so do this first.
2. Read the documents above.
3. Verify the data: `cd data && sha256sum -c SHA256SUMS`.
4. Build the environments and run the smoke tests for one model (SPEC sections 12 and 14).

## Rules that are easy to break

- Nothing is ever chosen on the test set. The number of examples k is chosen on the validation set, once, and written down before any test run.
- The files in `data/` are never regenerated or edited.
- The protocol in SPEC.md is not changed to make something run or to improve a number. Code may change; the protocol may not.
- Every number in the paper comes from a script that reads the files in `runs/`.
- A surprising result that passes the checks is a result. The paper reports what was measured, whichever method comes out ahead.

When SPEC.md does not cover a situation, or a gate fails and you cannot find the cause, ask your supervisor. Section 16 of the spec lists the things that always need a question first.
