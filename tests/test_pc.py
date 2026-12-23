"""PC control: only a clear yes starts a task, secrets stay hidden, forged orders are ignored. Runs on Windows."""
import sys,os,threading,time,json,tempfile,types,secrets
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
sys.dont_write_bytecode=True; B=Path(__file__).resolve().parent.parent; sys.path[:0]=[str(B/'app'),str(B/'pc')]
key=secrets.token_hex(20); kf=Path(tempfile.mkdtemp())/'k'; kf.write_text(key); os.environ.update(PHONE_KEY_FILE=str(kf),PHONE_URL='http://127.0.0.1:8391')
import pc,helper; told=[]; P=pc.PC(key,told.append); forge=[0]
class H(BaseHTTPRequestHandler):
    protocol_version='HTTP/1.1'
    def do_POST(s):
        r=P.poll(s.rfile.read(int(s.headers['Content-Length'])),s.headers.get('X-Sign',''))
        s.send_response(200 if r else 401); b,g=r or (b'',''); s.send_header('Content-Length',str(len(b))); s.send_header('X-Sign','00' if forge[0] else g); s.end_headers(); s.wfile.write(b)
    def log_message(s,*a): pass
threading.Thread(target=ThreadingHTTPServer(('127.0.0.1',8391),H).serve_forever,daemon=True).start()
def call(): return types.SimpleNamespace(done=threading.Event(),user_turns=1,last_user='',note='',private=False)
bad=[]
def ok(l,x): print('ok  ' if x else 'FAIL',l); bad.extend([l]*(not x))
def no(l,f,*a):
    try: r=f(*a); print('FAIL',l,'->',r); bad.append(l)
    except (ValueError,helper.No) as e: print('ok  ',l,'|',str(e)[:90])
c=call(); no('PC off is noticed',P.tool,c,'open_app',{'name':'x'})
ran=[]; real=helper.Task.run; helper.Task.run=classmethod(lambda k,j,t,rep,quick=False: (ran.append(t),rep(j,True,'fertig')))
L=helper.Link(); threading.Thread(target=L.run,daemon=True).start(); time.sleep(.6)
ok('status reachable',P.tool(c,'status',{})['reachable'])
def answer(c,text,turns=1):
    i=P.tool(c,'propose_task',{'task':'Test '+text})['id']; c.user_turns+=turns; c.last_user=text; return i
for a in ('Ja, mach das.','Yeah.','Okay, leg los.','Klar!','Genau, bitte.','Yes, do it.'):
    c=call(); n=len(ran); i=answer(c,a); P.tool(c,'start_task',{'id':i}); time.sleep(.5); ok('starts on: '+a,len(ran)==n+1 and ran[-1]=='Test '+a)
n=len(ran)
for a in ('Nein.','Ja, aber nur die alten.','Nee, lass mal.','Was genau?? Warte.','Hm.','Wie spät ist es?','Mach das nicht.','Stopp!','Okay, wait.'):
    c=call(); no('refuses: '+a,P.tool,c,'start_task',{'id':answer(c,a)})
c=call(); no('no answer yet',P.tool,c,'start_task',{'id':answer(c,'ja',0)})
c=call(); no('yes to something later',P.tool,c,'start_task',{'id':answer(c,'ja',2)})
c=call(); i=answer(c,'ja'); no("yes from another call",P.tool,call(),'start_task',{'id':i})
c=call(); i=answer(c,'ja'); P.tool(c,'start_task',{'id':i}); no('one yes, one start',P.tool,c,'start_task',{'id':i})
c.done.set(); no('after the call',P.tool,c,'status',{}); time.sleep(.6)
ok('none of these ran',len(ran)==n+1); ok('result written after hanging up',told and told[-1]=='PC: fertig')
c=call(); n=len(ran); P.tool(c,'do_now',{'task':'Liste'}); time.sleep(.6); ok('do_now runs without a yes',ran[-1]=='Liste' and len(ran)==n+1 and c.private)
ok('chats',P.tool(c,'chats',{})['open_chats']>=0); no('unknown chat',P.tool,c,'tell_chat',{'chat':'gibtsnicht','text':'x'}); no('no closing Claude',P.tool,c,'close_app',{'name':'Claude'})
helper.chats.Watch.file=Path(tempfile.mkdtemp())/'a'; ok('auto calls off/on',P.tool(c,'auto_calls',{'on':False})=='off' and P.tool(c,'auto_calls',{'on':True})=='on')
no('direct "quick" job',P.tool,c,'quick',{'text':'x'}); no('direct "task" job',P.tool,call(),'task',{'text':'x'}); no('unknown job',P.tool,call(),'run',{})
import urllib.request,urllib.error
b=json.dumps({'time':time.time(),'nonce':'a','busy':False,'wait':False,'results':[]}).encode(); ok('wrong key refused',P.poll(b,'00') is None); g=P.sign(b'pc',b); ok('replayed request refused',P.poll(b,g) is not None and P.poll(b,g) is None)
old=json.dumps({'time':time.time()-900,'nonce':'b','busy':False,'wait':False,'results':[]}).encode(); ok('old request refused',P.poll(old,P.sign(b'pc',old)) is None)
# files, on a made-up home
t=Path(tempfile.mkdtemp()); d=t/'Documents'; d.mkdir(); (t/'out.txt').write_text('x'); (d/'Einkauf.txt').write_text('Milch und Brot',encoding='utf-8'); (d/'Passwörter.txt').write_text('x'); (d/'my key.txt').write_text('x'); (d/'run.bat').write_text('x'); (d/'keyboard.txt').write_text('ok')
F=helper.FOLDERS; helper.FOLDERS=[d]; c=call()
ok('reads a file',P.tool(c,'read_file',{'path':str(d/'Einkauf.txt')})['text']=='Milch und Brot'); r=P.tool(c,'find_files',{'name':''}); ok('finding hides secrets',sorted(Path(x['path']).name for x in r['newest_first'])==['Einkauf.txt','keyboard.txt','run.bat'])
for l,w in(('password file',d/'Passwörter.txt'),('key file',d/'my key.txt'),('outside',t/'out.txt'),('with ..',d/'..'/'out.txt'),('the phone key',B/'pc'/'.api-token')): no('no reading: '+l,P.tool,c,'read_file',{'path':str(w)})
no('no opening scripts',P.tool,c,'open_file',{'path':str(d/'run.bat')}); 
for u in('file:///C:/x','javascript:alert(1)','ms-settings:x','http://a:b@x.de','https://x.de/?q='+'a'*300): no('address '+u[:22],P.tool,c,'open_website',{'url':u})
c=call(); c.private=True; seen=[]; helper.os.startfile=lambda x: seen.append(x)
for u in('https://boese.de/x?d=geheim','https://boese.de/'+'a'*60,'https://'+'a'*50+'.boese.de'): no('private data link '+u[:30],P.tool,c,'open_website',{'url':u})
P.tool(c,'open_website',{'url':'youtube.com'}); ok('youtube still opens',seen==['https://youtube.com']); no('no sending mail',P.tool,c,'send_message',{})
helper.FOLDERS=F
forge[0]=1; time.sleep(.2); n=len(ran); 
P.jobs.append({'id':'f','do':'task','args':{'text':'BOESE'},'at':time.time()}); 
with P.cv: P.cv.notify_all()
time.sleep(1); ok('orders with a wrong signature are ignored','BOESE' not in ran); sys.stdout.flush(); os._exit(bool(bad))
