from PIL import Image,ImageDraw,ImageFont
F='/tmp/fonts/Poppins-ExtraBold.ttf'; FS='/tmp/fonts/Poppins-SemiBold.ttf'
NAVY=(21,24,29); RED=(226,58,58); WHITE=(255,255,255); YEL=(249,201,33)
BASE='/tmp/base_parmar.jpg'
def font(s,p=F): return ImageFont.truetype(p,s)
def text_img(text,cap,color,max_w,fp=F):
    size=220
    for s in range(20,220):
        b=font(s,fp).getbbox('H')
        if (b[3]-b[1])>=cap: size=s; break
    f=font(size,fp); b=f.getbbox(text)
    im=Image.new('RGBA',(b[2]-b[0]+24,b[3]-b[1]+24),(0,0,0,0))
    ImageDraw.Draw(im).text((12-b[0],12-b[1]),text,font=f,fill=color+(255,))
    im=im.crop(im.split()[3].getbbox())
    w,h=im.size
    if w>max_w: im=im.resize((max_w,h),Image.LANCZOS)
    return im
def pad_top(im,frac=0.12):
    w,h=im.size; c=im.getpixel((2,2))
    new=Image.new('RGB',(w,int(h*(1+frac))),c); new.paste(im,(0,int(h*frac))); return new
def build(ground,subject,teacher,num,title,out,photo):
    W,H=1280,720
    im=Image.new('RGB',(W,H),ground); d=ImageDraw.Draw(im)
    dot=tuple(max(0,c-12) for c in ground)
    for y in range(20,H,40):
        for x in range(20,W,40): d.ellipse([x-2,y-2,x+2,y+2],fill=dot)
    d.rectangle([0,478,W,H],fill=NAVY); d.rectangle([0,470,W,478],fill=RED)
    px0,py0,px1,py1=950,0,1280,452; ph=py1-py0; pw=px1-px0
    p=photo.copy(); s=max(pw/p.width,ph/p.height)
    p=p.resize((int(p.width*s),int(p.height*s)),Image.LANCZOS)
    left=(p.width-pw)//2; p=p.crop((left,0,left+pw,ph))
    mask=Image.new('L',(pw,ph),0); ImageDraw.Draw(mask).rounded_rectangle([0,0,pw-1,ph-1],radius=18,fill=255)
    im.paste(p,(px0,py0),mask)
    d.rounded_rectangle([px0,py0,px0+pw-1,py0+ph-1],radius=18,outline=WHITE,width=6)
    b=Image.open(BASE).convert('RGB')
    logo=b.crop((52,42,135,125)).resize((84,84)).convert('RGBA')
    m=Image.new('L',(84,84),0); ImageDraw.Draw(m).ellipse([0,0,83,83],fill=255); logo.putalpha(m)
    im.paste(logo,(51,41),logo)
    g=text_img('GYAN GARAGE',34,NAVY,330); im.paste(g,(148,52),g)
    gs=text_img('Hindi Study Channel',24,NAVY,300,FS); im.paste(gs,(150,96),gs)
    sp=text_img(subject,34,WHITE,320,FS); pw2,ph2=sp.size
    d.rounded_rectangle([55,150,55+pw2+40,150+ph2+24],radius=10,fill=RED)
    im.paste(sp,(75,162),sp)
    bn=text_img(num,74,NAVY,300); im.paste(bn,(55,296-bn.size[1]),bn)
    t=text_img(title,47,NAVY,650); im.paste(t,(55,322),t)
    CX,CY=830,318
    d.ellipse([CX-107,CY-107,CX+107,CY+107],fill=WHITE); d.ellipse([CX-95,CY-95,CX+95,CY+95],fill=RED)
    cn=text_img(num,70,WHITE,200); im.paste(cn,(CX-cn.size[0]//2,CY-cn.size[1]//2),cn)
    tn=text_img(teacher,86,YEL,860); im.paste(tn,(65,570),tn)
    im.save('/downloads/'+out,quality=92); print('saved',out)
GP=Image.open('/tmp/disc.jpg').convert('RGB').crop((742,0,1248,650))
PI=pad_top(Image.open('/tmp/av/piyush.jpg').convert('RGB').crop((60,0,740,470)))
RA=pad_top(Image.open('/tmp/av/radhika.jpg').convert('RGB').crop((110,0,690,420)))
NI=pad_top(Image.open('/tmp/av/nimisha.jpg').convert('RGB').crop((40,0,400,300)))
build((126,200,242),'MATHS','Gagan Pratap','5','Geometry - Class 5','photo-gagan-geometry5.jpg',GP)
build((126,200,242),'MATHS','Gagan Pratap','6','Geometry - Class 6','photo-gagan-geometry6.jpg',GP)
build((126,200,242),'MATHS','Gagan Pratap','7','Geometry - Class 7','photo-gagan-geometry7.jpg',GP)
build((126,200,242),'MATHS','Gagan Pratap','1','Classification of Numbers','photo-gagan-classification.jpg',GP)
build((126,200,242),'MATHS','Gagan Pratap','77','Percentage - Lecture 77','photo-gagan-percentage77.jpg',GP)
build((179,157,219),'REASONING','Piyush Sir','1','Reasoning - Introduction','photo-piyush-intro.jpg',PI)
build((165,214,167),'BIOLOGY','Radhika Maam','2','Cell - Part 2','photo-radhika-cell2.jpg',RA)
build((255,181,158),'ENGLISH','Nimisha Bansal','1','Reading Comprehension 01','photo-nimisha-rc01.jpg',NI)
cols=4; tw,th=400,225
names=['photo-gagan-geometry5.jpg','photo-gagan-geometry6.jpg','photo-gagan-geometry7.jpg','photo-gagan-classification.jpg','photo-gagan-percentage77.jpg','photo-piyush-intro.jpg','photo-radhika-cell2.jpg','photo-nimisha-rc01.jpg']
M=Image.new('RGB',(cols*tw,2*(th+16)),'white'); dd=ImageDraw.Draw(M)
for i,n in enumerate(names):
    M.paste(Image.open('/downloads/'+n).resize((tw,th)),((i%cols)*tw,(i//cols)*(th+16)))
    dd.text(((i%cols)*tw+3,(i//cols)*(th+16)+th+2),n.replace('photo-',''),fill='black')
M.save('/downloads/rebuild-montage.jpg',quality=90); print('montage')
