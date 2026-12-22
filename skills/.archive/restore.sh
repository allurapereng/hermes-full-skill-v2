#!/usr/bin/env bash
# restore.sh — kembalikan skill dari .archive ke /root/.hermes/skills
# Pakai: bash restore.sh            (semua)
#        bash restore.sh <nama>     (satu skill)
set -euo pipefail
BASE="$(cd "$(dirname "$0")" && pwd)"
DEST="/root/.hermes/skills"
mkdir -p "$DEST"
tujuan="${1:-}"
pulih=0
for d in "$BASE"/*/; do
  nama="$(basename "$d")"
  [ -f "$d/SKILL.md" ] || continue
  if [ -n "$tujuan" ] && [ "$nama" != "$tujuan" ]; then continue; fi
  if [ -e "$DEST/$nama" ]; then echo "LEWATI $nama: sudah ada di $DEST"; continue; fi
  cp -a "$d" "$DEST/$nama"
  echo "PULIH $nama -> $DEST/$nama"
  pulih=$((pulih+1))
done
echo "Selesai: $pulih skill dipulihkan."
