#!/usr/bin/env bash
# Copyright (c) 2026 Benjamin Stanley Frohman. All rights reserved.
# Released under Apache 2.0 license as described in the file LICENSE.
# Authors: Benjamin Stanley Frohman
#
# actionlint over every workflow of this repository: lint-workflows.sh [actionlint-binary]
#
# The workflows use GitHub's self-repository reference `$/...` (same repository, same commit as the running
# workflow; documented in the GitHub Actions workflow syntax). actionlint 1.7.12 does not parse `$/` yet, so
# this script lints a temporary copy in which every `$/` reference is rewritten to the equivalent local `./`
# path. actionlint then also resolves the local action and the called reusable workflows and checks their
# inputs. No file and no message is left out; every other line is linted exactly as committed.
set -euo pipefail
AL="${1:-actionlint}"
src="$(cd "$(dirname "$0")/.." && pwd)"
tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT
cp -r "$src/.github" "$src/actions" "$tmp/"
find "$tmp/.github/workflows" -name '*.yml' -exec sed -i 's#uses: \$/#uses: ./#' {} +
n_self="$(grep -c 'uses: \$/' "$src"/.github/workflows/*.yml | awk -F: '{s+=$2} END {print s}')"
echo "lint-workflows: rewrote $n_self \$/ references to ./ in a temporary copy"
cd "$tmp"
git init -q .
"$AL" -color -shellcheck="$(command -v shellcheck)"
echo "lint-workflows: actionlint PASS on $(find .github/workflows -name '*.yml' | wc -l) workflows"
