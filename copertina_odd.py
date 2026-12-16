"""Copertine di "Find the Odd One Out": una vera griglia del gioco, tre parole grandi, il Panda.
Uso: python panda.py copertina_odd.py quiz/en/odd-one-out-christmas.json <cartella>"""
import os, sys
dest = sys.argv[2]; sys.argv = [sys.argv[0], sys.argv[1], "x"]
import gioco_immagini as g
from gioco_immagini import Image, posa, testo, emv, M, panda, fondo, B, G, NAVY, pillola, ombra, cornice
def salva(im, n): im.convert("RGB").resize((1280, 720), Image.LANCZOS).save(os.path.join(dest, n), quality=93)
def griglia(base, div, posto, mod, colore, sfondo, righe, posa_panda, nome, col=8, rig=4, lato=205, seconda="ONE OUT?"):
    im = fondo(colore, 1.0); w, h = 1860, 760; posa(im, ombra(cornice(Image.new("RGB", (w, h), sfondo))), 960, 680)
    for i in range(col*rig):
        x, y = 50+w*(i % col+.5)/col, 312+h*(i//col+.5)/rig; posa(im, ombra(emv(div if i == posto else base, int(lato*.86), M(mod) if i == posto else ()), 5, 5), x, y)
    a, b = testo(righe[0], "B", h=250, size=420), testo(righe[1], "G", h=290, size=420); tot = a.width+b.width-10; z = min(1, 1860/tot); posa(im, a, 960-tot*z/2+a.width*z/2, 150, z); posa(im, b, 960+tot*z/2-b.width*z/2, 150, z)
    posa(im, panda(posa_panda, 620), 1640, 800, 1, -4); salva(im, nome)
griglia("1f385", "1f936", 18, {}, 0, (255, 250, 238), ("FIND THE", "ODD ONE!"), "stupita", "copertina-A.jpg")
griglia("1f43c", "panda-finto", 10, {}, 1, (190, 235, 205), ("1 IS", "FAKE!"), "stupita", "copertina-B.jpg")
