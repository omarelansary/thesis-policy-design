"""INT-T-228: does the server honour tool_choice "required" on gpt-oss at all, without any history? Three independent logins (as in ws17_parallel.py) and a request that needs no tool. The key is never printed."""
import json, sys, concurrent.futures as cf
sys.path.insert(0, "/home/omar/Documents/thesis-policy-design/design/package-v5/tools/rq"); import ws19_ask as A
D = json.load(open(A.S.C.P + "rq/ws16/live/defs.json")); T = [D[x] for x in ("spotify__login", "venmo__login", "amazon__login")]
U = ["Log in to spotify, venmo and amazon. Username a@b.com, password x for all three.", "Send exactly three function calls now, in one reply: spotify__login, venmo__login, amazon__login, each with username a@b.com and password x.", "What is 2 + 2? Answer in words only and do not call any function."]
J = [(u, c, p) for u in range(3) for c in ("auto", "required") for p in (True, None)]
def go(j):
    u, c, p = j; x = {"model": "openai/gpt-oss-120b", "messages": [{"role": "user", "content": U[u]}], "tools": T, "tool_choice": c}
    if p: x["parallel_tool_calls"] = p
    return j, A.ask(x)
with cf.ThreadPoolExecutor(3) as p: O = list(p.map(go, J))
for j, r in O: print(["logins", "logins, told to send three", "needs no tool"][j[0]], "|", j[1], "| parallel", j[2], "|", [c["function"]["name"] for c in r["calls"]], r.get("finish"), (r.get("text") or r.get("error") or "")[:60])
