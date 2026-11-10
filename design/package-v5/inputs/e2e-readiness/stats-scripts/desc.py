import json,statistics as st
D=json.load(open('data.json'))
def flat(D):
    for ds,d in D.items():
        for k,v in d.items():
            if isinstance(next(iter(v.values())),list): yield ds,k,v
            else:
                for k2,v2 in v.items(): yield ds,k+'/'+k2,v2
for ds,k,v in flat(D):
    c=[a[1] for a in v.values()]; n=[a[2] for a in v.values()]; s=[a[0] for a in v.values()]
    cap=[x>=48 for x in n]
    tot=sum(c); srt=sorted(c,reverse=True); top=sum(srt[:max(1,round(0.1*len(c)))])/tot
    capc=sum(x for x,f in zip(c,cap) if f); ncap=sum(cap)
    cs=[x for x,f in zip(s,cap) if f]
    print(f"{ds:11s}{k:32s} n={len(c):2d} succ={sum(s)/len(s):.2f} mean={tot/len(c):.4f} CV={st.stdev(c)/st.mean(c):.2f} med={st.median(c):.4f} max/med={max(c)/st.median(c):.1f} top10%={top:.2f} capped={ncap} capshare={capc/tot:.2f} callsmed={st.median(n):.0f} max={max(n)} cappedsucc={sum(cs)}/{len(cs)}")
