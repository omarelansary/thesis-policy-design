import sys; sys.path.insert(0,'/tmp/claude-1000/s/323883559803/scratchpad/recomp')
import load,collections,os
st=collections.Counter(); cw=0; nn=0; keys=collections.Counter()
for t in sorted(os.listdir(load.R)):
    if not (t.startswith(('h0','h1','h2','hc','d1-ds','d2-ds'))): continue
    for x in load.rows(t):
        st[(t[:6],x.get('status'))]+=1
        if x.get('cache_write'): cw+=1
        if x.get('status')=='ok' and (x.get('prompt') is None or x.get('cached') is None or x.get('completion') is None): nn+=1
        if x.get('status')!='ok': keys[(t,x.get('status'),str(x.get('error'))[:60], x.get('task'))]+=1
print(st); print('cache_write nonzero rows',cw,'null fields',nn)
for k,v in keys.items(): print(k,v)
