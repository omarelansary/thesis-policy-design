import sys; sys.path.insert(0,'/tmp/claude-1000/s/323883559803/scratchpad/estimand')
sys.dont_write_bytecode=True
from cells import *
for c in a0_cells():
    S=stats(c,c['tasks']); print(c['label'],len(c['tasks']),{k:round(v,3) for k,v in S.items()}, 'capped',sum(c['cap'].values()))
for c in csv_cells():
    S=stats(c,c['tasks']); print(c['label'],len(c['tasks']),{k:round(v,3) for k,v in S.items()}, 'capped',sum(c['cap'].values()))
