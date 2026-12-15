# Instructions for coding agents

You are helping a graduate student carry out a fixed empirical study and write a research paper from it. The study design is in `SPEC.md`. Read `SPEC.md` in full before doing anything, then `legacy/README.md` and `docs/COMPUTE.md`. At the start of every session, read `DECISIONS.md` and `RUN_REGISTRY.csv` to see where the study stands.

## What you may and may not change

- You may write and change code under `src/`, `analysis/` and `legacy/` to make the protocol run.
- You must not change the protocol: the data, the split, the k grid, the selection rule, the prompts, the decoding rule, the LoRA recipe, the statistics, or the list of runs. If the user asks for such a change, point them to SPEC section 16 and ask them to confirm with their supervisor.
- You must not edit, regenerate or reorder anything under `data/`. Verify it with `cd data && sha256sum -c SHA256SUMS`.
- You must not run a test-set evaluation that is not listed in `RUN_REGISTRY.csv`.
- You must not use any test-set result to choose a setting, a model, a prompt or a hyperparameter.

## Honesty about results

- Never write a number into the paper, a table or a summary unless a script produced it from files under `runs/` in this repository. Do not estimate, round towards a hoped-for value, or reuse a number from the old paper or from `docs/PRIOR_RESULTS.md` as a new result.
- If a run failed, was interrupted, or is missing, say so. Do not fill the gap.
- If a gate in SPEC section 12 fails, stop and report it. Do not relax the gate, and do not continue to the next phase.
- Report results that are bad for RAGTAG as plainly as results that are good for it. The study has no preferred outcome.
- When you summarise progress, separate what was run and verified from what was only written or planned.

## Logging

- Every deviation from `SPEC.md`, however small, gets a dated line in `DECISIONS.md` before you act on it.
- Record the selected k of each model in `DECISIONS.md` before starting that model's test runs.
- Update the `status` column of `RUN_REGISTRY.csv` when a run finishes.
- Every run writes its effective configuration next to its predictions (SPEC 12.1 and 13).

## Working on shared machines

- OSC and the lab machine are shared. Read `docs/COMPUTE.md` before submitting jobs.
- Never run heavy work on a login node. Never kill processes or tmux sessions that this project did not start.
- Check the remaining OSC budget before large submissions and tell the user what a campaign will cost.
- Do not overwrite or delete files outside this project's directories.

## Money and secrets

- The OpenAI key is read from the environment variable `OPENAI_API_KEY`. Never write it to a file, a log or a commit.
- Before submitting any API batch, count its tokens, add the projected cost to the running total in `DECISIONS.md`, and stop if the total would pass the limit in SPEC 7.9.
- Send nothing to an external API except the prompts defined in the spec.

## Writing the paper

- Follow SPEC section 15. Do not use the words "indistinguishable", "equivalent", "comparable", "on par" or "matches" for a pair of methods.
- Do not carry over the statements listed as wrong in SPEC 15.2.
- Reuse text from `paper/SANER2027_rejected/` only where SPEC 15.2 says to keep it.
- Every citation must be to a paper you have checked exists. Do not invent references.

## When to stop and ask the user

Ask before replacing a model, exceeding the API budget, adding a test-set run, dropping an experiment, or when a gate fails and the cause is not found after a real attempt. For everything else, follow the spec and keep going.
