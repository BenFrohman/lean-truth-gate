#!/usr/bin/env python3
# Copyright (c) 2026 Benjamin Stanley Frohman. All rights reserved.
# Released under Apache 2.0 license as described in the file LICENSE.
# Authors: Benjamin Stanley Frohman
"""Check a downloaded `lean-certificate-<sha>` artifact directory (docs/CERTIFICATE.md).

Usage: check_certificate.py DIR [--commit SHA]
Fails unless: SHA256SUMS lists every other file and every hash matches; STATUS is PASS; CERTIFICATE exists
and neither FAILED-NOT-A-CERTIFICATE.txt nor NOT-THE-OFFICIAL-CERTIFICATE.txt does; the commit in STATUS,
CERTIFICATE and env.txt agrees (and equals --commit when given); every print-axioms.log line names only
propext / Classical.choice / Quot.sound or no axioms. A pass here does not replace looking at the CI run
named in CERTIFICATE."""
import hashlib, os, re, sys

STD = re.compile(r"depends on axioms: \[(propext|Classical\.choice|Quot\.sound)(, (propext|Classical\.choice|Quot\.sound))*\]$"
                 r"|does not depend on any axioms$")

def main(argv):
    if not argv or argv[0].startswith("-"):
        print(__doc__); return 3
    d = argv[0]
    want = argv[argv.index("--commit") + 1] if "--commit" in argv else None
    bad = []
    p = lambda n: os.path.join(d, n)
    for n in ("CERTIFICATE", "STATUS", "env.txt", "SHA256SUMS", "lake-manifest.json", "lean-toolchain",
              "lake-build.log", "scan-sorry-axiom.log", "print-axioms.log"):
        if not os.path.isfile(p(n)):
            bad.append(f"missing {n}")
    for n in ("FAILED-NOT-A-CERTIFICATE.txt", "NOT-THE-OFFICIAL-CERTIFICATE.txt"):
        if os.path.exists(p(n)):
            bad.append(f"{n} present: this is not a certificate")
    if os.path.isfile(p("SHA256SUMS")):
        listed = {}
        for line in open(p("SHA256SUMS"), encoding="utf-8").read().splitlines():
            if line.strip():
                h, name = line.split(None, 1)
                listed[name.strip().lstrip("*")] = h
        files = sorted(f for f in os.listdir(d) if os.path.isfile(p(f)) and f != "SHA256SUMS")
        for f in files:
            if f not in listed:
                bad.append(f"{f} is not listed in SHA256SUMS")
            elif hashlib.sha256(open(p(f), "rb").read()).hexdigest() != listed[f]:
                bad.append(f"sha256 mismatch for {f}")
        for f in listed:
            if f not in files:
                bad.append(f"SHA256SUMS lists {f}, which is absent")
    commits = set()
    for n in ("STATUS", "CERTIFICATE", "env.txt"):
        if os.path.isfile(p(n)):
            commits |= set(re.findall(r"^commit: ([0-9a-f]{40})$", open(p(n), encoding="utf-8").read(), re.M))
    if os.path.isfile(p("STATUS")) and open(p("STATUS"), encoding="utf-8").readline().strip() != "PASS":
        bad.append("STATUS is not PASS")
    if len(commits) != 1:
        bad.append(f"commit lines disagree or are missing: {sorted(commits)}")
    elif want and want not in commits:
        bad.append(f"certificate is for {commits.pop()}, not {want}")
    if os.path.isfile(p("print-axioms.log")):
        rows = []
        for line in open(p("print-axioms.log"), encoding="utf-8").read().splitlines():
            if line.startswith(" ") and rows:
                rows[-1] += " " + line.strip()
            else:
                rows.append(line)
        rows = [r for r in rows if r.strip()]
        if not rows:
            bad.append("print-axioms.log is empty")
        for r in rows:
            if not STD.search(r.replace("[ ", "[").replace(",  ", ", ")):
                bad.append(f"non-standard #print axioms line: {r[:200]}")
    if bad:
        print("CERTIFICATE CHECK FAIL:\n  " + "\n  ".join(bad)); return 1
    print(f"CERTIFICATE CHECK PASS: {d} (commit {next(iter(commits))})")
    return 0

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
