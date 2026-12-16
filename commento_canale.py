#!/usr/bin/env python3
"""Primo commento del canale sotto ogni quiz lungo: domanda coinvolgente + invito a iscriversi (ordine di David, 16/12/2026).
Vale per Quiz Divertenti Italia e Ultimate Panda Quiz. Un video programmato e' privato fino all'uscita e YouTube non accetta commenti:
il testo si salva al caricamento (campo "commento" dei registri) e questo programma lo pubblica dopo l'uscita, una volta sola.

  python commento_canale.py --prova     # mostra cosa pubblicherebbe, non pubblica
  python commento_canale.py             # pubblica sui video usciti negli ultimi 3 giorni che non ce l'hanno
Fissare il commento in alto: solo a mano (YouTube non lo permette ai programmi)."""
import datetime, json, os, sys, urllib.error, urllib.request

import pubblica as P
from analizza_video import carica_env, ROOT

GIORNI = 3
API = "https://www.googleapis.com/youtube/v3/"


def italiano(quiz, brand):
    """youtube.commento_fisso del quiz; se manca, la domanda per i commenti piu' l'invito."""
    yt = quiz.get("youtube", {})
    if yt.get("commento_fisso"): return yt["commento_fisso"].strip()
    return (yt.get("commento_cta") or "Quante ne hai indovinate? Scrivi il tuo punteggio qui sotto! 👇") + \
        f"\n\n🔔 Iscriviti a Quiz Divertenti Italia per i prossimi quiz: {brand['iscriviti_link']}"


def in_attesa(registro, adesso):
    """Video usciti da poco, col testo pronto e senza commento."""
    out = []
    for v in registro:
        if not v.get("commento") or v.get("commento_id"): continue
        u = v["uscita"]
        quando = datetime.datetime.fromisoformat(u.replace("Z", "+00:00")) if u[:2] == "20" else \
            datetime.datetime.fromisoformat(v["quando"] + "T00:00:00+00:00")
        if quando <= adesso <= quando + datetime.timedelta(days=GIORNI + (u[:2] != "20")): out.append(v)
    return out


def aggiorna(file, vid, **campi):
    """Si rilegge il registro prima di scriverlo: un'altra chat puo' averci appena aggiunto un video."""
    reg = json.load(open(file, encoding="utf-8"))
    for x in reg:
        if x["id"] == vid: x.update(campi)
    json.dump(reg, open(file, "w", encoding="utf-8"), ensure_ascii=False, indent=2)


def scrivi(file, v, token):
    """Mette il commento sotto un video pubblico o non in elenco e lo segna nel registro. True se riuscito."""
    corpo = {"snippet": {"videoId": v["id"], "topLevelComment": {"snippet": {"textOriginal": v["commento"]}}}}
    try:
        r = json.load(urllib.request.urlopen(P.richiesta(API + "commentThreads?part=snippet", token, json.dumps(corpo).encode(), "POST",
                                                         {"Content-Type": "application/json; charset=UTF-8"}), timeout=60))
    except urllib.error.HTTPError as e:
        print(f"ERRORE sul commento di {v['url']}: {e.code} {e.read().decode()[:200]}"); return False
    aggiorna(file, v["id"], commento_id=r["id"])
    print(f"COMMENTO PUBBLICATO su {v['url']}. Da fissare a mano: aprilo, tre puntini, Fissa."); return True


def canale(nome, file, token, prova):
    P_REG = os.path.join(ROOT, file)
    if not os.path.exists(P_REG): return 0
    reg = json.load(open(P_REG, encoding="utf-8")); errori = 0
    attesa = in_attesa(reg, datetime.datetime.now(datetime.timezone.utc))
    if not attesa: print(f"{nome}: nessun commento da pubblicare"); return 0
    if prova:
        for v in attesa: print(f"{nome}: PROVA, {v['url']}\n{v['commento']}\n")
        return 0
    t = token()
    for v in attesa:
        stato = json.load(urllib.request.urlopen(P.richiesta(f"{API}videos?part=status&id={v['id']}", t), timeout=60))["items"]
        if not stato or stato[0]["status"]["privacyStatus"] != "public": print(f"{nome}: {v['url']} non ancora pubblico"); continue
        if not scrivi(P_REG, v, t): errori += 1
    return errori


if __name__ == "__main__":
    carica_env(); prova = "--prova" in sys.argv
    err = canale("Quiz Divertenti Italia", "pubblicati.json", P.access_token, prova)
    def panda():
        import pubblica_panda; return pubblica_panda.token_panda()[0]
    sys.exit(1 if err + canale("Ultimate Panda Quiz", "pubblicati-panda.json", panda, prova) else 0)
