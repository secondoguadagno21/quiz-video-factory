"""Copertine (A, B) e testi di "Say the Word on Beat". Uso: python panda.py copertina_say.py quiz/en/say-the-word-1.json <cartella>"""
import sys, os
import say_the_word as s
from crea_clip import posa, testo, pillola, faccia, NAVY, B, R, G
dest = sys.argv[2]; os.makedirs(dest, exist_ok=True)
def salva(im, n): im.convert("RGB").resize((1280, 720), s.Image.LANCZOS).save(os.path.join(dest, n), quality=93)
# A: il gioco in primo piano, frase sospesa (il panda sta DIETRO le carte)
im = s.raggiera(0).crop((190, 610, 2110, 1690)).convert("RGBA")
posa(im, faccia("stupita", 720), 250, 480, 1, 6); posa(im, testo("SAY THE WORD", "G", w=1270), 1240, 150)
posa(im, testo("ON BEAT!", "B", w=690), 1010, 375); posa(im, pillola("10 LEVELS", 430, 130, R, B), 1640, 375, 1, -4)
for c, w in enumerate(("eye", "saw", "bear", "poop")): posa(im, s.casella(w, "si" if c == 3 else "no"), 270+c*460, 725, 1.22, (4, -3, 3, -5)[c])
posa(im, pillola("WHAT DOES IT SAY?!", 900, 120, B, NAVY), 960, 1000); salva(im, "copertina-A.jpg")
# B: solo 6 e 7 giganti col panda in mezzo (David, 16/12/2026: e' la battuta finale del livello 10)
im = s.raggiera(len(s.COL)-1).crop((190, 610, 2110, 1690)).convert("RGBA")
def gigante(c, col, alto):
    n = testo(c, col, w=600); return n.resize((int(n.width*alto/n.height), alto), s.Image.LANCZOS)
posa(im, faccia("risata", 1120), 960, 720, 1, 0); posa(im, gigante("6", "G", 960), 390, 540, 1, 7); posa(im, gigante("7", "B", 960), 1530, 540, 1, -7)
salva(im, "copertina-B.jpg")
cap = "\n".join(s.capitoli())
open(os.path.join(dest, "TITOLO-DESCRIZIONE-TAG.txt"), "w", encoding="utf-8").write(f"""TITLE
Say The Word On Beat: Can You Survive The SIX SEVEN Level? 🐼 10 Levels

==========
DESCRIPTION
Say the word on beat... then find out what you REALLY just said! 😂 Four pictures, four words, one silly secret sentence at the end of every level.
10 levels, faster and faster. Can you make it to the FINAL BOSS? 🐼

🎯 LIKE, SUBSCRIBE and hit the bell 🔔 to join the next challenge!
🐼 https://www.youtube.com/@ultimatepandaquiz?sub_confirmation=1

🎮 HOW TO PLAY:
👂 LISTEN: hear the words on the beat
🗣️ YOUR TURN: say them out loud, right on the beat
🙈 NO WORDS: only the pictures are left
🧠 FROM MEMORY: the cards are covered!
😂 The four words together make a silly sentence

⏱️ TIME MAP
{cap}

💬 Which level did you reach? And which sentence made you laugh the most? Tell us below ⬇️

📂 MORE FROM ULTIMATE PANDA QUIZ:
▶️ https://www.youtube.com/playlist?list=PLzCjl6T6FqBW-0hUBAC3U6qKDXxoyx0jB

Original game, music and sentences made for Ultimate Panda Quiz. 🐼

#saythewordonbeat #beatchallenge #ultimatepandaquiz

==========
TAGS
say the word on beat, say the word on beat challenge, say the word on beat level 1-10, beat challenge, rhythm game, word game, tongue twister challenge, funny word game, brain break, family game, easy medium hard impossible, six seven, ultimate panda quiz, panda quiz
""")
print(cap)
