import sys,re
R='/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/pilot/local/'
folder,task=sys.argv[1],sys.argv[2]
cl=int(sys.argv[3]) if len(sys.argv)>3 else 700
ol=int(sys.argv[4]) if len(sys.argv)>4 else 300
import glob
p=glob.glob(R+folder+'/experiments/outputs/*/tasks/'+task+'/logs/environment_io.md')[0]
t=open(p).read()
parts=re.split(r'### Environment Interaction (\d+)\n-+\n',t)
for i in range(1,len(parts),2):
    body=parts[i+1]
    m=re.match(r'\s*```python\n(.*?)\n```\n(.*)',body,re.S)
    if m: code,out=m.group(1),m.group(2)
    else: code,out=body,''
    print('--- step',parts[i]); print('CODE:',code[:cl]); print('OUT:',out.strip()[:ol].replace('\n',' '))
