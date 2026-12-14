# build.py tpl prods.json imgs.json timing.json "[gpA,gpB]" out.html
import sys,json
tpl,pr,im,tm,gp,out=sys.argv[1:]
s=open(tpl).read()
s=s.replace('__IMGS__',open(im).read()).replace('__PRODS__',open(pr).read()).replace('__TIMING__',json.dumps(json.load(open(tm))['scenes'])).replace('__GP__',gp)
open(out,'w').write(s)
