#!/usr/bin/env python3
# Copyright (c) 2026 Benjamin Stanley Frohman. All rights reserved.
# Released under Apache 2.0 license as described in the file LICENSE.
# Authors: Benjamin Stanley Frohman
"""Kernel-certificate helper: list this repository's built Lean modules and write a Lean
file that runs `collectAxioms` (the function behind `#print axioms`) on every theorem
declared in them.  Usage: python3 gen_audit.py OUT.lean MODULES.txt   (run from the Lake project root)
Module names follow the lakefile's srcDir (same rule as check_lean_coverage.py)."""
import os, re, subprocess, sys
out, modlist = sys.argv[1], sys.argv[2]
files = subprocess.check_output(['git', 'ls-files', '*.lean']).decode().split()
roots = ['.lake/build/lib/lean', '.lake/build/lib', 'build/lib']
txt = ''.join(open(lf, encoding='utf-8').read() for lf in ('lakefile.lean', 'lakefile.toml') if os.path.isfile(lf))
src_dirs = sorted({d.strip('/').lstrip('./') for d in re.findall(r'srcDir\s*:?=\s*"([^"]*)"', txt)} - {'', '.'}, key=len, reverse=True)
mods = []
for f in files:
    if f.startswith(('.lake/', 'lake-packages/')) or os.path.basename(f) in ('lakefile.lean',):
        continue
    rel = f[:-5]
    cands = [rel] + [rel[len(d) + 1:] for d in src_dirs if rel.startswith(d + '/')]
    hit = next((c for c in cands for r in roots if os.path.exists(os.path.join(r, c + '.olean'))), None)
    if hit:
        mods.append(hit.replace('/', '.'))
mods.sort()
open(modlist, 'w').write('\n'.join(mods) + '\n')
names = ', '.join('`' + '.'.join('«' + p + '»' for p in m.split('.')) for m in mods)
imports = '\n'.join('import ' + '.'.join('«' + p + '»' for p in m.split('.')) for m in mods)
open(out, 'w').write(f"""import Lean
{imports}

open Lean Elab Command

/-- Prints `#print axioms`-style lines for every theorem declared in the listed modules. -/
elab "#kernel_certificate_audit" : command => do
  let env ← getEnv
  let mods : Array Name := #[{names}]
  for m in mods do
    match env.getModuleIdx? m with
    | none => IO.println s!"MODULE NOT LOADED {{m}}"
    | some i =>
      for n in (env.header.moduleData[i.toNat]!).constNames do
        match env.find? n with
        | some (.thmInfo _) =>
          if !n.isInternal then
            let ax ← collectAxioms n
            let axs := ", ".intercalate (ax.toList.map toString)
            if ax.isEmpty then IO.println s!"'{{n}}' does not depend on any axioms [module {{m}}]"
            else IO.println s!"'{{n}}' depends on axioms: [{{axs}}] [module {{m}}]"
        | _ => pure ()

#kernel_certificate_audit
""")
print(f'{len(mods)} modules')
