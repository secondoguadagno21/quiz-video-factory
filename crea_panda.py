"""Ritaglia le pose del panda (canale Ultimate Panda Quiz) dalla clip su fondo verde.
Uso: python crea_panda.py   -> assets/brand-panda/mascotte3d (busto o figura intera) e testa (solo la testa, per la barra del tempo)."""
import os, subprocess, tempfile
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter
QF = os.path.dirname(os.path.abspath(__file__)); O = os.path.join(QF, "assets", "brand-panda")
CLIP = os.path.join(QF, "..", "YOUTUBE", "01 CANALI ATTIVI", "Ultimate Panda Quiz", "BASE", "Generated File September 25, 2025 - 3_19PM.mp4")

def posa(t):
    f = os.path.join(tempfile.gettempdir(), "panda-posa.png")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(t), "-i", CLIP, "-frames:v", "1", f], check=True)
    a = np.asarray(Image.open(f).convert("RGB")).astype(float); r, g, b = a[..., 0], a[..., 1], a[..., 2]; m = np.maximum(r, b)
    im = Image.fromarray(np.dstack([r, np.minimum(g, m+4), b, (1-np.clip((g-m-18)/70, 0, 1))*255]).clip(0, 255).astype("uint8"), "RGBA")
    A = im.getchannel("A").filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(.7)); im.putalpha(A.point(lambda v: 0 if v < 40 else v)); return im
def taglia(im): return im.crop(im.getchannel("A").point(lambda v: 255 if v > 60 else 0).getbbox())
def fondo_tondo(im):
    """Busto tagliato dal bordo della clip: la base diventa curva."""
    m = Image.new("L", im.size, 0); d = ImageDraw.Draw(m); w, h = im.size; d.rectangle((0, 0, w, h-90), fill=255)
    x0, _, x1, _ = im.getchannel("A").crop((0, h-100, w, h)).getbbox(); d.ellipse((x0-12, h-175, x1+12, h-4), fill=255)
    im.putalpha(ImageChops.multiply(im.getchannel("A"), m.filter(ImageFilter.GaussianBlur(1)))); return im
def testa(im, cx, cy, rx, ry):
    """Solo la testa: ellisse per il viso, tutto quello che sta sopra per le orecchie."""
    m = Image.new("L", im.size, 0); d = ImageDraw.Draw(m); d.ellipse((cx-rx, cy-ry, cx+rx, cy+ry), fill=255); d.rectangle((cx-rx-12, 0, cx+rx+12, cy-30), fill=255)
    k = im.copy(); k.putalpha(ImageChops.multiply(im.getchannel("A"), m.filter(ImageFilter.GaussianBlur(1)))); return taglia(k)
def adesivo(im, cod, w, cx, cy, ang=0):
    e = Image.open(os.path.join(QF, "assets", "brand", "emoji3d", cod+".png")).convert("RGBA"); e = e.crop(e.getbbox())
    e = e.resize((w, round(e.height*w/e.width)), Image.LANCZOS).rotate(ang, expand=True, resample=Image.BICUBIC); im.alpha_composite(e, (int(cx-e.width/2), int(cy-e.height/2))); return im

if __name__ == "__main__":
    for c in ("mascotte3d", "testa"): os.makedirs(os.path.join(O, c), exist_ok=True)
    s = lambda im, c, n: im.save(os.path.join(O, c, f"mascotte-3d-{n}.png"))
    s(taglia(fondo_tondo(posa(1.0))), "mascotte3d", "risata"); s(taglia(fondo_tondo(posa(2.5))), "mascotte3d", "pensierosa")
    s(taglia(fondo_tondo(posa(5.0))), "mascotte3d", "stupita"); s(taglia(posa(6.2)), "mascotte3d", "pollice-su")
    s(taglia(fondo_tondo(adesivo(posa(2.5), "1f4a7", 62, 596, 300))), "mascotte3d", "dispiaciuta")
    s(taglia(fondo_tondo(adesivo(posa(2.0), "1f576", 300, 672, 212))), "mascotte3d", "occhiali")
    s(testa(posa(1.0), 655, 225, 222, 176), "testa", "risata"); s(testa(posa(2.5), 652, 228, 222, 172), "testa", "pensierosa"); s(testa(posa(2.0), 676, 232, 212, 182), "testa", "stupita")
