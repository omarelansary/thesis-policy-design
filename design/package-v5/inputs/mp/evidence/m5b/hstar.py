import sys; sys.dont_write_bytecode=True
import importlib.util, io, contextlib
spec=importlib.util.spec_from_file_location("ms","/home/omar/Documents/thesis-policy-design/design/package-v5/calc/memory_seed.py"); ms=importlib.util.module_from_spec(spec)
with contextlib.redirect_stdout(io.StringIO()): spec.loader.exec_module(ms)
ms.H=14500
def h(T,r,mode,K,d,P=None):
    ms.D=d
    if P is not None: ms.P=P
    return ms.hstar(T,r,mode,K)
for mode in ("client","server"):
    for K in (3,1):
        for d in (140,250):
            vals=[h(T,r,mode,K,d) for T in (8,10,12) for r in (0.08,0.1)]
            print(mode,"K=%d"%K,"d=",d,"min %.3f max %.3f"%(min(vals),max(vals)), "T10 r.1 %.3f"%h(10,.1,mode,K,d))
# credit table (a): per needed seed saving, K=3 client d=140, T=10 r=.1
ms.D=140
T,r=10,.1
s=((14500+1550)*r)+5*150
sav=s+2*140*(1.25+5*r)-140*r*(9-5); cost=140*(1.25+9*r)
print("sav",sav,"cost",cost)
# P sensitivity: P at d=140 -> 5*140+300
for P in (1550,1000):
    print("P",P,[round(h(10,.1,"client",3,140,P),3)],[round(h(10,.1,"client",1,140,P),3)])
