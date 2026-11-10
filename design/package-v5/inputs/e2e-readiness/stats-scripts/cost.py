# per task-run unit costs (recorded): [base(all-tools), policy(subset)] USD
U={'MiniMax-M3 (GMICloud, 469 tools, reasoning on)':(0.0538,0.0227),   # R3-B repeat runs: (3.041+3.091)/2/57 ; (1.386+1.200)/2/57
   'GLM-5.3 (GMICloud-priced, 469 tools)':(0.1857,0.1232),            # ASSESSMENT 2.2 : 10.58/57, 7.02/57
   'gpt-5-mini (128 tools)':(0.0160,0.0150),                          # RESULTS-P2-MAIN table cost/task all=0.016; drop 0.013
   'gpt-5.4-mini (128 tools)':(0.0360,0.0320)}
designs={'Small: 57 dev, 2 arms, 1 model, r=2':(57,2,1,2),
         'Medium: 147 (dev+train), 3 arms, 2 models, r=2':(147,3,2,2),
         'Large: 315 (dev+train+test-normal), 4 arms, 2 models, r=3':(315,4,2,3)}
mods={'Small: 57 dev, 2 arms, 1 model, r=2':['MiniMax-M3 (GMICloud, 469 tools, reasoning on)'],
}
import itertools
sel={'low':['MiniMax-M3 (GMICloud, 469 tools, reasoning on)','gpt-5-mini (128 tools)'],'high':['GLM-5.3 (GMICloud-priced, 469 tools)','gpt-5.4-mini (128 tools)']}
for name,(N,A,M,r) in designs.items():
    out={}
    for lab,ms in sel.items():
        ms=ms[:M]
        tot_low=tot_high=0
        for m in ms:
            b,p=U[m]
            tot_low+=N*r*(b+(A-1)*p)          # policy-like arms cost p each
            tot_high+=N*r*(b+(A-1)*(b+p)/2)   # [S] extra arms cost midway (search/memory/summary overheads)
        out[lab]=(tot_low,tot_high)
    print(name,'task-runs',N*A*M*r)
    for lab,(l,h) in out.items(): print(f'   {lab} model set {sel[lab][:M]}: ${l:,.0f} to ${h:,.0f}')
