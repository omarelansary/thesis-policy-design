# Monte Carlo (stdlib): paired bills, 19 scenarios x 3 tasks, shared task size, spikes ("runaways"), Pareto tail. Coverage of scenario-cluster percentile bootstrap for A and GM, each against its OWN true target.
import random, math, statistics as st, sys
sys.dont_write_bytecode=True
def scen(name):
    # returns (gen(rng)->(num,den) list-of-clusters, trueA, trueGM)
    P=dict(
     light=dict(ss=0.5,se=0.3,c=0.9,px=0,py=0,K=1,pareto=None),
     lognormal_wide=dict(ss=1.0,se=0.8,c=0.9,px=0,py=0,K=1,pareto=None),
     spikes_equal=dict(ss=0.6,se=0.3,c=0.9,px=0.05,py=0.05,K=15,pareto=None),
     spikes_fewer_in_arm=dict(ss=0.6,se=0.3,c=1.0,px=0.02,py=0.05,K=15,pareto=None),
     pareto_1p5=dict(ss=0.6,se=0.3,c=0.9,px=0,py=0,K=1,pareto=1.5),
    )[name]
    return P
def gen(P,rng,m=19,k=3):
    cl=[]
    for _ in range(m):
        sc=rng.gauss(0,P['ss']*0.5)
        tasks=[]
        for _ in range(k):
            s=math.exp(sc+rng.gauss(0,P['ss']*0.87))
            ex,ey=math.exp(P['se']*rng.gauss(0,1)),math.exp(P['se']*rng.gauss(0,1))
            kx=P['K'] if rng.random()<P['px'] else 1; ky=P['K'] if rng.random()<P['py'] else 1
            if P['pareto']:
                a=P['pareto']; kx=rng.random()**(-1/a); ky=rng.random()**(-1/a)
            tasks.append((P['c']*s*ex*kx, s*ey*ky))
        cl.append(tasks)
    return cl
def truths(P):
    # E[num]/E[den] and exp(E ln num/den); shared factors cancel in ratio of means (same E[s]); E[spike]
    if P['pareto']:
        a=P['pareto']; Ek=a/(a-1); Elnk=1/a
        return P['c'], P['c']
    Ex=1-P['px']+P['px']*P['K']; Ey=1-P['py']+P['py']*P['K']
    A=P['c']*Ex/Ey; GM=P['c']*math.exp((P['px']-P['py'])*math.log(P['K'])) if P['K']>1 else P['c']
    return A,GM
def est(cl):
    N=sum(n for t in cl for n,d in t); D=sum(d for t in cl for n,d in t)
    L=sum(math.log(n/d) for t in cl for n,d in t); cnt=sum(len(t) for t in cl)
    return N/D, math.exp(L/cnt)
def run(name,sims=400,B=300,seed=1):
    P=scen(name); tA,tG=truths(P); rng=random.Random(seed)
    cA=cG=0; eA=[]; eG=[]; ok=0
    for _ in range(sims):
        cl=gen(P,rng); a,g=est(cl); eA.append(math.log(a)); eG.append(math.log(g))
        sums=[(sum(n for n,d in t),sum(d for n,d in t),sum(math.log(n/d) for n,d in t),len(t)) for t in cl]
        bA=[];bG=[]
        for _ in range(B):
            ch=[sums[rng.randrange(len(sums))] for _ in sums]
            bA.append(sum(x[0] for x in ch)/sum(x[1] for x in ch)); bG.append(math.exp(sum(x[2] for x in ch)/sum(x[3] for x in ch)))
        bA.sort();bG.sort()
        cA+= bA[int(.025*B)]<=tA<=bA[int(.975*B)-1]; cG+= bG[int(.025*B)]<=tG<=bG[int(.975*B)-1]
    print(f"{name}: true A {tA:.3f} GM {tG:.3f} | A: median est {math.exp(st.median(eA)):.3f}, SD ln {st.stdev(eA):.3f}, mean ln bias {st.mean(eA)-math.log(tA):+.3f}, coverage {cA/sims:.2f} | GM: median est {math.exp(st.median(eG)):.3f}, SD ln {st.stdev(eG):.3f}, mean ln bias {st.mean(eG)-math.log(tG):+.3f}, coverage {cG/sims:.2f}",flush=True)
if __name__=='__main__':
    for nm in sys.argv[1:]: run(nm)
