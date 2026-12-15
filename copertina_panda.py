"""Copertine 1280x720 di Ultimate Panda Quiz. Uso: python panda.py copertina_panda.py quiz/en/x.json
Nel quiz, "copertina": {"numero": "50", "riga": "QUESTIONS", "sfida": "BEAT THE PANDA!", "domanda": 49}"""
import json, os, sys
from PIL import Image, ImageDraw
import crea_clip_panda as P, grafica, schermate
from crea_clip import faccia, pillola, ombra, NAVY, B, R, G
def metti(im, g, cx, cy, ang=0):
    if ang: g = g.rotate(ang, expand=True, resample=Image.BICUBIC)
    im.paste(g, (int(cx-g.width/2), int(cy-g.height/2)), g)
def a(c):
    im = P.bicolore("intro", 0); metti(im, faccia("occhiali", 1000), 460, 690)
    metti(im, P.testo(c["numero"], "G", h=470, size=420), 1400, 260, 4); metti(im, P.testo(c["riga"], "B", w=920), 1400, 580)
    metti(im, pillola(c["sfida"], 980, 190, G, NAVY), 1400, 860, 3); return im
def b(c, d):
    im = P.bicolore("intro", 0); metti(im, P.testo(c["sfida"], "G", w=1500), 960, 130)
    q = Image.new("RGBA", (1240, 300), (0, 0, 0, 0)); ImageDraw.Draw(q).rounded_rectangle((0, 0, 1239, 299), 46, fill=NAVY); ImageDraw.Draw(q).rounded_rectangle((10, 10, 1229, 289), 38, fill=(255, 255, 255))
    schermate.scrivi(q, d["q"].upper(), 620, 150, 1150, 260, 124, NAVY); metti(im, ombra(q), 1260, 420)
    for i, o in enumerate(d["opzioni"]):
        k = Image.new("RGBA", (600, 190), (0, 0, 0, 0)); z = ImageDraw.Draw(k); z.rounded_rectangle((0, 0, 599, 189), 40, fill=NAVY); z.rounded_rectangle((9, 9, 590, 180), 32, fill=(255, 255, 255)); z.rounded_rectangle((9, 9, 170, 180), 32, fill=G)
        schermate.scrivi(k, "ABCD"[i], 90, 95, 120, 130, 110, NAVY); schermate.scrivi(k, o.upper(), 375, 95, 380, 150, 110, NAVY); metti(im, ombra(k), 945+(i % 2)*630, 690+(i//2)*215)
    metti(im, faccia("pensierosa", 740), 255, 760); return im
if __name__ == "__main__":
    d = json.load(open(sys.argv[1], encoding="utf-8")); c = d["copertina"]; n = os.path.splitext(os.path.basename(sys.argv[1]))[0]
    for k, im in (("A", a(c)), ("B", b(c, d["domande"][c["domanda"]]))): im.convert("RGB").resize((1280, 720), Image.LANCZOS).save(f"out/{n}-copertina-{k}.jpg", quality=93)
