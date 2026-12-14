# Monta o Reel final a partir da filmagem real (UGC).
# Uso: python3 montar.py gravacao.mp4 edicao/<produto>.json saida.mp4
#  1) legendas: se o JSON não tiver "legendas", alinha as frases do roteiro com as pausas da fala (alinhar.py)
#  2) camada de edição (gancho, legendas, preço, pergunta, CTA) renderizada com transparência sobre o vídeo
#  3) trilha original baixinha por baixo da voz (ducking automático)
#  4) anexa o encerramento "É assim que chega no grupo" + "Comenta GRUPO" (cenas do template-v4)
import sys,json,os,subprocess,tempfile,math
H=os.path.dirname(os.path.abspath(__file__));G=os.path.dirname(H)
vid,ej,out=sys.argv[1:4]
W=tempfile.mkdtemp(prefix='ugc-',dir=os.path.dirname(os.path.abspath(out)))
E=json.load(open(ej))
# o JSON do repositório fica intacto: o alinhamento vai para <saida>.json (edite lá e rode de novo passando esse arquivo)
aj=os.path.splitext(out)[0]+'.json'
if not E.get('legendas'):
    json.dump(E,open(aj,'w'),ensure_ascii=False,indent=1)
    subprocess.run([sys.executable,'-I',f'{H}/alinhar.py',vid,aj],check=True);E=json.load(open(aj))
pg=f'{W}/ov.html';open(pg,'w').write(open(f'{H}/template-ugc.html').read().replace('__EDICAO__',json.dumps(E,ensure_ascii=False)))
os.makedirs(f'{W}/ov');F=math.ceil(E['duracao']*30)
ps=[subprocess.Popen(['node',f'{H}/overlay.js',pg,f'{W}/ov','30',','.join(str(i) for i in range(F) if i%4==w)]) for w in range(4)]
# encerramento: cenas gp+cta do template-v4 com os produtos da versão B
o=E['outro'];json.dump({'scenes':{'hook':5,'intro':5,'p':[7,7,7,7],'grupo':8.0,'sz':7,'cta':4.5}},open(f'{W}/tm.json','w'))
subprocess.run([sys.executable,'-I',f'{G}/video/scripts/build.py',f'{G}/video/template-v4.html',f'{G}/video/versao-b/prods.json',f'{H}/assets/imgs-versao-b.json',f'{W}/tm.json',json.dumps(o['gp']),f'{W}/outro.html','["gp","cta"]'],check=True)
os.makedirs(f'{W}/fr');FO=round(12.5*30)
ps+=[subprocess.Popen(['node',f'{G}/video/scripts/frames.js',f'{W}/outro.html',f'{W}/fr','30',','.join(str(i) for i in range(FO) if i%2==w)]) for w in range(2)]
for p in ps: p.wait()
D=E['duracao'];T=D+12.5
subprocess.run([sys.executable,'-I',f'{H}/trilha.py',str(T+.5),f'{W}/bed.wav'],check=True)
ff=['ffmpeg','-y','-v','error']
# parte 1: filmagem + camada; voz em -14 LUFS, trilha baixa com ducking
subprocess.run(ff+['-i',vid,'-framerate','30','-i',f'{W}/ov/o%04d.png','-i',f'{W}/bed.wav','-filter_complex',
 '[0:v]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=30,setsar=1[b];[b][1:v]overlay=0:0:eof_action=pass,format=yuv420p[v];'
 '[0:a]aresample=44100,highpass=f=80,acompressor=threshold=-20dB:ratio=3:attack=5:release=120,loudnorm=I=-15:TP=-2,asplit[voz][sc];'
 f'[2:a]atrim=0:{D},volume=0.22[bed];[bed][sc]sidechaincompress=threshold=0.03:ratio=8:attack=20:release=300[bd];[voz][bd]amix=inputs=2:normalize=0[a]',
 '-map','[v]','-map','[a]','-t',str(D),'-c:v','libx264','-preset','medium','-crf','19','-c:a','aac','-ar','44100','-ac','2','-b:a','192k',f'{W}/p1.mp4'],check=True)
# parte 2: encerramento com a trilha em volume cheio
subprocess.run(ff+['-framerate','30','-i',f'{W}/fr/f%04d.jpg','-ss',str(D),'-i',f'{W}/bed.wav','-t','12.5','-c:v','libx264','-preset','medium','-crf','19','-pix_fmt','yuv420p','-af','volume=0.8,afade=t=out:st=11:d=1.5','-c:a','aac','-ar','44100','-ac','2','-b:a','192k','-shortest',f'{W}/p2.mp4'],check=True)
open(f'{W}/l.txt','w').write(f"file '{W}/p1.mp4'\nfile '{W}/p2.mp4'\n")
subprocess.run(ff+['-f','concat','-safe','0','-i',f'{W}/l.txt','-c','copy','-movflags','+faststart',out],check=True)
subprocess.run(['rm','-rf',W]);print('ok',out,round(T,1),'s')
