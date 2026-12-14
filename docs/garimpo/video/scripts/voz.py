# Kokoro pf_dora, frase a frase, com ritmo variado e pausas curtas. Uso: voz.py falas.json outdir
import sys,json,re,numpy as np,soundfile as sf
from kokoro_onnx import Kokoro
A='/tmp/claude-0/-home-user-AIOS/128eee2b-1115-5272-9904-0ef1480ad4f9/scratchpad/tts/'
k=Kokoro(A+'kokoro-v1.0.onnx',A+'voices-v1.0.bin')
fal=json.load(open(sys.argv[1]));out=sys.argv[2]
def trim(x,th=.01):
    i=np.where(np.abs(x)>th)[0]
    return x[max(0,i[0]-200):i[-1]+600] if len(i) else x
for key,txt in fal.items():
    parts=[p.strip() for p in re.split(r'(?<=[.!?…])\s+',txt) if p.strip()]
    buf=[];sr=24000
    for j,p in enumerate(parts):
        sp=1.18 if p.endswith('!') else (1.08 if p.endswith('?') else 1.13)
        a,sr=k.create(p,voice='pf_dora',speed=sp,lang='pt-br')
        buf.append(trim(a))
        if j<len(parts)-1: buf.append(np.zeros(int(sr*(.16 if p.endswith(('!','?')) else .1))))
    y=np.concatenate(buf).astype(np.float32)
    sf.write(f'{out}/{key}.wav',y,sr)
    print(key,round(len(y)/sr,2))
