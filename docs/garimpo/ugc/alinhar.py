# Gera as legendas (de/ate) a partir das frases do roteiro + pausas da fala no vídeo.
# Não transcreve: assume que a gravação segue a ordem do roteiro. Ajuste fino: editar "legendas" no JSON.
# Uso: alinhar.py video.mp4 edicao.json
import sys,json,subprocess,re,math,numpy as np
vid,ej=sys.argv[1],sys.argv[2]
E=json.load(open(ej))
raw=subprocess.run(['ffmpeg','-v','error','-i',vid,'-ac','1','-ar','16000','-f','s16le','-'],capture_output=True).stdout
x=np.frombuffer(raw,np.int16).astype(np.float32)/32768
if not len(x): sys.exit('video sem audio')
hop=320;n=len(x)//hop;rms=np.sqrt((x[:n*hop].reshape(n,hop)**2).mean(1)+1e-12);db=20*np.log10(rms)
thr=max(np.percentile(db,15)+10,np.percentile(db,90)-28)
sp=db>thr
# fecha buracos < 0.25 s e remove ruídos < 0.12 s
def runs(m):
    out=[];i=0
    while i<len(m):
        if m[i]:
            j=i
            while j<len(m) and m[j]: j+=1
            out.append([i,j]);i=j
        else: i+=1
    return out
R=runs(sp);M=[]
for a,b in R:
    if M and a-M[-1][1]<12: M[-1][1]=b
    else: M.append([a,b])
M=[[a*.02,b*.02] for a,b in M if b-a>=6]
FL=[x if isinstance(x,dict) else {'texto':x} for x in E['falas']];falas=[x['texto'] for x in FL];tela=[x.get('tela',x['texto']) for x in FL];N=len(falas)
# distribui frases pelos trechos de fala proporcional ao nº de caracteres, cortando nas pausas
tot=sum(b-a for a,b in M);cum=np.cumsum([len(f) for f in falas]);cum=cum/cum[-1]
def t_at(frac):
    acc=0
    for a,b in M:
        d=b-a
        if acc+d>=frac*tot: return a+(frac*tot-acc)
        acc+=d
    return M[-1][1]
gaps=[(M[i][1],M[i+1][0]) for i in range(len(M)-1)]
bounds=[M[0][0]]
for i in range(N-1):
    t=t_at(cum[i])
    if gaps:
        g=min(gaps,key=lambda g:abs((g[0]+g[1])/2-t))
        if abs((g[0]+g[1])/2-t)<1.2: t=g[0]
    bounds.append(max(t,bounds[-1]+.4))
bounds.append(M[-1][1])
leg=[]
for i,f in enumerate(falas):
    a,b=bounds[i],bounds[i+1]
    ch=[]
    for frase in re.split(r'(?<=[.!?…:])\s+',tela[i]):
        w=frase.split();n=math.ceil(len(w)/5);sz=math.ceil(len(w)/n)
        ch+=[' '.join(w[k:k+sz]) for k in range(0,len(w),sz)]
    L=[len(c) for c in ch];c0=a
    for c,l in zip(ch,L):
        d=(b-a)*l/sum(L);leg.append({'de':round(c0,2),'ate':round(c0+d,2),'texto':c});c0+=d
E['legendas']=leg
# marcações: a frase com "marca" define quando entra cada elemento
for i,x in enumerate(FL):
    m=x.get('marca')
    if m=='preco': E['preco']={'de':round(bounds[i],2),'ate':round(max(bounds[i+1]+1.0,bounds[i]+4.0),2)}
    if m=='pergunta': E['pergunta']['de']=round(bounds[i],2);E['pergunta']['ate']=round(max(bounds[i+1]+.6,bounds[i]+3.5),2)
    if m=='cta': E['cta']={'de':round(bounds[i],2)}
E['gancho']['ate']=round(max(2.6,bounds[1]),2)
if E['pergunta'].get('de') is not None and E['preco']['ate']>E['pergunta']['de']: E['preco']['ate']=E['pergunta']['de']
if E['pergunta']['ate']>E['cta']['de']: E['pergunta']['ate']=E['cta']['de']
E['duracao']=float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',vid],capture_output=True,text=True).stdout)
json.dump(E,open(ej,'w'),ensure_ascii=False,indent=1)
print('trechos de fala',len(M),'frases',N,'legendas',len(leg),'dur',round(E['duracao'],2))
