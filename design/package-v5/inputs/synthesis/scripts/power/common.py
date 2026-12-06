# common loader and helpers (stdlib only). Run with python3 -I from any dir; import via sys.path insert.
import csv, math, collections, random
VEC='/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/d6/aw-vectors/aw-per-task-vectors.csv'
def load():
    rows=list(csv.DictReader(open(VEC)))
    return rows
def cells(rows, kinds=('plain',)):
    """dict (study,model,design,pass)-> {task: passed(int)} dev cells only (plain ids, passed non-blank)"""
    c=collections.defaultdict(dict)
    for r in rows:
        if r['id_kind'] in kinds and r['passed']!='':
            c[(r['study'],r['model'],r['design'],int(r['pass']))][r['task']]=int(r['passed'])
    return c
def scen(t): return t.split('_')[0]
def mean(x): x=list(x); return sum(x)/len(x)
def var(x,ddof=1):
    x=list(x); m=mean(x); return sum((a-m)**2 for a in x)/(len(x)-ddof)
def cov(x,y,ddof=1):
    x=list(x); y=list(y); mx,my=mean(x),mean(y); return sum((a-mx)*(b-my) for a,b in zip(x,y))/(len(x)-ddof)
# normal quantile
def ppf(p):
    # Acklam-ish via bisection on erf
    lo,hi=-10,10
    for _ in range(100):
        mid=(lo+hi)/2
        if 0.5*(1+math.erf(mid/math.sqrt(2)))<p: lo=mid
        else: hi=mid
    return (lo+hi)/2
def cdf(z): return 0.5*(1+math.erf(z/math.sqrt(2)))
# t quantile 0.975 for df=18 hard-coded table
T975={18:2.1009,17:2.1098,16:2.1199,15:2.1314,14:2.1448,13:2.1604,12:2.1788,11:2.2010,10:2.2281}
def cluster_mean_ci(dvals, tasks, tcrit=None):
    """mean of per-task values, scenario-clustered robust SE, t(G-1); returns mean,half-width,deff vs naive"""
    by=collections.defaultdict(list)
    for v,t in zip(dvals,tasks): by[scen(t)].append(v)
    G=len(by); n=len(dvals); m=mean(dvals)
    # cluster-robust variance of the mean: sum_g (sum_i (d_i-m))^2 / n^2 * G/(G-1)
    s=sum((sum(x-m for x in v))**2 for v in by.values())
    V=s/n**2*G/(G-1)
    naive=var(dvals)/n
    tc=tcrit or T975.get(G-1,1.96)
    return m, tc*math.sqrt(V), V/naive if naive>0 else float('nan'), G
