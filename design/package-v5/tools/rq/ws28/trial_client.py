import json,urllib.request,sys,pathlib,time
D=pathlib.Path('/tmp/claude-1000/s/381466899023/scratchpad/ex/data')
def tok():
    j=json.loads((D/'server-control/server.json').read_text())
    def f(o):
        if isinstance(o,dict):
            for k,v in o.items():
                if 'token' in k.lower() and isinstance(v,str): return v
                r=f(v)
                if r: return r
    return f(j)
class C:
    def __init__(s,url,t): s.u,s.t,s.sid,s.n=url,t,None,0; s.init=s.rpc('initialize',{'protocolVersion':'2025-06-18','capabilities':{},'clientInfo':{'name':'client','version':'1'}}); s.rpc('notifications/initialized',None,True)
    def rpc(s,m,p,note=False):
        s.n+=1; b={'jsonrpc':'2.0','method':m}
        if p is not None: b['params']=p
        if not note: b['id']=s.n
        h={'content-type':'application/json','accept':'application/json, text/event-stream','authorization':'Bearer '+(s.t or '')}
        if s.sid: h['mcp-session-id']=s.sid; h['mcp-protocol-version']='2025-06-18'
        with urllib.request.urlopen(urllib.request.Request(s.u,json.dumps(b).encode(),h),timeout=120) as r:
            s.sid=r.headers.get('mcp-session-id') or s.sid; t=r.read().decode()
        if note: return
        if t.lstrip().startswith('{'): return json.loads(t)
        for l in t.splitlines():
            if l.startswith('data:'):
                j=json.loads(l[5:])
                if j.get('id')==s.n: return j
