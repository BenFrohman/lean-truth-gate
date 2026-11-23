#!/usr/bin/env python3
# Copyright (c) 2026 Benjamin Stanley Frohman. All rights reserved.
# Released under Apache 2.0 license as described in the file LICENSE.
# Authors: Benjamin Stanley Frohman
#
# Truth Gate static checks for the LEGACY lock format TRUTH_GATE.lock (see docs/LOCK-FORMATS.md).
# Vendored from BenFrohman/torus-fourier-ns-lemmas@43e250600d88 scripts/truth_gate_check.py; lean-truth-gate
# removes the draft-folder exemption and the hand-written root list: every tracked .lean file is scanned.
# Exit code 0 only if every check passes. Run from the consumer repository (or set TRUTH_GATE_ROOT).
#  1. TRUTH_GATE.lock parses and names existing files.
#  2. Semantics.lean declares formal_claim, paper_claim, intended_correspondence (inside the lock region).
#  3. The paper file hash equals the recorded hash, and the quoted paper text occurs verbatim
#     (whitespace-normalised) in the paper file.
#  4. The sha256 of the lock region of Semantics.lean equals the recorded hash (the claim is fixed).
#  5. No sorry / admit / native_decide / `axiom` declaration in ANY tracked .lean file (comments and string
#     literals excluded). A non-empty legacy draft-folder list in the lock is itself a failure.
import hashlib, json, os, re, subprocess, sys

ROOT = os.path.abspath(os.environ.get("TRUTH_GATE_ROOT") or os.getcwd())
ROOTS_KEY = "lean" + "_roots"   # legacy key, ignored
DRAFT_KEY = "draft" + "_dirs"   # legacy key, never honored
FAIL = []

def fail(msg):
    FAIL.append(msg)
    print("TRUTH GATE FAIL: " + msg)

def sha256_file(p):
    with open(p, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()

def norm(s):
    return re.sub(r"\s+", " ", s).strip()

def strip_comments_strings(src):
    out, i, n, depth = [], 0, len(src), 0
    while i < n:
        if depth > 0:
            if src.startswith("/-", i): depth += 1; i += 2; continue
            if src.startswith("-/", i): depth -= 1; i += 2; continue
            i += 1; continue
        if src.startswith("/-", i): depth = 1; i += 2; continue
        if src.startswith("--", i):
            j = src.find("\n", i); i = n if j < 0 else j; continue
        if src[i] == '"':
            j = i + 1
            while j < n and src[j] != '"':
                j += 2 if src[j] == "\\" else 1
            out.append('""'); i = j + 1; continue
        out.append(src[i]); i += 1
    return "".join(out)

lock_path = os.path.join(ROOT, "TRUTH_GATE.lock")
if not os.path.isfile(lock_path):
    fail("TRUTH_GATE.lock missing"); sys.exit(1)
lock = json.load(open(lock_path))
for k in ["semantics_file", "semantics_module", "paper_path", "paper_sha256",
          "main_theorems", "lock_region_sha256"]:
    if k not in lock: fail(f"TRUTH_GATE.lock lacks key {k}")
if lock.get(DRAFT_KEY):
    fail(f"TRUTH_GATE.lock lists {DRAFT_KEY} {lock[DRAFT_KEY]}: lean-truth-gate never exempts a directory from the "
         "sorry scan; remove the key (a sorry anywhere fails)")
if FAIL: sys.exit(1)

sem = os.path.join(ROOT, lock["semantics_file"])
if not os.path.isfile(sem):
    fail(f"{lock['semantics_file']} missing"); sys.exit(1)
src = open(sem, encoding="utf-8").read()

# 2. lock region and required declarations
m = re.search(r"^-- TRUTH-GATE LOCK BEGIN\n(.*?)^-- TRUTH-GATE LOCK END\n", src, re.S | re.M)
if not m:
    fail("lock region markers missing in Semantics.lean")
else:
    region = m.group(1)
    for decl in [r"def\s+formal_claim\s*:\s*Prop", r"def\s+paper_claim\s*:\s*Prop",
                 r"theorem\s+intended_correspondence\s*:\s*formal_claim\s*↔\s*paper_claim"]:
        if not re.search(decl, strip_comments_strings(region)):
            fail(f"lock region lacks `{decl}`")
    code_region = strip_comments_strings(region)
    # 2b. paper_claim must not mention formal_claim (no aliasing).
    pm = re.search(r"def\s+paper_claim\s*:\s*Prop\s*:=(.*?)(?=^\s*(?:/--|theorem|def|lemma)\b|\Z)", code_region, re.S | re.M)
    if not pm:
        fail("cannot parse the body of paper_claim")
    elif re.search(r"(?<![\w.'])(TruthGate\.)?formal_claim(?![\w'])", pm.group(1)):
        fail("paper_claim's definition mentions formal_claim (vacuous alias)")
    # 2c. intended_correspondence must have a substantive proof, not rfl / Iff.rfl.
    cm = re.search(r"theorem\s+intended_correspondence\s*:\s*formal_claim\s*↔\s*paper_claim\s*:=(.*)", code_region, re.S)
    if cm:
        body = re.sub(r"\s+", " ", cm.group(1)).strip()
        trivial = {"Iff.rfl", "rfl", "by rfl", "by exact Iff.rfl", "by exact rfl", "by apply Iff.rfl",
                   "by constructor <;> exact id", "⟨id, id⟩", "Iff.intro id id", "by exact ⟨id, id⟩",
                   "by simp", "by simp only [formal_claim, paper_claim]", "by unfold formal_claim paper_claim; rfl",
                   "by unfold formal_claim paper_claim; exact Iff.rfl", "by decide", "by trivial", "by tauto"}
        if body in trivial or re.fullmatch(r"(by\s+)?(exact\s+)?(Iff\.)?rfl", body):
            fail(f"intended_correspondence is proved trivially (`{body}`); a substantive proof is required")
        if re.search(r"(?<![\w.'])(Iff\.rfl|rfl)(?![\w'])", body) and len(body) < 40:
            fail(f"intended_correspondence proof `{body}` is (essentially) rfl")
    got = hashlib.sha256(region.encode("utf-8")).hexdigest()
    if got != lock["lock_region_sha256"]:
        fail(f"lock region sha256 {got} != locked {lock['lock_region_sha256']} "
             "(the locked claim was edited; changing it needs the owner's explicit sign-off and a new lock)")

# 3. paper hash and verbatim quote
pp = os.path.join(ROOT, lock["paper_path"])
if not os.path.isfile(pp):
    fail(f"paper file {lock['paper_path']} missing")
else:
    h = sha256_file(pp)
    if h != lock["paper_sha256"]:
        fail(f"paper sha256 {h} != locked {lock['paper_sha256']}")
    if f"PAPER_SHA256: {lock['paper_sha256']}" not in src:
        fail("Semantics.lean docstring does not record the locked PAPER_SHA256")
    if f"PAPER_PATH: {lock['paper_path']}" not in src:
        fail("Semantics.lean docstring does not record PAPER_PATH")
    if not re.search(r"^PAPER_SECTION: \S", src, re.M):
        fail("Semantics.lean docstring lacks a PAPER_SECTION: field")
    tg = open(os.path.join(ROOT, "TRUTH_GATE.md"), encoding="utf-8").read() if os.path.isfile(os.path.join(ROOT, "TRUTH_GATE.md")) else ""
    if not tg:
        fail("TRUTH_GATE.md missing")
    elif lock["paper_sha256"] not in tg or lock["paper_path"] not in tg:
        fail("TRUTH_GATE.md does not record the locked paper path and sha256")
    quotes = re.findall(r"PAPER_QUOTE_BEGIN\n(.*?)\nPAPER_QUOTE_END", src, re.S)
    if not quotes:
        fail("no PAPER_QUOTE_BEGIN/END block in Semantics.lean")
    paper = norm(open(pp, encoding="utf-8", errors="replace").read())
    for q in quotes:
        if norm(q) not in paper:
            fail("quoted paper text not found verbatim in the paper file: " + norm(q)[:120])
        if tg and norm(q) not in norm(tg):
            fail("TRUTH_GATE.md does not carry the verbatim paper quote")

# 5. forbidden tokens in every tracked .lean file
tok = re.compile(r"(?<![\w.'])(sorry|admit|native_decide)(?![\w'])|^\s*(?:@\[[^\]]*\]\s*)?(?:private\s+|protected\s+|public\s+)*axiom\s", re.M)
bad = 0
r = subprocess.run(["git", "ls-files", "*.lean"], cwd=ROOT, capture_output=True, text=True)
if r.returncode == 0:
    paths = [os.path.join(ROOT, f) for f in r.stdout.splitlines() if f and not f.startswith(".lake/")]
else:
    paths = [os.path.join(dp, f) for dp, dn, fs in os.walk(ROOT) if ".lake" not in dp and ".git" not in dp
             for f in fs if f.endswith(".lean")]
if ROOTS_KEY in lock:
    print(f"TRUTH GATE STATIC NOTE: {ROOTS_KEY} in TRUTH_GATE.lock is ignored; every tracked .lean file is scanned")
for p in sorted(paths):
    rel = os.path.relpath(p, ROOT)
    code = strip_comments_strings(open(p, encoding="utf-8").read())
    for mm in tok.finditer(code):
        line = code.count("\n", 0, mm.start()) + 1
        fail(f"forbidden token `{(mm.group(1) or 'axiom')}` at {rel}:{line}"); bad += 1
if not paths:
    fail("no .lean files found to scan (vacuous scan)")
print(f"TRUTH GATE STATIC: scanned {len(paths)} .lean files (no exemptions); {bad} forbidden tokens")

if FAIL:
    print(f"TRUTH GATE STATIC FAIL ({len(FAIL)} problems)"); sys.exit(1)
print("TRUTH GATE STATIC PASS")
