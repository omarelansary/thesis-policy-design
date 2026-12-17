"""Pilot P, checkpoint 3: the request-count and cost estimate of the live run (AUTH-082; plan "cost estimate"). Offline arithmetic; no model request, no network.
It spends nothing and decides nothing: the habit setting, the arms, the provider and the price are the human's, and a go is separate.
Inputs [F, files of the repository]: the DeepSeek study's A1 cells at a list price (inputs/deepseek/deepseek-results-listprice.json: spend in dollars, requests per task,
output tokens, cached share, for two passes of 57 dev tasks) and the price list the study used (GMICloud list: $0.18 fresh, $0.0036 cached, $0.72 output per million
tokens, DEEPSEEK-RESULTS.md section 7). From them [I]: output tokens per task are in the file; prompt tokens per task are solved from the dollar spend (spend = output x
output price + prompt x (fresh share x fresh price + cached share x cached price)), assuming `cached_share` is cached / prompt tokens. The per-task volumes are then priced
at other price lists. Assumptions that are NOT in the notes and are therefore parameters, printed: the pinned provider's OUTPUT price (only fresh 5.8e-8 and cached
1.34e-8 per token are known, probe and audit note), the extra prompt tokens of the seed block (default 1,000 per request at m = 3, the same in every seeded arm), and
that a seeded task makes as many requests as an A1 task (not shown; the arm effect is what the pilot measures).
Plan scale: U users x n sessions; A1 runs every session (U x n task-runs); each seeded arm runs the measured sessions (U x (n - 1)).
"""
import json
import os
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(os.path.dirname(os.path.dirname(HERE)), "inputs", "deepseek", "deepseek-results-listprice.json")
STUDY_PRICE = (0.18, 0.0036, 0.72)                      # $ per million tokens: fresh, cached, output (GMICloud list, DEEPSEEK-RESULTS.md section 7)
# price lists to apply: (fresh, cached, output) $/M. The output price of the pinned provider is not known: the two rows bracket it (4x and 11x fresh)
PRICES = {
    "study list (GMICloud)": STUDY_PRICE,
    "pinned provider, output 4x fresh (assumed)": (0.058, 0.0134, 4 * 0.058),
    "pinned provider, output 11x fresh (assumed, the Wafer list's ratio)": (0.058, 0.0134, 11 * 0.058),
}
STOP, HARD = 10.0, 15.0


def per_task(cell, price=STUDY_PRICE):
    """Per-task volumes of one study cell: requests, prompt tokens, cached share, output tokens (prompt solved from the dollar spend)."""
    fresh, cached, out = (p * 1e-6 for p in price)
    tasks = cell["tasks"]
    o = cell["output_tokens"]
    cs = cell["cached_share"]
    per_prompt_token = (1 - cs) * fresh + cs * cached
    prompt = (cell["spend"] - o * out) / per_prompt_token
    return {"requests": cell["requests_per_task"], "prompt": prompt / tasks, "cached_share": cs, "output": o / tasks}


def cost(vol, price, extra_prompt_per_request=0.0, task_runs=1):
    fresh, cached, out = (p * 1e-6 for p in price)
    prompt = vol["prompt"] + extra_prompt_per_request * vol["requests"]
    c = prompt * ((1 - vol["cached_share"]) * fresh + vol["cached_share"] * cached) + vol["output"] * out
    return c * task_runs


def plan_runs(U, n, seeded_arms):
    return {"a1": U * n, "seeded_each": U * (n - 1), "seeded_arms": seeded_arms, "task_runs": U * n + seeded_arms * U * (n - 1)}


def estimate(U=20, n=7, seeded_arms=4, extra_prompt=1000.0, path=SRC, price_lists=None):
    with open(path) as f:
        cells = json.load(f)["ds"]["cells"]
    p1, p2 = per_task(cells["a1_pass1"]), per_task(cells["a1_pass2"])
    mean = {k: (p1[k] + p2[k]) / 2 for k in p1}
    runs = plan_runs(U, n, seeded_arms)
    out = {"plan": runs, "volumes_per_task": {"pass1": p1, "pass2": p2, "mean": mean}, "extra_prompt_per_request": extra_prompt,
           "requests": {"mean": runs["task_runs"] * mean["requests"], "pass1": runs["task_runs"] * p1["requests"], "pass2": runs["task_runs"] * p2["requests"]}, "cost": {}}
    for name, price in (price_lists or PRICES).items():
        row = {}
        for tag, vol in (("pass1 (heavier)", p1), ("pass2 (lighter)", p2), ("mean", mean)):
            a1 = cost(vol, price, 0.0, runs["a1"])
            sd = cost(vol, price, extra_prompt, runs["seeded_each"] * seeded_arms)
            row[tag] = {"a1": a1, "seeded": sd, "total": a1 + sd}
        out["cost"][name] = row
    return out


def fmt(out):
    r, p = out["requests"], out["plan"]
    L = [f"Plan: A1 {p['a1']} task-runs + {p['seeded_arms']} seeded arms x {p['seeded_each']} = {p['task_runs']} task-runs; requests about {r['mean']:.0f} (pass 1 {r['pass1']:.0f}, pass 2 {r['pass2']:.0f}); "
         f"stop-and-report level ${STOP:g}, hard cap ${HARD:g}"]
    m = out["volumes_per_task"]["mean"]
    L.append(f"Per task (mean of the study's two A1 passes): {m['requests']:.1f} requests, {m['prompt'] / 1e3:.0f}k prompt tokens ({100 * m['cached_share']:.0f}% cached), {m['output'] / 1e3:.1f}k output tokens; "
             f"seed block +{out['extra_prompt_per_request']:.0f} prompt tokens per request in the seeded arms")
    for name, row in out["cost"].items():
        L.append(f"  {name}: " + "; ".join(f"{t} ${v['total']:.2f}" for t, v in row.items()))
    return "\n".join(L)


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--U", type=int, default=20)
    ap.add_argument("--n", type=int, default=7)
    ap.add_argument("--seeded-arms", type=int, default=4, help="m_own, m_plc, m_rand, m_orac; add one per optional arm")
    ap.add_argument("--extra-prompt", type=float, default=1000.0)
    ap.add_argument("--populations", type=int, default=1, help="number of populations (habit settings) run")
    ap.add_argument("--out", default=None)
    a = ap.parse_args()
    o = estimate(a.U, a.n, a.seeded_arms, a.extra_prompt)
    print(fmt(o))
    if a.populations > 1:
        print(f"x {a.populations} populations: " + "; ".join(f"{k} ${a.populations * v['mean']['total']:.2f} (mean)" for k, v in o["cost"].items()))
    if a.out:
        with open(a.out, "w") as f:
            json.dump(o, f, indent=1, sort_keys=True)
