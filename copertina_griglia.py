"""Copertina 'griglia di emoji' (lo stile medio dei video Trova l'intruso): cornice colorata,
titolo grande in alto, griglia di emoji uguali con un intruso. Uso: python copertina_griglia.py <emoji> <intruso> <riga> <col> <out>"""
import sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W, H = 1280, 720
em, intr, r0, c0, out = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
img = Image.new("RGB", (W, H))
d = ImageDraw.Draw(img)
for y in range(H):                     # cornice viola -> magenta
    t = y / H; d.line([(0, y), (W, y)], fill=(int(120 + 110*t), int(40 + 10*t), int(220 - 60*t)))
B, TOP = 22, 150
pan = Image.new("RGB", (W - 2*B, H - TOP - B))
pd = ImageDraw.Draw(pan)
for y in range(pan.height):            # fondo chiaro, come i concorrenti
    t = y / pan.height; pd.line([(0, y), (pan.width, y)], fill=(int(250 - 25*t), int(250 - 15*t), 255))
m = Image.new("L", pan.size, 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, *pan.size], 26, fill=255)
img.paste(pan, (B, TOP), m)
# griglia 8 x 4
cols, rows = 8, 4
gw, gh = pan.width - 40, pan.height - 30
cell = min(gw // cols, gh // rows); sz = int(cell * 0.9)
x0 = B + (pan.width - cell*cols)//2; y0 = TOP + (pan.height - cell*rows)//2
a = Image.open(f"assets/brand/emoji3d/{em}.png").convert("RGBA").resize((sz, sz), Image.LANCZOS)
b = Image.open(f"assets/brand/emoji3d/{intr}.png").convert("RGBA").resize((sz, sz), Image.LANCZOS)
for r in range(rows):
    for c in range(cols):
        e = b if (r, c) == (r0, c0) else a
        ox, oy = x0 + c*cell + (cell-sz)//2, y0 + r*cell + (cell-sz)//2
        ombra = Image.new("RGBA", e.size, (0, 0, 0, 0)); ombra.putalpha(e.getchannel("A").point(lambda v: v*0.35))
        img.paste(ombra.filter(ImageFilter.GaussianBlur(6)), (ox+4, oy+7), ombra.filter(ImageFilter.GaussianBlur(6)))
        img.paste(e, (ox, oy), e)
# titolo: bianco + giallo, contorno scuro spesso, ombra
f = ImageFont.truetype("assets/fonts/QuizTondo-Regular.ttf", 112)
parti = [("TROVA ", (255, 255, 255)), ("L'INTRUSO", (255, 214, 0))]
tot = sum(d.textlength(t, font=f) for t, _ in parti)
x = (W - tot) / 2; y = 4
for t, col in parti:
    d.text((x+6, y+8), t, font=f, fill=(25, 10, 60), stroke_width=12, stroke_fill=(25, 10, 60))
    d.text((x, y), t, font=f, fill=col, stroke_width=10, stroke_fill=(20, 15, 50))
    x += d.textlength(t, font=f)
img.save(out, quality=92)
print(out)
