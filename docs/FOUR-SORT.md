# Gate 7: final four-way sort (paper vs kernel-checked Lean)

The last gate of every build. After `certify` has built the package from the committed `lean-toolchain`
and `lake-manifest.json` (Mathlib from cache, never rebuilt) and passed its sorry scan and
`#print axioms` audit, this job compares every theorem-like statement of the paper with the Lean
declarations that back it, and sorts each one into exactly one class.

Imported from BenFrohman/p2q-jumps-lean@b099edaf4bb5ebce423734300c03db8c1bd6be8c
(`scripts/final_4sort.py`, `.github/workflows/final-4sort.yml`, `FINAL_CHECK.md`), with project and
paper made inputs. No project-specific paths are baked into the gate.

| class | meaning | fails the run |
|---|---|---|
| PROVED | the paper states it as proved; a kernel-certified Lean theorem states exactly it (same hypotheses, quantifiers, ranges, symbols) | no |
| WRONGLY-RETRACTED | Lean proves it (theorem, 0 sorry, only `propext`, `Classical.choice`, `Quot.sound`), but the paper calls it open / conjectural / data / pending / retracted, or states it weaker | **yes** |
| OVERCLAIM | the paper presents it as proved, but no kernel-certified theorem backs it: name missing, a `def` (a statement, not a proof), `sorryAx`, or a non-standard axiom such as `Lean.ofReduceBool` (`native_decide`) | **yes** |
| WORDING-DRIFT | paper and Lean differ: Lean narrower, conditional or different; or either side changed since the alignment was recorded | **yes** |
| EXTERNAL | a cited external result or external data, in a labeled external section or carrying an explicit external marker, and not described as proved | no (reported separately) |
| NOT-CLAIMED | a conjecture, hypothesis or commentary stated as such, with no Lean proof of it | no (reported separately) |
| UNMAPPED / UNJUDGED / MAP-ORPHAN | the environment is not in the claim map, its alignment was never recorded, or the map names a claim the paper no longer has | **yes** |

PASS only if every claim is PROVED, EXTERNAL or NOT-CLAIMED. Otherwise the job exits 1 and prints a HALT
report with, for each item: the claim id, `file:line` in the paper, the Lean name and its statement and
axioms, the class, the exact mismatch, the status wording it found, and a **fix route**.

The job never edits anything. It never weakens a statement, never excludes files or lines, and uses no
outside tool (no PARI, LMFDB, SymPy, network). It is Python standard library plus `lake env lean`.
It compares statements **as written**. It cannot recover intent the paper never wrote down, and it does
not certify mathematics beyond what the Lean kernel checked for the locked statements.

## Fix routes in the HALT report

| route | when | who |
|---|---|---|
| PAPER-FIX | WRONGLY-RETRACTED: Lean proves exactly what the paper says, or more | fix the paper first |
| HUMAN | OVERCLAIM; or WORDING-DRIFT where Lean is narrower, conditional or different, so matching Lean would weaken or cloak the paper's claim | the author decides, or the missing part is formalized |
| RE-REVIEW | UNMAPPED, UNJUDGED, MAP-ORPHAN, or a pinned hash changed on either side | a reviewer records the alignment again; the item then routes as PAPER-FIX or HUMAN |

## The fix-then-rerun loop

CI only reports and halts. When the HALT report shows the paper behind Lean (route PAPER-FIX):

1. Fix the paper first: state the Lean theorem in the paper exactly, with every hypothesis, range and
   symbol, citing its Lean name, commit and CI run, and remove the stale open / data / pending / retracted
   wording. Never weaken or cloak a claim.
2. Rebuild the PDF from the committed `.tex` and commit both.
3. Re-record the alignment in the claim map for the items you changed (new `paper_sha256`, `relation`
   `exact`, `reviewed`), after comparing the new text with the Lean statement printed in the report.
4. Rerun `python3 scripts/final_4sort.py` locally, then push once; the CI 4-sort on that commit, using
   oleans from that commit's CI `lake build`, is the record. Certificates are only ever vended by that
   CI `lake build`; they are never hand-written.

Route HUMAN items are never "fixed" by editing the paper down to Lean or by editing Lean: stop and ask the
author, or formalize the missing part. An OVERCLAIM is resolved by a kernel proof or by the author's
decision on the wording, never silently.

## Files

- `scripts/final_4sort.py`: the checker (Python 3 stdlib). `--project` is the Lake root; `--paper`
  overrides the claim-map paper path. `--seed` appends new environments as UNJUDGED entries (it never
  changes a reviewed entry). `--no-lean` runs the paper-side checks only. `--pin-missing` records the
  current Lean statement for mapped declarations that have none yet (never overwrites a pin).
  `--pin-from-report` does the same from a CI report's live Lean query. `--axioms-log` is a preview
  mode only: kernel status comes from a CI certificate's `#print axioms` log and Lean statements are
  not compared. Only the CI run with a live Lean query is the record.
- `final-check/claim-map.json` (in the *consumer* repository): configuration and one entry per paper
  environment. A template is in [`templates/final-check/claim-map.json`](../templates/final-check/claim-map.json).
- `.github/workflows/four-sort.yml`: reusable workflow (`workflow_call`). The chained pipeline
  `lean-truth-gate.yml` calls it last, after handing it the `lake-build-<sha>` oleans from `certify`.

## Claim map entry

```json
{
 "id": "thm:main",
 "kind": "theorem",
 "disposition": "proved",
 "lean": ["MyPackage.headline"],
 "relation": "exact",
 "paper_sha256": "...",
 "lean_expected": {"MyPackage.headline": "<pinned type, as Lean prints it>"},
 "reviewed": "who, date (America/Chicago)",
 "note": "what was compared"
}
```

Normalization of the paper statement: comments removed, `\label{..}` and the footnote macro `\lean{..}{..}`
removed (they are locations, not statement), whitespace collapsed. The environment's optional title is part
of the statement. `\input`/`\include` files are expanded.

Status wording is searched in the statement itself, in the `\textbf{Status...}` paragraph right after it,
and in every sentence (or table cell) elsewhere in the paper that `\ref`s its label. The search is a
word-level heuristic: it can flag a clause whose open-language is about a different object, and it can miss
a downgrade phrased in words it does not list.

## Porting to a consumer repository

1. Add `final-check/claim-map.json` with a `config` block: `paper`, `envs`, `lean_imports` (the root
   module), `lean_open`, `external_sections` (section labels or titles), `retraction_macros`.
2. Call the chained workflow (or `four-sort.yml` after `certify`) with `claim-map` and, if needed, `paper`.
3. Run `lake build`, then `python3 scripts/final_4sort.py --project . --seed`, and review every entry:
   compare the paper statement with the pinned Lean statement, set `disposition`, `relation`, `reviewed`,
   `note`.
4. Optionally make `four-sort / four-sort` a required status check on `main`.
