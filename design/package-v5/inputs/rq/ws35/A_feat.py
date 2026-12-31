import re,glob,json,collections,sys
R='/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/pilot/local/'
d=json.load(open('/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/rq/ws35/runs.json'))
WRITE=re.compile(r'apis\.\w+\.(create_|add_|send_|update_|delete_|remove_|play_|like_|unlike_|follow_|unfollow_|download_|review_|rename|move_|write|put|post_|approve_|deny_|request_|mark_|set_|queue|skip|pause|next_|previous_|cancel|reset|terminate|upload|copy|make_)\w*\(')
READ=re.compile(r'apis\.(?!api_docs)(?!supervisor)\w+\.(show_|search_|get_)\w*\(')
def steps(folder,task):
    p=glob.glob(R+folder+'/experiments/outputs/*/tasks/'+task+'/logs/environment_io.md')
    if not p: return []
    t=open(p[0]).read()
    parts=re.split(r'### Environment Interaction (\d+)\n-+\n',t)
    out=[]
    for i in range(1,len(parts),2):
        body=parts[i+1]
        mm=re.match(r'\s*```python\n(.*?)\n```\n(.*)',body,re.S)
        code,o=(mm.group(1),mm.group(2)) if mm else (body,'')
        out.append((int(parts[i]),code,o))
    return out
def feats(folder,task):
    st=steps(folder,task)
    f={}
    code_all='\n'.join(c for _,c,_ in st)
    f['sysclock']=bool(re.search(r'datetime\.(datetime\.)?(now|today)|date\.today|time\.time\(\)',code_all)) and not re.search(r'get_current_date_and_time',code_all)
    f['assume']=bool(re.search(r'#.*assum|first (result|match)|\[0\]\[|\)\[0\]',code_all,re.I))
    f['empty']=sum(1 for _,c,o in st if 'No code available' in o)
    f['nsteps']=len(st)
    # first write step
    fw=None
    for n,c,o in st:
        if WRITE.search(c): fw=(n,c,o);break
    f['write_step']=fw[0] if fw else None
    f['write_with_read']=bool(fw and READ.search(fw[1]))
    # write step printing anything?
    f['write_step_prints']=bool(fw and re.search(r'print\(',fw[1]))
    # number of steps with execution failed
    f['failed_exec']=sum(1 for _,c,o in st if 'Execution failed' in o)
    # number of read-calls (non docs) before first write in earlier steps
    f['prior_read_steps']=sum(1 for n,c,o in st if fw and n<fw[0] and READ.search(c))
    return f
if __name__=='__main__':
    S,model=sys.argv[1],sys.argv[2]
    rows=[r for r in d if r['set']==S and r['model']==model and r['agent']=='ODFuse']
    tab=[]
    for r in rows:
        f=feats(r['folder'],r['task']); f['solved']=r['solved']; f['task']=r['task']; tab.append(f)
    json.dump(tab,open('/tmp/claude-1000/s/381466899023/scratchpad/feat_%s_%s.json'%(model,S),'w'))
    for key in ['sysclock','assume','write_with_read','write_step_prints']:
        a=[x for x in tab if x[key]]; b=[x for x in tab if not x[key] and x['write_step'] is not None or (key in('sysclock','assume') and not x[key])]
        print(model,key,'n=',len(a),'solved',sum(x['solved'] for x in a),'| not:',len(b),'solved',sum(x['solved'] for x in b))
    print('empty-response runs',sum(1 for x in tab if x['empty']),'solved among',sum(x['solved'] for x in tab if x['empty']))
    print('mean prior_read_steps solved/failed',sum(x['prior_read_steps'] for x in tab if x['solved'])/max(1,sum(1 for x in tab if x['solved'])),sum(x['prior_read_steps'] for x in tab if not x['solved'])/max(1,sum(1 for x in tab if not x['solved'])))
