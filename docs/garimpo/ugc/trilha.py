# Trilha original (sintetizada, sem direitos de terceiros) para a edição UGC. Uso: trilha.py segundos out.wav [inicio_outro]
import sys,wave,numpy as np
TOT=float(sys.argv[1]);OUT=sys.argv[2];OUTRO=float(sys.argv[3]) if len(sys.argv)>3 else None
SR=44100;N=int(TOT*SR);rng=np.random.default_rng(7)
def env(n,a,d):
    t=np.arange(n)/SR;return np.minimum(1,t/max(a,1e-4))*np.exp(-t/d)
def add(buf,x,at):
    i=int(at*SR);j=min(len(buf),i+len(x))
    if 0<=i<len(buf):buf[i:j]+=x[:j-i]
def kick():
    n=int(.35*SR);t=np.arange(n)/SR;f=50+110*np.exp(-t*28);return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*9)
def hat():
    n=int(.06*SR);return rng.standard_normal(n)*env(n,.001,.018)*.35
def tone(fr,dur,kind='saw',a=.005,d=.3):
    n=int(dur*SR);t=np.arange(n)/SR
    x=sum(np.sin(2*np.pi*fr*h*t)/h for h in (range(1,7) if kind=='saw' else (1,3,5) if kind=='sq' else (1,)))
    return x*env(n,a,d)
nt=lambda m:440*2**((m-69)/12)
prog=[[60,64,67],[55,59,62,67],[57,60,64],[53,57,60,65]];bass=[36,43,45,41]
bpm=118;beat=60/bpm;mus=np.zeros(N)
for b in range(int(TOT/beat)+1):
    at=b*beat;bar=(b//4)%4
    add(mus,kick()*.8,at);add(mus,hat(),at+beat/2)
    for s in (0,.5): add(mus,tone(nt(bass[bar]),beat*.45,'sq',.003,.12)*.3,at+s*beat)
    if b%4 in (0,2):
        for m in prog[bar]: add(mus,tone(nt(m+12),beat*1.6,'saw',.01,.35)*.06,at)
    add(mus,tone(nt(prog[bar][b%len(prog[bar])]+24),beat*.4,'sine',.003,.12)*.09,at+beat*.5)
mus/=np.abs(mus).max()+1e-6
st=(np.stack([mus,mus],1)*.9*32767).astype(np.int16)
w=wave.open(OUT,'wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes(st.tobytes());w.close()
