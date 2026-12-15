"""Schermate speciali dei quiz lunghi (16:9): pagella finale coi nomignoli e domanda bonus.
Restituiscono livelli (immagine, x, y) che build.py fa entrare con un rimbalzo."""
import os
from PIL import Image, ImageDraw, ImageFont
from crea_clip import testo, faccia, emoji, pillola, ombra, NAVY, V, B, R, G, FONT
import grafica
ROOT = os.path.dirname(os.path.abspath(__file__)); BLU = (24, 70, 180)

def riduci(g, w, h):
    k = min(w/g.width, h/g.height); return g.resize((max(1, round(g.width*k)), max(1, round(g.height*k))), Image.LANCZOS)
def al_centro(im, g, cx, cy): im.alpha_composite(g, (max(0, int(cx-g.width/2)), max(0, int(cy-g.height/2))))
def scrivi(im, t, cx, cy, w, h, corpo, col, bordo=0):
    righe, c = grafica.riquadro(t, "assets/fonts/QuizTondo-Regular.ttf", corpo, w, h, 1.05); d = ImageDraw.Draw(im); f = ImageFont.truetype(FONT, c)
    for k, r in enumerate(righe):
        d.text((cx, cy+(k-(len(righe)-1)/2)*c*1.05), r, font=f, fill=col, anchor="mm", stroke_width=bordo, stroke_fill=NAVY)
def riquadro(w, h, col, banda):
    """Scheda blu col bordo colorato e la fascia in alto."""
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w-1, h-1), 44, fill=NAVY); d.rounded_rectangle((7, 7, w-8, h-8), 38, fill=col)
    d.rounded_rectangle((19, banda, w-20, h-20), 26, fill=NAVY); d.rounded_rectangle((25, banda+6, w-26, h-26), 21, fill=BLU)
    return im

def pagella(voti, W=1920, H=1080):
    """voti = [(da, a, nomignolo)] x3, dal peggiore al migliore."""
    out = [(testo("SCOPRI IL TUO PUNTEGGIO!", "G", w=1500), W//2, 100)]
    for i, ((da, a, nome), col, ct, f) in enumerate(zip(voti, (R, G, V), (B, NAVY, B), ("dispiaciuta", "pollice-su", "occhiali"))):
        im = riquadro(596, 720, col, 140); b = 5 if ct == B else 0
        scrivi(im, f"DA {da} A {a}", 298, 78, 520, 110, 92, ct, b); scrivi(im, nome, 298, 245, 520, 170, 78, B, 5)
        al_centro(im, riduci(faccia(f, 380), 440, 400), 298, 515); out.append((ombra(im, 10, 8), 324+i*636, 555))
    return out+[(pillola("SCRIVI IL TUO PUNTEGGIO NEI COMMENTI!", 1300, 104, B, NAVY), W//2, 995)]

def figura(b, lato, w, h):
    """Foto vera che riempie la scheda, oppure emoji 3D; None se non c'e' nessuna delle due."""
    img, e = b.get("img_"+lato), b.get("emoji_"+lato)
    if img and os.path.exists(os.path.join(ROOT, img)):
        g = Image.open(os.path.join(ROOT, img)).convert("RGBA"); k = max(w/g.width, h/g.height)
        g = g.resize((round(g.width*k)+1, round(g.height*k)+1), Image.LANCZOS); x, y = (g.width-w)//2, int((g.height-h)*.18)   # i volti stanno in alto
        g = g.crop((x, y, x+w, y+h)); m = Image.new("L", (w, h), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w-1, h-1), 24, fill=255); g.putalpha(m)
        ImageDraw.Draw(g).rounded_rectangle((0, 0, w-1, h-1), 24, outline=B, width=8); return g
    if e and os.path.exists(os.path.join(ROOT, "assets/brand/emoji3d", e+".png")): return emoji(e, 400)

TINTE = {"mi_piace": ((36, 120, 245), B), "commenta": (G, NAVY), "iscriviti": (R, B), "condividi": (V, B)}
def bonus(b, W=1920, H=1080):
    """b completato da voce.bonus(): due scelte, sotto ognuna la sua azione. Titolo, domanda, scheda, azione, scheda, azione, VS, cuori."""
    from voce import AZIONI
    dom = b["domanda"].upper()
    out = [(testo("DOMANDA BONUS", "G", w=1050), W//2, 88), (testo(dom, "B", w=min(1500, 62*len(dom))), W//2, 210)]; cuori = []
    for lato, cx in (("a", 490), ("b", 1430)):
        az = b["azione_"+lato]; scr, ic, _ = AZIONI[az]; col, ct = TINTE[az]
        im = riquadro(820, 620, NAVY, 112); g = figura(b, lato, 776, 480); scrivi(im, b[lato].upper(), 410, 66, 740, 100, 92, B)
        if g: al_centro(im, g, 410, 358)
        else: scrivi(im, b[lato].upper(), 410, 350, 590, 380, 180, B, 9)
        out.append((ombra(im, 10, 8), cx, 605))
        p = pillola(scr.format(x=b[lato]).upper(), 780, 140, col, ct, 90 if ic else 0).copy()
        if ic: al_centro(p, emoji(ic, 112), 130, 90)
        out.append((p, cx, 955))
        if az == "mi_piace": cuori = [(emoji("1f496", h), cx+(dx if lato == "b" else -dx), y) for h, dx, y in ((110, 372, 800), (74, 300, 690), (90, 385, 560))]
    return out+[(testo("VS", "G", h=230, size=300), W//2, 605)]+cuori
