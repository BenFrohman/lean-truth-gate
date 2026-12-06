# Copyright (c) 2026 Benjamin Stanley Frohman. All rights reserved.
# Released under Apache 2.0 license as described in the file LICENSE.
# Authors: Benjamin Stanley Frohman
#
# Fixture tests for scripts/final_4sort.py. No Lean toolchain: a stub "lean" command
# prints the FOURSORT JSON the checker would get from a live query.
# Run: python3 -m unittest scripts.tests.test_final_4sort -v
import json, os, subprocess, sys, tempfile, textwrap, unittest
from pathlib import Path

S = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPT = os.path.join(S, "final_4sort.py")

PAPER_PROVED = textwrap.dedent(r"""
    \documentclass{article}
    \begin{document}
    \begin{theorem}\label{thm:main}
    For all natural numbers $a$ and $b$, $a + b = b + a$.
    \end{theorem}
    \end{document}
    """)

# statement after norm_tex: title empty, label stripped
# We'll compute sha in setUp via a seed run if needed; easier to seed once.

TYPE = "∀ (a b : Nat), a + b = b + a"
FAKE_LEAN = r'''#!/usr/bin/env python3
import json, sys
typ = "∀ (a b : Nat), a + b = b + a"
# Kind/axioms come from argv flags encoded in the script itself at write time.
KIND = "%(kind)s"
AXIOMS = %(axioms)s
ERROR = %(error)s
IS_PROOF = %(is_proof)s
for line in open(sys.argv[-1], encoding="utf-8"):
    line = line.strip()
    if line.startswith("#four_sort_info "):
        # #four_sort_info "<name>" <ident>
        q = line.split(" ", 1)[1]
        # first token is a JSON string
        name, _ = json.JSONDecoder().raw_decode(q)
        if ERROR:
            rec = {"query": name, "error": ERROR}
        else:
            rec = {"query": name, "name": name, "kind": KIND, "is_proof": IS_PROOF,
                   "type": typ, "axioms": AXIOMS}
        print("info: FOURSORT " + json.dumps(rec, ensure_ascii=False))
sys.exit(0)
'''

def write_fake(d, kind="theorem", axioms=None, is_proof=True, error=None):
    path = os.path.join(d, "fake-lean")
    body = FAKE_LEAN % {
        "kind": kind,
        "axioms": json.dumps(list(axioms or [])),
        "is_proof": "True" if is_proof else "False",
        "error": repr(error),
    }
    # the template used os_kind leftover; already substituted KIND
    Path(path).write_text(body)
    os.chmod(path, 0o755)
    return path

def git_repo(d):
    for c in (["init", "-q"], ["add", "-A"], ["-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "t"]):
        subprocess.run(["git", *c] if c[0] != "-c" else ["git", *c], cwd=d, check=True, capture_output=True)

def stmt_sha():
    # mirrors final_4sort.norm_tex of the theorem body
    stmt = "For all natural numbers $a$ and $b$, $a + b = b + a$."
    import hashlib
    return hashlib.sha256(stmt.encode()).hexdigest()

def paper_and_map(d, *, disposition="proved", relation="exact", reviewed="fixture, 2026-12-05 America/Chicago",
                  lean=None, paper=None, paper_sha=None, lean_expected=None, claims=None):
    os.makedirs(os.path.join(d, "paper"), exist_ok=True)
    os.makedirs(os.path.join(d, "final-check"), exist_ok=True)
    Path(d, "paper", "paper.tex").write_text(paper or PAPER_PROVED)
    Path(d, "lean-toolchain").write_text("leanprover/lean4:v4.26.0\n")
    sha = paper_sha if paper_sha is not None else stmt_sha()
    if claims is None:
        claims = [{
            "id": "thm:main",
            "kind": "theorem",
            "disposition": disposition,
            "lean": lean if lean is not None else ["Pkg.headline"],
            "relation": relation,
            "paper_sha256": sha,
            "lean_expected": lean_expected if lean_expected is not None else {"Pkg.headline": TYPE},
            "reviewed": reviewed,
            "note": "fixture",
        }]
    cmap = {
        "schema": "lean-truth-gate/four-sort-claim-map/v1",
        "config": {"paper": "paper/paper.tex", "lean_imports": ["Pkg"], "lean_cmd": [os.path.join(d, "fake-lean")]},
        "claims": claims,
    }
    mp = os.path.join(d, "final-check", "claim-map.json")
    Path(mp).write_text(json.dumps(cmap, indent=1) + "\n")
    return mp

def run(d, *args):
    return subprocess.run([sys.executable, SCRIPT, *args], cwd=d, capture_output=True, text=True)

class FourSortFixtures(unittest.TestCase):
    def _pass(self, d, kind="theorem", axioms=None):
        write_fake(d, kind=kind, axioms=axioms)
        paper_and_map(d)
        git_repo(d)
        return run(d, "--out", os.path.join(d, "out"))

    def test_proved_passes(self):
        with tempfile.TemporaryDirectory() as d:
            r = self._pass(d)
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            self.assertIn("FINAL 4-SORT: PASS", r.stdout)
            self.assertIn("PROVED=1", r.stdout)

    def test_overclaim_halts(self):
        with tempfile.TemporaryDirectory() as d:
            write_fake(d, error="unknown constant 'Pkg.headline'")
            paper_and_map(d)
            git_repo(d)
            r = run(d, "--out", os.path.join(d, "out"))
            self.assertEqual(r.returncode, 1, r.stdout)
            self.assertIn("OVERCLAIM", r.stdout)
            self.assertIn("HUMAN", r.stdout)

    def test_wrongly_retracted_halts_paper_fix(self):
        with tempfile.TemporaryDirectory() as d:
            write_fake(d)
            paper = PAPER_PROVED.replace(
                r"a + b = b + a$.",
                r"a + b = b + a$. This remains open.")
            # statement sha will change; use computed sha so we test retraction, not paper-hash drift
            import hashlib, importlib.util
            spec = importlib.util.spec_from_file_location("f", SCRIPT)
            m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
            os.makedirs(os.path.join(d, "paper"), exist_ok=True)
            Path(d, "paper", "paper.tex").write_text(paper)
            # parse to get sha and still use label thm:main
            lines = m.read_tex(os.path.join(d, "paper", "paper.tex"))
            found, _, _ = m.parse_paper(lines, m.DEFAULT_CONFIG["envs"])
            self.assertEqual(found[0]["id"], "thm:main")
            write_fake(d)
            paper_and_map(d, paper=paper, paper_sha=found[0]["sha256"], disposition="open")
            # wait paper_and_map overwrites paper.tex — pass paper=
            git_repo(d)
            r = run(d, "--out", os.path.join(d, "out"))
            self.assertEqual(r.returncode, 1, r.stdout)
            self.assertIn("WRONGLY-RETRACTED", r.stdout)
            self.assertIn("PAPER-FIX", r.stdout)

    def test_wording_drift_on_changed_paper_is_rereview(self):
        with tempfile.TemporaryDirectory() as d:
            write_fake(d)
            paper_and_map(d, paper_sha="0" * 64)
            git_repo(d)
            r = run(d, "--out", os.path.join(d, "out"))
            self.assertEqual(r.returncode, 1, r.stdout)
            self.assertIn("WORDING-DRIFT", r.stdout)
            self.assertIn("RE-REVIEW", r.stdout)

    def test_unjudged_halts(self):
        with tempfile.TemporaryDirectory() as d:
            write_fake(d)
            paper_and_map(d, reviewed="", relation="unjudged")
            git_repo(d)
            r = run(d, "--out", os.path.join(d, "out"))
            self.assertEqual(r.returncode, 1, r.stdout)
            self.assertIn("UNJUDGED", r.stdout)

    def test_not_claimed_conjecture_passes(self):
        with tempfile.TemporaryDirectory() as d:
            write_fake(d)
            paper = textwrap.dedent(r"""
                \documentclass{article}
                \begin{document}
                \begin{conjecture}\label{conj:open}
                Something is true of every integer.
                \end{conjecture}
                \end{document}
                """)
            import importlib.util
            spec = importlib.util.spec_from_file_location("f", SCRIPT)
            m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
            os.makedirs(os.path.join(d, "paper"), exist_ok=True)
            Path(d, "paper", "paper.tex").write_text(paper)
            lines = m.read_tex(os.path.join(d, "paper", "paper.tex"))
            found, _, _ = m.parse_paper(lines, m.DEFAULT_CONFIG["envs"])
            claims = [{
                "id": "conj:open", "kind": "conjecture", "disposition": "open", "lean": [],
                "relation": "unjudged", "paper_sha256": found[0]["sha256"],
                "lean_expected": {}, "reviewed": "fixture, 2026-12-05 America/Chicago", "note": "fixture",
            }]
            paper_and_map(d, paper=paper, claims=claims)
            git_repo(d)
            r = run(d, "--out", os.path.join(d, "out"))
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            self.assertIn("NOT-CLAIMED=1", r.stdout)

    def test_sorry_is_overclaim(self):
        with tempfile.TemporaryDirectory() as d:
            write_fake(d, axioms=["sorryAx"])
            paper_and_map(d)
            git_repo(d)
            r = run(d, "--out", os.path.join(d, "out"))
            self.assertEqual(r.returncode, 1, r.stdout)
            self.assertIn("OVERCLAIM", r.stdout)

if __name__ == "__main__":
    unittest.main()
