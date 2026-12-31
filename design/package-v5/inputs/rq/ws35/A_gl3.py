import sys,statistics as st,json
sys.path.insert(0,'/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/rq/ws35')
from A_gl1 import load
for model in ['gl','ds','gp']:
  for agent,S in [('ODFuse','runs-ws31'),('code-only','runs-ws24')]:
    res=load(model,agent,S)
    g=[ (cs[2]['prompt']-cs[0]['prompt']) for cs in res.values() if len(cs)>=3]
    last=[ (cs[-1]['prompt']-cs[0]['prompt']) for cs in res.values()]
    th=[sum(c.get('reasoning_tokens') or 0 for c in cs) for cs in res.values()]
    comp=[sum(c.get('completion') or 0 for c in cs) for cs in res.values()]
    print(model,agent,S,len(res),'prompt growth first two steps',round(st.mean(g)),'whole run',round(st.mean(last)),'think',round(st.mean(th)),'completion',round(st.mean(comp)),'steps',round(st.mean(len(cs) for cs in res.values()),1))
# paired per task GLM ws31 ODF vs ws24 code-only
o=load('gl','ODFuse','runs-ws31');c=load('gl','code-only','runs-ws24')
ts=sorted(set(o)&set(c));print(len(ts))
r=[ (sum(x.get('reasoning_tokens') or 0 for x in o[t]), sum(x.get('reasoning_tokens') or 0 for x in c[t])) for t in ts]
print('tasks where ODF thinks more',sum(1 for a,b in r if a>b),'of',len(r),'ratios median',st.median(a/b for a,b in r),'min ratio',min(a/b for a,b in r),'max',max(a/b for a,b in r))
print('ODF think < codeonly think:',[t for t,(a,b) in zip(ts,r) if a<=b])
# GLM ODF ws33: tasks below code-only median
o3=load('gl','ODFuse','runs-ws33')
th=[sum(x.get('reasoning_tokens') or 0 for x in v) for v in o3.values()]
print('ws33 ODF tasks under 1782 thinking:',sum(1 for x in th if x<1782),'of',len(th), 'under 3000',sum(1 for x in th if x<3000))
