#!/usr/bin/env bash
# Runs configs A-D, each in a fresh emulator. Run from anywhere; it cds to the repo root.
set -e
cd "$(dirname "$0")/.."
PY="${PYTHON:-python3}"
mkdir -p results
rm -f results/emulator_rows.jsonl

for cfg in A B C D; do
  case $cfg in
    A) rules=emulator/rules/a_open.rules ;;
    B) rules=emulator/rules/b_auth.rules ;;
    C|D) rules=emulator/rules/c_owner.rules ;;
  esac
  echo "=== Config $cfg ($rules) ==="
  cp "$rules" storage.rules
  npx firebase emulators:exec --only auth,storage --project demo-tea \
    "$PY emulator/run_config.py $cfg"
done

$PY emulator/summarize.py
