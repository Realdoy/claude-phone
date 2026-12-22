"""Plays made-up coughs and real words into Ears' decision, at the sizes Ears would ask about."""
import os,sys,time
sys.path.insert(0,os.environ.get('APP','/app')); missed=[]; import numpy as np, phone
R=phone.RATE; rec=phone.Recognizer(); v=phone.Voice(); rng=np.random.default_rng(1)
def cough(n,f,seed):
    g=np.random.default_rng(seed); out=[np.zeros(R//10)]
    for _ in range(n):
        L=int(R*g.uniform(.22,.38)); x=g.standard_normal(L); t=np.arange(L)/R
        y=sum(np.convolve(x,np.exp(-np.arange(200)*b/R)*np.sin(2*np.pi*c*np.arange(200)/R),'same') for c,b in((f,500),(f*2.2,900),(2600,1500)))
        y+=np.sign(np.sin(2*np.pi*g.uniform(110,220)*t))*y.std()*.5*(t>.08); y*=np.minimum(t/.008,1)*np.exp(-t*g.uniform(7,12))
        out+=[y/abs(y).max()*14000,np.zeros(int(R*g.uniform(.08,.2)))]
    return np.concatenate(out).astype(np.int16).tobytes()
def said(s,l='de'):
    a=np.frombuffer(b''.join(v.pcm(s,l)),np.int16).astype(float); n=int(len(a)*R/v.rate); return np.interp(np.arange(n)*v.rate/R,np.arange(len(a)),a).astype(np.int16).tobytes()
class P:  # stands in for parec
    def __init__(s,b): s.b,s.i,s.stdout=b,0,s
    def read(s,n): s.i+=n; return s.b[s.i-n:s.i]
    def kill(s): pass
def ears(pcm,claude):
    o=phone.subprocess.Popen; phone.subprocess.Popen=lambda *a,**k: P(b'\0'*R+pcm+b'\0'*(R*2)); ev=[]; e=None
    def isw(b,d): x=rec(b); ev.append(('end ' if d else '')+repr(x)); return phone.words(x,d,claude)
    hit=[]
    e=phone.Ears(lambda: hit.append(e.rec.i/2/R-.5),lambda b: hit.append('utterance'),isw); phone.subprocess.Popen=o; e.run(); return hit,ev
def mumble(s,l,f): a=np.frombuffer(said(s,l),np.int16).astype(float); n=len(a); k=np.exp(-np.arange(60)/f); return (np.convolve(a,k/k.sum(),'same')+rng.standard_normal(n)*120).clip(-32768,32767).astype(np.int16).tobytes()
N=[('husten',cough(1+i%3,(450,650,850)[i%3],i)) for i in range(40)]+[('gemurmel',mumble(s,'de' if g else 'en',f)) for g,s in ((1,'So'),(1,'Okay.'),(1,'Mhm, ja.'),(0,'Yeah.'),(0,'In the'),(1,'Ach so.'),(1,'Hm, okay.'),(0,'Oh, okay.')) for f in (1,8,20)]
for c,l in((1,'Claude redet oder denkt'),(0,'Claude wartet')):
    b=[(n,ev) for n,x in N for h,ev in [ears(x,c)] if h]; print(l+': gestoppt von',len(b),'von',len(N),'Geraeuschen',b[:6],flush=True); missed+=b if c else []
for s,l in(('Stopp!','de'),('Halt, warte mal.','de'),('Nein, das meine ich nicht.','de'),('Stop, please.','en'),('Claude, mach das Licht aus.','de'),('Hör auf.','de'),('Mach lieber das Schlafzimmer blau.','de'),('Kannst du das bitte nochmal sagen?','de')):
    h,ev=ears(said(s,l),1); missed+=[] if h else [s]; print('  redet:',s,'-> stoppt nach %.1f s'%h[0] if h else '  VERPASST '+s,ev)
for s in('Ja.','Ja.','Ja!','Jo.','Nein.','Okay.','Das Büro.','Ja, mach das.'):
    h,ev=ears(said(s),0); missed+=[] if h else [s]; print('  wartet:',s,'gehoert' if h else 'VERPASST',ev)
print('missed:',missed); sys.exit(len(missed)>2)
