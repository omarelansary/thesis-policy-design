import sys; sys.dont_write_bytecode=True
sys.path.insert(0,"/tmp/claude-1000/s/917952554576/scratchpad/mp/m3b")
from analysis_lib import *
for lab,rs in cfgrows():
    print(lab, "gate70c2 cov %.3f seeded %.2f | gate35 s %.2f gate50 s %.2f | task s %.2f cov %.3f P2@task cov %.3f | gate70c2 P2@ cov %.3f"%(
      hcell(rs,"own_gate70c2|3","cov")[0],hcell(rs,"own_gate70c2|3","seeded")[0],hcell(rs,"own_gate35|3","seeded")[0],hcell(rs,"own_gate50|3","seeded")[0],
      hcell(rs,"own_task|3","seeded")[0],hcell(rs,"own_task|3","cov")[0],hcell(rs,"P2@own_task|3","cov")[0],hcell(rs,"P2@own_gate70c2|3","cov")[0]))
# range of oracle credit
