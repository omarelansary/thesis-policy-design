import sys; sys.path.insert(0,"/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/rq/ws35")
from C_view3 import *
k,m,task,which=sys.argv[1:5]; steps=[int(x) for x in sys.argv[5].split(",")]; w=int(sys.argv[6]) if len(sys.argv)>6 else 1200
a,b=P[k]; r=(a if which=="a" else b)[(m,task)][0]
for n,t in inter(r):
    if int(n) in steps: print("[%s]"%n, clean(t)[:w]); print()
