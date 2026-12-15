"""Barra del tempo QDI (5 secondi, sfondo trasparente) con la mascotte 3D e il font tondo.
La faccina cambia col tempo: ride (5-4), ci pensa (3-2), si spaventa (1).
Uso: python crea_barra.py [uscita.mov]"""
import math, os, subprocess, sys
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont
W, H, FPS, SEC, K = 1400, 300, 30, 5, 2           # K: si disegna al doppio e si rimpicciolisce (bordi lisci)
NAVY = (11, 20, 55, 255)
X0, X1, Y0, Y1, CX, CY, R = 202, 1338, 152, 248, 96, 200, 78
COL = [(0, (255, 48, 40)), (1, (255, 96, 34)), (2, (255, 150, 20)), (3, (255, 214, 0)), (4, (150, 215, 30)), (5, (52, 205, 60))]
FONT = "assets/fonts/QuizTondo-Regular.ttf"

def colore(resta):
    for (a, ca), (b, cb) in zip(COL, COL[1:]):
        if resta <= b: t = resta - a; return tuple(int(x + (y - x) * t) for x, y in zip(ca, cb))
    return COL[-1][1]

def faccia(nome, h):
    m = Image.open(f"{os.environ.get('QDI_TESTA', 'assets/brand/mascotte3d')}/mascotte-3d-{nome}.png").convert("RGBA"); m = m.crop(m.getbbox())
    return m.resize((round(m.width * h / m.height), h), Image.LANCZOS)

F = {n: faccia(n, 236) for n in ("risata", "pensierosa", "stupita")}
s = lambda *v: [x * K for x in v]

# parti fisse: ombra e barra bianca
base = Image.new("RGBA", (W * K, H * K), (0, 0, 0, 0))
o = Image.new("RGBA", base.size, (0, 10, 40, 0)); m = Image.new("L", base.size, 0); d = ImageDraw.Draw(m)
d.rounded_rectangle(s(X0 - 7, Y0 + 2, X1 + 7, Y1 + 16), 56 * K, fill=120); d.ellipse(s(CX - R, CY - R + 8, CX + R, CY + R + 8), fill=120)
o.putalpha(m.filter(ImageFilter.GaussianBlur(6 * K))); base.alpha_composite(o)
d = ImageDraw.Draw(base)
d.rounded_rectangle(s(X0 - 8, Y0 - 8, X1 + 8, Y1 + 8), 56 * K, fill=NAVY); d.rounded_rectangle(s(X0, Y0, X1, Y1), 48 * K, fill=(255, 255, 255, 255))
dentro = Image.new("L", base.size, 0); ImageDraw.Draw(dentro).rounded_rectangle(s(X0, Y0, X1, Y1), 48 * K, fill=255)

def fotogramma(i):
    t = i / FPS; resta = SEC - t; n = min(SEC, int(math.ceil(resta - 1e-6))); c = colore(resta); q = t % 1
    im = base.copy(); bordo = X0 + (X1 - X0) * resta / SEC
    L = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    d.rectangle(s(X0, Y0, bordo, Y1), fill=c + (255,))
    sc = tuple(int(v * .74) for v in c) + (255,); passo = 52; sp = (t * 60) % passo     # strisce che scorrono
    x = X0 - 120 - sp
    while x < bordo:
        d.polygon([(a * K, b * K) for a, b in ((x, Y1), (x + 26, Y1), (x + 80, Y0), (x + 54, Y0))], fill=sc); x += passo
    luce = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(luce).rounded_rectangle(s(X0 + 18, Y0 + 9, max(X0 + 40, bordo - 10), Y0 + 30), 10 * K, fill=(255, 255, 255, 105))
    L.alpha_composite(luce)
    tag = Image.new("L", im.size, 0); ImageDraw.Draw(tag).rectangle(s(0, 0, bordo, H), fill=255)
    L.putalpha(ImageChops.multiply(ImageChops.multiply(L.getchannel("A"), dentro), tag)); im.alpha_composite(L)
    im = im.resize((W, H), Image.LANCZOS)
    # mascotte: dondola ridendo, trema nell'ultimo secondo, piccolo rimbalzo quando cambia faccia
    nome = "risata" if n >= 4 else "pensierosa" if n >= 2 else "stupita"
    f = F[nome]; ang = 5 * math.sin(t * 9) if n > 1 else 4 * math.sin(t * 42)
    z = 1 - .12 * max(0, 1 - q / .2) if n in (3, 1) else 1
    g = f.resize((round(f.width * z), round(f.height * z)), Image.LANCZOS).rotate(ang, resample=Image.BICUBIC, expand=True)
    mx = min(max(bordo, 255), W - 4 - f.width / 2 - 8); my = 146 - 4 * abs(math.sin(t * 9))
    strato = Image.new("RGBA", im.size, (0, 0, 0, 0)); strato.paste(g, (int(mx - g.width / 2), int(my - g.height / 2)))
    om = Image.new("RGBA", im.size, (0, 10, 40, 0)); om.putalpha(ImageChops.offset(strato.getchannel("A"), 0, 6).filter(ImageFilter.GaussianBlur(5)).point(lambda v: v * 90 // 255))
    im.alpha_composite(om); im.alpha_composite(strato)
    # cerchio col numero, che batte a ogni secondo
    b = 1 + .10 * max(0, 1 - q / .22); S = 2 * 100 * K; C = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(C); r = R * K * b
    d.ellipse((S/2 - r, S/2 - r, S/2 + r, S/2 + r), fill=NAVY); r -= 8 * K; d.ellipse((S/2 - r, S/2 - r, S/2 + r, S/2 + r), fill=c + (255,))
    d.text((S / 2, S / 2), str(n), font=ImageFont.truetype(FONT, int(104 * K * b)), fill="white", anchor="mm", stroke_width=7 * K, stroke_fill=NAVY)
    C = C.resize((200, 200), Image.LANCZOS); im.alpha_composite(C, (0, CY - 100), (100 - CX, 0))
    return im

if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "assets/brand/barra.mov"
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "png", "-pix_fmt", "rgba", out], stdin=subprocess.PIPE)
    for i in range(FPS * SEC): p.stdin.write(fotogramma(i).tobytes())
    p.stdin.close(); sys.exit(p.wait())
