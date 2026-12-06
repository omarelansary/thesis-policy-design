import os,datetime,sys
R='/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/pilot/local/runs-scads/'
start=datetime.datetime(2026,12,5,21,0).timestamp()
newest={}
for t in sorted(os.listdir(R)):
    if t.startswith(('d1-ds','d2-ds')):
        m=0;f=None;n=0
        for root,ds,fs in os.walk(R+t):
            for x in fs+ds:
                p=os.path.join(root,x)
                mt=os.lstat(p).st_mtime
                if mt>m: m=mt;f=p
                if mt>=start: n+=1
        newest[t]=(datetime.datetime.fromtimestamp(m).isoformat(),n)
for t,v in newest.items(): print(t,v)
print('A0 first tag mtime',datetime.datetime.fromtimestamp(os.lstat(R+'h0-ds-h-smoke').st_mtime))
