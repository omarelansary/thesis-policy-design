import sys, json; sys.path.insert(0,'/tmp/claude-1000/s/323883559803/scratchpad/estimand'); sys.dont_write_bytecode=True
R = json.load(open('/tmp/claude-1000/s/323883559803/scratchpad/estimand/results.json'))
f=lambda x:f'{x:.2f}'
sel = ['A0/ds/H-vs-A1 (re-roll', 'A0/ds/H-vs-A1 (first', 'A0/ds/H-vs-CA','d4/glm_scads/ps','deepseek/ds_scads/ps','main_groupb/glm/ca','main_groupb/glm/h','d5/ds_scads/ps','main_groupb/mm/ps']
for r in R:
    if not any(r['label'].startswith(s) for s in sel): continue
    print('==', r['label'], 'n', r['n'], 'capped tasks', r['ncap'])
    b=r['base']
    for k in ('A','MR','MdR','GM'):
        lt=r['loo_task'][k]; ls=r['loo_scen'][k]
        print(f"  {k} {f(b[k])}  LOO-task {f(lt['min'][0])}..{f(lt['max'][0])}  LOO-scen {f(ls['min'][0])}..{f(ls['max'][0])}")
    print('  top-k share of bill: arm', {k:round(v,2) for k,v in r['topk_x'].items()}, ' A1', {k:round(v,2) for k,v in r['topk_y'].items()})
    ex=r['excl_capped']; ec=r['excl_ci']
    if ex: print('  without capped: ', {k:f(ex[k]) for k in ('A','MR','MdR','GM')}, 'A CI', f(ec['A'][0]), f(ec['A'][1]), '| capped-only A', f(r['capped_only']['A']) if r['capped_only'] else None)
