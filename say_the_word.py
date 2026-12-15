"""Gioco "Say the Word on Beat" di Ultimate Panda Quiz: musica creata qui, immagini libere, il panda che balla a tempo.
Uso: python panda.py say_the_word.py quiz/en/say-the-word-prova.json uscita.mp4 [--voce cartella] [--foto 5,12.5]
Ogni livello ha 4 parole e 5 giri: prima da sole, poi mescolate; nell'ultimo le 4 parole in fila formano una FRASE BUFFA (logica voluta
da David il 15/12/2026), che subito dopo viene svelata. Ogni giro: 8 battute per ascoltare, 8 per ripetere."""
import json, math, os, subprocess, sys
from functools import lru_cache
from multiprocessing import Pool
import numpy as np
from PIL import Image, ImageDraw
import crea_clip as C
from crea_clip import posa, rimbalzo, colpo, lim, lampo, faccia, pillola, coriandoli, stellina, ombra, testo, NAVY, G, B, W, H, FPS
from logo3d import raggi, scala
SR = 44100
a_ = sys.argv[1:]; op = lambda k, v=None: a_[a_.index(k)+1] if k in a_ else v
Q = json.load(open(a_[0] if a_ else "quiz/en/say-the-word-prova.json", encoding="utf-8"))
VOCE = op("--voce", os.path.join(C.QF, "assets", "brand-panda", "voce-parole"))
EMO = os.path.join(C.QF, "assets", "brand", "emoji3d")

CLIP = {}
def spezzone(nome):                                              # clip del marchio (iscriviti, finale) dentro il gioco
    f = os.path.join(C.QF, "assets", "brand-panda", nome); CLIP[nome] = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f], capture_output=True, text=True).stdout); return CLIP[nome]
def giri(p, k=0):                                                     # A B C D sono le 4 parole, nell'ordine della frase
    return [[p["ABCD".index(x)] for x in g] for g in ("AAAABBBB", "CCCCDDDD", ("AABBCCDD", "ABABCDCD", "ACACBDBD")[k % 3], ("BADCBDAC", "DCBADACB", "CADBBCAD", "DBCABDCA")[k % 4], "ABCDABCD")]
# ---- tempi: lista di (tipo, inizio, durata di una battuta, dati) ----
def scaletta():
    S, t = [], 0.
    b = 60/Q["livelli"][0]["bpm"]; S.append(("titolo", t, b, None)); t += 8*b
    for k, l in enumerate(Q["livelli"]):
        b = 60/l["bpm"]; S.append(("livello", t, b, (k, l))); t += 4*b
        for j, g in enumerate(giri(l["parole"], k)):
            S.append(("giro", t, b, (k, l, g, j))); t += 16*b
        S.append(("svela", t, b, (k, l))); t += 12*b
        if Q.get("clip_dopo") == k+1: x = spezzone("cta-subscribe.mp4"); S.append(("clip", t, x, "cta-subscribe.mp4")); t += x
    S.append(("fine", t, b, None)); t += 9*b
    if Q.get("outro"): x = spezzone("outro.mp4"); S.append(("clip", t, x, "outro.mp4")); t += x
    return S, t
S, DUR = scaletta()

# ---- musica: tutta sintetizzata, nessun campione di altri ----
def nota(m): return 440*2**((m-69)/12)
def musica(out):
    n = int((DUR+1)*SR); mus, bat, voc = (np.zeros(n) for _ in range(3)); rnd = np.random.default_rng(7)
    def metti(dove, t, x, v=1.):
        i = int(t*SR); x = x[:max(0, n-i)]; dove[i:i+len(x)] += x*v
    T = lambda d: np.arange(int(d*SR))/SR
    k = T(.28); cassa = np.sin(2*np.pi*(48*k+28*(1-np.exp(-k*32))))*np.exp(-k*13)
    r = rnd.standard_normal(int(.2*SR)); k = T(.2); mani = np.diff(r, prepend=0)*np.exp(-k*24)*.55
    k = T(.05); piatto = np.diff(rnd.standard_normal(len(k)), prepend=0)*np.exp(-k*90)*.35
    def legno(m, d=.3):                                         # marimba: la nota "guida" delle parole
        k = T(d); f = nota(m); return (np.sin(2*np.pi*f*k)+.35*np.sin(2*np.pi*4*f*k)*np.exp(-k*30))*np.exp(-k*11)
    def basso(m, d):
        k = T(d); f = nota(m); return np.tanh(2.2*np.sin(2*np.pi*f*k)+.5*np.sin(4*np.pi*f*k))*np.minimum(1, (d-k)*40)*np.exp(-k*2.5)
    def plin(m, d=.22):
        k = T(d); f = nota(m); return sum(np.sin(2*np.pi*f*h*k)/h**1.6 for h in (1, 2, 3, 5))*np.exp(-k*16)
    def trombetta(m, d=.2):
        k = T(d); f = nota(m); return np.tanh(3*np.sin(2*np.pi*f*k+.6*np.sin(2*np.pi*6*k)))*np.minimum(1, k*200)*np.exp(-k*9)*.7
    def campana(m, d=.4):
        k = T(d); f = nota(m); return np.sin(2*np.pi*f*k+2.2*np.exp(-k*9)*np.sin(2*np.pi*3.5*f*k))*np.exp(-k*9)
    def gioco(m, d=.16):                                        # suono da videogioco
        k = T(d); return np.sign(np.sin(2*np.pi*nota(m)*k))*np.exp(-k*14)*.5
    DO, LAm, FA, SOL, MIm, REm = (60, 64, 67), (57, 60, 64), (65, 69, 72), (67, 71, 74), (64, 67, 71), (62, 65, 69)
    GIRI = [(DO, LAm, FA, SOL), (DO, FA, DO, SOL), (LAm, FA, DO, SOL), (REm, SOL, DO, LAm), (DO, MIm, FA, SOL)]
    MELS = [(0, 2, 1, 2, 0, 1, 2, 1), (0, 0, 2, 1, 0, 0, 1, 2), (2, 1, 0, 1, 2, 2, 1, 0), (0, 1, 2, 2, 1, 0, 2, 0)]; VOCI = [plin, trombetta, campana, gioco]; TONI = [0, 2, 4, -3, 0, 3, 5, -1, 2, 4]
    for tipo, t0, b, d in S:
        if tipo == "clip":
            x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", os.path.join(C.QF, "assets", "brand-panda", d), "-f", "s16le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True).stdout, np.int16)/32768; metti(mus, t0, x, 1.1); continue
        liv = 0 if tipo == "titolo" else d[0] if d else len(Q["livelli"])-1; tono = TONI[liv % 10]; ACC = GIRI[liv % 5]; MEL = MELS[liv % 4]; canta = VOCI[liv % 4]; nb = {"titolo": 8, "livello": 4, "giro": 16, "svela": 12, "fine": 8}[tipo]
        for i in range(nb):
            t = t0+i*b; acc = ACC[(i//4) % 4]
            if tipo == "livello":                               # stacco: solo rullata che sale
                for z in range(2 if i < 2 else 4): metti(bat, t+z*b/(2 if i < 2 else 4), mani, .35+.15*i)
                metti(mus, t, plin(72+tono+i*2, .3), .25); continue
            if tipo == "svela" and i < 4:                       # silenzio e quattro note: cresce l'attesa, poi la frase
                metti(mus, t, plin((60, 64, 67, 72)[i]+tono, .5), .4); metti(bat, t, cassa, .5); continue
            metti(bat, t, cassa, .95)
            if i % 2: metti(bat, t, mani, .75)
            metti(bat, t+b/2, piatto, .8); metti(bat, t+b/4, piatto, .3); metti(bat, t+3*b/4, piatto, .3)
            metti(mus, t, basso(acc[0]-24+tono, b*.45), .42); metti(mus, t+b/2, basso(acc[0]-12+tono, b*.4), .28)
            for z in (0, 1): metti(mus, t+z*b/2+(b/4 if z else 0), canta(acc[MEL[(i*2+z) % 8]]+12+tono), .16 if canta is not trombetta else .10)
            if liv % 3 == 1: metti(bat, t+3*b/4, cassa, .5)
            if liv % 3 == 2 and i % 4 == 3: metti(bat, t+b/2, mani, .5); metti(bat, t+3*b/4, mani, .4)
            if tipo == "giro": metti(mus, t, legno((72, 76, 79, 84)[i % 4]+tono), .34 if i >= 8 else .2)
        if tipo == "fine":
            for m in (48, 60, 64, 67, 72): metti(mus, t0+8*b, plin(m+tono, 1.2), .25)
    def parla(nome, t, v=1.):
        f = os.path.join(VOCE, nome+".wav")
        if os.path.exists(f):
            x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-f", "s16le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True).stdout, np.int16)/32768
            y = np.abs(x); att = np.argmax(y > y.max()*.15)/SR if nome in Q["parole"] else 0      # la parola cade sul colpo, non il respiro prima
            metti(voc, max(0, t-att), x/max(.05, y.max()), v)
    for tipo, t0, b, d in S:
        if tipo == "titolo": parla("titolo", t0+.25)
        if tipo == "livello": parla(f"livello{d[0]+1}", t0+.1)
        if tipo == "svela": parla(d[1]["voce_frase"], t0+4*b)
        if tipo == "fine": parla("fine", t0+.2)
        if tipo == "giro":
            for i, w in enumerate(d[2]): parla(w, t0+i*b)
    env = np.convolve(np.abs(voc), np.ones(2000)/2000, "same"); giu = 1-.45*np.clip(env*6, 0, 1)      # la musica si abbassa sotto la voce
    x = np.tanh((mus*giu*.8+bat*giu*.6+voc*.85)*.9); x = x[:int(DUR*SR)]; f = int(.5*SR); x[-f:] *= np.linspace(1, 0, f)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f64le", "-ar", str(SR), "-ac", "1", "-i", "-", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ac", "2", "-ar", "44100", out], input=x.tobytes(), check=True)

# ---- immagini ----
def em(cod): m = Image.open(f"{EMO}/{cod}.png").convert("RGBA"); return m.crop(m.getbbox())
@lru_cache(None)
def figura(w, lato):
    p = Q["parole"][w]
    if "cifra" in p: return scala(testo(p["cifra"], p["col"], h=lato), h=lato)
    if "emoji" in p: g = em(p["emoji"])
    else:                                                       # creatura inventata: corpo (cibo) + testa (animale)
        g = Image.new("RGBA", (900, 900), (0, 0, 0, 0)); c = scala(em(p["corpo"]), w=p.get("wc", 560)).rotate(p.get("gira", 0), expand=True, resample=Image.BICUBIC); t = scala(em(p["testa"]), w=p.get("wt", 360))
        d = ImageDraw.Draw(g); base = 450+c.height//2
        for s in (-1, 1):                                       # gambette e scarpe
            x = 450+s*95; d.line((x, base-90, x+s*14, base+70), fill=NAVY, width=26); d.ellipse((x-(62 if s < 0 else 22), base+48, x+(22 if s < 0 else 62), base+100), fill=(255, 60, 60))
        g.alpha_composite(c, (450-c.width//2, 450-c.height//2)); tx, ty = p.get("pos", (450, 330)); g.alpha_composite(t, (tx-t.width//2, ty-t.height//2)); g = g.crop(g.getbbox())
    z = min(lato/g.width, lato/g.height); return g.resize((round(g.width*z), round(g.height*z)), Image.LANCZOS)
CW, CH = 316, 372
@lru_cache(None)
def casella(w, stato, muta=False):
    k = 2; g = Image.new("RGBA", (CW*k, CH*k), (0, 0, 0, 0)); d = ImageDraw.Draw(g); col = {"si": (255, 236, 0), "no": NAVY}[stato]
    d.rounded_rectangle((0, 0, CW*k-1, CH*k-1), 70, fill=NAVY); d.rounded_rectangle((10, 10, CW*k-11, CH*k-11), 62, fill=col if stato == "si" else (255, 255, 255))
    d.rounded_rectangle((26, 26, CW*k-27, CH*k-27), 48, fill=(255, 255, 255)); g = g.resize((CW, CH), Image.LANCZOS)
    if w == "?":                                                # carta coperta
        ImageDraw.Draw(g).rounded_rectangle((13, 13, CW-14, CH-14), 24, fill=(30, 60, 150)); t = testo("?", "G", h=270); g.alpha_composite(t, ((CW-t.width)//2, (CH-t.height)//2)); return ombra(g, 12, 12)
    if muta: f = figura(w, 290); g.alpha_composite(f, ((CW-f.width)//2, (CH-f.height)//2)); return ombra(g, 12, 12)
    f = figura(w, 236); g.alpha_composite(f, ((CW-f.width)//2, 24+(236-f.height)//2))
    t = testo(w.upper(), "B", h=96); t = scala(t, w=CW-24) if t.width > CW-24 else t; g.alpha_composite(t, ((CW-t.width)//2, 312-t.height//2)); return ombra(g, 12, 12)
COL = [((0, 120, 225), (20, 160, 255)), ((120, 40, 200), (160, 80, 245)), ((205, 16, 26), (245, 44, 48))]
COL += [((0, 120, 110), (0, 160, 145)), ((205, 60, 0), (240, 100, 20)), ((190, 20, 110), (230, 55, 150)), ((60, 60, 190), (95, 95, 235))]
if len(Q["livelli"]) > 3: COL = [COL[i] for i in (0, 1, 4, 3, 5, 6, 2)]
def fotoclip(nome, i):
    c = os.path.join(CLIPDIR, nome); f = sorted(os.listdir(c)); return Image.open(os.path.join(c, f[min(i, len(f)-1)])).convert("RGBA")
CLIPDIR = os.path.join(C.QF, ".tmp", "stw")
@lru_cache(None)
def raggiera(k): return raggi(2300, 2300, 1150, 1150, *COL[k % len(COL)], 16, .6).convert("RGB")
def fondo(k, t, p):                                             # gira e "respira" a ogni battuta
    z = 1+.035*(1-p)**2; w, h = W/z, H/z; f = raggiera(k).rotate(-t*9, resample=Image.BICUBIC)
    return f.crop((int(1150-w/2), int(1150-h/2), int(1150+w/2), int(1150+h/2))).resize((W, H), Image.BILINEAR).convert("RGBA")
def panda(im, x, y, h, n, p, pose):
    """Balla: si schiaccia sul colpo, salta fra un colpo e l'altro, pende a destra e a sinistra."""
    m = faccia(pose[(n//2) % len(pose)], h); s = .10*(1-p)**3; salto = math.sin(p*math.pi)*h*.055; lato = 1 if n % 2 else -1; q = math.sin(p*math.pi/2)
    if (n//4) % 2: m = m.transpose(Image.FLIP_LEFT_RIGHT)
    m = m.resize((int(m.width*(1+s)), int(m.height*(1-s))), Image.BICUBIC); posa(im, m, x+lato*(2*q-1)*26, y-salto+h*s*.5, 1, lato*(2*q-1)*7)
def fumetto(im, t, x, y, z): posa(im, pillola(t, 430, 100, B, NAVY), x, y, z)

def scena(T):
    i = max(j for j, s in enumerate(S) if s[1] <= T+1e-6); tipo, t0, b, d = S[i]; t = T-t0; n = int(t/b+1e-6); p = t/b-n; batte = 1+.07*(1-p)**3
    if tipo == "clip": return fotoclip(d, int(t*30)).copy()
    if tipo == "titolo":
        im = fondo(0, T, p); panda(im, 420, 640, 900, n, p, ["risata", "stupita"])
        posa(im, testo("SAY THE", "B", w=720), 1300, 190, rimbalzo(t, .1)*batte); posa(im, testo("WORD", "G", w=900), 1300, 445, rimbalzo(t, b)*batte)
        posa(im, testo("ON BEAT!", "R", w=820), 1300, 720, rimbalzo(t, 2*b)*batte); posa(im, pillola(Q.get("sottotitolo", "3 LEVELS  •  FASTER AND FASTER"), 900, 112, B, NAVY), 1300, 935, rimbalzo(t, 3*b))
        return lampo(im, 1-t/.2)
    if tipo == "livello":
        k, l = d; im = fondo(k, T, p); posa(im, testo(f"LEVEL {k+1}", "B", w=820), 960, 300, rimbalzo(t, 0)); posa(im, testo(l["nome"], "G", w=min(1560, 260*len(l["nome"]))), 960, 590, rimbalzo(t, b*.5)*batte)
        tot = len(Q["livelli"]); passo = min(200, 1500/tot)
        for s in range(tot): posa(im, _stella(s <= k), 960+(s-(tot-1)/2)*passo, 890, rimbalzo(t, b+s*.12*3/tot)*min(1, passo/165))
        return lampo(im, 1-t/.18)
    if tipo == "fine":
        im = fondo(2, T, p); coriandoli(im, t, .1, 1300, 400, 120); panda(im, 420, 640, 900, n, p if n < 8 else 1, ["risata", "pollice-su", "occhiali"])
        posa(im, testo("DID YOU", "B", w=700), 1300, 250, rimbalzo(t, .05)*batte); posa(im, testo("SURVIVE?", "G", w=980), 1300, 500, rimbalzo(t, b)*batte)
        posa(im, pillola("COMMENT YOUR LEVEL!", 820, 125, B, NAVY), 1300, 760, rimbalzo(t, 2*b)); return lampo(im, 1-t/.18)
    if tipo == "svela":
        k, l = d; im = fondo(k, T, p if n >= 4 else 1); su = n >= 4; u = t-4*b
        if su: coriandoli(im, t, 4*b, 960, 420, 150, 5+k)
        for c, w in enumerate(l["parole"]):
            q = n-4-c if su else 9; posa(im, casella(w, "si" if su else "no"), 420+c*360, 285-(34*math.sin(p*math.pi) if su and n % 4 == c else 0), rimbalzo(t, c*b, .3)*(1.04 if su else 1), (2 if c % 2 else -2) if su else 0)
        if not su: posa(im, testo("IT MEANS...", "B", w=980), 960, 780, rimbalzo(t, b*.3))
        else:
            c = 0                                               # la frase vera, in inglese corretto: gialle le parole del gioco, bianche quelle aggiunte
            for riga, r in enumerate(l["frase"]):
                L = [testo(x.upper(), "B" if x.islower() else "G", h=270, size=340) for x in r.split()]; largo = sum(x.width for x in L)-20*(len(L)-1); z = min(1, 1240/largo); X = 1245-largo*z/2
                for x in L: posa(im, x, X+x.width*z/2, 640+riga*255, z*rimbalzo(u, c*.14)*batte); X += (x.width-20)*z; c += 1
            panda(im, 300, 835, 540, n, p, ["risata", "stupita"])
        return lampo(im, 1-u/.2 if su else 0)
    k, l, g, j = d; ripeti = n >= 8; m = n % 8; muta = ripeti and j == 3 and l.get("senza_parole"); copri = ripeti and j == 4 and l.get("memoria"); im = fondo(k, T, p)
    pose = ["pensierosa", "stupita"] if not ripeti else (["risata", "occhiali"], ["stupita", "risata"], ["stupita", "dispiaciuta"])[k % 3]
    panda(im, 262, 790, 490, n, p, pose)
    posa(im, pillola(f"LEVEL {k+1}  •  {l['nome']}", 470, 92, G, NAVY), 262, 72); posa(im, pillola(f"ROUND {j+1}/5", 250, 76, B, NAVY), 262, 178)
    posa(im, testo("NO WORDS!" if muta else "FROM MEMORY!" if copri else "YOUR TURN!" if ripeti else "LISTEN!", "G" if ripeti else "B", h=170), 1225, 92, (rimbalzo(t, 8*b if ripeti else 0, .25))*(batte if ripeti else 1))
    bt = l.get("battute", [])
    if ripeti and bt: fumetto(im, bt[j % len(bt)], 262, 300, rimbalzo(t, 9*b, .3))
    tocca = None
    for c, w in enumerate(g):
        x, y = 706+(c % 4)*340, 390+(c//4)*425
        if not ripeti:
            z = rimbalzo(t, c*b-.04, min(.3, b*.7))
            if z > 0: posa(im, casella(w, "si" if c == m else "no"), x, y, z*(1+.06*(1-p)**2 if c == m else 1))
        elif c == m: tocca = (w, x, y)
        else: posa(im, casella("?" if copri and c > m else w, "no", bool(muta)), x, y)      # a memoria: si scopre dopo averla detta
    if tocca: posa(im, casella("?" if copri and p < .45 else tocca[0], "si", bool(muta)), tocca[1], tocca[2], 1+.13*(1-p)**1.5, (3 if m % 2 else -3)*(1-p))
    return im
@lru_cache(None)
def _stella(piena):
    g = Image.new("RGBA", (340, 340), (0, 0, 0, 0)); P = lambda r: [(170+(r if i % 2 == 0 else r*.48)*math.sin(i*math.pi/5), 175-(r if i % 2 == 0 else r*.48)*math.cos(i*math.pi/5)) for i in range(10)]
    d = ImageDraw.Draw(g); d.polygon(P(165), fill=NAVY); d.polygon(P(128), fill=G if piena else (120, 130, 160)); return g.resize((170, 170), Image.LANCZOS)
def quadro(i): return scena(i/FPS).convert("RGB").tobytes()

def capitoli():
    o = []                                                       # il primo capitolo parte da 0:00, sigla compresa
    for tipo, t0, b, d in S:
        if tipo == "livello" and not d[0]: t0 = 0
        if tipo == "livello": o.append(f"{int(t0)//60:02d}:{int(t0)%60:02d} Level {d[0]+1} - {d[1]['nome'].title()}")
    return o
if __name__ == "__main__":
    out, foto = a_[1], op("--foto")
    print("durata", round(DUR, 1), [(s[0], round(s[1], 1)) for s in S])
    if foto:
        for t in foto.split(","): scena(float(t)).convert("RGB").resize((960, 540)).save(f"{out}-{t}.png")
        sys.exit()
    for nome in CLIP:
        c = os.path.join(CLIPDIR, nome); os.makedirs(c, exist_ok=True); subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(C.QF, "assets", "brand-panda", nome), "-vf", "fps=30", "-q:v", "2", os.path.join(c, "%04d.jpg")], check=True)
    wav = out+".wav"; musica(wav)
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", wav, "-c:v", "libx264", "-crf", "20", "-preset", "medium",
                          "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    with Pool(8) as pool:
        for b in pool.imap(quadro, range(round(DUR*FPS)), chunksize=4): p.stdin.write(b)
    p.stdin.close(); assert p.wait() == 0; print("fatto", out)
