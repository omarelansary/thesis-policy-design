#!/usr/bin/env python
"""Loader for the two repairs (WS13; INT-T-199). Version 2's loader is not edited: its hash is checked, the arms below and the refusal are added to its source in memory, and it runs.
Letters after m3_: a = login names, v = login value, b = gather, c = stop message, k = refusing stop (contains c). m2_abc runs through this loader unchanged as the comparison."""
import hashlib, pathlib, sys
HERE = pathlib.Path(__file__).resolve().parent; V2, V2_SHA16 = HERE / "v5_policy_v2.py", "ec3b9fe6ae7be390"
raw = V2.read_bytes()
if hashlib.sha256(raw).hexdigest()[:16] != V2_SHA16: sys.exit("version 2's loader has changed; nothing was run")
s = raw.decode(); NEW = ("m3_vbc", "m3_abk", "m3_vbk")
def put(old, new, n=1):
    global s
    if s.count(old) != n: sys.exit(f"the repairs do not fit version 2's loader ({s.count(old)} places for {old[:60]!r}); nothing was run")
    s = s.replace(old, new)
put('ARMS2 = ("m2_a", "m2_b", "m2_c", "m2_ab", "m2_abc", "m2_rabc")', f'ARMS2 = ("m2_a", "m2_b", "m2_c", "m2_ab", "m2_abc", "m2_rabc") + {NEW!r}')
put('"m2_ab", "m2_abc", "m2_rabc"], help="pol', '"m2_ab", "m2_abc", "m2_rabc", ' + ", ".join(f'"{a}"' for a in NEW) + '], help="pol')
put('import policy_modules_v2 as M2, run_hooks, fixed_surface as _FS', 'import policy_modules_v2 as M2, policy_modules_v3 as M3, run_hooks, fixed_surface as _FS')
put('MOD = M2.Modules(ARM[3:].upper().replace("R", "") if ARM.startswith("m2_") else "")', 'MOD = M3.Modules3(ARM[3:].upper()) if ARM.startswith("m3_") else M2.Modules(ARM[3:].upper().replace("R", "") if ARM.startswith("m2_") else "")')
put('        if p["kind"] == "run": p["args"] = MOD.real(p["args"])\n', '''        if p["kind"] == "run":
            no = MOD.repeat(p["inner"], p["args"]) if "K" in MOD.on and not QUIET else None
            if no: return {**p, "kind": "text", "text": no}
            p["args"] = MOD.real(p["args"])
''')
put('                p = self.surface.plan(CALL, {"name": g_.get("name", ""), "arguments": {}})\n', '                p = self.surface.plan_for_gather(CALL, {"name": g_.get("name", ""), "arguments": {}})\n')
put('class Surface2(_FS.FixedSurface):\n', '''QUIET = []


class Surface2(_FS.FixedSurface):
    def plan_for_gather(self, name, arguments):
        """The look-up of the named tool only; it is no call and must not be remembered as one."""
        QUIET.append(1)
        try: return self.plan(name, arguments)
        finally: QUIET.clear()

''')
put('last("supervisor__show_profile")\n', '(last("tools__call") if "K" in MOD.on else last("supervisor__show_profile")); me = me if isinstance(me, dict) else {}\n')      # --mock only: the script reads the newest answer, which is a refusal here
put('for f in (__file__, M2.__file__)]', 'for f in (__file__, M3.__file__ if ARM.startswith("m3_") else M2.__file__)]')
if __name__ == "__main__": exec(compile(s, "<v5_policy_v2 with the repairs>", "exec"), {"__name__": "__main__", "__file__": str(V2)})
