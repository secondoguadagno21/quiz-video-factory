"""Copertine 1280x720 per i quiz su un film (tutti e due i canali): foto grande a sinistra, domanda e tre risposte a destra.
Uso: python copertina_film.py quiz/x.json (Panda: python panda.py copertina_film.py quiz/en/x.json)   Nel quiz: "copertine_film": [{"foto", "testo", "risposte": [3], "cx"}] -> out/<quiz>-copertina-A.jpg, B..."""
import json, os, sys
from PIL import Image, ImageDraw, ImageEnhance
import schermate, crea_clip
PANDA = os.environ.get("QDI_BRAND", "").startswith("brand-panda")
if PANDA: import crea_clip_panda as P
else: P = crea_clip
from crea_clip import pillola, ombra, NAVY, B, G
from copertina_panda import metti
d = json.load(open(sys.argv[1], encoding="utf-8")); n = os.path.splitext(os.path.basename(sys.argv[1]))[0]
for l, c in zip("ABCD", d["copertine_film"]):
    im = (P.bicolore("intro", 0) if PANDA else crea_clip.raggi(1920, 1080, 1460, 540, (10, 60, 200), (30, 110, 255), 18, 0)).convert("RGBA"); W, H = 1000, 1080
    f = Image.open(c["foto"]).convert("RGB"); w = int(f.height*W/H); x = min(max(int(f.width*c.get("cx", .5)-w/2), 0), f.width-w)
    f = ImageEnhance.Color(ImageEnhance.Brightness(f.crop((x, 0, x+w, f.height)).resize((W, H), Image.LANCZOS)).enhance(c.get("luce", 1.15))).enhance(1.25)
    im.paste(f, (0, 0)); ImageDraw.Draw(im).rectangle((W, 0, W+14, H), fill=(255, 255, 255))
    if c.get("luci"):      # filo di lucine di Natale lungo il bordo della foto
        from PIL import ImageFilter; import math
        al = Image.new("RGBA", im.size, (0, 0, 0, 0)); lu = Image.new("RGBA", im.size, (0, 0, 0, 0)); zl = ImageDraw.Draw(lu); za = ImageDraw.Draw(al)
        pt = [(x, 44+26*math.sin(x/62)) for x in range(0, W, 6)]; zl.line(pt, fill=(16, 70, 36), width=9)
        pl = [(40+k*115, 44+26*math.sin((40+k*115)/62)) for k in range(9)]
        for k, (x, y) in enumerate(pl):
            t = [(255, 60, 50), (255, 225, 0), (60, 210, 90), (60, 150, 255)][k % 4]; za.ellipse((x-55, y-25, x+55, y+95), fill=t+(170,)); zl.rectangle((x-9, y-4, x+9, y+14), fill=(16, 70, 36)); zl.ellipse((x-21, y+10, x+21, y+68), fill=t); zl.ellipse((x-11, y+20, x-2, y+38), fill=(255, 255, 255))
        al = al.filter(ImageFilter.GaussianBlur(18)); im.paste(al, (0, 0), al); im.paste(lu, (0, 0), lu)
    t = P.testo(c["testo"], "G", w=850); t = t.resize((int(t.width*210/t.height), 210), Image.LANCZOS) if t.height > 210 else t; metti(im, t, 1465, 150)
    for i, o in enumerate(c["risposte"]):
        k = Image.new("RGBA", (800, 200), (0, 0, 0, 0)); z = ImageDraw.Draw(k); z.rounded_rectangle((0, 0, 799, 199), 44, fill=NAVY); z.rounded_rectangle((10, 10, 789, 189), 36, fill=(255, 255, 255)); z.rounded_rectangle((10, 10, 185, 189), 36, fill=G)
        schermate.scrivi(k, "ABC"[i], 97, 100, 130, 140, 120, NAVY); schermate.scrivi(k, o.upper(), 487, 100, 560, 160, 120, NAVY); metti(im, ombra(k), 1465, 410+i*232)
    metti(im, pillola(c.get("pillola", "50 QUESTIONS"), 620, 130, G, NAVY), 360, 985, -2)
    im.convert("RGB").resize((1280, 720), Image.LANCZOS).save(f"out/{n}-copertina-{l}.jpg", quality=93)
