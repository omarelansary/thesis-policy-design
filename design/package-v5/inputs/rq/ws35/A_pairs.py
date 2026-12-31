import json,sys,statistics as st,collections
d=json.load(open('/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/rq/ws35/runs.json'))
model=sys.argv[1]; S=sys.argv[2]
O={r['task']:r for r in d if r['set']==S and r['model']==model and r['agent']=='ODFuse'}
V={r['task']:r for r in d if r['set']==S and r['model']==model and r['agent']=='version 6'}
ts=sorted(set(O)&set(V))
print(len(ts))
diffs=sorted(((O[t]['bill']-V[t]['bill']),t) for t in ts)
tot=sum(x for x,_ in diffs); print('total diff',round(tot,1),'mean',round(tot/len(ts),2))
print('lowest',[(round(x,1),t) for x,t in diffs[:6]]);print('highest',[(round(x,1),t) for x,t in diffs[-8:]])
print('ODF cheaper in',sum(1 for x,_ in diffs if x<0),'dearer',sum(1 for x,_ in diffs if x>0))
# by kind index
for k in '123':
    xs=[O[t]['bill']-V[t]['bill'] for t in ts if t.endswith('_'+k)]
    print('idx',k,len(xs),'mean diff',round(st.mean(xs),2),'O',round(st.mean(O[t]['bill'] for t in ts if t.endswith('_'+k)),1),'V',round(st.mean(V[t]['bill'] for t in ts if t.endswith('_'+k)),1))
# top-k share
pos=sorted([x for x,_ in diffs],reverse=True)
print('median O',st.median(O[t]['bill'] for t in ts),'median V',st.median(V[t]['bill'] for t in ts))
# components
names=['pred','start1','startrep','new','newrep','out']
for nm,i in zip(names,range(6)):
    print(nm,'O',round(st.mean(O[t]['parts'][i] for t in ts),2),'V',round(st.mean(V[t]['parts'][i] for t in ts),2))
print('req O',st.mean(O[t]['requests'] for t in ts),'V',st.mean(V[t]['requests'] for t in ts))
print('think O',st.mean(O[t]['of these thinking'] for t in ts),'V',st.mean(V[t]['of these thinking'] for t in ts))
print('out O',st.mean(O[t]['output tokens'] for t in ts),'V',st.mean(V[t]['output tokens'] for t in ts))
so=sum(O[t]['solved'] for t in ts); sv=sum(V[t]['solved'] for t in ts)
print('solved',so,sv,'only O',[t for t in ts if O[t]['solved'] and not V[t]['solved']],'only V',[t for t in ts if V[t]['solved'] and not O[t]['solved']])
