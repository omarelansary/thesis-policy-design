#!/usr/bin/env python3
"""Offline tests of the two repairs (tools/v5_policy_v3.py). Mock runs in the real AppWorld environment with a scripted model; no request, no key.  python3 -I tools/rq/tests/test_v3.py"""
import concurrent.futures as cf, importlib.util, json, pathlib, re, shutil, sys
HERE = pathlib.Path(__file__).resolve().parent
src = (HERE / "test_v2.py").read_text().split("def main():")[0]; exec(compile(src, str(HERE / "test_v2.py"), "exec")); V3 = H.TOOLS / "v5_policy_v3.py"
def main():
    train = [l.strip() for l in open(H.AW + "/data/datasets/train.txt") if l.strip()][:1]; tf = H.write_taskfile("t3.json", train); R = H.TMP / "runs"; J = {"abc2": (V2, "m2_abc"), "abc3": (V3, "m2_abc"), "vbc": (V3, "m3_vbc"), "vbk": (V3, "m3_vbk")}
    with cf.ThreadPoolExecutor(2) as ex: res = {k: f.result() for k, f in {k: ex.submit(run, h, "w-" + k, arm, tf, R) for k, (h, arm) in J.items()}.items()}
    for k in J: check(f"{k}: exit code", res[k][0].returncode == 0, (res[k][0].stdout + res[k][0].stderr)[-900:])
    Q = lambda k: [r["body_sha"] for r in jl(res[k][1] / "trace/requests.jsonl")]; st = lambda k: list(json.load(open(res[k][1] / "stats.json"))["tasks"].values())[0]; seen = lambda k: "".join(open(f, errors="replace").read() for f in res[k][1].rglob("lm_calls.jsonl"))
    io = lambda k: "".join(open(f, errors="replace").read() for f in res[k][1].rglob("environment_io.md")); real = lambda k: set(re.findall(r"'access_token': '([^']{60,})'", io(k)))
    check("version 2 through the new loader: request bodies identical", Q("abc2") == Q("abc3") and len(Q("abc2")) > 4, f"{len(Q('abc2'))} {len(Q('abc3'))}")
    for k in ("vbc", "vbk"):
        m = st(k)["modules"]; check(f"{k}: the agent sees the short value, never the token or the name; the login works", len(real(k)) >= 1 and not any(t in seen(k) for t in real(k)) and re.search(r"eyJ[0-9a-f]{4}\.venmo\.[0-9a-f]{4}", seen(k)) and "venmo_token" not in seen(k) and m["A_names_used"] >= 1, str(m))
    check("vbc: nothing is refused", "Not run: " not in seen("vbc")); m = st("vbk")["modules"]; check("vbk: the exact repeats are refused and counted, gather still works", m.get("K_refused", 0) >= 2 and "you made exactly this call in step" in seen("vbk") and m.get("B_calls_run", 0) >= 2, str(m)); print({k: st(k)["modules"] for k in J})
KEEP = "--keep" in sys.argv
try: main()
finally: KEEP or shutil.rmtree(H.TMP, ignore_errors=True)
print(f"{H.N[0]} checks", "ALL OK" if not H.FAILS else f"{len(H.FAILS)} FAILED")
