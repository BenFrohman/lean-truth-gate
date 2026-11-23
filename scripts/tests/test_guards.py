# Copyright (c) 2026 Benjamin Stanley Frohman. All rights reserved.
# Released under Apache 2.0 license as described in the file LICENSE.
# Authors: Benjamin Stanley Frohman
#
# Fixtures for the no-skip guard, the sorry scans and the header check. No Lean toolchain needed.
# Run: python3 -m unittest discover -s scripts/tests -v
import os, subprocess, sys, tempfile, unittest

S = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def put(p, t):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        f.write(t)

def py(script, *args, cwd):
    return subprocess.run([sys.executable, os.path.join(S, script), *args], cwd=cwd, capture_output=True, text=True)

def git_repo(d):
    for c in (["init", "-q"], ["add", "-A"]):
        subprocess.run(["git", *c], cwd=d, check=True, capture_output=True)

WF_OK = "name: ci\non: push\njobs:\n  b:\n    runs-on: ubuntu-latest\n    steps:\n      - run: lake build\n"

class NoSkip(unittest.TestCase):
    def test_clean_workflow_passes(self):
        with tempfile.TemporaryDirectory() as d:
            put(os.path.join(d, ".github/workflows/ci.yml"), WF_OK)
            r = py("check_no_skips.py", d, cwd=d)
            self.assertEqual(r.returncode, 0, r.stdout)
            self.assertIn("NO-SKIP GUARD PASS", r.stdout)

    def test_each_escape_hatch_fails(self):
        hatches = ["continue" + "-on-error: true", "run: lake build || " + "true", "if: " + "false",
                   "run: grep " + "-v sorry x", "run: python3 s.py --" + "exclude Draft",
                   "run: echo NOT " + "RUN; exit 0"]
        for h in hatches:
            with tempfile.TemporaryDirectory() as d:
                put(os.path.join(d, ".github/workflows/ci.yml"), WF_OK + "      - " + h + "\n")
                r = py("check_no_skips.py", d, cwd=d)
                self.assertEqual(r.returncode, 1, h)
                self.assertIn("ci.yml:8", r.stdout, h)

    def test_reading_nothing_fails(self):
        with tempfile.TemporaryDirectory() as d:
            r = py("check_no_skips.py", d, cwd=d)
            self.assertNotEqual(r.returncode, 0)
            self.assertIn("vacuous", r.stdout + r.stderr)

class SorryScan(unittest.TestCase):
    def test_sorry_admit_native_decide_axiom(self):
        for bad in ["theorem t : 1 = 1 := by sorry", "theorem t : 1 = 1 := by admit",
                    "theorem t : 1 = 1 := by native" + "_decide", "axiom bad : False"]:
            with tempfile.TemporaryDirectory() as d:
                put(os.path.join(d, "A.lean"), bad + "\n")
                git_repo(d)
                for script in ("check_no_sorry.py", "kernel/sorry_scan.py"):
                    self.assertEqual(py(script, cwd=d).returncode, 1, (script, bad))

    def test_comments_and_strings_are_ignored(self):
        with tempfile.TemporaryDirectory() as d:
            put(os.path.join(d, "A.lean"), '-- sorry\n/- admit -/\ndef s : String := "sorry"\ntheorem t : 1 = 1 := rfl\n')
            git_repo(d)
            for script in ("check_no_sorry.py", "kernel/sorry_scan.py"):
                self.assertEqual(py(script, cwd=d).returncode, 0, script)

    def test_interpolated_code_is_scanned_and_nested_strings_ignored(self):
        # A string inside an interpolation is still a string; code inside `{...}` is still code.
        ok = 'def m (a : Nat) : String := s!"x {if a == 0 then " (sorry / native' + '_decide)" else ""} y"\n'
        with tempfile.TemporaryDirectory() as d:
            put(os.path.join(d, "A.lean"), ok + "def c : Char := '\"'\ndef e : String := \"brace { only\"\n")
            git_repo(d)
            for script in ("check_no_sorry.py", "kernel/sorry_scan.py"):
                r = py(script, cwd=d)
                self.assertEqual(r.returncode, 0, (script, r.stdout))
        with tempfile.TemporaryDirectory() as d:
            put(os.path.join(d, "A.lean"), '/- a\n  b -/\ndef s : String := s!"{sorry}"\n')
            git_repo(d)
            for script in ("check_no_sorry.py", "kernel/sorry_scan.py"):
                r = py(script, cwd=d)
                self.assertEqual(r.returncode, 1, script)
                self.assertIn("A.lean:3:", r.stdout, script)  # line numbers survive block comments

class AxiomAudit(unittest.TestCase):
    def test_only_standard_axioms_pass(self):
        with tempfile.TemporaryDirectory() as d:
            ok = os.path.join(d, "ok.txt"); bad = os.path.join(d, "bad.txt")
            put(ok, "'A.t' depends on axioms: [propext, Quot.sound] [module A]\n'A.u' does not depend on any axioms [module A]\n")
            put(bad, "'A.t' depends on axioms: [propext, sorryAx] [module A]\n")
            self.assertEqual(py("kernel/check_audit.py", ok, cwd=d).returncode, 0)
            r = py("kernel/check_audit.py", bad, cwd=d)
            self.assertEqual(r.returncode, 1)
            self.assertIn("NONSTANDARD AXIOMS", r.stdout)
            put(bad, "'A.t' depends on axioms: [Lean.ofReduceBool] [module A]\n")
            self.assertEqual(py("kernel/check_audit.py", bad, cwd=d).returncode, 1)

class Header(unittest.TestCase):
    GOOD = ("/-\nCopyright (c) 2026 Ada Lovelace. All rights reserved.\n"
            "Released under Apache 2.0 license as described in the file LICENSE.\nAuthors: Ada Lovelace\n-/\n\n"
            "import Lean\n\n/-!\n# A\n\nText.\n-/\n\ntheorem t : 1 = 1 := rfl\n")

    def test_author_is_an_input(self):
        with tempfile.TemporaryDirectory() as d:
            put(os.path.join(d, "A.lean"), self.GOOD)
            self.assertEqual(py("lean_header.py", "--check", "--author", "Ada Lovelace", d, cwd=d).returncode, 0)
            put(os.path.join(d, "B.lean"), "import Lean\ntheorem t : 1 = 1 := rfl\n")
            r = py("lean_header.py", "--check", "--author", "Ada Lovelace", d, cwd=d)
            self.assertEqual(r.returncode, 1)
            self.assertIn("header drift: B.lean", r.stdout)

    def test_missing_author_is_a_usage_error(self):
        with tempfile.TemporaryDirectory() as d:
            e = dict(os.environ); e.pop("LEAN_HEADER_AUTHOR", None)
            r = subprocess.run([sys.executable, os.path.join(S, "lean_header.py"), "--check", d], capture_output=True, text=True, env=e)
            self.assertEqual(r.returncode, 3)

if __name__ == "__main__":
    unittest.main()
