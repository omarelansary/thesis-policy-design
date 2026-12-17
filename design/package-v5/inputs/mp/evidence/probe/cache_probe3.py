"""Cache probe (memory phase, evidence auditor). Offline-safe: sends tiny requests (max_tokens=1) to ONE pinned OpenRouter provider.
Question: does a seed block appended as text keep the cached prefix, and what is shared across 'users' and tasks?
Arms: A1 (tools T, no block) / TXT (tools T, block in first user message) / ARR (tools T + seed tools in the array).
Persona location: sys (persona line 4 of system message, as AppWorld) / usr (persona at start of user message).
Never prints the API key."""
import os, sys, json, time, random, hashlib, urllib.request, urllib.error
MODEL='deepseek/deepseek-v4.1-flash-1214'; PROVIDER='Inferact vLLM'; WAIT=float(os.environ.get('WAIT','3'))
OUT=sys.argv[1]; REPS=int(sys.argv[2]) if len(sys.argv)>2 else 2
env={}
for line in open(os.path.expanduser('~/r3-work/.env')):
    line=line.strip()
    if '=' in line and not line.startswith('#'):
        k,v=line.split('=',1); env[k.strip()]=v.strip().strip('"').strip("'")
KEY=env['OPENROUTER_API_KEY']
rng=random.Random(20261216)
WORDS="alpha bravo cedar delta ember fjord grove harbor island jungle kettle lantern meadow nectar orchard pebble quartz ripple summit timber upland velvet willow yonder zephyr".split()
def filler(n_sent, seed):
    r=random.Random(seed); out=[]
    for i in range(n_sent):
        out.append("Rule %d: when handling %s requests, check the %s %s first and record the %s result for %s."%(i,r.choice(WORDS),r.choice(WORDS),r.choice(WORDS),r.choice(WORDS),r.choice(WORDS)))
    return "\n".join(out)
def tool_def(name, seed):
    r=random.Random(seed)
    props={("param_%d"%j):{"type":"string","description":"The %s %s to use for %s; %s."%(r.choice(WORDS),r.choice(WORDS),r.choice(WORDS),filler(1,seed*7+j))} for j in range(3)}
    return {"type":"function","function":{"name":name,"description":"Tool %s. %s"%(name,filler(2,seed)),"parameters":{"type":"object","properties":props,"required":["param_0"]}}}
CORE=[tool_def("core_%02d"%i,100+i) for i in range(15)]+[tool_def("tools__search",200),tool_def("tools__call",201)]
def seeds(u): return [tool_def("app_%s_tool_%d"%(u,i),300+hash(u)%97*10+i) for i in range(3)]
PERSONA={"u1":"Name: Ada Quill; Email: ada.quill@example.test; Phone: 5550101","u2":"Name: Ben Ford; Email: ben.ford@example.test; Phone: 5550202"}
TASKS={"t1":"Please find my most recent playlist and tell me its name.","t2":"Please send a small payment to my roommate for the electricity bill.","t3":"Please list the files I saved last week in my notes folder."}
BASE_A=filler(40,1); BASE_B=filler(60,2)   # system text before / after persona line
def build(nonce, loc, arm, user, task):
    persona=PERSONA[user]
    if loc=='sys':
        system="NONCE %s\n%s\n%s\n%s"%(nonce,BASE_A,persona,BASE_B)
        user_msg=TASKS[task]
    else:
        system="NONCE %s\n%s\n%s"%(nonce,BASE_A,BASE_B)
        user_msg=persona+"\n"+TASKS[task]
    tools=list(CORE)
    if arm=='ARR': tools=tools+seeds(user)
    if arm=='ARRMID': tools=tools[:8]+seeds(user)+tools[8:]
    if arm=='TXTPRE':
        blockp="Tools you used in earlier sessions (definitions follow; run any of them with tools__call):\n"+"\n".join(json.dumps(t['function'],sort_keys=True) for t in seeds(user))
        user_msg=blockp+"\n\n"+user_msg
    if arm=='TXT':
        block="Tools you used in earlier sessions (definitions follow; run any of them with tools__call):\n"+"\n".join(json.dumps(t['function'],sort_keys=True) for t in seeds(user))
        user_msg=user_msg+"\n\n"+block
    return {"model":MODEL,"messages":[{"role":"system","content":system},{"role":"user","content":user_msg}],"tools":tools,"max_tokens":1,"temperature":0,
            "provider":{"order":[PROVIDER],"allow_fallbacks":False,"require_parameters":True},"usage":{"include":True}}
def send(body):
    data=json.dumps(body).encode()
    for attempt in range(3):
        req=urllib.request.Request('https://openrouter.ai/api/v1/chat/completions',data=data,headers={'Authorization':'Bearer '+KEY,'Content-Type':'application/json','User-Agent':'research-client'})
        try:
            return json.load(urllib.request.urlopen(req,timeout=90))
        except urllib.error.HTTPError as e:
            msg=e.read()[:300].decode('utf8','replace')
            if e.code in (429,500,502,503) and attempt<2: time.sleep(5*(attempt+1)); continue
            return {"error":{"code":e.code,"message":msg}}
        except Exception as e:
            if attempt<2: time.sleep(5); continue
            return {"error":{"code":0,"message":str(e)[:200]}}
def rec(run, loc, arm, step, user, task, body, resp):
    u=resp.get('usage',{}) or {}; d=u.get('prompt_tokens_details') or {}
    r={"run":run,"loc":loc,"arm":arm,"step":step,"user":user,"task":task,"prompt_tokens":u.get('prompt_tokens'),"cached_tokens":d.get('cached_tokens'),"cost":u.get('cost'),"provider":resp.get('provider'),"error":resp.get('error'),
       "body_sha":hashlib.sha256(json.dumps(body,sort_keys=True).encode()).hexdigest()[:10]}
    with open(OUT,'a') as f: f.write(json.dumps(r)+"\n")
    print(run,loc,arm,step,user,task,"prompt",r['prompt_tokens'],"cached",r['cached_tokens'],"provider",r['provider'],"err",bool(r['error']),flush=True)
STEPS=[("s1","u1","t1"),("s1b","u1","t1"),("s2","u1","t2"),("s3","u2","t3")]
for run in range(REPS):
    for loc in os.environ.get('LOCS','sys,usr').split(','):
        for arm in os.environ.get('ARMS','A1,TXT,ARR').split(','):
            nonce="%d-%s-%s-%d-%d"%(run,loc,arm,int(time.time()),rng.randrange(10**9))
            for step,user,task in STEPS:
                body=build(nonce,loc,arm,user,task); resp=send(body); rec(run,loc,arm,step,user,task,body,resp); time.sleep(WAIT)
