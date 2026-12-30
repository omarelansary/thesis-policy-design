import sys,json,os,glob,collections
sys.path.insert(0,'/home/omar/Documents/thesis-policy-design/design/package-v5/tools/rq')
import policy_exposure as X
R='/home/omar/r3-work/aw-root/data/'
cat=[]
for f in sorted(glob.glob(R+'api_docs/function_calling/*.json')):
    d=json.load(open(f)); cat+=d if isinstance(d,list) else list(d.values())
c=[x for x in X._norm_catalogue(cat)]; print(len(c),'tools'); noncore=[x for x in c if not X.is_core(x['name'])]; print(len(noncore),'not always there')
H=X.build_history(R)
ids=[l.strip() for sp in('train','dev') for l in open(R+f'datasets/{sp}.txt') if l.strip()]
P=None
for k in dir(X):
    v=getattr(X,k)
    if isinstance(v,dict) and 'w_bm25' in v: P=v; print(k,{a:b for a,b in v.items() if a[:2]=='w_'})
size=collections.Counter()
for x in c: size[x['app']]+=len(x['app']+x['api']+x['description'])+4
tot=sum(size.values()); print({a:round(100*s/tot) for a,s in size.items()})
res=collections.defaultdict(list); appshare=[]
for t in ids:
    ins=json.load(open(R+f'tasks/{t}/specs.json'))['instruction']; need={a.replace('.','__') for a in json.load(open(R+f'tasks/{t}/ground_truth/required_apis.json'))}; need={a for a in need if not X.is_core(a) and a.split('__')[0]!='api_docs'}
    s=X._bm25_norm(noncore,ins); r=X._rank(noncore,s)
    apps={a.split('__')[0] for a in need}; appshare.append(sum(size[a] for a in apps)/tot)
    for K in(40,80,120,160,240): got=need&set(r[:K]); res['words only',K].append((len(got)/max(1,len(need)),got==need))
    if t in open(R+'datasets/dev.txt').read():
        s=X._retrieve_scores(noncore,ins,H,P); r=X._rank(noncore,s)
        for K in(40,80,120,160,240): got=need&set(r[:K]); res['words+history (dev only)',K].append((len(got)/max(1,len(need)),got==need))
for k,v in res.items(): print(k,len(v),'recall %.1f%%  all needed in %.0f%% of tasks'%(100*sum(a for a,_ in v)/len(v),100*sum(b for _,b in v)/len(v)))
print('needed apps hold on average %.0f%% of the catalogue text'%(100*sum(appshare)/len(appshare)))
