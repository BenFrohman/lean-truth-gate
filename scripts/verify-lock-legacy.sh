#!/usr/bin/env bash
# Copyright (c) 2026 Benjamin Stanley Frohman. All rights reserved.
# Released under Apache 2.0 license as described in the file LICENSE.
# Authors: Benjamin Stanley Frohman
#
# Truth Gate phases for the LEGACY lock format TRUTH_GATE.lock (see docs/LOCK-FORMATS.md). Called by
# scripts/truth-gate.sh, which then prints the classified TRUTH GATE VERDICT. Run from the consumer project.
#
# Derived from BenFrohman/torus-fourier-ns-lemmas@43e250600d88 scripts/verify-lock.sh. Differences:
#   * no draft-folder carve-out: a sorry anywhere in the build log is a KERNEL/PROOF failure;
#   * the kernel audit file comes from the lock ("audit_file", default scripts/TruthGateAudit.lean);
#   * the helper scripts are read from this checkout ($here), not from the consumer's scripts/;
#   * no failure is swallowed: every phase records its exit code in truth-gate-report/phases.tsv.
# Every phase runs, even after an earlier one fails, so the verdict can say which kind of failure happened.
set -uo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
R=truth-gate-report
mkdir -p "$R"
phase() { printf '%s\t%s\n' "$1" "$2" >> "$R/phases.tsv"; }
lockget() { python3 -c "import json,sys;v=json.load(open('TRUTH_GATE.lock')).get(sys.argv[1], sys.argv[2]);print(v)" "$1" "$2"; }

echo "== 1/6 static lock checks (lock form, paper hash, forbidden tokens in every .lean file)"
python3 "$here/truth_gate_check.py" > "$R/static.txt" 2>&1; rc=$?
cat "$R/static.txt"; phase static "$rc"

echo "== 2/6 lock-form lint (paper_claim must not reuse repository Props)"
python3 "$here/truth_gate_classify.py" lint 2>&1 | tee "$R/lint.txt"; phase lint "${PIPESTATUS[0]}"

MOD="$(lockget semantics_module '')"
AUDIT="$(lockget audit_file scripts/TruthGateAudit.lean)"
echo "== 3/6 lake build (default targets)"
lake build 2>&1 | tee "$R/build.log"; phase build "${PIPESTATUS[0]}"
if [ -n "$MOD" ]; then
  echo "== 4/6 lake build $MOD"
  lake build "$MOD" 2>&1 | tee "$R/build-semantics.log"; phase build-semantics "${PIPESTATUS[0]}"
  cat "$R/build-semantics.log" >> "$R/build.log"
fi
grep -F "declaration uses 'sorry'" "$R/build.log" | sed 's/^/sorry in build: /' > "$R/sorry.txt"
if [ -s "$R/sorry.txt" ]; then cat "$R/sorry.txt"; phase sorry 1; else echo "build: no sorry"; phase sorry 0; fi

echo "== 5/6 kernel audit of the lock ($AUDIT: axioms, non-vacuity, transport)"
if [ -f "$AUDIT" ]; then
  lake env lean "$AUDIT" > "$R/audit.txt" 2>&1
else
  echo "TRUTH GATE FAIL: kernel audit file $AUDIT is missing" > "$R/audit.txt"
fi
cat "$R/audit.txt"
if grep -q 'TRUTH GATE AUDIT PASS' "$R/audit.txt" && ! grep -qE 'TRUTH GATE FAIL|error:|sorryAx' "$R/audit.txt"; then
  phase audit 0; else phase audit 1; fi

echo "== 6/6 additional locks (build, sorry scan, kernel audit)"
python3 - <<'PY' > "$R/additional.txt"
import json
for ex in json.load(open("TRUTH_GATE.lock")).get("additional_locks", []):
    print(ex["semantics_module"], ex["audit_file"])
PY
i=0
while read -r XMOD XAUDIT; do
  [ -n "$XMOD" ] || continue
  i=$((i+1))
  echo "-- lake build $XMOD"
  lake build "$XMOD" > "$R/build-additional-$i.log" 2>&1; brc=$?
  cat "$R/build-additional-$i.log"; phase "build-additional-$i" "$brc"
  grep -F "declaration uses 'sorry'" "$R/build-additional-$i.log" | sed "s|^|sorry in $XMOD: |" > "$R/sorry-additional-$i.txt"
  if [ -s "$R/sorry-additional-$i.txt" ]; then phase "sorry-additional-$i" 1; else phase "sorry-additional-$i" 0; fi
  echo "-- kernel audit $XAUDIT"
  lake env lean "$XAUDIT" > "$R/audit-additional-$i.txt" 2>&1
  cat "$R/audit-additional-$i.txt"
  if grep -q 'TRUTH GATE AUDIT PASS' "$R/audit-additional-$i.txt" && ! grep -qE 'TRUTH GATE FAIL|error:|sorryAx' "$R/audit-additional-$i.txt"; then
    phase "audit-additional-$i" 0; else phase "audit-additional-$i" 1; fi
done < "$R/additional.txt"
[ "$i" -gt 0 ] || echo "(none)"
sem_file="$(lockget semantics_file '')"
if [ -n "$sem_file" ] && [ -f "$sem_file" ]; then sha256sum TRUTH_GATE.lock "$sem_file" > "$R/sha256.txt"; fi
exit 0
