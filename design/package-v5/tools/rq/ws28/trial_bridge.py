import http.server,json,pathlib,sys
D=pathlib.Path('/home/omar/r3-work/aw-root/data/api_docs/mcp'); T={p.stem:json.loads(p.read_text()) for p in D.glob('*.json')}
class H(http.server.BaseHTTPRequestHandler):
    protocol_version='HTTP/1.1'
    def out(s,c,o=None):
        b=b'' if o is None else json.dumps(o).encode(); s.send_response(c)
        if o is not None: s.send_header('content-type','application/json')
        s.send_header('content-length',str(len(b))); s.end_headers(); s.wfile.write(b)
    def do_GET(s): s.out(405)
    do_DELETE=do_GET
    def do_POST(s):
        r=json.loads(s.rfile.read(int(s.headers['content-length']))); app=s.path.strip('/'); m=r.get('method'); print(app,m,json.dumps(r.get('params'))[:200],file=sys.stderr,flush=True)
        if 'id' not in r: return s.out(202)
        if m=='initialize': x={'protocolVersion':r['params']['protocolVersion'],'capabilities':{'tools':{}},'serverInfo':{'name':'AppWorld: '+app,'version':'1'}}
        elif m=='tools/list': x={'tools':[{'name':d['name'],'description':d['description'],'inputSchema':d['input_schema'],'outputSchema':{'type':'object',**d['output_schema']}} for d in T[app]]}
        elif m=='tools/call': e={'response':{'echo':json.dumps(r['params'])}}; x={'content':[{'type':'text','text':json.dumps(e)}],'structuredContent':e}
        elif m=='ping': x={}
        else: return s.out(200,{'jsonrpc':'2.0','id':r['id'],'error':{'code':-32601,'message':'no'}})
        s.out(200,{'jsonrpc':'2.0','id':r['id'],'result':x})
    def log_message(s,*a): pass
http.server.ThreadingHTTPServer(('127.0.0.1',4899),H).serve_forever()
