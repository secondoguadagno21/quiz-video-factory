"""Copertine A, B, C dei quiz misti con scene di film. Uso: python copertina_misto.py quiz/x.json   (dopo quiz_misto.py: usa le sue scene). Nel quiz: "copertine": {"titolo", "sfida", "volti": [immagini], "scena": immagine}"""
import os, sys
import quiz_misto as M
from quiz_misto import Image, ImageOps, W, H, G, B, NAVY, ORO, posa, testo, pillola, faccia, quadro, fasi, Q, NOME
K = Q["copertine"]; ap = lambda p: Image.open(os.path.join(M.C.QF, p)).convert("RGB")
def salva(im, x): im.convert("RGB").resize((1280, 720), Image.LANCZOS).save(f"out/{NOME}-miniatura{x}.jpg", quality=93)
def fascia(im, t, alto=250): im.paste((214, 18, 36), (0, 0, W, alto)); im.paste(NAVY, (0, alto, W, alto+14)); g = testo(t, "B", w=1500); g = testo(t, "B", h=alto-30) if g.height > alto-30 else g; posa(im, g, 960, alto//2+6)
# A: la scena in pausa, il gioco si capisce subito
im = fasi("film", 0).convert("RGBA"); fascia(im, K["titolo"]); s = ap(K["scena"]); posa(im, quadro(s, 1230, 690, ORO, b=14, su=.3), 700, 665); posa(im, testo("CHE", "G", w=470), 1615, 400); posa(im, testo("FILM È?", "G", w=560), 1600, 590); posa(im, faccia("pensierosa", 360), 1610, 880); salva(im, "")
# B: griglia di volti
im = fasi("voce", 0).convert("RGBA"); fascia(im, K["sfida"])
for i, v in enumerate(K["volti"][:6]): posa(im, quadro(ap(v), 570, 350, (255, 255, 255), b=10, su=.35), 325+i % 3*635, 468+i//3*408)
posa(im, testo("?", "G", h=290), 960, 670); salva(im, "-b")
# C: due film a confronto
im = fasi("oggetto", 0).convert("RGBA"); fascia(im, K["titolo"])
for i, v in enumerate(K["volti"][:2]): posa(im, quadro(ap(v), 850, 620, ORO, b=12, su=.35), 480+i*960, 610)
posa(im, testo("VS", "G", w=330), 960, 600); posa(im, pillola(f"{len(Q['domande'])} DOMANDE CON LE SCENE DEI FILM", 1300, 120, B, NAVY), 960, 985); salva(im, "-c")
