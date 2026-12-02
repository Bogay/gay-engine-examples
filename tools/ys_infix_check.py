#!/usr/bin/env python3
"""Flag YS call arguments that mix infix operators with other arguments.

    python3 tools/ys_infix_check.py GAME/main.ys GAME/src/*.ys

`f((a * b) / c d)` compiles to a call with the operator as an argument (or
fails at run time); write `f(((a * b) / c) d)`. Prints file:line for each
suspect call. `apply(+ 0 xs)` style calls are reported too: check by eye.
"""
import re, sys
OPS = {"+", "-", "*", "/", "<", ">", "<=", ">=", "==", "!=", "&&", "||"}
def tokens(s):
    out, depth, cur, q = [], 0, "", False
    for ch in s:
        if q:
            cur += ch
            if ch == '"': q = False
            continue
        if ch == '"': q = True; cur += ch; continue
        if ch in "([{": depth += 1
        if ch in ")]}": depth -= 1
        if ch == " " and depth == 0:
            if cur: out.append(cur); cur = ""
            continue
        cur += ch
    if cur: out.append(cur)
    return out
for path in sys.argv[1:]:
    for n, line in enumerate(open(path), 1):
        code = line.split(" #")[0]
        for m in re.finditer(r"[A-Za-z0-9?!*-]\(", code):
            i = m.end(); depth = 1; j = i
            while j < len(code) and depth:
                if code[j] == "(": depth += 1
                elif code[j] == ")": depth -= 1
                j += 1
            args = tokens(code[i:j-1])
            if any(a in OPS for a in args) and not (len(args) == 3 and args[1] in OPS):
                print(f"{path}:{n}: {code[m.start()-10 if m.start()>10 else 0:j].strip()}")
