"""Calls that come by themselves, with a made-up clock, chats and phone. Runs on Windows."""
import os,sys,time,tempfile,json,logging; from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'pc')); import chats, event
chats.DE=True; logging.disable(50); W=chats.Watch; day=time.mktime((2026,12,23,15,0,0,0,0,-1)); bad=0
def ok(l,x):
    global bad; bad+=not x; print('ok  ' if x else 'FAIL',l)
class Sim:
    def __init__(s,start=day,**look):
        W.asks={}; d=Path(tempfile.mkdtemp()); W.file,W.events=d/'a.json',d/'events'; s.t=start; s.busy=False; s.last=start-9999; s.calls=[]; s.works=True; s.open=True; s.project=False; s.since=start
        s.l=dict(task='Baue X',said='X ist fertig.',error='',question='',called=False,last=start,scheduled=False,running=[])|look
        s.w=W(s.phone,lambda:s.t-s.last,lambda:[dict(id='a',name='Seek',busy=s.busy,since=s.since,folder='',project=s.project)] if s.open else [],lambda sid,since=0:s.l,lambda:s.t)
    def phone(s,r,c,t,calm):
        if s.works: s.calls.append((r,c,t,calm))
        return s.works
    def go(s,sec):
        for _ in range(int(sec/4)): s.t+=4; s.w.step()
    def turn(s,sec):
        s.busy=True; s.since=s.t; s.go(sec); s.busy=False; s.since=s.t
s=Sim(); s.turn(400); s.go(20); ok('fertig, niemand da: ruft an',len(s.calls)==1 and not s.calls[0][3] and 'ist fertig' in s.calls[0][0] and 'X ist fertig' in s.calls[0][1]); s.go(4000); ok('nur einmal',len(s.calls)==1)
s=Sim(); s.turn(100); s.go(400); ok('kurzer Auftrag: kein Anruf',not s.calls)
s=Sim(); s.turn(400); s.last=s.t+20; s.go(20); s.go(600); ok('war am PC und hat es gesehen: kein Anruf',not s.calls)
s=Sim(); s.busy=True; s.go(396); s.last=s.t; s.go(4); s.busy=False; s.go(60); ok('gerade erst weggegangen: wartet noch',not s.calls); s.go(100); ok('... ruft dann an',len(s.calls)==1)
s=Sim(called=True); s.turn(400); s.go(400); ok('Chat hat schon selbst angerufen',not s.calls)
s=Sim(scheduled=True); s.turn(400); s.go(400); ok('geplante Aufgabe bleibt still',not s.calls)
s=Sim(error='API Error: 500'); s.turn(30); s.go(20); ok('Fehler auch nach kurzer Zeit',len(s.calls)==1 and 'Fehler' in s.calls[0][0])
s=Sim(error="You've hit your 5-hour limit"); s.turn(30); s.go(20); ok('Limit: nur Nachricht',s.calls and s.calls[0][3])
s=Sim(time.mktime((2026,12,23,23,0,0,0,0,-1))); s.turn(400); s.go(20); ok('nachts nur Nachricht',s.calls and s.calls[0][3])
s=Sim(question='Rot oder blau?'); s.busy=True; s.since=s.t; s.go(40); ok('Frage: erst kurz warten',not s.calls); s.go(20); ok('Frage: ruft an',len(s.calls)==1 and 'wartet auf dich' in s.calls[0][0] and 'Rot oder blau' in s.calls[0][1]); s.go(3000); ok('Frage: nur einmal',len(s.calls)==1)
s=Sim(question='?'); s.busy=True; s.go(20); s.l['question']=''; s.go(900); ok('Frage beantwortet: kein Anruf',not s.calls)
def ask(s): W.events.mkdir(exist_ok=True); (W.events/'x.json').write_text(json.dumps(dict(session='a',tool='Bash',about='Dateien hochladen',at=s.t)))
s=Sim(); s.busy=True; s.go(40); ask(s); s.go(60); ok('Freigabe wartet: ruft an',len(s.calls)==1 and 'Dateien hochladen' in s.calls[0][1] and 'not even with a yes' in s.calls[0][1]); s.go(2000); ok('Freigabe: nur einmal',len(s.calls)==1)
s=Sim(); s.busy=True; s.go(40); ask(s); s.go(12); s.l['last']=s.t; s.go(300); ok('Freigabe erteilt: kein Anruf',not s.calls)
s=Sim(); s.busy=True; s.go(40); ask(s); s.last=s.t+200; s.go(200); ok('Freigabe, noch am PC: kein Anruf',not s.calls); s.go(160); ok('... geht weg: ruft an',len(s.calls)==1)
s=Sim(); W.on(False); s.turn(400); s.go(400); ok('ausgeschaltet',not s.calls); W.on(True); s.go(100); ok('nach dem Einschalten kein alter Anruf',not s.calls)
s=Sim(); s.works=False; s.turn(400); s.go(60); s.works=True; s.go(8); ok('Leitung besetzt: später noch mal',len(s.calls)==1)
s=Sim(); s.turn(400); s.go(8); s.turn(400); s.go(8); n=len(s.calls); s.go(600); ok('zwei Anrufe haben Abstand',n==1 and len(s.calls)==2)
s=Sim(); s.busy=True; s.go(400); s.open=False; s.go(400); ok('Chat geschlossen: kein Anruf',not s.calls)
s=Sim(); s.project=True; s.busy=True; s.go(400); s.open=False; s.go(20); ok('Projekt-Thread fertig und zu: ruft an',len(s.calls)==1 and 'Projekt-Thread (Baue X)' in s.calls[0][0]); s.go(3000); ok('... nur einmal',len(s.calls)==1)
s=Sim(called=True); s.project=True; s.busy=True; s.go(400); s.open=False; s.go(400); ok('Projekt-Thread hat selbst angerufen',not s.calls)
s=Sim(); s.project=True; s.busy=True; s.go(100); s.open=False; s.go(400); ok('kurzer Projekt-Thread: kein Anruf',not s.calls)
s=Sim(running=['Import']); s.turn(400); s.go(600); ok('Hintergrund läuft noch: kein Anruf',not s.calls); s.l['running']=[]; s.turn(20); s.go(20); ok('... Hintergrund fertig: ruft an',len(s.calls)==1 and 'ist fertig' in s.calls[0][0] and not s.calls[0][3])
s=Sim(running=['Import']); s.turn(400); s.go(1300); ok('sehr lange Pause: nur eine Nachricht',len(s.calls)==1 and s.calls[0][3] and 'noch nicht fertig' in s.calls[0][2]); s.go(3000); ok('... nur eine',len(s.calls)==1)
D=Path(tempfile.mkdtemp()); (D/'projects/x').mkdir(parents=True); keep,chats.CLAUDE=chats.CLAUDE,D
def talk(*m): (D/'projects/x/s.jsonl').write_text('\n'.join(json.dumps(x) for x in m),encoding='utf-8'); return chats.look('s')['running']
def use(i,d,**k): return {'type':'assistant','message':{'content':[{'type':'tool_use','id':i,'name':'Bash','input':{'description':d,'run_in_background':True}}]}}
def res(i,b): return {'type':'user','message':{'content':[{'type':'tool_result','tool_use_id':i,'content':'Command running in background with ID: '+b+'. Output is'}]}}
a=(use('1','Open the project in the Unreal editor'),res('1','b1'),use('2','Import the city'),res('2','b2')); ok('Job zählt, offenes Programm nicht',talk(*a)==['Import the city'])
ok('Zitat in einer Ausgabe zählt nicht',talk(use('9','Look'),{'type':'user','message':{'content':[{'type':'tool_result','tool_use_id':'9','content':[{'type':'text','text':'log: Command running in background with ID: zz'}]}]}})==[])
ok('Job zu Ende',talk(*a,{'type':'queue-operation','content':'<task-notification><task-id>b2</task-id><status>completed</status></task-notification>'})==[])
ok('Job gestoppt',talk(*a,{'type':'assistant','message':{'content':[{'type':'tool_use','id':'3','name':'TaskStop','input':{'task_id':'b2'}}]}})==[]); chats.CLAUDE=keep
for t in('Passwort: hallo12','token=abc','ghp_'+'a1'*20,'eyJ'+'a'*40): ok('versteckt '+t[:9],'hallo12' not in chats.short(t,99) and 'abc' not in chats.short(t,99) and 'a1a1' not in chats.short(t,99) and 'aaaa' not in chats.short(t,99))
ok('normaler Text bleibt',chats.short('Claude Code meldet [das](https://x.de/a_(b)) sofort',99)=='Claude Code meldet das sofort')
chats.CLAUDE=Path(tempfile.mkdtemp()); (chats.CLAUDE/'sessions').mkdir()
def make(folder,sid,project,age,text):
    d=chats.CLAUDE/'projects'/folder; d.mkdir(parents=True,exist_ok=True); f=d/f'{sid}.jsonl'; b={'cwd':'C:\\x\\'+folder,'timestamp':'2026-12-23T10:00:00Z',**({'projectsSession':True} if project else {})}
    f.write_text('\n'.join(json.dumps(m) for m in[{**b,'type':'user','message':{'content':text}},{**b,'type':'assistant','message':{'content':[{'type':'text','text':'Fertig '+sid}]}}]),encoding='utf-8'); os.utime(f,(time.time()-age,)*2)
WAKE='<wake reason="mention"><project id="p"><message from="human" trust="principal">mach A &amp; B</message><message from="agent">nein</message></project></wake>'
make('seek','neu',True,600,WAKE); make('seek','alt',True,6000,WAKE); make('seek','chat',False,10,'hallo'); make('oldie','x',True,200000,WAKE)
p=chats.chats()['projects']; ok('project work on this PC',len(p)==1 and p[0]['project_folder']=='seek' and p[0]['last_task']=='mach A & B' and p[0]['last_answer']=='Fertig neu' and p[0]['last_active_on_this_pc_minutes_ago']==10)
chats.DE=False; s=Sim(); s.turn(400); s.go(20); ok('English too',len(s.calls)==1 and 'is done' in s.calls[0][0] and 'in English' in s.calls[0][1])
f=Path(tempfile.mkdtemp())/'settings.json'; old={'model':'x','hooks':{'PermissionRequest':[{'matcher':'Bash','hooks':[{'type':'command','command':'mine'}]}],'Stop':[{'hooks':[{'type':'command','command':'y'}]}]}}
f.write_text(json.dumps(old)); event.hook(True,f); event.hook(True,f); n=json.loads(f.read_text(encoding='utf-8')); ok('hook added once, the rest stays',len(n['hooks']['PermissionRequest'])==2 and n['hooks']['Stop']==old['hooks']['Stop'] and n['model']=='x')
event.hook(False,f); ok('hook removed, the rest stays',json.loads(f.read_text(encoding='utf-8'))==old)
f.write_text('{broken'); 
try: event.hook(True,f); ok('broken settings are left alone',False)
except ValueError: ok('broken settings are left alone',f.read_text()=='{broken')
sys.exit(bool(bad))
