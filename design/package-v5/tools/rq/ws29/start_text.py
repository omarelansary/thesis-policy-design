import glob,json,re,os,collections,sys
L='/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/pilot/local/'
n=lambda o: len(json.dumps(o,ensure_ascii=False)) if o else 0
for m in('ds','gl','gp'):
  C=collections.Counter(); N=0; tk=collections.Counter(); sh=None; npred=collections.Counter(); first=collections.Counter()
  for d in sorted(glob.glob(L+f'runs-ws24/sc{m}-*-m6_tool-*')):
    if not os.path.exists(d+'/evaluation.json'): continue
    for f in glob.glob(d+'/experiments/outputs/*/tasks/*/logs/lm_calls.jsonl'):
      t=f.split('/tasks/')[1].split('/')[0]; q=[json.loads(l) for l in open(f)]; q=[r for r in q if r.get('output')]
      if not q: continue
      N+=1; p=[r for r in q if not r['input'].get('tools')]; mn=[r for r in q if r['input'].get('tools')]
      npred[len(p),t[-1]=='1']+=1
      for r in p:
        u=r['output'].get('usage') or {}; C['pred in tok']+=u.get('prompt_tokens',0); C['pred out tok']+=u.get('completion_tokens',0)
        for x in r['input']['messages']: C['pred chars '+x['role']]+=n(x['content'])
      r=mn[0]; u=r['output'].get('usage') or {}; C['start tok']+=u.get('prompt_tokens',0); C['tools chars']+=n(r['input']['tools']); C['tools count']+=len(r['input']['tools'])
      for x in r['input']['messages']: C['start '+x['role']+' chars']+=n(x)
      if sh is None and p: sh=(p[0],r)
  print('\n',m,N,dict(npred)); [print(f'  {k:24}{v/N:10.0f}') for k,v in C.items()]
  if m=='ds' and sh:
    p,r=sh
    for x in p['input']['messages']: print('PRED',x['role'],len(x['content']),x['content'][:900].replace('\n',' / '),' ... ',x['content'][-500:].replace('\n',' / '))
    for x in r['input']['messages']: print('MAIN',x['role'],n(x),str(x.get('content'))[:260].replace('\n',' / '))
    for x in r['input']['tools'][:40]: print('  tool',x['function']['name'],n(x))
