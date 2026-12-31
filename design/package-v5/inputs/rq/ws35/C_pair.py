import json, collections, statistics as S
D="/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/rq/ws35/"
R=json.load(open(D+"runs.json"))+json.load(open(D+"C_lean.json"))
def pick(sets,agent): 
    d={}
    for r in R:
        if r["set"] in sets and r["agent"]==agent:
            k=(r["model"],r["task"]); d.setdefault(k,[]).append(r)
    return d
P={}
P["108"]=(pick({"runs-ws32"},"v5 + programs"),pick({"runs-ws33"},"version 6"))
P["30"]=(pick({"runs-ws24"},"v5 + programs"),pick({"runs-ws31"},"version 6"))
L=pick({"runs-ws31"},"m7_lean")
PN=["pred","start1","startrep","new","newrep","out"]
if __name__=="__main__":
  for k,(a,b) in P.items():
    print(k,len(a),len(b),collections.Counter(len(v) for v in a.values()),collections.Counter(len(v) for v in b.values()))
  print(len(L),collections.Counter(len(v) for v in L.values()))
  for k,(a,b) in P.items():
   for m in ("ds","gl","gp"):
    for kind in ("first","later","all"):
      ks=[x for x in a if x[0]==m and x in b and (kind=="all" or (x[1].endswith("_1")==(kind=="first")))]
      def av(d,f): return sum(f(d[x][0]) for x in ks)/len(ks)
      row=[av(a,lambda r:r["bill"]),av(b,lambda r:r["bill"])]
      parts=[av(b,lambda r,i=i:r["parts"][i])-av(a,lambda r,i=i:r["parts"][i]) for i in range(6)]
      print(k,m,kind,len(ks),"v5p %.1f v6 %.1f diff %.1f (%.0f%%)"%(row[0],row[1],row[1]-row[0],100*(row[1]/row[0]-1)),"parts d:",[round(p,1) for p in parts],"req %.1f->%.1f"%(av(a,lambda r:r["requests"]),av(b,lambda r:r["requests"])),"solved",sum(a[x][0]["solved"] for x in ks),sum(b[x][0]["solved"] for x in ks))
