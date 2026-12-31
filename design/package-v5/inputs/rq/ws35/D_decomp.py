import json
t=json.load(open('table.json'))
P=["prediction","start text once","start text repeated","new text on the way","that text repeated","output","bill","requests"]
def row(sec,k):return [t[sec][k][x] for x in P]
for sec,sfx in (('30 practice tasks',''),('168 test tasks, totals only',', all')):
  print(sec)
  for m in ('ds','gl','gp'):
    v=row(sec,f'{m} version 6{sfx}')
    for a in ('Executor','code-only'):
        e=row(sec,f'{m} {a}{sfx}')
        print(m,a.ljust(9),'minus v6:',' '.join(f'{x:6.1f}' for x in [e[i]-v[i] for i in range(8)]))
  print('cols',P)
