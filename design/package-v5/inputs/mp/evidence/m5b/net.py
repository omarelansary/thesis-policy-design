import sys; sys.dont_write_bytecode=True
import json, statistics
R=json.load(open("/tmp/claude-1000/s/917952554576/scratchpad/mp/m3b/results_all.json"))
W,O,Q,P=1.25,5,150,1550; H=14500; T=10; r=.1; d=140
bill=(H+P)*(W+(T-1)*r)+T*O*Q
cost=d*(W+(T-1)*r)
def sv(c=None,K=3):
    if c is None: return (H+P)*r+O*Q+(K-1)*d*(W+T/2*r)-d*r*((T-1)-T/2)
    return c*bill/T-d*r*((T-1)-T/2)
print("bill",bill)
for c in (0.88,1.48): print("h* c",c,[round(cost/(sv(c)+cost),3)] , "sav",sv(c))
# h* grid for c rows
for c in (0.88,1.48):
    for dd in (140,250):
        vals=[]
        for TT in (8,10,12):
            for rr in (.08,.1):
                b=(H+P)*(W+(TT-1)*rr)+TT*O*Q; sav=c*b/TT-dd*rr*((TT-1)-TT/2); cs=dd*(W+(TT-1)*rr); vals.append(cs/(sav+cs))
        print("c",c,"d",dd,round(min(vals),3),round(max(vals),3))
def net(x,sav): return 100*(x["hits_ps"]*sav-(x["offered_ps"]-x["hits_ps"])*cost)/bill
sel=[x for x in R if x["key"][0]=="std" and x["key"][2]=="B2" and json.loads(x["key"][3])=={"beta":4.0} and x["key"][4]==60]
for c,K in ((None,3),(0.88,1),(1.48,1)):
    v=[]
    for x in sel:
        o=x["res"]["rules"]["own_naive|3"]; p=x["res"]["rules"]["P2|3"]; nm=x["res"]["rules"]["own_naive|3"]
        v.append(net(o,sv(c,K))-net(p,sv(c,K)))
    print("credit",c,"own-P2 per seed",[round(a,2) for a in v],"mean",round(statistics.mean(v),2))
o=statistics.mean(x["res"]["rules"]["own_naive|3"]["offered_ps"] for x in sel); print("own offered_ps",o, "P2 offered",statistics.mean(x["res"]["rules"]["P2|3"]["offered_ps"] for x in sel))
# hand-derive from h: own h .31 P2 h .32 (rounded)
for ho,hp in ((.31,.32),(.307,.3225)):
    n_o=3 if False else o
    f=lambda h,off: 100*(h*off*sv()-(1-h)*off*cost)/bill
    print("from h",ho,hp,round(f(ho,o)-f(hp,3),2))
