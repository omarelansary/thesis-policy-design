# Builds unified per-task table: data[dataset][arm][run] = {task: (success, cost, ncalls)}
import json,glob,collections,os
R='/home/omar/Documents/thesis-policy-design/'
B=R+'exchange/prior-work/v5-probes/results/'
I=R+'design/package-v5/inputs/'
def calls(f):
    t=collections.OrderedDict()
    for l in open(f):
        r=json.loads(l)
        if r.get('status')!='ok': continue
        x=t.setdefault(r['task'],[0.0,0,0,0,0]) # cost,calls,prompt,cached,completion
        x[0]+=r.get('cost') or 0; x[1]+=1; x[2]+=r.get('prompt',0); x[3]+=r.get('cached',0); x[4]+=r.get('completion',0)
    return t
data={}
# ---- R3 MiniMax reasoning (57 dev, 2 runs/arm)
rs=json.load(open(B+'R3-B/r3-b-reasoning-stats.json'))['per_task']
rp=json.load(open(B+'R3-B/r3-b-repeat-stats.json'))['per_task']
b1r=calls(B+'R3-B/r3-b-b1r-repeat-calls.jsonl'); b2r=calls(B+'R3-B/r3-b-b2r-repeat-calls.jsonl')
mm={'B1':{},'B2':{}}
mm['B1']['r1']={t:(rp[t]['B1_first'],rs[t]['B1r_cost'],rs[t]['B1r_calls']) for t in rs}
mm['B2']['r1']={t:(rp[t]['B2_first'],rs[t]['B2r_cost'],rs[t]['B2r_calls']) for t in rs}
mm['B1']['r2']={t:(rp[t]['B1_repeat'],b1r[t][0],b1r[t][1]) for t in rs}
mm['B2']['r2']={t:(rp[t]['B2_repeat'],b2r[t][0],b2r[t][1]) for t in rs}
data['MiniMax-R3']=mm
# ---- R3 GLM (57 dev, 1 run/arm), cost computed at GMICloud fp8 0.70/2.20/0.13 per M
g=json.load(open(B+'R3-GLM/r3-glm-stats.json'))['per_task']
def gcost(p,c,o): return ((p-c)*0.70+c*0.13+o*2.20)/1e6
gl={'B1':{'r1':{}},'B2':{'r1':{}}}
for arm,files in [('B1',['r3-glm-b1-calls.jsonl']),('B2',['r3-glm-b2-part1-calls.jsonl','r3-glm-b2-part2-calls.jsonl'])]:
    t={}
    for f in files:
        for task,x in calls(B+'R3-GLM/'+f).items():
            t[task]=list(x)  # later part supersedes (37a8675_1 interrupted in part1)
    for task in g:
        x=t[task]; gl[arm]['r1'][task]=(g[task][arm]['passed'],gcost(x[2],x[3],x[4]),x[1])
data['GLM-R3']=gl
# ---- P2 / P2b
def p2(ana,runsdir,prefix_filter=None):
    A=json.load(open(ana)); out={}
    for r in A['runs']:
        tag=r['run']; t=calls(I+'p2/local/runs/%s/trace/calls.jsonl'%tag)
        ps=r['per_task_success']
        out[tag]={k:(int(bool(ps[k])),t[k][0],t[k][1]) for k in ps}
    return out
data['P2']=p2(I+'p2/main-analysis.json',None)
data['P2b']=p2(I+'p2/p2b-or-analysis.json',None)
# ---- P4 (keep, mask) and P1 (none,pop6): per_task [success,cost,calls,..]
P4=json.load(open(I+'p4/p4-analysis.json'))['per_task']
data['P4']={k:{t:(v[0],v[1],v[2]) for t,v in d.items()} for k,d in P4.items()}
P1=json.load(open(I+'p1/p1-analysis.json'))['per_session']
data['P1']={k:{t:(v[0],v[1],v[2]) for t,v in d.items()} for k,d in P1.items()}
json.dump(data,open('/home/omar/.claude/jobs/54b71024/tmp/r1-stats/data.json','w'))
if __name__=='__main__':
    for ds,d in data.items():
        print(ds)
        def walk(x,pre=''):
            if isinstance(next(iter(x.values())),dict) and not isinstance(next(iter(next(iter(x.values())).values())),(tuple,list)):
                for k,v in x.items(): walk(v,pre+k+'/')
            else:
                for k,v in x.items():
                    if isinstance(next(iter(v.values())),(list,tuple)):
                        print('  ',pre+k,len(v),'succ',sum(a[0] for a in v.values()),'cost %.3f'%sum(a[1] for a in v.values()),'calls',sum(a[2] for a in v.values()))
                    else: walk({k:v},pre)
        walk(d)
