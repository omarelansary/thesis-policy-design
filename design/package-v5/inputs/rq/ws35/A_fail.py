import sys,glob,re
R='/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/pilot/local/'
folder,task=sys.argv[1],sys.argv[2]
p=glob.glob(R+folder+'/experiments/outputs/*/tasks/'+task+'/evaluation/report.md')[0]
t=open(p).read()
i=t.find('Fails')
print(t[i:i+int(sys.argv[3]) if len(sys.argv)>3 else i+1800])
