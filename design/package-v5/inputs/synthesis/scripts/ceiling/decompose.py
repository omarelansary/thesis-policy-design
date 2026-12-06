"""Does a ceiling on direct token savings bound the bill effects that matter? (lead, 2026-12-06; INT-T-116; stdlib only)
Reads the committed per-task AppWorld vectors (inputs/d6/aw-vectors/aw-per-task-vectors.csv; no model request).
For every study, model and arm X against that study's A1 (same tasks, per-task mean over the passes each side has):
  A = ratio of totals of the bill (reference units of the studies; failures, capped tasks and retries included, nothing trimmed)
  A = (request ratio) x (bill per request ratio): the first factor is behavioural (searches, retries, loops, recovery turns),
      the second mixes prompt composition (definitions and history), cache behaviour and output.
  accuracy: success rate, difference, and bill per success (A divided by the success ratio): where accuracy moves the cost.
  repeat variation: the same design, pass 2 against pass 1, ratio of totals: the bill moves this much with nothing changed.
Run: python3 -I decompose.py > decompose.stdout.txt
"""
import csv, math, collections, statistics as st
CSV = '/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/d6/aw-vectors/aw-per-task-vectors.csv'
PR = {'mm': (0.24, 0.048, 0.96), 'glm': (0.70, 0.13, 2.20), 'glm_scads': (0.70, 0.13, 2.20), 'ds_scads': (0.2, 0.02, 0.6)}  # fresh and cache write, cache read, output; as lib.py of the estimand scripts
CAP = ('step_cap', 'task_cap', 'refused_400')
def bill(r, m):
    i, c, o = PR[m]
    return (int(r['fresh_input']) * i + int(r['cache_write']) * i + int(r['cache_read']) * c + int(r['output']) * o) / 1e6
D = collections.defaultdict(dict)
for r in csv.DictReader(open(CSV)):
    D[(r['study'], r['model'], r['design'], int(r['pass']))][r['task']] = dict(
        bill=bill(r, r['model']), req=int(r['requests_ok']), prompt=int(r['fresh_input']) + int(r['cache_write']) + int(r['cache_read']),
        out=int(r['output']), rea=int(r['reasoning'] or 0), srch=int(r['searches'] or 0),
        ok=(None if r['passed'] == '' else int(r['passed'])), cap=r['terminated'] in CAP)
def passes(study, model, design):
    return [D[k] for k in sorted(D) if k[:3] == (study, model, design)]
def tot(L, ts, f):  # sum over tasks of the per-task mean over passes
    return sum(sum(d[t][f] for d in L) / len(L) for t in ts)
rows = []
for (study, model, design) in sorted({k[:3] for k in D}):
    if design == 'a1': continue
    X, Y = passes(study, model, design), passes(study, model, 'a1')
    ts = sorted(set.intersection(*[set(d) for d in X + Y]))
    if len(ts) < 20: continue
    bX, bY = tot(X, ts, 'bill'), tot(Y, ts, 'bill'); rX, rY = tot(X, ts, 'req'), tot(Y, ts, 'req')
    A = bX / bY; RR = rX / rY; CR = (bX / rX) / (bY / rY)
    pX, pY = tot(X, ts, 'prompt') / rX, tot(Y, ts, 'prompt') / rY
    oX, oY = tot(X, ts, 'out') / rX, tot(Y, ts, 'out') / rY
    sX, sY = tot(X, ts, 'srch') / len(ts), tot(Y, ts, 'srch') / len(ts)
    have = all(d[t]['ok'] is not None for d in X + Y for t in ts)
    if have:
        aX, aY = tot(X, ts, 'ok') / len(ts), tot(Y, ts, 'ok') / len(ts)
        SR = aX / aY if aY else float('nan'); CPS = A / SR if SR else float('nan')
    else:
        aX = aY = SR = CPS = float('nan')
    capX = sum(sum(d[t]['bill'] for d in X) / len(X) for t in ts if any(d[t]['cap'] for d in X)) / bX
    capY = sum(sum(d[t]['bill'] for d in Y) / len(Y) for t in ts if any(d[t]['cap'] for d in Y)) / bY
    # repeat variation of the same design: pass 2 against pass 1 (ratio of totals), where two passes exist
    rep = float('nan')
    if len(X) >= 2:
        t2 = sorted(set(X[0]) & set(X[1])); rep = sum(X[1][t]['bill'] for t in t2) / sum(X[0][t]['bill'] for t in t2)
    rows.append(dict(study=study, model=model, arm=design, n=len(ts), A=A, RR=RR, CR=CR, pr=pX / pY, outr=oX / oY, sX=sX, sY=sY, aX=aX, aY=aY, d=aX - aY, CPS=CPS, capX=capX, capY=capY, rep=rep))
print('study model arm n | A | requests ratio x bill-per-request ratio | prompt tok/req ratio, output/req ratio | searches/task X vs A1 | success X, A1 (diff) | bill per success ratio | capped share of bill X, A1 | same-design pass2/pass1')
for r in rows:
    f = lambda x, p=2: ('  n/a' if x != x else f'{x:.{p}f}')
    print(f"{r['study']:10s} {r['model']:9s} {r['arm']:6s} {r['n']:3d} | A {r['A']:.2f} | R {r['RR']:.2f} x c {r['CR']:.2f} | P {r['pr']:.2f} O {r['outr']:.2f} | S {r['sX']:.1f} v {r['sY']:.1f} | acc {f(r['aX'])} {f(r['aY'])} ({'  n/a' if r['d']!=r['d'] else format(r['d'],'+.2f')}) | CPS {f(r['CPS'])} | cap {r['capX']:.2f} {r['capY']:.2f} | rep {f(r['rep'])}")
# the arms against which a ceiling question is live: everything except K0 (all tools, whose direct term is the point)
live = [r for r in rows if r['arm'] != 'k0']
lnA = [abs(math.log(r['A'])) for r in live]; lnR = [abs(math.log(r['RR'])) for r in live]; lnC = [abs(math.log(r['CR'])) for r in live]
rep = [abs(math.log(r['rep'])) for r in rows if r['rep'] == r['rep']]
print('\nSUMMARY over', len(live), 'arm-against-A1 cells (not K0); medians of absolute natural-log ratios')
print(f"|ln A| {st.median(lnA):.3f} (range {min(lnA):.3f} to {max(lnA):.3f}); |ln request ratio| {st.median(lnR):.3f} ({min(lnR):.3f} to {max(lnR):.3f}); |ln bill-per-request ratio| {st.median(lnC):.3f} ({min(lnC):.3f} to {max(lnC):.3f})")
print(f"same design, pass 2 against pass 1 ({len(rep)} cells): |ln| median {st.median(rep):.3f} (range {min(rep):.3f} to {max(rep):.3f})")
big = sum(1 for a in lnR if a > 0.037); print(f"cells whose request ratio differs from 1 by more than the pooled definitions ceiling 3.7%: {big} of {len(lnR)}")
big2 = sum(1 for a in lnR if a > 0.10); print(f"cells whose request ratio differs from 1 by more than 10%: {big2} of {len(lnR)}")
opp = [r for r in live if r['CPS'] == r['CPS'] and (r['A'] - 1) * (r['CPS'] - 1) < 0]
print(f"cells where bill per success lies on the other side of 1 from the bill ratio A: {len(opp)} of {sum(1 for r in live if r['CPS']==r['CPS'])}")
for r in opp: print('   ', r['study'], r['model'], r['arm'], f"A {r['A']:.2f} CPS {r['CPS']:.2f} acc diff {r['d']:+.2f}")
