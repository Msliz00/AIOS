# Trilha editorial (lo-fi suave) + narração + som de virada de página. Uso: audio6.py timing.json voz_dir out.wav
import sys,json,wave,numpy as np
tm=json.load(open(sys.argv[1]))['scenes'];FD=sys.argv[2];OUT=sys.argv[3];SR=44100
keys=['b1','b2','p0','p1','p2','b4a','b5'];durs=[tm['b1'],tm['b2'],*tm['p'],tm['b4'],tm['b5']]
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
x=rd(f'{FD}/b4b.wav');add(voz,x/(np.abs(x).max()+1e-6)*.92,starts[5]+2.0)
sfx=np.zeros(N)
def page():
    n=int(.55*SR);x=rng.standard_normal(n);t=np.arange(n)/SR;e=np.sin(np.pi*t/.55)**1.5*np.exp(-t*2)
    y=np.zeros(n);a=0.
    for i in range(n):
        c=.05+.5*(i/n);a+=c*(x[i]-a);y[i]=x[i]-a
    return y*e*.5
def whoosh():
    n=int(.4*SR);x=rng.standard_normal(n);t=np.arange(n)/SR;y=np.zeros(n);a=0.
    for i in range(n):
        c=.02+.4*(i/n);a+=c*(x[i]-a);y[i]=a
    return y*np.sin(np.pi*t/.4)**2*1.2
def hit():
    n=int(.35*SR);t=np.arange(n)/SR;return (np.sin(2*np.pi*np.cumsum(60+90*np.exp(-t*25))/SR)*np.exp(-t*9)+rng.standard_normal(n)*np.exp(-t*40)*.4)*.9
wh=whoosh();ht=hit()
for s in starts[1:]: add(sfx,wh,s-.35);add(sfx,ht*.6,s)
for i,s in enumerate(starts[2:5]):
    d=durs[2+i];P0=min(d*.42,3.6);add(sfx,tone(1318,.5,.001,.25,(1,))*.25,s+P0+1.1)
# B4: scratch + batida no PERA
sb=starts[5]+2.0;n=int(.3*SR);t=np.arange(n)/SR
add(sfx,np.sin(2*np.pi*np.cumsum(900-700*t/.3)/SR)*np.exp(-t*6)*.35,sb-.05);add(sfx,ht*1.2,sb)
# música para no PERA e volta depois de 1,2 s
g=np.ones(N);i0=int(sb*SR);i1=int((sb+1.2)*SR);g[i0:i1]=0.08;g[i1:i1+int(.6*SR)]=np.linspace(.08,1,int(.6*SR))
mus=mus*g
# B5: revelação (sino) + ding no preço
s5=starts[6];add(sfx,sum(tone(f,1.2,.002,.6,(1,)) for f in (1046,1318,1568))*.2,s5+.6);add(sfx,tone(1318,.5,.001,.25,(1,))*.25,s5+4.1)
e=np.abs(voz);k=int(.12*SR);e=np.convolve(e,np.ones(k)/k,'same');e=np.clip(e*12,0,1)
mix=mus*.4*(1-.7*e)+voz+sfx*.6;mix/=np.abs(mix).max()+1e-6;mix*=.95
st=(np.stack([mix,mix],1)*32767).astype(np.int16)
w=wave.open(OUT,'wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes(st.tobytes());w.close();print('ok',TOT)
