"""Quiz misto con scene di film: 4 giochi che si alternano (cultura, film, voce, oggetto). Formato 16:9, regole in CLAUDE.md "Quiz misti con scene di film".
Uso: python quiz_misto.py quiz/x.json uscita.mp4 [--foto 3:8.5,12:2]   (--foto domanda:secondo, solo fotogrammi di prova in out/misto-foto.jpg)
Nel quiz: "domande" con tipo, kira_q, kira_r, r, nota (curiosita', max 60) e: cultura -> q ("copri": true se la foto svela la risposta); film -> src, t, t2 (scena, scena della soluzione, senza audio);
voce -> src, t, t2 (inizio e fine battuta), film. "clip": cartella dei video sorgente, "tabellone": [[nome, immagine, fuoco]], "ritagli": {src: [x0,y0,x1,y1]}.
Foto di cultura e oggetto in assets/bonus/<quiz>/NN.jpg. Voce di Kira gia' registrata in .cache_voce/esterna. Musica solo da 00 MUSICA."""
import json, math, os, random, subprocess, sys, wave
from functools import lru_cache
from multiprocessing import Pool
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps
import voce, crea_clip as C
from crea_clip import posa, rimbalzo, lim, colpo, coriandoli, ombra, testo, pillola, faccia, NAVY, G, B, W, H, FPS
from logo3d import raggi, scala, FONT
sys.path.append(os.path.join(os.path.dirname(C.QF), "00 MUSICA"))
QP = sys.argv[1]; Q = json.load(open(QP, encoding="utf-8")); D = Q["domande"]; NOME = os.path.splitext(os.path.basename(QP))[0]
TMP = os.path.join(C.QF, ".tmp_misto", NOME); FOTO = os.path.join(C.QF, "assets", "bonus", NOME); SR = 44100
TIT = {"cultura": "CULTURA GENERALE", "film": "INDOVINA IL FILM", "voce": "CHI HA PARLATO?", "oggetto": "COME SI CHIAMA?"}
COL = {"cultura": ((176, 14, 52), (222, 38, 80)), "film": ((10, 62, 200), (28, 110, 245)), "voce": ((205, 82, 10), (245, 125, 30)), "oggetto": ((88, 26, 182), (138, 60, 238)), "pausa": ((8, 62, 205), (22, 118, 250))}
VERDE = (34, 178, 84); ORO = (255, 200, 40)
def fv(x): return os.path.join(voce.ESTERNA, voce.firma(x)+".wav")
def dur(p): return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p], capture_output=True, text=True).stdout)
c_ = lambda x: math.ceil(x*FPS)/FPS

# ---- linea del tempo ----
def linea():
    L = [dict(tipo="gancio", k=Q["gancio"])]; n = len(D); finale = "Scopri il tuo punteggio! " + " ".join(f"Da {a} a {b}: {x}!" for (a, b), x in zip(Q["fasce"], Q["pagella"])) + " Scrivi il tuo nei commenti!"
    for i, d in enumerate(D):
        if i == 10: L.append(dict(tipo="clip", f="assets/brand/intro.mp4"))
        if i == 30: L.append(dict(tipo="clip", f="assets/brand/cta.mp4" if os.path.exists("assets/brand/cta.mp4") else json.load(open("brand.json", encoding="utf-8"))["risorse"]["cta"]))
        if i == 6: L.append(dict(tipo="cartello", a=voce.SFIDE[0][0], b=voce.SFIDE[0][1], k=voce.SFIDE[0][2], m="pollice-su"))
        if i == 15: L.append(dict(tipo="cartello", a=voce.SFIDE[1][0], b=voce.SFIDE[1][1], k=voce.SFIDE[1][2], m="risata"))
        if i == 21: L.append(dict(tipo="cartello", a="QUANTE NE HAI INDOVINATE?", b="SCRIVILO NEI COMMENTI!", k=Q["meta"], m="pensierosa"))
        if i == 27: L.append(dict(tipo="cartello", a=voce.SFIDA_FINALE[0], b=voce.SFIDA_FINALE[1], k=voce.SFIDA_FINALE[2], m="stupita"))
        L.append(dict(d, n=i+1))
    L += [dict(tipo="pagella", k=finale), dict(tipo="clip", f=json.load(open("brand.json", encoding="utf-8"))["risorse"]["outro"])]
    t = 0
    for j, l in enumerate(L):
        l["j"] = j; l["t0"] = t; tp = l["tipo"]
        if tp == "clip": l["dur"] = c_(dur(l["f"])-.04)
        elif tp == "pagella": l["dur"] = c_(dur(fv(l["k"]))+1.2)
        elif tp in ("gancio", "cartello"): l["dur"] = c_(dur(fv(l["k"]))+(.35 if tp == "gancio" else .6))
        else:
            q, r = dur(fv(l["kira_q"])), dur(fv(l["kira_r"]))
            if tp == "film": l["tb"] = max(6.2, q+.5); l["tq"] = .15
            elif tp == "voce": l["ta"] = .55; l["da"] = l["t2"]-l["t"]; l["tq"] = l["ta"]+l["da"]+.15; l["tb"] = l["tq"]+q*.8
            else: l["tq"] = .2; l["tb"] = max(1.4, .2+q+.1)
            l["tr"] = l["tb"]+5; l["dur"] = c_(l["tr"]+max(5.2 if tp == "voce" else 3.9, r+1.9))
        t += l["dur"]
    return L, t

# ---- pezzi grafici ----
def masch(w, h, r): m = Image.new("L", (w*2, h*2), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w*2-1, h*2-1), r*2, fill=255); return m.resize((w, h), Image.LANCZOS)
@lru_cache(None)
def bordo(w, h, col=(255, 255, 255), r=40, b=10):                # cornice vuota dentro: si incolla la foto, poi questa
    g = Image.new("RGBA", (w+4*b, h+4*b), (0, 0, 0, 0)); g.paste(NAVY, (0, 0), masch(w+4*b, h+4*b, r+2*b)); g.paste(col, (b, b), masch(w+2*b, h+2*b, r+b)); return g
def quadro(im, w, h, col=(255, 255, 255), r=40, b=10, su=.5): g = bordo(w, h, col, r, b).copy(); g.paste(im if im.size == (w, h) else ImageOps.fit(im.convert("RGB"), (w, h), Image.LANCZOS, centering=(.5, su)), (2*b, 2*b), masch(w, h, r)); return g
@lru_cache(None)
def fondo(tp): g = raggi(2300, 2300, 1150, 1150, *COL[tp], 16, .7).convert("RGB"); return g
def righe(t, f, larg):
    out, r = [], ""
    for p in t.split():
        if r and f.getlength(r+" "+p) > larg: out.append(r); r = p
        else: r = (r+" "+p).strip()
    return out+[r]
@lru_cache(None)
def blocco(t, w, h, col, smax, cont=0):                          # testo centrato che riempie lo spazio
    s = smax
    while True:
        f = ImageFont.truetype(FONT, s); R = righe(t, f, w)
        if (len(R)*s*1.16 <= h and max(f.getlength(x) for x in R) <= w) or s < 24: break
        s -= 2
    g = Image.new("RGBA", (w+40, h+40), (0, 0, 0, 0)); d = ImageDraw.Draw(g); y = (h+40)/2-len(R)*s*1.16/2+s*.58
    for x in R: d.text(((w+40)/2, y), x, font=f, fill=col, anchor="mm", stroke_width=cont, stroke_fill=NAVY); y += s*1.16
    return g
@lru_cache(None)
def numero(n):
    g = Image.new("RGBA", (300, 300), (0, 0, 0, 0)); d = ImageDraw.Draw(g); d.ellipse((10, 10, 290, 290), fill=NAVY); d.ellipse((26, 26, 274, 274), fill=G)
    d.text((150, 154), str(n), font=ImageFont.truetype(FONT, 150 if n < 10 else 126), fill=NAVY, anchor="mm"); return ombra(g.resize((140, 140), Image.LANCZOS), 8, 6)
@lru_cache(None)
def logo(h): return scala(Image.open(os.path.join(C.BR, "logo-quiz-3d.png")).convert("RGBA"), h=h)
@lru_cache(None)
def targa(t, w, h, col=VERDE, ct=(255, 255, 255)):
    g = bordo(w, h, (255, 255, 255), h//2, 7).copy(); g.paste(col, (14, 14), masch(w, h, h//2)); x = blocco(t, w-90, h-16, ct, int(h*.72)); g.alpha_composite(x, ((g.width-x.width)//2, (g.height-x.height)//2)); return ombra(g, 10, 8)
@lru_cache(None)
def foto(n): return Image.open(os.path.join(FOTO, f"{n-1:02d}.jpg")).convert("RGB")
@lru_cache(None)
def fq(n, w, h):
    f = foto(n)
    if w > 1000 and f.height > f.width:                          # foto verticale nel riquadro largo: intera, sopra la stessa foto sfocata
        g = ImageOps.fit(f, (w, h), Image.LANCZOS).filter(ImageFilter.GaussianBlur(40)); x = ImageOps.contain(f, (w, h), Image.LANCZOS); g.paste(x, ((w-x.width)//2, 0)); f = g
    return ombra(quadro(f, w, h, su=.18 if f.height > f.width else .5), 12, 10)
@lru_cache(None)
def fcop(n, w, h):                                               # foto che svelerebbe la risposta: sfocata col "?" fino alla soluzione
    f = foto(n); g = ImageOps.fit(f, (w, h), Image.LANCZOS, centering=(.5, .18 if f.height > f.width else .5)).filter(ImageFilter.GaussianBlur(45)).convert("RGBA"); x = testo("?", "G", h=340); g.alpha_composite(x, ((w-x.width)//2, (h-x.height)//2)); return ombra(quadro(g.convert("RGB"), w, h), 12, 10)
@lru_cache(None)
def carta(t, w, h): g = bordo(w, h, (255, 255, 255)).copy(); x = blocco(t, w-70, h-60, NAVY, 92); g.alpha_composite(x, ((g.width-x.width)//2, (g.height-x.height)//2)); return ombra(g, 12, 10)
@lru_cache(None)
def barra(i): return Image.open(os.path.join(TMP, "barra", f"{min(150, i+1):03d}.png")).convert("RGBA")
@lru_cache(8)
def scena(n, parte, i): return Image.open(os.path.join(TMP, "scene", f"{n}{parte}", f"{i+1:04d}.jpg")).convert("RGB")
def nscene(n, parte): return len(os.listdir(os.path.join(TMP, "scene", f"{n}{parte}")))
@lru_cache(None)
def tassello(k, stato):
    nome, img, fx = Q["tabellone"][k]; w, h = 330, 200; im = Image.open(os.path.join(C.QF, img)).convert("RGB"); im = im.crop((0, 0, im.width, 462)) if im.size == (1200, 640) else im
    g = quadro(ImageOps.fit(im, (w, h), Image.LANCZOS, centering=(fx, .35)), w, h, ORO if stato == "si" else (255, 255, 255), 26, 10 if stato == "si" else 6); b = 20 if stato == "si" else 12
    e = Image.new("RGB", (w, 52), VERDE if stato == "si" else NAVY); d = ImageDraw.Draw(e); s = 38
    while ImageFont.truetype(FONT, s).getlength(nome) > w-30: s -= 1
    d.text((w/2, 27), nome, font=ImageFont.truetype(FONT, s), fill="white", anchor="mm"); m = masch(w, h, 26).crop((0, h-52, w, h)); g.paste(e, (b, b+h-52), m)
    if stato == "no": g = g.copy(); g.putalpha(g.getchannel("A").point(lambda v: v*35//100))
    return g
POSTI = [(195+i*382, 130) for i in range(5)]+[(195, 403), (195+4*382, 403), (195, 676), (195+4*382, 676)]+[(195+i*382, 949) for i in range(5)]
RND = random.Random(5); FIOC = [(RND.random()*W, RND.random()*H, RND.uniform(45, 120), RND.uniform(3, 8), RND.uniform(8, 30), RND.random()*6.28) for _ in range(55)]
def base(tp, T):
    a = T*2.2 % 22.5; f = fondo(tp); z = .5; g = f.resize((1150, 1150)).rotate(-a, resample=Image.BILINEAR) if False else fasi(tp, int(a/22.5*90) % 90)
    im = g.copy(); d = ImageDraw.Draw(im, "RGBA")
    for x, y, v, r, am, f_ in FIOC: yy = (y+v*T) % (H+20)-10; xx = x+am*math.sin(T*.8+f_); d.ellipse((xx-r, yy-r, xx+r, yy+r), fill=(255, 255, 255, 120))
    return im.convert("RGBA")
@lru_cache(None)
def fasi(tp, k): return Image.open(os.path.join(TMP, "fondi", f"{tp}{k:02d}.jpg")).convert("RGB")

# ---- scene del quiz ----
def testa(im, l, t):
    posa(im, pillola(TIT[l["tipo"]], 900, 104, B, NAVY), 960, 82, rimbalzo(t, 0)); posa(im, numero(l["n"]), 108, 100, rimbalzo(t, .05)); im.alpha_composite(logo(150), (W-logo(150).width-24, 14))
def conta(im, l, t, cy, w):
    if l["tb"] <= t < l["tr"]:
        b = barra(int((t-l["tb"])*FPS)); posa(im, b if w == b.width else b.resize((w, int(b.height*w/b.width)), Image.BILINEAR), 960, cy)
def esito(im, l, t, y=905):
    if t >= l["tr"]:
        u = t-l["tr"]; posa(im, targa(l["r"], 1180, 112), 960, y, rimbalzo(u, 0)*colpo(u, .5, .4, .04)); posa(im, blocco(l["nota"], 1700, 76, G, 60, 6), 960, y+116, rimbalzo(u, .25))
def fotogramma(l, t, T):
    tp = l["tipo"]
    if tp in ("gancio", "cartello"):
        im = base("pausa", T)
        if tp == "gancio":
            posa(im, testo("QUIZ DI NATALE", "B", w=1500), 960, 190, rimbalzo(t, 0)); posa(im, testo("CON LE SCENE DEI FILM", "G", w=1560), 960, 400, rimbalzo(t, .5)); posa(im, faccia("risata", 470), 430, 770, rimbalzo(t, .2), 5*math.sin(t*4))
            posa(im, pillola(f"{len(D)} DOMANDE", 760, 150, (226, 30, 44), B), 1240, 690, rimbalzo(t, 1.2)); posa(im, pillola("TIENI IL CONTO!", 760, 130, B, NAVY), 1240, 880, rimbalzo(t, 2.2))
        else:
            posa(im, faccia(l["m"], 480), 960, 330, rimbalzo(t, 0), 5*math.sin(t*4)); posa(im, blocco(l["a"], 1700, 190, (255, 255, 255), 150, 12), 960, 700, rimbalzo(t, .1)); posa(im, blocco(l["b"], 1600, 120, G, 92, 9), 960, 880, rimbalzo(t, .45))
        return im
    if tp == "pagella":
        im = base("pausa", T); posa(im, testo("SCOPRI IL TUO PUNTEGGIO!", "G", w=1500), 960, 120, rimbalzo(t, 0)); tot = l["dur"]
        for i, ((a, b), nome, m, col) in enumerate(zip(Q["fasce"], Q["pagella"], ("dispiaciuta", "pollice-su", "occhiali"), ((226, 30, 44), (255, 176, 0), VERDE))):
            g = bordo(520, 620, (255, 255, 255)).copy(); g.paste((18, 66, 190), (20, 20), masch(520, 620, 40)); g.paste(col, (20, 20), masch(520, 620, 40).crop((0, 0, 520, 130))); x = blocco(f"DA {a} A {b}", 470, 100, (255, 255, 255), 84); g.alpha_composite(x, (20+260-x.width//2, 25)); x = blocco(nome, 470, 170, (255, 255, 255), 66); g.alpha_composite(x, (20+260-x.width//2, 145)); z = rimbalzo(t, tot*(.16+.2*i))
            posa(im, ombra(g, 12, 10), 340+i*620, 560, z); posa(im, faccia(m, 270), 340+i*620, 700, z)
        posa(im, pillola("SCRIVI IL TUO PUNTEGGIO NEI COMMENTI!", 1300, 110, B, NAVY), 960, 985, rimbalzo(t, tot*.72)); return im
    im = base(tp, T); n = l["n"]
    if tp == "cultura":
        testa(im, l, t); posa(im, (fcop if l.get("copri") and t < l["tr"] else fq)(n, 800, 590), 480, 500, rimbalzo(t, .05)*(1+.012*math.sin(t*1.5))); posa(im, carta(l["q"], 900, 590), 1400, 500, rimbalzo(t, .15)); conta(im, l, t, 945, 1000); esito(im, l, t)
    elif tp == "oggetto":
        testa(im, l, t); posa(im, fq(n, 1240, 640), 960, 505, rimbalzo(t, .05)*(1+.012*math.sin(t*1.5))); conta(im, l, t, 945, 1000); esito(im, l, t, 910)
    elif tp == "film":
        testa(im, l, t); z = rimbalzo(t, 0, .35)
        if t < l["tr"]:
            s = scena(n, "a", min(nscene(n, "a")-1, int(min(t, l["tb"])*FPS)))
            if t >= l["tb"]:
                s = Image.blend(s, Image.new("RGB", s.size, (4, 10, 50)), .62*lim((t-l["tb"])/.25)); d = ImageDraw.Draw(s); d.text((s.width/2, s.height/2), "IN PAUSA", font=ImageFont.truetype(FONT, 120), fill="white", anchor="mm", stroke_width=9, stroke_fill=NAVY)
        else: s = scena(n, "b", min(nscene(n, "b")-1, int((t-l["tr"])*FPS)))
        posa(im, quadro(s, 1200, 640, ORO), 960, 505, z); conta(im, l, t, 945, 1000); esito(im, l, t, 910)
    elif tp == "voce":
        u = t-l["tr"]; chi = [x[0] for x in Q["tabellone"]].index(l["r"])
        if u < 1.5:
            for k, (x, y) in enumerate(POSTI): posa(im, tassello(k, "si" if u >= 0 and k == chi else "no" if u >= 0 else ""), x, y, rimbalzo(t, .02*k, .3)*(1.07 if u >= 0 and k == chi else 1))
            if u < 0:
                posa(im, pillola("CHI HA PARLATO?", 860, 112, B, NAVY), 960, 345, rimbalzo(t, 0)); posa(im, numero(n), 490, 345, rimbalzo(t, .05))
                if t < l["tb"]:
                    d = ImageDraw.Draw(im); q = (t-l["ta"]) if l["ta"] <= t < l["ta"]+l["da"] else -1
                    for i in range(41):
                        a = 12+(ONDA(n)[int(max(0, q)*FPS)]*250*(.35+.65*abs(math.sin(i*1.7+t*9)))*(1-abs(i-20)/26) if q >= 0 else 0); x = 520+i*22; d.rounded_rectangle((x-7, 590-a/2, x+7, 590+a/2), 7, fill="white")
                else: posa(im, faccia("pensierosa", 190), 960, 505); conta(im, l, t, 700, 880)
            else: posa(im, targa(l["r"], 860, 130), 960, 540, rimbalzo(u, 0))
        else:
            testa(im, l, u+1); posa(im, quadro(scena(n, "b", min(nscene(n, "b")-1, int((u-1.5)*FPS))), 1200, 640, ORO), 960, 505, rimbalzo(u, 1.5, .35)); posa(im, targa(f"{l['r']} - {l['film']}" if l["r"] != l["film"] else l["r"], 1500, 112), 960, 910, 1); posa(im, blocco(l["nota"], 1700, 76, G, 60, 6), 960, 1026, rimbalzo(u, 1.7))
    if 0 <= t-l["tr"] < 1.6: coriandoli(im, t, l["tr"], 960, 560, 70, n)
    return im
@lru_cache(None)
def ONDA(n): return json.load(open(os.path.join(TMP, "scene", f"{n}onda.json")))

# ---- preparazione ----
def ritaglio(src, w, h):
    x0, y0, x1, y1 = Q["ritagli"][src]; zw, zh = x1-x0, y1-y0; r = w/h; cw, ch = (int(zh*r), zh) if zw/zh > r else (zw, int(zw/r)); return f"crop={cw}:{ch}:{x0+(zw-cw)//2}:{y0+(zh-ch)//2},scale={w}:{h}:flags=lanczos,fps={FPS}"
def prepara(L):
    os.makedirs(os.path.join(TMP, "barra"), exist_ok=True); os.makedirs(os.path.join(TMP, "fondi"), exist_ok=True)
    if len(os.listdir(os.path.join(TMP, "barra"))) < 150: subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "assets/brand/barra.mov", "-vf", "scale=1000:-1", os.path.join(TMP, "barra", "%03d.png")], check=True)
    for tp in COL:
        if not os.path.exists(os.path.join(TMP, "fondi", f"{tp}89.jpg")):
            f = fondo(tp)
            for k in range(90): g = f.rotate(-k*.25, resample=Image.BICUBIC); g.crop((190, 610, 2110, 1690)).save(os.path.join(TMP, "fondi", f"{tp}{k:02d}.jpg"), quality=93)
    for l in L:
        if l["tipo"] not in ("film", "voce"): continue
        s = os.path.join(C.QF, Q["clip"], l["src"]+".mp4"); n = l["n"]; pezzi = [("a", l["t"], l["tb"]+.1), ("b", l["t2"], 5)] if l["tipo"] == "film" else [("b", l.get("tv", l["t"]), 4.2)]
        sv = l.get("srcv", l["src"]); s2 = os.path.join(C.QF, Q["clip"], sv+".mp4")          # srcv: scena presa da un altro file rispetto alla battuta
        for p, t0, d in pezzi:
            c = os.path.join(TMP, "scene", f"{n}{p}"); firma = f"{sv}{t0}{d:.2f}{Q['ritagli'][sv]}"; sf = c+".txt"
            if os.path.exists(sf) and open(sf).read() == firma: continue
            os.makedirs(c, exist_ok=True); [os.remove(os.path.join(c, x)) for x in os.listdir(c)]
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(t0), "-i", s2, "-t", f"{d:.2f}", "-an", "-vf", ritaglio(sv, 1200, 640), "-q:v", "3", os.path.join(c, "%04d.jpg")], check=True); open(sf, "w").write(firma)
        if l["tipo"] == "voce":
            w = os.path.join(TMP, "scene", f"{n}voce.wav"); subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(l["t"]), "-i", s, "-t", str(l["da"]), "-vn", "-af", f"afade=t=in:d=0.05,afade=t=out:st={l['da']-.25}:d=0.25,loudnorm=I=-16:TP=-1.5", "-ar", str(SR), "-ac", "1", w], check=True)
            a = np.abs(leggi(w)[:, 0]); p = SR//FPS; e = np.array([a[i*p:(i+1)*p].mean() if len(a) > i*p else 0 for i in range(int(l["da"]*FPS)+3)]); json.dump((e/max(1e-6, e.max())).round(3).tolist(), open(os.path.join(TMP, "scene", f"{n}onda.json"), "w"))

# ---- audio ----
def leggi(p): return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"], capture_output=True).stdout, np.float32).reshape(-1, 2)
def audio(L, TOT, dest):
    import musica as M
    N = int(TOT*SR)+SR; voci, sfx, mus, muto = np.zeros((N, 2), np.float32), np.zeros((N, 2), np.float32), np.zeros((N, 2), np.float32), np.ones(N, np.float32)
    S = {k: leggi(f"assets/sfx/{k}.wav") for k in ("pop", "click", "brillio")}
    def metti(dove, a, t, v=1.): i = int(t*SR); a = a[:max(0, N-i)]; dove[i:i+len(a)] += a*v
    for l in L:
        t = l["t0"]
        if l["tipo"] == "clip": metti(voci, leggi(l["f"])[:int(l["dur"]*SR)], t, .8); muto[int(t*SR):int((t+l["dur"])*SR)] = 0; continue
        metti(sfx, S["pop"], t, .5)
        if "k" in l: metti(voci, leggi(fv(l["k"])), t+.15); continue
        metti(voci, leggi(fv(l["kira_q"])), t+l["tq"]); metti(voci, leggi(fv(l["kira_r"])), t+l["tr"]+.15); metti(sfx, S["brillio"], t+l["tr"], .5)
        for k in range(5): metti(sfx, S["click"], t+l["tb"]+k, .45)
        if l["tipo"] == "voce": metti(voci, leggi(os.path.join(TMP, "scene", f"{l['n']}voce.wav")), t+l["ta"], 1.05); a, b = int(t*SR), int((t+l["tq"])*SR); muto[a:b] = np.minimum(muto[a:b], .12)
    t, cit, usati = 0, [], []
    while t < TOT:                                               # brani diversi, uno dopo l'altro con dissolvenza
        p, c = M.scegli(Q.get("musica_gruppo", "NATALE"), NOME)
        if p in usati and len(usati) < 12: p, c = M.scegli("ALLEGRA", NOME)
        usati.append(p); a = leggi(p)[:SR*150].copy(); r = math.sqrt(float((a**2).mean()))+1e-6; a *= .075/r; f = min(len(a)//2, SR*2); a[:f] *= np.linspace(0, 1, f)[:, None]; a[-f:] *= np.linspace(1, 0, f)[:, None]; metti(mus, a, t); t += len(a)/SR-1.5; cit += [c] if c and c not in cit else []
    k = SR//20; m = np.convolve(muto[::k], np.ones(7)/7, "same"); muto = np.interp(np.arange(N), np.arange(len(m))*k, m).astype(np.float32)
    e = np.sqrt(np.convolve((voci[::k]**2).mean(1), np.ones(9)/9, "same")); du = np.interp(np.arange(N), np.arange(len(e))*k, np.where(e > .012, .5, 1)).astype(np.float32)
    x = voci+sfx+mus*(muto*du)[:, None]; w = os.path.join(TMP, "mix.wav")
    with wave.open(w, "wb") as f: f.setnchannels(2); f.setsampwidth(2); f.setframerate(SR); f.writeframes((np.clip(x[:int(TOT*SR)]*.8, -1, 1)*32767).astype(np.int16).tobytes())
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", w, "-af", "loudnorm=I=-14:TP=-2:LRA=9,alimiter=limit=0.7:level=disabled", "-ar", str(SR), dest], check=True); return usati, cit

def monta(l):
    out = os.path.join(TMP, f"p{l['j']:03d}.mp4"); n = round(l["dur"]*FPS); x264 = ["-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-video_track_timescale", "30000"]
    if l["tipo"] == "clip": subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", l["f"], "-an", "-vf", f"scale={W}:{H},fps={FPS},setsar=1,tpad=stop_mode=clone:stop_duration=1", "-frames:v", str(n), *x264, out], check=True); return out
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", *x264, out], stdin=subprocess.PIPE)
    for i in range(n): p.stdin.write(fotogramma(l, i/FPS, l["t0"]+i/FPS).convert("RGB").tobytes())
    p.stdin.close(); p.wait(); print("ok", l["j"], l["tipo"], flush=True); return out

if __name__ == "__main__":
    L, TOT = linea(); prepara(L)
    if "--foto" in sys.argv:
        R = [x.split(":") for x in sys.argv[sys.argv.index("--foto")+1].split(",")]; g = Image.new("RGB", (3*640, 360*((len(R)+2)//3)))
        for i, (n, t) in enumerate(R):
            l = L[int(n[1:])] if n[0] == "#" else next(x for x in L if x.get("n") == int(n)); t = l["tr"]+float(t[1:]) if t[0] == "r" else l["tb"]+float(t[1:]) if t[0] == "b" else float(t); g.paste(fotogramma(l, t, l["t0"]+t).convert("RGB").resize((640, 360), Image.LANCZOS), (i % 3*640, i//3*360))
        g.save("out/misto-foto.jpg", quality=90); print(f"durata {TOT:.0f}s"); sys.exit()
    usati, cit = audio(L, TOT, os.path.join(TMP, "audio.wav"))
    with Pool(int(os.environ.get("QDI_PROC", 8))) as p: pezzi = p.map(monta, L, chunksize=1)
    el = os.path.join(TMP, "lista.txt"); open(el, "w").write("".join(f"file '{x.replace(os.sep, '/')}'\n" for x in pezzi)); out = sys.argv[2]
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", el, "-i", os.path.join(TMP, "audio.wav"), "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest", out], check=True)
    cap = [(l["t0"], f"Quiz di Natale parte {1+l['n']//10}") for l in L if l.get("n", 0) % 10 == 1]; cap[0] = (0, cap[0][1]); cap.append((next(l["t0"] for l in L if l["tipo"] == "pagella"), "Scopri il tuo punteggio"))
    json.dump(dict(durata=TOT, capitoli=cap, musica=[os.path.basename(x) for x in usati], citazioni_musica=cit), open(os.path.splitext(out)[0]+".json", "w", encoding="utf-8"), ensure_ascii=False, indent=2); print(f"FATTO {out} {TOT:.0f}s", cap)
