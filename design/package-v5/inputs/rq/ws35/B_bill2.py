import json,collections
r=json.load(open('/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/rq/ws35/runs.json'))
r=[x for x in r if x['set']=='runs-ws32']
names=['pred','start1','startR','new','newR','out']
D={}
for x in r: D[(x['model'],x['agent'],x['task'])]=x
ON='v5 + programs';OFF='v5 + programs, early choice off'
tasks=sorted({k[2] for k in D})
for m in ['ds','gl','gp']:
    for excl in ([],['6ea6792_2']):
        for sub in ['all','first','later']:
            T=[t for t in tasks if t not in excl and (sub=='all' or (sub=='first')==t.endswith('_1'))]
            n=len(T)
            def mean(a,f): return sum(f(D[(m,a,t)]) for t in T)/n
            on=[mean(ON,lambda x,i=i:x['parts'][i]) for i in range(6)]
            off=[mean(OFF,lambda x,i=i:x['parts'][i]) for i in range(6)]
            bon=mean(ON,lambda x:x['bill']);boff=mean(OFF,lambda x:x['bill'])
            print(m,sub,'excl' if excl else 'full',f"n={n} bill on={bon:.1f} off={boff:.1f} diff(on-off)={bon-boff:+.1f}",
              ' '.join(f"{a}:{(p-q):+.1f}" for a,p,q in zip(names,on,off)),
              "billparts new+.08rep+4out check", )
    print()
# weighted bill decomposition: pred+start1+0.08*..? parts are already in bill units? check
x=D[('ds',ON,'692c77d_3')];print(x['parts'],x['bill'],x['parts'][1]+x['parts'][3]+0.08*(x['parts'][2]+x['parts'][4])+x['parts'][5]+x['parts'][0])
