from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
import os
A=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','assets')+os.sep
import numpy as np, sys
W=1080; H=int(sys.argv[1]); out=sys.argv[2]
def font(s,w=850):
    f=ImageFont.truetype(A+'NotoKufiArabic.ttf',s); f.set_variation_by_axes([w]); return f
LG=130 if H>1500 else 95
y0=40+LG+20                     # headline start
src=Image.open(A+'road_photo.jpg').convert('RGB')
ph_top=y0+200+330
need=H-ph_top+330
ch=int(need*878/W); sy=max(0,1460-ch)
ph=src.crop((0,sy,878,sy+ch)).resize((W,need),Image.LANCZOS)
ph=ImageEnhance.Contrast(ImageEnhance.Color(ph).enhance(1.2)).enhance(1.08)
y=np.arange(H)[:,None]; x=np.arange(W)[None,:]
g=(y/500).clip(0,1); bgc=np.stack([18+8*g,20+8*g,26+8*g],-1)*np.ones((1,W,1))
a=bgc.copy(); top=H-need
pa=np.array(ph).astype(float)*(1-0.25*((x-W/2)/(W/2))**2)[0][None,:,None]
# bottom darkening
pa*=(1-0.35*((np.arange(need)[:,None]-need+250)/250).clip(0,1))[...,None]
a[top:]=pa
fade=(((top+330-y)/330).clip(0,1)**1.3)[...,None]; a=a*(1-fade)+bgc*fade
c=Image.fromarray(a.clip(0,255).astype('uint8')).convert('RGBA'); d=ImageDraw.Draw(c)
DK=(255,255,255); RD=(204,30,38); TR=(255,255,255)
lg=Image.open(A+'kiwan_logo.png').convert('RGBA').crop((355,219,1465,1493))
lg=lg.resize((int(lg.width*LG/lg.height),LG),Image.LANCZOS)
dark=lg
c.alpha_composite(dark,((W-lg.width)//2,40))
def text(parts,s,yy,lang='ckb'):
    f=font(s); ws=[d.textlength(t,font=f,direction='rtl',language=lang) for t,_ in parts]
    sp=s*0.28; xx=(W+sum(ws)+sp*(len(parts)-1))/2
    lay=Image.new('RGBA',(W,H)); ld=ImageDraw.Draw(lay)
    for (t,col),w in zip(parts,ws):
        xx-=w; ld.text((xx,yy),t,font=f,fill=col,direction='rtl',language=lang); xx-=sp
    sh=Image.new('RGBA',(W,H)); sh.putalpha(lay.getchannel('A').point(lambda p:p*0.25))
    c.alpha_composite(lay)
text([('ڕۆژی ئاڵای',DK),('کوردستان',TR)],86,y0)
text([('پیرۆزبێت',DK)],118,y0+125)
f=font(58,800); t='17/12'; b=d.textbbox((0,0),t,font=f); w=b[2]-b[0]; hh=b[3]-b[1]
bx0=(W-w)//2-40; by0=y0+355; bx1=bx0+w+80; by1=by0+hh+44; my=(by0+by1)//2
bx0-=30; bx1+=30; R=(by1-by0)//2; GD=(245,190,40)
gr=np.zeros((by1-by0,bx1-bx0,3)); tt=np.linspace(0,1,by1-by0)[:,None,None]
gr[...]=np.array([230,45,50])*(1-tt)+np.array([160,15,25])*tt
gm=Image.new('L',(bx1-bx0,by1-by0)); ImageDraw.Draw(gm).rounded_rectangle((0,0,bx1-bx0-1,by1-by0-1),R,fill=255)
c.paste(Image.fromarray(gr.astype('uint8')),(bx0,by0),gm); d=ImageDraw.Draw(c)
d.rounded_rectangle((bx0,by0,bx1,by1),R,outline=GD,width=4)
d.rounded_rectangle((bx0+9,by0+9,bx1-9,by1-9),R-9,outline=(255,255,255,140),width=2)
d.text(((W-w)//2-b[0],by0+22-b[1]),t,font=f,fill='white')
import math
def sun(cx,cy,r):
    pts=[]
    for i in range(42):
        a=i*math.pi/21; rr=r if i%2==0 else r*0.5
        pts.append((cx+rr*math.cos(a),cy+rr*math.sin(a)))
    d.polygon(pts,fill=GD)
for s in (-1,1):
    e=bx1+18 if s>0 else bx0-18
    for i in range(130):
        al=int(255*(1-i/130)); d.line((e+s*i,my-1,e+s*i,my+1),fill=GD+(al,))
    sun(e+s*150,my,16)
fa=ImageFont.truetype(A+'NotoKufiArabic.ttf',56); fa.set_variation_by_axes([300])
ta='يوم علم كوردستان مبارك'
bb=d.textbbox((0,0),ta,font=fa,direction='rtl',language='ar'); tw=bb[2]-bb[0]; th=bb[3]-bb[1]
py=H-(230 if H>1500 else 170); px0=(W-tw)//2-60; px1=(W+tw)//2+60; py1=py+th+60
R=(py1-py)//2; box=(px0,py,px1,py1)
mk=Image.new('L',(W,H)); ImageDraw.Draw(mk).rounded_rectangle(box,R,fill=255)
bl=c.filter(ImageFilter.GaussianBlur(22))
tint=Image.new('RGBA',(W,H),(20,20,25,70)); bl.alpha_composite(tint)
# top highlight
hl=np.zeros((H,W,4),dtype='uint8'); hh=py1-py
hl[py:py1,:,:3]=255; hl[py:py1,:,3]=(np.linspace(55,0,hh)[:,None]).astype('uint8')
bl.alpha_composite(Image.fromarray(hl))
c.paste(bl,(0,0),mk)
ov=Image.new('RGBA',(W,H)); od=ImageDraw.Draw(ov)
od.rounded_rectangle(box,R,outline=(255,255,255,150),width=2)
c.alpha_composite(ov); d=ImageDraw.Draw(c)
d.text(((W-tw)//2-bb[0],py+30-bb[1]),ta,font=fa,fill='white',direction='rtl',language='ar')
c.convert('RGB').save(out,quality=96)
