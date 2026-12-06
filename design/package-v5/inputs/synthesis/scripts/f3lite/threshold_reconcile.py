"""F3-lite threshold reconciliation on existing data (lead, 2026-12-06; stdlib only; no model request).
Question: P5 (GLM-5.3 on ScaDS, client deferral, stub tools, 3-turn sessions) puts the break-even between expose-all(N) and deferral at 10 to 30 tools;
the pilot extension (AppWorld, 15 tasks, oracle-complete catalogues KS-N against A1) interpolates 63 (GLM) and 74 (MiniMax). Are these two measurements of ONE break-even
under one equation with different parameters, or a real contradiction?
Common form (both are linear in N for an expose-all arm of N tools): Bill_expose(N) = a + b*N; Bill_defer = c. Break-even N* = (c - a)/b = E/b,
  b = bill per exposed tool per session (about d * (w + (R_e - 1) * r) at cache read price r, d tokens per definition, R_e requests per session),
  E = what deferral costs beyond the expose-all arm's non-tool bill: core prefix, searches (extra requests re-reading history, search output, appended definitions).
Units: fresh-input-token equivalents using each route's own price ratios (GLM: r = 0.13/0.70 = 0.186, o = 3.14; MiniMax: r = 0.2, o = 4; AppWorld cache write is billed as fresh).
Part 1: P5 sessions (inputs/p5/scads-glm53-analysis.json).  Part 2: AppWorld group B vectors, arms a1 (passes 1,2), ks60, ks120, k0 (pass 1), per model, tasks complete in all arms.
Part 3: the same E/b decomposition for AppWorld from measured requests and searches; D-01 (calc/regime_bill.py) with AppWorld-measured D and T for comparison."""
import json, csv, collections, random, math
ROOT = '/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/'
def mean(x): x = list(x); return sum(x) / len(x)
def ols(xs, ys):
    mx, my = mean(xs), mean(ys); sxx = sum((x - mx) ** 2 for x in xs); b = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sxx
    return my - b * mx, b
# ---------- Part 1: P5
d = json.load(open(ROOT + 'p5/scads-glm53-analysis.json')); pr = d['price']; r, o = pr['r'], pr['o']
def bill(s): return (s['prompt'] - s['cached']) + r * s['cached'] + o * s['completion']
S = collections.defaultdict(list)
for s in d['sessions']: S[(s['arm'], s['start'])].append(s)
print('PART 1  P5 (GLM-5.3 on ScaDS, client deferral, stub tools d ~ 230 tokens, 3 user turns)')
defer = {st: mean(bill(s) for s in S[('deferral', st)]) for st in ('cold', 'warm')}
for st in ('cold', 'warm'):
    pts = sorted({s['n'] for s in S[('expose_all', st)]} if ('expose_all', st) in S else {s['n'] for s in S[('baseline', st)]}) if False else None
arms = sorted({a for a, _ in S})
print('arms in file:', arms)
ea = [a for a in arms if a != 'deferral'][0]
for st in ('cold', 'warm'):
    by = collections.defaultdict(list)
    for s in S[(ea, st)]: by[s['n']].append(bill(s))
    ns = sorted(by); ys = [mean(by[n]) for n in ns]
    a, b = ols(ns, ys); c = defer[st]
    Rs = mean(s['requests'] for s in S[(ea, st)]); Rd = mean(s['requests'] for s in S[('deferral', st)]); D = mean(s['searches'] for s in S[('deferral', st)])
    print(f"  {st}: expose-all bill by n {[(n, round(y)) for n, y in zip(ns, ys)]}; fit a={a:.0f} b={b:.1f} per tool; deferral c={c:.0f}; N*=(c-a)/b={(c-a)/b:.1f}; E=c-a={c-a:.0f} ({(c-a)/b:.1f} tool-equivalents); requests expose {Rs:.1f}, defer {Rd:.1f}; searches per session {D:.1f}")
# ---------- Part 2: AppWorld
PRICE = {'mm': (0.24, 0.048, 0.96), 'glm': (0.70, 0.13, 2.20)}   # fresh+write, read, output per Mtok (decompose.py reference units)
rows = collections.defaultdict(dict)
for rr in csv.DictReader(open(ROOT + 'd6/aw-vectors/aw-per-task-vectors.csv')):
    if rr['study'] != 'main_groupb' or rr['id_kind'] != 'plain' or rr['passed'] == '': continue
    p = PRICE.get(rr['model'])
    if not p: continue
    bl = (int(rr['fresh_input']) + int(rr['cache_write'])) * p[0] + int(rr['cache_read']) * p[1] + int(rr['output']) * p[2]
    rows[(rr['model'], rr['design'], int(rr['pass']))][rr['task']] = (bl / 1e6, int(rr['requests_ok']), int(rr['searches'] or 0), int(rr['passed']), (int(rr['fresh_input']) + int(rr['cache_write']) + int(rr['cache_read'])) / max(1, int(rr['requests_ok'])))
NS = {'ks60': 60, 'ks120': 120, 'k0': 469}
print('\nPART 2  AppWorld group B (57 dev tasks; reference prices; tasks complete in all four arms): KS-N bill over A1 bill (ratio of totals), scenario bootstrap')
print('  (a straight line through N = 60, 120, 469 is NOT used: the slopes differ by 2 to 4.5 times between segments because the arms differ in behaviour, so a crossing by OLS would be an extrapolation outside the data)')
rng = random.Random(1)
for mo in ('mm', 'glm'):
    a1 = {t: (rows[(mo, 'a1', 1)][t][0] + rows[(mo, 'a1', 2)][t][0]) / 2 for t in rows[(mo, 'a1', 1)] if t in rows[(mo, 'a1', 2)]}
    arm = {k: rows[(mo, k, 1)] for k in NS}
    ts = sorted(set(a1) & set.intersection(*[set(v) for v in arm.values()]))
    cl = collections.defaultdict(list)
    for t in ts: cl[t.split('_')[0]].append(t)
    def ratios(sel): return [sum(arm[k][t][0] for t in sel) / sum(a1[t] for t in sel) for k in NS]
    pt = ratios(ts); keys = sorted(cl); bs = [[], [], []]
    for _ in range(2000):
        sel = [t for k in (rng.choice(keys) for _ in keys) for t in cl[k]]
        for i_, v in enumerate(ratios(sel)): bs[i_].append(v)
    txt = []
    for i_, k in enumerate(NS):
        v = sorted(bs[i_]); txt.append(f"{k} (N={NS[k]}) {pt[i_]:.2f} ({v[50]:.2f} to {v[1949]:.2f})")
    R = {k: mean(arm[k][t][1] for t in ts) for k in NS}; Ra = mean((rows[(mo, 'a1', 1)][t][1] + rows[(mo, 'a1', 2)][t][1]) / 2 for t in ts)
    D = mean((rows[(mo, 'a1', 1)][t][2] + rows[(mo, 'a1', 2)][t][2]) / 2 for t in ts)
    pr0 = PRICE[mo]
    dtok = (mean(arm['k0'][t][4] for t in ts) - mean(arm['ks60'][t][4] for t in ts)) / (469 - 60)
    print(f"  {mo} ({len(ts)} tasks; {len({t.split('_')[0] for t in ts})} scenarios): bill ratio to A1: " + '; '.join(txt))
    print(f"      requests/task: a1 {Ra:.1f}, ks60 {R['ks60']:.1f}, ks120 {R['ks120']:.1f}, k0 {R['k0']:.1f}; searches/task in a1 {D:.2f}; tokens per extra declared tool per request {dtok:.0f}; success (pass 1) ks60 {mean(arm['ks60'][t][3] for t in ts):.2f}, ks120 {mean(arm['ks120'][t][3] for t in ts):.2f}, k0 {mean(arm['k0'][t][3] for t in ts):.2f}, a1 {mean((rows[(mo,'a1',1)][t][3]+rows[(mo,'a1',2)][t][3])/2 for t in ts):.2f}")
print('  Pilot extension (15 tasks, oracle-complete; EXTENSION-RESULTS.md, reported): KS-30/60/120/250 over A1: MiniMax 0.95, 0.89, 1.26, 1.85 (crossing 73.5 by log-linear interpolation); GLM 0.82, 0.96, 1.58 (crossing 62.6).')
# ---------- Part 3: D-01 with AppWorld parameters
W, O, H, Q, K, CORE, SEARCH = 1.0, None, 5000, 150, 3, 5, 300
print('\nPART 3  D-01 (calc/regime_bill.py structure) evaluated with each experiment\'s own measured D and T (tool block only; w=1 as AppWorld bills cache write as fresh)')
def dstar(dtok, T, rr, o_, disc, core_cached, core_tokens, H=5000, K=3, Q=150):
    def exp_(n): return n * dtok * (1 + (T - 1) * rr)
    def dfr(n):
        p = core_tokens
        reqs = T + disc
        prefix = p * (1 + (reqs - 1) * rr) if core_cached else p * reqs
        return prefix + disc * (H * rr + o_ * Q + K * dtok * (1 + (T / 2) * rr))
    return next((m for m in range(1, 5000) if dfr(m) < exp_(m)), None)
print('  Inputs below are the MEASURED values quoted in Part 2 (revised 2026-12-06 after review R7 F5: the first version hard-coded D = 2.9 and T = 9 and a core of 3,000 for both models).')
print('  H = 5,000 history tokens re-read per discovery, Q = 150 output tokens, K = 3 appended definitions are D-01 DEFAULTS with no empirical source; core size is NOT measured for AppWorld A1: three cases are shown (D-01 default 5 tools + search = 1,050; 1,500; 3,000).')
for lab, dtok, T, rr, oo, disc, cores in (('P5 (GLM, stubs): D=1, T=5, d=230', 230, 5, 0.186, 3.14, 1, (1439,)),
                                          ('AppWorld GLM: D=3.3, T=7.1 (expose arms), d=152', 152, 7.1, 0.186, 3.14, 3.32, (1050, 1500, 3000)),
                                          ('AppWorld MiniMax: D=4.25, T=11 (expose arms 10.5 to 11.5), d=156', 156, 11.0, 0.2, 4.0, 4.25, (1050, 1500, 3000))):
    print(f"  {lab}: " + "; ".join(f"core {c}: cached {dstar(dtok, T, rr, oo, disc, True, c)}, uncached {dstar(dtok, T, rr, oo, disc, False, c)}" for c in cores))
print('  Outside D-01: GLM A1 makes 12.5 requests per task against 7.1 under KS (5.4 extra for 3.3 discoveries): a behavioural (T3) term that D-01 does not contain. MiniMax: 11.7 against 10.5 to 11.5.')

print('\n  Sensitivity of D-01 N* (cached core) to discoveries D, requests T and core size, d = 150 (AppWorld) and 230 (P5), r = 0.186, o = 3.14:')
for dtok in (150, 230):
    for T in (5, 9, 12):
        print(f"   d={dtok} T={T:>2}: " + "  ".join(f"core {core}: " + ", ".join(f"D={D_}: {dstar(dtok, T, 0.186, 3.14, D_, True, core)}" for D_ in (1, 2, 3, 4.4, 6)) for core in (1500, 3000)))
