# Trilha original sintetizada + narração + SFX, com ducking. Uso: audio.py timing.json fast_dir out.wav
import sys,json,wave,numpy as np
tm=json.load(open(sys.argv[1]))['scenes']; FD=sys.argv[2]; OUT=sys.argv[3]
SR=44100
durs=[tm['hook'],tm['intro'],*tm['p'],tm['grupo'],tm['sz'],tm['cta']]; keys=['hook','intro','p0','p1','p2','p3','grupo','sz','cta']
starts=np.cumsum([0]+durs[:-1]); TOT=float(sum(durs))+0.3; N=int(TOT*SR)
rng=np.random.default_rng(7)
def rd(p):
    w=wave.open(p);a=np.frombuffer(w.readframes(w.getnframes()),dtype=np.int16).astype(np.float32)/32768
    if w.getnchannels()==2:a=a.reshape(-1,2).mean(1)
    return a
def env(n,a,d):
    t=np.arange(n)/SR;return np.minimum(1,t/max(a,1e-4))*np.exp(-t/d)
# ---- música: 124 BPM, Dó maior I–V–vi–IV ----
bpm=124;beat=60/bpm;mus=np.zeros(N,np.float32)
def add(buf,x,at):
    i=int(at*SR);j=min(len(buf),i+len(x))
    if i<len(buf):buf[i:j]+=x[:j-i]
def kick():
    n=int(.35*SR);t=np.arange(n)/SR;f=50+110*np.exp(-t*28);return (np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*9)).astype(np.float32)
def hat():
    n=int(.06*SR);return (rng.standard_normal(n)*env(n,.001,.018)).astype(np.float32)*.35
def clap():
    n=int(.2*SR);x=rng.standard_normal(n)*env(n,.002,.06);return np.convolve(x,np.ones(8)/8,'same').astype(np.float32)*.5
def tone(fr,dur,kind='saw',a=.005,d=.3):
    n=int(dur*SR);t=np.arange(n)/SR
    if kind=='saw':x=sum(np.sin(2*np.pi*fr*h*t)/h for h in range(1,7))
    elif kind=='sq':x=sum(np.sin(2*np.pi*fr*h*t)/h for h in (1,3,5))
    else:x=np.sin(2*np.pi*fr*t)
    return (x*env(n,a,d)).astype(np.float32)
nt=lambda m:440*2**((m-69)/12)
prog=[[60,64,67],[55,59,62,67],[57,60,64],[53,57,60,65]]; bass=[36,43,45,41]
nb=int(TOT/beat)+1
for b in range(nb):
    at=b*beat;bar=(b//4)%4
    if b>=2: add(mus,kick()*.9,at)
    add(mus,hat(),at+beat/2)
    if b%2==1 and b>=4: add(mus,clap(),at)
    if b>=2:
        for s in (0,.5): add(mus,tone(nt(bass[bar]),beat*.45,'sq',.003,.12)*.35,at+s*beat)
    if b%4 in (0,2) and b>=2:
        for m in prog[bar]: add(mus,tone(nt(m+12),beat*1.6,'saw',.01,.35)*.07,at)
    # arpejo leve
    m=prog[bar][b%len(prog[bar])]+24; add(mus,tone(nt(m),beat*.4,'sine',.003,.12)*.10,at+beat*.5)
mus=np.convolve(mus,np.array([.6,.3,.1],np.float32),'same')
mus/=np.abs(mus).max()+1e-6
# ---- voz ----
voz=np.zeros(N,np.float32)
off={'hook':.05}
for k,s in zip(keys,starts):
    if durs[keys.index(k)]<=0: continue
    x=rd(f'{FD}/{k}.wav'); add(voz,x/ (np.abs(x).max()+1e-6)*.92,s+off.get(k,.18))
# ---- sfx ----
sfx=np.zeros(N,np.float32)
def whoosh():
    n=int(.5*SR);x=rng.standard_normal(n);t=np.arange(n)/SR;e=np.sin(np.pi*t/.5)**2
    y=np.zeros(n);a=0.0
    for i in range(n):
        c=.02+.25*(i/n);a+=c*(x[i]-a);y[i]=a
    return (y*e).astype(np.float32)*1.4
def pop():
    n=int(.15*SR);t=np.arange(n)/SR;f=900-600*t/.15;return (np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*30)).astype(np.float32)*.6
def ding():
    return (tone(1568,.6,'sine',.001,.25)+tone(2093,.6,'sine',.001,.2)*.6)*.45
def boom():
    n=int(.9*SR);t=np.arange(n)/SR;f=40+80*np.exp(-t*10);return (np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*4)).astype(np.float32)*1.1
W=whoosh()
def buzz():
    n=int(.35*SR);t=np.arange(n)/SR;return (np.sign(np.sin(2*np.pi*150*t))*np.sin(2*np.pi*3*t)**2*.25*np.exp(-t*2)).astype(np.float32)
add(sfx,boom()*.6,0.0)
for tn in (.6,1.35,1.9,2.4): add(sfx,ding()*.8,tn)
add(sfx,buzz(),.6); add(sfx,buzz(),1.35); add(sfx,pop(),2.9)
for s in sorted(set(starts[1:])): add(sfx,W,s-.4)
for i,s in enumerate(starts[2:6]):
    d=durs[2+i];P0=min(d*.3,2.0); add(sfx,pop(),s+.45); add(sfx,ding(),s+P0+1.2)
# ---- mix com ducking ----
e=np.abs(voz);k=int(.12*SR);e=np.convolve(e,np.ones(k)/k,'same');e=np.clip(e*12,0,1)
duck=1-.72*e
mix=mus*.42*duck+voz*1.0+sfx*.55
mix/=np.abs(mix).max()+1e-6;mix*=.95
st=np.stack([mix,mix],1)
w=wave.open(OUT,'wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((st*32767).astype(np.int16).tobytes());w.close()
print('ok',TOT)
