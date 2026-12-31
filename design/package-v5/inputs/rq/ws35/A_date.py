import sys,re,json,collections
sys.path.insert(0,'/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/rq/ws35')
from A_feat import steps,d
S='runs-ws33'
for model in ['gp','ds','gl']:
    c=collections.Counter(); ex=[]
    for r in d:
        if r['set']==S and r['model']==model and r['agent']=='ODFuse':
            st=steps(r['folder'],r['task']); code='\n'.join(x[1] for x in st)
            if 'get_current_date_and_time' in code and re.search(r'get_current_date_and_time\(\)',code):
                # was the raw date printed in the same step it was fetched?
                uses=re.search(r'\[["\']date["\']\]',code) is not None
                parse=re.search(r'strptime|dateutil|parse|fromisoformat',code) is not None
                printed=any(re.search(r'get_current_date_and_time\(\)',cd) and re.search(r'print\(',cd) and re.search(r'print\([^)]*(date|now|today)',cd) for _,cd,_ in st)
                iso_assumed=bool(re.search(r'e\.g\.\s*"?20\d\d-\d\d-\d\d',code) or re.search(r'startswith\((today|date)',code))
                k=('uses date & no parser' if (uses and not parse) else 'parser used' if parse else 'other')
                c[(k,'solved' if r['solved'] else 'failed')]+=1
                if uses and not parse and not r['solved']: ex.append(r['task'])
    print(model,dict(c),ex)
