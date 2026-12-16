"""Registra in una sola richiesta tutte le battute di un gioco a immagini e le taglia in file 00.wav, 01.wav...
Uso: python panda.py registra_battute.py quiz/en/x.json [--modello gemini-3.8-flash-tts] [--solo-taglio]"""
import difflib, json, os, re, sys, wave
import numpy as np
import voce, importa_voce as iv
from analizza_video import carica_env
def battute(q): return [q["voce_titolo"]]+[x for l in q["livelli"] for x in (l["voce"], l["svela"])]+[q["voce_fine"]]
if __name__ == "__main__":
    carica_env(); q = json.load(open(sys.argv[1], encoding="utf-8")); B = battute(q); d = q["voci"]; os.makedirs(d, exist_ok=True); tutto = os.path.join(d, "_tutto.wav")
    mod = sys.argv[sys.argv.index("--modello")+1] if "--modello" in sys.argv else "gemini-2.5-flash-preview-tts"
    if "--solo-taglio" not in sys.argv:
        pcm, rate = voce.gemini("Read as a young, bright, playful woman hosting a fun kids quiz show, American English, high energy. Leave a long two-second pause between lines:\n\n"+"\n\n".join(B), mod, "Leda")
        with wave.open(tutto, "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(rate); w.writeframes(pcm)
    with wave.open(tutto) as w: rate = w.getframerate(); a = np.frombuffer(w.readframes(w.getnframes()), np.int16)
    e = np.array([np.abs(a[i:i+rate//50].astype(float)).mean() for i in range(0, len(a), rate//50)]); on = e > max(60, e.max()*.015); pezzi = []; i = 0
    while i < len(on):                                           # pezzi di voce separati da almeno 0,45 s di silenzio
        if not on[i]: i += 1; continue
        j = z = i
        while j < len(on) and j-z < 23:
            if on[j]: z = j
            j += 1
        pezzi.append((max(0, i*.02-.06), z*.02+.16)); i = j
    P = iv.trascrivi(tutto); norm = lambda s: re.sub(r"[^a-z0-9 ]", "", s.lower()); t = lambda x: x[0] if isinstance(x, (tuple, list)) else x
    seg = [(a0, b0, norm(" ".join(p for p, m in P if a0-.15 <= t(m) < b0))) for a0, b0 in pezzi]; k = 0
    for n, frase in enumerate(B):                                # una battuta puo' essere in piu' pezzi: si sceglie l'unione piu' simile
        best = max(((difflib.SequenceMatcher(None, norm(frase), " ".join(s[2] for s in seg[i:j])).ratio(), i, j) for i in range(k, len(seg)) for j in range(i+1, min(i+5, len(seg))+1)), default=(0, 0, 0))
        print(f"{n:02d} {best[0]:.2f} {frase}  <- {' / '.join(s[2] for s in seg[best[1]:best[2]])}")
        if best[0] < .6: print("   MANCA"); continue
        x = a[int(seg[best[1]][0]*rate):int(seg[best[2]-1][1]*rate)]; k = best[2]
        with wave.open(os.path.join(d, f"{n:02d}.wav"), "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(rate); w.writeframes(x.tobytes())
