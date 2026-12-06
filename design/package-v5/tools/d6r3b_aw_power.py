"""D6 round 3b, B7: planning numbers from the measured AppWorld per-task vectors (the lead's CSV, content-free). stdlib only; descriptive arithmetic, not a test.
Bill proxy per task: fresh_input + cache_write + 0.1 * cache_read + 5 * output (token units, not money).
For each (study, model) cell with A1 passes 1 and 2 and an arm pass 1 (arms ps, ca, k0, h, ks60, m): paired log ratio against A1 pass 1: mean, SD, correlation of the log bills, the variance left after adjusting for the task's OTHER A1 pass (ln bill of A1 pass 2 as a baseline covariate), the scenario ICC of the log ratio (one-way ANOVA; tasks per scenario about 3) and the design effect, success rates and discordant share.
Then: tasks needed for a half-width delta of the mean log ratio (raw, adjusted, adjusted with design effect), tasks needed for a risk-difference half-width h at measured discordance, and the break-even table m <= s*g.
Also the per-design requests, prompt and output tokens per task of D4 pass 1 (checks the methodological review's statement about PS).
Run: python3 -I design/package-v5/tools/d6r3b_aw_power.py design/package-v5/inputs/d6/aw-vectors/aw-per-task-vectors.csv"""
import collections
import csv
import math
import statistics
import sys


def bill(r):
    f = lambda k: float(r[k] or 0)
    return f("fresh_input") + f("cache_write") + 0.1 * f("cache_read") + 5 * f("output")


def corr(x, y):
    mx, my = statistics.mean(x), statistics.mean(y)
    sxy = sum((a - mx) * (b - my) for a, b in zip(x, y))
    sxx = sum((a - mx) ** 2 for a in x)
    syy = sum((b - my) ** 2 for b in y)
    return sxy / math.sqrt(sxx * syy) if sxx > 0 and syy > 0 else float("nan")


def icc(groups):
    """one-way ANOVA ICC for lists of values by group; unequal sizes via n0"""
    k = len(groups)
    N = sum(len(g) for g in groups)
    gm = sum(sum(g) for g in groups) / N
    ssb = sum(len(g) * (statistics.mean(g) - gm) ** 2 for g in groups)
    ssw = sum(sum((v - statistics.mean(g)) ** 2 for v in g) for g in groups)
    msb, msw = ssb / (k - 1), ssw / (N - k)
    n0 = (N - sum(len(g) ** 2 for g in groups) / N) / (k - 1)
    return max(0.0, (msb - msw) / (msb + (n0 - 1) * msw)), n0


def main(fn):
    rows = list(csv.DictReader(open(fn)))
    by = collections.defaultdict(dict)  # (study, model, design, pass) -> task -> row
    for r in rows:
        by[(r["study"], r["model"], r["design"], r["pass"])][r["task"]] = r
    print("== D4 pass 1 per-task means (requests, fresh+cache_read prompt tokens, output tokens) ==")
    for d in ("a1", "ps", "ca", "k0"):
        c = by.get(("d4", "glm_scads", d, "1"))
        if c:
            n = len(c)
            req = sum(float(r["requests_ok"]) for r in c.values()) / n
            pr = sum(float(r["fresh_input"]) + float(r["cache_read"]) + float(r["cache_write"]) for r in c.values()) / n
            out = sum(float(r["output"]) for r in c.values()) / n
            print(f"  {d}: requests {req:.1f}; prompt tokens {pr:.0f}; output tokens {out:.0f}")
    print("\n== arm against A1 pass 1, per cell ==")
    print("study | model | arm | n | mean ln ratio | SD | corr(ln bills) | SD after baseline adjustment (A1 pass 2) | adj/raw variance | scenario ICC | design effect | success arm / A1 | discordant share")
    out_rows = []
    for (st, md, d, p), c in sorted(by.items()):
        if d == "a1" or p != "1":
            continue
        a1 = by.get((st, md, "a1", "1"))
        a2 = by.get((st, md, "a1", "2"))
        if not a1 or not a2:
            continue
        tasks = [t for t in c if t in a1 and t in a2 and bill(c[t]) > 0 and bill(a1[t]) > 0 and bill(a2[t]) > 0]
        if len(tasks) < 20:
            continue
        la = [math.log(bill(c[t])) for t in tasks]
        l1 = [math.log(bill(a1[t])) for t in tasks]
        l2 = [math.log(bill(a2[t])) for t in tasks]
        lr = [a - b for a, b in zip(la, l1)]
        sd = statistics.stdev(lr)
        m2 = statistics.mean(l2)
        mlr = statistics.mean(lr)
        b = sum((x - m2) * (y - mlr) for x, y in zip(l2, lr)) / sum((x - m2) ** 2 for x in l2)
        res = [y - mlr - b * (x - m2) for x, y in zip(l2, lr)]
        sda = statistics.stdev(res)
        sc = collections.defaultdict(list)
        for t, v in zip(tasks, lr):
            sc[c[t]["scenario"]].append(v)
        groups = [g for g in sc.values() if len(g) >= 1]
        ic, n0 = icc(groups) if len(groups) > 2 else (float("nan"), float("nan"))
        de = 1 + (statistics.mean(len(g) for g in groups) - 1) * ic if ic == ic else float("nan")
        sa = [int(c[t]["passed"]) for t in tasks if c[t]["passed"] != "" and a1[t]["passed"] != ""]
        sb = [int(a1[t]["passed"]) for t in tasks if c[t]["passed"] != "" and a1[t]["passed"] != ""]
        if sa:
            disc = sum(1 for x, y in zip(sa, sb) if x != y) / len(sa)
            sr = f"{sum(sa) / len(sa):.2f} / {sum(sb) / len(sb):.2f}"
        else:
            disc, sr = float("nan"), "n/a"
        print(f"{st} | {md} | {d} | {len(tasks)} | {mlr:+.2f} | {sd:.2f} | {corr(la, l1):.2f} | {sda:.2f} | {sda ** 2 / sd ** 2:.2f} | {ic:.2f} | {de:.2f} | {sr} | {disc:.2f}")
        out_rows.append((st, md, d, len(tasks), sd, sda, de, disc))
    print("\n== tasks needed for a 95% half-width delta on the mean ln ratio of the bill: n = (1.96 SD / delta)^2 x design effect ==")
    print("(SD raw | SD adjusted for the A1 pass-2 baseline; the design effect inflates for scenario clustering; cells below are those with n >= 57)")
    sds = sorted(r[4] for r in out_rows)
    sdas = sorted(r[5] for r in out_rows)
    des = sorted(r[6] for r in out_rows if r[6] == r[6])
    q = lambda v, f: v[int(f * (len(v) - 1))]
    print(f"  SD raw: min {q(sds, 0):.2f}, median {q(sds, .5):.2f}, max {q(sds, 1):.2f}; SD adjusted: min {q(sdas, 0):.2f}, median {q(sdas, .5):.2f}, max {q(sdas, 1):.2f}; design effect: median {q(des, .5):.2f}, max {q(des, 1):.2f}")
    for delta in (0.05, 0.10, 0.20):
        for lab, sdv in (("raw median", q(sds, .5)), ("raw max", q(sds, 1)), ("adjusted median", q(sdas, .5)), ("adjusted max", q(sdas, 1))):
            n = (1.96 * sdv / delta) ** 2
            print(f"  delta {delta:.2f}, SD {lab} {sdv:.2f}: {n:.0f} tasks (x design effect {q(des, .5):.2f} = {n * q(des, .5):.0f})")
    print("\n== tasks needed for a risk-difference half-width h at discordant share d: n = 1.96^2 d / h^2 ==")
    ds = sorted(r[7] for r in out_rows if r[7] == r[7])
    print(f"  measured discordant shares across cells: min {q(ds, 0):.2f}, median {q(ds, .5):.2f}, max {q(ds, 1):.2f}")
    for h in (0.05, 0.10):
        print(f"  h {h:.2f}: " + "; ".join(f"d {d:.2f}: {1.96 ** 2 * d / h ** 2:.0f}" for d in (0.05, 0.09, 0.14, 0.18, 0.25, 0.33)))
    print("\n== break-even: the largest accuracy loss m that still leaves cost per success no worse, m <= s * g (g = relative bill saving, s = success rate of the baseline) ==")
    print("  g:    " + " ".join(f"{g:>6.3f}" for g in (0.01, 0.037, 0.05, 0.10, 0.20, 0.30, 0.40)))
    for s in (0.5, 0.7, 0.9):
        print(f"  s={s}: " + " ".join(f"{s * g:>6.3f}" for g in (0.01, 0.037, 0.05, 0.10, 0.20, 0.30, 0.40)))


if __name__ == "__main__":
    main(sys.argv[1])
