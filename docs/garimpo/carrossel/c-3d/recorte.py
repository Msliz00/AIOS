import sys
from PIL import Image, ImageDraw, ImageFilter, ImageChops
src,dst=sys.argv[1],sys.argv[2]
im=Image.open(src).convert('RGB')
w,h=im.size
# flood fill from border pixels with tolerance -> mask of background
mask=Image.new('L',(w,h),0)
work=im.copy()
seed_color=(255,0,255)
pts=[(x,0) for x in range(0,w,20)]+[(x,h-1) for x in range(0,w,20)]+[(0,y) for y in range(0,h,20)]+[(w-1,y) for y in range(0,h,20)]
for p in pts:
    if work.getpixel(p)!=seed_color:
        r,g,b=work.getpixel(p)
        if min(r,g,b)>180 and max(r,g,b)-min(r,g,b)<20:
            ImageDraw.floodfill(work,p,seed_color,thresh=int(sys.argv[3]) if len(sys.argv)>3 else 28)
px=work.load(); mp=mask.load()
for y in range(h):
    for x in range(w):
        if px[x,y]!=seed_color: mp[x,y]=255
mask=mask.filter(ImageFilter.MinFilter(9)).filter(ImageFilter.MaxFilter(7)).filter(ImageFilter.GaussianBlur(1.2))
out=im.convert('RGBA'); out.putalpha(mask)
bb=mask.point(lambda v:255 if v>40 else 0).getbbox()
out=out.crop(bb)
out.thumbnail((1000,1000))
out.save(dst,'WEBP',quality=88)
print(dst,out.size,bb)
