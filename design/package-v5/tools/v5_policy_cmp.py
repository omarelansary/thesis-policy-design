#!/usr/bin/env python
"""Loader for the comparison of the versions on practice tasks (WS14; INT-T-201). Adds to tools/v5_policy_v3.py (not edited, hash checked) the default agent (a1) and the repairs on top of the whole version 2 (Recall and Check): m3_rabk, m3_rvbc, m3_rvbk.
a1, pol_nocon (v0) and m2_rabc (version 2) run through it unchanged."""
import hashlib, pathlib, sys
F, SHA = pathlib.Path(__file__).resolve().parent / "v5_policy_v3.py", "6ddaa3ab770f5a0f"
raw = F.read_bytes()
if hashlib.sha256(raw).hexdigest()[:16] != SHA: sys.exit("the loader of the repairs has changed; nothing was run")
t = raw.decode()
def put3(old, new):
    global t
    if t.count(old) != 1: sys.exit(f"the comparison does not fit the loader ({t.count(old)} places for {old[:50]!r}); nothing was run")
    t = t.replace(old, new)
put3('NEW = ("m3_vbc", "m3_abk", "m3_vbk")', 'NEW = ("m3_vbc", "m3_abk", "m3_vbk", "m3_rabk", "m3_rvbc", "m3_rvbk")')
put3("MOD = M3.Modules3(ARM[3:].upper())", 'MOD = M3.Modules3(ARM[3:].upper().replace("R", ""))')
put3('if __name__ == "__main__": exec(', '''put('V1 = ARM == "m2_rabc"', 'V1 = ARM[:4] in ("m2_r", "m3_r")')
put('if ARM not in ARMS2 + ("pol_nocon",)', 'if ARM not in ARMS2 + ("pol_nocon", "a1")')
if __name__ == "__main__": exec(''')
if __name__ == "__main__": exec(compile(t, "<v5_policy_v3 for the comparison>", "exec"), {"__name__": "__main__", "__file__": str(F)})
