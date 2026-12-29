import sys; sys.path.insert(0,'/tmp/claude-1000/s/381466899023/scratchpad/ex')
from trial_client import *
c=C('http://127.0.0.1:4811/mcp?artifacts=false',tok()); print('INIT',json.dumps(c.init)[:1500]); L=c.rpc('tools/list',{})['result']['tools']
for t in L: print('TOOL',json.dumps({k:t[k] for k in t if k not in('_meta','outputSchema')})[:2200])
r=c.rpc('tools/call',{'name':'skills','arguments':{'name':'execute'}}); print('SKILL chars',len(r['result']['content'][0]['text']))
code='''const {items}=await tools.search({query:"venmo create transaction"}); const p=items[0].path; const d=await tools.describe.tool({path:p}); const r=await tools[p]({receiver_email:"a@b.c",amount:5,access_token:"x"}); return {p,n:items.length,d,r};'''
t=time.time(); r=c.rpc('tools/call',{'name':'execute','arguments':{'code':code}}); print('EXEC',round(time.time()-t,2),json.dumps(r['result'].get('content'))[:3500])
