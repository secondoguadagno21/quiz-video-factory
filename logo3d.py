"""Pezzi grafici del logo QDI (scritte 3D, raggiera, stelline), usati da crea_clip.py."""
import math, os, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
QF = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(QF, "assets", "fonts", "QuizTondo-Regular.ttf")
M = Image.open(os.path.join(QF, "assets", "brand", "mascotte-3d.png")).convert("RGBA"); M = M.crop(M.getbbox())
NAVY, CIELO = (6, 20, 46), (60, 190, 255)
V, B, R, G = (0, 178, 70), (255, 255, 255), (232, 28, 38), (255, 236, 0)

def fori(m, allarga):
    """I buchi chiusi delle lettere (A, D, Q...): quello che da fuori non si raggiunge."""
    f = m.point(lambda v: 255 if v > 127 else 0); ImageDraw.floodfill(f, (0, 0), 128)
    b = f.point(lambda v: 255 if v == 0 else 0)
    return b.filter(ImageFilter.MaxFilter(allarga*2+1)).filter(ImageFilter.GaussianBlur(1)) if allarga else b

def scritta(testo, colori, size, ang=0):
    """Lettere 3D: alone azzurro, rilievo blu scuro, filo bianco, colore sfumato e riflesso."""
    f = ImageFont.truetype(FONT, size); e, filo, prof = int(size*.075), max(2, int(size*.026)), int(size*.11)
    passo = size*.045                                   # aria fra le lettere: il bordo non le copre
    xs, x = [], 0
    for c in testo: xs.append(x); x += f.getlength(c) + passo
    pad = e*2 + prof; w, h = int(x + pad*2), int(size*1.35 + pad*2)
    def disegna(sp, dx=0, dy=0):
        m = Image.new("L", (w, h), 0); d = ImageDraw.Draw(m)
        for c, x in zip(testo, xs): d.text((pad+x+dx, pad+dy), c, font=f, fill=255, stroke_width=sp)
        return m
    L = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    def stendi(col, m): s = Image.new("RGBA", (w, h), col+(0,)); s.putalpha(m); L.alpha_composite(s)
    est = disegna(e+max(2, size//60)); 
    for i in range(0, prof+1, 2): est = ImageChops.lighter(est, disegna(e+max(2, size//60), 0, i))
    stendi(CIELO, est)
    corpo = disegna(e)
    for i in range(0, prof+1, 2): corpo = ImageChops.lighter(corpo, disegna(e, 0, i))
    stendi(NAVY, corpo); stendi((24, 44, 92), disegna(e)); stendi(NAVY, disegna(e-max(1, size//90)))
    stendi(B, disegna(filo))
    for c, x, col in zip(testo, xs, colori):
        m = Image.new("L", (w, h), 0); ImageDraw.Draw(m).text((pad+x, pad), c, font=f, fill=255)
        gr = Image.new("RGBA", (w, h)); gd = ImageDraw.Draw(gr)
        for y in range(h):
            t = min(1, max(0, (y-pad-size*.28)/(size*.75))); k = 1-(.05 if col in (B, G) else .14)*t
            su = [min(255, int(v+(255-v)*.16*(1-t))) for v in col]
            gd.line([(0, y), (w, y)], fill=tuple(int(v*k) for v in su)+(255,))
        L.paste(gr, (0, 0), m)
        hl = Image.new("L", (w, h), 0); ImageDraw.Draw(hl).rectangle((0, 0, w, pad+size*.62), fill=46)
        s = Image.new("RGBA", (w, h), (255, 255, 255, 0)); s.putalpha(ImageChops.multiply(hl, m)); L.alpha_composite(s)
    stendi(NAVY, fori(disegna(0), max(1, int(size*.012))))      # buchi blu scuro: la A resta aperta
    if ang: L = L.rotate(ang, resample=Image.BICUBIC, expand=True)
    o = Image.new("RGBA", L.size, (0, 10, 40, 0)); o.putalpha(L.getchannel("A").filter(ImageFilter.GaussianBlur(size*.05)).point(lambda v: v*130//255))
    out = Image.new("RGBA", L.size, (0, 0, 0, 0)); out.alpha_composite(o, (0, int(size*.04))); out.alpha_composite(L)
    return out.crop(out.getbbox())

def raggi(w, h, cx, cy, c1, c2, n=28, luce=.75):
    im = Image.new("RGB", (w, h), c1); d = ImageDraw.Draw(im); RR = 2*(w+h)
    for i in range(0, n*2, 2):
        a, b = math.pi*i/n+.05, math.pi*(i+1)/n+.05
        d.polygon([(cx, cy), (cx+RR*math.cos(a), cy+RR*math.sin(a)), (cx+RR*math.cos(b), cy+RR*math.sin(b))], fill=c2)
    im = im.convert("RGBA")
    def alone(col, rx, ry, op, blur, inv=False):
        m = Image.new("L", (w//4, h//4), 0); ImageDraw.Draw(m).ellipse([v/4 for v in (cx-rx, cy-ry, cx+rx, cy+ry)], fill=255)
        m = m.filter(ImageFilter.GaussianBlur(blur/4)).resize((w, h))
        if inv: m = ImageChops.invert(m)
        s = Image.new("RGBA", (w, h), col+(0,)); s.putalpha(m.point(lambda v: int(v*op))); im.alpha_composite(s)
    alone((4, 14, 70), w*.5, h*.5, .75, min(w, h)*.22, True)
    if luce: alone((70, 205, 255), w*.24, h*.24, luce, min(w, h)*.13)
    return im

def stellina(im, x, y, r):
    S = Image.new("RGBA", (r*4, r*4), (0, 0, 0, 0)); c = r*2
    ImageDraw.Draw(S).ellipse((c-r*.7, c-r*.7, c+r*.7, c+r*.7), fill=(150, 230, 255, 150)); S = S.filter(ImageFilter.GaussianBlur(r*.35))
    p = [(c+(r*1.5 if i % 2 == 0 else r*.16)*math.cos(i*math.pi/4), c+(r*1.5 if i % 2 == 0 else r*.16)*math.sin(i*math.pi/4)) for i in range(8)]
    ImageDraw.Draw(S).polygon(p, fill=(255, 255, 255, 255)); im.alpha_composite(S, (int(x-c), int(y-c)))

def metti(im, g, cx, cy): im.alpha_composite(g, (int(cx-g.width/2), int(cy-g.height/2)))
def scala(g, w=None, h=None):
    k = w/g.width if w else h/g.height; return g.resize((round(g.width*k), round(g.height*k)), Image.LANCZOS)

