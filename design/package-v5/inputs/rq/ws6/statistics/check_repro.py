import sys, os, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import s_lib as L
rows,d=L.load()
for k,(m,n,dn) in L.CONTRASTS.items():
    S=L.scen_stats(d,m,n,dn); sc,a,b,dd,nn=L.arrays(S)
    R,se=L.lin_se_ratio(a,b); est,sed=L.lin_se_diff(dd,nn)
    rnd=random.Random(20261213); G=len(sc); bs=[]
    for _ in range(2000):
        idx=[rnd.randrange(G) for _ in range(G)]
        bs.append(sum(a[i] for i in idx)/sum(b[i] for i in idx))
    bs.sort()
    print(k,len(sc),sum(nn),round(R,4),'se_log',round(se/R,4),'boot',round(bs[50],3),round(bs[1949],3),'acc',round(est,4),'se',round(sed,4),'frozen',L.FROZEN[k])
