#!/usr/bin/env python3
"""WS7 replay: what would a fixed (static) tool list have cost, simulated on the logged default (A1) trajectories? Offline, no model request.
Run from design/package-v5:  python3 -I -B tools/rq/ws7_replay.py
Method. Take each A1 task-pass as logged. Under a declared list L of tools (known up front, as in the exposure arms):
  (1) a share of its search requests disappears: the share of the task's wrapper-called tools (distinct inner names, non-core) that L contains;
      a removed search takes its request (output + prompt bill, pro rata when the request also holds other calls) and the tokens of its
      result, which later requests would carry at the cached price;
  (2) every remaining request carries the declared definitions: bill x (1 + h * |L| / 10), h = 0.10 (the policy arm's measured per-request
      premium on DeepSeek, about 1.1 x at about 10 tools; sensitivity 0.05 to 0.15);
  (3) the predictor call, if any, is added at its logged bill.
Validation first: replay A1 under the predictor's own declared list (pol seeds) and compare with the policy arm actually run on the same tasks.
h is calibrated on DeepSeek only; gpt-oss is the out-of-model check. GLM is shown but not trusted: its default fails by looping on login, a behaviour a replay cannot change.
Limits: success cannot be replayed (a replay keeps the logged outcome); the saving is a bill saving only; agent behaviour under a list is assumed to be the default's.
Intervals: scenario-clustered percentile bootstrap, B = 2000, seed 20261213."""
import json, os, sys, collections, pathlib
PK = pathlib.Path(__file__).resolve().parents[2]
os.chdir(PK)
sys.path.insert(0, str(PK / "tools/rq")); sys.path.insert(0, str(PK / "inputs/rq/ws6/policy-internals"))
import lib, gold
import ws7_deep as D
R, W = 0.08, 4.0
bill = lambda q: (q["prompt"] - q["cached"]) + R * q["cached"] + W * q["out"]
OUT = PK / "inputs/rq/ws7/deep"


def static_list():
    arms = D.glm_arm_info()
    for t, x in arms["static_today"].items():
        if x.get("declared"):
            return list(x["declared"])


def replay(tr, k, L, h, pred_bill):
    """bill of A1 task k under declared list L"""
    t = tr[k]
    reqs, ev = t["reqs"], t["events"]
    inner = []
    for e in ev:
        if e["type"] == "call" and e.get("route") == "run" and e.get("inner") and not lib.is_core(e["inner"]) and e["inner"] not in inner:
            inner.append(e["inner"])
    cov = (len([n for n in inner if n in L]) / len(inner)) if inner else 0.0
    res_chars = collections.defaultdict(int)
    for e in ev:
        if e["type"] == "result" and e["name"] == "tools__search":
            res_chars[int(e["step"])] += int(e["chars"])
    n = len(reqs)
    total = 0.0
    for j, q in enumerate(reqs, start=1):
        b = bill(q)
        f = cov * (q["n_search"] / max(1, q["ncalls"])) if q["n_search"] else 0.0
        keep = b * (1 - f)
        # tokens of the removed search result no longer carried by the later requests (about 4 characters per token, cached price)
        carry = R * (res_chars.get(j + 1, 0) / 4.0) * (n - j) * (cov if q["n_search"] else 0.0)
        total += max(0.0, keep - carry) * (1 + h * len(L) / 10.0)
    return total + pred_bill


def main():
    rows, tp, tr, cat, U, A, G, tasks = gold.build()
    S9 = [n for n in static_list() if not lib.is_core(n)]
    res = {"static_list": S9, "h": 0.10, "models": {}}
    for m in ("deepseek", "gptoss", "glm"):
        A1 = {k[2]: k for k in tp if k[0] == m and k[1] == "a1"}
        PO = {k[2]: k for k in tp if k[0] == m and k[1] == "pol"}
        keys = sorted(set(A1) & set(PO))
        base = {t: sum(bill(q) for q in tr[A1[t]]["reqs"]) for t in keys}
        pol = {t: tp[PO[t]]["bill"] for t in keys}
        ent = {}
        for h in (0.05, 0.10, 0.15):
            rp = {t: replay(tr, A1[t], set(tp[PO[t]]["seeds"] or []), h, tp[PO[t]]["pred_bill"] or 0) for t in keys}
            rs = {t: replay(tr, A1[t], set(S9), h, 0) for t in keys}
            ro = {t: replay(tr, A1[t], set(), h, 0) for t in keys}   # no list: must reproduce the logged A1 bill
            f = lambda X, Y: (lambda ks: sum(X[k] for k in ks) / sum(Y[k] for k in ks))
            ent[h] = {"check_empty_list_over_A1": D.boot(keys, f(ro, base)),
                      "replay_pol_seeds_over_A1": D.boot(keys, f(rp, base)), "actual_pol_over_A1": D.boot(keys, f(pol, base)),
                      "replay_static9_over_A1": D.boot(keys, f(rs, base)),
                      "static9_over_pol_replay": D.boot(keys, f(rs, rp)),
                      "mean_coverage_static9": round(sum(len([n for n in {e['inner'] for e in tr[A1[t]]['events'] if e['type']=='call' and e.get('route')=='run' and e.get('inner') and not lib.is_core(e['inner'])} if n in S9]) /
                                                         max(1, len({e['inner'] for e in tr[A1[t]]['events'] if e['type']=='call' and e.get('route')=='run' and e.get('inner') and not lib.is_core(e['inner'])})) for t in keys) / len(keys), 3)}
        # per-task agreement between replayed and actual saving (h = 0.10)
        rp = {t: replay(tr, A1[t], set(tp[PO[t]]["seeds"] or []), 0.10, tp[PO[t]]["pred_bill"] or 0) for t in keys}
        xs = [rp[t] - base[t] for t in keys]; ys = [pol[t] - base[t] for t in keys]
        mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
        cor = sum((a - mx) * (b - my) for a, b in zip(xs, ys)) / (sum((a - mx) ** 2 for a in xs) ** .5 * sum((b - my) ** 2 for b in ys) ** .5)
        # typical tasks: neither arm hit the step cap (a replay cannot change runaway behaviour, so it can only be expected to hold here)
        typ = [t for t in keys if tp[A1[t]]["klass"] != "capped" and tp[PO[t]]["klass"] != "capped"]
        rs10 = {t: replay(tr, A1[t], set(S9), 0.10, 0) for t in keys}
        f = lambda X, Y: (lambda ks: sum(X[k] for k in ks) / sum(Y[k] for k in ks))
        tx = [rp[t] - base[t] for t in typ]; ty = [pol[t] - base[t] for t in typ]
        mx, my = sum(tx) / len(tx), sum(ty) / len(ty)
        tcor = sum((a - mx) * (b - my) for a, b in zip(tx, ty)) / (sum((a - mx) ** 2 for a in tx) ** .5 * sum((b - my) ** 2 for b in ty) ** .5)
        ent["typical"] = {"n_tasks": len(typ), "replay_pol_seeds_over_A1": D.boot(typ, f(rp, base)), "actual_pol_over_A1": D.boot(typ, f(pol, base)),
                          "replay_static9_over_A1": D.boot(typ, f(rs10, base)), "per_task_corr": round(tcor, 3)}
        res["models"][m] = {"n_tasks": len(keys), "by_h": ent, "per_task_corr_replay_vs_actual_change": round(cor, 3)}
        e = ent[0.10]
        print(f"\n{m}: {len(keys)} tasks, {len({t.split('_')[0] for t in keys})} scenarios")
        print("  empty-list check (must be 1.00):", e["check_empty_list_over_A1"])
        print("  replay A1 with the predictor's seeds / A1:", e["replay_pol_seeds_over_A1"], " actual pol / A1:", e["actual_pol_over_A1"], " per-task corr", round(cor, 3))
        print("  replay A1 with the static list of 9 / A1:", e["replay_static9_over_A1"], " (h 0.05:", ent[0.05]["replay_static9_over_A1"][0], " h 0.15:", ent[0.15]["replay_static9_over_A1"][0], ") static coverage of used tools", e["mean_coverage_static9"])
        print("  static / replayed policy:", e["static9_over_pol_replay"])
        ty_ = ent["typical"]
        print("  TYPICAL tasks (neither arm capped), n =", ty_["n_tasks"], ": replay pol seeds", ty_["replay_pol_seeds_over_A1"], " actual pol", ty_["actual_pol_over_A1"], " per-task corr", ty_["per_task_corr"], "| replay static", ty_["replay_static9_over_A1"])
    json.dump(res, open(OUT / "D-replay-static.json", "w"), indent=1)


def ceiling():
    """What is left to gain from any better seed source (memory, a companion list, a better predictor) on top of the policy?
    On the policy arm's own trajectories: (a) the whole bill of the searches that remain, with their result tokens (the ceiling: every remaining
    search removed for free); (b) the tools that were missed (used through the wrapper but not declared), by frequency; (c) a replay with the
    three commonest misses added to every list (in sample, so an upper estimate of what a fixed companion list could do)."""
    rows, tp, tr, cat, U, A, G, tasks = gold.build()
    out = {}
    for m in ("deepseek", "gptoss", "glm"):
        P = {k[2]: k for k in tp if k[0] == m and k[1] == "pol"}
        keys = sorted(P)
        tot, srch, miss_ct, nmiss = {}, {}, collections.Counter(), {}
        for t in keys:
            r = tr[P[t]]; reqs, ev = r["reqs"], r["events"]
            seeds = set(tp[P[t]]["seeds"] or [])
            used = []
            for e in ev:
                if e["type"] == "call" and e.get("route") == "run" and e.get("inner") and not lib.is_core(e["inner"]) and e["inner"] not in used:
                    used.append(e["inner"])
            miss = [n for n in used if n not in seeds]
            nmiss[t] = miss
            miss_ct.update(miss)
            chars = collections.defaultdict(int)
            for e in ev:
                if e["type"] == "result" and e["name"] == "tools__search":
                    chars[int(e["step"])] += int(e["chars"])
            n = len(reqs); sc = 0.0
            for j, q in enumerate(reqs, start=1):
                if q["n_search"]:
                    sc += bill(q) * q["n_search"] / max(1, q["ncalls"]) + R * (chars.get(j + 1, 0) / 4.0) * (n - j)
            pb = tp[P[t]]["pred_bill"] or 0
            tot[t] = sum(bill(q) for q in reqs) + pb
            srch[t] = sc
        top3 = [n for n, _ in miss_ct.most_common(3)]
        comp = {}
        for t in keys:
            r = tr[P[t]]; reqs, ev = r["reqs"], r["events"]
            miss = nmiss[t]
            cov = (len([n for n in miss if n in top3]) / len(miss)) if miss else 0.0
            chars = collections.defaultdict(int)
            for e in ev:
                if e["type"] == "result" and e["name"] == "tools__search":
                    chars[int(e["step"])] += int(e["chars"])
            n = len(reqs); b = 0.0
            for j, q in enumerate(reqs, start=1):
                x = bill(q)
                if q["n_search"]:
                    f = cov * q["n_search"] / max(1, q["ncalls"])
                    x = max(0.0, x * (1 - f) - R * (chars.get(j + 1, 0) / 4.0) * (n - j) * cov)
                b += x * (1 + 0.10 * 3 / 10.0)
            comp[t] = b + (tp[P[t]]["pred_bill"] or 0)
        left = {t: tot[t] - srch[t] for t in keys}
        f = lambda X, Y: (lambda ks: sum(X[k] for k in ks) / sum(Y[k] for k in ks))
        out[m] = {"n_tasks": len(keys), "search_share_of_policy_bill": D.boot(keys, lambda ks: sum(srch[k] for k in ks) / sum(tot[k] for k in ks)),
                  "ceiling_all_remaining_searches_removed_over_policy": D.boot(keys, f(left, tot)),
                  "top_missed_tools": [(n, c) for n, c in miss_ct.most_common(6)], "tasks_with_a_miss": sum(1 for t in keys if nmiss[t]),
                  "mean_missed_tools_per_task": round(sum(len(v) for v in nmiss.values()) / len(keys), 2),
                  "replay_add_top3_missed_over_policy_in_sample": D.boot(keys, f(comp, tot))}
        print(m, json.dumps(out[m]))
    json.dump(out, open(OUT / "E-ceiling-on-policy.json", "w"), indent=1)


def defshare():
    """Consultant's question (20 Dec): what share of the DEFAULT arm's input is definitions returned by searches? If it is small, a router-style design
    (definitions kept out of the main prompt, as in CacheRouter 2608.22708) has no prize here. On the default's own trajectories: the tokens of each search
    result (characters / 4) are read fresh by the next request and then carried by every later request of the task. Shares of (a) all prompt tokens
    summed over requests and (b) the bill (fresh read at price 1, later reads at the cached price R). Upper bound for a router: it would also pay for its own
    request. The 4-characters-per-token rule is an approximation. Output E3-a1-definition-share.json."""
    rows, tp, tr, cat, U, A, G, tasks = gold.build()
    out = {}
    for m in ("deepseek", "gptoss", "glm"):
        A1 = {k[2]: k for k in tp if k[0] == m and k[1] == "a1"}
        keys = sorted(A1)
        tok, prm, bl, tb = {}, {}, {}, {}
        for t in keys:
            r = tr[A1[t]]; reqs, ev = r["reqs"], r["events"]
            chars = collections.defaultdict(int)
            for e in ev:
                if e["type"] == "result" and e["name"] == "tools__search":
                    chars[int(e["step"])] += int(e["chars"])
            n = len(reqs); a = b = 0.0
            for j in range(1, n):
                x = chars.get(j + 1, 0) / 4.0
                a += x * (n - j)
                b += x * (1 + R * max(0, n - j - 1))
            tok[t], bl[t] = a, b
            prm[t] = sum(q["prompt"] for q in reqs)
            tb[t] = sum(bill(q) for q in reqs)
        out[m] = {"n_tasks": len(keys),
                  "search_result_tokens_share_of_prompt_tokens": D.boot(keys, lambda ks: sum(tok[k] for k in ks) / sum(prm[k] for k in ks)),
                  "search_result_share_of_bill": D.boot(keys, lambda ks: sum(bl[k] for k in ks) / sum(tb[k] for k in ks)),
                  "tasks_with_a_search": sum(1 for t in keys if tok[t] > 0)}
        print(m, json.dumps(out[m]))
    json.dump(out, open(OUT / "E3-a1-definition-share.json", "w"), indent=1)


def delegation():
    """Conditions that decide whether delegation designs (a router request per long-tail call, CacheRouter 2608.22708; an inner agent behind one tool, 2612.08227)
    or per-step re-selection (Vanta: 3% of conversations switch topic) could transfer to AppWorld. From the logged trajectories, no model request:
    (a) long-tail (non-core) calls per task and per request of the default: a router would open at least one extra request per such call;
    (b) distinct apps among the long-tail tools a task uses, and the share of tasks that use two or more (how often the 'topic' changes within a task);
    (b2) the long-tail calls that go through the wrapper (the channel a router added to the policy would serve) against those to directly exposed tools;
    (b3) requests whose every call is a login or credential call (what a login-bundling meta-tool, as in AWO, could remove at most);
    (c) on the policy arm: the share of its bill that is the carry of the remaining searches' result tokens (the only part a router for the fallback alone
        could remove) and the share that is the search requests themselves (which a router does not remove). Output E4-delegation-conditions.json."""
    rows, tp, tr, cat, U, A, G, tasks = gold.build()
    out = {}
    for m in ("deepseek", "gptoss", "glm"):
        res = {}
        for arm in ("a1", "pol"):
            K = {k[2]: k for k in tp if k[0] == m and k[1] == arm}
            keys = sorted(K)
            lt, nreq, nsr, apps, carry, sreq, tot, nuse = {}, {}, {}, {}, {}, {}, {}, {}
            wch, lgb, lgr, lgc = {}, {}, {}, {}
            isl = lambda n: n.endswith('__login') or n in ('supervisor__show_account_passwords', 'supervisor__show_profile')
            for t in keys:
                r = tr[K[t]]; reqs, ev = r["reqs"], r["events"]
                calls = [e["inner"] for e in ev if e["type"] == "call" and e.get("route") == "run" and e.get("inner") and not lib.is_core(e["inner"])]
                lt[t] = len(calls); nuse[t] = len(set(calls))
                wch[t] = sum(1 for e in ev if e["type"] == "call" and e.get("route") == "run" and e.get("inner") and not lib.is_core(e["inner"]) and e["name"] == "tools__call")
                bystep = collections.defaultdict(list)
                for e in ev:
                    if e["type"] == "call" and e.get("inner"):
                        bystep[int(e["step"])].append(e["inner"])
                lgb[t] = sum(bill(q) for j, q in enumerate(reqs, start=1) if bystep.get(j) and all(isl(x) for x in bystep[j]))
                lgr[t] = sum(1 for j, q in enumerate(reqs, start=1) if bystep.get(j) and all(isl(x) for x in bystep[j]))
                lgc[t] = sum(1 for j, q in enumerate(reqs, start=1) if bystep.get(j) and all(isl(x) for x in bystep[j]) and not any(x.endswith('__login') for x in bystep[j]))  # credential-only requests (passwords, profile): what a bundle that absorbs the credential call into the login would remove
                apps[t] = len({c.split("__")[0] for c in calls})
                nreq[t] = len(reqs); nsr[t] = sum(1 for q in reqs if q["n_search"])
                chars = collections.defaultdict(int)
                for e in ev:
                    if e["type"] == "result" and e["name"] == "tools__search":
                        chars[int(e["step"])] += int(e["chars"])
                n = len(reqs); c = sq = 0.0
                for j, q in enumerate(reqs, start=1):
                    if q["n_search"]:
                        sq += bill(q) * q["n_search"] / max(1, q["ncalls"])
                        c += (chars.get(j + 1, 0) / 4.0) * (1 + R * max(0, n - j - 1))
                carry[t], sreq[t] = c, sq
                tot[t] = sum(bill(q) for q in reqs) + (tp[K[t]]["pred_bill"] or 0)
            res[arm] = {"n_tasks": len(keys),
                        "long_tail_calls_per_task": round(sum(lt.values()) / len(keys), 2),
                        "distinct_long_tail_tools_per_task": round(sum(nuse.values()) / len(keys), 2),
                        "requests_per_task": round(sum(nreq.values()) / len(keys), 2),
                        "requests_with_a_search_per_task": round(sum(nsr.values()) / len(keys), 2),
                        "wrapper_channel_long_tail_calls_per_task": round(sum(wch.values()) / len(keys), 2),
                        "directly_exposed_long_tail_calls_per_task": round((sum(lt.values()) - sum(wch.values())) / len(keys), 2),
                        "mean_bill_units_per_task": round(sum(tot.values()) / len(keys)),
                        "login_only_requests_share_of_requests": D.boot(keys, lambda ks: sum(lgr[k] for k in ks) / sum(nreq[k] for k in ks)),
                        "login_only_requests_share_of_bill": D.boot(keys, lambda ks: sum(lgb[k] for k in ks) / sum(tot[k] for k in ks)),
                        "login_only_requests_per_task": round(sum(lgr.values()) / len(keys), 2),
                        "credential_only_requests_per_task": round(sum(lgc.values()) / len(keys), 2),
                        "credential_only_share_of_login_only_requests": D.boot(keys, lambda ks: sum(lgc[k] for k in ks) / sum(lgr[k] for k in ks)),
                        "long_tail_calls_per_request": D.boot(keys, lambda ks: sum(lt[k] for k in ks) / sum(nreq[k] for k in ks)),
                        "mean_apps_per_task": round(sum(apps.values()) / len(keys), 2),
                        "share_tasks_with_2plus_apps": D.boot(keys, lambda ks: sum(1 for k in ks if apps[k] >= 2) / len(ks)),
                        "search_result_carry_share_of_bill": D.boot(keys, lambda ks: sum(carry[k] for k in ks) / sum(tot[k] for k in ks)),
                        "search_request_share_of_bill": D.boot(keys, lambda ks: sum(sreq[k] for k in ks) / sum(tot[k] for k in ks))}
        out[m] = res
        print(m, json.dumps(res))
    json.dump(out, open(OUT / "E4-delegation-conditions.json", "w"), indent=1)


def retrieval():
    """Replay of a no-model retrieval list (BM25 of the instruction against the catalogue fused with the train-history prior; tools/rq/policy_exposure.py
    variant `retrieve`) on the logged default trajectories, at k = 9 (the predictor's mean list size) and k = 14. Same method, validation and limits as main().
    The retrieval rule is the repo's own, run offline on the held-out instructions; no model request. Output E2-replay-retrieval.json."""
    import glob
    import policy_exposure as PE
    rows, tp, tr, cat, U, A, G, tasks = gold.build()
    catalogue = []
    for f in sorted(glob.glob(gold.DATA + "api_docs/function_calling/*.json")):
        catalogue += json.load(open(f))
    hist = PE.build_history(gold.DATA.rstrip("/"))
    instr = {}
    for k in tp:
        instr.setdefault(k[2], tp[k]["instruction"])
    lists = {kk: {t: [n for n in PE.initial_exposure(instr[t], catalogue, hist, {"variant": "retrieve", "k": kk})["declare"] if not lib.is_core(n)] for t in tasks} for kk in (9, 14)}
    out = {"method": "BM25 + train-history prior, top k, replayed on A1 trajectories; h = 0.10"}
    f = lambda X, Y: (lambda ks: sum(X[k] for k in ks) / sum(Y[k] for k in ks))
    for m in ("deepseek", "gptoss", "glm"):
        A1 = {k[2]: k for k in tp if k[0] == m and k[1] == "a1"}
        PO = {k[2]: k for k in tp if k[0] == m and k[1] == "pol"}
        keys = sorted(set(A1) & set(PO))
        base = {t: sum(bill(q) for q in tr[A1[t]]["reqs"]) for t in keys}
        rp = {t: replay(tr, A1[t], set(tp[PO[t]]["seeds"] or []), 0.10, tp[PO[t]]["pred_bill"] or 0) for t in keys}
        e = {"n_tasks": len(keys), "replay_predictor_seeds_over_A1": D.boot(keys, f(rp, base))}
        for kk in (9, 14):
            rr = {t: replay(tr, A1[t], set(lists[kk][t]), 0.10, 0) for t in keys}
            e[f"replay_retrieve_k{kk}_over_A1"] = D.boot(keys, f(rr, base))
            e[f"retrieve_k{kk}_over_predictor_replay"] = D.boot(keys, f(rr, rp))
            e[f"mean_coverage_retrieve_k{kk}"] = round(sum(len([n for n in {x['inner'] for x in tr[A1[t]]['events'] if x['type']=='call' and x.get('route')=='run' and x.get('inner') and not lib.is_core(x['inner'])} if n in lists[kk][t]]) / max(1, len({x['inner'] for x in tr[A1[t]]['events'] if x['type']=='call' and x.get('route')=='run' and x.get('inner') and not lib.is_core(x['inner'])})) for t in keys) / len(keys), 3)
        out[m] = e
        print(m, json.dumps(e))
    json.dump(out, open(OUT / "E2-replay-retrieval.json", "w"), indent=1)


def failshare():
    """Final policy synthesis (20 Dec; principle 11): how much of each arm's bill is spent on tasks that do not succeed, and how much of that on
    tasks that never complete (step cap or policy stop) against tasks that complete with a wrong result? This is the room a mechanism aimed at failing tasks
    (Hwang et al. 2610.21571's text "Insight" memory, a loop guard, a stop rule) could work on; it is an upper bound on a bill share, not a saving (a memory
    that rescues a task also adds the rest of its run, and success is not replayable). Ratios of sums, scenario-clustered bootstrap (D.boot). Output E5-failure-bill-share.json."""
    rows = [json.loads(l) for l in open("inputs/rq/ws6/data/taskpasses.jsonl")]
    out = {}
    for m, arm in (("deepseek", "a1"), ("deepseek", "pol_nocon"), ("deepseek", "pol"), ("gptoss", "a1"), ("gptoss", "pol"), ("glm", "a1"), ("glm", "pol")):
        d = {r["task"]: (r["bill"], bool(r["success"]), r["klass"]) for r in rows if r["model"] == m and r["arm"] == arm}
        keys = sorted(d)
        tot = lambda ks: sum(d[k][0] for k in ks)
        fail = lambda ks: sum(d[k][0] for k in ks if not d[k][1])
        never = lambda ks: sum(d[k][0] for k in ks if not d[k][1] and d[k][2] != "completed")
        wrong = lambda ks: sum(d[k][0] for k in ks if not d[k][1] and d[k][2] == "completed")
        out[f"{m}/{arm}"] = {"n_tasks": len(keys), "success_rate": sum(1 for k in keys if d[k][1]) / len(keys),
                             "failed_tasks": sum(1 for k in keys if not d[k][1]),
                             "failed_never_completed": sum(1 for k in keys if not d[k][1] and d[k][2] != "completed"),
                             "failed_completed_wrong": sum(1 for k in keys if not d[k][1] and d[k][2] == "completed"),
                             "bill_share_failed": D.boot(keys, lambda ks: fail(ks) / tot(ks)),
                             "bill_share_failed_never_completed": D.boot(keys, lambda ks: never(ks) / tot(ks)),
                             "bill_share_failed_completed_wrong": D.boot(keys, lambda ks: wrong(ks) / tot(ks))}
        print(m, arm, json.dumps(out[f"{m}/{arm}"]))
    json.dump(out, open(OUT / "E5-failure-bill-share.json", "w"), indent=1)


if __name__ == "__main__":
    (failshare() if sys.argv[1:] == ["failshare"] else delegation() if sys.argv[1:] == ["delegation"] else defshare() if sys.argv[1:] == ["defshare"] else ceiling() if sys.argv[1:] == ["ceiling"] else retrieval() if sys.argv[1:] == ["retrieval"] else main())
