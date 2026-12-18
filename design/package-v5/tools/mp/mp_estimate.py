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
CHECKPOINT 4 (INT-T-157): the full plan of the human's run order is `full_plan()`: A1 ONCE on all 147 train+dev tasks (shared by both populations), then per population
the four primary arms and the six optional arms (beta 8 and beta 0). Prices: the pinned provider's OUTPUT price is now known from the public endpoint listing of 17 Dec
(Inferact vLLM: $0.034 fresh, $0.009 cached, $0.46 output per million, audit CP3 section 4; the file probe/endpoints-2026-12-17.txt); the 16 Dec probe was billed at
$0.058 fresh and $0.0134 cached per million, with the output price inferred at $0.60 (6.0e-7 per request at max_tokens 1). Provider prices move within days, which is why the
primary bill is computed from tokens (R2). Time = requests x seconds per request at ONE process (about 11 s in the DeepSeek study) plus the waiting of throttled requests.
"""
import json
import os
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(os.path.dirname(os.path.dirname(HERE)), "inputs", "deepseek", "deepseek-results-listprice.json")
STUDY_PRICE = (0.18, 0.0036, 0.72)                      # $ per million tokens: fresh, cached, output (GMICloud list, DEEPSEEK-RESULTS.md section 7)
# price lists to apply: (fresh, cached, output) $/M
PRICES = {
    "study list (GMICloud)": STUDY_PRICE,
    "Inferact as billed 16 Dec (output inferred from the probe)": (0.058, 0.0134, 0.60),
    "Inferact as listed 17 Dec": (0.034, 0.009, 0.46),
}
REPORT_AT, HARD = 20.0, 35.0                              # INT-T-157: the only stop is the hard cap; the report level only writes a report
SECONDS_PER_REQUEST = 11.0                               # the DeepSeek study's mean latency per request at one process (assumption for the pilot)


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
         f"report-only level ${REPORT_AT:g}, hard cap ${HARD:g}"]
    m = out["volumes_per_task"]["mean"]
    L.append(f"Per task (mean of the study's two A1 passes): {m['requests']:.1f} requests, {m['prompt'] / 1e3:.0f}k prompt tokens ({100 * m['cached_share']:.0f}% cached), {m['output'] / 1e3:.1f}k output tokens; "
             f"seed block +{out['extra_prompt_per_request']:.0f} prompt tokens per request in the seeded arms")
    for name, row in out["cost"].items():
        L.append(f"  {name}: " + "; ".join(f"{t} ${v['total']:.2f}" for t, v in row.items()))
    return "\n".join(L)


# MEASURED rates of smoke 2 (17 Dec 2026, 2 users, 158 task-runs, Inferact vLLM; AUTH-085, inputs/mp/smoke2/SMOKE2-RESULTS-2026-12-17.md): ledger $1.6925 / 158 task-runs, 213 harness minutes / 158,
# 27.2 requests per task-run (the DeepSeek study's 13.6 is what the model above uses). Smoke 1 gave $0.0081 and 77 s per task-run (1 user); the auditor's figure for the full plan is $0.0107.
MEASURED = {"source": "smoke 2, 2026-12-17", "cost_per_task_run": 0.0107, "seconds_per_task_run": 81.0, "requests_per_task_run": 27.2, "task_runs": 158}
DEFAULT_ALL_BLOCK_TOKENS = 2500.0     # used only when no block report is given: mean tokens of an m_all / m_plc_all block (the report of mp_blocks.py replaces it)


def full_plan(U=20, n=7, a1_tasks=147, populations=2, primary=4, opt1=2, opt2=4, extra_prompt=1000.0, seconds=SECONDS_PER_REQUEST,
              throttle=(0.0, 0.02, 0.136), wait_s=70.0, path=SRC, price_lists=None, blocks=None, controls=4, control_n=20):
    """The whole run in the human's order: requests, dollars (at three price lists, mean of the study's two passes, with the heavier and lighter pass beside) and days at ONE process.
    `blocks` = the report of mp_blocks.py ({population: {arm: {"tokens_mean_est": ...}}}): the mean block of m_all and m_plc_all per population in tokens (an estimate, characters / 3.5);
    without it DEFAULT_ALL_BLOCK_TOKENS is used and the printout says so. The other seeded arms carry `extra_prompt` tokens (3 definitions).
    `throttle` = shares of requests that meet a 429 and wait `wait_s` once (0.136 = 12 of 88 in the probe of 16 Dec; the probe was a burst, a run at one process should see far fewer)."""
    with open(path) as f:
        cells = json.load(f)["ds"]["cells"]
    p1, p2 = per_task(cells["a1_pass1"]), per_task(cells["a1_pass2"])
    mean = {k: (p1[k] + p2[k]) / 2 for k in p1}
    seeded_each = U * (n - 1)
    pops = (8, 0)[:populations]

    def all_tokens(b, arm):
        return float(((blocks or {}).get(f"b{b}", {}).get(arm) or {}).get("tokens_mean_est", DEFAULT_ALL_BLOCK_TOKENS))
    # (step, task-runs, extra prompt tokens per request: one number, or per-arm numbers for the many-tool arms)
    ctl = lambda j: [(f"ctl{j}", control_n, None)] if j <= controls else []      # noqa: E731  F2 (CP4 audit): A1 again on the fixed control tasks after each group
    plan = [("a1", a1_tasks, None)] + [(f"primary-b{b}", primary * seeded_each, extra_prompt) for b in pops] + ctl(1) + [(f"optall-b{b}", 2 * seeded_each, [all_tokens(b, "m_all"), all_tokens(b, "m_plc_all")]) for b in pops] + ctl(2) \
        + [(f"opt2-b{b}", opt2 * seeded_each, extra_prompt) for b in pops] + ctl(3) + [(f"optgate-b{b}", opt1 * seeded_each, extra_prompt) for b in pops] + ctl(4)       # AUTH-086: the m_gate pair is LAST
    steps, tot = [], {"task_runs": 0, "requests": 0.0, "cost": {}}
    for sid, runs, seeded in plan:
        row = {"step": sid, "task_runs": runs, "requests": runs * mean["requests"], "hours_at_one_process": runs * mean["requests"] * seconds / 3600, "cost": {}}
        for name, price in (price_lists or PRICES).items():
            def one(vol):
                if seeded is None:
                    return cost(vol, price, 0.0, runs)
                if isinstance(seeded, list):            # the two many-tool arms, half of the task-runs each
                    return sum(cost(vol, price, x, runs / len(seeded)) for x in seeded)
                return cost(vol, price, seeded, runs)
            row["cost"][name] = {tag: one(vol) for tag, vol in (("lighter pass", p2), ("mean", mean), ("heavier pass", p1))}
            t = tot["cost"].setdefault(name, {"lighter pass": 0.0, "mean": 0.0, "heavier pass": 0.0})
            for tag in t:
                t[tag] += row["cost"][name][tag]
        tot["task_runs"] += runs
        tot["requests"] += row["requests"]
        steps.append(row)
    tot["at_measured_rates"] = {"source": MEASURED["source"], "cost": tot["task_runs"] * MEASURED["cost_per_task_run"], "hours_at_one_process": tot["task_runs"] * MEASURED["seconds_per_task_run"] / 3600,
                                "days_at_one_process": tot["task_runs"] * MEASURED["seconds_per_task_run"] / 86400, "requests": tot["task_runs"] * MEASURED["requests_per_task_run"],
                                "cost_per_task_run": MEASURED["cost_per_task_run"], "seconds_per_task_run": MEASURED["seconds_per_task_run"]}
    tot["days_at_one_process"] = {f"{100 * th:.1f}% of requests throttled, {wait_s:g} s each": (tot["requests"] * (seconds + th * wait_s)) / 86400 for th in throttle}
    return {"steps": steps, "total": tot, "assumptions": {"seconds_per_request": seconds, "extra_prompt_per_request_in_seeded_arms": extra_prompt, "requests_per_task": mean["requests"],
            "a1_tasks": a1_tasks, "U": U, "n": n, "populations": populations, "controls": {"runs": controls, "tasks_each": control_n},
            "all_block_tokens": {f"b{b}": {a: all_tokens(b, a) for a in ("m_all", "m_plc_all")} for b in pops}, "all_block_source": "mp_blocks report (gold stores, estimated tokens)" if blocks else f"default {DEFAULT_ALL_BLOCK_TOKENS:g} tokens (no block report given)", "arms": {"primary": primary, "optional_first": opt1, "optional_rest": opt2},
            "not_included": "retries of failed requests, tasks that hit the step cap longer than the study's, a change in requests per task caused by the seeds, the m_plc_fam arm (needs scheme A)"}}


def fmt_full(o):
    a = o["assumptions"]
    L = [f"Full plan: A1 on {a['a1_tasks']} tasks once; {a['populations']} populations x ({a['arms']['primary']} primary + {a['arms']['optional_first'] + a['arms']['optional_rest'] + 2} optional, with m_all and m_plc_all) arms x {a['U'] * (a['n'] - 1)} measured sessions; "
         f"{o['total']['task_runs']} task-runs, about {o['total']['requests']:.0f} requests ({a['requests_per_task']:.1f} per task); report-only ${REPORT_AT:g}, hard cap ${HARD:g}"]
    names = list(o["total"]["cost"])
    L.append("step | task-runs | requests | hours at one process | " + " | ".join(f"${n.split('(')[0].strip()}" for n in names))
    for r in o["steps"]:
        L.append(f"{r['step']} | {r['task_runs']} | {r['requests']:.0f} | {r['hours_at_one_process']:.1f} | " + " | ".join(f"{r['cost'][n]['mean']:.2f}" for n in names))
    L.append("TOTAL | " + f"{o['total']['task_runs']} | {o['total']['requests']:.0f} | {o['total']['requests'] * a['seconds_per_request'] / 3600:.0f} | " + " | ".join(f"{o['total']['cost'][n]['mean']:.2f}" for n in names))
    for n in names:
        t = o["total"]["cost"][n]
        L.append(f"  {n}: ${t['lighter pass']:.2f} (lighter pass) to ${t['heavier pass']:.2f} (heavier pass), mean ${t['mean']:.2f}")
    L.append("  days at one process (" + f"{a['seconds_per_request']:g} s per request): " + "; ".join(f"{k}: {v:.1f} d" for k, v in o["total"]["days_at_one_process"].items()))
    m = o["total"]["at_measured_rates"]
    L.append(f"  AT THE MEASURED RATES of {m['source']} (${m['cost_per_task_run']:g} and {m['seconds_per_task_run']:g} s per task-run): ${m['cost']:.2f}, {m['hours_at_one_process']:.0f} h = {m['days_at_one_process']:.1f} days at one process, about {m['requests']:.0f} requests; hard cap ${HARD:g}")
    L.append(f"  A1 drift controls: {a['controls']['runs']} re-runs of {a['controls']['tasks_each']} fixed tasks (ctl1 to ctl4), included above")
    L.append("  m_all / m_plc_all blocks (tokens per request, mean): " + "; ".join(f"{p} {v['m_all']:.0f} / {v['m_plc_all']:.0f}" for p, v in a["all_block_tokens"].items()) + f" [{a['all_block_source']}]")
    L.append("  not included: " + a["not_included"])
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
    ap.add_argument("--blocks", default=None, help="with --full: the JSON report of mp_blocks.py (real block sizes of m_all and m_plc_all)")
    ap.add_argument("--full", action="store_true", help="the whole run in the human's order (shared A1, two populations, primary and optional arms)")
    a = ap.parse_args()
    if a.full:
        blocks = json.load(open(a.blocks)) if a.blocks else None
        fp = full_plan(a.U, a.n, extra_prompt=a.extra_prompt, blocks=blocks)
        print(fmt_full(fp))
        if a.out:
            with open(a.out, "w") as f:
                json.dump(fp, f, indent=1, sort_keys=True)
        sys.exit(0)
    o = estimate(a.U, a.n, a.seeded_arms, a.extra_prompt)
    print(fmt(o))
    if a.populations > 1:
        print(f"x {a.populations} populations: " + "; ".join(f"{k} ${a.populations * v['mean']['total']:.2f} (mean)" for k, v in o["cost"].items()))
    if a.out:
        with open(a.out, "w") as f:
            json.dump(o, f, indent=1, sort_keys=True)
