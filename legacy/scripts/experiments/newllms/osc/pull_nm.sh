#!/usr/bin/env bash
# OSC -> local staging -> lab machine relay of newllms raw outputs (the lab machine and OSC cannot
# reach each other). Incremental (rsync); partial *.tmp parts are skipped.
# Needs LAB_HOST (ssh host of the lab machine) and LAB_REPO (repository path on it).
#   LAB_HOST=... LAB_REPO=... bash scripts/experiments/newllms/osc/pull_nm.sh [staging_dir]
set -euo pipefail
SRC=YOUR_OSC_USER@cardinal.osc.edu:/users/PCS0289/YOUR_OSC_USER/nm/repo/results/issues11k/exploration/newllms/raw
ST="${1:-${NM_STAGE:?staging dir}}"
DST=results/issues11k/exploration/newllms/raw
: "${LAB_HOST:?ssh host of the lab machine}" "${LAB_REPO:?repository path on the lab machine}"
mkdir -p "$ST"
rsync -a --exclude '*.tmp' "$SRC/" "$ST/"
ssh "$LAB_HOST" "mkdir -p $LAB_REPO/$DST"
rsync -a --exclude '*.tmp' "$ST/" "$LAB_HOST:$LAB_REPO/$DST/"
echo "[pull_nm] $(find "$ST" -name 'done_*.json' | wc -l) done markers, $(du -sh "$ST" | cut -f1) relayed"
