import os, json, urllib.request
def load_env(p):
    d={}
    for line in open(p):
        line=line.strip()
        if '=' in line and not line.startswith('#'):
            k,v=line.split('=',1); d[k.strip()]=v.strip().strip('"').strip("'")
    return d
env=load_env(os.path.expanduser('~/r3-work/.env'))
req=urllib.request.Request('https://openrouter.ai/api/v1/models',headers={'Authorization':'Bearer '+env['OPENROUTER_API_KEY'],'User-Agent':'research-client'})
data=json.load(urllib.request.urlopen(req,timeout=30))['data']
for m in data:
    if 'deepseek' in m['id'].lower() or 'gpt-oss' in m['id'].lower():
        p=m.get('pricing',{})
        print(m['id'], 'ctx',m.get('context_length'), 'prompt',p.get('prompt'),'cache_read',p.get('input_cache_read'),'cache_write',p.get('input_cache_write'),'compl',p.get('completion'))
