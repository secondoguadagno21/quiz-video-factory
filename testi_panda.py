"""Titolo, descrizione e tag di un quiz di Ultimate Panda Quiz (schema della descrizione dato da Secondo il 15/12/2026).
Uso, dopo il montaggio: python testi_panda.py quiz/en/x.json out/x-youtube.json uscita.txt   (campi in "youtube")"""
import json, sys
SUB = "https://www.youtube.com/@ultimatepandaquiz?sub_confirmation=1"
PL = "https://www.youtube.com/playlist?list=PLzCjl6T6FqBW-0hUBAC3U6qKDXxoyx0jB"
mmss = lambda s: f"{int(s)//60:02d}:{int(s)%60:02d}"
d, t = (json.load(open(p, encoding="utf-8")) for p in sys.argv[1:3]); y = d["youtube"]
cap = "\n".join(f"{mmss(s)} {e} {n}" for (s, n), e in zip(t["capitoli"], ("🎬", "🧠", "💥", "🏆")))
desc = f"""{y['apertura']}

🎯 LIKE, SUBSCRIBE and hit the bell 🔔 to join the next challenge!
🐼 {SUB}

⏱️ TIME MAP
{cap}

In this quiz you'll find:
{chr(10).join(y['punti'])}

💬 How many did you get right? Drop your score below ⬇️ and challenge your friends!

📂 MORE FROM ULTIMATE PANDA QUIZ:
▶️ {PL}

{y['chiusura']}

{d['youtube'].get('crediti_foto', '')}

{y['hashtag']}"""
tag = ", ".join(y["tag"]); assert len(tag) <= 500 and len(y["titolo"]) <= 100 and "<" not in desc, "testo troppo lungo"
open(sys.argv[3], "w", encoding="utf-8").write(f"TITLE\n{y['titolo']}\n\n==========\nDESCRIPTION\n{desc}\n\n==========\nTAGS\n{tag}\n"); print(y["titolo"], len(tag), len(desc))
