import sys, os, json, statistics
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import s_lib as L
rows,d=L.load()
out={}
for (m,arm),D in sorted(d.items()):
    if arm in ('pol_noexp','pol_forcectl'): continue
    rs=list(D.values()); tot=sum(r['bill'] for r in rs)
    cap=[r for r in rs if r['klass']=='capped']; ps=[r for r in rs if r['klass']=='policy_stop']
    top=sorted((r['bill'] for r in rs),reverse=True)
    out[f'{m}/{arm}']={'n':len(rs),'success':round(sum(r['success'] for r in rs)/len(rs),3),'cap_rate':round(len(cap)/len(rs),3),'share_bill_in_capped':round(sum(r['bill'] for r in cap)/tot,3),
      'mean_bill':round(tot/len(rs)),'mean_bill_capped':round(statistics.mean(r['bill'] for r in cap)) if cap else None,'median_bill':round(statistics.median(r['bill'] for r in rs)),
      'top5pct_share_of_bill':round(sum(top[:max(1,len(top)//20)])/tot,3),'policy_stop_rate':round(len(ps)/len(rs),3)}
    print(m,arm,out[f'{m}/{arm}'])
json.dump(out,open(os.path.join(L.HERE,'tail_share.json'),'w'),indent=1)
