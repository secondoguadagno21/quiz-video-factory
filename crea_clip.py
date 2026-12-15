"""Sigla, "iscriviti" e finale QDI (16:9) con logo 3D e font tondo.
Uso: python crea_clip.py [intro|cta|outro|transizione ...] [--cartella out] [--foto 0.5,1.2]   (--foto: solo fotogrammi di prova)
I riquadri del finale stanno dove stavano nel vecchio outro: la schermata finale di YouTube va bene com'e'."""
import math, os, random, subprocess, sys
from functools import lru_cache
from multiprocessing import Pool
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from logo3d import scritta, raggi, stellina, scala, FONT, NAVY, V, B, R, G
W, H, FPS = 1920, 1080, 30
QF = os.path.dirname(os.path.abspath(__file__)); BR = os.path.join(QF, "assets", "brand")
MASC = os.path.join(QF, os.environ.get("QDI_MASCOTTE", "assets/brand/mascotte3d"))      # panda.py mette il panda
MUSICA = ("assets/musica/Groove - Dyalla.mp3", 10.1)            # brano e secondo in cui "parte"
TEMA = {"intro": ((8, 62, 205), (22, 118, 250)), "cta": ((92, 24, 190), (146, 58, 245)), "outro": ((8, 62, 205), (22, 118, 250)), "transizione": ((8, 62, 205), (22, 118, 250))}
SEC = {"intro": 4.2, "cta": 4.0, "outro": 10.0, "transizione": 1.8}
BOX = [(138, 298, 842, 694), (1078, 298, 1782, 694)]            # 704x396: 16:9 esatto
TONDO = (960, 868, 122)                                        # posto per il pulsante Iscriviti di YouTube

# ---- pezzi ----
@lru_cache(None)
def fondo(nome):
    c1, c2 = TEMA[nome]; return raggi(2300, 2300, 1150, 1150, c1, c2, 16, .7).convert("RGB")
@lru_cache(None)
def testo(t, col, w=None, h=None, size=320):
    c = {"V": V, "B": B, "R": R, "G": G}
    return scala(scritta(t, [c[x] for x in (col if len(col) == len(t) else col[0]*len(t))], size), w=w, h=h)
@lru_cache(None)
def faccia(n, h):
    m = Image.open(f"{MASC}/mascotte-3d-{n}.png").convert("RGBA"); return ombra(scala(m.crop(m.getbbox()), h=h))
@lru_cache(None)
def emoji(cod, h):
    m = Image.open(f"{BR}/emoji3d/{cod}.png").convert("RGBA"); return ombra(scala(m.crop(m.getbbox()), h=h))
def ombra(g, r=14, giu=14):
    L = Image.new("RGBA", (g.width+r*4, g.height+r*4+giu), (0, 10, 40, 0)); a = Image.new("L", L.size, 0)
    a.paste(g.getchannel("A"), (r*2, r*2+giu)); L.putalpha(a.filter(ImageFilter.GaussianBlur(r)).point(lambda v: v*120//255))
    L.alpha_composite(g, (r*2, r*2)); return L
@lru_cache(None)
def pillola(t, w, h, col, ct, icona=0):
    k = 2; S = Image.new("RGBA", (w*k, (h+12)*k), (0, 0, 0, 0)); d = ImageDraw.Draw(S); r = h*k//2
    d.rounded_rectangle((0, 12*k, w*k-1, (h+12)*k-1), r, fill=NAVY); d.rounded_rectangle((0, 0, w*k-1, h*k-1), r, fill=NAVY)
    b = max(5, h//18)*k; d.rounded_rectangle((b, b, w*k-b, h*k-b), r-b, fill=col)
    luce = Image.new("RGBA", S.size, (0, 0, 0, 0)); ImageDraw.Draw(luce).rounded_rectangle((r*.7, b*1.9, w*k-r*.7, h*k*.36), h*k//8, fill=(255, 255, 255, 60)); S.alpha_composite(luce)
    s = int(h*k*.56); spazio = (w-icona)*k-h*k*.75
    while ImageFont.truetype(FONT, s).getlength(t) > spazio: s -= 2
    ImageDraw.Draw(S).text(((w+icona)*k/2, h*k/2), t, font=ImageFont.truetype(FONT, s), fill=ct, anchor="mm")
    return ombra(S.resize((w, h+12), Image.LANCZOS), 10, 8)

# ---- movimento ----
def lim(x): return max(0., min(1., x))
def rimbalzo(t, t0, d=.45):                                    # 0 -> supera 1 -> 1
    x = lim((t-t0)/d); return 0 if x <= 0 else 1+2.2*(x-1)**3+1.2*(x-1)**2
def frena(t, t0, d=.35): return 1-(1-lim((t-t0)/d))**3
def colpo(t, t0, d=.3, q=.1): x = (t-t0)/d; return 1+q*math.sin(math.pi*x) if 0 < x < 1 else 1
def posa(im, g, cx, cy, z=1, ang=0, alfa=1):
    if z <= .02 or alfa <= 0: return
    if abs(z-1) > .002: g = g.resize((max(1, round(g.width*z)), max(1, round(g.height*z))), Image.BICUBIC)
    if abs(ang) > .05: g = g.rotate(ang, resample=Image.BICUBIC, expand=True)
    if alfa < 1: g = g.copy(); g.putalpha(g.getchannel("A").point(lambda v: int(v*alfa)))
    x, y = int(cx-g.width/2), int(cy-g.height/2); im.paste(g, (x, y), g)
def base(nome, t):
    f = fondo(nome).rotate(-t*7, resample=Image.BICUBIC); x, y = 1150-W//2, 1150-H//2
    return f.crop((x, y, x+W, y+H)).convert("RGBA")
def domande(im, t, posti):                                     # punti interrogativi che galleggiano
    for i, (x, y, h) in enumerate(posti):
        posa(im, testo("?", "VBRG"[i % 4], h=h), x, y+16*math.sin(t*2.2+i*1.7), rimbalzo(t, .1+i*.05), 12*math.sin(t*1.8+i))
def coriandoli(im, t, t0, x0, y0, n=110, seme=3, forza=1.):
    u = t-t0
    if not 0 < u < 2.2: return
    rnd = random.Random(seme)
    for _ in range(n):
        a, v = rnd.uniform(0, 2*math.pi), rnd.uniform(.35, 1)*1500*forza; q = (1-math.exp(-2.6*u))/2.6
        x, y = x0+math.cos(a)*v*q*1.25, y0+math.sin(a)*v*q-160*u+430*u*u
        c = rnd.choice((V, B, R, G, (60, 190, 255))); s = rnd.randint(16, 32); g = rnd.uniform(-500, 500)*u
        p = Image.new("RGBA", (s, max(4, int(s*.55*abs(math.cos(u*7+a))))), c+(int(255*lim((2.2-u)/.6)),)).rotate(g, expand=True)
        im.paste(p, (int(x), int(y)), p)
def lampo(im, f):
    return Image.blend(im, Image.new("RGBA", im.size, (235, 248, 255, 255)), lim(f)) if f > 0 else im

# ---- le tre clip ----
def intro(t):
    im = base("intro", t); fine = lim((t-3.9)/.3)
    domande(im, t, [(90, 130, 170), (1810, 120, 150), (90, 930, 150), (1835, 600, 130)])
    coriandoli(im, t, .62, 520, 520); coriandoli(im, t, 1.5, 1330, 420, 80, 9, .8)
    c = frena(t, .12, .48); y = -600+(500+600)*c               # la mascotte piomba dall'alto e si schiaccia
    k = lim((t-.6)/.35); sq = .13*math.sin(k*math.pi*2)*(1-k)
    m = faccia("risata", 800); m = m.resize((int(m.width*(1+sq)), int(m.height*(1-sq))), Image.BICUBIC) if abs(sq) > .004 else m
    posa(im, m, 510, y+(10*math.sin(t*7) if t > 1 else 0), 1, (1-c)*40+(3*math.sin(t*7) if t > 1 else 0))
    L = [testo(l, c, h=385, size=420) for l, c in zip("QUIZ", "VBBR")]; x = 1330-(sum(g.width for g in L)-80*3)/2
    for i, g in enumerate(L):
        x += g.width-80; posa(im, g, x+80-g.width/2, 262-14*abs(math.sin((t-1.9)*6-i*.5))*(1.9 < t < 3.4), rimbalzo(t, .62+i*.11))
    posa(im, testo("DIVERTENTI", "G", w=900), 1330+1500*(1-frena(t, 1.08)), 520)
    posa(im, testo("ITALIA", "VVBBRR", w=760), 1330, 715, rimbalzo(t, 1.38)*colpo(t, 2.5))
    posa(im, pillola("PIÙ QUIZ, PIÙ DIVERTIMENTO!", 940, 112, B, NAVY), 1330, 925, rimbalzo(t, 1.9)*colpo(t, 2.8, .35, .06))
    if t > 1.5:
        for i, (x, y, r) in enumerate(((1790, 300, 34), (900, 420, 26), (170, 330, 30), (860, 820, 30))):
            s = abs(math.sin(t*3+i*1.3)); r = int(r*s)
            if r > 5: stellina(im, x, y, r)
    return lampo(im, max(1-t/.2, fine, .55*(1-abs(t-.62)/.09)))

CLIC = 2.0
def cta(t):
    im = base("cta", t); dopo = t >= CLIC
    domande(im, t, [(80, 150, 140), (1845, 160, 140), (85, 960, 120), (1840, 960, 130)])
    posa(im, testo("TI STA PIACENDO?", "G", w=1500), 960, 165, rimbalzo(t, .08)*colpo(t, .75, .3, .05), 1.2*math.sin(t*5))
    n, z = ("pollice-su", rimbalzo(t, CLIC, .4)*.35+.65) if dopo else ("risata", rimbalzo(t, .2))
    posa(im, faccia(n, 640), 430, 660-12*abs(math.sin(t*6)), z, 4*math.sin(t*6))
    posa(im, testo("LASCIA UN LIKE", "B", w=800), 1250, 405, rimbalzo(t, .45))
    giu = 1-.10*lim(1-abs(t-CLIC)/.12); bx = 1250+1600*(1-frena(t, .65))
    g = pillola("ISCRITTO!", 920, 220, V, B, 150) if dopo else pillola("ISCRIVITI", 920, 220, R, B, 150)
    posa(im, g, bx, 640, giu*colpo(t, CLIC+.12, .4, .12)*(1 if dopo else 1+.025*math.sin(t*9)))
    suona = 22*math.sin((t-CLIC)*26)*max(0, 1-(t-CLIC)/1.3) if dopo else 8*math.sin(t*8)
    posa(im, emoji("1f514", 175), bx-325, 628, colpo(t, CLIC+.1, .5, .25), suona)
    posa(im, testo("COSÌ NON PERDI", "B", w=640), 1250, 845, rimbalzo(t, 2.6, .3)); posa(im, testo("IL PROSSIMO QUIZ!", "G", w=860), 1250, 965, rimbalzo(t, 2.75, .3))
    posa(im, emoji("1f44d", 190), 1755, 420, rimbalzo(t, 1.3)*colpo(t, CLIC+.35, .4, .25), 10*math.sin(t*7))
    if t > 1.3:                                                # la mano arriva, clicca e se ne va
        a = frena(t, 1.35, .5); v = lim((t-2.5)/.35)
        posa(im, emoji("1f446", 210), 1440+320*(1-a), 790+400*(1-a)+(14 if abs(t-CLIC) < .1 else 0), 1, 12, 1-v)
    coriandoli(im, t, CLIC, 1250, 620, 120, 5)
    return lampo(im, max(1-t/.15, (t-3.8)/.2))

def outro(t):
    im = base("outro", t)
    domande(im, t, [(70, 500, 110), (1850, 500, 110), (960, 365, 120)])
    posa(im, testo("SCEGLI LA TUA PROSSIMA SFIDA!", "G", w=1640), 960, 138, rimbalzo(t, .1)*colpo(t, 5, .5, .05))
    for i, (x0, y0, x1, y1) in enumerate(BOX):                 # cornici: il video consigliato ci va sopra preciso
        z = rimbalzo(t, .3+i*.15)
        if z <= 0: continue
        C = Image.new("RGBA", (780, 470), (0, 0, 0, 0)); d = ImageDraw.Draw(C); luce = .5+.5*math.sin(t*4+i*math.pi)
        d.rounded_rectangle((18, 24, 762, 464), 34, fill=(0, 10, 40, 120)); d.rounded_rectangle((14, 13, 766, 457), 34, fill=NAVY)
        d.rounded_rectangle((22, 21, 758, 449), 28, fill=tuple(int(a+(b-a)*luce) for a, b in zip(B, G)))
        d.rounded_rectangle((32, 31, 748, 439), 14, fill=NAVY); d.rectangle((38, 37, 742, 433), fill=(20, 60, 150))
        d.polygon([(345, 180), (345, 290), (445, 235)], fill=(255, 255, 255, 235))
        posa(im, C, (x0+x1)/2, (y0+y1)/2, z)
    cx, cy, r = TONDO; z = rimbalzo(t, .7); k = 2; S = Image.new("RGBA", (640, 640), (0, 0, 0, 0)); d = ImageDraw.Draw(S)
    for rr, c in ((r+24, NAVY), (r+17, R), (r+5, NAVY), (r, (20, 60, 150))): d.ellipse((320-rr*k, 320-rr*k, 320+rr*k, 320+rr*k), fill=c)
    posa(im, S.resize((320, 320), Image.LANCZOS), cx, cy, z*(1+.025*math.sin(t*5)))
    posa(im, emoji("1f514", 130), cx, cy, z, 12*math.sin(t*8)*(math.sin(t*1.6) > 0))
    posa(im, pillola("ISCRIVITI", 300, 72, R, B), cx, 1020, rimbalzo(t, .85))
    posa(im, faccia("pollice-su", 296), 190, 900-10*abs(math.sin(t*4)), rimbalzo(t, .6), 4*math.sin(t*4))
    posa(im, testo("GRAZIE PER", "B", w=370), 590, 830, rimbalzo(t, .9)); posa(im, testo("AVER GIOCATO!", "B", w=410), 590, 935, rimbalzo(t, 1.0))
    posa(im, testo("QUANTE NE HAI", "B", w=560), 1480, 790, rimbalzo(t, 1.1)); posa(im, testo("INDOVINATE?", "G", w=560), 1480, 885, rimbalzo(t, 1.2))
    posa(im, pillola("SCRIVILO NEI COMMENTI!", 620, 84, B, NAVY), 1480, 1000, rimbalzo(t, 1.4)*colpo(t, 4, .4, .08)*colpo(t, 7, .4, .08))
    coriandoli(im, t, .35, 960, 500, 130, 11, 1.1)
    return lampo(im, max(1-t/.15, (t-9.7)/.3))

def transizione(t):
    """Fra un livello e l'altro: la faccina con gli occhiali sfreccia, frena al centro e riparte."""
    im = base("transizione", t*4); u = frena(t, 0, .4); v = lim((t-1.42)/.33)**2
    d = ImageDraw.Draw(im); rnd = random.Random(4); forza = (1-u)+v      # righe di velocita'
    for _ in range(26):
        y, l, s, x = rnd.randint(0, H), rnd.randint(300, 900), rnd.randint(5, 16), rnd.randint(-400, W)
        if forza > .05: x = (x-t*5200) % (W+900)-900; d.rounded_rectangle((x, y, x+l*min(1, forza), y+s), s//2, fill=(190, 235, 255, 255))
    posa(im, faccia("occhiali", 760), 480+2000*(1-u)-2600*v, 540-10*abs(math.sin(t*9)), 1, -25*(1-u)+25*v+4*math.sin(t*9)*(u > .95))
    posa(im, testo("ORA SI FA", "B", w=860), 1360-2600*v, 400, rimbalzo(t, .3, .35))
    posa(im, testo("DURA!", "G", w=880, size=420), 1360-2600*v, 690, rimbalzo(t, .5, .35)*colpo(t, .95, .35, .08), 3*math.sin(t*12))
    return lampo(im, max(.8*(1-t/.1), .9*(t-1.7)/.1))

# ---- audio: musica del canale + effetti sui momenti chiave ----
SUONI = {"intro": [("whoosh-grande.mp3", 0, .7), ("botto.wav", .58, .9), ("pop.wav", .73, .8), ("pop.wav", .84, .8), ("pop.wav", .95, .8), ("whoosh-cinematico.mp3", 1.0, .4), ("brillio.wav", 1.45, .7), ("pop.wav", 1.92, .7)],
         "cta": [("pop.wav", .1, .8), ("pop.wav", .47, .7), ("whoosh-cinematico.mp3", .55, .4), ("click.wav", CLIC, 1.3), ("brillio.wav", CLIC+.06, .9)],
         "outro": [("whoosh-grande.mp3", 0, .5), ("pop.wav", .32, .8), ("pop.wav", .47, .8), ("pop.wav", .72, .7), ("brillio.wav", 1.2, .6)]}
SUONI["transizione"] = [("whoosh-grande.mp3", 0, .7), ("pop.wav", .32, .8), ("botto.wav", .5, .7), ("whoosh-cinematico.mp3", 1.3, .5)]
PARTE = {"transizione": 0, "intro": .6, "cta": 0, "outro": .1}
def audio(nome, out):
    d, (mus, t0) = SEC[nome], MUSICA; ing = ["-ss", f"{t0-PARTE[nome]}", "-t", f"{d}", "-i", os.path.join(QF, mus)]
    via = 1.5 if nome == "outro" else .6
    fl = [f"[0:a]aresample=44100,aformat=channel_layouts=stereo,volume={0 if nome == 'transizione' else 0.55},afade=t=in:d=0.05,afade=t=out:st={d-via}:d={via}[m]"]; lab = "[m]"
    for i, (f, t, v) in enumerate(SUONI[nome], 1):
        ing += ["-i", os.path.join(QF, "assets", "sfx", f)]; ms = int(t*1000)
        fl.append(f"[{i}:a]aresample=44100,aformat=channel_layouts=stereo,volume={v},adelay={ms}|{ms}[s{i}]"); lab += f"[s{i}]"
    fl.append(f"{lab}amix=inputs={len(SUONI[nome])+1}:duration=first:normalize=0,loudnorm=I={-19 if nome == 'transizione' else -14}:TP=-1.5:LRA=11,aresample=44100,apad,atrim=0:{d}[a]")
    subprocess.run(["ffmpeg", "-v", "error", "-y", *ing, "-filter_complex", ";".join(fl), "-map", "[a]", out], check=True)

def quadro(a): return globals()[a[0]](a[1]/FPS).convert("RGB").tobytes()
def monta(nome, out):
    n = round(SEC[nome]*FPS); wav = out+".wav"; audio(nome, wav)
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", wav,
                          "-c:v", "libx264", "-crf", "17", "-preset", "medium", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-t", str(SEC[nome]), "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    with Pool(min(6, os.cpu_count() or 2)) as pool:
        for b in pool.imap(quadro, [(nome, i) for i in range(n)], chunksize=4): p.stdin.write(b)
    p.stdin.close(); assert p.wait() == 0; os.remove(wav); print("fatto", out)

if __name__ == "__main__":
    a = sys.argv[1:]; op = lambda k, v: a[a.index(k)+1] if k in a else v
    cart, foto = op("--cartella", BR), op("--foto", None); os.makedirs(cart, exist_ok=True)
    FILE = {"intro": "intro.mp4", "cta": "cta-iscriviti.mp4", "outro": "outro.mp4", "transizione": "transizione.mp4"}
    for nome in [x for x in a if x in FILE] or ["intro", "cta", "outro"]:
        if foto:
            for t in foto.split(","): globals()[nome](float(t)).convert("RGB").save(os.path.join(cart, f"{nome}-{t}.png"))
        else: monta(nome, os.path.join(cart, FILE[nome]))
