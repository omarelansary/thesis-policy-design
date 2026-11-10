import sys; sys.path.insert(0,"/home/omar/.claude/jobs/54b71024/tmp/r1-stats")
from lib import *
B='/home/omar/Documents/thesis-policy-design/exchange/prior-work/v5-probes/results/R3-B/'
P2='/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/p2/local/runs/'
def firsts(f,pf,pc):
    seen={};tot=0;add=0;n=0;cold=0;share=[]
    for l in open(f):
        r=json.loads(l)
        if r.get('status')!='ok': continue
        tot+=r['cost']
        if r['task'] not in seen and not r.get('predictor_call'):
            seen[r['task']]=1; n+=1; add+=r['cached']*(pf-pc)/1e6; share.append(r['cached']/r['prompt']); cold+= (r['cached']/r['prompt']<.5)
    return tot,add,n,cold,st.mean(share)
for lab,f in [('MiniMax B1 all (repeat run)','b1r-repeat'),('MiniMax B2 subset (repeat run)','b2r-repeat')]:
    t,a,n,c,s=firsts(B+f'r3-b-{f}-calls.jsonl' if False else B+('r3-b-b1r-repeat-calls.jsonl' if 'B1' in lab else 'r3-b-b2r-repeat-calls.jsonl'),.24,.048)
    print(lab,f'bill {t:.3f}; cold-start (all first calls uncached) adds {a:.3f} = +{100*a/t:.1f}%; first-call cached share mean {s:.2f}; tasks with first call <50% cached {c}/{n}')
for tag in ['p2b-or-glm-5.3-all-r1','p2b-or-glm-5.3-all-r2','p2b-or-glm-5.3-instr-r1','p2b-or-glm-5.3-instr-r2']:
    t,a,n,c,s=firsts(P2+tag+'/trace/calls.jsonl',.70,.13)
    print(tag,f'bill {t:.3f} +{100*a/t:.1f}% cold; first-call cached share {s:.2f}; cold tasks {c}/{n}')
