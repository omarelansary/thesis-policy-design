import json,statistics as st
d=json.load(open('runs.json'))
def g(m,a,S): return {r['task']:r for r in d if r['set']==S and r['model']==m and r['agent']==a}
for S in ['runs-ws33']:
  O=g('ds','ODFuse',S);V=g('ds','version 6',S)
  ts=sorted(O)
  diff=sorted(((O[t]['bill']-V[t]['bill']),t) for t in ts)
  tot=sum(x for x,_ in diff)
  print('total',round(tot,1))
  tr=[ (x,t) for x,t in diff if abs(x)>=40]
  print('abs>=40:',[(round(x),t) for x,t in tr],'sum',round(sum(x for x,_ in tr),1),'rest sum',round(tot-sum(x for x,_ in tr),1),'rest mean',round((tot-sum(x for x,_ in tr))/(108-len(tr)),2))
  # winsorised
  import random
  # per-task sign by kind
  kinds=sorted(set(t.rsplit('_',1)[0] for t in ts))
  for k in kinds:
    xs=[(O[k+'_'+i]['bill']-V[k+'_'+i]['bill']) for i in '123']
    print(k,[round(x,1) for x in xs],'O',[round(O[k+'_'+i]['bill']) for i in '123'],'V',[round(V[k+'_'+i]['bill']) for i in '123'])
  # components for V: prediction + startrep vs O
  print('V events', st.mean(V[t]['counts']['predictions'] for t in ts), st.mean(V[t]['counts']['searches'] for t in ts), st.mean(V[t]['counts']['calls'] for t in ts), st.mean(V[t]['counts']['asked by name'] for t in ts))
  print('O events', st.mean(O[t]['counts']['calls'] for t in ts), st.mean(O[t]['counts']['searches'] for t in ts))
  print('ended',{a:__import__('collections').Counter(r['ended'] for r in (O if a=='O' else V).values()) for a in 'OV'})
