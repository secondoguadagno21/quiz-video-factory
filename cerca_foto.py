"""Foto vere per le domande bonus di un quiz.
Nel quiz, per ogni bonus: "foto_a" e "foto_b", con una di queste forme:
    "wiki | Totò"                        persone e luoghi reali (Wikimedia Commons, libere con citazione)
    "pexels | espresso coffee"                  oggetti, cibo, paesaggi (Pexels, ricerca in inglese)
    "web | https://.../foto.jpg | Nome sito"    personaggi di film e anime: indirizzo trovato con Google Immagini
Per ogni domanda, facoltativi: "foto_domanda" (si vede mentre si gioca: non deve svelare la risposta) e "foto_risposta"
(il personaggio, il luogo o la cosa, accanto alla risposta giusta) -> img_domanda / img_risposta. Se non cambiano non si riscaricano.
"| 2" in fondo a wiki e pexels prende il secondo risultato.
Per vedere le alternative: python cerca_foto.py --prova "wiki | Totò" -> out/prova-foto.jpg, numerate.
Uso: python cerca_foto.py quiz/x.json   -> assets/bonus/<quiz>/, campi img_a/img_b e crediti nel quiz, provino da guardare SEMPRE."""
import html, io, json, os, re, sys, types
from PIL import Image, ImageDraw, ImageOps
ROOT = os.path.dirname(os.path.abspath(__file__))
# le ricerche sono quelle del canale notizie: si caricano solo le funzioni, senza far partire quel programma
cm = types.ModuleType("cerca_media"); _p = os.path.join(ROOT, "..", "notizie-video-factory", "scripts", "cerca_media.py")
with open(_p, encoding="utf-8") as _f: exec(compile(re.sub(r"(?m)^main\(\)\s*$", "", _f.read()), _p, "exec"), cm.__dict__)

VIA = re.compile(r"tomb|grave|cappella|cimiter|cemeter|lapide|sepol|funeral|targa|plaque|statua|statue|busto|bust\b|firma|signature|autograf|monument", re.I)
def api(sito, **k):
    """Wikimedia risponde spesso "troppo occupato": non vuol dire nessuna foto, si riprova."""
    u = f"https://{sito}/w/api.php?" + cm.urllib.parse.urlencode(dict(action="query", format="json", **k))
    for n in range(6):
        r = json.loads(cm.scarica(u))
        if "error" not in r: return r.get("query", {}).get("pages", {})
        cm.time.sleep(3*(n+1))
    raise RuntimeError("Wikimedia occupato: riprovare fra poco")

def wiki(q):
    """"wiki | Totò": prima il ritratto della pagina Wikipedia con quel nome esatto, poi la ricerca su Wikimedia Commons.
    Accetta anche i ritratti d'epoca piccoli (da 400 px: il riquadro e' 776x480), scarta tombe, statue, targhe e firme."""
    info = dict(prop="imageinfo", iiprop="url|size|extmetadata", iiurlwidth=1280)
    nomi = [p["pageimage"] for p in api("it.wikipedia.org", titles=q, redirects=1, prop="pageimages", piprop="name", pilicense="any").values() if p.get("pageimage")]
    pagine = [p for n in nomi for p in api("it.wikipedia.org", titles="File:"+n, **info).values() if "imageinfo" in p]
    try: pagine += sorted(api("commons.wikimedia.org", generator="search", gsrsearch="filetype:bitmap "+q, gsrnamespace=6, gsrlimit=30, **info).values(), key=lambda x: x["index"])
    except RuntimeError as e:
        if not pagine: raise
        print(f"  {e}: solo il ritratto di Wikipedia")
    out, visti = [], set()
    for p in pagine:
        i = p["imageinfo"][0]; m = i["extmetadata"]; lic = m.get("LicenseShortName", {}).get("value", "")
        if p["title"] in visti or min(i["width"], i["height"]) < 400 or not lic.lower().startswith(cm.LICENZE_OK) or VIA.search(p["title"]): continue
        visti.add(p["title"]); aut = html.unescape(re.sub("<[^>]+>", "", m.get("Artist", {}).get("value", ""))).strip().split("\n")[0][:60] or "autore non indicato"
        out.append((i["thumburl"], f"{aut} / Wikimedia Commons ({lic}, modificata)", i["descriptionurl"], "jpg"))
    return out

def prova(voce):
    """Le prime 12 foto di una ricerca, numerate: si guarda out/prova-foto.jpg e si mette il numero in fondo alla voce."""
    tipo, q = [x.strip() for x in voce.split("|")][:2]; f = Image.new("RGB", (1600, 960))
    for k, r in enumerate((wiki(q) if tipo == "wiki" else cm.pexels("foto", q))[:12]):
        try: im = ImageOps.contain(Image.open(io.BytesIO(cm.scarica(r[0]))).convert("RGB"), (390, 290))
        except Exception as e: print(k+1, "non scaricata:", e); continue
        f.paste(im, (k % 4*400, k//4*320+25)); ImageDraw.Draw(f).text((k % 4*400+4, k//4*320+5), str(k+1), fill="yellow"); print(k+1, r[2])
    f.save(os.path.join(ROOT, "out", "prova-foto.jpg")); print("Guarda out/prova-foto.jpg")

def trova(voce):
    p = [x.strip() for x in voce.split("|")]; tipo = p[0].lower()
    if tipo == "web": return p[1], p[2] if len(p) > 2 else p[1].split("/")[2], {"User-Agent": "Mozilla/5.0"}
    ris = wiki(p[1]) if tipo == "wiki" else cm.pexels("foto", p[1])
    url, autore, _, _ = ris[int(p[2])-1 if len(p) > 2 else 0]; return url, autore, None

def main(quiz):
    d = json.load(open(quiz, encoding="utf-8")); nome = os.path.splitext(os.path.basename(quiz))[0]
    cart = os.path.join(ROOT, "assets", "bonus", nome); os.makedirs(cart, exist_ok=True); crediti, celle = [], []
    reg = os.path.join(cart, "_fonti.json"); fonti = json.load(open(reg, encoding="utf-8")) if os.path.exists(reg) else {}
    posti = [(b, "foto_"+l, "img_"+l, f"{k}{l}", b[l]) for k, b in enumerate(d.get("bonus") or [], 1) for l in "ab"]
    posti += [(q, "foto_"+t, "img_"+t, f"d{k:02d}{t[0]}", q["q"] if t == "domanda" else q["opzioni"][q["giusta"]])
              for k, q in enumerate(d["domande"], 1) for t in ("domanda", "risposta")]
    for o, campo, img, sigla, titolo in posti:
        if not o.get(campo): o.pop(img, None) if campo in ("foto_domanda", "foto_risposta") else None; continue
        rel = f"assets/bonus/{nome}/{sigla}.jpg"; p = os.path.join(ROOT, rel)
        if fonti.get(sigla, [None])[0] == o[campo] and os.path.exists(p): autore = fonti[sigla][1]
        else:
            try:
                url, autore, ua = trova(o[campo]); im = ImageOps.exif_transpose(Image.open(io.BytesIO(cm.scarica(url, ua)))).convert("RGB")
            except Exception as e: o.pop(img, None); print(f"[MANCA] {sigla} {titolo}: {o[campo]} ({type(e).__name__}) -> senza foto"); continue
            im.thumbnail((1600, 1600)); im.save(p, quality=90); fonti[sigla] = [o[campo], autore]
            json.dump(fonti, open(reg, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        o[img] = rel; crediti.append(autore)
        c = Image.new("RGB", (480, 330)); c.paste(ImageOps.contain(Image.open(p), (480, 300)), (0, 30))
        ImageDraw.Draw(c).text((6, 8), f"{sigla} {titolo}"[:75], fill="yellow"); celle.append(c)
    if crediti:                                                          # i nomi di Pexels tutti insieme: la descrizione ha 5000 caratteri
        u = list(dict.fromkeys(crediti)); px = [x[:-9] for x in u if x.endswith(" / Pexels")]
        d.setdefault("youtube", {})["crediti_foto"] = "Foto: " + "; ".join([x for x in u if not x.endswith(" / Pexels")] + (["Pexels: " + ", ".join(px)] if px else []))
    json.dump(d, open(quiz, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    if celle:
        n = 2 if len(celle) < 9 else 5; f = Image.new("RGB", (480*n, 330*-(-len(celle)//n)))
        for i, c in enumerate(celle): f.paste(c, (i % n*480, i//n*330))
        f.save(os.path.join(ROOT, "out", nome+"-provino-foto.jpg")); print(f"{len(celle)} foto. Guarda out/{nome}-provino-foto.jpg")

if __name__ == "__main__": prova(sys.argv[2]) if sys.argv[1] == "--prova" else main(sys.argv[1])
