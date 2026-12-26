"""The search engine by itself. 1 own name as query: rank  2 what came first at the misses  3 size of names, names+short description  4 near misses: exact, separate reasons"""
import json,re,importlib.util
P="/home/omar/Documents/thesis-policy-design/design/package-v5/"; sp=importlib.util.spec_from_file_location("fs",P+"tools/fixed_surface/fixed_surface.py"); fs=importlib.util.module_from_spec(sp); sp.loader.exec_module(fs)
A=json.load(open(P+"inputs/rq/ws16/live/defs.json")); D={k:v for k,v in A.items() if "__" in k and not k.startswith(("tools__","supervisor__")) and not k.endswith("__login")}; bm=fs.BM25(list(D.values()))
r=[(bm.rank(n).index(n)+1,n) for n in D]; print("own name as query: first",sum(x==1 for x,_ in r),"in top 3",sum(x<=3 for x,_ in r),"of",len(r),"worst",sorted(r)[-6:])
for q,w in (("gmail list threads","gmail__show_inbox_threads"),("gmail search email threads","gmail__show_inbox_threads"),("contact","phone__search_contacts"),("payment card id amazon","amazon__show_payment_cards"),("amazon list payment cards","amazon__show_payment_cards"),("amazon list addresses","amazon__show_addresses"),("gmail inbox threads","gmail__show_thread"),("venmo request money","venmo__create_payment_request"),("gmail","gmail__show_inbox_threads"),("venmo transactions list","venmo__create_transaction"),("amazon remove from cart","amazon__delete_product_from_cart"),("amazon checkout","amazon__place_order"),("current date time","phone__get_current_date_and_time")):
    R=bm.rank(q); print(f"  '{q}' -> {R[:4]} | wanted {w} rank {R.index(w)+1 if w in R else None}")
print("description of the wanted:",[ (n,D[n]["function"]["description"]) for n in("gmail__show_inbox_threads","amazon__show_payment_cards","amazon__place_order","phone__search_contacts")])
app=lambda n:n.split("__")[0]; import collections; S=collections.defaultdict(lambda:[0,0,0])
for n,d in D.items():
    s=S[app(n)]; s[0]+=len(n)+1; s[1]+=len(n)+2+min(60,len(d["function"].get("description",""))); s[2]+=len(json.dumps(d))
print("characters/4 per app: names | names + 60 characters of description | full definitions"); [print("  ",a,[z//4 for z in v]) for a,v in S.items()]; print("   all",[sum(v[i] for v in S.values())//4 for i in range(3)])
