"""Discovery overhead in request-bills, from the stored AppWorld A1 sessions (lead, 2026-12-06; stdlib only; no model request; answers D6's ask R4-A1).
A1 = fixed surface plus a search meta-tool: every search is a model request that re-reads the history, plus the search output. Per task i: bill_i (reference prices), requests_i, searches_i.
k_bill  = slope of bill on searches / mean bill per request       (the whole marginal cost of one more search, in units of one average request of that arm)
k_req   = slope of requests on searches                            (extra requests per search)
Both by OLS within A1 (passes pooled, task-level), scenario-cluster bootstrap 95%. CAVEAT: a within-arm slope is confounded by task difficulty (harder tasks search more and also run longer): it is an UPPER-ish association, not a causal overhead.
Second estimate, net of the baseline: (mean A1 bill - mean KS-60 bill) / (mean searches * mean KS-60 request bill), a between-arm contrast that assumes the KS arm (oracle-complete catalogue of 60) is the no-search counterpart; confounded by KS's own exploration."""
import csv, collections, random
ROOT = '/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/'
PRICE = {'mm': (0.24, 0.048, 0.96), 'glm': (0.70, 0.13, 2.20)}
rows = collections.defaultdict(list)
for r in csv.DictReader(open(ROOT + 'd6/aw-vectors/aw-per-task-vectors.csv')):
    if r['study'] != 'main_groupb' or r['id_kind'] != 'plain' or r['passed'] == '' or r['model'] not in PRICE: continue
    p = PRICE[r['model']]
    b = ((int(r['fresh_input'] or 0) + int(r['cache_write'] or 0)) * p[0] + int(r['cache_read'] or 0) * p[1] + int(r['output'] or 0) * p[2]) / 1e6
    rows[(r['model'], r['design'])].append((r['scenario'], r['task'], int(r['pass']), b, int(r['requests_ok']), int(r['searches'] or 0)))
def slope(xs, ys):
    mx, my = sum(xs) / len(xs), sum(ys) / len(ys); sxx = sum((x - mx) ** 2 for x in xs)
    return sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sxx if sxx else float('nan')
rng = random.Random(5)
def est(rs):
    D = [r[5] for r in rs]; B = [r[3] for r in rs]; Rq = [r[4] for r in rs]
    bbar = sum(B) / sum(Rq)
    return slope(D, B) / bbar, slope(D, Rq), sum(D) / len(D), bbar
def ci(rs, f, n=1000):
    cl = collections.defaultdict(list)
    for r in rs: cl[r[0]].append(r)
    keys = sorted(cl); out = []
    for _ in range(n):
        sel = [x for k in (rng.choice(keys) for _ in keys) for x in cl[k]]
        try: out.append(f(sel))
        except Exception: pass
    out.sort(); return out[int(.025 * len(out))], out[int(.975 * len(out))]
for mo in ('mm', 'glm'):
    a1 = rows[(mo, 'a1')]
    kb, kr, dm, bb = est(a1)
    lo_b, hi_b = ci(a1, lambda s: est(s)[0]); lo_r, hi_r = ci(a1, lambda s: est(s)[1])
    print(f"{mo} A1 ({len(a1)} task-passes): searches/task {dm:.2f}; mean request bill {bb*1e4:.2f}e-4; within-arm k_bill = {kb:.2f} request-bills per search (95% {lo_b:.2f} to {hi_b:.2f}); extra requests per search {kr:.2f} ({lo_r:.2f} to {hi_r:.2f})")
    ks = rows[(mo, 'ks60')]; ta = {(r[1]): r for r in a1}
    common = sorted({r[1] for r in ks} & {r[1] for r in a1})
    ab = [sum(r[3] for r in a1 if r[1] == t) / sum(1 for r in a1 if r[1] == t) for t in common]; kb_ = [next(r[3] for r in ks if r[1] == t) for t in common]
    D = [sum(r[5] for r in a1 if r[1] == t) / sum(1 for r in a1 if r[1] == t) for t in common]
    kreq = sum(r[4] for r in ks if r[1] in common) / len(common); kbill = sum(kb_) / len(kb_)
    net = (sum(ab) - sum(kb_)) / len(common) / (sum(D) / len(D) * (kbill / kreq))
    print(f"   between-arm (A1 minus KS-60, {len(common)} tasks): net extra bill per search = {net:.2f} request-bills of the KS arm (A1 bill {sum(ab)/len(ab)*1e4:.0f}e-4, KS-60 bill {kbill*1e4:.0f}e-4; KS arm is not a no-search counterpart exactly)")
