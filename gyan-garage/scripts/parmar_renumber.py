from PIL import Image, ImageDraw, ImageFont
import urllib.request, sys
F='/tmp/fonts/Poppins-ExtraBold.ttf'
YEL=(249,201,33)
def fit(text,cap,max_w,fp=F):
    size=cap+40
    for s in range(20,260):
        f=ImageFont.truetype(fp,s); b=f.getbbox(text)
        if (b[3]-b[1])>=cap: size=s; break
    f=ImageFont.truetype(fp,size); b=f.getbbox(text)
    im=Image.new('RGBA',(b[2]-b[0]+24,b[3]-b[1]+24),(0,0,0,0))
    ImageDraw.Draw(im).text((12-b[0],12-b[1]),text,font=f,fill=(255,255,255,255))
    im=im.crop(im.split()[3].getbbox()); w,h=im.size
    if w>max_w: im=im.resize((max_w,h),Image.LANCZOS)
    return im
def tint(im,color):
    r,g,b,a=im.split(); out=Image.new('RGBA',im.size,color+(255,)); out.putalpha(a); return out
JOBS=[('mi_RDjcywMQ','5'),('hpVZJRPdC3Q','6'),('FZjYOdCUoeA','7'),('zLfbik8AYhI','8'),
      ('cHOeTviwVbk','9'),('7RRZkiSscXM','10'),('TGyAtZ2Cx9E','11'),('g94HPOzpavE','12'),
      ('eTDoe2QHQqo','13'),('w3qDDfBePaw','14'),('tLqXzcTTRrE','15'),('9OjymQ_YtyQ','16'),
      ('ZZ6bGW_Bz9U','DEMO')]
CX,CY,R=1088,317,92
for vid,num in JOBS:
    src='/tmp/src_%s.jpg'%vid
    try: open(src,'rb').read(1)
    except FileNotFoundError:
        urllib.request.urlretrieve('https://i.ytimg.com/vi/%s/maxresdefault.jpg'%vid,src)
    im=Image.open(src).convert('RGB'); d=ImageDraw.Draw(im)
    # 1) clear number box with flat yellow
    d.rectangle([36,200,380,308],fill=YEL)
    # 2) clear circle interior with the circle red sampled at left of disc
    red=im.getpixel((CX-70,CY))
    d.ellipse([CX-R,CY-R,CX+R,CY+R],fill=red)
    # 3) number in slot: navy, cap 74, baseline 295, left 55
    n=fit(num,74,300); n=tint(n,(21,24,29)); im.paste(n,(55,295-n.size[1]),n)
    # 4) circle text: white
    cap = 70 if num!='DEMO' else 38
    c=fit(num,cap,160); c=tint(c,(255,255,255))
    im.paste(c,(CX-c.size[0]//2,CY-c.size[1]//2),c)
    out='/downloads/photo-parmar-polity-%s-%s.jpg'%(num.lower(),vid)
    im.save(out,quality=92); print('saved',out)
