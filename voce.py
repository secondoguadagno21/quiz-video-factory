#!/usr/bin/env python3
"""
Voce narrante con Google AI Studio (Gemini TTS). Si attiva da sola se c'e' GEMINI_API_KEY
(cloud: variabili dell'ambiente; PC: file .env). Senza chiave il motore lavora come prima.

  python3 voce.py "Benvenuti a Quiz Divertenti Italia!"     # prova: scrive out/prova-voce.wav
  python3 voce.py --copione quiz/x.json                      # tutte le frasi: out/x-copione.txt

Il video intero si puo' leggere anche in un audio unico (Gemini in poche richieste,
oppure registrato altrove con il suo SRT): lo taglia importa_voce.py.

Le frasi gia' generate restano in .cache_voce/ : rigenerare un video non le ripaga.
"""
import base64, hashlib, json, os, subprocess, sys, time, urllib.error, urllib.request

ROOT  = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(ROOT, ".cache_voce")
ESTERNA = os.path.join(CACHE, "esterna")   # frasi tagliate da un audio unico (importa_voce.py)
BRAND = os.environ.get("QDI_BRAND", "brand.json")    # altro canale: lo imposta panda.py
API   = "https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent"


ISTRUZIONE = ("Leggi le frasi seguenti una dopo l'altra, esattamente "
              "come sono scritte, con una pausa di un secondo e mezzo fra una frase e l'altra:")
# scritte a schermo che non stanno nel quiz (la versione inglese e' in lingua_en.py)
T = {"giusta": "RISPOSTA GIUSTA", "meta": ("QUANTE NE HAI INDOVINATE FINORA?", "SCRIVILO NEI COMMENTI!"),
     "finale": ("QUANTE NE HAI INDOVINATE?", "SCRIVILO NEI COMMENTI!"), "cap_inizio": "Inizio quiz",
     "cap_punteggio": "Scopri il tuo punteggio", "cap_fine": "Risultato finale", "pagella": "SCOPRI IL TUO PUNTEGGIO!",
     "fascia": "DA {} A {}", "pagella_cta": "SCRIVI IL TUO PUNTEGGIO NEI COMMENTI!", "bonus": "DOMANDA BONUS"}


def config():
    b = json.load(open(os.path.join(ROOT, BRAND), encoding="utf-8"))
    return b.get("voce", {})


def chiave():
    try:
        from analizza_video import carica_env; carica_env()
    except Exception:
        pass
    k = os.environ.get("GEMINI_API_KEY", "").strip()
    if not k and sys.platform == "win32":     # setx la scrive qui: i processi gia' aperti non la vedono
        try:
            import winreg
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, "Environment") as h:
                k = winreg.QueryValueEx(h, "GEMINI_API_KEY")[0].strip()
            os.environ["GEMINI_API_KEY"] = k
        except OSError:
            pass
    return k


def attiva():
    """Voce accesa se c'e' la chiave Gemini oppure un audio esterno gia' importato."""
    esterne = os.path.isdir(ESTERNA) and any(f.endswith(".wav") for f in os.listdir(ESTERNA))
    return (bool(chiave()) or esterne) and config().get("attiva", True)


def firma(testo):
    """Chiave di una frase importata: non dipende da modello, voce o stile."""
    return hashlib.sha1(" ".join(testo.split()).encode()).hexdigest()[:16]


def registrata(testo):
    """La frase c'e' gia' nell'audio esterno importato (la voce scelta, Kira)?"""
    return os.path.exists(os.path.join(ESTERNA, f"{firma(testo)}.wav"))


def di(testo, stile=None):
    """Restituisce il percorso (relativo a ROOT) di un wav 44,1 kHz stereo con la frase.
    Prima cerca l'audio esterno importato (importa_voce.py), poi chiede a Gemini."""
    est = os.path.join(ESTERNA, f"{firma(testo)}.wav")
    if os.path.exists(est):
        return os.path.relpath(est, ROOT).replace("\\", "/")
    if not chiave():
        raise SystemExit(f"Voce: manca l'audio di questa frase e non c'e' GEMINI_API_KEY:\n  {testo}")
    cfg = config()
    modello = cfg.get("modello", "gemini-2.5-flash-preview-tts")
    voce = cfg.get("voce", "Puck")
    stile = stile or cfg.get("stile", "")
    prompt = f"{stile}: {testo}" if stile else testo
    h = hashlib.sha1(f"{modello}|{voce}|{prompt}".encode()).hexdigest()[:16]
    os.makedirs(CACHE, exist_ok=True)
    out = os.path.join(CACHE, f"{h}.wav")
    if os.path.exists(out):
        return os.path.relpath(out, ROOT).replace("\\", "/")
    pcm, rate = gemini(prompt, modello, voce)
    raw = out + ".raw"
    open(raw, "wb").write(pcm)
    # PCM 16 bit mono -> wav 44,1 kHz stereo, silenzi in testa e in coda tagliati
    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-f", "s16le", "-ar", str(rate),
                    "-ac", "1", "-i", raw, "-af",
                    "silenceremove=start_periods=1:start_threshold=-45dB,areverse,"
                    "silenceremove=start_periods=1:start_threshold=-45dB,areverse,"
                    "aresample=44100", "-ac", "2", out], check=True)
    os.remove(raw)
    return os.path.relpath(out, ROOT).replace("\\", "/")


def gemini(prompt, modello, voce):
    """Una richiesta TTS: (pcm 16 bit mono, frequenza)."""
    body = json.dumps({
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {
            "responseModalities": ["AUDIO"],
            "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": voce}}},
        },
    }).encode()
    url = API.format(m=modello)
    # chiave nell'intestazione: vale sia per le chiavi classiche (AIza...) sia per le nuove
    head = {"Content-Type": "application/json", "x-goog-api-key": os.environ["GEMINI_API_KEY"].strip()}
    for tent in range(5):
        try:
            rq = urllib.request.Request(url, body, head)
            r = json.load(urllib.request.urlopen(rq, timeout=300))
            parte = r["candidates"][0]["content"]["parts"][0]["inlineData"]
            break
        except urllib.error.HTTPError as e:
            err = e.read().decode()[:400]
            if e.code in (401, 403):
                raise SystemExit("Voce: chiave rifiutata. Controlla che sia di Google AI Studio "
                                 "(aistudio.google.com -> Get API key) e copiata intera.\n  " + err)
            if "PerDay" in err:                           # quota del giorno finita: inutile insistere
                raise SystemExit("Voce: finite le richieste gratuite di oggi (10 al giorno). "
                                 "Riprova domani.\n  " + err)
            if e.code == 429 or e.code >= 500:            # troppe richieste: aspetta e riprova
                time.sleep(8 * (tent + 1)); continue
            raise SystemExit(f"Voce: Google ha rifiutato la richiesta ({e.code}): {err}")
        except (TimeoutError, OSError) as e:          # blocchi lunghi: Google a volte risponde tardi
            if isinstance(e, urllib.error.HTTPError): raise
            print(f"  voce: nessuna risposta ({e}), riprovo", flush=True); continue
        except (KeyError, IndexError):
            raise SystemExit(f"Voce: risposta inattesa da Google: {json.dumps(r)[:400]}")
    else:
        raise SystemExit("Voce: limite di richieste raggiunto, riprova tra qualche minuto.")
    rate = 24000
    for pezzo in parte.get("mimeType", "").split(";"):
        if pezzo.strip().startswith("rate="): rate = int(pezzo.split("=")[1])
    return base64.b64decode(parte["data"]), rate


def audio_unico(quiz, dest):
    """Tutto il copione in poche richieste (una per livello) invece di una per frase:
    il piano gratuito ne concede 10 al giorno. Le frasi vanno poi tagliate da importa_voce.py."""
    cfg = config()
    modello = cfg.get("modello", "gemini-2.5-flash-preview-tts")
    righe, liv = copione(quiz), {frase_livello_di(quiz, i, n) for i, n in quiz.get("capitoli") or []}
    blocchi = [[]]
    for r in righe:
        if r in liv and len(blocchi[-1]) > 1:      # un blocco per livello (il gancio va col primo)
            blocchi.append([])
        blocchi[-1].append(r)
    if not chiave(): raise SystemExit("Manca GEMINI_API_KEY.")
    pezzi = []
    for i, b in enumerate(blocchi):
        print(f"  voce: blocco {i+1}/{len(blocchi)} ({len(b)} frasi)", flush=True)
        prompt = f"{cfg.get('stile', '')}. {ISTRUZIONE}\n\n" + "\n\n".join(b)
        pcm, rate = gemini(prompt, modello, cfg.get("voce", "Leda"))
        raw = f"{dest}.{i}.raw"; open(raw, "wb").write(pcm)
        pezzi.append((raw, rate))
    # i blocchi si uniscono con 1,5 s di silenzio: lo stesso segnale di taglio fra le frasi
    ins, fc = [], ""
    for j, (raw, rate) in enumerate(pezzi):
        ins += ["-f", "s16le", "-ar", str(rate), "-ac", "1", "-i", raw]
        fc += f"[{j}:a]aresample=44100,apad=pad_dur=1.5[p{j}];"
    fc += "".join(f"[p{j}]" for j in range(len(pezzi))) + f"concat=n={len(pezzi)}:v=0:a=1[a]"
    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", *ins, "-filter_complex", fc,
                    "-map", "[a]", "-ac", "2", dest], check=True)
    for raw, _ in pezzi: os.remove(raw)
    return dest


# ---------- le frasi del video: le usano sia build.py sia il copione ----------
def mancanti_o_tutte(files, mancanti):
    """Frasi di uno o piu' quiz, senza doppioni; con mancanti=True solo quelle senza audio."""
    righe = []
    for f in files:
        for r in copione(json.load(open(f, encoding="utf-8"))):
            if r not in righe and not (mancanti and registrata(r)): righe.append(r)
    return righe



def frase_hook(quiz):
    v = quiz.get("voce", {})
    if "hook" in v: return v["hook"]
    # gancio brevissimo (4-5 secondi): la prima domanda deve arrivare entro il 10° secondo
    return v.get("hook") or f"{quiz['titolo']}. Tu ci riesci? Via!"


def indice_meta(n):
    """Domanda prima della quale Kira chiede il punteggio parziale (55% del video, corso Mucca Rossa).
    Solo nei video lunghi: negli short (meno di 20 domande) niente."""
    return round(n * 0.55) if n >= 20 else -1


def frase_meta(quiz):
    v = quiz.get("voce", {})
    if "meta" in v: return v["meta"]
    if len(quiz.get("domande", [])) < 20: return None
    return "Siamo a metà! Quante ne hai indovinate finora? Scrivilo subito nei commenti, e vediamo se tieni fino all'ultima."


# Frasi di sfida spalmate nel video (ordine di Secondo dell'11/12/2026): l'intro resta
# brevissimo e il "resta fino alla fine" arriva fra una domanda e l'altra. Sono sempre le
# stesse frasi, quindi la voce di Kira si registra una volta e vale per tutti i quiz.
# (titolo della schermata, riga sotto, frase di Kira)
SFIDE = [
    ("TIENI IL CONTO!", "ALLA FINE SCOPRI IL TUO VOTO", "Tieni il conto: alla fine scopri il tuo voto!"),
    ("STAI ANDANDO FORTE?", "NON MOLLARE ADESSO!", "Stai andando forte? Non mollare proprio adesso!"),
    ("SE INDOVINI LA PROSSIMA", "SEI UN GENIO!", "Se indovini la prossima, sei davvero un genio!"),
    ("QUANTI ERRORI FINORA?", "SII SINCERO!", "Quanti errori hai fatto finora? Sii sincero!"),
    ("ATTENZIONE!", "LA PROSSIMA LA SBAGLIANO IN TANTI", "Attenzione! La prossima la sbagliano quasi tutti."),
]
SFIDA_FINALE = ("RESTA FINO ALLA FINE", "L'ULTIMA È LA PIÙ DIFFICILE",
                "Resta fino alla fine: l'ultima domanda è la più difficile di tutte!")


def sfide(quiz, occupati=()):
    """{indice domanda: (titolo, sotto, frase)}: una sfida ogni 6 domande circa, lontano dai
    cambi livello, dalla domanda di meta' e dall'invito a iscriversi. L'ultima e' sempre
    "resta fino alla fine". Solo nei video lunghi (20 domande o piu')."""
    n = len(quiz["domande"])
    if n < 20 or quiz.get("voce", {}).get("sfide") is False: return {}
    cap = [int(i) for i, _ in quiz.get("capitoli") or []]
    vietati = set(cap) | {indice_meta(n)} | set(occupati) | set(bonus(quiz, occupati))
    posti = [i for i in range(6, n - 2, 6) if all(abs(i - v) > 2 for v in vietati)]
    out = {i: SFIDE[k % len(SFIDE)] for k, i in enumerate(posti)}
    if posti: out[posti[-1]] = SFIDA_FINALE
    return out


def frase_livello(nome):
    parti = [p.strip() for p in nome.split(" - ", 1)]
    frase = {"facile": "Si comincia col riscaldamento!", "medio": "Adesso si fa sul serio!",
             "difficile": "Solo per veri geni!"}.get(parti[-1].lower(), "")
    return f"{parti[0]}! {parti[1] if len(parti) > 1 else ''}. {frase}"


def frase_cta(quiz):
    """Frase finale degli short (rimando al video completo); None nei video lunghi."""
    return quiz.get("voce", {}).get("cta")


def frase_risposta(opzioni, giusta):
    return f"Risposta {'ABCD'[giusta]}: {opzioni[giusta]}!"


# Testo parlato da presentatore (facoltativo): se il quiz lo scrive, la voce dice quello
# al posto delle frasi automatiche. Campi: domanda "voce_domanda" / "voce_risposta",
# quiz "voce": {"livelli": {"14": "..."}, "finale": "..."}
def frase_domanda_di(d):
    return d.get("voce_domanda") or d["q"]


def frase_risposta_di(d):
    return d.get("voce_risposta") or frase_risposta(d["opzioni"], d["giusta"])


def frase_livello_di(quiz, i, nome):
    return (quiz.get("voce", {}).get("livelli") or {}).get(str(i)) or frase_livello(nome)


# Pagella finale (idea di Secondo, 15/12/2026): tre nomignoli legati al tema, dal peggiore al migliore.
# Nel quiz: "pagella": "calcio" (una di queste), oppure tre nomignoli su misura, oppure false.
PAGELLE = {
    "cultura": ("Hai bisogno del ripasso", "Cervello in forma", "Enciclopedia vivente"),
    "grammatica": ("Litighi coi congiuntivi", "Accademico in erba", "Maestro della lingua"),
    "letteratura": ("Devi aprire il primo libro", "Topo di biblioteca", "Genio della letteratura"),
    "viaggi": ("Cerchi ancora la bussola", "Viaggiatore esperto", "Cristoforo Colombo"),
    "calcio": ("Ancora in panchina", "Titolare fisso", "Pallone d'oro"),
    "film": ("Dormivi al cinema", "Cinefilo vero", "Premio Oscar"),
    "anime": ("Appena uscito dal villaggio", "Guerriero in allenamento", "Leggenda degli anime"),
    "musica": ("Canti solo sotto la doccia", "Voce del coro", "Disco di platino"),
    "cibo": ("Bruci anche l'acqua", "Buona forchetta", "Chef stellato"),
    "loghi": ("Occhio pigro", "Occhio sveglio", "Occhio di falco"),
    "logica": ("Calcolatrice scarica", "Mente allenata", "Cervello da Einstein"),
    "storia": ("Assente all'appello", "Viaggiatore nel tempo", "Professore di storia"),
}
PAGELLE["bandiere"] = PAGELLE["geografia"] = PAGELLE["viaggi"]; PAGELLE["divertenti"] = PAGELLE["cultura"]


def pagella(quiz):
    """[(da, a, nomignolo)] x3 (fino al 40%, all'80%, al 100%), o None: short e "hai mai" non hanno punteggio."""
    n, p = len(quiz.get("domande", [])), quiz.get("pagella", quiz.get("youtube", {}).get("tema", "cultura"))
    if n < 20 or not p or p == "hai_mai": return None
    nomi = p if isinstance(p, list) else PAGELLE.get(p, PAGELLE["cultura"])
    a, b = round(n * 0.4), round(n * 0.8)
    return list(zip((0, a + 1, b + 1), (a, b, n), nomi))


def frase_finale(quiz):
    """Chiusura dei video lunghi: quella scritta nel quiz, altrimenti Kira legge la pagella."""
    v, p = quiz.get("voce", {}), pagella(quiz)
    if "finale" in v or not p: return v.get("finale")
    return ("Scopri il tuo punteggio! " + " ".join(f"Da {da} a {a}: {nome}!" for da, a, nome in p)
            + " Scrivi il tuo nei commenti!")


# Domanda bonus: SOLO due scelte, ognuna con la sua azione, e le azioni cambiano da un bonus all'altro
# (logica di Secondo, 15/12/2026). Nome -> (scritta, emoji, frase di Kira); {x} e' la scelta.
AZIONI = {
    "mi_piace": ("Metti mi piace", "1f44d", "metti mi piace"),
    "commenta": ("Commenta {x}", None, "scrivi {x} nei commenti"),
    "iscriviti": ("Iscriviti", "1f514", "iscriviti al canale"),
    "condividi": ("Condividi", None, "condividi il video"),
}
CHI = "Chi preferisci?"
COPPIE = [("mi_piace", "commenta"), ("commenta", "iscriviti"), ("condividi", "mi_piace"),
          ("iscriviti", "commenta"), ("commenta", "condividi"), ("mi_piace", "iscriviti")]


def bonus(quiz, occupati=()):
    """{indice domanda: bonus}: "chi preferisci?" senza punti, fra una domanda e l'altra.
    Nel quiz: "bonus": [{"a": "Goku", "b": "Vegeta"}]. Facoltativi: "domanda", "dopo" (posto fisso),
    "azione_a"/"azione_b" (se no girano secondo COPPIE), "img_a"/"emoji_a" e "img_b"/"emoji_b"."""
    lista, n = quiz.get("bonus") or [], len(quiz["domande"])
    vietati = {int(i) for i, _ in quiz.get("capitoli") or []} | {indice_meta(n)} | set(occupati)
    out = {int(b["dopo"]): b for b in lista if "dopo" in b and 0 < int(b["dopo"]) < n}
    liberi = [b for b in lista if "dopo" not in b]
    for k, b in enumerate(liberi):
        ideale = round(n * (k + 1) / (len(liberi) + 1))
        posti = [i for i in range(3, n - 2) if i not in vietati and all(abs(i - o) >= 3 for o in out)]
        if posti: out[min(posti, key=lambda i: abs(i - ideale))] = b
    giro = {}
    for k, i in enumerate(sorted(out)):
        ca, cb = COPPIE[k % len(COPPIE)]; b = {"domanda": CHI, "azione_a": ca, "azione_b": cb, **out[i]}
        if b["azione_a"] == b["azione_b"] != "commenta": raise SystemExit(f"Bonus {b['a']}/{b['b']}: le due scelte chiedono la stessa azione")
        giro[i] = b
    return giro


def frase_bonus(b):
    di = lambda l: AZIONI[b["azione_" + l]][2].format(x=b[l])
    return b.get("voce") or (f"Domanda bonus! {b['domanda']} {b['a']} o {b['b']}? "
                             f"Se scegli {b['a']}, {di('a')}. Se scegli {b['b']}, {di('b')}!")


def indice_cta(quiz):
    """Dove cade l'invito a iscriversi: cambio livello piu' vicino ai 3/4 (stessa regola di build.py)."""
    n = len(quiz["domande"]); tre = round(n * 0.75)
    cap = [int(i) for i, _ in quiz.get("capitoli") or [] if int(i) < n] if len(quiz.get("capitoli") or []) > 1 else []
    return (min(cap, key=lambda k: abs(k - tre)) if cap else tre) if n >= 10 else -1


def audio_frasi(righe, dest):
    """Solo le frasi indicate (es. quelle nuove di un quiz gia' registrato) in una richiesta."""
    cfg = config(); modello = cfg.get("modello", "gemini-2.5-flash-preview-tts")
    if not chiave(): raise SystemExit("Manca GEMINI_API_KEY.")
    prompt = f"{cfg.get('stile', '')}. {ISTRUZIONE}\n\n" + "\n\n".join(righe)
    pcm, rate = gemini(prompt, modello, cfg.get("voce", "Leda"))
    raw = dest + ".raw"; open(raw, "wb").write(pcm)
    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-f", "s16le", "-ar", str(rate), "-ac", "1",
                    "-i", raw, "-af", "aresample=44100", "-ac", "2", dest], check=True)
    os.remove(raw); return dest


def copione(quiz):
    """Tutte le frasi, nell'ordine in cui le dice il video."""
    cap = {i: nome for i, nome in quiz.get("capitoli") or []}
    righe = [frase_hook(quiz)]
    meta = indice_meta(len(quiz["domande"]))
    sf = sfide(quiz, occupati=[indice_cta(quiz)])
    bo = bonus(quiz, occupati=[indice_cta(quiz)])
    for i, d in enumerate(quiz["domande"]):
        if i in bo: righe.append(frase_bonus(bo[i]))
        if i == meta and frase_meta(quiz): righe.append(frase_meta(quiz))
        if i in sf: righe.append(sf[i][2])
        if i in cap: righe.append(frase_livello_di(quiz, i, cap[i]))
        righe += [frase_domanda_di(d), frase_risposta_di(d)]
    righe += [frase_finale(quiz), frase_cta(quiz)]
    return [r for r in righe if r]


if config().get("lingua") == "en":      # canale inglese: stesse regole, frasi inglesi
    import lingua_en; lingua_en.applica(globals())


if __name__ == "__main__":
    if sys.argv[1:2] == ["--copione"]:
        # una frase per riga, riga vuota in mezzo: chi legge (o il TTS) fa la pausa.
        # Piu' quiz insieme (es. gli short) danno un copione solo; --mancanti tiene solo
        # le frasi non ancora registrate (negli short le domande ci sono gia')
        mancanti = "--mancanti" in sys.argv
        files = [f for f in sys.argv[2:] if f != "--mancanti"]
        righe = mancanti_o_tutte(files, mancanti)
        base = os.path.splitext(os.path.basename(files[0]))[0] + ("-mancanti" if mancanti else "")
        dest = os.path.join(ROOT, "out", f"{base}-copione.txt")
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        open(dest, "w", encoding="utf-8").write("\n\n".join(righe) + "\n")
        print(f"Copione: {dest}\n  {len(righe)} frasi, {sum(len(r) for r in righe)} caratteri")
        sys.exit(0)
    if not attiva(): sys.exit("Manca GEMINI_API_KEY (Google AI Studio -> Get API key).")
    p = di(" ".join(sys.argv[1:]) or "Benvenuti a Quiz Divertenti Italia! Siete pronti?")
    os.makedirs(os.path.join(ROOT, "out"), exist_ok=True)
    dest = os.path.join(ROOT, "out", "prova-voce.wav")
    import shutil; shutil.copy(os.path.join(ROOT, p), dest)
    print(f"Voce pronta: {dest}")
