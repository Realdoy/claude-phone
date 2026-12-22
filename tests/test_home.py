"""Home Assistant proxy: broad light commands are stopped, keys are checked. Runs inside the image."""
import json,os,sys,threading,time,urllib.request,urllib.error
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
sys.path.insert(0,os.environ.get('APP','/app')); bad=[]
os.environ.update(HA_URL='http://127.0.0.1:8291/x',HA_TOKEN='geheim',API_PORT='8292',API_BIND='0.0.0.0',API_TOKEN='t'*32); import phone
got=[]; mode='ok'
class F(BaseHTTPRequestHandler):
    def do_POST(s):
        b=s.rfile.read(int(s.headers['Content-Length'])); got.append((json.loads(b),s.headers.get('Authorization'),s.headers.get('Mcp-Session-Id')))
        s.send_response(401 if mode=='bad' else 200); s.send_header('Content-Type','application/json'); s.send_header('Mcp-Session-Id','abc'); s.end_headers(); s.wfile.write(b'{"r":1}')
    def log_message(s,*a): pass
srv=ThreadingHTTPServer(('127.0.0.1',8291),F); threading.Thread(target=srv.serve_forever,daemon=True).start(); threading.Thread(target=phone.serve,args=(None,),daemon=True).start(); time.sleep(.5)
def post(name,args,key=phone.HOME_KEY,host='127.0.0.1'):
    b=json.dumps({"jsonrpc":"2.0","id":1,"method":"tools/call","params":{"name":name,"arguments":args}}).encode()
    q=urllib.request.Request(f'http://{host}:8292/home',b,{'Authorization':'Bearer '+key,'Content-Type':'application/json','Mcp-Session-Id':'s1'})
    try: r=urllib.request.urlopen(q,timeout=5); return r.status,r.headers.get('Mcp-Session-Id'),r.read().decode()[:60]
    except urllib.error.HTTPError as e: return e.code,None,''
def t(label,want_sent,*a,**k):
    n=len(got); r=post(*a,**k); s=len(got)>n; bad.extend([label]*(s!=want_sent)); print('ok  ' if s==want_sent else 'FAIL',label,r[:2])
t('all lights blocked',False,'HassTurnOff',{'domain':['light']}); t('room blocked',False,'HassTurnOff',{'area':'Office'}); t('nothing given blocked',False,'HassTurnOn',{})
t('all brightness blocked',False,'HassLightSet',{'area':'Office','brightness':10}); t('empty name blocked',False,'HassTurnOff',{'name':' ','area':'Office'})
t('one lamp passes',True,'HassTurnOff',{'name':'1'}); t('one segment passes',True,'HassLightSet',{'name':'1 Segment 3'}); t('blinds in a room pass',True,'HassTurnOn',{'area':'Office','domain':['cover']}); t('reading passes',True,'GetLiveContext',{})
print('key and session passed on:',got[-1][1:]==('Bearer geheim','s1'))
t('wrong key refused',False,'GetLiveContext',{},key='x'); ip=os.popen('hostname -I').read().split()[0]; t('other device refused',False,'GetLiveContext',{},host=ip)
mode='bad'; t('Home Assistant says no',True,'GetLiveContext',{}); srv.shutdown(); srv.server_close(); t('Home Assistant is off',False,'GetLiveContext',{}); sys.stdout.flush(); os._exit(bool(bad))
