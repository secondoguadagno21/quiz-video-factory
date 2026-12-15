"""Frasi e scritte inglesi (Ultimate Panda Quiz). Le regole restano quelle di voce.py: qui cambiano solo le parole."""
ISTRUZIONE = "Read the following sentences one after the other, exactly as written, pausing one and a half seconds between one block and the next:"
T = {"giusta": "CORRECT ANSWER", "meta": ("HOW MANY SO FAR?", "TELL US IN THE COMMENTS!"), "finale": ("HOW MANY DID YOU GET?", "TELL US IN THE COMMENTS!"),
     "cap_inizio": "Quiz start", "cap_punteggio": "Did you beat the panda?", "cap_fine": "Final score", "pagella": "DID YOU BEAT THE PANDA?",
     "fascia": "{} TO {}", "pagella_cta": "WRITE YOUR SCORE IN THE COMMENTS!", "bonus": "BONUS QUESTION"}
SFIDE = [("KEEP COUNTING!", "THE PANDA IS WATCHING", "Keep counting your points. The panda is watching!"),
         ("ON A ROLL?", "DON'T SLOW DOWN NOW!", "Are you on a roll? Don't slow down now!"),
         ("GET THE NEXT ONE RIGHT", "AND YOU'RE A GENIUS!", "Get the next one right, and you're a genius!"),
         ("HOW MANY MISTAKES?", "BE HONEST!", "How many mistakes so far? Be honest!"),
         ("WATCH OUT!", "THE NEXT ONE IS TRICKY", "Watch out! The next one is tricky.")]
SFIDA_FINALE = ("STAY UNTIL THE END", "THE LAST ONE IS THE HARDEST", "Stay until the end. The last question is the hardest one!")
AZIONI = {"mi_piace": ("Hit like", "1f44d", "hit the like button"), "commenta": ("Comment {x}", None, "write {x} in the comments"),
          "iscriviti": ("Subscribe", "1f514", "subscribe to the channel"), "condividi": ("Share", None, "share this video")}
CHI = "Who do you prefer?"
PAGELLE = {"cultura": ("Sleepy panda", "Clever panda", "Ultimate panda")}

def applica(v):
    v.update({k: globals()[k] for k in ("ISTRUZIONE", "T", "SFIDE", "SFIDA_FINALE", "AZIONI", "CHI", "PAGELLE")})
    LV = {"easy": "Let's warm up!", "medium": "Now it gets serious!", "hard": "Only for true masterminds!"}
    def frase_livello(nome):
        p = [x.strip() for x in nome.split(" - ", 1)]; return f"{p[0]}: {p[-1]}. {LV.get(p[-1].lower(), '')}"
    def frase_meta(q):
        m = q.get("voce", {}); return m["meta"] if "meta" in m else None if len(q.get("domande", [])) < 20 else "We're halfway there! How many did you get so far? Tell us in the comments!"
    def frase_risposta(op, g): return f"{'ABCD'[g]}: {op[g]}!"
    def frase_risposta_di(d):      # qui la curiosita' e' detta a voce in OGNI risposta
        return d.get("voce_risposta") or (frase_risposta(d["opzioni"], d["giusta"]) + " " + d.get("spiegazione", "")).strip()
    def frase_hook(q): return q.get("voce", {}).get("hook") or f"{q['titolo']}. Can you do it? Let's go!"
    def frase_finale(q):
        m, p = q.get("voce", {}), v["pagella"](q)
        if "finale" in m or not p: return m.get("finale")
        return "Did you beat the panda? " + " ".join(f"{a} to {b}: {n}!" for a, b, n in p) + " Write your score in the comments!"
    def frase_bonus(b):
        di = lambda l: v["AZIONI"][b["azione_"+l]][2].format(x=b[l])
        return b.get("voce") or f"Bonus question! {b['domanda']} {b['a']} or {b['b']}? If it's {b['a']}, {di('a')}. If it's {b['b']}, {di('b')}!"
    v.update({f.__name__: f for f in (frase_livello, frase_meta, frase_risposta, frase_risposta_di, frase_hook, frase_finale, frase_bonus)})
