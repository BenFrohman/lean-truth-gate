#!/usr/bin/env bash
# Copyright (c) 2026 Benjamin Stanley Frohman. All rights reserved.
# Released under Apache 2.0 license as described in the file LICENSE.
# Authors: Benjamin Stanley Frohman
#
# External kernel re-check of every built module, one module per run:
#   leanchecker_exact.sh MODULES.txt OUT.txt      (run from the Lake project root, after `lake build`)
#
# Extracted verbatim in behavior from the "External kernel re-check" step of
# BenFrohman/p2q-jumps-lean@1f2b324e8d1e .github/workflows/kernel-certificate.yml (post PR #10).
# The stock checker treats its argument as a module-name prefix and replays every matching module in
# parallel, which runs out of memory on a root module that imports the whole library. We therefore run the
# checker's own source with the single change `target.isPrefixOf m` -> `target == m`, once per module,
# sequentially. The job FAILS if the toolchain ships no checker and lean4checker has no matching tag, if the
# exact-match patch is a no-op, or if any module fails to replay.
set -o pipefail
mods="$1"; out="$2"
LEANBIN="$(dirname "$(elan which lean)")"
PREFIX="$(dirname "$LEANBIN")"
VER="$(sed 's/.*://' lean-toolchain | tr -d '[:space:]')"
work="${RUNNER_TEMP:-/tmp}/ltg-leanchecker"
mkdir -p "$work"
if [ -f "$PREFIX/src/lean/LeanChecker.lean" ]; then
  sed 's/target\.isPrefixOf m/target == m/' "$PREFIX/src/lean/LeanChecker.lean" > "$work/LeanCheckerExact.lean"
  echo "checker: leanchecker source shipped with $VER (src/lean/LeanChecker.lean), prefix match -> exact match, run with lean --run" > "$out"
  # diff exits 1 when the patch changed the file; keep it inside `if` so pipefail does not abort.
  # A no-op patch fails the job.
  if diff "$PREFIX/src/lean/LeanChecker.lean" "$work/LeanCheckerExact.lean" | sed 's/^/  patch: /' >> "$out"; then
    echo "FAIL: exact-match patch did not change $work/LeanCheckerExact.lean" | tee -a "$out"
    exit 1
  fi
  check() { lake env lean --run "$work/LeanCheckerExact.lean" -v "$1"; }
elif git ls-remote --exit-code --tags https://github.com/leanprover/lean4checker "refs/tags/$VER" >/dev/null; then
  rm -rf "$work/lean4checker"
  git clone -q --depth 1 --branch "$VER" https://github.com/leanprover/lean4checker "$work/lean4checker"
  cp "$work/lean4checker/Main.lean" "$work/Main.orig.lean"
  sed -i 's/target\.isPrefixOf m/target == m/' "$work/lean4checker/Main.lean"
  (cd "$work/lean4checker" && lake build lean4checker) || exit 1
  echo "checker: lean4checker tag $VER ($(git -C "$work/lean4checker" rev-parse HEAD)), Main.lean prefix match -> exact match" > "$out"
  if diff "$work/Main.orig.lean" "$work/lean4checker/Main.lean" | sed 's/^/  patch: /' >> "$out"; then
    echo "FAIL: exact-match patch did not change $work/lean4checker/Main.lean" | tee -a "$out"
    exit 1
  fi
  check() { lake env "$work/lean4checker/.lake/build/bin/lean4checker" -v "$1"; }
else
  echo "FAIL (checker unavailable): toolchain $VER ships no leanchecker and lean4checker has no tag $VER" | tee "$out"; exit 1
fi
while read -r m; do
  [ -n "$m" ] || continue
  if res=$(check "$m" 2>&1); then echo "$m: OK ($(echo "$res" | grep -c '^replaying') module replayed)"; else echo "$m: FAILED"; echo "$res" | tail -20; fi
done < "$mods" | tee -a "$out"
if grep -q ': FAILED$' "$out"; then exit 1; fi
n_ok="$(grep -c ': OK (' "$out")"; n_mod="$(grep -c . "$mods")"
if [ "$n_mod" -eq 0 ]; then echo "FAIL: no modules to replay (vacuous)" | tee -a "$out"; exit 1; fi
echo "RESULT: $n_ok of $n_mod modules replayed through the kernel, 0 failures" | tee -a "$out"
