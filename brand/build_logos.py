#!/usr/bin/env python3
"""Builds the WomensStageInsider watermark logo concepts (SVG -> PNG, transparent).
Text is converted to vector paths so spelling is exact and no fonts are needed to re-render.
Run: /workspace/.venv-brand/bin/python build_logos.py"""
import io, os
import cairosvg
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from PIL import Image, ImageChops

HERE = os.path.dirname(os.path.abspath(__file__))
G = "/usr/share/fonts/truetype/sand-box/google/"
FONTS = {"anton": G + "Anton/Anton-Regular.ttf",
         "barlow": G + "Barlow Condensed/BarlowCondensed-Bold.ttf"}
_cache = {}
GOLD, WHITE, DARK = "#E2B04A", "#FFFFFF", "#0E0A14"

def font(name):
    if name not in _cache:
        f = TTFont(FONTS[name]); _cache[name] = (f, f.getGlyphSet(), f.getBestCmap(), f["head"].unitsPerEm)
    return _cache[name]

def text_w(txt, fn, size, track=0):
    f, gs, cmap, upm = font(fn)
    return sum(f["hmtx"][cmap[ord(c)]][0] * size / upm + track for c in txt) - track

def text_d(txt, fn, size, x, y, anchor="middle", track=0):
    """SVG path data for text, baseline at y."""
    f, gs, cmap, upm = font(fn)
    w = text_w(txt, fn, size, track)
    cx = x - (w / 2 if anchor == "middle" else w if anchor == "end" else 0)
    s = size / upm
    pen = SVGPathPen(gs); 
    for c in txt:
        g = cmap[ord(c)]
        tp = TransformPen(pen, (s, 0, 0, -s, cx, y))
        gs[g].draw(tp)
        cx += f["hmtx"][g][0] * s + track
    return pen.getCommands()

class Ctx:
    """mode: color | ink (white ink) | cut (knockouts) | unc (restores ink inside knockouts)
    roles: bg, gold, white, glow, cut (dark text/shape on gold), unc (gold line drawn inside a cut shape)"""
    def __init__(s, mode): s.mode = mode
    def fill(s, role, op=1.0):
        m = s.mode
        if m == "color":
            col = {"gold": GOLD, "white": WHITE, "bg": DARK, "cut": DARK, "glow": GOLD, "unc": GOLD}[role]
            return f'fill="{col}" fill-opacity="{op}"'
        if m == "ink":
            if role in ("bg", "cut"): return 'fill="none"'
            return f'fill="#fff" fill-opacity="{op * (0.9 if role=="glow" else 1)}"'
        if m == "cut": return 'fill="#000"' if role == "cut" else 'fill="none"'
        return 'fill="#000"' if role == "unc" else 'fill="none"'
    def stroke(s, role, w, op=1.0):
        m = s.mode
        j = 'stroke-linejoin="round" stroke-linecap="round"'
        if m in ("cut", "unc"):
            want = "cut" if m == "cut" else "unc"
            return f'stroke="#000" stroke-width="{w}" {j}' if role == want else 'stroke="none"'
        if role == "bg" or (m == "ink" and role == "cut"): return 'stroke="none"'
        col = {"gold": GOLD, "glow": GOLD, "white": WHITE, "cut": DARK, "unc": GOLD}[role] if m == "color" else "#fff"
        return f'stroke="{col}" stroke-width="{w}" stroke-opacity="{op}" {j}'

def svg_wrap(w, h, body):
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">{body}</svg>'

# ---------- shared bodybuilding pieces ----------
import math
def torso_path(cx, top, s):
    half = [(6,44),(20,50),(42,56),(47,72),(45,100),(23,148),(35,185),(34,215),(28,262),(25,298),(8,298),(7,262),(3,225),(0,206)]
    pts = [(cx + x*s, top + y*s) for x, y in half]
    mir = [(2*cx - x, y) for x, y in reversed(pts)]
    return "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts + mir) + " Z"

def figure(c, role, cx, top, s, pose=None, line="cut"):
    """Bikini-division FRONT POSE silhouette (design box ~200 x 300, centered on cx, ~7.75 heads tall).
    Per IFBB/NPC front stance: facing the judges, erect, one hand on hip with elbow out, other arm hanging
    slightly out from the body with open palm, weight on one leg, other leg slightly forward with the knee turned in,
    feet close together (not a symmetrical straddle), shoulders back, hair down, two-piece, slim heels.
    `line` = role used for the contrast lines (bikini + hair)."""
    def tr(d):
        res, i = [], 0
        for t in d.replace(",", " ").split():
            if t.isalpha(): res.append(t); i = 0; continue
            v = float(t)
            res.append(f"{(cx + v*s) if i % 2 == 0 else (top + v*s):.1f}"); i += 1
        return " ".join(res)
    torso = ("M -5,42 L 5,42 Q 24,45 34,56 Q 33,66 29,80 Q 25,96 12,115 Q 24,128 27,150 Q 26,162 21,170 "
             "L -23,170 Q -31,160 -30,148 Q -24,128 -12,115 Q -25,96 -29,80 Q -33,66 -34,56 Q -24,45 -5,42 Z")
    stand = ("M -30,150 Q -32,188 -22,214 Q -24,240 -21,255 Q -17,270 -16,285 L -15,296 L -7,296 L -8,285 "
             "Q -6,262 -6,246 Q -4,230 -7,214 Q -3,185 -2,165 Z")
    fwd = ("M -2,160 Q 0,190 3,214 Q 2,240 5,255 Q 9,270 9,285 L 8,298 L 20,297 L 18,285 "
           "Q 22,262 23,248 Q 22,232 19,214 Q 26,185 25,162 Z")
    hair = ("M -15,12 Q -14,-3 0,-3 Q 14,-3 15,12 Q 22,38 23,64 Q 25,84 21,94 Q 15,99 12,90 L 12,60 Q 10,42 6,36 "
            "L -6,36 Q -10,42 -12,60 L -12,90 Q -15,99 -21,94 Q -25,84 -23,64 Q -22,38 -15,12 Z")
    b = []
    for d in (torso, stand, fwd, hair):
        b.append(f'<path d="{tr(d)}" {c.fill(role)} {c.stroke(role,2*s)} />')
    def pl(pts, w):
        return f'<polyline points="{" ".join(f"{cx+x*s:.1f},{top+y*s:.1f}" for x,y in pts)}" fill="none" {c.stroke(role,w*s)} />'
    b.append(f'<circle cx="{cx+29.5*s:.1f}" cy="{top+59*s:.1f}" r="{8.5*s:.1f}" {c.fill(role)} />')   # capped delts
    b.append(f'<circle cx="{cx-29.5*s:.1f}" cy="{top+59*s:.1f}" r="{8.5*s:.1f}" {c.fill(role)} />')
    b.append(pl([(31,58),(50,100),(28,143)], 10.5))        # hand on hip, elbow out
    b.append(pl([(-31,58),(-39,112),(-42,150)], 10))       # other arm hangs slightly out
    b.append(f'<circle cx="{cx+41*s:.1f}" cy="{top+80*s:.1f}" r="{6*s:.1f}" {c.fill(role)} />')     # biceps / triceps hint
    b.append(f'<circle cx="{cx-35*s:.1f}" cy="{top+82*s:.1f}" r="{6*s:.1f}" {c.fill(role)} />')
    b.append(f'<ellipse cx="{cx-44*s:.1f}" cy="{top+164*s:.1f}" rx="{4.8*s:.1f}" ry="{10.5*s:.1f}" transform="rotate(6 {cx-44*s:.1f} {top+164*s:.1f})" {c.fill(role)} />')  # open palm
    b.append(pl([(-14,292),(-14,302)], 2.4))             # slim heels
    b.append(pl([(10,292),(10,302)], 2.4))
    b.append(f'<path d="{tr("M 0,48 L 0,32")}" fill="none" {c.stroke(role,8*s)} />')  # neck
    b.append(f'<ellipse cx="{cx}" cy="{top+18.5*s:.1f}" rx="{13.5*s:.1f}" ry="{18.5*s:.1f}" {c.fill(role)} />')
    lw = 2.3 * s
    # face outline + hair edges (separate face and hair from the shoulders) + wavy tips
    b.append(f'<path d="{tr("M -9.5,12 Q -9.5,36 0,37 Q 9.5,36 9.5,12 M -9.5,13 Q -6,3 4,2 Q 9,5 9.5,12")}" fill="none" {c.stroke(line,lw)} />')
    b.append(f'<path d="{tr("M -10,39 Q -17,50 -18,66 Q -19,80 -16,92 M 10,39 Q 17,50 18,66 Q 19,80 16,92 M -23,92 Q -18,87 -16,92 M 23,92 Q 18,87 16,92")}" fill="none" {c.stroke(line,lw*0.8)} />')
    # muscle contour lines: delt caps, lat sweep, ab line, quad separation, calves
    cl = lw * 0.85
    b.append(f'<path d="{tr("M 24,49 Q 32,58 30,70 M -24,49 Q -32,58 -30,70 M 25,88 Q 20,100 13,110 M -25,88 Q -20,100 -13,110")}" fill="none" {c.stroke(line,cl)} />')
    b.append(f'<path d="{tr("M 0,106 L 0,146 M -5,119 L 5,119 M -5,132 L 5,132")}" fill="none" {c.stroke(line,cl)} />')
    b.append(f'<path d="{tr("M -20,180 Q -17,198 -14,214 M 10,182 Q 13,198 12,214 M -16,240 Q -13,256 -13,272 M 15,238 Q 14,254 14,270")}" fill="none" {c.stroke(line,cl)} />')
    # two-piece
    b.append(f'<path d="{tr("M -17,82 Q -9,98 -1,84 M 17,82 Q 9,98 1,84 M -18,101 Q 0,108 18,101")}" fill="none" {c.stroke(line,lw)} />')
    b.append(f'<path d="{tr("M -27,152 Q -12,168 0,173 Q 12,168 24,152 M -27,151 L 24,151")}" fill="none" {c.stroke(line,lw)} />')
    return "".join(b)

def dumbbell(c, role, cx, cy, s, cutrole=None):
    """Horizontal hex-less dumbbell centered at cx,cy; width ~ 120*s."""
    b = [f'<rect x="{cx-30*s:.1f}" y="{cy-5*s:.1f}" width="{60*s:.1f}" height="{10*s:.1f}" {c.fill(role)} />']
    for sx in (-1, 1):
        b.append(f'<rect x="{cx+sx*30*s-(0 if sx>0 else 14*s):.1f}" y="{cy-22*s:.1f}" width="{14*s:.1f}" height="{44*s:.1f}" rx="{3*s:.1f}" {c.fill(role)} />')
        b.append(f'<rect x="{cx+sx*46*s-(0 if sx>0 else 10*s):.1f}" y="{cy-15*s:.1f}" width="{10*s:.1f}" height="{30*s:.1f}" rx="{3*s:.1f}" {c.fill(role)} />')
    return "".join(b)

def plate(c, role, cx, cy, r, cutrole="cut"):
    return (f'<circle cx="{cx}" cy="{cy}" r="{r}" {c.fill(role)} />'
            f'<circle cx="{cx}" cy="{cy}" r="{r*0.72:.1f}" fill="none" {c.stroke(role,r*0.07) if False else ""} />'
            f'<circle cx="{cx}" cy="{cy}" r="{r*0.26:.1f}" {c.fill(cutrole)} />')

# ---------- Concept 1: round medallion, lat-spread silhouette in a spotlight ----------
def concept1(c):
    W, H = 600, 720
    b = [f'<circle cx="300" cy="300" r="290" {c.fill("bg")} />']
    b.append(f'<path d="M262,14 L338,14 L520,470 L80,470 Z" {c.fill("glow",0.20)} />')
    b.append(f'<ellipse cx="300" cy="470" rx="200" ry="26" {c.fill("glow",0.30)} />')
    b.append(figure(c, "gold", 300, 40, 1.38))
    # dumbbells resting on the stage floor
    b.append(dumbbell(c, "gold", 135, 455, 0.95))
    b.append(dumbbell(c, "gold", 465, 455, 0.95))
    b.append(f'<circle cx="300" cy="300" r="290" fill="none" {c.stroke("gold",12)} />')
    b.append(f'<circle cx="300" cy="300" r="268" fill="none" {c.stroke("white",3,0.9)} />')
    # ribbon with WSI
    b.append(f'<path d="M70,500 L530,500 L560,545 L530,590 L70,590 L40,545 Z" {c.fill("gold")} />')
    b.append(f'<path d="{text_d("WSI","anton",118,300,584,track=10)}" {c.fill("cut")} />')
    # BODYBUILDING NEWS tab
    b.append(f'<path d="M60,606 L540,606 L540,684 L60,684 Z" {c.fill("white")} />')
    b.append(f'<path d="{text_d("BODYBUILDING","anton",52,300,652,track=8)}" {c.fill("cut")} />')
    b.append(f'<path d="{text_d("NEWS","barlow",26,300,678,track=18)}" {c.fill("cut")} />')
    return svg_wrap(W, H, "".join(b)), W, H

# ---------- Concept 2: horizontal scoreboard plate ----------
def concept2(c):
    W, H = 1060, 400
    b = []
    outline = "M30,40 L1030,40 L1030,300 L1000,330 L30,330 Z"
    b.append(f'<path d="{outline}" {c.fill("bg")} />')
    b.append(f'<path d="{outline}" fill="none" {c.stroke("gold",8)} />')
    # gold block: double-biceps figure + WSI
    b.append(f'<path d="M30,40 L440,40 L400,330 L30,330 Z" {c.fill("gold")} />')
    b.append(figure(c, "cut", 112, 52, 0.9, line="unc"))
    b.append(f'<path d="{text_d("WSI","anton",136,300,244,track=4)}" {c.fill("cut")} />')
    b.append(f'<path d="M440,40 L470,40 L430,330 L400,330 Z" {c.fill("white")} />')
    # name
    b.append(f'<path d="{text_d("WOMENS STAGE","anton",78,760,142,track=6)}" {c.fill("white")} />')
    b.append(f'<path d="{text_d("INSIDER","anton",78,760,222,track=20)}" {c.fill("gold")} />')
    # BODYBUILDING NEWS strip with plate accents
    b.append(f'<path d="M490,246 L1030,246 L1030,300 L1000,330 L490,330 Z" {c.fill("gold")} />')
    b.append(f'<path d="{text_d("BODYBUILDING NEWS","anton",50,760,313,track=7)}" {c.fill("cut")} />')
    return svg_wrap(W, H, "".join(b)), W, H

# ---------- Concept 3: spotlight beam, posing figure, trophy ----------
def trophy(c, cx, base, k=1.0):
    b = []
    b.append(f'<rect x="{cx-70*k}" y="{base-26*k}" width="{140*k}" height="{26*k}" {c.fill("gold")} />')
    b.append(f'<rect x="{cx-48*k}" y="{base-48*k}" width="{96*k}" height="{22*k}" {c.fill("gold")} />')
    b.append(f'<path d="M{cx-14*k},{base-48*k} L{cx+14*k},{base-48*k} L{cx+10*k},{base-100*k} L{cx-10*k},{base-100*k} Z" {c.fill("gold")} />')
    top = base - 250*k
    b.append(f'<path d="M{cx-85*k},{top} L{cx+85*k},{top} C{cx+85*k},{top+105*k} {cx+45*k},{base-100*k} {cx},{base-100*k} C{cx-45*k},{base-100*k} {cx-85*k},{top+105*k} {cx-85*k},{top} Z" {c.fill("gold")} />')
    for sx in (-1, 1):
        b.append(f'<path d="M{cx+sx*85*k},{top+20*k} C{cx+sx*140*k},{top+15*k} {cx+sx*140*k},{top+95*k} {cx+sx*62*k},{top+110*k}" fill="none" {c.stroke("gold",14*k)} />')
    sc, sy, R, r = cx, top + 62*k, 38*k, 16*k
    pts = []
    for i in range(10):
        a = -math.pi/2 + i*math.pi/5; rad = R if i % 2 == 0 else r
        pts.append(f"{sc+rad*math.cos(a):.1f},{sy+rad*math.sin(a):.1f}")
    b.append(f'<polygon points="{" ".join(pts)}" {c.fill("cut")} />')
    return "".join(b)

def concept3(c):
    W, H = 600, 860
    b = []
    beam = "M252,10 L348,10 L560,560 L40,560 Z"
    b.append(f'<path d="{beam}" {c.fill("bg")} />')
    b.append(f'<path d="{beam}" {c.fill("glow",0.22)} />')
    b.append(f'<path d="{beam}" fill="none" {c.stroke("gold",7)} />')
    b.append(f'<rect x="232" y="0" width="136" height="34" rx="10" {c.fill("white")} />')
    b.append(f'<ellipse cx="300" cy="560" rx="260" ry="34" {c.fill("gold")} />')
    b.append(f'<ellipse cx="300" cy="560" rx="214" ry="24" {c.fill("bg")} />')
    # double-biceps figure standing in the beam, trophy at her side, dumbbell opposite
    b.append(figure(c, "gold", 300, 130, 1.3))
    b.append(trophy(c, 462, 548, 0.5))
    b.append(dumbbell(c, "gold", 140, 535, 0.8))
    # wordmark + ribbon
    b.append(f'<path d="{text_d("WSI","anton",160,300,740,track=18)}" {c.fill("white")} />')
    b.append(f'<path d="M40,760 L560,760 L585,810 L560,860 L40,860 L15,810 Z" {c.fill("gold")} />')
    b.append(f'<path d="{text_d("BODYBUILDING","anton",56,300,812,track=8)}" {c.fill("cut")} />')
    b.append(f'<path d="{text_d("STAGE NEWS","barlow",34,300,848,track=16)}" {c.fill("cut")} />')
    return svg_wrap(W, H, "".join(b)), W, H

CONCEPTS = {1: concept1, 2: concept2, 3: concept3}

def render(svg, w, h, scale=2):
    png = cairosvg.svg2png(bytestring=svg.encode(), output_width=w*scale, output_height=h*scale)
    return Image.open(io.BytesIO(png)).convert("RGBA")

def main():
    for n, fn in CONCEPTS.items():
        svg_c, w, h = fn(Ctx("color"))
        open(f"{HERE}/logo-concept-{n}.svg", "w").write(svg_c)
        color = render(svg_c, w, h)
        ink = render(fn(Ctx("ink"))[0], w, h)
        cut = render(fn(Ctx("cut"))[0], w, h)
        unc = render(fn(Ctx("unc"))[0], w, h)
        cutA = ImageChops.subtract(cut.getchannel("A"), unc.getchannel("A"))
        a = ImageChops.multiply(ink.getchannel("A"), ImageChops.invert(cutA))
        white = Image.new("RGBA", color.size, (255, 255, 255, 0)); white.putalpha(a)
        color.save(f"{HERE}/logo-concept-{n}.png")
        white.save(f"{HERE}/logo-concept-{n}-white.png")
        print(n, color.size)

if __name__ == "__main__":
    main()
