from PIL import Image, ImageDraw, ImageFont, ImageEnhance, ImageFilter
import os
BASE=os.path.dirname(os.path.abspath(__file__)); S=os.path.join(BASE,"styles")
FB="/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"; FR="/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"; SER="/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc"
W,H=1080,1440
canvas=Image.new("RGB",(W,H)); px=canvas.load()
top=(122,10,18); bottom=(176,18,28)
for y in range(H):
    t=y/H; row=tuple(int(top[i]+(bottom[i]-top[i])*t) for i in range(3))
    for x in range(W): px[x,y]=row
d=ImageDraw.Draw(canvas,"RGBA")
d.rounded_rectangle([18,18,W-19,H-19],radius=28,outline=(232,190,105,255),width=3)
def font(p,s): return ImageFont.truetype(p,s)
def fit(text,p,ms,mw):
    s=ms
    while s>20 and d.textlength(text,font=font(p,s))>mw: s-=2
    return font(p,s)
pill="2027 羊年新款 · 多款可选"; pf=font(FB,34); tw=d.textlength(pill,font=pf)
pw,ph=int(tw+56),58; px0,py0=(W-pw)//2,46
d.rounded_rectangle([px0,py0,px0+pw,py0+ph],radius=29,fill=(240,198,110,255))
d.text((W//2,py0+ph//2),pill,font=pf,fill=(122,10,18),anchor="mm")
head="羊羊得亿｜毛绒挂件"
d.text((W//2,158),head,font=fit(head,SER,72,W-120),fill=(255,246,224),anchor="mm",stroke_width=1,stroke_fill=(90,5,10))
sub="吉山羊 · 抱元宝 · 抱福袋 · 提灯笼 · 小马款"
d.text((W//2,216),sub,font=fit(sub,FB,36,W-120),fill=(245,205,125),anchor="mm")
def load(name):
    im=Image.open(os.path.join(S,name)).convert("RGB")
    im=ImageEnhance.Color(im).enhance(1.06); im=ImageEnhance.Contrast(im).enhance(1.04); im=ImageEnhance.Sharpness(im).enhance(1.2)
    return im
def mask(size,r):
    m=Image.new("L",size,0); ImageDraw.Draw(m).rounded_rectangle([0,0,size[0]-1,size[1]-1],radius=r,fill=255); return m
def paste(name,x,y,w,h,r=28):
    im=load(name); # center crop to aspect
    tw,th=w,h; iw,ih=im.size; scale=max(tw/iw,th/ih); nw,nh=int(iw*scale),int(ih*scale)
    im=im.resize((nw,nh),Image.LANCZOS); l=(nw-tw)//2; t=(nh-th)//2; im=im.crop((l,t,l+tw,t+th))
    canvas.paste(im,(x,y),mask((w,h),r))
    dd=ImageDraw.Draw(canvas,"RGBA"); dd.rounded_rectangle([x,y,x+w-1,y+h-1],radius=r,outline=(240,198,110,255),width=3)
# hero left big, right column 2
paste("white.jpg",60,252,620,620,36)
paste("red.jpg",700,252,320,300)
paste("brown.jpg",700,572,320,300)
# bottom row 4 styles
row=[("yuanbao.jpg","抱元宝"),("fudai.jpg","抱福袋"),("lantern.jpg","提灯笼"),("koi.jpg","抱锦鲤")]
bw=225; gap=20; x0=(W-(bw*4+gap*3))//2
for i,(name,label) in enumerate(row):
    x=x0+i*(bw+gap); paste(name,x,896,bw,bw,24)
    dd=ImageDraw.Draw(canvas,"RGBA")
    dd.rounded_rectangle([x+38,896+bw-44,x+bw-38,896+bw-8],radius=18,fill=(122,10,18,210))
    dd.text((x+bw//2,896+bw-26),label,font=font(FB,26),fill=(255,246,224),anchor="mm")
# second row: scarf + horses + text card
row2=[("scarf.jpg","戴围脖"),("horse-white.jpg","白小马"),("horse-red.jpg","红小马")]
for i,(name,label) in enumerate(row2):
    x=x0+i*(bw+gap); paste(name,x,1144,bw,190,24)
    dd=ImageDraw.Draw(canvas,"RGBA")
    dd.rounded_rectangle([x+38,1144+190-44,x+bw-38,1144+190-8],radius=18,fill=(122,10,18,210))
    dd.text((x+bw//2,1144+190-26),label,font=font(FB,26),fill=(255,246,224),anchor="mm")
x=x0+3*(bw+gap)
d=ImageDraw.Draw(canvas,"RGBA")
d.rounded_rectangle([x,1144,x+bw,1144+190],radius=24,fill=(240,198,110,255))
d.text((x+bw//2,1196),"24款可选",font=font(FB,40),fill=(122,10,18),anchor="mm")
d.text((x+bw//2,1252),"包包挂饰",font=font(FB,32),fill=(122,10,18),anchor="mm")
d.text((x+bw//2,1296),"新年小礼物",font=font(FR,28),fill=(122,10,18),anchor="mm")
pts="毛绒公仔钥匙扣  ·  羊年吉祥物  ·  送礼自用"
d.text((W//2,1384),pts,font=fit(pts,FB,38,W-120),fill=(255,246,224),anchor="mm")
out=os.path.join(BASE,"main-optimized.jpg"); canvas.save(out,"JPEG",quality=92); print(out,os.path.getsize(out))
