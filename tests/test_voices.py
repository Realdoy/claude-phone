"""Other people near the phone: the user's voice counts, theirs doesn't, and the phone answers although they talk on."""
import os,sys
sys.path.insert(0,os.environ.get('APP','/app')); import numpy as np, phone
R=phone.RATE; rec=phone.Recognizer(); v=phone.Supertonic(); vp=phone.VoicePrint(); vp.load=lambda:None; bad=0; rng=np.random.default_rng(1)
def ok(l,x,*more):
    global bad; bad+=not x; print('ok  ' if x else 'FAIL',l,*more,flush=True)
def said(s,who,level=1):
    v.sid=who; a=np.frombuffer(b''.join(v.pcm(s,'de')),np.int16).astype(float); n=int(len(a)*R/v.rate)
    a=np.interp(np.arange(n)*v.rate/R,np.arange(len(a)),a); return a/np.percentile(abs(a),95)*8000*level
class P:  # stands in for parec
    def __init__(s,b): s.b,s.i,s.stdout=b,0,s
    def read(s,n): s.i+=n; return s.b[s.i-n:s.i]
    def kill(s): pass
def call(who,parts,busy=False):
    """Parts of a call, one after the other, at (start in s, sound). Returns when and what was heard."""
    x=rng.standard_normal(int(max(t+len(a)/R for t,a in parts)*R)+3*R)*15
    for t,a in parts: x[int(t*R):int(t*R)+len(a)]+=a
    p=P(x.clip(-32768,32767).astype(np.int16).tobytes()); o=phone.subprocess.Popen; phone.subprocess.Popen=lambda *a,**k:p; got=[]
    e=phone.Ears(lambda:None,lambda b:got.append((p.i/2/R,rec(b))),lambda b,d:who.hears(b,d,busy,rec),who); phone.subprocess.Popen=o; e.run(); return got
LONG=('Hallo Claude, ich wollte dich fragen, was heute noch alles ansteht.','Kannst du mir bitte sagen, wie das Wetter morgen in der Stadt wird?','Danach möchte ich gerne noch ein bisschen Musik im Wohnzimmer hören.')
CHAT=('Hast du eigentlich schon die Kartoffeln für das Abendessen geschält? Nein, das wollte ich gleich noch machen, wenn die Kinder im Bett sind. Gut, dann hole ich inzwischen den Wein aus dem Keller und decke den Tisch.')
def know(u):
    w=phone.Who(vp); got=call(w,[(1+7*i,said(s,u)) for i,s in enumerate(LONG)]); return w,got
missed=wrong=lost=0
for u,b in ((0,5),(6,1),(3,8)):
    w,got=know(u); ok(f'voice {u}: a first call works',len(got)==3 and w.ready(),got if len(got)!=3 else '')
    for s in ('Ja.','Nein.','Okay.','Ja, mach das.','Das Büro.'):
        h=call(w,[(1,said(s,u))]); missed+=not h; print('     waits:',s,h)
    for s in ('Stopp!','Halt, warte mal.','Nein, das meine ich nicht.'):
        h=call(w,[(1,said(s,u))],True); missed+=not h; print('     talks:',s,h)
    for level in (.12,.2,.3,.6):
        got=call(w,[(1,said(CHAT,b,level))]); wrong+=len(got) if level<.6 else 0; print(f'     voice {b} talks at {level}:',got)
        for busy in (0,1):
            a=said('Schalte bitte das Licht in der Küche aus.',u); chat=said(CHAT,b,level); got=call(w,[(.5,chat),(5,a)],busy); mine=[t for t,s in got if 'Licht' in s]
            fine=len(mine)==1 and mine[0]-5-len(a)/R<2; lost+=not fine and level<.6; print('ok  ' if fine else 'miss',f'voice {u} among them ({level}, {"Claude talks" if busy else "Claude waits"})',got,flush=True)
    w.everyone=True; ok('[everyone] lets others through',call(w,[(1,said(LONG[1],b,.6))]))
ok('others are ignored',wrong<=1,wrong); ok('the user is understood while others talk',lost<=3,lost,'of 18 missed'); ok('short answers are heard',missed<=2,missed)
w,_=know(0); w.known,w.mine=True,0; n=[len(call(w,[(1,said(s,5)),(8,said(s,5))])) for s in LONG*2]; ok('a new voice on the phone is learned after a while',n[-1]==2,n)
sys.exit(bool(bad))
