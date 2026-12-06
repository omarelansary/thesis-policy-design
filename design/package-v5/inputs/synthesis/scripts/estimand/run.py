import sys, json; sys.path.insert(0,'/tmp/claude-1000/s/323883559803/scratchpad/estimand'); sys.dont_write_bytecode=True
from cells import *
cells = a0_cells() + csv_cells()
R = []
for c in cells:
    ts = c['tasks']; base = stats(c, ts)
    ci, dis, _ = boot(c, 2000, 0)
    b1, lt = loo(c, 'task'); b2, ls = loo(c, 'scen')
    nc = [t for t in ts if not c['cap'][t]]; co = [t for t in ts if c['cap'][t]]
    ex = stats(c, nc) if len(nc) > 3 else None
    only = stats(c, co) if len(co) > 3 else None
    exci = boot(c, 2000, 0, nc)[0] if len(nc) > 3 else None
    pt_dis = len({base[k] > 1 for k in FIVE}) > 1; pt_dis4 = len({base[k] > 1 for k in FOUR}) > 1
    R.append(dict(label=c['label'], n=len(ts), nclusters=len({c['scen'][t] for t in ts}), base=base, ci=ci, boot_disagree=dis[0], boot_disagree4=dis[1], point_disagree=pt_dis, point_disagree4=pt_dis4,
                  loo_task=lt, loo_scen=ls, topk_x=topk(c, 'num'), topk_y=topk(c, 'den'), ncap=len(co), excl_capped=ex, excl_ci=exci, capped_only=only,
                  # largest single task share of each bill, and which task
                  ))
json.dump(R, open(SCR + 'results.json', 'w'), indent=1, default=lambda o: list(o))
f = lambda x: f'{x:.2f}'
print('cell | n/cl | A [CI] | MR [CI] | MdR [CI] | GM [CI] | RM [CI] | RP | disagree(point/boot)')
for r in R:
    b, ci = r['base'], r['ci']
    s = lambda k: f"{f(b[k])} [{f(ci[k][0])},{f(ci[k][1])}]"
    print(f"{r['label']} | {r['n']}/{r['nclusters']} | A {s('A')} | MR {s('MR')} | MdR {s('MdR')} | GM {s('GM')} | RM {s('RM')} | RP {f(b['RP'])} | {int(r['point_disagree'])}/{r['boot_disagree']:.2f}/{r['boot_disagree4']:.2f} 4stat:{int(r['point_disagree4'])}")
