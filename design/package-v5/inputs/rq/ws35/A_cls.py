import sys,glob,re,json,collections
R='/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/pilot/local/'
d=json.load(open('/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/rq/ws35/runs.json'))
ans=set(json.load(open('/tmp/claude-1000/s/381466899023/scratchpad/ans_tasks.json')))
def classify(folder,t):
    p=glob.glob(R+folder+'/experiments/outputs/*/tasks/'+t+'/evaluation/report.md')
    if not p: return 'noreport'
    txt=open(p[0]).read(); i=txt.find('Fails')
    if i<0: return 'nofail'
    blocks=re.findall(r'AssertionError:(.*?)(?=\n>> |\Z)',txt[i:],re.S)
    b=' '.join(re.sub(r'\s+',' ',x) for x in blocks)
    if t in ans:
        return 'answer-wrong'
    if re.search(r'(^| )(set\(\)|\[\]) ==',b) or 'allow_left_empty=False, but left operand is empty' in b:
        return 'did nothing (empty vs expected)'
    L='In left but not right' in b; Rr='In right but not left' in b
    if L and Rr: return 'wrong set (extra and missing)'
    if L: return 'extra items only'
    if Rr: return 'missing items only'
    return 'other'
if __name__=='__main__':
    S,model=sys.argv[1:3]
    for agent in ['ODFuse','version 6']:
        c=collections.Counter(); ex=collections.defaultdict(list)
        for r in d:
            if r['set']==S and r['model']==model and r['agent']==agent and not r['solved']:
                k=classify(r['folder'],r['task']); c[k]+=1; ex[k].append(r['task'])
        print(agent,dict(c))
        for k,v in ex.items(): print('   ',k,sorted(v))
