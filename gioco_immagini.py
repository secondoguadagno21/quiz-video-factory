"""Giochi a immagini (Panda Quiz; stile di famiglia con Quiz Divertenti Italia: font tondo, giallo limone, card bianche, bordi blu scuro).
Tipi di livello: intruso, ombra, ombre (4 sagome), manca (puzzle), nascosto, scegli (2 foto), conta, coppia, memoria, segui (regali che si
scambiano), differenze, zoom; "cartello" = scritta di passaggio o pausa col Panda, "marchio" = presentazione del canale, "clip" = clip del marchio.
Tempi: "tempi" per difficolta', "respiro" = secondi in piu' dopo la soluzione. Scelte: "voce2" + "azioni" (un'azione diversa per ogni foto). Musica SOLO dall'archivio ../00 MUSICA
(campo "musica": gruppi o titoli, anche [titolo, numero del livello da cui parte]); citazioni in <uscita>.citazioni.txt, vanno in descrizione.
Uso: python panda.py gioco_immagini.py quiz/en/x.json uscita.mp4 [--foto 5,12.5 | --livelli 3,7 | --audio]   Ogni pezzo montato resta in
.tmp/gioco: dopo una correzione si rifanno solo i livelli cambiati. Voci: registra_battute.py. Foto libere: cerca_foto.py."""
import hashlib, io, json, math, os, random, subprocess, sys, wave
from functools import lru_cache
from multiprocessing import Pool
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageOps
import crea_clip as C
sys.path.append(os.path.join(os.path.dirname(C.QF), "00 MUSICA"))
from crea_clip import posa, rimbalzo, lim, lampo, faccia, pillola, coriandoli, ombra, testo, emoji, NAVY, G, B, W, H, FPS
from logo3d import raggi, scala
SR = 44100; a_ = sys.argv[1:]; Q = json.load(open(a_[0], encoding="utf-8")); L = Q["livelli"]
FOTO = os.path.join("assets", "bonus", os.path.splitext(os.path.basename(a_[0]))[0])
X0, Y0, X1, Y1 = 60, 168, 1860, 940; PW, PH = X1-X0, Y1-Y0               # il riquadro del gioco
COL = [((0, 120, 225), (20, 160, 255)), ((205, 16, 26), (245, 44, 48)), ((12, 62, 185), (30, 100, 235)), ((225, 45, 60), (255, 88, 92)), ((0, 150, 215), (45, 190, 250)), ((165, 10, 35), (215, 30, 50))]   # colori di Panda: azzurro e rosso, alternati
DC = {"EASY": (39, 190, 100), "MEDIUM": (255, 160, 0), "HARD": (235, 50, 50), "IMPOSSIBLE": (140, 40, 220), "BONUS": (255, 70, 160)}

def file_voce(x): return os.path.join(Q["voci"], hashlib.sha1(x.encode()).hexdigest()[:10]+".wav")
def durata(x):
    f = file_voce(x or "")
    if not os.path.exists(f): return 0
    with wave.open(f) as w: return w.getnframes()/w.getframerate()
# ---- tempi: ogni livello ha entrata, gioco con barra, soluzione ----
def scambi(l):                                                   # regali che si scambiano: (inizio, durata, a, b)
    rnd = random.Random(l.get("seme", 3)); out = []; t = 2.3; ult = None
    for _ in range(l["scambi"]):
        a = ult
        while a == ult: a = tuple(sorted(rnd.sample(range(l["n"]), 2)))
        out.append((t, l["passo"], *a)); t += l["passo"]+.06; ult = a
    return out, t
GIOCO = Q.get("secondi", 6); num = 0; ceil_ = lambda x: math.ceil(x*FPS)/FPS
INTRO = ceil_(max(4.4, durata(Q["voce_titolo"])+.7))
for l in L:
    vo, sv = durata(l.get("voce")), durata(l.get("svela")); tp = l["tipo"]
    if tp == "clip":
        l["file"] = os.path.join(C.QF, "assets", "brand-panda", l["nome"]); l["dur"] = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", l["file"]], capture_output=True, text=True).stdout)
    elif tp in ("cartello", "marchio"): l["dur"] = max(2.2, vo+l.get("aria", .8))
    else:
        num += 1; l["num"] = num; l["inizio"] = max(.9, vo*.6)
        if tp == "memoria": l["guarda"] = max(l.get("guarda", 3.6), vo+.6); l["inizio"] = l["guarda"]+.5
        if tp == "segui": l["mosse"], l["inizio"] = scambi(l)
        if l.get("voce2"): l["t2"] = .2+vo+.35; l["inizio"] = l["t2"]+durata(l["voce2"])
        l["sv"] = l["inizio"]+l.get("secondi", Q.get("tempi", {}).get(l["diff"], GIOCO)); l["dur"] = l["sv"]+max(2.3, sv+.55)+Q.get("respiro", 0)
    l["dur"] = ceil_(l["dur"])
NL = num; T0 = [INTRO+sum(x["dur"] for x in L[:i]) for i in range(len(L))]; FINE = INTRO+sum(x["dur"] for x in L)
DFINE = ceil_(max(4.2, durata(Q["voce_fine"])+1)) if Q.get("voce_fine") else 0; DUR = FINE+DFINE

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
def emv(cod, lato, mod=()):                                      # emoji con una piccola differenza: specchio, ruota, tinta, scala, grigio, largo
    d = dict(mod); m = em(cod, lato)
    if "tinta" in d or "grigio" in d or "luce" in d:
        h, s_, v = m.convert("RGB").convert("HSV").split(); h = h.point(lambda x: (x+d.get("tinta", 0)) % 256); s_ = s_.point(lambda x: x*(8 if "grigio" in d else d.get("sat", 100))//100); v = v.point(lambda x: min(255, x*d.get("luce", 100)//100))
        a = m.getchannel("A"); m = Image.merge("HSV", (h, s_, v)).convert("RGB").convert("RGBA"); m.putalpha(a)
    if "specchio" in d: m = m.transpose(Image.FLIP_LEFT_RIGHT)
    if "largo" in d: m = m.resize((int(m.width*d["largo"]), m.height), Image.LANCZOS)
    if "scala" in d: m = m.resize((int(m.width*d["scala"]), int(m.height*d["scala"])), Image.LANCZOS)
    if "ruota" in d: m = m.rotate(d["ruota"], expand=True, resample=Image.BICUBIC)
    return m
M = lambda d: tuple(sorted((d or {}).items()))
@lru_cache(None)
def sagoma(cod, lato, mod=()): m = emv(cod, lato, mod); n = Image.new("RGBA", m.size, (12, 16, 45, 255)); n.putalpha(m.getchannel("A")); return n
@lru_cache(None)
def spenta(cod, lato, mod=(), q=30): m = emv(cod, lato, mod).copy(); m.putalpha(m.getchannel("A").point(lambda v: v*q//100)); return m
@lru_cache(None)
def grigia(cod, lato): m = em(cod, lato); g = ImageOps.grayscale(m).point(lambda v: 150+v*80//255); return Image.merge("RGBA", (g, g, g, m.getchannel("A").point(lambda v: v*55//100)))
@lru_cache(None)
def carta(col=(255, 250, 238)): return cornice(Image.new("RGB", (PW, PH), tuple(col)))
@lru_cache(None)
def scatola(w, h, col=(255, 250, 238)): return ombra(cornice(Image.new("RGB", (w, h), tuple(col)), 34, 7), 8, 8)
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
        for a in (200, 335, 95): metti(rnd.choice(l["intorno"][:3]), cx+l.get("copre", 108)*math.cos(math.radians(a)), cy+l.get("copre", 108)*math.sin(math.radians(a)), 135, rnd.randint(-30, 30))
        s = ImageOps.grayscale(im).point(lambda v: 40+v*110//255).convert("RGB"); return dict(piena=ombra(cornice(im)), spenta=ombra(cornice(s)), dove=(X0+cx, Y0+cy))
    if t == "conta":
        n, c, r_ = l["quanti"], 10, 4; cel = [(i, j) for i in range(c) for j in range(r_) if not (j == r_-1 and i > 8)]; rnd.shuffle(cel); dx, dy = (PW-60)/c, (PH-170)/r_; tutti = []
        for q, (i, j) in enumerate(cel): tutti.append((l["cosa"] if q < n else rnd.choice(l["intorno"]), X0+30+dx*(i+.5)+rnd.uniform(-14, 14), Y0+20+dy*(j+.5)+rnd.uniform(-8, 8), M({"ruota": rnd.randint(-16, 16), **({"specchio": 1} if rnd.random() < .5 else {})}), q < n))
        return dict(tutti=sorted(tutti, key=lambda x: x[1]))
    if t == "coppia":
        c, r_ = l["col"], l["righe"]; cose = l["cose"][:c*r_-1]; assert len(cose) == c*r_-1 == len(set(cose)), (k, len(cose)); cose = cose+[cose[0]]; rnd.shuffle(cose); dx, dy = (PW-60)/c, (PH-50)/r_
        return dict(lato=int(min(dx, dy)*.8), tutti=[(x, X0+30+dx*(i % c+.5), Y0+25+dy*(i//c+.5), x == l["cose"][0]) for i, x in enumerate(cose)])
    if t == "memoria":
        n = len(l["cose"]); c = math.ceil(n/2); dopo = l["cose"][:]; rnd.shuffle(dopo); posto = lambda i: (X0+PW*(i % c+.5)/c, Y0+PH*(.27+.47*(i//c)))
        return dict(lato=min(290, int(PW/c*.72)), prima=[(x, *posto(i)) for i, x in enumerate(l["cose"])], dopo=[(x, *posto(i)) for i, x in enumerate(dopo)])
    if t == "differenze":
        w, h = 872, PH; out = []; dove = []; camb = {c[0]: c[1] for c in l["cambi"]}
        for lato in (0, 1):
            g = _notte(w, h) if l.get("notte") else _giorno(w, h)
            for i, (cod, x, y, z, *mo) in enumerate(l["scena"]):
                m = M(mo[0] if mo else {}); q = camb.get(i) if lato else None
                if i in camb and not lato: dove.append((x*w, y*h, z))
                if q == "via": continue
                if isinstance(q, str): cod = q
                if isinstance(q, dict): m = M({**dict(m), **q})
                e = ombra(emv(cod, z, m), 5, 5); g.paste(e, (int(x*w-e.width/2), int(y*h-e.height/2)), e)
            out.append(ombra(cornice(g)))
        return dict(carte=out, dove=dove)
    if t == "zoom":
        f = foto(l["foto"]); d = (int(f.height*PW/PH), f.height) if f.width/f.height > PW/PH else (f.width, int(f.width*PH/PW))
        return dict(f=ImageOps.fit(f, d, centering=tuple(l.get("taglio", (.5, .5)))), m=maschera(PW, PH, 44), c=cornice(Image.new("RGB", (PW, PH))))
    if t in ("segui", "ombre", "cartello", "clip", "marchio"): return {}
    w, h = 846, 650
    return dict(carte=[ombra(_scelta(ImageOps.fit(foto(l[c][1]), (w, h), Image.LANCZOS), l[c][0])) for c in "ab"])
def _giorno(w, h):
    g = Image.new("RGB", (w, h)); d = ImageDraw.Draw(g)
    for y in range(h): v = y/h; d.line((0, y, w, y), fill=(int(110+120*v), int(190+45*v), 250))
    d.ellipse((-250, h*.55, w*.8, h*1.6), fill=(222, 238, 252)); d.ellipse((w*.3, h*.62, w*1.4, h*1.7), fill=(255, 255, 255)); return g
def _notte(w, h):
    g = Image.new("RGB", (w, h)); d = ImageDraw.Draw(g); rnd = random.Random(8)
    for y in range(h): v = y/h; d.line((0, y, w, y), fill=(int(14+50*v), int(22+55*v), int(80+90*v)))
    for _ in range(60): x, y, q = rnd.uniform(0, w), rnd.uniform(0, h*.55), rnd.uniform(1, 4); d.ellipse((x-q, y-q, x+q, y+q), fill=(255, 250, 210))
    d.ellipse((-250, h*.55, w*.8, h*1.6), fill=(190, 208, 240)); d.ellipse((w*.3, h*.62, w*1.4, h*1.7), fill=(222, 232, 250)); return g
def _scelta(f, nome):
    g = Image.new("RGB", (f.width, f.height+118), (255, 255, 255)); g.paste(f, (0, 0)); g = cornice(g); t = testo(nome, "B", h=104, size=220); t = scala(t, w=f.width-190) if t.width > f.width-190 else t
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

@lru_cache(None)
def _gettone(n): return numero(n).resize((92, 92), Image.LANCZOS)
@lru_cache(None)
def _regalo(lato): return ombra(em("1f381", lato), 10, 12)
@lru_cache(None)
def _cerchio(r):
    k = 3; s = 2*r*k; g = Image.new("RGBA", (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(g); d.ellipse((2, 2, s-3, s-3), outline=NAVY, width=20*k); d.ellipse((5*k, 5*k, s-5*k, s-5*k), outline=(255, 236, 0), width=11*k); return g.resize((2*r, 2*r), Image.LANCZOS)
def _tendina(im, v):                                             # una ventata di neve copre il tavolo mentre un oggetto sparisce
    x = (v/.3)*(PW+300); g = Image.new("L", (PW, PH), 0); d = ImageDraw.Draw(g); a, b = int(x-200), int(x+PW+200); d.rectangle((a, 0, b, PH), fill=255)
    for i in range(7):
        for e in (a, b): y = i*PH//6; d.ellipse((e-110, y-95, e+110, y+95), fill=255)
    im.paste((255, 255, 255), (X0, Y0), Image.composite(g, Image.new("L", (PW, PH), 0), maschera(PW, PH, 44)))
def gioco(im, k, t):
    l = L[k]; p = prep(k); u = t-l["sv"]; su = u >= 0; tp = l["tipo"]; cx, cy = (X0+X1)/2, (Y0+Y1)/2; z = rimbalzo(t, .05, .35); tavolo = lambda: posa(im, carta(tuple(l.get("carta", (255, 250, 238)))), cx, cy, z)
    if tp == "intruso":
        tavolo(); n = l["posto"]; bm, dm = M(l.get("mod_base")), M(l.get("mod"))
        for i, (x, y) in enumerate(p["posti"]):
            q = rimbalzo(t, .2+(i % l["col"])*.035+(i//l["col"])*.05, .3); y2 = y+5*math.sin(t*3.2+i*.7)
            if su and i != n: posa(im, spenta(l["base"], p["lato"], bm, 28), x, y2)
            elif i != n or not su: posa(im, emv(l["diverso"], p["lato"], dm) if i == n else emv(l["base"], p["lato"], bm), x, y2, q)
        if su:
            x, y = p["posti"][n]; x, y = min(max(x, X0+200), X1-200), min(max(y, Y0+200), Y1-200); q = rimbalzo(u, 0, .4); posa(im, alone(190), x, y, q, u*60); posa(im, emv(l["diverso"], 260, dm), x, y, q*(1+.04*math.sin(u*8))); coriandoli(im, t, l["sv"], x, y, 90, 4+k)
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
    if tp == "conta":
        tavolo(); c = 0
        for i, (cod, x, y, m, si) in enumerate(p["tutti"]):
            if su and not si: posa(im, spenta(cod, 128, m), x, y); continue
            c += si; v = rimbalzo(u, .1+c*.07, .3) if su else 0
            posa(im, emv(cod, 128, m), x, y+5*math.sin(t*3+i), rimbalzo(t, .15+i*.02, .3)*(1+.16*v))
            if v: posa(im, _gettone(c), x+48, y-44, v)
        for i, o in enumerate(l["opzioni"]):
            si = i == l["giusta"]; posa(im, pillola(f"{'ABC'[i]}  •  {o}", 330, 100, ((39, 190, 100) if si else (120, 130, 160)) if su else (30, 95, 225), B), 960+(i-1)*380, Y1-72, rimbalzo(t, .5+i*.12)*(1.14 if su and si else .9 if su else 1))
    if tp == "coppia":
        tavolo(); due = [x for x in p["tutti"] if x[3]]
        for i, (cod, x, y, si) in enumerate(p["tutti"]):
            if not (su and si): posa(im, spenta(cod, p["lato"], (), 22) if su else em(cod, p["lato"]), x, y+(0 if su else 5*math.sin(t*3+i*.8)), 1 if su else rimbalzo(t, .15+i*.025, .3))
        if su:
            for i, (cod, x, y, _) in enumerate(due): q = rimbalzo(u, i*.18, .4); x, y = min(max(x, X0+165), X1-165), min(max(y, Y0+165), Y1-165); posa(im, alone(155), x, y, q, u*60); posa(im, em(cod, 205), x, y, q*(1+.05*math.sin(u*8))); coriandoli(im, t, l["sv"]+i*.18, x, y, 55, 4+k+i)
    if tp == "memoria":
        tavolo(); g = l["guarda"]
        for i, (cod, x, y) in enumerate(p["prima"] if t < g else p["dopo"]):
            via = t >= g and cod == l["sparito"]; y2 = y+7*math.sin(t*3+i)
            if via and not su: posa(im, testo("?", "R", h=int(p["lato"]*.8)), x, y, rimbalzo(t, g+.3)*(1+.06*math.sin(t*7)))
            elif via: posa(im, alone(int(p["lato"]*.68)), x, y, rimbalzo(u, 0, .4), u*60); posa(im, em(cod, int(p["lato"]*.9)), x, y, rimbalzo(u, 0, .4)*(1+.05*math.sin(u*9))); coriandoli(im, t, l["sv"], x, y, 80, 4+k)
            else: posa(im, spenta(cod, p["lato"], (), 45) if su else em(cod, p["lato"]), x, y2, rimbalzo(t, .15+i*.08, .35) if t < g else 1)
        if abs(t-g) < .3: _tendina(im, t-g)
    if tp == "segui":
        posa(im, paesaggio(), cx, cy, z); n = l["n"]; posti = [X0+PW*(i+.5)/n for i in range(n)]; y = cy+70; lato = min(360, int(PW/n*.8)); dove = list(range(n)); pos = {i: (posti[i], 0) for i in range(n)}
        for a0, du, a, b in l["mosse"]:                           # dove[posto] = regalo che ci sta sopra
            if t < a0: break
            v = lim((t-a0)/du); v = v*v*(3-2*v); ga, gb = dove[a], dove[b]
            pos[ga] = (posti[a]+(posti[b]-posti[a])*v, -70*math.sin(v*math.pi)); pos[gb] = (posti[b]+(posti[a]-posti[b])*v, 70*math.sin(v*math.pi))
            if v >= 1: dove[a], dove[b] = gb, ga
        alza = rimbalzo(t, .45, .4)*(1-lim((t-1.75)/.28)) if not su else rimbalzo(u, 0, .4)
        for i in sorted(range(n), key=lambda i: pos[i][1]):
            x, dy = pos[i]; mio = i == l["chi"]
            if mio and alza > .02: posa(im, testa(int(lato*.72)), x, y+20-(30*abs(math.sin(u*8)) if su else 0), 1, 6*math.sin(t*9))
            posa(im, _regalo(lato), x, y+dy-(alza*lato*.82 if mio else alza*lato*.5 if su and u > .35 else 0), rimbalzo(t, .1+i*.07, .3)*(1+.1*dy/100), -10*alza if mio else 0)
        if t > l["inizio"]-.1:
            for j in range(n): giu = dove[j] == l["chi"]; posa(im, pillola("ABCDE"[j], 104, 104, (39, 190, 100) if su and giu else G, B if su and giu else NAVY), posti[j], Y1-58, rimbalzo(t, l["inizio"]-.1+j*.06, .3)*(1.2 if su and giu else 1))
        if su: coriandoli(im, t, l["sv"], pos[l["chi"]][0], y, 110, 4+k)
    if tp == "ombre":
        posa(im, scatola(700, 730), X0+365, cy, z); posa(im, emv(l["cosa"], 520), X0+365, cy+10*math.sin(t*2.5), rimbalzo(t, .2, .4), 2*math.sin(t*2))
        for i, (cod, mo) in enumerate(l["ombre"]):
            x, y = 1040+(i % 2)*500, Y0+185+(i//2)*385; si = i == l["giusta"]; q = rimbalzo(t, .4+i*.12, .35)*((1.05+.02*math.sin(u*8)) if su and si else 1)
            posa(im, scatola(440, 330, (190, 245, 205) if su and si else (255, 250, 238)), x, y, q, 0, .45 if su and not si else 1)
            posa(im, emv(cod, 260, M(mo)) if su and si else sagoma(cod, 260, M(mo)), x, y, q, 0, .35 if su and not si else 1)
            posa(im, pillola("ABCD"[i], 84, 84, (39, 190, 100) if su and si else G, B if su and si else NAVY), x-190, y-135, q)
        if su: coriandoli(im, t, l["sv"], 1040+(l["giusta"] % 2)*500, Y0+185+(l["giusta"]//2)*385, 90, 4+k)
    if tp == "differenze":
        for i, g in enumerate(p["carte"]): posa(im, g, X0+436+i*928, cy, rimbalzo(t, .05+i*.15, .4))
        if su:
            for j, (x, y, zz) in enumerate(p["dove"]):
                for i in (0, 1): posa(im, _cerchio(max(84, int(zz*.72))), X0+i*928+x, Y0+y, rimbalzo(u, .1+j*.35, .35)*(1+.04*math.sin(u*9+j)))
                posa(im, _gettone(j+1), X0+900, Y0+200+j*160, rimbalzo(u, .1+j*.35, .35)*1.25)
    if tp == "zoom":
        f = p["f"]; a, b = l.get("da", 6.5), l.get("a", 3.0); v = lim(t/l["sv"]); zz = a+(b-a)*v if not su else b+(1-b)*(1-(1-lim(u/.7))**3); fx, fy = l["punto"]; w, h = f.width/zz, f.height/zz
        x, y = min(max(fx*f.width-w/2, 0), f.width-w), min(max(fy*f.height-h/2, 0), f.height-h); g = f.resize((PW, PH), Image.BICUBIC, box=(x, y, x+w, y+h)); c = p["c"].copy(); c.paste(g, (18, 18), p["m"]); posa(im, c, cx, cy, z)
        if su: coriandoli(im, t, l["sv"], cx, cy, 110, 4+k)
    if tp == "scegli":
        for i, g in enumerate(p["carte"]):
            mio = "ab"[i] == l["panda"]; x = 500+i*920; q = rimbalzo(t, .1+i*.25, .4)
            posa(im, g, x, cy+6*math.sin(t*2.3+i*2), q*((1.03+.015*math.sin(u*8)) if su and mio else .92 if su else 1), (1 if i else -1)*.8, 1 if mio or not su else .55)
        for i, (az, ic) in enumerate(l.get("azioni", [])):       # cosa fare per votare: compare quando Kira lo dice
            q = rimbalzo(t, l["t2"]+(.15 if i == 0 else (l["inizio"]-l["t2"])*.5), .4)*(1+.025*math.sin(t*7+i*2)); posa(im, _azione(az, ic), 500+i*920, cy-285, q)
        if not su: posa(im, pillola("OR", 190, 150, (230, 30, 45), B), 960, cy-40, rimbalzo(t, .75)*(1+.05*math.sin(t*6)))
        else: coriandoli(im, t, l["sv"], 500 if l["panda"] == "a" else 1420, cy, 110, 4+k)

@lru_cache(None)
def _azione(az, ic):
    p = pillola(az, max(360, 120+37*len(az)), 112, (230, 30, 45), B); e = em(ic, 140); g = Image.new("RGBA", (p.width+90, max(p.height, 150)), (0, 0, 0, 0)); g.alpha_composite(p, (90, (g.height-p.height)//2)); g.alpha_composite(e, (0, (g.height-e.height)//2)); return g
def marchio(k, t):                                               # presentazione: non un quiz col panda qualsiasi, l'ULTIMATE
    l = L[k]; m = l["dur"]*l.get("svolta", .34)
    if t < m:
        im = fondo(5, t); posa(im, panda("dispiaciuta", 760), 470, 620+8*math.sin(t*6), rimbalzo(t, 0), 4*math.sin(t*5))
        posa(im, testo("NOT JUST", "B", w=800), 1270, 330, rimbalzo(t, .1)); posa(im, testo("A PANDA QUIZ...", "B", w=980), 1270, 590, rimbalzo(t, .45)); return neve_chiude(neve_apre(im, t), 9) if t < .28 else im
    u = t-m; im = fondo(0, t); ro = fondo(1, t); ma = Image.new("L", (W, H), 0); ImageDraw.Draw(ma).polygon([(1010, 0), (W, 0), (W, H), (850, H)], fill=255); im.paste(ro, (0, 0), ma)   # azzurro e rosso, come il banner del canale
    coriandoli(im, t, m, 1240, 380, 150, 9)
    posa(im, panda("occhiali" if u < 2.2 else "risata", 860), 430, 600+14*math.sin(u*8), rimbalzo(u, 0), 4*math.sin(u*6))
    posa(im, testo("ULTIMATE", "B", w=1120), 1310, 240, rimbalzo(u, .02, .45)*(1+.03*math.sin(u*9)), -2); posa(im, testo("PANDA QUIZ!", "G", w=1000), 1300, 520, rimbalzo(u, .3, .45)*(1+.015*math.sin(u*9)))
    for i, (x, c) in enumerate(l.get("punti", [["MORE FUN", "1f602"], ["MORE GAMES", "1f9e9"], ["YOU PLAY!", "1f3c6"]])):
        q = rimbalzo(t, m+(l["dur"]-m)*(.42+.14*i), .35); y = 775; X = 925+i*360; posa(im, pillola(x, 340, 104, ((39, 170, 90), (255, 140, 0), (140, 40, 220))[i], B), X, y+75, q); posa(im, emoji(c, 130), X, y-45+8*math.sin(t*5+i), q, 8*math.sin(t*4+i))
    return neve_chiude(lampo(im, 1-u/.2) if u < .2 else im, l["dur"]-t)
def anteprima(n, t0, t):                                         # un pezzo di gioco vero dentro il gancio, senza numero e senza soluzione
    k = next(i for i, l in enumerate(L) if l.get("num") == n); l = L[k]; im = fondo(n-1, t0+t); gioco(im, k, min(t0+t, l["sv"]-.05)); posa(im, titolo(k), 960, 94, 1+.02*math.sin(t*8))
    posa(im, pillola(l["diff"]+"!", 130+75*len(l["diff"]), 132, DC[l["diff"]], B), 960, 985, rimbalzo(t, .04, .25)*(1+.03*math.sin(t*9)))
    z = 1.0+.03*lim(t/1.5); w, h = W/z, H/z; return im.resize((W, H), Image.BICUBIC, box=((W-w)/2, (H-h)/2, (W+w)/2, (H+h)/2))
def sigla(T):
    """Gancio. Con "anteprime" ([[inizio, livello, secondo del livello], ...]) le scene cambiano ogni 1-2 secondi; "via" = quando parte il cartello finale."""
    for a, n, t0 in reversed(Q.get("anteprime", [])):
        if T >= Q.get("via", 1e9): break
        if T >= a: t = T-a; im = anteprima(n, t0, t); return lampo(im, .8*(1-t/.14)) if t < .14 else im
    if T >= Q.get("via", 1e9):
        t = T-Q["via"]; im = fondo(1, t); coriandoli(im, t, .05, 1280, 420, 130); posa(im, panda("risata", 860), 450, 600+14*math.sin(t*8), rimbalzo(t, 0, .3), 4*math.sin(t*6))
        posa(im, testo(Q["livelli_scritta"], "B", w=940), 1290, 340, rimbalzo(t, .02, .3)); posa(im, testo("LET'S GO!", "G", w=1000), 1290, 640, rimbalzo(t, .15, .3)*(1+.03*math.sin(t*10))); im = lampo(im, .8*(1-t/.14)) if t < .14 else im
        return neve_chiude(im, INTRO-T)
    im = fondo(2, T)
    for i, c in enumerate(Q.get("intro_emoji", ["1f385", "1f384", "1f381", "26c4", "1f36a", "1f514"])): posa(im, emoji(c, 170), (130, 1800, 1810, 745, 110, 1800)[i], (140, 130, 985, 110, 960, 520)[i]+14*math.sin(T*3+i), rimbalzo(T, .1+i*.06), 10*math.sin(T*2.5+i))
    posa(im, panda("stupita" if T < 1.6 else "risata", 800), 470, 600+10*math.sin(T*7), rimbalzo(T, 0), 3*math.sin(T*6)); a, b = Q["titolo"]
    posa(im, testo(a, "B", w=930), 1280, 220, rimbalzo(T, .1)); posa(im, testo(b, "G", w=830), 1280, 440, rimbalzo(T, .35)*(1+.02*math.sin(T*8))); posa(im, pillola(Q["sottotitolo"], 760, 124, (39, 170, 90), B), 1280, 645, rimbalzo(T, .4 if "anteprime" in Q else .8))
    if Q.get("livelli_scritta") and "anteprime" not in Q: posa(im, testo(Q["livelli_scritta"], "R", h=180), 1290, 865, rimbalzo(T, 1.3)*(1+.03*math.sin(T*9)))
    return neve_chiude(im, INTRO-T)
def finale(t):
    im = fondo(0, t); coriandoli(im, t, .1, 1280, 400, 130); posa(im, panda("pollice-su" if t > 1.2 else "risata", 800), 470, 600+10*math.sin(t*7), rimbalzo(t, 0), 3*math.sin(t*6))
    posa(im, testo("HOW MANY DID", "B", w=900), 1280, 260, rimbalzo(t, .1)); posa(im, testo("YOU FIND?", "G", w=900), 1280, 490, rimbalzo(t, .45)*(1+.02*math.sin(t*8))); posa(im, pillola("TELL US IN THE COMMENTS!", 860, 124, (230, 30, 45), B), 1280, 735, rimbalzo(t, 1.2)); return neve_apre(im, t)
def cartello(k, t):
    l = L[k]; im = fondo(l.get("colore", k), t); gi = l.get("giro", [])
    for i, c in enumerate(gi): posa(im, emoji(c, 170), 860+i*820/max(1, len(gi)-1), 100+16*math.sin(t*4+i*1.7), rimbalzo(t, .35+i*.12), 12*math.sin(t*3+i))
    posa(im, panda(l.get("posa", "stupita"), 760), 430, 620+12*math.sin(t*8), rimbalzo(t, 0), 4*math.sin(t*6)); a, b = l["testo"]
    posa(im, testo(a, "B", w=min(1000, 115*len(a))), 1270, 330 if gi else 290, rimbalzo(t, .05)); posa(im, testo(b, "G", w=min(1150, 220*len(b))), 1270, 580 if gi else 560, rimbalzo(t, .25)*(1+.03*math.sin(t*9)))
    if l.get("sotto"): posa(im, pillola(l["sotto"], 860, 124, tuple(l.get("col_sotto", (230, 30, 45))), B), 1270, 830, rimbalzo(t, .6))
    return neve_chiude(neve_apre(lampo(im, 1-t/.15), t), l["dur"]-t)
def livello(k, t):
    l = L[k]
    if l["tipo"] == "cartello": return cartello(k, t)
    if l["tipo"] == "marchio": return marchio(k, t)
    u = t-l["sv"]; im = fondo(l["num"]-1, t+k*3); gioco(im, k, t); q = rimbalzo(t, .05)
    posa(im, testo(l["risposta"], "G", h=158, size=300), 960, 80, rimbalzo(u, .1, .4)*(1+.02*math.sin(u*8))) if u >= 0 else posa(im, titolo(k), 960, 80, q)
    posa(im, numero(l["num"]), 100, 84, q); posa(im, pillola(l["diff"], 250, 78, DC[l["diff"]], B), 1765, 84, q)
    if u < 0: barra(im, 1-lim((t-l["inizio"])/(l["sv"]-l["inizio"])))
    posa(im, panda("risata" if u >= 0 else "pensierosa" if t < l["sv"]-2 else "stupita", 215), 1800, 978-(26*abs(math.sin(u*7)) if 0 <= u < 1.4 else 0), q, 4*math.sin(t*4))
    im = lampo(im, .75*(1-u/.18)) if 0 <= u < .18 else im
    return neve_chiude(neve_apre(im, t), l["dur"]-t)
def fotogramma(x): q, i = x; return (sigla(i/FPS) if q == "sigla" else finale(i/FPS) if q == "finale" else livello(q, i/FPS)).convert("RGB").tobytes()
def scena(T):
    if T < INTRO: return sigla(T)
    if T >= FINE: return finale(T-FINE)
    k = max(i for i, x in enumerate(T0) if x <= T); return livello(k, T-T0[k])
def _onda(im, y, su):                                            # cumuli di neve che coprono lo schermo fra un livello e l'altro
    d = ImageDraw.Draw(im)
    if su: d.rectangle((0, min(y, H), W, H), fill=(255, 255, 255))
    else: d.rectangle((0, 0, W, max(y, 0)), fill=(255, 255, 255))
    for i in range(9): r = 150+40*(i % 3); x = i*240; d.ellipse((x-r, y-r*.7, x+r, y+r*.7), fill=(255, 255, 255))
    return im
def neve_chiude(im, resta): return _onda(im, H+160-(H+320)*(1-resta/.28), True) if resta < .28 else im
def neve_apre(im, t): return _onda(im, (H+320)*(1-t/.28)-160, False) if t < .28 else im

# ---- audio: sottofondo dall'archivio 00 MUSICA (mai musica creata qui), effetti e voce ----
def colonna(base):
    """Sceglie i brani (quelli usati meno di recente) e li ricorda, cosi' rifare il video non cambia musica."""
    import datetime, musica as A
    reg = base+".musica.json"; voluti = Q.get("musica", ["NATALE"] if Q.get("neve", True) else ["BAMBINI", "ALLEGRA"])
    if os.path.exists(reg):
        v = json.load(open(reg, encoding="utf-8"))
        if v["voluti"] == voluti: return v["brani"]
    tutti = {f: os.path.join(A.QUI, g, f) for g, f in A.brani()}; cat = A.catalogo(); uso = json.load(open(A.USO, encoding="utf-8")) if os.path.exists(A.USO) else {}; br = []; tot = 0; giro = 0
    while tot < DUR+5 and giro < 40:
        for v in voluti:
            nome, dal = v if isinstance(v, list) else (v, None)
            f = next((x for x in tutti if A.semplice(nome) in A.semplice(x)), None)
            if not f:                                            # e' un gruppo: il meno usato che non c'e' gia'
                G_ = [x for _, x in A.brani(nome) if cat.get(x, {}).get("cantata") != "si"]; f = min([x for x in G_ if x not in [b[0] for b in br]] or G_, key=lambda x: uso.get(x, {}).get("quando", ""))
            mi, se = cat[f]["minuti"].split(":"); br.append([f, tutti[f], None if giro else dal]); tot += int(mi)*60+int(se)-2
        giro += 1
    for f in {b[0] for b in br}: uso[f] = {"quando": datetime.datetime.now().isoformat(timespec="seconds"), "per": "panda" if "panda" in os.environ.get("QDI_BRAND", "") else "quiz", "volte": uso.get(f, {}).get("volte", 0)+1}
    json.dump(uso, open(A.USO, "w", encoding="utf-8"), ensure_ascii=False, indent=1); json.dump(dict(voluti=voluti, brani=br), open(reg, "w", encoding="utf-8"), ensure_ascii=False, indent=1); return br
def suono(out, base):
    import re, musica as A
    n = int((DUR+1)*SR); mus = np.zeros((n, 2), np.float32); eff, voc = np.zeros(n, np.float32), np.zeros(n, np.float32); media = lambda x, k: (lambda c: (c[k:]-c[:-k])/k)(np.concatenate([[0.], np.cumsum(np.pad(x, (k//2, k-k//2-1)).astype(np.float64))]))
    def metti(dove, t, x, v=1.): i = max(0, int(t*SR)); x = x[:max(0, n-i)]; dove[i:i+len(x)] += (x*v).astype(np.float32)
    def leggi(f, ch=1, af=None):
        x = (np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", f]+(["-af", af] if af else [])+["-f", "s16le", "-ac", str(ch), "-ar", str(SR), "-"], capture_output=True, check=True).stdout, np.int16)/32768).astype(np.float32); return x.reshape(-1, 2) if ch == 2 else x
    br = colonna(base); quando = {l["num"]: T0[k] for k, l in enumerate(L) if "num" in l}; t = 0.; usati = []; i = 0; f = int(1.6*SR)
    while t < DUR-2:
        nome, perc, _ = br[i % len(br)]; dopo = br[i+1][2] if i+1 < len(br) else None
        x = leggi(perc, 2, "silenceremove=start_periods=1:start_threshold=-45dB,dynaudnorm=f=400:g=21:m=5,loudnorm=I=-20:TP=-3:LRA=7"); dura = min(len(x)/SR, DUR-t+1, quando[dopo]-t+1.6 if dopo and quando[dopo] > t+20 else 1e9)
        x = x[:int(dura*SR)].copy(); f_ = min(f, len(x)//3); x[:f_] *= np.linspace(0 if t else .6, 1, f_)[:, None]; x[-f_:] *= np.linspace(1, 0, f_)[:, None]; metti(mus, t, x); usati.append((t, nome)); t += dura-1.6; i += 1
    sfx = {a: leggi(f"assets/sfx/{b}") for a, b in dict(pop="pop.wav", clic="click.wav", bello="brillio.wav", via="whoosh-cinematico.mp3", botto="botto.wav").items()}; sfx = {a: x/max(.05, np.abs(x).max()) for a, x in sfx.items()}; muto = np.ones(n, np.float32)
    def voce(x, t):
        if x and os.path.exists(file_voce(x)): y = leggi(file_voce(x)); metti(voc, t, y/max(.05, np.abs(y).max()))
    voce(Q["voce_titolo"], .2); voce(Q.get("voce_fine"), FINE+.3); tic = int(.35*SR)
    for k, l in enumerate(L):
        t = T0[k]; metti(eff, t-.25, sfx["via"][:SR], .3)
        if l["tipo"] == "clip": metti(eff, t, leggi(l["file"]), 1.3); muto[int((t-.3)*SR):int((t+l["dur"])*SR)] = 0; continue
        voce(l.get("voce"), t+.2)
        if l["tipo"] == "marchio": metti(eff, t+l["dur"]*l.get("svolta", .34), sfx["botto"], .8); continue
        if l["tipo"] == "cartello": metti(eff, t+.2, sfx["botto"], .5); continue
        if l.get("voce2"): voce(l["voce2"], t+l["t2"])
        metti(eff, t+.2, sfx["pop"], .35); voce(l.get("svela"), t+l["sv"]+.2); metti(eff, t+l["sv"], sfx["bello"], .5)
        for j in range(1, 4): metti(eff, t+l["sv"]-j, sfx["clic"], .45)
        for a0, *_ in l.get("mosse", []): metti(eff, t+a0, sfx["pop"][:tic], .22)
    giu = np.clip(media(np.abs(voc), 3000)*7, 0, 1); x = mus*(media(muto, 8000)*(1-.62*media(giu, 6000))*2.0*Q.get("volume_musica", 1))[:, None]+(eff*(1-.3*giu)*.5+voc*.8)[:, None]
    x = np.tanh(x*.9)[:int(DUR*SR)]; f = int(.5*SR); x[-f:] *= np.linspace(1, 0, f)[:, None]
    com = ["ffmpeg", "-hide_banner", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-"]; dati = x.astype(np.float32).tobytes()
    I = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", subprocess.run(com+["-af", "ebur128", "-f", "null", "-"], input=dati, capture_output=True).stderr.decode("utf8", "ignore"))[-1])
    subprocess.run(com+["-v", "error", "-af", f"volume={-13.8-I:.2f}dB,alimiter=limit=0.68:level=false", "-ar", "44100", out], input=dati, check=True)
    cit = list(dict.fromkeys(c for _, b in usati if (c := A.citazione(b)))); open(base+".citazioni.txt", "w", encoding="utf-8").write("\n".join(cit)); print("musica:", [(f"{int(a)//60}:{int(a)%60:02d}", b) for a, b in usati]); print("citazioni:", cit)

ENC = ["-r", str(FPS), "-c:v", "libx264", "-crf", "20", "-preset", "medium", "-pix_fmt", "yuv420p", "-video_track_timescale", "15360"]
def pezzo_video(q, dur, pool):
    """Monta un pezzo solo se non c'e' gia' uguale in .tmp/gioco."""
    d = os.path.join(C.QF, ".tmp", "gioco"); os.makedirs(d, exist_ok=True); l = L[q] if isinstance(q, int) else {x: Q.get(x) for x in ("titolo", "sottotitolo", "livelli_scritta", "intro_emoji")+(("anteprime", "via") if "anteprime" in Q else ())}
    f = os.path.join(d, hashlib.sha1(json.dumps([q, l, dur, Q.get("versione", 1)], sort_keys=True).encode()).hexdigest()[:14]+".mp4")
    if os.path.exists(f): return f
    if l.get("tipo") == "clip": subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", l["file"], "-an", "-vf", f"scale={W}:{H},fps={FPS},tpad=stop_mode=clone:stop_duration=1", "-t", f"{dur:.4f}"]+ENC+[f+".tmp.mp4"], check=True)
    else:
        p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-"]+ENC+[f+".tmp.mp4"], stdin=subprocess.PIPE)
        for b in pool.imap(fotogramma, [(q, i) for i in range(round(dur*FPS))], chunksize=12): p.stdin.write(b)
        p.stdin.close(); assert p.wait() == 0
    os.replace(f+".tmp.mp4", f); return f
if __name__ == "__main__":
    out = a_[1]; mm = lambda x: f"{int(x)//60}:{int(x)%60:02d}"; print("durata", mm(DUR), "livelli", NL); cap = []
    for k, l in enumerate(L):
        if l.get("diff") and l["diff"] != "BONUS" and l["diff"] not in [c[1] for c in cap]: cap.append((T0[k] if cap else 0, l["diff"]))
    print("capitoli", [(mm(a), b) for a, b in cap]+[(mm(FINE), "fine")])
    for k in range(len(L)): prep(k)                              # scarica foto e sagome una volta sola
    prep.cache_clear()
    if "--foto" in a_ or "--livelli" in a_:
        if "--foto" in a_: T = [float(x) for x in a_[a_.index("--foto")+1].split(",")]
        else: T = [T0[k]+v for x in a_[a_.index("--livelli")+1].split(",") for k, l in enumerate(L) if l.get("num") == int(x) for v in (l["sv"]-1, l["sv"]+1.4)]
        for i, x in enumerate(T): scena(x).convert("RGB").resize((960, 540)).save(f"{out}-{i:03d}.jpg", quality=88)
        sys.exit()
    suono(out+".wav", out)
    if "--audio" in a_: sys.exit()
    with Pool(int(os.environ.get("QDI_PROCESSI", 8)), maxtasksperchild=60) as pool:
        F = [pezzo_video("sigla", INTRO, pool)]
        for k, l in enumerate(L): F.append(pezzo_video(k, l["dur"], pool)); print(f"  {k+1}/{len(L)}", flush=True)
        if DFINE: F.append(pezzo_video("finale", DFINE, pool))
    lista = out+".txt"
    with open(lista, "w", encoding="utf-8") as h: h.writelines("file '"+x.replace("\\", "/")+"'\n" for x in F)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lista, "-i", out+".wav", "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-af", "alimiter=limit=0.56:level=false", "-c:a", "aac", "-aac_coder", "fast", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out], check=True); print("fatto", out)
