"""Foto vere per le domande bonus di un quiz.
Nel quiz, per ogni bonus: "foto_a" e "foto_b", con una di queste forme:
    "wiki | Totò"                        persone e luoghi reali (Wikimedia Commons, libere con citazione)
    "pexels | espresso coffee"                  oggetti, cibo, paesaggi (Pexels, ricerca in inglese)
    "web | https://.../foto.jpg | Nome sito"    personaggi di film e anime: indirizzo trovato con Google Immagini
"| 2" in fondo a wiki e pexels prende il secondo risultato.
Per vedere le alternative: python cerca_foto.py --prova "wiki | Totò" -> out/prova-foto.jpg, numerate.
Uso: python cerca_foto.py quiz/x.json   -> assets/bonus/<quiz>/, campi img_a/img_b e crediti nel quiz, provino da guardare SEMPRE."""
import io, json, os, re, sys, types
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
        visti.add(p["title"]); aut = re.sub("<[^>]+>", "", m.get("Artist", {}).get("value", "")).strip().split("\n")[0][:60] or "autore non indicato"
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
    for k, b in enumerate(d.get("bonus") or [], 1):
        for l in "ab":
            if not b.get("foto_"+l): continue
            try:
                url, autore, ua = trova(b["foto_"+l]); im = ImageOps.exif_transpose(Image.open(io.BytesIO(cm.scarica(url, ua)))).convert("RGB")
            except Exception as e: b.pop("img_"+l, None); print(f"[MANCA] {b[l]}: {b['foto_'+l]} ({type(e).__name__}) -> resta il nome scritto"); continue
            im.thumbnail((1600, 1600)); rel = f"assets/bonus/{nome}/{k}{l}.jpg"; im.save(os.path.join(ROOT, rel), quality=90)
            b["img_"+l] = rel; crediti.append(autore)
            c = Image.new("RGB", (480, 330)); c.paste(ImageOps.contain(im, (480, 300)), (0, 30)); ImageDraw.Draw(c).text((6, 8), f"{k}{l} {b[l]}", fill="yellow"); celle.append(c)
    if crediti: d.setdefault("youtube", {})["crediti_foto"] = "Foto: " + "; ".join(dict.fromkeys(crediti))
    json.dump(d, open(quiz, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    if celle:
        f = Image.new("RGB", (960, 330*((len(celle)+1)//2)))
        for i, c in enumerate(celle): f.paste(c, (i % 2*480, i//2*330))
        f.save(os.path.join(ROOT, "out", nome+"-provino-foto.jpg")); print(f"{len(celle)} foto. Guarda out/{nome}-provino-foto.jpg")

if __name__ == "__main__": prova(sys.argv[2]) if sys.argv[1] == "--prova" else main(sys.argv[1])
