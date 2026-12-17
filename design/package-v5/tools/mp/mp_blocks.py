"""Pilot P, INT-T-157 add-on: how big are the seed blocks of the arms that hand over MANY tools (m_all) and their matched placebo (m_plc_all)? Offline; no model request; no network.
The block of m_all holds one definition for every tool of the user's earlier sessions (no cap), so a session late in a habit-heavy population can carry dozens of definitions.
`block_report` renders every session's block exactly as `SeededSurface.block()` does (checked equal in the tests) and reports the number of tools, characters and ESTIMATED tokens
(characters / CHARS_PER_TOKEN, an assumption: the pilot has no tokenizer; calibrated nowhere, so the figure is an estimate to size the cost, not a measurement; the live run records
the real prompt tokens). The largest block of each population can be written to a file and given to `mp_preflight.py --block-file` to re-check that it can be placed in every task.
Before the live run the stores are GOLD (the earlier sessions' ground-truth needs), an upper bound of what A1's logs will hold; after A1 the real stores are used (same code).
"""
import json
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mp_data as D  # noqa: E402
import mp_seed_rules as R  # noqa: E402
import mp_surface as S  # noqa: E402

CHARS_PER_TOKEN = 3.5          # assumption (JSON tool definitions); printed with every figure
BLOCK_ARMS = ("m_all", "m_plc_all")
CALL, SEARCH = "tools__call", "tools__search"


def render_defs_block(frozen, seeds, call_name=CALL):
    """The text of SeededSurface.block() in mode "defs" for the given seeds; `frozen` = {name: json.dumps(definition, sort_keys=True)}."""
    names = sorted(dict.fromkeys(seeds))
    if not names:
        return ""
    return S.HEADER_DEFS.format(call=call_name) + "\n" + json.dumps([json.loads(frozen[n]) for n in names], sort_keys=True)


def block_report(manifest, stores, tasks, defs, seed=0, arms=BLOCK_ARMS, m=3, return_blocks=False):
    """{arm: {...statistics...}} over the measured sessions; `defs` = the catalogue's definitions (AppWorld's function-calling docs)."""
    frozen = {d["function"]["name"]: json.dumps(d, sort_keys=True) for d in defs}
    catalogue = sorted((n for n in frozen if not D.is_core(n)), key=D.api_key)
    spec = {a: (R.ARMS.get(a) or R.OPTIONAL_ARMS[a]) for a in ("m_all",) + tuple(a for a in arms if a != "m_all")}
    plan = R.plan_seeds(manifest, stores, tasks, catalogue, m, spec, seed)
    out, blocks = {}, {}
    for arm in arms:
        rows = []
        for r in plan["sessions"]:
            seeds = r["offers"][arm]
            unknown = [n for n in seeds if n not in frozen]
            b = render_defs_block(frozen, [n for n in seeds if n in frozen])
            rows.append({"user": r["user"], "k": r["k"], "task": r["task"], "n_tools": len(seeds), "unknown_in_catalogue": len(unknown), "chars": len(b)})
        big = max(rows, key=lambda x: (x["chars"], x["n_tools"], x["user"], x["k"]))
        n = len(rows)
        out[arm] = {"sessions": n, "tools_mean": sum(x["n_tools"] for x in rows) / n, "tools_max": max(x["n_tools"] for x in rows),
                    "chars_mean": sum(x["chars"] for x in rows) / n, "chars_max": big["chars"], "tokens_mean_est": sum(x["chars"] for x in rows) / n / CHARS_PER_TOKEN,
                    "tokens_max_est": big["chars"] / CHARS_PER_TOKEN, "largest": big, "chars_per_token_assumed": CHARS_PER_TOKEN,
                    "unknown_in_catalogue": sum(x["unknown_in_catalogue"] for x in rows), "seeds_sha256": plan["seeds_sha256"]}
        blocks[arm] = render_defs_block(frozen, [n for n in next(r for r in plan["sessions"] if (r["user"], r["k"]) == (big["user"], big["k"]))["offers"][arm] if n in frozen])
    return (out, blocks) if return_blocks else out


def fmt(rep):
    L = [f"Seed blocks of the many-tool arms (definitions mode; tokens ESTIMATED at {CHARS_PER_TOKEN} characters per token)"]
    for pop, arms in rep.items():
        for arm, r in arms.items():
            L.append(f"  {pop} {arm}: {r['sessions']} sessions; tools mean {r['tools_mean']:.1f}, max {r['tools_max']}; block mean {r['chars_mean']:.0f} chars (~{r['tokens_mean_est']:.0f} tokens), "
                     f"largest {r['chars_max']} chars (~{r['tokens_max_est']:.0f} tokens; user {r['largest']['user']}, session {r['largest']['k']})")
    return "\n".join(L)


def appworld_defs(root, task_id=None):
    """The catalogue's definitions as the harness sees them (api_docs__ excluded), read from ONE train/dev task's API docs. Needs the AppWorld Python."""
    from appworld import update_root
    update_root(root)
    from appworld.task import Task
    tasks = D.load_tasks(root)
    task = Task.load(task_id=task_id or sorted(tasks)[0])
    return [d for d in task.api_docs.function_calling() if not d["function"]["name"].startswith("api_docs__")]


if __name__ == "__main__":
    import argparse
    import mp_tautology as TT
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--population", action="append", required=True, help="LABEL=manifest.json (repeat)")
    ap.add_argument("--stores", action="append", default=[], help="LABEL=stores.json (default: GOLD stores built from the manifest)")
    ap.add_argument("--root", default=None)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--out", required=True)
    ap.add_argument("--largest-dir", default=None, help="write the largest block of each many-tool arm and population here (<label>-largest-<arm>-block.txt) for mp_preflight --block-file")
    a = ap.parse_args()
    root = a.root or D.default_root()
    defs = appworld_defs(root)
    tasks = D.load_tasks(root)
    sto = dict(x.split("=", 1) for x in a.stores)
    rep = {}
    for spec in a.population:
        label, path = spec.split("=", 1)
        with open(path) as f:
            man = json.load(f)
        if label in sto:
            with open(sto[label]) as f:
                stores = json.load(f)
        else:
            stores = TT.gold_stores(man, tasks)
        rep[label], blocks = block_report(man, stores, tasks, defs, a.seed, return_blocks=True)
        if a.largest_dir:
            os.makedirs(a.largest_dir, exist_ok=True)
            for arm_name, text in blocks.items():
                with open(os.path.join(a.largest_dir, f"{label}-largest-{arm_name}-block.txt"), "w") as f:
                    f.write(text)
    with open(a.out, "w") as f:
        json.dump(rep, f, indent=1, sort_keys=True)
        f.write("\n")
    print(fmt(rep))
