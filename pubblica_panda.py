"""Carica i video su Ultimate Panda Quiz (canale inglese). Chiave separata da quella dei quiz italiani,
nel file .env del PC (YT_PANDA_REFRESH_TOKEN). Si ferma se il canale collegato non e' Panda.

  python pubblica_panda.py --autorizza                              # una volta sola: apre il Chrome di Panda
  python pubblica_panda.py --controlla                              # dice su che canale e' collegato
  python pubblica_panda.py "<cartella del video>" --prova           # mostra i dati, non carica
  python pubblica_panda.py "<cartella>" --programma "2026-12-18 18:00"   # ora italiana
  python pubblica_panda.py "<cartella>" --non-in-elenco --uscita-prevista "2026-12-24 16:30"   # regola di David: poi rendi_pubblico.py
  python pubblica_panda.py "<cartella>" --non-in-elenco | --pubblico     # senza niente: privato

La cartella contiene VIDEO.mp4, copertina-A.jpg e TITOLO-DESCRIZIONE-TAG.txt (sezioni TITLE, DESCRIPTION, TAGS)."""
import argparse, datetime, json, os, re, subprocess, sys, urllib.request, webbrowser

import pubblica as P
import autorizza_youtube as A
from analizza_video import carica_env, ROOT

CANALE = "UCOuumkHiFMniVOZLFEaUMSw"          # Ultimate Panda Quiz
CHIAVE = "YT_PANDA_REFRESH_TOKEN"
P.REGISTRO = os.path.join(ROOT, "pubblicati-panda.json")


def apri_chrome_panda(url, *_, **__):
    """Apre il Chrome col profilo di Panda: il browser predefinito e' su un altro account."""
    dati = os.path.expandvars(r"%LOCALAPPDATA%\Google\Chrome\User Data\Local State")
    exe = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
    try:
        profili = json.load(open(dati, encoding="utf-8"))["profile"]["info_cache"]
        prof = next(k for k, v in profili.items() if "panda" in v.get("name", "").lower())
        subprocess.Popen([exe, f"--profile-directory={prof}", url]); return True
    except (OSError, KeyError, StopIteration):
        print("Profilo Chrome di Panda non trovato: apri tu l'indirizzo qui sopra nel Chrome di Panda."); return False


def canale_di(token):
    rq = P.richiesta("https://www.googleapis.com/youtube/v3/channels?part=snippet&mine=true", token)
    it = json.load(urllib.request.urlopen(rq, timeout=30)).get("items", [])
    return (it[0]["id"], it[0]["snippet"]["title"]) if it else ("", "(nessun canale)")


def token_panda():
    """Token del canale Panda, verificato sull'ID del canale."""
    if not os.environ.get(CHIAVE, "").strip():
        sys.exit("Panda non e' ancora collegato. Prima: python pubblica_panda.py --autorizza")
    os.environ["YT_REFRESH_TOKEN"] = os.environ[CHIAVE]      # solo in questo programma
    t = P.access_token()
    cid, nome = canale_di(t)
    if cid != CANALE: sys.exit(f"FERMO: il collegamento porta su '{nome}', non su Ultimate Panda Quiz.")
    return t, nome


def autorizza():
    cid, secret = os.environ.get("YT_CLIENT_ID"), os.environ.get("YT_CLIENT_SECRET")
    if not (cid and secret): sys.exit("Mancano YT_CLIENT_ID e YT_CLIENT_SECRET nel file .env")
    A.webbrowser.open = apri_chrome_panda
    refresh, access = A.flusso_browser(cid, secret)
    c, nome = canale_di(access)
    if c != CANALE: sys.exit(f"NON salvato: hai scelto '{nome}'. Rilancia e scegli Ultimate Panda Quiz.")
    A.salva_env({CHIAVE: refresh})
    print(f"COLLEGATO al canale: {nome}. Chiave salvata nel file .env, che resta sul PC.")


def testi(cartella):
    s = open(os.path.join(cartella, "TITOLO-DESCRIZIONE-TAG.txt"), encoding="utf-8-sig").read()
    sez = {}
    for pezzo in re.split(r"(?m)^={6,}\s*\n", s):
        nome, _, corpo = pezzo.partition("\n"); sez[nome.split("(")[0].strip().upper()] = corpo.strip()
    for k in ("TITLE", "DESCRIPTION", "TAGS"):
        if not sez.get(k): sys.exit(f"Nel file dei testi manca la sezione {k}.")
    titolo, desc = sez["TITLE"], sez["DESCRIPTION"]
    if "\n" in titolo or len(titolo) > 100: sys.exit("Titolo troppo lungo o su piu' righe.")
    if len(desc.encode("utf-8")) > 5000: sys.exit("Descrizione oltre 5000.")
    if re.search("[<>]", titolo + desc): sys.exit("YouTube rifiuta i caratteri < e >.")
    if "[VIDEO LINK]" in desc: sys.exit("Nella descrizione c'e' ancora [VIDEO LINK].")
    tag = [t.strip() for t in re.split(r"[,\n]", sez["TAGS"]) if t.strip()]
    while len(",".join(tag)) > 450: tag.pop()
    return dict(title=titolo, description=desc, tags=tag, categoryId="24", defaultLanguage="en", defaultAudioLanguage="en")


def commento_di(cartella):
    """Sezione COMMENT del file dei testi; se manca, un invito semplice. Il nome del canale sempre intero."""
    s = open(os.path.join(cartella, "TITOLO-DESCRIZIONE-TAG.txt"), encoding="utf-8-sig").read()
    for pezzo in re.split(r"(?m)^={6,}\s*\n", s):
        nome, _, corpo = pezzo.partition("\n")
        if nome.split("(")[0].strip().upper() == "COMMENT" and corpo.strip(): return corpo.strip()
    return "How many did you get right? Be honest! 🐼👇\n\n🔔 Subscribe to Ultimate Panda Quiz so you don't miss the next challenge!"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cartella", nargs="?")
    ap.add_argument("--autorizza", action="store_true"); ap.add_argument("--controlla", action="store_true")
    ap.add_argument("--copertina", default="copertina-A.jpg")
    g = ap.add_mutually_exclusive_group()
    g.add_argument("--programma"); g.add_argument("--pubblico", action="store_true"); g.add_argument("--non-in-elenco", action="store_true")
    ap.add_argument("--uscita-prevista", help="con --non-in-elenco: ora italiana in cui rendi_pubblico.py lo rendera' pubblico; il commento si mette subito")
    ap.add_argument("--prova", action="store_true"); ap.add_argument("--forza", action="store_true")
    a = ap.parse_args(); carica_env()
    if a.autorizza: return autorizza()
    if a.controlla: return print("PRONTO. Collegato a:", token_panda()[1])
    if not a.cartella: ap.error("manca la cartella del video")

    cart = os.path.abspath(a.cartella); nome = os.path.basename(cart)
    video, img = os.path.join(cart, "VIDEO.mp4"), os.path.join(cart, a.copertina)
    for f in (video, img):
        if not os.path.exists(f): sys.exit(f"Non trovato: {f}")
    meta = testi(cart)
    stato = {"privacyStatus": "public" if a.pubblico else "unlisted" if a.non_in_elenco else "private",
             "selfDeclaredMadeForKids": False, "embeddable": True}
    if a.programma: stato["publishAt"] = P.ora_utc(a.programma)
    print(f"CANALE  Ultimate Panda Quiz\nTITOLO  {meta['title']}\nUSCITA  {a.programma or stato['privacyStatus']}\n"
          f"VIDEO   {os.path.getsize(video)/1e6:.0f} MB\n\n{meta['description']}\n\nTAG  {', '.join(meta['tags'])}")
    commento = commento_di(cart)
    print(f"\nPRIMO COMMENTO (parte dopo l'uscita, con commento_canale.py)\n{commento}")
    if a.uscita_prevista and not a.non_in_elenco: sys.exit("--uscita-prevista va insieme a --non-in-elenco")
    prevista = P.ora_utc(a.uscita_prevista) if a.uscita_prevista else None
    if a.prova: return print("\n--prova: niente caricato.")
    prima = P.gia_pubblicato(nome)
    if prima and not a.forza: sys.exit(f"Gia' caricato il {prima['quando']}: {prima['url']}")
    token, _ = token_panda()
    v = P.carica(video, meta, stato, token); url = f"https://youtu.be/{v['id']}"
    print("CARICATO:", url)
    P.registra(dict(quiz=nome, id=v["id"], url=url, titolo=meta["title"], commento=commento,
                    uscita=prevista or stato.get("publishAt") or stato["privacyStatus"], quando=datetime.date.today().isoformat(),
                    **({"stato": "non in elenco"} if a.non_in_elenco else {})))
    if P.miniatura(v["id"], img, token): print("  miniatura caricata")
    if prevista:
        import commento_canale
        commento_canale.scrivi(P.REGISTRO, dict(id=v["id"], url=url, commento=commento), token)


if __name__ == "__main__":
    main()
