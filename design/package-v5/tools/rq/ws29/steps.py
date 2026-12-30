import glob,json,re,os,collections
L='/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/pilot/local/'
n=lambda o: len(json.dumps(o,ensure_ascii=False)) if o else 0
def kind(nm):
    if nm in('tools__call',): return nm
    if re.search(r'(program|code|execute|run_)',nm): return 'PROGRAM '+nm
    if 'search' in nm and nm.startswith('tools'): return 'SEARCH'
    if nm.endswith('__login') or 'show_account_passwords' in nm: return 'login/passwords'
    if nm.startswith('supervisor') : return nm
    if re.search(r'__(show|search|get|list|download)',nm): return 'direct read'
    return 'direct write/other'
for m in('ds','gl','gp'):
  for root,a in(('runs-ws24','m6_tool'),('runs-ws24','m5_rabk'),('runs-ws28','a1_execsearch')):
    K=collections.defaultdict(lambda:[0,0,0]); steps=0; N=0; par=collections.Counter(); big=collections.Counter()
    for d in glob.glob(L+f'{root}/sc{m}-*-{a}-*'):
      if not os.path.exists(d+'/evaluation.json'): continue
      for f in glob.glob(d+'/experiments/outputs/*/tasks/*/logs/lm_calls.jsonl'):
        q=[json.loads(l) for l in open(f)]; q=[r for r in q if r.get('output') and r['input'].get('tools')]
        if not q: continue
        N+=1; ms=q[-1]['input']['messages']; s0=len(q[0]['input']['messages']); steps+=len(q); nm={}
        for x in ms[s0:]:
          if x['role']=='assistant':
            tc=x.get('tool_calls') or []; par[min(len(tc),4)]+=1
            ks={kind(c['function']['name']) for c in tc}
            for c in tc: nm[c['id']]=kind(c['function']['name']); K[nm[c['id']]][0]+=1; K[nm[c['id']]][1]+=n(c)
          elif x['role']=='tool': k=nm.get(x.get('tool_call_id'),'?'); K[k][2]+=n(x['content'])
    print(f'\n{m} {a} tasks {N} steps/task {steps/max(1,N):.1f}  calls per answer {dict(par)}')
    for k,v in sorted(K.items(),key=lambda z:-z[1][2])[:9]: print(f'   {k:34} calls/task {v[0]/N:6.2f}  written chars {v[1]/N:7.0f}  result chars {v[2]/N:8.0f}')
