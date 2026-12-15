"""Prepara il font dei video (QuizTondo) partendo da Luckiest Guy (Google Fonts, licenza Apache 2.0).
Correzioni, senza toccare il disegno delle lettere:
- le minuscole diventano maiuscole: nell'originale "Perché" esce con lettere miste, poco leggibili;
- le misure verticali comprendono gli accenti (È, À) e centrano le maiuscole nei riquadri.
Uso: python crea_font.py"""
from fontTools.ttLib import TTFont

t = TTFont("assets/fonts/LuckiestGuy-Regular.ttf")
for tab in t["cmap"].tables:
    if tab.isUnicode():
        for cod in list(tab.cmap):
            su = chr(cod).upper()
            if len(su) == 1 and ord(su) in tab.cmap: tab.cmap[cod] = tab.cmap[ord(su)]
asc, desc = 2048, -664
t["hhea"].ascent, t["hhea"].descent, t["hhea"].lineGap = asc, desc, 0
o = t["OS/2"]; o.sTypoAscender, o.sTypoDescender, o.sTypoLineGap, o.usWinAscent, o.usWinDescent = asc, desc, 0, asc, -desc
for n in t["name"].names:
    if n.nameID in (1, 4, 16): n.string = "Quiz Tondo"
    elif n.nameID == 6: n.string = "QuizTondo-Regular"
t.save("assets/fonts/QuizTondo-Regular.ttf")
print("ok: assets/fonts/QuizTondo-Regular.ttf")
