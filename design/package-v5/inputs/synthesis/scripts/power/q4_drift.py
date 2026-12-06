import sys,csv,collections,math
sys.path.insert(0,'/tmp/claude-1000/s/323883559803/scratchpad/power')
from common import *
rows=load()
R=collections.defaultdict(dict)
for r in rows:
    if r['id_kind']=='plain': R[(r['study'],r['model'],r['design'],int(r['pass']))][r['task']]=(int(r['requests_ok']),int(r['passed']),r['terminated'])
print("== A1 pass-to-pass: ratio of totals of successful requests, SD of per-task ln(requests ratio), and 10-task detectability")
for (st,mo) in (('deepseek','ds_scads'),('d4','glm_scads'),('main_groupb','glm'),('main_groupb','mm')):
    a=R[(st,mo,'a1',1)]; b=R[(st,mo,'a1',2)]; ts=sorted(set(a)&set(b))
    rt=sum(b[t][0] for t in ts)/sum(a[t][0] for t in ts)
    lr=[math.log(max(b[t][0],1)/max(a[t][0],1)) for t in ts]
    sd=math.sqrt(var(lr))
    se10=sd/math.sqrt(10)
    print(f"{st:11s} {mo:9s} requests/task pass1 {sum(a[t][0] for t in ts)/len(ts):.2f} pass2 {sum(b[t][0] for t in ts)/len(ts):.2f} ratio of totals {rt:.3f}; SD ln per task {sd:.3f}; 10-task SE {se10:.3f}; 10-task 80%-power detectable ln shift {2.8*se10:.2f} (= x{math.exp(2.8*se10):.2f}); 57-task {2.8*sd/math.sqrt(57):.2f}")
print("\n== accuracy drift detectability from a k-task control, discordance d ~0.07-0.19 between two runs of the same arm (paired binary, one-sided .025)")
for d in (0.07,0.14,0.19):
    for n in (10,57):
        se=math.sqrt(d/n)
        for shift in (0.05,0.10):
            pw=1-cdf(1.96-shift/se)
            print(f"  d={d} n={n} true drift {shift}: SE {se:.3f}, power {pw:.2f}")
# Fisher exact for refusals: 2/124 (Dec, A0) vs 0/285 (Nov) ; 429 rows: ~120/ (H) vs 1 (A1)
from math import comb
def fisher_one_sided(a,n1,b,n2):
    # P(X>=a) hypergeometric, X successes in group1
    tot=a+b; N=n1+n2; p=0
    for x in range(a,min(n1,tot)+1):
        p+=comb(n1,x)*comb(n2,tot-x)/comb(N,tot)
    return p
print("\nrefused (HTTP 400) 2 of 124 task runs (Dec) vs 0 of 285 (Nov): one-sided Fisher p =",round(fisher_one_sided(2,124,0,285),3))
# requests quota arithmetic
rem=40000-16703-1628
print("quota arithmetic: 40,000 - 16,703 used (doc PC) - 1,628 (A0) =",rem)
