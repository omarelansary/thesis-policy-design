import os, json, urllib.request
env={}
for line in open(os.path.expanduser('~/r3-work/.env')):
    line=line.strip()
    if '=' in line and not line.startswith('#'):
        k,v=line.split('=',1); env[k.strip()]=v.strip().strip('"').strip("'")
mid='deepseek/deepseek-v4.1-flash-1214'
req=urllib.request.Request('https://openrouter.ai/api/v1/models/%s/endpoints'%mid,headers={'Authorization':'Bearer '+env['OPENROUTER_API_KEY'],'User-Agent':'research-client'})
d=json.load(urllib.request.urlopen(req,timeout=30))['data']
print(d.get('id'), d.get('name'))
for e in d.get('endpoints',[]):
    p=e.get('pricing',{})
    print({k:e.get(k) for k in ('provider_name','tag','quantization','context_length','uptime_last_30m','supports_implicit_caching')}, 'prompt',p.get('prompt'),'cache_read',p.get('input_cache_read'), 'params', ','.join((e.get('supported_parameters') or [])[:12]))
