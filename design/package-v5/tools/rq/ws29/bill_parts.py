import glob,json,re,os,collections
L='/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/pilot/local/'
R=[('runs-ws24',a) for a in('m5_rabk','m6_tool','ca','ca_early')]+[('runs-ws28','a1_execsearch')]
D=collections.defaultdict(dict)
def chars(o): return len(json.dumps(o,ensure_ascii=False)) if o else 0
for root,arm in R:
  for d in glob.glob(L+root+'/sc*'):
    m,a=re.search(r"/sc(\w\w)-g\d-(\w+)-p1",d).groups()
    if a!=arm or not os.path.exists(d+'/stats.json') or not os.path.exists(d+'/evaluation.json'): continue
    S=json.load(open(d+'/stats.json'))['tasks']; E=json.load(open(d+'/evaluation.json'))['individual']
    T=collections.defaultdict(list)
    for l in open(d+'/trace/calls.jsonl'):
        r=json.loads(l)
        if r.get('status')=='ok': T[r['task']].append(r)
    for t,x in S.items():
        if x.get('exception')=='Stop' or t not in E: continue
        q=[(r.get('prompt')or 0,r.get('completion')or 0,r.get('n_tools')or 0) for r in T[t]]
        c=collections.Counter(); pred=0; main=[]
        for i,(p,o,n) in enumerate(q):
            if a!='ca' and a!='ca_early' and n==0: c['predictor']+=p+4*o; pred+=1
            else: main.append((p,o))
        for i,(p,o) in enumerate(main):
            if i==0: c['start text, first time']+=p; s=p
            else:
                pp,po=main[i-1]; e=min(p,pp); c['start text, repeated']+=.08*min(s,e); c['conversation, repeated']+=.08*max(0,e-s)
                new=p-e; mo=min(po,new); c['own output coming back']+=mo; c['tool results']+=new-mo
            c['output']+=4*o
        c['bill']=sum(c.values()); c['requests']=len(main); c['solved']=bool(E[t]['success']); c['start size']=main[0][0]
        D[m,a][t]=c
if __name__=='__main__':
  K=['solved','bill','predictor','start text, first time','start text, repeated','conversation, repeated','tool results','own output coming back','output','requests','start size']
  for m in('ds','gl','gp'):
    print('\n'+m); print(f"{'':26}"+''.join(f'{a:>15}' for _,a in R))
    for part in('all','1','later'):
      T=[t for t in D[m,'m6_tool'] if part=='all' or (t[-1]=='1')==(part=='1')]
      print('--',part,len(T),[len(D[m,a]) for _,a in R])
      for k in K if part=='all' else K[:2]+K[-2:]:
        print(f'{k:26}'+''.join(f"{sum(D[m,a][t][k] for t in T)/(1 if k=='solved' else len(T))/(1 if k in('solved','requests') else 1000):15.1f}" for _,a in R))
