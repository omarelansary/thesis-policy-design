import math
from statistics import NormalDist
N=NormalDist(); z=N.inv_cdf
U,n=20,7; S=n-1; rho=.25; deff=1+(S-1)*rho; Nn=U*S
print("DEFF",deff,"N",Nn)
for V in (.15,.4,.8):
    se=math.sqrt(V*deff/Nn); mde=(z(.975)+z(.8))*se
    print("V",V,"se %.4f"%se,"MDE log %.4f -> %.1f%%"%(mde,100*(1-math.exp(-mde))),"| as +x%% increase %.1f%%"%(100*(math.exp(mde)-1)),
      "power3%% %.3f 5%% %.3f 12%% %.3f"%tuple(N.cdf(-math.log(1-e/100)/se-z(.975))+N.cdf(-(-math.log(1-e/100))/se-z(.975)) for e in (3,5,12)))
# other designs
for (U,n) in ((21,7),(30,7),(40,7),(30,4),(49,3)):
    S=n-1; deff=1+(S-1)*.25; Nn=U*S
    print(U,n,[round(100*(1-math.exp(-(z(.975)+z(.8))*math.sqrt(V*deff/Nn))),1) for V in (.15,.4,.8)],deff,Nn)
# V needed to detect 2%,4% at U20 n7
for e in (2,4):
    d=-math.log(1-e/100); print("V needed for MDE",e,"%:",(d/(z(.975)+z(.8)))**2*(20*6)/2.25)
