# Trilha editorial (lo-fi suave) + narração + som de virada de página. Uso: audio6.py timing.json voz_dir out.wav
import sys,json,wave,numpy as np
tm=json.load(open(sys.argv[1]))['scenes'];FD=sys.argv[2];OUT=sys.argv[3];SR=44100
keys=['capa','indice','p0','p1','p2','p3','conta','grupo','cta'];durs=[tm['capa'],tm['indice'],*tm['p'],tm['conta'],tm['grupo'],tm['cta']]
starts=np.cumsum([0]+durs[:-1]);TOT=float(sum(durs))+.4;N=int(TOT*SR);rng=np.random.default_rng(3)
def rd(p):
    w=wave.open(p);a=np.frombuffer(w.readframes(w.getnframes()),dtype=np.int16).astype(np.float32)/32768
    return a.reshape(-1,2).mean(1) if w.getnchannels()==2 else a
def add(b,x,at):
    i=int(at*SR);j=min(len(b),i+len(x))
    if 0<=i<len(b):b[i:j]+=x[:j-i]
def env(n,a,d):
    t=np.arange(n)/SR;return np.minimum(1,t/max(a,1e-4))*np.exp(-t/d)
def tone(fr,dur,a=.01,d=.5,h=(1,2,3)):
    n=int(dur*SR);t=np.arange(n)/SR;return sum(np.sin(2*np.pi*fr*k*t)/k**1.5 for k in h)*env(n,a,d)
nt=lambda m:440*2**((m-69)/12)
mus=np.zeros(N);bpm=88;beat=60/bpm
prog=[[57,60,64,67],[53,57,60,64],[60,64,67,71],[55,59,62,65]];bass=[45,41,48,43]
for b in range(int(TOT/beat)+1):
    at=b*beat;bar=(b//4)%4
    if b%4==0:
        for m in prog[bar]: add(mus,tone(nt(m),beat*4,.05,1.6)*.08,at)
    if b%2==0: add(mus,tone(nt(bass[bar]),beat*1.8,.01,.6,(1,2))*.22,at)
    n=int(.25*SR);t=np.arange(n)/SR
    if b%2==0: add(mus,np.sin(2*np.pi*np.cumsum(55+60*np.exp(-t*30))/SR)*np.exp(-t*12)*.55,at)
    else: add(mus,rng.standard_normal(n)*env(n,.002,.05)*.18,at)
    add(mus,rng.standard_normal(int(.04*SR))*env(int(.04*SR),.001,.012)*.12,at+beat/2)
    add(mus,tone(nt(prog[bar][b%4]+12),beat*.9,.005,.35,(1,))*.06,at+beat*.5)
mus=np.convolve(mus,np.ones(4)/4,'same');mus/=np.abs(mus).max()+1e-6
voz=np.zeros(N)
for k,s in zip(keys,starts):
    x=rd(f'{FD}/{k}.wav');add(voz,x/(np.abs(x).max()+1e-6)*.92,s+.2)
sfx=np.zeros(N)
def page():
    n=int(.55*SR);x=rng.standard_normal(n);t=np.arange(n)/SR;e=np.sin(np.pi*t/.55)**1.5*np.exp(-t*2)
    y=np.zeros(n);a=0.
    for i in range(n):
        c=.05+.5*(i/n);a+=c*(x[i]-a);y[i]=x[i]-a
    return y*e*.5
pg=page()
for s in starts[1:]: add(sfx,pg,s-.5)
for i,s in enumerate(starts[2:6]):
    d=durs[2+i];P0=min(d*.3,2.0);add(sfx,tone(1318,.5,.001,.25,(1,))*.25,s+P0+1.2)
e=np.abs(voz);k=int(.12*SR);e=np.convolve(e,np.ones(k)/k,'same');e=np.clip(e*12,0,1)
mix=mus*.4*(1-.7*e)+voz+sfx*.6;mix/=np.abs(mix).max()+1e-6;mix*=.95
st=(np.stack([mix,mix],1)*32767).astype(np.int16)
w=wave.open(OUT,'wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes(st.tobytes());w.close();print('ok',TOT)
