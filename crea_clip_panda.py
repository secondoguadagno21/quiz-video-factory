"""Sigla, iscriviti, finale, transizione e logo di Ultimate Panda Quiz: stessi pezzi di crea_clip.py, col panda e in inglese.
Uso: python panda.py crea_clip_panda.py [logo|intro|cta|outro|transizione ...] [--foto 0.5,1.2 --cartella out]"""
import math, os, sys
from PIL import Image, ImageDraw
import crea_clip as C
from crea_clip import posa, rimbalzo, frena, colpo, lim, lampo, faccia, coriandoli, domande, stellina, pillola, NAVY, V, B, R, G, W, H, FPS
from logo3d import raggi
BR = os.path.join(C.QF, "assets", "brand-panda"); AZ, RO = (0, 150, 240), (235, 30, 36)
TR = {"TI STA PIACENDO?": "ENJOYING THE QUIZ?", "LASCIA UN LIKE": "LEAVE A LIKE", "ISCRITTO!": "SUBSCRIBED!", "ISCRIVITI": "SUBSCRIBE", "COSÌ NON PERDI": "DON'T MISS",
      "IL PROSSIMO QUIZ!": "THE NEXT QUIZ!", "SCEGLI LA TUA PROSSIMA SFIDA!": "PICK YOUR NEXT CHALLENGE!", "GRAZIE PER": "THANKS FOR", "AVER GIOCATO!": "PLAYING!",
      "QUANTE NE HAI": "HOW MANY DID", "INDOVINATE?": "YOU GET?", "SCRIVILO NEI COMMENTI!": "TELL US IN THE COMMENTS!", "ORA SI FA": "NOW IT GETS", "DURA!": "HARD!"}
_t, _p = C.testo, C.pillola
C.testo = lambda t, *a, **k: _t(TR.get(t, t), *a, **k)
C.pillola = lambda t, *a, **k: _p(TR.get(t, t), *a, **k)
testo = C.testo
def bicolore(nome, t):
    """Sfondo del canale: meta' azzurra e meta' rossa, coi raggi che girano."""
    f = [C.Image.Image.rotate(x, -t*7, resample=Image.BICUBIC).crop((1150-W//2, 1150-H//2, 1150+W//2, 1150+H//2)) for x in _bi()]
    f[0].paste(f[1].crop((W//2, 0, W, H)), (W//2, 0)); ImageDraw.Draw(f[0]).rectangle((W//2-4, 0, W//2+4, H), fill=B); return f[0].convert("RGBA")
_c = []
def _bi():
    if not _c: _c.extend([raggi(2300, 2300, 1150, 1150, (0, 120, 225), (20, 160, 255), 16, .5).convert("RGB"), raggi(2300, 2300, 1150, 1150, (205, 16, 26), (245, 44, 48), 16, 0).convert("RGB")])
    return _c
C.base = bicolore

def intro(t):
    im = bicolore("intro", t)
    domande(im, t, [(90, 130, 160), (1820, 120, 150), (1835, 900, 130)])
    coriandoli(im, t, .62, 520, 520); coriandoli(im, t, 1.5, 1330, 420, 80, 9, .8)
    c = frena(t, .12, .48); posa(im, faccia("risata", 880), 445, -600+(500+780)*c+(10*math.sin(t*7) if t > 1 else 0), 1, (1-c)*40+(3*math.sin(t*7) if t > 1 else 0))
    posa(im, testo("ULTIMATE", "B", w=820), 1360, 215, rimbalzo(t, .62))
    x = [testo(l, "G", h=350, size=420) for l in "PANDA"]; X = 1360-(sum(g.width for g in x)-70*4)*.72/2
    for i, g in enumerate(x):
        l = (g.width-70)*.72; posa(im, g, X+l/2+25, 460-14*abs(math.sin((t-1.9)*6-i*.5))*(1.9 < t < 3.4), rimbalzo(t, .85+i*.1)*.72); X += l
    posa(im, testo("QUIZ", "B", w=560), 1360, 715, rimbalzo(t, 1.38)*colpo(t, 2.5))
    posa(im, pillola("CAN YOU BEAT THE PANDA?", 900, 112, B, NAVY), 1360, 925, rimbalzo(t, 1.9)*colpo(t, 2.8, .35, .06))
    for i, (a, b, r) in enumerate(((1790, 330, 34), (950, 330, 26), (900, 800, 30))):
        r = int(r*abs(math.sin(t*3+i*1.3)))
        if t > 1.5 and r > 5: stellina(im, a, b, r)
    return lampo(im, max(1-t/.2, lim((t-3.9)/.3), .55*(1-abs(t-.62)/.09)))
cta, outro, transizione = C.cta, C.outro, C.transizione
def quadro(a): return globals()[a[0]](a[1]/FPS).convert("RGB").tobytes()
C.quadro = quadro
def logo():
    f = Image.open(os.path.join(BR, "testa", "mascotte-3d-risata.png")).convert("RGBA"); f = f.resize((560, round(560*f.height/f.width)), Image.LANCZOS)
    im = Image.new("RGBA", (800, 1100), (0, 0, 0, 0)); im.alpha_composite(f, (120, 10))
    u, p, q = testo("ULTIMATE", "B", w=600), testo("PANDA", "G", w=600), testo("QUIZ", "B", w=430); g = u.height-38   # il nome del canale e' sempre intero
    im.alpha_composite(p, (100, 430+g)); im.alpha_composite(q, (185, 430+g+p.height-45)); im.alpha_composite(u, (100, 430)); im.crop(im.getbbox()).save(os.path.join(BR, "logo.png"))

if __name__ == "__main__":
    a = sys.argv[1:]; op = lambda k, v: a[a.index(k)+1] if k in a else v
    cart, foto = op("--cartella", BR), op("--foto", None); FILE = {"logo": None, "intro": "intro.mp4", "cta": "cta-subscribe.mp4", "outro": "outro.mp4", "transizione": "transizione.mp4"}
    for n in [x for x in a if x in FILE] or list(FILE):
        if n == "logo": logo()
        elif foto:
            for t in foto.split(","): globals()[n](float(t)).convert("RGB").save(os.path.join(cart, f"{n}-{t}.png"))
        else: C.monta(n, os.path.join(cart, FILE[n]))
