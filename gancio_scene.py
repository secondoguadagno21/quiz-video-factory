"""Gancio con scene vere (regola 3 di REGOLE-COMUNI-QUIZ.md): una scena nuova ogni 1,5-2 secondi, foto che si avvicina e scritta che rimbalza.
Nel quiz: "gancio_scene": [{"foto", "testo", "cx", "peso", "opzioni": [..] facoltative}]. Testo con "|" = righe una sotto l'altra a destra del volto. Lo usa build.py; senza il campo resta il cartello di sempre."""
import os, glob
from PIL import Image, ImageDraw, ImageEnhance
import schermate
from crea_clip import ombra, NAVY, G
def scritta(t, c, w, h):
    if os.environ.get("QDI_BRAND", "").startswith("brand-panda"): from crea_clip_panda import testo
    else: from crea_clip import testo
    g = testo(t, c, w=w); return g.resize((max(1, int(g.width*h/g.height)), h), Image.LANCZOS) if g.height > h else g
def card(l, o):
    k = Image.new("RGBA", (760, 170), (0, 0, 0, 0)); z = ImageDraw.Draw(k); z.rounded_rectangle((0, 0, 759, 169), 40, fill=NAVY); z.rounded_rectangle((9, 9, 750, 160), 32, fill=(255, 255, 255)); z.rounded_rectangle((9, 9, 160, 160), 32, fill=G)
    schermate.scrivi(k, l, 85, 85, 110, 120, 100, NAVY); schermate.scrivi(k, o.upper(), 455, 85, 540, 130, 100, NAVY); return ombra(k)
def crea(scene, dur, fps, cartella, W=1920, H=1080):
    """Fotogrammi ganc_0001.jpg... lunghi quanto la voce; restituisce il modello del nome."""
    for x in glob.glob(os.path.join(cartella, "ganc_*.jpg")): os.remove(x)
    tot = sum(s.get("peso", 1) for s in scene); n = 0; fine = 0.0; N = int(dur*fps)+1
    for j, s in enumerate(scene):
        fine += dur*s.get("peso", 1)/tot; primo = n; f = Image.open(s["foto"]).convert("RGB")
        h = int(f.width*H/W); y = int((f.height-h)*s.get("cy", .3)); f = f.crop((0, y, f.width, y+h)).resize((int(W*1.12), int(H*1.12)), Image.LANCZOS)
        f = ImageEnhance.Color(ImageEnhance.Brightness(f).enhance(s.get("luce", 1.15))).enhance(1.2)
        velo = Image.new("L", (1, H)); velo.putdata([int(165*max(0, (y-H*.5)/(H*.5))) for y in range(H)]); velo = velo.resize((W, H))
        ts = [(scritta(x, c, 760, 250), 1480, 230+i*280) for i, (x, c) in enumerate(zip(s["testo"].split("|"), "BBG"))] if "|" in s["testo"] else [(scritta(s["testo"], s.get("colore", "G"), 1780, 290), W/2, 900)]; ks = [card(l, o) for l, o in zip("ABCD", s.get("opzioni", []))]
        while n < N and (n/fps < fine or j == len(scene)-1):
            q = (n-primo)/fps; z = .12*min(1, q/2.4); w, h = int(W*(1.12-z)), int(H*(1.12-z)); x0, y0 = (f.width-w)//2, (f.height-h)//2
            im = f.crop((x0, y0, x0+w, y0+h)).resize((W, H), Image.BILINEAR); im.paste((8, 14, 40), (0, 0), velo)
            def posa(g, cx, cy, via):
                p = min(1, max(0, (q-via)/.28)); k = p*(1+.35*(1-p)*p*4*.5)
                if p > .05: g = g.resize((max(1, int(g.width*k)), max(1, int(g.height*k))), Image.BILINEAR); im.paste(g, (int(cx-g.width/2), int(cy-g.height/2)), g)
            for i, c in enumerate(ks): posa(c, 1470, 190+i*195, .15+i*.12)
            for i, (g, x, y) in enumerate(ts): posa(g, x, y, .03+i*.12)
            if j and q < .1: im = Image.blend(im, Image.new("RGB", (W, H), (255, 255, 255)), .6*(1-q/.1))
            n += 1; im.save(os.path.join(cartella, f"ganc_{n:04d}.jpg"), quality=92)
    return "ganc_%04d.jpg"
