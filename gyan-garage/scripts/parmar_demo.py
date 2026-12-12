from PIL import Image, ImageDraw, ImageFont
F='/tmp/fonts/Poppins-ExtraBold.ttf'; YEL=(249,201,33); NAVY=(21,24,29); RED=(226,58,58)
def fit(text,cap,max_w,color):
    size=cap+40
    for s in range(20,260):
        f=ImageFont.truetype(F,s); b=f.getbbox(text)
        if (b[3]-b[1])>=cap: size=s; break
    f=ImageFont.truetype(F,size); b=f.getbbox(text)
    im=Image.new('RGBA',(b[2]-b[0]+24,b[3]-b[1]+24),(0,0,0,0))
    ImageDraw.Draw(im).text((12-b[0],12-b[1]),text,font=f,fill=color+(255,))
    im=im.crop(im.split()[3].getbbox()); w,h=im.size
    if w>max_w: im=im.resize((max_w,h),Image.LANCZOS)
    return im
im=Image.open('/tmp/src_ZZ6bGW_Bz9U.jpg').convert('RGB'); d=ImageDraw.Draw(im)
d.rectangle([30,200,900,415],fill=YEL)
CX,CY,R=1088,317,92
d.ellipse([CX-R,CY-R,CX+R,CY+R],fill=im.getpixel((CX-70,CY)))
n=fit('DEMO',74,300,NAVY); im.paste(n,(55,295-n.size[1]),n)
t=fit('Lecture 5 Part 2 - Constitution',47,660,NAVY); im.paste(t,(55,322),t)
c=fit('DEMO',38,160,(255,255,255)); im.paste(c,(CX-c.size[0]//2,CY-c.size[1]//2),c)
im.save('/downloads/photo-parmar-polity-demo-ZZ6bGW_Bz9U.jpg',quality=92); print('ok')
