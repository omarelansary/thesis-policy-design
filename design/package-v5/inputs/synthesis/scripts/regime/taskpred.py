import csv, math, collections, itertools
P='/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/d6/aw-vectors/aw-per-task-vectors.csv'
rows=[r for r in csv.DictReader(open(P)) if r['study']!='d5']
def bill(r): return float(r['fresh_input'])+float(r['cache_write'])+0.1*float(r['cache_read'])+5*float(r['output'])
# cell = (study,model)
D=collections.defaultdict(dict) # (cell,design,pass)->task->(bill,req,passed)
for r in rows:
    D[((r['study'],r['model']),r['design'],r['pass'])][r['task']]=(bill(r),float(r['requests_ok']),r['passed'])
def rank(x):
    s=sorted(range(len(x)),key=lambda i:x[i]); rk=[0]*len(x); i=0
    while i<len(s):
        j=i
        while j+1<len(s) and x[s[j+1]]==x[s[i]]: j+=1
        for k in range(i,j+1): rk[s[k]]=(i+j)/2
        i=j+1
    return rk
def pear(a,b):
    n=len(a); ma=sum(a)/n; mb=sum(b)/n
    sa=math.sqrt(sum((x-ma)**2 for x in a)); sb=math.sqrt(sum((y-mb)**2 for y in b))
    return sum((x-ma)*(y-mb) for x,y in zip(a,b))/(sa*sb) if sa and sb else float('nan')
def spear(a,b): return pear(rank(a),rank(b))
cells=sorted({k[0] for k in D})
def meanbill(cell,design):
    ps=[D[(cell,design,p)] for p in ('1','2') if (cell,design,p) in D]
    if not ps: return None
    tasks=set.intersection(*[set(p) for p in ps])
    return {t:sum(p[t][0] for p in ps)/len(ps) for t in tasks}
def pass1(cell,design):
    d=D.get((cell,design,'1')); return {t:v[0] for t,v in d.items()} if d else None
print('cells',cells)
# 1. cross-cell Spearman of ln A1 bill (task size)
a1={c:meanbill(c,'a1') for c in cells}
print('\n[1] cross-cell Spearman of ln mean A1 bill per task (task size)')
for c1,c2 in itertools.combinations(cells,2):
    t=sorted(set(a1[c1])&set(a1[c2])); 
    print(c1,c2,len(t),round(spear([math.log(a1[c1][x]) for x in t],[math.log(a1[c2][x]) for x in t]),2))
# 2. cross-cell Spearman of arm/A1 log ratio (pass1 vs pass1 so K0 comparable)
print('\n[2] cross-cell Spearman of per-task ln(arm/A1) pass-1 bill ratio')
for arm in ('k0','ps','ca','h'):
    out=[]
    for c1,c2 in itertools.combinations(cells,2):
        if (c1,arm,'1') not in D or (c2,arm,'1') not in D: continue
        x=[];y=[]
        for t in D[(c1,arm,'1')]:
            if t in D[(c2,arm,'1')] and t in D[(c1,'a1','1')] and t in D[(c2,'a1','1')]:
                x.append(math.log(D[(c1,arm,'1')][t][0]/D[(c1,'a1','1')][t][0])); y.append(math.log(D[(c2,arm,'1')][t][0]/D[(c2,'a1','1')][t][0]))
        out.append((c1[1]+'/'+c1[0],c2[1]+'/'+c2[0],len(x),round(spear(x,y),2)))
    print(arm,out)
# 3. within-cell: pass1 ratio vs pass2 ratio reliability of per-task arm effect
print('\n[3] within-cell Spearman of per-task ln(arm/A1) between pass 1 and pass 2')
for c in cells:
    for arm in ('ps','ca','h'):
        if (c,arm,'1') in D and (c,arm,'2') in D:
            t=[x for x in D[(c,arm,'1')] if x in D[(c,arm,'2')] and x in D[(c,'a1','1')] and x in D[(c,'a1','2')]]
            r1=[math.log(D[(c,arm,'1')][x][0]/D[(c,'a1','1')][x][0]) for x in t]
            r2=[math.log(D[(c,arm,'2')][x][0]/D[(c,'a1','2')][x][0]) for x in t]
            print(c,arm,len(t),round(spear(r1,r2),2))
# 4. does task size (A1 pass-1 ln bill, from a different cell) predict ln(arm/A1) in another cell
print('\n[4] Spearman: ln A1 bill pass-1 in cell X (as pre-run size proxy) vs ln(arm/A1) pass-1 in cell Y (X != Y)')
for arm in ('k0','ps','ca'):
    vals=[]
    for cx in cells:
        for cy in cells:
            if cx==cy or (cy,arm,'1') not in D: continue
            t=[x for x in D[(cy,arm,'1')] if x in D[(cx,'a1','1')] and x in D[(cy,'a1','1')]]
            vals.append(round(spear([math.log(D[(cx,'a1','1')][x][0]) for x in t],[math.log(D[(cy,arm,'1')][x][0]/D[(cy,'a1','1')][x][0]) for x in t]),2))
    print(arm,'min',min(vals),'median',sorted(vals)[len(vals)//2],'max',max(vals),'n pairs',len(vals))
# 5. per-cell arm/A1 ratio of totals pass-1 and sign: cell dependence of arm ranking
print('\n[5] ratio of totals pass-1, arm/A1, per cell')
for c in cells:
    s=[]
    for arm in ('k0','ps','ca','h'):
        if (c,arm,'1') in D:
            t=[x for x in D[(c,arm,'1')] if x in D[(c,'a1','1')]]
            s.append((arm,round(sum(D[(c,arm,'1')][x][0] for x in t)/sum(D[(c,'a1','1')][x][0] for x in t),2)))
    print(c,s)
