#!/usr/bin/env python3
"""Rende pubblico all'ora stabilita un video gia' caricato NON IN ELENCO (regola di David, 16/12/2026).
Vale per Quiz Divertenti Italia (pubblicati.json) e Ultimate Panda Quiz (pubblicati-panda.json).

  python rendi_pubblico.py ID_VIDEO --prova     # mostra lo stato, non cambia niente
  python rendi_pubblico.py ID_VIDEO             # lo rende pubblico (se e' arrivata l'ora) e mette il commento se manca
Si puo' rilanciare: se e' gia' pubblico non fa danni. Prima dell'ora prevista si ferma."""
import argparse, datetime, json, os, sys, urllib.request

import commento_canale as C
import pubblica as P
from analizza_video import carica_env, ROOT

API = "https://www.googleapis.com/youtube/v3/videos"
MODIFICABILI = ("privacyStatus", "embeddable", "license", "publicStatsViewable", "selfDeclaredMadeForKids", "containsSyntheticMedia")


def stato(vid, token):
    it = json.load(urllib.request.urlopen(P.richiesta(f"{API}?part=snippet,status,processingDetails&id={vid}", token), timeout=60))["items"]
    if not it: sys.exit(f"FERMO: il video {vid} non si trova su YouTube.")
    return it[0]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("id"); ap.add_argument("--prova", action="store_true")
    a = ap.parse_args(); carica_env()
    for file, panda in (("pubblicati.json", False), ("pubblicati-panda.json", True)):
        reg = os.path.join(ROOT, file)
        v = next((x for x in json.load(open(reg, encoding="utf-8")) if x["id"] == a.id), None)
        if v: break
    else:
        sys.exit("FERMO: video non trovato nei registri.")
    if panda:
        import pubblica_panda; token = pubblica_panda.token_panda()[0]
    else:
        token = P.access_token()
    s = stato(a.id, token); st = s["status"]
    print(f"{s['snippet']['title']}\n{v['url']}\nSTATO {st['privacyStatus']}, elaborazione {st.get('uploadStatus')}, uscita prevista {v['uscita']}, "
          f"commento {'presente' if v.get('commento_id') else 'da mettere'}")
    if a.prova: return
    adesso = datetime.datetime.now(datetime.timezone.utc)
    if st["privacyStatus"] != "public":
        if "T" in v["uscita"] and adesso < datetime.datetime.fromisoformat(v["uscita"].replace("Z", "+00:00")):
            sys.exit("FERMO: non e' ancora l'ora prevista.")
        if st.get("uploadStatus") != "processed": sys.exit(f"FERMO: YouTube non ha finito di elaborarlo ({st}).")
        corpo = {"id": a.id, "status": {**{k: st[k] for k in MODIFICABILI if k in st}, "privacyStatus": "public"}}
        urllib.request.urlopen(P.richiesta(f"{API}?part=status", token, json.dumps(corpo).encode(), "PUT",
                                           {"Content-Type": "application/json; charset=UTF-8"}), timeout=60)
        if stato(a.id, token)["status"]["privacyStatus"] != "public": sys.exit("ERRORE: YouTube non lo ha reso pubblico.")
    C.aggiorna(reg, a.id, stato="pubblico")
    print("PUBBLICO:", v["url"])
    if v.get("commento") and not v.get("commento_id"): C.scrivi(reg, v, token)


if __name__ == "__main__":
    main()
