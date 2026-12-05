"""D6 round 3, study S3: recurrence of tool use (person vs project vs everyone) and accounting checks on SyFI TraceLab v0.0.2 (public, CC BY 4.0, pseudonymised ids, no text; 665,453 LLM rounds, 52 users; Claude Code rows have project ids, Codex rows do not).
stdlib only; aggregates only; tool NAMES ARE NEVER PRINTED (MCP names can reveal private server names): only classes and counts.
Run: python3 -I design/package-v5/tools/d6r3_tl_analyze.py TRACE.jsonl.gz HALF        HALF = even | odd | all  (users split by the parity of the sha256 of the pseudonymous user id)
Sessions are ordered per user by their first timestamp. "Non-core" tool names: used by this session, not in the CORE set of generic built-ins of the two harnesses (list below), i.e. other built-ins and MCP tools (names starting with mcp__).
Uncertainty: bootstrap over users (2,000 resamples, seed 1), ratio of sums; paired differences by session within user clusters."""
import collections
import gzip
import hashlib
import json
import random
import statistics
import sys

CORE = {"Bash", "Read", "Edit", "Write", "Grep", "Glob", "MultiEdit", "exec_command", "write_stdin", "apply_patch", "exec", "wait", "shell", "shell_command", "update_plan", "TaskUpdate", "TaskCreate", "TodoWrite", "TaskOutput", "TaskGet", "TaskList", "LS", "ls", "cat"}
K = 3


def uhalf(u):
    return int(hashlib.sha256(u.encode()).hexdigest(), 16) % 2


def boot_mean(clusters, B=2000, seed=1):
    ks = [k for k in clusters if clusters[k][1] > 0]
    if not ks:
        return float("nan"), float("nan"), float("nan"), 0
    pt = sum(clusters[k][0] for k in ks) / sum(clusters[k][1] for k in ks)
    rnd = random.Random(seed)
    v = []
    for _ in range(B):
        s = [ks[rnd.randrange(len(ks))] for _ in ks]
        d = sum(clusters[k][1] for k in s)
        if d:
            v.append(sum(clusters[k][0] for k in s) / d)
    v.sort()
    return pt, v[int(0.025 * len(v))], v[int(0.975 * len(v))], sum(clusters[k][1] for k in ks)


def fmt(t):
    return f"{t[0]:.3f} ({t[1]:.3f} to {t[2]:.3f}) n={t[3]}"


def main(path, half):
    sess = {}
    rows_by_session = collections.defaultdict(list)
    for line in gzip.open(path, "rt"):
        r = json.loads(line)
        u = r["user"]
        if half != "all" and uhalf(u) != (0 if half == "even" else 1):
            continue
        sid = r["session_id"]
        te = r.get("timing_events") or []
        ts = te[0]["timestamp"] if te else None
        tools = [t["tool_name"] for t in (r.get("tools") or []) if t.get("tool_name")]
        s = sess.get(sid)
        if s is None:
            s = sess[sid] = {"u": u, "p": r.get("project"), "prov": r["provider"], "first": ts, "tools": collections.Counter(), "rounds": 0}
        s["rounds"] += 1
        if ts and (s["first"] is None or ts < s["first"]):
            s["first"] = ts
        s["tools"].update(tools)
        rows_by_session[sid].append((r["round_index"], ts, r["input_tokens_total"], r["prefix_tokens"], r["claude_cache_read_input_tokens"], r["claude_cache_creation_input_tokens"], r["claude_uncached_input_tokens"], r["output_tokens"], te[-1]["timestamp"] if te else None, r["provider"]))
    users = collections.Counter(s["u"] for s in sess.values())
    print(f"half={half}: users {len(users)}, sessions {len(sess)}, rounds {sum(s['rounds'] for s in sess.values())}; sessions by provider {dict(collections.Counter(s['prov'] for s in sess.values()))}")
    print(f"rounds per session: median {statistics.median(s['rounds'] for s in sess.values())}, p90 {sorted(s['rounds'] for s in sess.values())[int(0.9 * len(sess))]}")

    def noncore(tools):
        return {t for t in tools if t not in CORE}
    # --- recurrence ---
    order = sorted(sess, key=lambda k: (sess[k]["first"] or ""))
    GH = collections.defaultdict(collections.Counter)  # session counts per name over all earlier sessions of the same PROVIDER (all users)
    user_hist = collections.defaultdict(collections.Counter)
    proj_hist = collections.defaultdict(collections.Counter)
    user_n = collections.Counter()
    proj_n = collections.Counter()
    gl_user_hist = collections.defaultdict(collections.Counter)  # global history excluding the user is computed by subtraction
    R = {k: collections.defaultdict(lambda: [0.0, 0]) for k in ("proj", "user", "user_only", "other_users", "never", "mcp_share")}
    P = {k: collections.defaultdict(lambda: [0.0, 0]) for k in ("hit_proj", "hit_user", "hit_glob", "prec_proj", "prec_user", "prec_glob", "hit_userproj", "has_hist_user", "has_hist_proj")}
    cls = collections.Counter()
    for sid in order:
        s = sess[sid]
        u, p = s["u"], s["p"]
        glob_hist = GH[s["prov"]]
        uk = (u, s["prov"])
        T = noncore(s["tools"])
        cls["sessions"] += 1
        if not T:
            cls["no_noncore"] += 1
        else:
            cls["mcp_names"] += sum(1 for t in T if t.startswith("mcp__"))
            cls["all_names"] += len(T)
        if T:
            n = len(T)
            gu = user_hist[uk]
            gp = proj_hist[(u, p)] if p else None
            other = glob_hist.copy()
            for k_, v_ in gu.items():
                other[k_] -= v_
            R["never"][u][0] += sum(1 for t in T if glob_hist[t] == 0)
            R["never"][u][1] += n
            R["other_users"][u][0] += sum(1 for t in T if other[t] > 0)
            R["other_users"][u][1] += n
            if user_n[uk] > 0:
                R["user"][u][0] += sum(1 for t in T if gu[t] > 0)
                R["user"][u][1] += n
            if p and proj_n[(u, p)] > 0:
                R["proj"][u][0] += sum(1 for t in T if gp[t] > 0)
                R["proj"][u][1] += n
                R["user_only"][u][0] += sum(1 for t in T if gu[t] > 0 and gp[t] == 0)
                R["user_only"][u][1] += n
            # seeds: top-K by session counts
            def topk(c):
                return [t for t, v in sorted(((t, v) for t, v in c.items() if v > 0 and t not in CORE), key=lambda x: (-x[1], x[0]))[:K]]
            sg = topk(other)
            su = topk(gu) if user_n[uk] > 0 else None
            sp = topk(gp) if (p and proj_n[(u, p)] > 0) else None
            for lab, sd in (("glob", sg), ("user", su), ("proj", sp)):
                if sd is None or not sd:
                    continue
                P["hit_" + lab][u][0] += sum(1 for t in T if t in sd) / n
                P["hit_" + lab][u][1] += 1
                P["prec_" + lab][u][0] += sum(1 for t in sd if t in T) / len(sd)
                P["prec_" + lab][u][1] += 1
        for t in noncore(s["tools"]):
            glob_hist[t] += 1
            user_hist[uk][t] += 1
            if p:
                proj_hist[(u, p)][t] += 1
        user_n[uk] += 1
        if p:
            proj_n[(u, p)] += 1
    print(f"\nsessions with no non-core tool: {cls['no_noncore'] / cls['sessions']:.2f}; share of distinct non-core names (per session) that are MCP: {cls['mcp_names'] / max(1, cls['all_names']):.2f}")
    print("== Recurrence of a session's non-core tool names (share of the session's names seen before in the scope; pooled over names, user-cluster bootstrap) ==")
    print("  seen in the SAME USER'S earlier sessions (any project):", fmt(boot_mean(R["user"])))
    print("  seen in the same user's earlier sessions of the SAME PROJECT (Claude rows):", fmt(boot_mean(R["proj"])))
    print("  seen in the same user's earlier sessions but NOT in the same project's:", fmt(boot_mean(R["user_only"])))
    print("  seen in OTHER users' earlier sessions:", fmt(boot_mean(R["other_users"])))
    print("  never seen before by anyone in this half (first appearance):", fmt(boot_mean(R["never"])))
    print(f"\n== Top-{K} seeds by session count from each history; per-session coverage (share of the session's non-core names in the seeds) and precision (share of seeds used); sessions with a non-empty seed list ==")
    for lab in ("glob", "user", "proj"):
        print(f"  {lab:5s}: coverage {fmt(boot_mean(P['hit_' + lab]))}; precision {fmt(boot_mean(P['prec_' + lab]))}")
    # paired: user vs glob on the sessions where both exist -> recompute pairs
    pairs = collections.defaultdict(lambda: [0.0, 0])
    pairs2 = collections.defaultdict(lambda: [0.0, 0])
    GH.clear()
    user_hist.clear()
    proj_hist.clear()
    user_n.clear()
    proj_n.clear()
    for sid in order:
        s = sess[sid]
        u, p = s["u"], s["p"]
        glob_hist = GH[s["prov"]]
        uk = (u, s["prov"])
        T = noncore(s["tools"])
        if T and user_n[uk] > 0:
            gu = user_hist[uk]
            other = glob_hist.copy()
            for k_, v_ in gu.items():
                other[k_] -= v_

            def topk(c):
                return [t for t, v in sorted(((t, v) for t, v in c.items() if v > 0 and t not in CORE), key=lambda x: (-x[1], x[0]))[:K]]
            sg, su = topk(other), topk(gu)
            if sg and su:
                pairs[u][0] += (sum(1 for t in T if t in su) - sum(1 for t in T if t in sg)) / len(T)
                pairs[u][1] += 1
            if p and proj_n[(u, p)] > 0:
                sp = topk(proj_hist[(u, p)])
                if sp and su:
                    pairs2[u][0] += (sum(1 for t in T if t in sp) - sum(1 for t in T if t in su)) / len(T)
                    pairs2[u][1] += 1
        for t in T:
            glob_hist[t] += 1
            user_hist[uk][t] += 1
            if p:
                proj_hist[(u, p)][t] += 1
        user_n[uk] += 1
        if p:
            proj_n[(u, p)] += 1
    print("  paired coverage difference, own-user seeds minus other-users' seeds (sessions where both lists are non-empty):", fmt(boot_mean(pairs)))
    print("  paired coverage difference, own-project seeds minus own-user seeds (Claude sessions with a project history):", fmt(boot_mean(pairs2)))
    # --- accounting checks on Claude rows ---
    cont, rd_by_gap = [], {g: [0.0, 0] for g in ((0, 30), (30, 300), (300, 3600), (3600, 10 ** 12))}
    cw_total = [0, 0]
    from datetime import datetime

    def tp(x):
        return datetime.fromisoformat(x.replace("Z", "+00:00")).timestamp()
    nclaude = 0
    for sid, rows in rows_by_session.items():
        if sess[sid]["prov"] != "claude":
            continue
        rows.sort(key=lambda x: x[0])
        for i in range(1, len(rows)):
            a, b = rows[i - 1], rows[i]
            nclaude += 1
            if a[2]:
                cont.append((b[3] or 0) / a[2])
            if b[1] and a[8] and a[2]:
                g = tp(b[1]) - tp(a[8])
                for gg in rd_by_gap:
                    if gg[0] <= g < gg[1]:
                        rd_by_gap[gg][0] += 1.0 if (b[3] or 0) < 0.5 * a[2] else 0.0   # prefix_tokens equals cache_read in this release (checked), so the check is: was the previous prompt mostly read back from cache?
                        rd_by_gap[gg][1] += 1
                        break
    print(f"\n== Accounting checks on Claude rounds ({nclaude} consecutive pairs) ==")
    if cont:
        cs = sorted(cont)
        print(f"  prefix continuity prefix_t / input_(t-1): median {statistics.median(cs):.3f}, p10 {cs[int(0.1 * len(cs))]:.3f}, p90 {cs[int(0.9 * len(cs))]:.3f}; share within [0.98, 1.02]: {sum(1 for c in cs if 0.98 <= c <= 1.02) / len(cs):.3f}")
    for g, (sm, n) in rd_by_gap.items():
        if n:
            print(f"  gap {g[0]}-{g[1] if g[1] < 10 ** 11 else 'inf'} s (previous round's last event to this round's first event): rounds {n}, share where less than half of the previous prompt was read from cache (cache lost) {sm / n:.3f}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
