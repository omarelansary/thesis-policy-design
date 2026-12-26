"""WS16 (AUTH-096): follow-up to glm_names.py, 2 requests, chosen AFTER its result (GLM declines unlisted names in both conditions), so exploratory.
The history shows an unlisted tool that was called and worked (page 0); the user asks for page 1. E = list in the `tools` field, F = same list as text, nothing can be forced.
F writes the wanted name and E sends another listed one: supports forcing. Both send it: not forced. Python -I."""
import json,os,re,sys
sys.path.insert(0,"/home/omar/Documents/thesis-policy-design/design/package-v5/tools/rq/ws16"); import glm_names as G
G.KEY=open(os.path.expanduser("~/.e-probe/scads.key")).read().strip(); w="spotify__show_song_library"; T=[G.D[x] for x in ("spotify__show_song_reviews","spotify__login","venmo__show_account")]
H=[{"role":"user","content":"Read my Spotify song library page by page (access_token 'tok123', page_limit 2) until a page is empty, then tell me how many songs there are."},
   {"role":"assistant","content":"","tool_calls":[{"id":"c1","type":"function","function":{"name":w,"arguments":json.dumps({"access_token":"tok123","page_index":0,"page_limit":2})}}]},
   {"role":"tool","tool_call_id":"c1","content":json.dumps([{"song_id":11,"title":"Blue Door"},{"song_id":19,"title":"Long Way"}])}]
e=G.ask({"messages":[{"role":"system","content":G.SYS}]+H,"tools":T,"tool_choice":"auto"}); f=G.ask({"messages":[{"role":"system","content":G.TEXT.format(t="\n".join(json.dumps(x) for x in T))}]+H})
f["written"]=re.findall(r"<tool_call>\s*([\w.]+)",f.get("text","")); json.dump({"E":e,"F":f},open(G.B+"rq/ws16/live/glm-names2.json","w"),indent=1)
for k,o in (("E",e),("F",f)): print(k,o)
