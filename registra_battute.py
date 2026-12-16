"""Registra le battute di un gioco a immagini, 30 per richiesta, e le taglia: un file per battuta, col nome preso dal testo.
Quelle gia' registrate (anche di un altro quiz con la stessa cartella "voci") si saltano: rilanciare fa solo le mancanti.
Uso: python panda.py registra_battute.py quiz/en/x.json [--modello gemini-3.8-flash-tts] [--blocco 30]"""
import difflib, hashlib, json, os, re, sys, wave
import numpy as np
import voce, importa_voce as iv
from analizza_video import carica_env
def battute(q): return list(dict.fromkeys(x for x in [q["voce_titolo"]]+[l.get(c) for l in q["livelli"] for c in ("voce", "voce2", "svela")]+[q.get("voce_fine")] if x))
nome = lambda d, x: os.path.join(d, hashlib.sha1(x.encode()).hexdigest()[:10]+".wav")
norm = lambda s: re.sub(r"[^a-z0-9 ]", "", s.lower().replace("-", " ")); att = lambda x: x[0] if isinstance(x, (tuple, list)) else x
def scrivi(f, rate, x):
    with wave.open(f, "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(rate); w.writeframes(x)
def taglia(tutto, B, d):
    with wave.open(tutto) as w: rate = w.getframerate(); a = np.frombuffer(w.readframes(w.getnframes()), np.int16)
    e = np.array([np.abs(a[i:i+rate//50].astype(float)).mean() for i in range(0, len(a), rate//50)]); on = e > max(60, e.max()*.015); pezzi = []; i = 0
    while i < len(on):                                           # pezzi di voce separati da almeno 0,45 s di silenzio
        if not on[i]: i += 1; continue
        j = z = i
        while j < len(on) and j-z < 23:
            if on[j]: z = j
            j += 1
        pezzi.append((max(0, i*.02-.06), z*.02+.16)); i = j
    P = iv.trascrivi(tutto); seg = [(a0, b0, norm(" ".join(p for p, m in P if a0-.15 <= att(m) < b0))) for a0, b0 in pezzi]; k = 0
    for frase in B:                                              # una battuta puo' essere in piu' pezzi: si sceglie l'unione piu' simile
        best = max(((difflib.SequenceMatcher(None, norm(frase), " ".join(s[2] for s in seg[i:j])).ratio()-.01*(i-k), i, j) for i in range(k, min(k+9, len(seg))) for j in range(i+1, min(i+6, len(seg))+1)), default=(0, 0, 0))
        ok = best[0] >= .6; print(f"{'ok ' if best[0] > .85 else '?? ' if ok else 'NO '} {best[0]:.2f} {frase}  <- {' / '.join(s[2] for s in seg[best[1]:best[2]])}")
        if not ok: continue
        k = best[2]; scrivi(nome(d, frase), rate, a[int(seg[best[1]][0]*rate):int(seg[best[2]-1][1]*rate)].tobytes())
if __name__ == "__main__":
    carica_env(); op = lambda k, v: sys.argv[sys.argv.index(k)+1] if k in sys.argv else v
    q = json.load(open(sys.argv[1], encoding="utf-8")); d = q["voci"]; os.makedirs(d, exist_ok=True); mod = op("--modello", "gemini-3.8-flash-tts"); n = int(op("--blocco", 30))
    M = [x for x in battute(q) if not os.path.exists(nome(d, x))]; print(len(M), "battute da registrare")
    for b in range(0, len(M), n):
        B = M[b:b+n]; tutto = os.path.join(d, "_"+hashlib.sha1("".join(B).encode()).hexdigest()[:8]+".wav")
        if not os.path.exists(tutto):
            pcm, rate = voce.gemini("Read as a young, bright, playful woman hosting a fun kids quiz show, American English, high energy. Leave a long two-second pause between lines:\n\n"+"\n\n".join(B), mod, "Leda"); scrivi(tutto, rate, pcm)
        taglia(tutto, B, d)
    print("MANCANO:", [x for x in battute(q) if not os.path.exists(nome(d, x))])
