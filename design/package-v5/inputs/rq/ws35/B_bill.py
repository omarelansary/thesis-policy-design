import json,collections,statistics as st
r=json.load(open('/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/rq/ws35/runs.json'))
r=[x for x in r if x['set']=='runs-ws32']
names=['pred','start1','startR','new','newR','out']
def A(x): return 'on' if x['agent']=='v5 + programs' else 'off'
def kind(t): return 'first' if t.endswith('_1') else 'later'
def agg(rows,label):
    n=len(rows)
    if not n: return
    s=[sum(x['parts'][i] for x in rows)/n for i in range(6)]
    b=sum(x['bill'] for x in rows)/n
    print(f"{label:28s} n={n:3d} solved={sum(x['solved'] for x in rows):3d} bill={b:6.1f} "+' '.join(f"{a}={v:5.1f}" for a,v in zip(names,s))+
      f" req={sum(x['requests'] for x in rows)/n:5.1f} srch={sum(x['counts']['searches'] for x in rows)/n:4.2f} calls={sum(x['counts']['calls'] for x in rows)/n:5.1f} outtok={sum(x['output tokens'] for x in rows)/n:6.0f} think={sum(x['of these thinking'] for x in rows)/n:6.0f} err={sum(x['counts']['errors'] for x in rows)/n:4.2f}")
for m in ['ds','gl','gp']:
    for a in ['on','off']:
        rows=[x for x in r if x['model']==m and A(x)==a]
        agg(rows,f"{m} {a} all")
        agg([x for x in rows if kind(x['task'])=='first'],f"{m} {a} first")
        agg([x for x in rows if kind(x['task'])=='later'],f"{m} {a} later")
    print()
# top bills
for m in ['ds','gl','gp']:
    for a in ['on','off']:
        rows=sorted([x for x in r if x['model']==m and A(x)==a],key=lambda x:-x['bill'])[:4]
        print(m,a,[(x['task'],x['bill'],x['solved'],x['requests']) for x in rows])
