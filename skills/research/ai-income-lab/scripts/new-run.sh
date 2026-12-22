#!/usr/bin/env bash
# Scaffold direktori run AI Income Lab.
#   scripts/new-run.sh <slug>
# Direktori dasar bisa dioverride: AI_INCOME_LAB_RUNS=/path
set -euo pipefail
slug="${1:?usage: new-run.sh <slug>}"
root="${AI_INCOME_LAB_RUNS:-$HOME/.hermes/cache/ai-income-lab/runs}"
dir="$root/$(date +%Y-%m-%d)-$slug"
mkdir -p "$dir"
here="$(cd "$(dirname "$0")" && pwd)"
cp "$here/../templates/profile.yaml" "$dir/profile.md"
cp "$here/../templates/run-report.md" "$dir/report.md"
printf 'run: %s\n' "$dir"
