"""Giochi a immagini (Panda Quiz; stile di famiglia con Quiz Divertenti Italia: font tondo, giallo limone, card bianche, bordi blu scuro).
Tipi di livello: intruso (griglia), ombra (sagoma che si svela), manca (pezzo di puzzle), nascosto (oggetto nella confusione), scegli (2 foto).
Uso: python panda.py gioco_immagini.py quiz/en/x.json uscita.mp4 [--foto 5,12.5]      Voci: registra_battute.py. Foto libere: cerca_foto.py."""
import hashlib, io, json, math, os, random, subprocess, sys, wave
from functools import lru_cache
from multiprocessing import Pool
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageOps
import crea_clip as C
from crea_clip import posa, rimbalzo, lim, lampo, faccia, pillola, coriandoli, ombra, testo, emoji, NAVY, G, B, W, H, FPS
from logo3d import raggi, scala
SR = 44100; a_ = sys.argv[1:]; Q = json.load(open(a_[0], encoding="utf-8")); L = Q["livelli"]
FOTO = os.path.join("assets", "bonus", os.path.splitext(os.path.basename(a_[0]))[0])
X0, Y0, X1, Y1 = 60, 168, 1860, 940; PW, PH = X1-X0, Y1-Y0               # il riquadro del gioco
COL = [((0, 120, 225), (20, 160, 255)), ((205, 16, 26), (245, 44, 48)), ((12, 62, 185), (30, 100, 235)), ((225, 45, 60), (255, 88, 92)), ((0, 150, 215), (45, 190, 250)), ((165, 10, 35), (215, 30, 50))]   # colori di Panda: azzurro e rosso, alternati
DC = {"EASY": (39, 190, 100), "MEDIUM": (255, 160, 0), "HARD": (235, 50, 50), "IMPOSSIBLE": (140, 40, 220), "BONUS": (255, 70, 160)}

def durata(n):
    f = os.path.join(Q["voci"], f"{n:02d}.wav")
    if not os.path.exists(f): return 0
    with wave.open(f) as w: return w.getnframes()/w.getframerate()
# ---- tempi: ogni livello ha entrata, gioco con barra, soluzione ----
INTRO = max(4.4, durata(0)+.7); GIOCO = Q.get("secondi", 6); T0 = []; t = INTRO
for k, l in enumerate(L):
    vo, sv = durata(1+2*k), durata(2+2*k); l["inizio"] = max(.9, vo*.6); l["sv"] = l["inizio"]+l.get("secondi", GIOCO); l["dur"] = l["sv"]+max(2.5, sv+.55); T0.append(t); t += l["dur"]
FINE = t; DUR = t+max(4.2, durata(1+2*len(L))+1)

# ---- immagini ----
def foto(voce):
    f = os.path.join(FOTO, hashlib.sha1(voce.encode()).hexdigest()[:12]+".jpg")
    if not os.path.exists(f):
        import cerca_foto as cf
        os.makedirs(FOTO, exist_ok=True); url, autore, _ = cf.trova(voce); Image.open(io.BytesIO(cf.cm.scarica(url))).convert("RGB").save(f, quality=93)
        open(os.path.join(FOTO, "crediti.txt"), "a", encoding="utf-8").write(autore+"\n")
    return Image.open(f).convert("RGB")
def maschera(w, h, r): m = Image.new("L", (w*2, h*2), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w*2-1, h*2-1), r*2, fill=255); return m.resize((w, h), Image.LANCZOS)
def cornice(im, r=44, b=9):                                      # card della famiglia: foto, bordo bianco, contorno blu scuro
    w, h = im.size; g = Image.new("RGBA", (w+4*b, h+4*b), (0, 0, 0, 0))
    g.paste(NAVY, (0, 0), maschera(w+4*b, h+4*b, r+2*b)); g.paste((255, 255, 255), (b, b), maschera(w+2*b, h+2*b, r+b)); g.paste(im.convert("RGB"), (2*b, 2*b), maschera(w, h, r)); return g
@lru_cache(None)
def em(cod, lato): m = Image.open(f"{C.BR}/emoji3d/{cod}.png").convert("RGBA"); m = m.crop(m.getbbox()); z = min(lato/m.width, lato/m.height); return m.resize((round(m.width*z), round(m.height*z)), Image.LANCZOS)
@lru_cache(None)
def grigia(cod, lato): m = em(cod, lato); g = ImageOps.grayscale(m).point(lambda v: 150+v*80//255); return Image.merge("RGBA", (g, g, g, m.getchannel("A").point(lambda v: v*55//100)))
@lru_cache(None)
def carta(col=(255, 250, 238)): return cornice(Image.new("RGB", (PW, PH), tuple(col)))
@lru_cache(None)
def paesaggio():                                                 # neve, colline e abeti: sfondo per le sagome
    g = Image.new("RGB", (PW, PH)); d = ImageDraw.Draw(g); rnd = random.Random(4)
    for y in range(PH): v = y/PH; d.line((0, y, PW, y), fill=(int(120+120*v), int(195+45*v), 250))
    d.ellipse((-300, 430, 1100, 1300), fill=(222, 238, 252)); d.ellipse((800, 400, 2300, 1300), fill=(232, 244, 254))
    for x, h in ((70, 330), (215, 250), (350, 200), (1450, 220), (1580, 300), (1730, 360)): t = em("1f384", h); g.paste(t, (x-t.width//2, 590-t.height+h//6), t)
    d.ellipse((-200, 575, PW+200, 1250), fill=(255, 255, 255)); return cornice(g)
def pezzo(lato):                                                 # forma di puzzle: quadrato con due linguette e due incavi
    k = 4; s = int(lato*k/1.5); o = (lato*k-s)//2; m = Image.new("L", (lato*k, lato*k), 0); d = ImageDraw.Draw(m); r = int(s*.15); c = lato*k//2
    d.rounded_rectangle((o, o, o+s, o+s), s//16, fill=255)
    for x, y, f in ((c, o-r*.55, 255), (o+s+r*.55, c, 255), (c, o+s-r*.55, 0), (o+r*.55, c, 0)): d.ellipse((x-r, y-r, x+r, y+r), fill=f)
    return m.resize((lato, lato), Image.LANCZOS)
def bordata(g, sp=7):
    L_ = Image.new("RGBA", (g.width+6*sp, g.height+6*sp), (0, 0, 0, 0)); a = Image.new("L", L_.size, 0); a.paste(g.getchannel("A"), (3*sp, 3*sp))
    for col, n in ((NAVY, 4*sp+1), ((255, 255, 255), 2*sp+1)): L_.paste(col, (0, 0), a.filter(ImageFilter.MaxFilter(n)))
    L_.alpha_composite(g, (3*sp, 3*sp)); return L_
@lru_cache(None)
def prep(k):
    """Tutto quello che nel livello non cambia da un fotogramma all'altro."""
    l = L[k]; rnd = random.Random(l.get("seme", 11+k)); t = l["tipo"]
    if t == "intruso":
        c, r = l["col"], l["righe"]; dx, dy = (PW-60)/c, (PH-50)/r; lato = int(min(dx, dy)*.86)
        return dict(lato=lato, posti=[(X0+30+dx*(i % c+.5), Y0+25+dy*(i//c+.5)) for i in range(c*r)])
    if t == "ombra":
        f = os.path.join(FOTO, f"sagoma{k}.png")
        if not os.path.exists(f):
            from rembg import remove, new_session                # modello leggero: quello predefinito finisce la memoria del PC
            remove(foto(l["foto"]), session=new_session('u2netp')).save(f)
        g = Image.open(f).convert("RGBA"); g.putalpha(g.getchannel("A").point(lambda v: 0 if v < 110 else min(255, (v-110)*3))); g = g.crop(g.getbbox()); z = min(1250/g.width, 715/g.height); g = g.resize((round(g.width*z), round(g.height*z)), Image.LANCZOS)
        n = Image.new("RGBA", g.size, (12, 16, 45, 255)); n.putalpha(g.getchannel("A")); return dict(vera=ombra(bordata(g, 4)), nera=ombra(bordata(n, 4)), w=g.width)
    if t == "manca":
        w, h, s = 1160, PH, 300; f = ImageOps.fit(foto(l["foto"]), (w, h), Image.LANCZOS); m = pezzo(s); bx, by = int(l["buco"][0]*w), int(l["buco"][1]*h)
        def ritaglia(x, y): g = f.crop((x, y, x+s, y+s)).convert("RGBA"); g.putalpha(m); return ombra(bordata(g, 4), 8, 8)
        buco = f.copy(); buco.paste((255, 255, 255), (bx, by), m); d = Image.new("RGB", (s, s), NAVY); buco.paste(d, (bx, by), m.filter(ImageFilter.MinFilter(9)))
        q = testo("?", "G", h=150); buco = buco.convert("RGBA"); buco.alpha_composite(q, (bx+(s-q.width)//2, by+(s-q.height)//2))
        P = [p for p in ((int(x*w), int(y*h)) for x, y in l.get("finti", [[.62, .05], [.40, .55], [.70, .45]]))]; P.insert(l["giusta"], (bx, by))
        return dict(buco=ombra(cornice(buco)), intera=ombra(cornice(f)), pezzi=[ritaglia(*p) for p in P], dove=(X0+bx+s/2, Y0+by+s/2))
    if t == "nascosto":
        im = Image.new("RGB", (PW, PH), (20, 70, 60)); n = 0; gx, gy = 15, 7; cel = [(i, j) for i in range(gx) for j in range(gy)]; rnd.shuffle(cel); cx, cy = l.get("dove", [.69, .63]); cx, cy = int(cx*PW), int(cy*PH)
        def metti(cod, x, y, lato, ang): g = em(cod, lato).rotate(ang, expand=True, resample=Image.BICUBIC); g = ombra(g, 5, 5); im.paste(g, (int(x-g.width/2), int(y-g.height/2)), g)
        for strato in (0, 1):
            for i, j in cel:
                x, y = (i+.5+rnd.uniform(-.3, .3))*PW/gx, (j+.5+rnd.uniform(-.3, .3))*PH/gy
                if strato and math.hypot(x-cx, y-cy) < 135: continue
                metti(rnd.choice(l["intorno"]), x, y, rnd.randint(130, 185), rnd.randint(-35, 35))
        metti(l["cosa"], cx, cy, 118, 14)
        for a in (200, 335, 95): metti(rnd.choice(l["intorno"][:3]), cx+108*math.cos(math.radians(a)), cy+108*math.sin(math.radians(a)), 135, rnd.randint(-30, 30))
        s = ImageOps.grayscale(im).point(lambda v: 40+v*110//255).convert("RGB"); return dict(piena=ombra(cornice(im)), spenta=ombra(cornice(s)), dove=(X0+cx, Y0+cy))
    w, h = 846, 650
    return dict(carte=[ombra(_scelta(ImageOps.fit(foto(l[c][1]), (w, h), Image.LANCZOS), l[c][0])) for c in "ab"])
def _scelta(f, nome):
    g = Image.new("RGB", (f.width, f.height+118), (255, 255, 255)); g.paste(f, (0, 0)); g = cornice(g); t = testo(nome, "B", h=104, size=220); t = scala(t, w=f.width-50) if t.width > f.width-50 else t
    g.alpha_composite(t, ((g.width-t.width)//2, 18+f.height+59-t.height//2)); return g

# ---- pezzi comuni ----
@lru_cache(None)
def raggiera(k): return raggi(2300, 2300, 1150, 1150, *COL[k % len(COL)], 16, .6).convert("RGB")
NEVE = [(random.Random(i).uniform(0, W), random.Random(i+99).uniform(40, 110), random.Random(i+500).randint(4, 12), random.Random(i+7).uniform(0, 6)) for i in range(70)]
def fondo(k, T):
    f = raggiera(k).rotate(-T*7, resample=Image.BICUBIC).crop((190, 610, 2110, 1690)).convert("RGBA"); d = ImageDraw.Draw(f)
    if Q.get("neve", True):
        for x, v, r, s in NEVE: y = (s*200+v*T) % (H+40)-20; x += 22*math.sin(T*1.3+s); d.ellipse((x-r, y-r, x+r, y+r), fill=(255, 255, 255))
    return f
@lru_cache(None)
def cappello(h):                                                 # cappello di Natale del Panda, disegnato qui
    k = 3; g = Image.new("RGBA", (300*k, 240*k), (0, 0, 0, 0)); d = ImageDraw.Draw(g); P = [(x*k, y*k) for x, y in ((45, 175), (80, 85), (150, 30), (225, 45), (270, 120), (245, 128), (212, 95), (235, 175))]
    d.polygon(P, fill=(225, 25, 40)); d.line(P+[P[0]], fill=NAVY, width=7*k, joint="curve"); d.rounded_rectangle((25*k, 160*k, 255*k, 215*k), 27*k, fill=(255, 255, 255), outline=NAVY, width=6*k); d.ellipse((230*k, 100*k, 290*k, 160*k), fill=(255, 255, 255), outline=NAVY, width=6*k)
    return scala(g, h=h)
@lru_cache(None)
def panda(pose, h):
    m = faccia(pose, h); c = cappello(int(h*.33)); g = Image.new("RGBA", (m.width, m.height+int(h*.2)), (0, 0, 0, 0)); g.alpha_composite(m, (0, int(h*.2))); g.alpha_composite(c.rotate(6, expand=True, resample=Image.BICUBIC), (int(m.width*Q.get("cx", .36)), 0)); return g if Q.get("neve", True) else m
@lru_cache(None)
def testa(h): m = Image.open(os.path.join("assets", "brand-panda", "testa", "mascotte-3d-stupita.png")).convert("RGBA"); return ombra(scala(m.crop(m.getbbox()), h=h), 6, 6)
@lru_cache(None)
def numero(n):
    k = 3; g = Image.new("RGBA", (130*k, 130*k), (0, 0, 0, 0)); d = ImageDraw.Draw(g); d.ellipse((0, 0, 130*k-1, 130*k-1), fill=NAVY); d.ellipse((8*k, 8*k, 122*k, 122*k), fill=G)
    from PIL import ImageFont
    d.text((65*k, 66*k), str(n), font=ImageFont.truetype(C.FONT, (74 if n < 10 else 60)*k), fill=NAVY, anchor="mm"); return ombra(g.resize((130, 130), Image.LANCZOS), 8, 6)
@lru_cache(None)
def titolo(k): a, b = L[k]["testo"]; x, y = testo(a, "B", h=136, size=300), testo(b, "G", h=136, size=300); g = Image.new("RGBA", (x.width+y.width+4, 150), (0, 0, 0, 0)); g.alpha_composite(x, (0, 4)); g.alpha_composite(y, (x.width+4, 4)); return scala(g, w=1330) if g.width > 1330 else g
BX0, BX1, BY = 330, 1640, 1012
@lru_cache(None)
def bastoncino():                                                # barra del tempo a bastoncino di zucchero
    k = 2; w, h = (BX1-BX0)*k, 46*k; g = Image.new("RGB", (w, h), (255, 255, 255)); d = ImageDraw.Draw(g)
    for x in range(-h, w+h, 52*k): d.polygon([(x, h), (x+26*k, h), (x+26*k+h, 0), (x+h, 0)], fill=(230, 30, 45))
    return g.resize((w//k, h//k), Image.LANCZOS)
def barra(im, f):
    w = BX1-BX0; d = ImageDraw.Draw(im); d.rounded_rectangle((BX0-10, BY-33, BX1+10, BY+33), 33, fill=NAVY); d.rounded_rectangle((BX0, BY-23, BX1, BY+23), 23, fill=(255, 255, 255, 255)); d.rounded_rectangle((BX0, BY-23, BX1, BY+23), 23, fill=(120, 135, 175))
    q = int(w*f)
    if q > 46: im.paste(bastoncino().crop((0, 0, q, 46)), (BX0, BY-23), maschera(q, 46, 23))
    posa(im, testa(104), BX0+q, BY-8, 1, 7*math.sin(f*60))
@lru_cache(None)
def alone(r):                                                    # anello arcobaleno attorno alla risposta
    import colorsys
    k = 2; s = r*2*k; g = Image.new("RGBA", (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(g)
    for a in range(0, 360, 2): d.pieslice((0, 0, s-1, s-1), a, a+3, fill=tuple(int(255*x) for x in colorsys.hsv_to_rgb(a/360, .85, 1)))
    d.ellipse((30*k, 30*k, s-30*k, s-30*k), fill=(255, 255, 255)); return ombra(g.resize((2*r, 2*r), Image.LANCZOS), 8, 8)

def gioco(im, k, t):
    l = L[k]; p = prep(k); u = t-l["sv"]; su = u >= 0; tp = l["tipo"]; cx, cy = (X0+X1)/2, (Y0+Y1)/2; z = rimbalzo(t, .05, .35)
    if tp == "intruso":
        posa(im, carta(tuple(l.get("carta", (255, 250, 238)))), cx, cy, z); n = l["posto"]
        for i, (x, y) in enumerate(p["posti"]):
            q = rimbalzo(t, .2+(i % l["col"])*.035+(i//l["col"])*.05, .3); y2 = y+5*math.sin(t*3.2+i*.7)
            if su and i != n: posa(im, grigia(l["base"], p["lato"]), x, y2)
            elif i != n or not su: posa(im, em(l["diverso"] if i == n else l["base"], p["lato"]), x, y2, q)
        if su:
            x, y = p["posti"][n]; x, y = min(max(x, X0+200), X1-200), min(max(y, Y0+200), Y1-200); q = rimbalzo(u, 0, .4); posa(im, alone(190), x, y, q, u*60); posa(im, em(l["diverso"], 260), x, y, q*(1+.04*math.sin(u*8))); coriandoli(im, t, l["sv"], x, y, 90, 4+k)
    if tp == "ombra":
        posa(im, paesaggio(), cx, cy, z); y = cy+8*math.sin(t*2.4)
        if not su: posa(im, p["nera"], cx, y, rimbalzo(t, .2, .4)*(1+.012*t)); posa(im, testo("?", "G", h=270), cx, y, rimbalzo(t, .7)*(1+.07*math.sin(t*6)), 6*math.sin(t*4))
        else: posa(im, p["vera"], cx, y, .82+.2*rimbalzo(u, 0, .4)); coriandoli(im, t, l["sv"], cx, cy, 110, 4+k)
    if tp == "manca":
        fx = X0+580; posa(im, p["intera"] if u > .45 else p["buco"], fx, cy, z)
        for i, g in enumerate(p["pezzi"]):
            x, y = 1430+(i % 2)*290, Y0+180+(i//2)*335; giusto = i == l["giusta"]; q = rimbalzo(t, .5+i*.12, .35)
            if su and giusto:
                v = lim(u/.45); v = v*v*(3-2*v); x, y = x+(p["dove"][0]-x)*v, y+(p["dove"][1]-y)*v-120*math.sin(v*math.pi)
                if v < 1: posa(im, g, x, y, 1+.15*math.sin(v*math.pi), 10*math.sin(v*math.pi))
                else: posa(im, g, x, y, 1+.1*max(0, 1-(u-.45)/.3)); 
            else: posa(im, g, x, y+5*math.sin(t*3+i), q, 2*math.sin(t*2.5+i), .25 if su else 1)
            posa(im, pillola("ABCD"[i], 84, 84, (39, 190, 100) if su and giusto else G, B if su and giusto else NAVY), 1430+(i % 2)*290-105, Y0+180+(i//2)*335-135, q*(1.25 if su and giusto else 1))
        if u > .45: coriandoli(im, t, l["sv"]+.45, *p["dove"], 90, 4+k)
    if tp == "nascosto":
        posa(im, p["spenta"] if su else p["piena"], cx, cy, z)
        if su: x, y = p["dove"]; q = rimbalzo(u, 0, .4); x, y = min(max(x, X0+210), X1-210), min(max(y, Y0+210), Y1-210); posa(im, alone(200), x, y, q, u*60); posa(im, em(l["cosa"], 270), x, y, q*(1+.05*math.sin(u*9)), 8*math.sin(u*7)); coriandoli(im, t, l["sv"], x, y, 90, 4+k)
    if tp == "scegli":
        for i, g in enumerate(p["carte"]):
            mio = "ab"[i] == l["panda"]; x = 500+i*920; q = rimbalzo(t, .1+i*.25, .4)
            posa(im, g, x, cy+6*math.sin(t*2.3+i*2), q*((1.03+.015*math.sin(u*8)) if su and mio else .92 if su else 1), (1 if i else -1)*.8, 1 if mio or not su else .55)
        if not su: posa(im, pillola("OR", 190, 150, (230, 30, 45), B), 960, cy-40, rimbalzo(t, .75)*(1+.05*math.sin(t*6)))
        else: coriandoli(im, t, l["sv"], 500 if l["panda"] == "a" else 1420, cy, 110, 4+k)

def scena(T):
    if T < INTRO:
        im = fondo(2, T)
        for i, c in enumerate(Q.get("intro_emoji", ["1f385", "1f384", "1f381", "26c4", "1f36a", "1f514"])): posa(im, emoji(c, 170), (130, 1790, 1800, 1010, 110, 1790)[i], (140, 150, 890, 960, 960, 520)[i]+14*math.sin(T*3+i), rimbalzo(T, .3+i*.1), 10*math.sin(T*2.5+i))
        posa(im, panda("stupita" if T < 1.6 else "risata", 800), 470, 600+10*math.sin(T*7), rimbalzo(T, 0), 3*math.sin(T*6)); a, b = Q["titolo"]
        posa(im, testo(a, "B", w=930), 1280, 270, rimbalzo(T, .2)); posa(im, testo(b, "G", w=830), 1280, 520, rimbalzo(T, .55)*(1+.02*math.sin(T*8))); posa(im, pillola(Q["sottotitolo"], 760, 124, (39, 170, 90), B), 1280, 745, rimbalzo(T, 1.2)); return neve_chiude(im, (INTRO-T))
    if T >= FINE:
        t = T-FINE; im = fondo(0, T); coriandoli(im, t, .1, 1280, 400, 130); posa(im, panda("pollice-su" if t > 1.2 else "risata", 800), 470, 600+10*math.sin(T*7), rimbalzo(t, 0), 3*math.sin(T*6))
        posa(im, testo("HOW MANY DID", "B", w=900), 1280, 260, rimbalzo(t, .1)); posa(im, testo("YOU FIND?", "G", w=900), 1280, 490, rimbalzo(t, .45)*(1+.02*math.sin(T*8))); posa(im, pillola("TELL US IN THE COMMENTS!", 860, 124, (230, 30, 45), B), 1280, 735, rimbalzo(t, 1.2)); return neve_apre(im, t)
    k = max(i for i, x in enumerate(T0) if x <= T); t = T-T0[k]; l = L[k]; u = t-l["sv"]; im = fondo(k, T); gioco(im, k, t); q = rimbalzo(t, .05)
    posa(im, testo(l["risposta"], "G", h=158, size=300), 960, 80, rimbalzo(u, .1, .4)*(1+.02*math.sin(u*8))) if u >= 0 else posa(im, titolo(k), 960, 80, q)
    posa(im, numero(k+1), 100, 84, q); posa(im, pillola(l["diff"], 250, 78, DC[l["diff"]], B), 1765, 84, q)
    if u < 0: barra(im, 1-lim((t-l["inizio"])/(l["sv"]-l["inizio"])))
    posa(im, panda("risata" if u >= 0 else "pensierosa" if t < l["sv"]-2 else "stupita", 235), 1790, 965-(26*abs(math.sin(u*7)) if 0 <= u < 1.4 else 0), q, 4*math.sin(T*4))
    im = lampo(im, .75*(1-u/.18)) if 0 <= u < .18 else im
    return neve_chiude(neve_apre(im, t), l["dur"]-t) if k+1 < len(L) else neve_chiude(neve_apre(im, t), FINE-T)
def _onda(im, y, su):                                            # cumuli di neve che coprono lo schermo fra un livello e l'altro
    d = ImageDraw.Draw(im)
    if su: d.rectangle((0, min(y, H), W, H), fill=(255, 255, 255))
    else: d.rectangle((0, 0, W, max(y, 0)), fill=(255, 255, 255))
    for i in range(9): r = 150+40*(i % 3); x = i*240; d.ellipse((x-r, y-r*.7, x+r, y+r*.7), fill=(255, 255, 255))
    return im
def neve_chiude(im, resta): return _onda(im, H+160-(H+320)*(1-resta/.28), True) if resta < .28 else im
def neve_apre(im, t): return _onda(im, (H+320)*(1-t/.28)-160, False) if t < .28 else im

# ---- audio: musica creata qui, campanelli, effetti e voce ----
def suono(out):
    n = int((DUR+1)*SR); mus, eff, voc = (np.zeros(n) for _ in range(3)); rnd = np.random.default_rng(5); nota = lambda m: 440*2**((m-69)/12); TT = lambda d: np.arange(int(d*SR))/SR
    def metti(dove, t, x, v=1.): i = int(t*SR); x = x[:max(0, n-i)]; dove[i:i+len(x)] += x*v
    def leggi(f): return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-f", "s16le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True).stdout, np.int16)/32768
    def carillon(m, d=.7): k = TT(d); f = nota(m); return (np.sin(2*np.pi*f*k)+.4*np.sin(2*np.pi*2.76*f*k)*np.exp(-k*14)+.2*np.sin(2*np.pi*5.4*f*k)*np.exp(-k*25))*np.exp(-k*6)
    def basso(m, d=.3): k = TT(d); return np.tanh(1.8*np.sin(2*np.pi*nota(m)*k))*np.exp(-k*6)
    k = TT(.09); r = np.diff(rnd.standard_normal(len(k)), prepend=0); sonagli = sum(np.sin(2*np.pi*f*k) for f in (5200, 6400, 7700))*np.exp(-k*45)*.25+r*np.exp(-k*55)*.25
    k = TT(.25); cassa = np.sin(2*np.pi*(50*k+24*(1-np.exp(-k*32))))*np.exp(-k*14)
    b = 60/Q.get("bpm", 132); ACC = [(60, 64, 67), (65, 69, 72), (67, 71, 74), (60, 64, 67), (57, 60, 64), (65, 69, 72), (67, 71, 74), (60, 64, 67)]; MEL = [2, 1, 2, 0, 1, 2, 1, 1, 0, 2, 1, 2, 2, 1, 0, 0]
    for i in range(int(DUR/b)):
        t = i*b; a = ACC[(i//4) % 8]; su = 2 if (i//32) % 2 else 0
        metti(mus, t, sonagli, .5); metti(mus, t+b/2, sonagli, .3); metti(mus, t, basso(a[0]-24+su+(7 if i % 2 else 0)), .32)
        if i % 2 == 0: metti(mus, t, cassa, .6)
        metti(mus, t, carillon(a[MEL[(i*2) % 16]]+12+su), .17)
        if i % 4 != 3: metti(mus, t+b/2, carillon(a[MEL[(i*2+1) % 16]]+12+su), .12)
    sfx = {x: leggi(f"assets/sfx/{f}") for x, f in dict(pop="pop.wav", clic="click.wav", bello="brillio.wav", via="whoosh-cinematico.mp3").items()}; sfx = {a: x/max(.05, np.abs(x).max()) for a, x in sfx.items()}
    voce = lambda i, t: os.path.exists(f := os.path.join(Q["voci"], f"{i:02d}.wav")) and (x := leggi(f)) is not None and metti(voc, t, x/max(.05, np.abs(x).max()), 1.)
    voce(0, .25); voce(1+2*len(L), FINE+.3)
    for k, l in enumerate(L):
        t = T0[k]; metti(eff, t-.25, sfx["via"][:SR], .35); metti(eff, t+.2, sfx["pop"], .4); voce(1+2*k, t+.2); voce(2+2*k, t+l["sv"]+.2); metti(eff, t+l["sv"], sfx["bello"], .6)
        for j in range(1, 4): metti(eff, t+l["sv"]-j, sfx["clic"], .5)
    env = np.convolve(np.abs(voc), np.ones(3000)/3000, "same"); giu = 1-.6*np.clip(env*7, 0, 1); x = np.tanh((mus*giu*.62+eff*(1-.3*np.clip(env*7, 0, 1))*.6+voc*.95)*.9)[:int(DUR*SR)]; f = int(.5*SR); x[-f:] *= np.linspace(1, 0, f)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f64le", "-ar", str(SR), "-ac", "1", "-i", "-", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ac", "2", "-ar", "44100", out], input=x.tobytes(), check=True)
def quadro(i): return scena(i/FPS).convert("RGB").tobytes()

if __name__ == "__main__":
    out = a_[1]; print("durata", round(DUR, 1), "livelli", [round(x, 1) for x in T0], "soluzioni", [round(x+l["sv"], 1) for x, l in zip(T0, L)])
    for k in range(len(L)): prep(k)                              # scarica foto e sagome una volta sola
    prep.cache_clear()
    if "--foto" in a_:
        for x in a_[a_.index("--foto")+1].split(","): scena(float(x)).convert("RGB").resize((960, 540)).save(f"{out}-{x}.png")
        sys.exit()
    suono(out+".wav"); p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", out+".wav", "-c:v", "libx264", "-crf", "20", "-preset", "medium", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    with Pool(6) as pool:
        for b in pool.imap(quadro, range(round(DUR*FPS)), chunksize=8): p.stdin.write(b)
    p.stdin.close(); assert p.wait() == 0; print("fatto", out)
