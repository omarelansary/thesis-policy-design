# Read-only extraction of per-task partial credit (counts only: num_tests, #passed tests, #failed tests, difficulty)
# from DEV-split evaluation.json files already in the workspace (git-ignored local/ folders). No task text, no test names. D5 (held-out) NOT read.
import glob, json, os, csv, sys
R='/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/pilot/local'
OR=R+'/runs'; SC=R+'/runs-scads'
specs=[]  # (study, model, design, pass, root, pattern)
for m in ('mm','glm'):
    for arm,pat,passes in (('a1','m{p}-{m}-a1-c*',(1,2)),('ps','m{p}-{m}-ps-c*',(1,2)),('ca','m{p}-{m}-ca-c*',(1,2)),('k0','m{p}-{m}-k0-c*',(1,)),('h','g{p}-{m}-h-c*',(1,2)),('ks60','g{p}-{m}-ks60-c*',(1,)),('ks120','g{p}-{m}-ks120-c*',(1,)),('m','g{p}-{m}-m-c*',(1,))):
        for p in passes: specs.append(('main_groupb',m,arm,p,OR,pat.format(p=p,m=m)))
for arm in ('a1','ps','ca'):
    specs.append(('d4','glm_scads',arm,1,SC,f'd4-glm-{arm}-c*')); specs.append(('d4','glm_scads',arm,2,SC,f'd4p2-glm-{arm}-c*'))
specs.append(('d4','glm_scads','k0',1,SC,'d4k0-glm-k0-c*'))
for arm in ('a1','ps','ca','k0'):
    for p in (1,2):
        if arm=='k0' and p==2: continue
        specs.append(('deepseek','ds_scads',arm,p,SC,f'd{p}-ds-{arm}-c*'))
for p in (1,2): specs.append(('a0','ds_scads','h',p,SC,f'h{p}-ds-h-c*'))
specs.append(('a0','ds_scads','ctl',1,SC,'hc-ds-a1-ctl'))
out=csv.writer(open('/tmp/claude-1000/s/323883559803/scratchpad/power/partial.csv','w',newline=''))
out.writerow('study model design pass task success num_tests n_pass n_fail difficulty'.split())
cnt={}
for st,mo,arm,p,root,pat in specs:
    per={}
    for d in sorted(glob.glob(f'{root}/{pat}')):
        try:
            s=json.load(open(d+'/stats.json'))['tasks']; ev=json.load(open(d+'/evaluation.json'))['individual']
        except Exception: continue
        for t,r in s.items():
            if r.get('exception') in (None,'TaskCap') and t in ev:
                per[t]=ev[t]
    for t,e in per.items():
        out.writerow([st,mo,arm,p,t,int(bool(e.get('success'))),e.get('num_tests'),len(e.get('passes',[])),len(e.get('failures',[])),e.get('difficulty')])
    cnt[(st,mo,arm,p)]=(len(per),sum(bool(e.get('success')) for e in per.values()))
for k,v in cnt.items(): print(k,v)
