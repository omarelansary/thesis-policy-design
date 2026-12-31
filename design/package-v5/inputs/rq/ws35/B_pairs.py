import json
r=json.load(open('/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/rq/ws35/runs.json'))
r=[x for x in r if x['set']=='runs-ws32']
D={(x['model'],x['agent'],x['task']):x for x in r}
ON='v5 + programs';OFF='v5 + programs, early choice off'
tasks=sorted({k[2] for k in D})
for m in ['ds','gl','gp']:
    onl=[t for t in tasks if D[(m,ON,t)]['solved'] and not D[(m,OFF,t)]['solved']]
    offl=[t for t in tasks if D[(m,OFF,t)]['solved'] and not D[(m,ON,t)]['solved']]
    both0=[t for t in tasks if not D[(m,OFF,t)]['solved'] and not D[(m,ON,t)]['solved']]
    print(m,'only ON',len(onl),'only OFF',len(offl),'both fail',len(both0))
    for t in onl: 
        o=D[(m,OFF,t)]; print('  ONLY-ON ',t,'off:',o['ended'],o['failed checks'],o['counts']['searches'],o['requests'],o['folder'].split('/')[1])
    for t in offl:
        o=D[(m,ON,t)]; print('  ONLY-OFF',t,'on:',o['ended'],o['failed checks'],o['counts']['searches'],o['requests'],o['folder'].split('/')[1])
    print('  both fail',both0)
