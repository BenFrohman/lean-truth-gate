#!/usr/bin/env bash
# Copyright (c) 2026 Benjamin Stanley Frohman. All rights reserved.
# Released under Apache 2.0 license as described in the file LICENSE.
# Authors: Benjamin Stanley Frohman
#
# lean-truth-gate Truth Gate entry point:  truth-gate.sh [project-dir]
#
# Detects the lock format and runs the matching checker, then ALWAYS prints the classified
# TRUTH GATE VERDICT (scripts/truth_gate_classify.py report; classes in docs/FAILURE-CLASSES.md).
#   truth-gate.lock.json  canonical (PipelineHalt verify-lock.sh: preflight, compile Semantics, observation
#                         pass FIRST, lake build with in-build lock, lock script, truth-gate check)
#   TRUTH_GATE.lock       legacy (scripts/verify-lock-legacy.sh)
#   neither, or both      LOCK-FORM failure (a gate that did not run never passes)
# A red verdict is a HALT: report it to the author. Never edit Semantics.lean, the lock or the paper to turn
# it green unless the author has said so (docs/HALT-SEMANTICS.md).
#
# Environment: PIPELINEHALT  command prefix for a built PipelineHalt CLI (canonical format; required)
#              LOCK, LOCK_SCRIPT, GOAL_DECL, MATHLIB_CACHE are passed through to verify-lock.sh.
set -uo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
if ! cd "${1:-.}"; then echo "TRUTH GATE: cannot enter ${1:-.}"; exit 1; fi
R=truth-gate-report
mkdir -p "$R"
: > "$R/phases.tsv"
rm -f "$R/lint.json" "$R/classification.json" "$R/reject.txt" "$R/static.txt"
phase() { printf '%s\t%s\n' "$1" "$2" >> "$R/phases.tsv"; }
export TRUTH_GATE_ROOT="$PWD"

if [ -f truth-gate.lock.json ] && [ -f TRUTH_GATE.lock ]; then
  echo "TRUTH GATE FAIL: two lock files present (truth-gate.lock.json and TRUTH_GATE.lock); the migration step that removes TRUTH_GATE.lock is missing (docs/LOCK-FORMATS.md)" | tee "$R/static.txt"
  phase static 1
elif [ -f truth-gate.lock.json ]; then
  echo "== lock format: canonical truth-gate.lock.json"
  echo "== lock-form lint (paper_claim must not reuse repository Props)"
  python3 "$here/truth_gate_classify.py" lint 2>&1 | tee "$R/lint.txt"; phase lint "${PIPESTATUS[0]}"
  echo "== sorry / admit / native_decide / axiom scan of every tracked .lean file"
  python3 "$here/check_no_sorry.py" > "$R/sorry.log" 2>&1; src=$?
  cat "$R/sorry.log"
  if [ "$src" -eq 0 ]; then : > "$R/sorry.txt"; else sed -e '/^OK:/d' -e 's/^/forbidden token: /' "$R/sorry.log" > "$R/sorry.txt"; fi
  phase sorry "$src"
  if [ -z "${PIPELINEHALT:-}" ]; then
    echo "TRUTH GATE: REJECT missing-pipelinehalt (set PIPELINEHALT to a built BenFrohman/PipelineHalt CLI)" | tee "$R/reject.txt"
  else
    echo "== verify-lock.sh (PipelineHalt Truth Gate checker)"
    REPORT_DIR="$PWD/$R/pipelinehalt" bash "$here/verify-lock.sh" . 2>&1 | tee "$R/verify-lock.log"; vrc=${PIPESTATUS[0]}
    grep -E '^TRUTH GATE: REJECT ' "$R/verify-lock.log" > "$R/reject.txt"
    if grep -q '^== \[3\]' "$R/verify-lock.log"; then
      cp "$R/verify-lock.log" "$R/build.log"
      if grep -q '^TRUTH GATE: REJECT lake-build-failed' "$R/reject.txt"; then phase build 1; else phase build 0; fi
    elif grep -q '^TRUTH GATE: REJECT lake-build-failed' "$R/reject.txt"; then
      cp "$R/verify-lock.log" "$R/build-semantics.log"; phase build-semantics 1
    fi
    if [ "$vrc" -ne 0 ] && [ ! -s "$R/reject.txt" ]; then
      echo "TRUTH GATE: REJECT verify-lock-exit-$vrc" > "$R/reject.txt"
    fi
  fi
elif [ -f TRUTH_GATE.lock ]; then
  echo "== lock format: legacy TRUTH_GATE.lock (migrate: docs/LOCK-FORMATS.md)"
  bash "$here/verify-lock-legacy.sh"
else
  echo "TRUTH GATE FAIL: lock missing: neither truth-gate.lock.json nor TRUTH_GATE.lock exists (propose one; the author approves it in the lock file)" | tee "$R/static.txt"
  phase static 1
fi
python3 "$here/truth_gate_classify.py" report; rc=$?
if [ "$rc" -eq 0 ]; then
  echo "TRUTH GATE PASS at $(git rev-parse HEAD 2>/dev/null || echo unknown)"
fi
exit "$rc"
