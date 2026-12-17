import random, math, statistics as st
random.seed(20261216)
# t critical values (df=U-1) for 0.95 one-sided (TOST alpha .05 each side) and 0.975 two-sided; small table via bisection on t cdf is overkill: use known values
T95={18:1.734,29:1.699,59:1.671,119:1.658}
T975={18:2.101,29:2.045,59:2.001,119:1.980}
def sess(rho,V,tail):
    su=math.sqrt(rho*V); se=math.sqrt((1-rho)*V)
    return su,se
def sim(U,S=3,rho=0.25,V=0.4,tailp=0.0,theta=0.0,delta=0.10,R=4000):
    su,se=sess(rho,V,None)
    cover=0; tost=0
    for _ in range(R):
        means=[]
        for u in range(U):
            ue=random.gauss(0,su)
            xs=[]
            for s in range(S):
                x=theta+ue+random.gauss(0,se*(math.sqrt(1-tailp*3) if tailp else 1))
                if tailp and random.random()<tailp: x+=random.choice([-1,1])*abs(random.gauss(1.2,0.5))
                xs.append(x)
            means.append(sum(xs)/S)
        m=st.mean(means); sd=st.stdev(means)/math.sqrt(U)
        if abs(m-theta)<T975[U-1]*sd: cover+=1
        if (m+T95[U-1]*sd<delta) and (m-T95[U-1]*sd>-delta): tost+=1
    return cover/R, tost/R
print("cluster-mean t interval, S=3, rho .25, V .4; coverage of true value (nominal .95); TOST rejection rate when true effect = boundary delta=.10 (should be <=.05)")
for tail in (0.0,0.06):
    for U in (19,30,60):
        c,_=sim(U,tailp=tail)
        _,t=sim(U,tailp=tail,theta=0.10)
        _,p0=sim(U,tailp=tail,theta=0.0)
        print(f"tail p={tail} U={U}: coverage {c:.3f}; TOST size at boundary {t:.3f}; TOST power at theta 0 {p0:.3f}")
