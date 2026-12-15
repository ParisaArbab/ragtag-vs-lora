# Compute: what exists, how to get access, and what to watch for

Two GPU resources were used for the previous study and are available to the lab: the Ohio Supercomputer Center (OSC) and a lab machine at BGSU. This document describes both, tells you what to request, and lists the problems that already cost time once. The numbers were measured between September and October 2026; check anything that matters before relying on it.

## 1. Access to request first

None of this comes with the repository. Request it in your first days, because some of it takes time.

| What | Needed for | How to get it |
|---|---|---|
| OSC account on project `PCS0289` | Almost all GPU work in this study | Create an account at my.osc.edu and ask the lab PI, Dr. Heydarnoori, to add you to project `PCS0289` |
| Account on the BGSU lab machine | Optional: smoke tests, CPU analysis, small runs | Ask the PI for a user account on the lab server (host name `heydarnoori`) and for its address |
| BGSU Computer Science VPN | Reaching the lab machine | Ask the PI or department IT for access to `csvpn.bgsu.edu` |
| OpenAI API key | The API model (SPEC 7.9) | Ask your supervisor. Budget about $230 |
| Hugging Face account and token | Downloading the open models | Create one, and accept the licence on each model page that asks for it (check `google/gemma-4-12B-it`) |
| Git remote for this repository | Version control and moving code to OSC | Create a private repository and push this package |

Ask whether you need the lab machine at all. OSC alone is enough for the whole study. Request the lab machine if you want an always-on box for smoke tests and analysis.

## 2. Which machine for what

| Resource | Hardware | Use it for | Limits |
|---|---|---|---|
| OSC Ascend, partition `preemptible-nextgen` | NVIDIA A100 40 GB, one GPU per job | All prompting runs and LoRA runs. All timing runs of RQ4 | Starts at once, many jobs in parallel. Jobs can be cancelled and are not requeued. One-day limit |
| OSC Ascend, partition `debug-nextgen` | A100 | Smoke tests | Two jobs, one GPU each, short |
| OSC Cardinal, partitions `gpu` and `debug` | NVIDIA H100 94 GB | Only if something does not fit in 40 GB | The regular queue had waits of about ten days. `debug` allows two one-hour jobs |
| BGSU lab machine | One RTX 4090 24 GB, Ubuntu 24.04 | Smoke tests, CPU analysis, retrieval | Shared with other lab members and projects. Reachable only through the VPN |
| Your laptop | No GPU needed | Code, git, analysis, writing, driving OSC | |

The 4-bit models of this study need roughly 8 to 12 GB for inference at short prompts and more at 16,384 tokens. They fit on the A100. Whether LoRA training of the 12B model fits in 24 GB on the lab machine has not been tested.

All cost measurements for RQ4 must come from one GPU type. Use the Ascend A100 for every timed run, including the three main LoRA runs per model.

The lab machine and OSC cannot reach each other. To move files between them, copy through your laptop.

## 3. OSC

### 3.1 Basics

- Log in with `ssh <your_osc_user>@cardinal.osc.edu`. No VPN is needed. Cardinal and Ascend share one home directory.
- Submit Ascend jobs from the Cardinal login node with `sbatch -M ascend ...`. Check them with `squeue -M ascend` and `sacct -M ascend`.
- `sbatch --test-only ...` prints the estimated start time without submitting.
- Request 12 CPUs with one GPU (`--ntasks-per-node=12`) to get about 48 GB of RAM.

### 3.2 Budget and storage

- The project budget is shared by the whole lab. `OSCusage` shows what is left. It was $48.67 on 2026-12-11 and is used by the whole lab. That is not enough for this study with a safety margin, so ask the PI about the budget before you start.
- Measured rate: the earlier runs on Ascend `preemptible-nextgen` (one A100 with 12 CPU cores per job) were billed about $0.13 per job-hour. One GPU on Cardinal was about $0.11 per hour.
- Expected cost of this study: 200 to 310 job-hours, so about $25 to $40, and $50 to $60 with room for failed jobs and debugging. Roughly half is the prompting runs and a third is LoRA.
- Check the current balance before every large submission, and tell your supervisor what the campaign will cost.
- Your home directory has a 500 GB and one-million-file quota. Put virtual environments, code and outputs there.
- The project space `/fs/ess/PCS0289` has 2 TB but a limit of 200,000 files for the whole lab, and it was 97% full. Put only large files with few entries there, such as model weights. A virtual environment created there fails with "Disk quota exceeded". Do not touch other people's directories.
- The weights of three of the four models were already cached at `/fs/ess/PCS0289/rag_next/hf_cache` (`Qwen/Qwen3.5-9B`, `google/gemma-4-12B-it`, `mistralai/Ministral-3-8B-Instruct-2512-BF16`). Check that the directory is readable for you and reuse it. Granite must be downloaded.

### 3.3 Workflow that worked

The job scripts in `legacy/scripts/experiments/newllms/osc/` implement this. They contain the placeholder `YOUR_OSC_USER`, which you must replace.

1. Sync the repository to your OSC home.
2. Build the environment and download weights as CPU batch jobs (`setup_nm.sbatch`, `prefetch_nm.sbatch`). Compute nodes have internet access.
3. Run a smoke test on `debug-nextgen`.
4. Split each real run into shards and submit them to `preemptible-nextgen`. Each shard writes a marker file when it finishes. `launch_nm.sh` submits only shards that have no marker and no queued or running job, and gives up on a shard after two failures in a day. `watch_nm.sh` calls it in a loop from your laptop.
5. Pull the outputs back and merge the shards.

This pattern makes cancelled jobs harmless for prompting runs. LoRA training has no such protection: a cancelled training job starts again from zero unless you add checkpointing. Keep each fine-tune in its own job, and count only uninterrupted runs for timing.

### 3.4 Problems already met on OSC

1. Login nodes kill any process after 20 CPU-minutes. Installs, environment builds and downloads must run as batch jobs.
2. A `torch` installed with `pip --user` in `~/.local` shadows the one in any virtual environment and causes obscure import errors. Set `export PYTHONNOUSERSITE=1` in every job.
3. An environment built on the cluster's own Python module exists on one cluster only. For one environment that works on both Cardinal and Ascend, use a Python managed by `uv` under your home directory, as `setup_nm.sbatch` does.
4. Jobs submitted from Cardinal to Ascend inherit Cardinal's compiler settings, which do not exist on Ascend. Kernels that compile at run time then fail (Qwen3.5 needs this). Put `export CC=/usr/bin/gcc CXX=/usr/bin/g++; unset FC F77 F90 LD_LIBRARY_PATH` in the job script.
5. `sbatch` passes the submitting shell's environment to the job. Pass per-job values with `--export=ALL,VAR=value`.
6. Set `HF_HOME` to the weights cache and `HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1` in GPU jobs so that a job never spends GPU time downloading.
7. Unsloth writes a cache directory into the current directory. Change into your repository copy before starting it.
8. Job dependencies across the two clusters do not work. Wait for a marker file instead.
9. A preempted job is cancelled, not paused. Design every job to be safe to rerun.

## 4. BGSU lab machine

- One RTX 4090 with 24 GB, Ubuntu 24.04, about 1 TB of free disk in 2026.
- It is reachable only through the Computer Science VPN at `csvpn.bgsu.edu`. This is a GlobalProtect VPN with single sign-on and a Duo prompt. On Linux there is no official client. The setup that worked was `openconnect` together with `gp-saml-gui` (https://github.com/dlenski/gp-saml-gui), connecting in gateway mode.
- The machine is shared. Before starting a GPU job, run `nvidia-smi` and wait if someone else is using the card.
- Run anything longer than a few minutes in `tmux`. Other projects have tmux sessions there. End only your own sessions, by name. Never run `tmux kill-server` or `pkill python`.
- The previous student's home directory on this machine holds the archived results of the old paper. You do not need them and must not modify them.

## 5. Software

Two environments are needed, because the prompting runner and Unsloth pin different library versions.

| Environment | Starting point | Known-good versions |
|---|---|---|
| Prompting and retrieval | `legacy/scripts/experiments/newllms/osc/requirements-nm.txt` | Python 3.12, torch 2.10.0, transformers 5.17.0, bitsandbytes 0.50.2 |
| LoRA | `legacy/requirements.txt` | unsloth 2026.4.4, transformers 5.5.0, torch 2.10.0. This is the old stack; the new models will need a newer Unsloth (SPEC 7.8) |

Qwen3.5 needs `transformers` version 5 and the `flash-linear-attention` package. Record the final versions of both environments in the repository and in the paper's replication package.
