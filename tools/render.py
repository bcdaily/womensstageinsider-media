import random, math, sys, json, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "brand"))
import apply_watermark   # WomensStageInsider brand watermark (concept 3 = Trophy in the Beam)
WATERMARK = {"on": True, "concept": 3, "variant": "white", "opacity": 0.65}
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageChops
ANTON="/usr/share/fonts/truetype/sand-box/google/Anton/Anton-Regular.ttf"
BEBAS="/usr/share/fonts/truetype/sand-box/google/Bebas Neue/BebasNeue-Regular.ttf"
GOLD=(232,184,92)

def background(W,H,seed,c1,c2,floor_y):
    random.seed(seed)
    img=Image.new("RGB",(W,H),(6,5,10))
    # vertical gradient
    g=Image.new("RGB",(1,H))
    for y in range(H):
        t=y/H
        g.putpixel((0,y),(int(8+c2[0]*0.10*(1-abs(t-0.55))),int(6+c2[1]*0.08*(1-abs(t-0.55))),int(12+c2[2]*0.12*(1-abs(t-0.55)))))
    img=g.resize((W,H))
    # crowd bokeh
    bok=Image.new("RGB",(W,H),(0,0,0)); d=ImageDraw.Draw(bok)
    for i in range(int(W*H/2500)):
        x=random.uniform(0,W); y=random.uniform(H*0.28,floor_y)
        r=random.uniform(1.5,5)*(W/1080)
        col=random.choice([c1,c2,(255,220,170)])
        a=random.uniform(0.25,0.9)
        d.ellipse([x-r,y-r,x+r,y+r],fill=tuple(int(v*a) for v in col))
    bok=bok.filter(ImageFilter.GaussianBlur(1.6*W/1080))
    img=ImageChops.add(img,bok)
    # spotlight cones
    cones=Image.new("RGB",(W,H),(0,0,0)); cd=ImageDraw.Draw(cones)
    n=7
    for i in range(n):
        x=W*(0.06+0.88*i/(n-1))+random.uniform(-20,20)
        col=c1 if i%2==0 else c2
        tx=x+(W*0.5-x)*random.uniform(0.15,0.45)
        spread=W*random.uniform(0.07,0.12)
        poly=[(x-6,0),(x+6,0),(tx+spread,floor_y),(tx-spread,floor_y)]
        cd.polygon(poly,fill=tuple(int(v*0.42) for v in col))
    cones=cones.filter(ImageFilter.GaussianBlur(28*W/1080))
    img=ImageChops.add(img,cones)
    # lamp flares
    fl=Image.new("RGB",(W,H),(0,0,0)); fd=ImageDraw.Draw(fl)
    for i in range(n):
        x=W*(0.06+0.88*i/(n-1)); r=14*W/1080
        fd.ellipse([x-r,18-r,x+r,18+r],fill=(255,240,215))
    fl2=fl.filter(ImageFilter.GaussianBlur(10*W/1080))
    img=ImageChops.add(img,fl2); img=ImageChops.add(img,fl.filter(ImageFilter.GaussianBlur(2)))
    # floor: darker, with reflection
    floor=img.crop((0,int(floor_y*0.55),W,int(floor_y))).transpose(Image.FLIP_TOP_BOTTOM)
    floor=floor.resize((W,H-int(floor_y))).filter(ImageFilter.GaussianBlur(6))
    dark=Image.new("RGB",floor.size,(4,4,8))
    floor=Image.blend(dark,floor,0.45)
    img.paste(floor,(0,int(floor_y)))
    d=ImageDraw.Draw(img)
    d.line([(0,floor_y),(W,floor_y)],fill=tuple(int(v*0.6) for v in c1),width=max(2,int(3*W/1080)))
    # vignette + darken center band for text legibility
    vig=Image.new("L",(W,H),0); vd=ImageDraw.Draw(vig)
    vd.ellipse([-W*0.25,-H*0.15,W*1.25,H*1.15],fill=255)
    vig=vig.filter(ImageFilter.GaussianBlur(W*0.12))
    img=Image.composite(img,Image.new("RGB",(W,H),(0,0,0)),vig)
    return img

def fit(text,font_path,max_w,start,draw):
    s=start
    while s>10:
        f=ImageFont.truetype(font_path,s)
        if draw.textlength(text,font=f)<=max_w: return f
        s-=2
    return ImageFont.truetype(font_path,s)

def shadow_text(img,xy,text,font,fill,anchor="mm",blur=10,spread=0.85):
    W,H=img.size
    sh=Image.new("L",(W,H),0); sd=ImageDraw.Draw(sh)
    sd.text(xy,text,font=font,fill=255,anchor=anchor,stroke_width=6,stroke_fill=255)
    sh=sh.filter(ImageFilter.GaussianBlur(blur)).point(lambda p:int(p*spread))
    img.paste((0,0,0),(0,0),sh)
    d=ImageDraw.Draw(img); d.text(xy,text,font=font,fill=fill,anchor=anchor)

def render(spec):
    W,H=spec["size"]; story=H>W
    floor_y=int(H*(0.80 if not story else 0.84))
    img=background(W,H,spec.get("seed",1),tuple(spec.get("c1",(255,150,60))),tuple(spec.get("c2",(200,40,80))),floor_y)
    d=ImageDraw.Draw(img)
    margin=int(W*0.08); mw=W-2*margin
    lines=spec["headline"]
    hs=int(W*0.19)
    fonts=[fit(l,ANTON,mw,hs,d) for l in lines]
    fsz=min(f.size for f in fonts); f=ImageFont.truetype(ANTON,fsz)
    lh=int(fsz*1.08)
    y0=int(H*spec.get("top",0.30 if not story else 0.20))
    y=y0
    for l in lines:
        shadow_text(img,(W//2,y+lh//2),l,f,(255,255,255)); y+=lh
    y+=int(H*0.018)
    d=ImageDraw.Draw(img)
    d.line([(margin,y),(W-margin,y)],fill=GOLD,width=max(2,int(W/400)))
    y+=int(H*0.02)
    af=fit(spec["accent"],BEBAS,mw,int(W*0.085),d)
    shadow_text(img,(W//2,y+af.size//2),spec["accent"],af,GOLD,blur=8); y+=int(af.size*1.1)
    for extra in spec.get("list",[]):
        lf=fit(extra,BEBAS,mw,int(W*0.06),d)
        shadow_text(img,(W//2,y+lf.size//2),extra,lf,(245,240,230),blur=6); y+=int(lf.size*1.12)
    sf=fit(spec["support"],BEBAS,mw,int(W*0.062),d)
    shadow_text(img,(W//2,y+sf.size//2+int(H*0.005)),spec["support"],sf,(250,250,250),blur=6)
    y+=int(sf.size*1.2)
    if spec.get("sticker_box"):
        bx0,by0,bx1,by1=[int(v) for v in spec["sticker_box"]]
        d=ImageDraw.Draw(img,"RGBA")
        d.rounded_rectangle([bx0,by0,bx1,by1],radius=40,outline=(232,184,92,170),width=4)
        tf=ImageFont.truetype(BEBAS,int(W*0.04))
        d.text(((bx0+bx1)//2,(by0+by1)//2),spec.get("sticker_label","POLL STICKER HERE"),font=tf,fill=(232,184,92,150),anchor="mm")
    # brand watermark: default ON (white, 65%, post/story placement by aspect ratio). Opt out per spec with "watermark": false
    if WATERMARK["on"] and spec.get("watermark", True):
        img=apply_watermark.stamp_image(img,WATERMARK["concept"],WATERMARK["variant"],WATERMARK["opacity"],spec.get("wm_mode","auto"))
    img.save(spec["out"],quality=92)
    print("saved",spec["out"],"text bottom y",y)

if __name__=="__main__":
    # usage: python3 render.py specs.json [--no-watermark] [--concept N]
    args=sys.argv[1:]
    if "--no-watermark" in args: WATERMARK["on"]=False
    if "--concept" in args: WATERMARK["concept"]=int(args[args.index("--concept")+1])
    for s in json.load(open(args[0])): render(s)
