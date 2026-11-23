#!/usr/bin/env python3
# Copyright (c) 2026 Benjamin Stanley Frohman. All rights reserved.
# Released under Apache 2.0 license as described in the file LICENSE.
# Authors: Benjamin Stanley Frohman
"""Scan every tracked .lean file (comments and strings stripped) for sorry, admit,
native_decide and axiom declarations.  Prints each hit; exits 1 if any are found."""
import re, subprocess, sys
def strip(s):
    """Blank comments, string and char literal contents, keeping code inside string
    interpolations `{...}` (so `s!"{sorry}"` is still caught) and every newline (so line
    numbers match the file)."""
    out = []; n = len(s); i = 0
    ident = lambda c: c.isalnum() or c in "_'!?.\u2080\u2081\u2082\u2083\u2084\u2085\u2086\u2087\u2088\u2089"
    def nl(a, b): out.append('\n' * s.count('\n', a, b))
    def string(i):  # s[i] == '"'; returns index after the closing quote
        out.append('"'); j = i + 1
        while j < n and s[j] != '"':
            if s[j] == '\\': j += 2; continue
            if s[j] == '{':
                mark = len(out); k = code(j + 1, stop='}')
                if k is not None: j = k + 1; continue
                del out[mark:]  # unbalanced brace: a literal '{', not an interpolation
            if s[j] == '\n': out.append('\n')
            j += 1
        out.append('"'); return j + 1
    def code(i, stop=None):
        depth = 0; d = 0
        while i < n:
            if s.startswith('/-', i): d += 1; i += 2; continue
            if d and s.startswith('-/', i): d -= 1; i += 2; continue
            if d:
                if s[i] == '\n': out.append('\n')
                i += 1; continue
            if s.startswith('--', i):
                j = s.find('\n', i); i = n if j < 0 else j; continue
            c = s[i]
            if c == '"': i = string(i); continue
            if c == 'r' and (i == 0 or not ident(s[i - 1])):
                m = re.match(r'r(#*)"', s[i:])
                if m:
                    end = s.find('"' + m.group(1), i + len(m.group(0)))
                    end = n if end < 0 else end + 1 + len(m.group(1))
                    nl(i, end); out.append('""'); i = end; continue
            if c == "'" and (i == 0 or not ident(s[i - 1])):
                m = re.match(r"'(\\u\{[0-9a-fA-F]+\}|\\x[0-9a-fA-F]{2}|\\.|[^\\'\n])'", s[i:])
                if m: out.append("' '"); i += len(m.group(0)); continue
            if stop:
                if c == '{': depth += 1
                elif c == '}':
                    if depth == 0: out.append(' '); return i
                    depth -= 1
            out.append(c); i += 1
        return None if stop else i
    code(0)
    return ''.join(out)
files = subprocess.check_output(['git', 'ls-files', '*.lean']).decode().split()
bad = []
for f in files:
    for n, l in enumerate(strip(open(f, encoding='utf-8').read()).split('\n'), 1):
        if re.search(r'\b(sorry|admit|native_decide)\b', l) or re.match(r'\s*(@\[[^\]]*\]\s*)?((private|protected|noncomputable|public|unsafe)\s+)*axiom\s', l):
            bad.append(f'{f}:{n}: {l.strip()}')
print(f'Scanned {len(files)} tracked .lean files for sorry / admit / native_decide / axiom declarations (comments and strings ignored).')
print('\n'.join(bad) if bad else 'RESULT: 0 hits')
sys.exit(1 if bad else 0)
