import json,statistics as st,sys
d=json.load(open('runs.json'))
m=sys.argv[1]
def g(a): return {r['task']:r for r in d if r['set']=='runs-ws33' and r['model']==m and r['agent']==a}
O=g('ODFuse');V=g('version 6')
ts=sorted(O)
names=['pred','start1','startrep','new','newrep','out']
def mean(R,idx,i):
    xs=[R[t]['parts'][i] for t in ts if t.endswith('_'+idx)]; return st.mean(xs)
for idx in '123':
    print('task idx',idx)
    for i,n in enumerate(names):
        print('  %-8s O %6.2f V %6.2f  diff %6.2f'%(n,mean(O,idx,i),mean(V,idx,i),mean(O,idx,i)-mean(V,idx,i)))
    print('  req O %.1f V %.1f'%(st.mean(O[t]['requests'] for t in ts if t.endswith('_'+idx)),st.mean(V[t]['requests'] for t in ts if t.endswith('_'+idx))))
    for k in ['predictions','searches','asked by name','programs','errors']:
        print('  V',k,round(st.mean(V[t]['counts'].get(k,0) for t in ts if t.endswith('_'+idx)),2))
# robust: median per-task diff
dd=[O[t]['bill']-V[t]['bill'] for t in ts]
print('median diff',st.median(dd))
# correlation of bill diff with request diff
import math
x=[O[t]['requests']-V[t]['requests'] for t in ts]
def corr(a,b):
    ma,mb=st.mean(a),st.mean(b);return sum((p-ma)*(q-mb) for p,q in zip(a,b))/math.sqrt(sum((p-ma)**2 for p in a)*sum((q-mb)**2 for q in b))
print('corr(billdiff, reqdiff)',round(corr(dd,x),2))
# without outliers
keep=[i for i,t in enumerate(ts) if abs(dd[i])<40]
print('n kept',len(keep),'corr',round(corr([dd[i] for i in keep],[x[i] for i in keep]),2),'mean dd',round(st.mean(dd[i] for i in keep),2),'mean req diff',round(st.mean(x[i] for i in keep),2))
# slope
import statistics
kx=[x[i] for i in keep];ky=[dd[i] for i in keep]
mx,my=st.mean(kx),st.mean(ky)
b=sum((p-mx)*(q-my) for p,q in zip(kx,ky))/sum((p-mx)**2 for p in kx);print('slope',round(b,2),'intercept',round(my-b*mx,2))
# O more requests than V?
print('ODF fewer requests in',sum(1 for v in x if v<0),'more',sum(1 for v in x if v>0))
