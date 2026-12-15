# fotos.py dir out.json [fallback.jpg] -> {id: dataURI} (redimensiona p/ 1080x1920 cover)
import sys,json,base64,io,os
from PIL import Image
d,out=sys.argv[1:3];fb=sys.argv[3] if len(sys.argv)>3 else None
ids=['proj1','proj2','fry1','fry2','esc1','esc2','ring1','ring2'];R={}
for i in ids:
  f=f'{d}/{i}.jpg'
  if not os.path.exists(f): f=fb
  im=Image.open(f).convert('RGB');w,h=im.size;s=max(1080/w,1920/h);im=im.resize((round(w*s),round(h*s)),Image.LANCZOS)
  w,h=im.size;im=im.crop(((w-1080)//2,(h-1920)//2,(w-1080)//2+1080,(h-1920)//2+1920))
  b=io.BytesIO();im.save(b,'JPEG',quality=86);R[i]='data:image/jpeg;base64,'+base64.b64encode(b.getvalue()).decode()
json.dump(R,open(out,'w'))
