import json,re,collections
res=json.load(open('/tmp/claude-1000/s/381466899023/scratchpad/D_cost.json'))
PRE=re.compile(r'(supervisor_show_(profile|account_passwords)|_login$|get_current_date_and_time)')
st=collections.defaultdict(lambda:collections.defaultdict(float));n=collections.Counter()
for r in res:
    if r['agent'] not in('Executor','version 6') or r['task'].startswith('76f2c72'):continue
    k=(r['agent'],r['model']);n[k]+=1;a=st[k]
    pre_steps=0;pre_single=0;desc=0;desc_steps=0;sq=0;sq_err=0;dup=0;seen=set()
    names_called=set()
    for s in r['steps']:
        for it in s['items']:
            if r['agent']=='Executor':
                code=it['code']
                m=re.findall(r"describe\.tool\(\{\s*path:\s*'([^']+)'",code)+re.findall(r'describe\.tool\(\{\s*path:\s*"([^"]+)"',code)
                if 'tools.describe' in code: desc_steps+=1; desc+=max(len(m),1)
                if it['name']=='executor__search' or 'tools.search(' in code: sq+=1
                apps=it['apps']
                if apps and all(PRE.search(x) for x in apps):
                    pre_steps+=1
                    if len(apps)==1: pre_single+=1
                key=re.sub(r'\s+','',code)
                if key in seen: dup+=1
                seen.add(key)
            else:
                if it['name']=='tools__call' and PRE.search(it['inner'] or ''): pre_steps+=1  # count calls
                if it['name']=='tools__search': sq+=1
    # v6: preamble steps = requests that contain preamble calls
    if r['agent']=='version 6':
        pre_steps=sum(1 for s in r['steps'] if any(i['name']=='tools__call' and PRE.search(i['inner'] or '') for i in s['items']))
        pre_single=sum(1 for s in r['steps'] if len([i for i in s['items'] if i['name']=='tools__call' and PRE.search(i['inner'] or '')])==1 and all(i['name']=='tools__call' and PRE.search(i['inner'] or '') for i in s['items']))
    a['pre_steps']+=pre_steps;a['pre_single']+=pre_single;a['desc_calls']+=desc;a['desc_steps']+=desc_steps;a['search_steps']+=sq;a['dup']+=dup
for k in sorted(n): print(k,n[k],{x:round(v/n[k],2) for x,v in st[k].items()})
