#!/usr/bin/env python3
"""
Quiz Video Factory - motore di render (brand Quiz Divertenti Italia)
  python3 build.py quiz/divertenti-italia.json                  # reel verticale
  python3 build.py quiz/cibo.json --formato youtube             # 16:9 lungo
  python3 build.py quiz/cibo.json --formato youtube --max 85    # ~20 minuti

Le grafiche ufficiali (intro, transizione, barra, CTA, outro, logo, effetti, musica,
sfondi) sono elencate in brand.json -> "risorse". Se un file manca, il motore usa
la versione generata, cosi' un video esce sempre.
"""
import json, os, re, subprocess, sys, textwrap, shutil, argparse, time
import grafica, voce, schermate

ROOT = os.path.dirname(os.path.abspath(__file__))
REL  = os.environ.get("QDI_TMP", ".tmp")   # QDI_TMP=.tmp_x: due montaggi insieme senza cancellarsi i pezzi
TMP  = os.path.join(ROOT, REL)
# i filtri ffmpeg vedono solo percorsi relativi: su Windows
# "C:/..." ha i due punti, che per ffmpeg separano le opzioni
AUDIO_EXT = (".mp3", ".m4a", ".wav", ".aac", ".ogg")
REG_MUSICA = os.path.join(ROOT, "musica-usata.json")

# archivio unico della musica (solo sul PC: nel cloud manca e si usano i brani del progetto)
sys.path.append(os.path.join(os.path.dirname(ROOT), "00 MUSICA"))
try: import musica as archivio
except ImportError: archivio = None


def sh(args):
    r = subprocess.run(args, capture_output=True, text=True, cwd=ROOT)
    if r.returncode != 0:
        print("FFMPEG ERRORE:\n" + r.stderr[-2500:], file=sys.stderr)
        sys.exit(1)
    return r

def ffmpeg(*args):
    return sh(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", *args])

def durata(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                          "-of", "csv=p=0", path], capture_output=True, text=True, cwd=ROOT).stdout
    try: return float(out.strip())
    except ValueError: return 0.0

def inviluppo(dur, vol, zitto, basso, parlato, out, passo=100):
    """Traccia di guadagno della musica (100 valori al secondo): 0 dove c'e' una clip QDI
    con il suo audio, -65% sulle transizioni, -70% sotto la voce con rampe di 0,2 s in
    entrata e 0,35 s in uscita."""
    import array, wave
    n = int(dur * passo) + 2
    z, at, pv = [0.0] * n, [0.0] * n, [0.0] * n
    for s, e in zitto:
        for i in range(max(0, int(s * passo)), min(n, int(e * passo) + 1)): z[i] = 1
    for s, e in basso:
        for i in range(max(0, int(s * passo)), min(n, int(e * passo) + 1)): at[i] = 1
    for s, e in parlato:
        for i in range(max(0, int((s - 0.2) * passo)), min(n, int((e + 0.35) * passo) + 2)):
            t = i / passo
            pv[i] = max(pv[i], min(1, max(0, (t - s + 0.2) / 0.2)) * min(1, max(0, (e + 0.35 - t) / 0.35)))
    g = array.array("h", (int(32767 * vol * (1 - z[i]) * (1 - 0.65 * at[i]) * (1 - 0.7 * pv[i]))
                          for i in range(n)))
    with wave.open(out, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(passo); w.writeframes(g.tobytes())

def ha_audio(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries",
                          "stream=index", "-of", "csv=p=0", path], capture_output=True, text=True, cwd=ROOT).stdout
    return bool(out.strip())

def txtfile(name, content):
    """Testi su file: cosi' accenti, apostrofi e virgole italiane non rompono drawtext."""
    p = os.path.join(TMP, name)
    with open(p, "w", encoding="utf-8") as f:
        f.write(content)
    return f"{REL}/{name}"

def wrap(s, width):
    return textwrap.wrap(s, width=width) or [""]

def mmss(s):
    s = int(round(s)); return f"{s//60}:{s%60:02d}"


class Factory:
    def __init__(self, brand, formato, rotazione=0):
        self.b = brand
        fm = brand["formati"][formato]
        self.nome_formato = formato
        self.W, self.H, self.FPS = fm["w"], fm["h"], fm["fps"]
        self.layout = fm["layout"]
        self.tempi  = fm["tempi"]
        self.clip_brand = fm.get("clip_brand", False)
        self.crf    = brand["video"]["crf"]
        self.preset = brand["video"]["preset"]
        self.c = brand["colori"]
        self.f = {k: p.replace("\\", "/") for k, p in brand["font"].items()}
        for k, p in self.f.items():
            if not os.path.exists(os.path.join(ROOT, p)):
                sys.exit(f"Font mancante per '{k}': {p}")
        # domande a tutto schermo nel 16:9: "domande_grandi" in brand.json (o QDI_GRANDI=1 per una prova)
        self.grandi = self.layout == "griglia" and bool(fm.get("domande_grandi") or os.environ.get("QDI_GRANDI"))
        self.G = self._geometria()
        self.rot = rotazione
        # risorse ufficiali: solo quelle che esistono davvero
        R = brand.get("risorse", {})
        ok = lambda p: p if p and os.path.exists(os.path.join(ROOT, p)) else None
        self.R = {k: ok(R.get(k)) for k in ("intro", "transizione", "cta", "outro",
                                             "barra", "logo", "mascotte")}
        self.logo_crop = R.get("logo_ritaglio")
        self.sfx = {k: ok(v) for k, v in R.get("sfx", {}).items()}
        self.sfondi_dir = ok(R.get("sfondi"))
        self.barra_len = durata(self.R["barra"]) if self.R["barra"] else 0
        # linea del tempo: serve per i capitoli e per abbassare la musica sulle clip
        self.clock, self.capitoli, self.silenzio, self.attenua = 0.0, [], [], []
        self.solo_registrate = False
        self.parlato = []      # (inizio, fine) di ogni frase della voce: li' la musica scende
        self.voce = voce.attiva()

    def _geometria(self):
        """Misure calcolate sul formato: niente numeri magici copiati a mano."""
        W, H = self.W, self.H
        if self.grandi:                              # 16:9 a tutto schermo: si legge anche dal telefono
            cw, ch = int(W*0.468), int(H*0.168)
            gx, gy = int(W*0.016), int(H*0.026)
            x0 = (W - (cw*2 + gx)) // 2
            bw = int(W*0.70)
            return dict(
                badge=(0, 0, 0, 0), badge_fs=int(H*0.05), q_y=int(H*0.03), q_fs=int(H*0.135), q_larg=0.77, q_alt=0.30,
                card=(cw, ch), gap=(gx, gy), opt_x0=x0, opt_y0=int(H*0.352), lab_w=int(cw*0.115), opt_fs=int(H*0.09),
                lab_fs=int(H*0.09), cd_y=int(H*0.80), cd_fs=int(H*0.145),
                ok_y=int(H*0.745), ok_fs=int(H*0.125), ok_alt=0.225,
                tit_fs=int(H*0.15), sub_fs=int(H*0.095), intro_y=0.10,
                barra=(x0, int(H*0.80), cw*2 + gx, int(H*0.03)), barra_qdi=((W-bw)//2, int(H*0.722), bw),
                logo=(int(H*0.185), int(H*0.025)), masc_h=int(H*0.33),
                badge_d=int(H*0.165), badge_xy=(int(W*0.02), int(H*0.035)),
            )
        if self.layout == "griglia":                 # 16:9 YouTube, opzioni 2x2
            cw, ch = int(W*0.435), int(H*0.125)
            gx, gy = int(W*0.021), int(H*0.037)
            x0 = (W - (cw*2 + gx)) // 2
            bw = int(W*0.62)
            return dict(
                badge=(int(W*0.042), int(H*0.055), int(W*0.20), int(H*0.065)),
                badge_fs=int(H*0.042), q_y=int(H*0.17), q_fs=int(H*0.092), q_larg=0.90, q_alt=0.235,
                card=(cw, ch), gap=(gx, gy), opt_x0=x0,
                opt_y0=int(H*0.42), lab_w=int(cw*0.115), opt_fs=int(H*0.058),
                lab_fs=int(H*0.068), cd_y=int(H*0.80), cd_fs=int(H*0.145),
                ok_y=int(H*0.83), ok_fs=int(H*0.072), ok_alt=0.15,
                tit_fs=int(H*0.105), sub_fs=int(H*0.072),
                barra=(x0, int(H*0.735), cw*2 + gx, int(H*0.024)),     # barra generata
                barra_qdi=((W-bw)//2, int(H*0.725), bw),                # barra ufficiale
                logo=(int(H*0.15), int(H*0.025)), masc_h=int(H*0.26),
                badge_d=int(H*0.13), badge_xy=(int(W*0.025), int(H*0.03)),
            )
        # 9:16 reel, opzioni in colonna. Testi grandi: il pubblico ha 50-60 anni e guarda dal
        # telefono. La spiegazione sta sopra la zona in basso coperta dai testi di Shorts
        cw, ch = W - int(W*0.10), int(H*0.078)
        bw = int(W*0.93)
        return dict(
            badge=(int(W*0.055), int(H*0.104), int(W*0.333), int(H*0.047)),
            badge_fs=int(H*0.032), q_y=int(H*0.175), q_fs=int(H*0.052), q_larg=0.92, q_alt=0.17,
            card=(cw, ch), gap=(0, int(H*0.011)),
            opt_x0=int(W*0.05), opt_y0=int(H*0.355), lab_w=int(W*0.12),
            opt_fs=int(H*0.046), lab_fs=int(H*0.052), cd_y=int(H*0.828),
            cd_fs=int(H*0.088), ok_y=int(H*0.74), ok_fs=int(H*0.046), ok_alt=0.12,
            tit_fs=int(H*0.075), sub_fs=int(H*0.050),
            barra=(int(W*0.065), int(H*0.745), cw, int(H*0.014)),
            barra_qdi=((W-bw)//2, int(H*0.725), bw),
            logo=(int(H*0.085), int(H*0.02)), masc_h=int(H*0.14),
            badge_d=int(H*0.08), badge_xy=(int(W*0.05), int(H*0.075)),
        )

    # ---------- utilita' di disegno ----------
    def adatta(self, testo, chiave, size, larg, alt):
        """Righe e corpo perche' il testo stia in un riquadro (larg e alt in parti di schermo)."""
        return grafica.riquadro(testo, self.f[chiave], size, self.W * larg, self.H * alt)

    def geo_foto(self, soluzione=False):
        """Misure delle scene con la foto (16:9): foto a sinistra, a destra le 4 risposte in colonna o quella giusta."""
        W, H, G = self.W, self.H, self.G
        m = G["opt_x0"]; fw, fh = int(W*0.465), int(H*0.625); x = m + fw + int(W*0.016); w = W - m - x
        return dict(G, foto=(m, int(H*0.345), fw, fh), card=(w, int(H*(0.165 if soluzione else 0.103))), gap=(0, int(H*0.012)),
                    opt_x0=x, opt_y0=int(H*(0.36 if soluzione else 0.345)), cols=1, barra_qdi=(x, int(H*0.80), w))

    def png_foto(self, tag, src):
        x, y, w, h = self.G["foto"]; nome = f"foto_{tag}.png"
        pad = grafica.foto(os.path.join(ROOT, src), w, h, self.c, os.path.join(TMP, nome))
        return (f"{REL}/{nome}", x - pad, y - pad)

    def con_foto(self, src):
        return bool(src) and self.grandi and os.path.exists(os.path.join(ROOT, src))

    def righe(self, tag, lines, font, size, color, y0, lh, bordo=0, cx="w/2"):
        """Un drawtext per riga: solo cosi' ogni riga e' davvero centrata."""
        out = []
        b = f":borderw={bordo}:bordercolor=black@0.6" if bordo else ""
        for i, ln in enumerate(lines):
            tf = txtfile(f"{tag}_{i}.txt", ln)
            # expansion=none: un "78%" nel testo e' testo, non un comando di drawtext
            out.append(f"drawtext=fontfile='{font}':textfile='{tf}':expansion=none:fontsize={size}"
                       f":fontcolor={color}{b}:y_align=font:x={cx}-tw/2:y={y0 + i*lh}")
        return out

    def opzioni(self, tag, opzioni, giusta=None):
        """Le card delle risposte. giusta=None -> tutte neutre."""
        G, c, f = self.G, self.c, self.f
        cw, ch = G["card"]; gx, gy = G["gap"]
        cols = 2 if self.layout == "griglia" else 1
        vf = []
        for i, op in enumerate(opzioni):
            r, col = divmod(i, cols)
            x = G["opt_x0"] + col*(cw + gx)
            y = G["opt_y0"] + r*(ch + gy)
            if giusta is None:
                box, tcol, lcol = f"{c['card']}@0.97", c["card_testo"], c["card_testo"]
            elif i == giusta:
                box, tcol, lcol = c["giusta"], c["testo"], c["testo"]
            else:
                box, tcol, lcol = f"{c['card']}@0.28", f"{c['testo']}@0.5", f"{c['testo']}@0.5"
            sh_ = max(4, ch//14)                       # ombra: stacca le card dallo sfondo
            vf.append(f"drawbox=x={x+sh_}:y={y+sh_}:w={cw}:h={ch}:color=black@0.25:t=fill")
            vf.append(f"drawbox=x={x}:y={y}:w={cw}:h={ch}:color={box}:t=fill")
            if giusta is None:
                vf.append(f"drawbox=x={x}:y={y}:w={G['lab_w']}:h={ch}:color={c['accento']}:t=fill")
            tl = txtfile(f"{tag}L{i}.txt", "ABCD"[i])
            to = txtfile(f"{tag}T{i}.txt", op)
            vf.append(f"drawtext=fontfile='{f['opzioni']}':textfile='{tl}':expansion=none"
                      f":fontsize={G['lab_fs']}:fontcolor={lcol}"
                      f":x={x + G['lab_w']//2}-tw/2:y={y + (ch-G['lab_fs'])//2 - int(ch*0.06)}")
            vf.append(f"drawtext=fontfile='{f['opzioni']}':textfile='{to}':expansion=none"
                      f":fontsize={G['opt_fs']}:fontcolor={tcol}"
                      f":x={x + G['lab_w'] + int(cw*0.04)}:y={y + (ch-G['opt_fs'])//2 - int(ch*0.06)}")
        return vf

    def parla(self, testo):
        """(percorso_wav, durata) oppure (None, 0) se la voce non e' attiva."""
        if not self.voce or not testo: return None, 0.0
        # negli short la voce e' solo quella registrata (Kira): una frase che manca resta
        # muta invece di uscire con un'altra voce da Gemini
        if self.solo_registrate and not voce.registrata(testo): return None, 0.0
        p = voce.di(testo)
        return p, durata(p)

    def png_badge(self, n):
        d = self.G["badge_d"]
        out = os.path.join(TMP, f"badge{n}.png")
        if not os.path.exists(out): grafica.badge(n, d, self.c, self.f, out)
        pad = d // 8
        return (f"{REL}/badge{n}.png", self.G["badge_xy"][0] - pad, self.G["badge_xy"][1] - pad)

    def png_card(self, tag, i, testo, stato, corpo=None):
        G = self.G
        cw, ch = G["card"]; gx, gy = G["gap"]
        cols = G.get("cols") or (2 if self.layout == "griglia" else 1)
        r, col = divmod(i, cols)
        x = G["opt_x0"] + col*(cw + gx); y = G["opt_y0"] + r*(ch + gy)
        nome = f"card_{tag}_{i}_{stato}.png"
        _, pad = grafica.card(cw, ch, "ABCD"[i], testo, stato, self.c, self.f, os.path.join(TMP, nome), corpo)
        return (f"{REL}/{nome}", x - pad, y - pad)

    def corpo(self, opzioni):
        return grafica.corpo_card(opzioni, *self.G["card"], self.f["opzioni"]) if self.grandi else None

    # ---------- sfondo ----------
    def make_bg(self):
        """Sfumatura blu del brand; se c'e' uno sfondo animato QDI (punti interrogativi)
        lo stampa sopra in trasparenza e lo mette in loop continuo tra uno spezzone e l'altro."""
        self.bgpng = f"{REL}/bg.png"
        a = int(self.c["sfondo_bottom"], 16); b = int(self.c["sfondo_top"], 16)
        ch = lambda v, sh: (v >> sh) & 255
        expr = lambda sh: f"{ch(a,sh)}+({ch(b,sh)}-{ch(a,sh)})*Y/(H-1)"
        ffmpeg("-f", "lavfi", "-i",
               f"color=c=black:s={self.W}x{self.H}:d=1,format=rgb24,"
               f"geq=r='{expr(16)}':g='{expr(8)}':b='{expr(0)}'", "-frames:v", "1", self.bgpng)
        self.bgvid, self.bglen = None, 0
        sf = sorted(x for x in os.listdir(os.path.join(ROOT, self.sfondi_dir))
                    if x.lower().endswith((".mp4", ".mov"))) if self.sfondi_dir else []
        if sf:
            src = f"{self.sfondi_dir}/{sf[self.rot % len(sf)]}"
            self.bgvid = f"{REL}/bg.mp4"
            ffmpeg("-loop", "1", "-i", self.bgpng, "-i", src, "-filter_complex",
                   f"[1:v]scale={self.W}:{self.H}:force_original_aspect_ratio=increase,"
                   f"crop={self.W}:{self.H},fps={self.FPS},format=gbrp[s];"
                   f"[0:v]fps={self.FPS},format=gbrp[g];"
                   f"[g][s]blend=all_mode=multiply:shortest=1,format=yuv420p",
                   "-an", "-c:v", "libx264", "-preset", self.preset, "-crf", "18",
                   "-g", str(self.FPS), self.bgvid)
            self.bglen = durata(self.bgvid)
            print(f"  sfondo: {sf[self.rot % len(sf)]}")
        return self.bgpng

    # ---------- audio degli spezzoni ----------
    def suoni(self, nome, dur, eventi):
        """eventi = [(tipo_sfx, secondo)]. Usa gli effetti QDI; se mancano, un bip sintetico."""
        bip = {"domanda": 700, "tick": 880, "giusta": 1180, "livello": 520}
        args, parti = [], []
        for i, (tipo, t) in enumerate(eventi):
            if tipo.startswith("voce:"):                     # frase della voce narrante
                args += ["-i", tipo[5:]]; vol = 1.6
                # suoni() si chiama subito prima di render(): self.clock e' l'inizio dello spezzone
                self.parlato.append((self.clock + t, self.clock + t + durata(tipo[5:])))
            else:
                f = self.sfx.get(tipo)
                if f: args += ["-i", f]
                else: args += ["-f", "lavfi", "-i", f"sine=frequency={bip[tipo]}:duration=0.12"]
                vol = 0.55 if tipo == "tick" else 0.9
            ms = int(t*1000)
            parti.append(f"[{i}:a]aresample=44100,aformat=channel_layouts=stereo,"
                         f"volume={vol},adelay={ms}|{ms}[e{i}]")
        out = f"{REL}/{nome}.wav"
        if not eventi:
            ffmpeg("-f", "lavfi", "-i", f"anullsrc=r=44100:cl=stereo:d={dur}", out); return out
        mix = "".join(f"[e{i}]" for i in range(len(eventi)))
        ffmpeg(*args, "-filter_complex",
               ";".join(parti) + f";{mix}amix=inputs={len(eventi)}:duration=longest:normalize=0,"
               f"apad=whole_dur={dur},atrim=0:{dur}", "-ar", "44100", "-ac", "2", out)
        return out

    # ---------- render di uno spezzone grafico ----------
    def png_raggi(self):
        out = os.path.join(TMP, "raggi.png")
        if not os.path.exists(out): grafica.raggi(int(self.H*1.5), grafica.rgb(self.c["accento"]), out)
        return f"{REL}/raggi.png"

    def seq_coriandoli(self):
        """Sequenza unica per tutto il video: si riusa a ogni risposta giusta."""
        w, h = int(self.W*0.5), int(self.H*0.62)
        pat = os.path.join(TMP, "cor_%02d.png")
        if not os.path.exists(pat % 0):
            col = [grafica.rgb(self.c[k]) for k in ("accento", "giusta", "card")] + [grafica.rgb("4FC3FF")]
            grafica.coriandoli(w, h, col, 36, pat)
        return f"{REL}/cor_%02d.png", w, h

    def anima(self, livello, curva, tag):
        """(png, x, y) -> (sequenza, x, y): la grafica entra con un rimbalzo."""
        path, x, y = livello
        pat = os.path.join(TMP, f"{tag}_%02d.png")
        dx, dy = grafica.sequenza_scala(os.path.join(ROOT, path), curva, pat)
        return (f"{REL}/{tag}_%02d.png", x - dx, y - dy)

    def render(self, name, dur, vfilters, audio=None, barra=False, logo=True, mascotte=None, livelli=(),
               raggi=False, sfondo=None, tinta=0):
        out = f"{REL}/{name}"
        chain = ",".join(vfilters) if vfilters else "null"
        if tinta and not sfondo:    # solo lo sfondo cambia colore: card, logo e barra restano QDI
            chain = f"hue=h={tinta},{chain}"
        args = []
        if sfondo:          # sfondo dedicato (cartelli livello)
            args += ["-loop", "1", "-t", f"{dur}", "-i", sfondo]
        elif self.bgvid:    # lo sfondo animato riparte da dove era arrivato: nessuno scatto
            args += ["-stream_loop", "-1", "-ss", f"{self.clock % self.bglen:.3f}",
                     "-t", f"{dur}", "-i", self.bgvid]
        else:
            args += ["-loop", "1", "-t", f"{dur}", "-i", self.bgpng]
        args += ["-i", audio] if audio else ["-f", "lavfi", "-i", f"anullsrc=r=44100:cl=stereo:d={dur}"]
        n = 2
        if raggi:           # raggi di luce che girano lenti, sotto i testi
            args += ["-loop", "1", "-t", f"{dur}", "-i", self.png_raggi()]
            fc = [f"[{n}:v]format=rgba,rotate=a='t*0.35':c=none:ow=iw:oh=ih[rg];"
                  f"[0:v][rg]overlay=(W-w)/2:(H-h)/2[b0];[b0]{chain}[v0]"]
            n += 1
        else:
            fc = [f"[0:v]{chain}[v0]"]
        cur = "v0"
        for path, x, y, comparsa in livelli:               # grafiche PNG (badge, card)
            if "%" in path:                                # sequenza animata (rimbalzo, coriandoli)
                args += ["-framerate", str(self.FPS), "-i", path]
                fc.append(f"[{n}:v]format=rgba,setpts=PTS+{comparsa or 0:.3f}/TB[g{n}];"
                          f"[{cur}][g{n}]overlay={x}:{y}:eof_action=repeat[v{n}]")
            else:
                args += ["-loop", "1", "-t", f"{dur}", "-i", path]
                fade = f"format=rgba,fade=t=in:st={comparsa:.2f}:d=0.18:alpha=1," if comparsa else ""
                fc.append(f"[{n}:v]{fade}null[g{n}];[{cur}][g{n}]overlay={x}:{y}[v{n}]")
            cur, n = f"v{n}", n+1
        if logo and self.R["logo"]:                         # icona QDI in alto a destra
            lh, ly = self.G["logo"]
            cr = self.logo_crop
            crop = f"crop={cr[0]}:{cr[1]}:{cr[2]}:{cr[3]}," if cr else ""
            args += ["-loop", "1", "-t", f"{dur}", "-i", self.R["logo"]]
            fc.append(f"[{n}:v]{crop}scale=-1:{lh}[lg];[{cur}][lg]overlay=W-w-{int(self.W*0.025)}:{ly}[v{n}]")
            cur, n = f"v{n}", n+1
        if mascotte and self.R["mascotte"]:
            mh, my = mascotte
            args += ["-loop", "1", "-t", f"{dur}", "-i", self.R["mascotte"]]
            fc.append(f"[{n}:v]scale=-1:{mh}[ms];[{cur}][ms]overlay=(W-w)/2:{my}[v{n}]")
            cur, n = f"v{n}", n+1
        if barra and self.R["barra"]:                       # barra ufficiale QDI, ultimi 5 s
            bx, by, bw = self.G["barra_qdi"]
            start = max(0.0, dur - self.barra_len)
            vel = min(1.0, dur / self.barra_len)              # se la domanda e' piu' corta
            args += ["-i", self.R["barra"]]
            fc.append(f"[{n}:v]scale={bw}:-1,setpts=PTS*{vel:.4f}+{start:.3f}/TB[br];"
                      f"[{cur}][br]overlay={bx}:{by}:eof_action=pass[v{n}]")
            cur, n = f"v{n}", n+1
        elif barra:                                         # ripiego: barra generata
            bx, by, bw, bh = self.G["barra"]
            trk = self.c.get("barra_traccia", "0x2A3A80")
            fc.append(f"color=c={trk}:s={bw}x{bh}:r={self.FPS}:d={dur}[trk];"
                      f"color=c={self.c['accento']}:s={bw}x{bh}:r={self.FPS}:d={dur}[pie];"
                      f"[trk][pie]overlay=x='-{bw}*t/{dur}':y=0:eval=frame[bar];"
                      f"[{cur}][bar]overlay={bx}:{by}:shortest=1[vb]")
            cur = "vb"
        fc.append(f"[{cur}]format=yuv420p[v]")
        ffmpeg(*args, "-filter_complex", ";".join(fc),
               "-map", "[v]", "-map", "1:a", "-t", f"{dur}", "-r", str(self.FPS),
               "-c:v", "libx264", "-preset", self.preset, "-crf", str(self.crf),
               "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "128k", "-ar", "44100", "-ac", "2", out)
        self.clock += dur
        return out

    # ---------- clip ufficiali (intro, transizione, CTA, outro) ----------
    def clip(self, name, chiave, musica="silenzio"):
        """Ricodifica la clip QDI nello stesso formato degli spezzoni, cosi' si montano
        senza ricodificare tutto. musica: 'silenzio' | 'attenua' | 'normale'."""
        src = self.R[chiave]
        d = durata(src)
        out = f"{REL}/{name}"
        a = ["-i", src] if ha_audio(src) else ["-f", "lavfi", "-i", f"anullsrc=r=44100:cl=stereo:d={d}"]
        amap = "0:a" if ha_audio(src) else "1:a"
        ffmpeg("-i", src, *(a[2:] if ha_audio(src) else a),
               "-vf", f"scale={self.W}:{self.H}:force_original_aspect_ratio=decrease,"
                      f"pad={self.W}:{self.H}:(ow-iw)/2:(oh-ih)/2,fps={self.FPS},format=yuv420p",
               "-map", "0:v", "-map", amap, "-t", f"{d}", "-r", str(self.FPS),
               "-c:v", "libx264", "-preset", self.preset, "-crf", str(self.crf), "-pix_fmt", "yuv420p",
               "-af", "aresample=44100,aformat=channel_layouts=stereo",
               "-c:a", "aac", "-b:a", "128k", "-ar", "44100", "-ac", "2", out)
        d = durata(out)
        if musica == "silenzio": self.silenzio.append((self.clock, self.clock + d))
        if musica == "attenua":  self.attenua.append((self.clock, self.clock + d))
        self.clock += d
        return out

    # ---------- spezzoni ----------
    def intro(self, titolo, sottotitolo, dur, hook, emoji=None, emoji_testo=None, scene=None):
        if scene and self.W > self.H:      # gancio con scene vere del quiz (gancio_scene.py)
            import gancio_scene
            v, vd = self.parla(hook); dur = vd + 0.6 if v else 7.5
            m = gancio_scene.crea(scene, dur, self.FPS, TMP, self.W, self.H)
            a = self.suoni("a_intro", dur, [("livello", 0)] + ([("voce:" + v, 0.15)] if v else []))
            return self.render("05_titolo.mp4", dur, [], audio=a, logo=False, livelli=[(f"{REL}/{m}", 0, 0, 0)])
        G, c, f = self.G, self.c, self.f
        y = int(self.H*G.get("intro_y", 0.22))
        liv = []
        if emoji and os.path.exists(os.path.join(ROOT, emoji)):
            # faccina 3D da social (urlo, "mmm", pagliaccio) per la risata iniziale: entra con un
            # rimbalzo, la scritta a fumetto arriva subito dopo, storta come negli sticker
            d = int(self.H * 0.27)
            ep = os.path.join(TMP, "emoji.png")
            grafica.Image.open(os.path.join(ROOT, emoji)).convert("RGBA").resize(
                (d, d), grafica.Image.LANCZOS).save(ep)
            ey = int(self.H * 0.075)
            liv.append(self.anima((f"{REL}/emoji.png", (self.W - d) // 2, ey), grafica.POP, "emo") + (0.0,))
            if emoji_testo:
                sp = os.path.join(TMP, "emoji_t.png")
                fs = int(G["tit_fs"] * 0.9)
                while True:            # la scritta storta deve restare dentro lo schermo
                    grafica.scritta(emoji_testo, f["titolo"], fs, grafica.rgb(c["accento"]),
                                    grafica.rgb(c["card_testo"]), max(6, G["tit_fs"] // 12), sp)
                    im = grafica.Image.open(sp).rotate(9, expand=True, resample=grafica.Image.BICUBIC)
                    if im.width <= self.W * 0.92 or fs < 40: break
                    fs = int(fs * 0.9)
                im.save(sp)
                m = int(self.W * 0.04)
                ex = min(max(m, (self.W - im.width) // 2 + int(self.W * 0.18)), self.W - im.width - m)
                liv.append(self.anima((f"{REL}/emoji_t.png", ex, ey + d - int(im.height * 0.55)),
                                      grafica.POP, "emot") + (0.4,))
            y = ey + d + int(self.H * 0.09)
        vf  = [f"drawbox=x=0:y={y-int(self.H*0.04)}:w={self.W}:h={max(6,int(self.H*0.005))}"
               f":color={c['accento']}:t=fill"]
        tit, tfs = self.adatta(titolo, "titolo", G["tit_fs"], 0.92, 0.30); lh = int(tfs*1.12)
        vf += self.righe("itit", tit, f["titolo"], tfs, c["testo"], y, lh, bordo=5)
        y2  = y + len(tit)*lh + int(self.H*0.03)
        sub, sfs = self.adatta(sottotitolo, "opzioni", G["sub_fs"], 0.92, 0.16); slh = int(sfs*1.12)
        vf += self.righe("isub", sub, f["opzioni"], sfs, c["accento"], y2, slh, bordo=3)
        yl  = y2 + len(sub)*slh + int(self.H*0.03)
        vf += [f"drawbox=x=0:y={yl}:w={self.W}:h={max(6,int(self.H*0.005))}:color={c['accento']}:t=fill"]
        # gancio: entro pochi secondi, con le parole chiave di titolo, descrizione e tag
        v, vd = self.parla(hook)
        if v: dur = max(dur, vd + 1.2)
        a = self.suoni("a_intro", dur, [("livello", 0)] + ([("voce:" + v, 0.5)] if v else []))
        return self.render("05_titolo.mp4", dur, vf, audio=a, logo=False, raggi=True, livelli=liv,
                           mascotte=None if liv else (G["masc_h"], yl + int(self.H*0.04)))

    def livello(self, idx, nome, dur, frase=None):
        """Cartello di cambio livello, sul modello dei canali quiz piu' visti: tinta piena
        diversa per livello, la difficolta' in una parola enorme che entra con un rimbalzo,
        'LIVELLO N' sopra e le stelle di difficolta' che saltano dentro una alla volta."""
        from PIL import Image
        W, H, c, f = self.W, self.H, self.c, self.f
        parti = [p.strip() for p in nome.split(" - ", 1)]
        n = len(self.capitoli) + 1
        diff = (parti[1] if len(parti) > 1 else parti[0]).upper()
        tinte = {"FACILE": ("2FD27A", "0B7A3E"), "MEDIO": ("9B5CFF", "4A1FA8"),
                 "DIFFICILE": ("FF5A4E", "9E1B1B"), "IMPOSSIBILE": ("3A3A3A", "0A0A0A")}
        tinte |= {"EASY": tinte["FACILE"], "MEDIUM": tinte["MEDIO"], "HARD": tinte["DIFFICILE"]}
        c1, c2 = tinte.get(diff, ("3D7BFF", "102A80"))
        sf = os.path.join(TMP, f"sf_lv{idx}.png")
        grafica.sfondo_livello(W, H, grafica.rgb(c1), grafica.rgb(c2), f["titolo"], sf)
        navy = grafica.rgb(c["card_testo"])
        def pos(png, cx, cy):              # posizione per centrare la grafica in (cx, cy)
            w, h = Image.open(png).size
            return (f"{REL}/{os.path.basename(png)}", cx - w // 2, cy - h // 2)
        su = grafica.scritta(parti[0].upper(), f["opzioni"], int(H*0.085), (255, 255, 255, 255),
                             navy, max(4, H // 220), os.path.join(TMP, f"lvsu{idx}.png"))
        gr = grafica.scritta(diff, f["titolo"], int(H*0.26), grafica.rgb(c["accento"]),
                             navy, max(8, H // 90), os.path.join(TMP, f"lvgr{idx}.png"), W * 0.86)
        liv = [pos(su, W // 2, int(H*0.20)) + (0.05,),
               self.anima(pos(gr, W // 2, int(H*0.45)), grafica.POP, f"lvp{idx}") + (0.15,)]
        d = int(H*0.12)
        for k in range(3):                 # 1, 2 o 3 stelle piene secondo il livello
            st = grafica.stella(d, k < n, c, os.path.join(TMP, f"st{idx}_{k}.png"))
            p = pos(st, W // 2 + (k - 1) * int(d * 1.25), int(H*0.75))
            liv.append(self.anima(p, grafica.POP, f"stp{idx}_{k}") + (0.55 + 0.15*k,))
        self.capitoli.append((self.clock, nome))
        v, vd = self.parla(frase or voce.frase_livello(nome))
        if v: dur = max(dur, vd + 0.8)
        ev = [("livello", 0)] + [("tick", 0.55 + 0.15*k) for k in range(3)]
        a = self.suoni(f"a_lv{idx}", dur, ev + ([("voce:" + v, 0.3)] if v else []))
        return self.render(f"07_lv{idx}.mp4", dur, [], audio=a, logo=True, raggi=True,
                           sfondo=f"{REL}/{os.path.basename(sf)}", livelli=liv)

    def tinta(self, idx):
        """Lo sfondo cambia colore a ogni domanda (stile Quiz Blitz): rotazione della tinta
        in gradi sul blu del brand. Niente verde: si confonderebbe con la risposta giusta."""
        t = self.c.get("tinte_sfondo") or [0]
        return t[idx % len(t)]

    def domanda(self, idx, q, opzioni, dur, frase=None, img=None):
        """img: foto da guardare mentre si risponde, a sinistra delle quattro card."""
        if not self.con_foto(img): return self._domanda(idx, q, opzioni, dur, frase)
        G0 = self.G
        try: self.G = self.geo_foto(); return self._domanda(idx, q, opzioni, dur, frase, img)
        finally: self.G = G0

    def _domanda(self, idx, q, opzioni, dur, frase=None, img=None):
        G, c, f = self.G, self.c, self.f
        # la domanda riempie lo spazio fra il numero e le risposte, senza mai uscirne
        rq, qfs = self.adatta(q, "domanda", G["q_fs"], G["q_larg"], G["q_alt"])
        qy = G["q_y"] + max(0, int(self.H * G["q_alt"] - len(rq) * qfs * 1.12) // 2)
        vf = self.righe(f"qt{idx}", rq, f["domanda"], qfs, c["testo"], qy, int(qfs * 1.12), bordo=5)
        # la domanda entra in dissolvenza scivolando dall'alto
        vf = [re.sub(r":y=(\d+)$", r":y='\1-40*pow(max(0,1-t/0.35),2)'", v) + ":alpha='min(1,t/0.3)'"
              for v in vf]
        # le card entrano una alla volta: piu' ritmo, l'occhio segue le opzioni
        entra = [0.35 + 0.18*i for i in range(len(opzioni))]
        v, vd = self.parla(frase or q)
        if v and self.R["barra"]:          # tempo di lettura = durata della frase, niente buchi
            dur = round(max(dur - self.barra_len, vd + 0.6) + self.barra_len, 2)
        liv = [self.png_badge(idx + 1) + (None,)]
        # ogni card entra con un rimbalzo (piccola -> 112% -> 100%)
        liv += [self.anima(self.png_card(f"q{idx}", i, op, "neutra", self.corpo(opzioni)), grafica.POP, f"pq{idx}_{i}")
                + (entra[i],) for i, op in enumerate(opzioni)]
        if img: liv.append(self.anima(self.png_foto(f"q{idx}", img), grafica.POP, f"fq{idx}") + (0.15,))
        ev = [("domanda", 0)] + [("tick", t) for t in entra] + ([("voce:" + v, 0.25)] if v else [])
        if self.R["barra"]:
            # la barra QDI ha gia' i numeri 5-4-3-2-1: tick a ogni numero
            start = max(0.0, dur - self.barra_len)
            passo = min(1.0, dur / max(self.barra_len, 1))
            ev += [("tick", start + i*passo) for i in range(int(round(self.barra_len)))]
        else:
            n = int(dur)
            vf += [f"drawtext=fontfile='{f['titolo']}':text='%{{eif\\:max(0\\,{n}-t)\\:d}}'"
                   f":fontsize={G['cd_fs']}:fontcolor={c['countdown']}:x=(w-tw)/2:y={G['cd_y']}"]
            ev += [("tick", i) for i in range(1, n)]
        a = self.suoni(f"a_q{idx}", dur, ev)
        return self.render(f"10_q{idx:04d}.mp4", dur, vf, audio=a, barra=True, livelli=liv,
                           tinta=self.tinta(idx))

    def soluzione(self, idx, q, opzioni, giusta, dur, spiega, frase, img):
        """Risposta con la foto: la persona, il luogo o la cosa a sinistra; a destra la card verde e la curiosita'."""
        G0 = self.G
        try:
            self.G = G = self.geo_foto(True); c, f = self.c, self.f
            rq, qfs = self.adatta(q, "domanda", G["q_fs"], G["q_larg"], G["q_alt"])
            qy = G["q_y"] + max(0, int(self.H * G["q_alt"] - len(rq) * qfs * 1.12) // 2)
            vf = self.righe(f"rt{idx}", rq, f["domanda"], qfs, f"{c['testo']}@0.8", qy, int(qfs * 1.12), bordo=5)
            cw, ch = G["card"]; x, y = G["opt_x0"], G["opt_y0"]
            y0 = y + ch + int(self.H*0.03); alt = G["foto"][1] + G["foto"][3] - y0
            rk, kfs = self.adatta(spiega or voce.T["giusta"], "titolo", G["ok_fs"], cw / self.W, alt / self.H)
            vf += self.righe(f"rok{idx}", rk, f["titolo"], kfs, c["accento"], y0 + max(0, int(alt - len(rk)*kfs*1.12)//2),
                             int(kfs*1.12), bordo=5, cx=x + cw//2)
            nome = f"card_s{idx}.png"
            _, pad = grafica.card(cw, ch, "ABCD"[giusta], opzioni[giusta], "giusta", c, f, os.path.join(TMP, nome), self.corpo([opzioni[giusta]]))
            liv = [self.png_badge(idx + 1) + (None,),
                   self.anima(self.png_foto(f"r{idx}", img), grafica.POP, f"fr{idx}") + (0.05,),
                   self.anima((f"{REL}/{nome}", x - pad, y - pad), grafica.POP, f"ps{idx}") + (0.0,)]
            pat, w_, h_ = self.seq_coriandoli()
            liv.append((pat, x + cw//2 - w_//2, y + ch//2 - h_//2, 0.05))
            v, vd = self.parla(frase or voce.frase_risposta(opzioni, giusta))
            dur = max(dur + 0.4, 1.8 + len(spiega or "") / 16, vd + 0.9 if v else 0)
            a = self.suoni(f"a_r{idx}", dur, [("giusta", 0)] + ([("voce:" + v, 0.35)] if v else []))
            return self.render(f"20_r{idx:04d}.mp4", dur, vf, audio=a, livelli=liv, tinta=self.tinta(idx))
        finally: self.G = G0

    def risposta(self, idx, q, opzioni, giusta, dur, spiega=None, frase=None, img=None):
        if self.con_foto(img): return self.soluzione(idx, q, opzioni, giusta, dur, spiega, frase, img)
        G, c, f = self.G, self.c, self.f
        rq, qfs = self.adatta(q, "domanda", G["q_fs"], G["q_larg"], G["q_alt"])
        qy = G["q_y"] + max(0, int(self.H * G["q_alt"] - len(rq) * qfs * 1.12) // 2)
        vf  = self.righe(f"rt{idx}", rq, f["domanda"], qfs, f"{c['testo']}@0.8", qy, int(qfs * 1.12), bordo=5)
        testo = spiega or voce.T["giusta"]
        rk, kfs = self.adatta(testo, "titolo", G["ok_fs"], 0.92, G["ok_alt"])
        ky = G["ok_y"] + (max(0, int(self.H*G["ok_alt"] - len(rk)*kfs*1.12)//2) if self.grandi else 0)
        vf += self.righe(f"rok{idx}", rk, f["titolo"], kfs, c["accento"], ky, int(kfs*1.12), bordo=5)
        liv = [self.png_badge(idx + 1) + (None,)]
        for i, op in enumerate(opzioni):
            card = self.png_card(f"r{idx}", i, op, "giusta" if i == giusta else "spenta", self.corpo(opzioni))
            if i == giusta: card = self.anima(card, grafica.PULSA, f"pr{idx}")   # la giusta pulsa
            liv.append(card + (0.0 if i == giusta else None,))
        # coriandoli QDI che esplodono dal centro della risposta giusta
        cw, ch = self.G["card"]; gx, gy = self.G["gap"]
        cols = 2 if self.layout == "griglia" else 1
        r_, c_ = divmod(giusta, cols)
        cx = self.G["opt_x0"] + c_*(cw + gx) + cw//2; cy = self.G["opt_y0"] + r_*(ch + gy) + ch//2
        pat, w_, h_ = self.seq_coriandoli()
        liv.append((pat, cx - w_//2, cy - h_//2, 0.05))
        v, vd = self.parla(frase or voce.frase_risposta(opzioni, giusta))
        if self.grandi and spiega: dur = max(dur, 1.6 + len(spiega) / 16)     # tempo di leggere la curiosita'
        if v: dur = max(dur, vd + 0.9)
        a = self.suoni(f"a_r{idx}", dur, [("giusta", 0)] + ([("voce:" + v, 0.35)] if v else []))
        return self.render(f"20_r{idx:04d}.mp4", dur, vf, audio=a, livelli=liv,
                           tinta=self.tinta(idx))

    def outro(self, cta, brand, dur, frase=None, nome="90_outro.mp4", basso=False):
        G, c, f = self.G, self.c, self.f
        # basso: testo sotto la mascotte, per titoli su due righe (schermata del punteggio)
        y, riga, sotto = (0.44, 0.72, 0.77) if basso else (0.33, 0.62, 0.68)
        rc, cfs = self.adatta(cta, "titolo", int(G["tit_fs"]*0.9), 0.92, riga - y - 0.01)
        vf  = self.righe("octa", rc, f["titolo"], cfs, c["testo"], int(self.H*y), int(cfs*1.12), bordo=5)
        vf += [f"drawbox=x=0:y={int(self.H*riga)}:w={self.W}"
               f":h={max(6,int(self.H*0.005))}:color={c['accento']}:t=fill"]
        rb, bfs = self.adatta(brand, "cta", G["sub_fs"], 0.92, 0.16)
        vf += self.righe("obr", rb, f["cta"], bfs, c["accento"], int(self.H*sotto), int(bfs*1.12), bordo=3)
        v, vd = self.parla(frase)
        if v: dur = max(dur, vd + 1.0)
        a = self.suoni("a_outro", dur, [("livello", 0)] + ([("voce:" + v, 0.3)] if v else []))
        return self.render(nome, dur, vf, audio=a, logo=False,
                           mascotte=(G["masc_h"], int(self.H*0.10)))

    def schermata(self, nome, pezzi, dur, frase, entrate, tinta=0):
        """Pagella finale e domanda bonus (schermate.py): ogni pezzo entra con un rimbalzo."""
        v, vd = self.parla(frase)
        if v: dur = max(dur, vd + 1.6)
        liv, tempi = [], entrate(vd if v else 0)
        for k, ((im, cx, cy), t) in enumerate(zip(pezzi, tempi)):
            im = im.resize((round(im.width*self.W/1920), round(im.height*self.W/1920))) if self.W != 1920 else im
            p = f"{REL}/{nome}_{k}.png"; im.save(os.path.join(ROOT, p))
            x, y = int(cx*self.W/1920 - im.width/2), int(cy*self.W/1920 - im.height/2)
            liv.append(self.anima((p, x, y), grafica.POP, f"{nome}a{k}") + (t,))
        ev = [("livello", 0)] + [("domanda", t) for t in tempi[1:]] + ([("voce:" + v, 0.3)] if v else [])
        return self.render(f"{nome}.mp4", dur, [], audio=self.suoni(f"a_{nome}", dur, ev), logo=False, livelli=liv,
                           raggi=True, tinta=tinta)

    def pagella(self, voti, frase):
        # le tre schede entrano mentre Kira le legge; senza voce, una al secondo
        sch = lambda vd: [0.05] + ([0.3 + vd*k for k in (0.17, 0.41, 0.63, 0.86)] if vd > 8 else [0.5, 1.3, 2.1, 3.0])
        return self.schermata("85_pagella", schermate.pagella(voti), 9.0, frase, sch)

    def bonus(self, i, b):
        return self.schermata(f"07_bonus{i}", schermate.bonus(b), 8.0, voce.frase_bonus(b),
                              lambda vd: [0.05, 0.2, 0.5, 0.5 + vd*0.45, 0.75, 0.5 + vd*0.72, 1.1] + [1.0 + vd*q for q in (0.5, 0.56, 0.62)], tinta=45)

    def invito(self, cta, sotto, dur, frase=None, immagine=None):
        """Fine degli short: "prova il quiz completo" con la miniatura del video lungo e una
        freccia che rimbalza verso il link (video correlato) sotto lo short."""
        G, c, f, W, H = self.G, self.c, self.f, self.W, self.H
        v, vd = self.parla(frase)
        if v: dur = max(dur, vd + 1.0)
        liv = []
        sc = os.path.join(TMP, "inv_titolo.png")
        grafica.scritta(cta, f["titolo"], int(G["tit_fs"] * 1.1), grafica.rgb(c["accento"]),
                        grafica.rgb(c["card_testo"]), max(6, G["tit_fs"] // 12), sc)
        sw, sh = grafica.Image.open(sc).size
        if sw > W * 0.94:          # parola troppo larga: si va a capo e si rifa'
            righe, ifs = self.adatta(cta, "titolo", int(G["tit_fs"] * 1.1), 0.86, 0.24)
            grafica.scritta("\n".join(righe), f["titolo"], ifs, grafica.rgb(c["accento"]),
                            grafica.rgb(c["card_testo"]), max(6, G["tit_fs"] // 12), sc)
            sw, sh = grafica.Image.open(sc).size
        y = int(H * 0.09)
        liv.append(self.anima((f"{REL}/inv_titolo.png", (W - sw) // 2, y), grafica.POP, "inv_t") + (0.05,))
        y += sh + int(H * 0.03)
        if immagine and os.path.exists(os.path.join(ROOT, immagine)):
            mp = os.path.join(TMP, "inv_mini.png")
            grafica.cornice(os.path.join(ROOT, immagine), int(W * 0.78), c, mp)
            mw, mh = grafica.Image.open(mp).size
            liv.append(self.anima((f"{REL}/inv_mini.png", (W - mw) // 2, y), grafica.POP, "inv_m") + (0.35,))
            y += mh + int(H * 0.02)
        rs, ifs = self.adatta(sotto, "cta", G["sub_fs"], 0.92, 0.16)
        vf = self.righe("inv_s", rs, f["cta"], ifs, c["testo"], y, int(ifs * 1.12), bordo=3)
        y += int(ifs * 1.12) * len(rs) + int(H * 0.02)
        d = int(H * 0.09)
        fp = os.path.join(TMP, "inv_freccia.png")
        grafica.freccia(d, c, fp)
        grafica.saltella(fp, int(dur * self.FPS) + 1, int(H * 0.025), self.FPS * 0.6,
                         os.path.join(TMP, "inv_fr_%03d.png"))
        liv.append((f"{REL}/inv_fr_%03d.png", (W - d) // 2, y, 0.7))
        a = self.suoni("a_invito", dur, [("livello", 0), ("giusta", 0.35)] +
                       ([("voce:" + v, 0.3)] if v else []))
        return self.render("90_invito.mp4", dur, vf, audio=a, livelli=liv, raggi=True)


# ---------- musica a rotazione ----------
def gruppo_musica(data, base):
    """Gruppo dell'archivio per questo quiz: campo "musica_gruppo" del quiz, altrimenti
    NATALE per i quiz di Natale e ALLEGRA per tutti gli altri."""
    if data.get("musica_gruppo"): return data["musica_gruppo"]
    return "NATALE" if re.search("natale|christmas", base + " " + data.get("titolo", ""), re.I) else "ALLEGRA"


def scegli_musica(cartella, chiave, gruppo=None):
    """Ogni quiz nuovo parte dal brano successivo a quello usato dal quiz precedente.
    Lo stesso quiz rigenerato tiene il suo brano. Registro: musica-usata.json."""
    brani = sorted(x for x in os.listdir(os.path.join(ROOT, cartella)) if x.lower().endswith(AUDIO_EXT))
    reg = json.load(open(REG_MUSICA, encoding="utf-8")) if os.path.exists(REG_MUSICA) else {}
    if archivio and gruppo and reg.get(chiave) not in brani:    # i quiz gia' fatti tengono i loro brani
        cat = archivio.catalogo()
        nuovi = [(g, f) for g, f in archivio.brani(gruppo) if cat.get(f, {}).get("cantata") != "si"]
        if nuovi:
            cartella = os.path.join(archivio.QUI, nuovi[0][0]).replace("\\", "/")
            brani = [f for g, f in nuovi if g == nuovi[0][0]]
    if not brani: return []
    if chiave in reg and reg[chiave] in brani:
        i = brani.index(reg[chiave])
    elif reg:
        ultimo = list(reg.values())[-1]
        i = (brani.index(ultimo) + 1) % len(brani) if ultimo in brani else len(reg) % len(brani)
    else:
        i = 0
    reg.pop(chiave, None); reg[chiave] = brani[i]
    json.dump(reg, open(REG_MUSICA, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    return [f"{cartella}/{b}" for b in brani[i:] + brani[:i]]


def letto_musicale(playlist, dur, out):
    """Brani in fila con dissolvenza incrociata di 3 s fino a coprire tutto il video."""
    scelti, tot = [], 0.0
    for p in playlist * 10:
        scelti.append(p); tot += durata(p) - 3
        if tot >= dur: break
    args = sum((["-i", p] for p in scelti), [])
    norm = ";".join(f"[{i}:a]aresample=44100,aformat=channel_layouts=stereo"
                    + (",loudnorm=I=-11:TP=-1:LRA=11,aresample=44100" if os.path.isabs(scelti[i]) else "")   # archivio: volumi diversi
                    + f"[m{i}]" for i in range(len(scelti)))
    if len(scelti) == 1:
        fc = norm + ";[m0]anull[out]"
    else:
        cat, prev = [], "m0"
        for i in range(1, len(scelti)):
            cat.append(f"[{prev}][m{i}]acrossfade=d=3[x{i}]"); prev = f"x{i}"
        fc = norm + ";" + ";".join(cat) + f";[{prev}]anull[out]"
    ffmpeg(*args, "-filter_complex", fc, "-map", "[out]", "-t", f"{dur:.2f}", "-ar", "44100", "-ac", "2", out)
    return [os.path.basename(p) for p in scelti]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("quiz")
    ap.add_argument("--formato", default="reel", choices=["reel", "youtube"])
    ap.add_argument("--out", default=None)
    ap.add_argument("--max", type=int, default=0)
    ap.add_argument("--music", default=None, help="un brano preciso al posto della rotazione")
    ap.add_argument("--music-vol", type=float, default=None)
    ap.add_argument("--no-music", action="store_true")
    a = ap.parse_args()

    brand = json.load(open(os.path.join(ROOT, voce.BRAND), encoding="utf-8"))
    data  = json.load(open(a.quiz, encoding="utf-8"))
    if a.music: a.music = os.path.abspath(a.music)
    dom   = data["domande"][:a.max] if a.max else data["domande"]
    base  = os.path.splitext(os.path.basename(a.quiz))[0]

    shutil.rmtree(TMP, ignore_errors=True); os.makedirs(TMP, exist_ok=True)
    os.makedirs(os.path.join(ROOT, "out"), exist_ok=True)

    # la rotazione (musica e sfondo) avanza di un passo per ogni quiz nuovo
    musica_dir = brand.get("risorse", {}).get("musica")
    playlist = []
    if not a.music and not a.no_music and musica_dir and os.path.isdir(os.path.join(ROOT, musica_dir)):
        playlist = scegli_musica(musica_dir, base, gruppo_musica(data, base))
    rot = len(json.load(open(REG_MUSICA, encoding="utf-8"))) - 1 if os.path.exists(REG_MUSICA) else 0

    fac = Factory(brand, a.formato, rotazione=max(rot, 0)); fac.make_bg()
    fac.solo_registrate = data.get("voce", {}).get("solo_registrate", False)
    t = fac.tempi
    yt = fac.clip_brand
    print(f"formato {a.formato} {fac.W}x{fac.H} · {len(dom)} domande · voce: "
          f"{'SI (Gemini)' if fac.voce else 'no (manca GEMINI_API_KEY)'} · grafiche QDI: "
          + ", ".join(k for k, v in fac.R.items() if v))

    # dove cadono i cambi livello (indice domanda -> nome)
    cap = {int(i): n for i, n in data.get("capitoli", [])} if len(data.get("capitoli", [])) > 1 else {}
    if cap: cap = {i: n for i, n in cap.items() if i < len(dom)}
    # corso Mucca Rossa: domanda per i commenti al 55%, invito a iscriversi ai 3/4
    # (sul cambio livello più vicino, se ci sono livelli)
    meta_i = voce.indice_meta(len(dom)) if yt else -1
    tre_q = round(len(dom) * 0.75)
    cta_dopo = (min(cap, key=lambda k: abs(k - tre_q)) if cap else tre_q) if yt and len(dom) >= 10 else -1
    if cta_dopo == meta_i: meta_i -= 1

    t0 = time.time(); segs = []
    # prima il gancio di Kira (primi 7 secondi), poi la sigla: corso Mucca Rossa
    segs.append(fac.intro(data["titolo"], data.get("sottotitolo", ""), data.get("durata_intro", t["intro"]),
                          voce.frase_hook(data), data.get("emoji_intro"), data.get("emoji_testo"), data.get("gancio_scene")))
    # intro brevissimo (Secondo, 11/12/2026): niente sigla all'inizio, la prima domanda entro il 10° secondo.
    # La sigla QDI passa al secondo cambio livello; le frasi di sfida si spalmano fra le domande.
    sigla_i = sorted(cap)[1] if yt and fac.R["intro"] and len(cap) > 1 else -1
    sf = voce.sfide({**data, "domande": dom}, occupati=[cta_dopo]) if yt else {}
    bo = voce.bonus({**data, "domande": dom}, occupati=[cta_dopo]) if yt else {}
    senza = sum(1 for d in dom if not d.get("spiegazione"))
    if yt and senza: print(f"  ATTENZIONE: {senza} risposte senza curiosita' (campo \"spiegazione\")")
    for i, d in enumerate(dom):
        if i in bo: segs.append(fac.bonus(i, bo[i]))
        if i in sf:
            segs.append(fac.outro(sf[i][0], sf[i][1], 2.5, sf[i][2], nome=f"07_sfida{i}.mp4", basso=True))
        if i == meta_i and voce.frase_meta(data):
            segs.append(fac.outro(*voce.T["meta"], 3.0,
                                  voce.frase_meta(data), nome=f"07_meta{i}.mp4", basso=True))
        if i == cta_dopo and yt and fac.R["cta"]:
            segs.append(fac.clip(f"06_cta{i}.mp4", "cta"))
        if i in cap:
            if i == sigla_i:
                segs.append(fac.clip(f"06_sigla{i}.mp4", "intro"))
            elif yt and fac.R["transizione"] and i > 0:
                segs.append(fac.clip(f"06_tr{i}.mp4", "transizione", musica="attenua"))
            segs.append(fac.livello(i, cap[i], t.get("livello", 2.5), voce.frase_livello_di(data, i, cap[i])))
        if i == 0 and not cap: fac.capitoli.append((0.0, voce.T["cap_inizio"]))
        if i % 10 == 0 or len(dom) <= 10:
            print(f"  domanda {i+1}/{len(dom)}", flush=True)
        segs.append(fac.domanda(i, d["q"], d["opzioni"], t["domanda"], voce.frase_domanda_di(d), d.get("img_domanda")))
        segs.append(fac.risposta(i, d["q"], d["opzioni"], d["giusta"],
                                 t["risposta"], d.get("spiegazione"), voce.frase_risposta_di(d), d.get("img_risposta")))
    fine = fac.clock
    voti = voce.pagella({**data, "domande": dom}) if yt else None
    if voti:
        segs.append(fac.pagella(voti, voce.frase_finale({**data, "domande": dom})))
    elif voce.frase_finale(data):
        # punteggio e saluti detti dalla voce, prima dell'outro QDI coi video consigliati
        fn = data.get("finale", {})
        segs.append(fac.outro(fn.get("titolo", voce.T["finale"][0]), fn.get("sotto", voce.T["finale"][1]),
                              t["outro"] if not yt else 3.0, voce.frase_finale(data), nome="85_finale.mp4",
                              basso=True))
    if yt and fac.R["outro"]:
        segs.append(fac.clip("90_outro.mp4", "outro"))
    elif data.get("cta_finale"):
        # uno short chiude col suo invito ("prova il quiz completo"), detto dalla voce
        segs.append(fac.invito(data["cta_finale"], data.get("cta_sotto", ""), data.get("durata_cta", t["outro"]),
                               voce.frase_cta(data), data.get("cta_immagine")))
    else:
        segs.append(fac.outro(brand["cta_finale"], brand["brand"], t["outro"]))

    lst = os.path.join(TMP, "lista.txt")
    with open(lst, "w") as f:
        for s in segs: f.write(f"file '{os.path.basename(s)}'\n")   # relativi alla lista
    out = os.path.abspath(a.out) if a.out else os.path.join(ROOT, "out", f"{base}-{a.formato}.mp4")

    print("  montaggio")
    muto = f"{REL}/montato.mp4"
    ffmpeg("-f", "concat", "-safe", "0", "-i", f"{REL}/lista.txt", "-c", "copy", muto)
    dur = durata(muto)

    brani = []
    if a.no_music:
        shutil.move(os.path.join(ROOT, muto), out)
    else:
        bed = f"{REL}/bed.wav"
        if a.music:
            ffmpeg("-stream_loop", "-1", "-i", a.music, "-t", f"{dur:.2f}", "-ar", "44100", "-ac", "2", bed)
            brani = [os.path.basename(a.music)]
        elif playlist:
            brani = letto_musicale(playlist, dur, bed)
        else:
            sh([sys.executable, os.path.join(ROOT, "make_music.py"), "--dur", f"{min(dur,180):.2f}", "--out", bed])
            brani = ["generata"]
        print(f"  musica: {', '.join(brani)}")
        vol = a.music_vol if a.music_vol is not None else brand.get("audio", {}).get("volume_musica", 0.40)
        # musica zitta sotto le clip QDI che hanno il loro audio, piu' bassa sulle transizioni,
        # e al 30% sotto la voce. Il guadagno e' una traccia a parte: con 100 frasi
        # l'espressione di volume diventava troppo lunga e ffmpeg la rifiutava
        guad = f"{REL}/guadagno.wav"
        inviluppo(dur, vol, fac.silenzio, fac.attenua, fac.parlato, os.path.join(ROOT, guad))
        ffmpeg("-i", muto, "-stream_loop", "-1", "-i", bed, "-i", guad, "-filter_complex",
               f"[2:a]aresample=44100,aformat=sample_fmts=fltp,pan=stereo|c0=c0|c1=c0[g];"
               f"[1:a]aformat=sample_fmts=fltp:sample_rates=44100:channel_layouts=stereo[b];"
               f"[b][g]amultiply,afade=t=out:st={max(0,dur-1.5):.2f}:d=1.5[m];"
               f"[0:a]aformat=channel_layouts=stereo[v0];"
               f"[v0][m]amix=inputs=2:duration=first:normalize=0,"
               f"aformat=channel_layouts=stereo,loudnorm=I=-14:TP=-1.5:LRA=11,"
               f"alimiter=limit=0.84:level=disabled[a]",   # dopo la AAC i picchi salgono
               "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
               "-ac", "2", "-ar", "44100", "-t", f"{dur:.2f}", "-movflags", "+faststart", out)

    if not a.no_music:     # seconda passata: loudnorm a passo singolo sbaglia di 1 dB
        r = subprocess.run(["ffmpeg", "-hide_banner", "-i", out, "-af", "ebur128", "-f", "null", "-"],
                           capture_output=True, text=True, cwd=ROOT).stderr
        righe = [l for l in r.splitlines() if l.strip().startswith("I:")]
        if righe:
            lufs = float(righe[-1].split()[1])
            if abs(lufs + 14) > 0.4:
                tmp2 = out + ".tmp.mp4"
                # tetto a -1,5 dB: con 0.97 la ricodifica AAC portava i picchi sopra 0 dBFS
                ffmpeg("-i", out, "-c:v", "copy", "-af",
                       f"volume={-14 - lufs:.2f}dB,alimiter=limit=0.84:level=disabled",
                       "-c:a", "aac", "-b:a", "192k", "-ar", "44100", "-ac", "2",
                       "-movflags", "+faststart", "-f", "mp4", tmp2)
                for prova in range(10):      # antivirus o lettore possono tenere il file
                    try: os.replace(tmp2, out); break
                    except PermissionError: time.sleep(3)
                else: os.replace(tmp2, out)
                print(f"  volume corretto da {lufs:.1f} a -14 LUFS")

    # linea del tempo per i capitoli di YouTube (letta da pubblica.py)
    caps = [(round(s, 2), n) for s, n in fac.capitoli]
    if caps: caps[0] = (0.0, caps[0][1])          # YouTube vuole il primo capitolo a 0:00
    caps.append((round(fine, 2), voce.T["cap_punteggio" if voti else "cap_fine"]))
    json.dump({"durata": round(durata(out), 2), "capitoli": caps, "musica": brani,
               "citazioni_musica": [c for c in (archivio.citazione(b) for b in brani) if c] if archivio else []},
              open(os.path.splitext(out)[0] + ".json", "w", encoding="utf-8"),
              ensure_ascii=False, indent=2)

    d = durata(out); el = time.time()-t0
    print(f"\nFATTO: {out}\n  {int(d)//60}m {int(d)%60:02d}s · {os.path.getsize(out)/1e6:.1f} MB "
          f"· {len(dom)} domande\n  capitoli: " + " | ".join(f"{mmss(s)} {n}" for s, n in caps) +
          f"\n  render in {int(el)//60}m {int(el)%60:02d}s ({el/d:.2f}x il tempo reale)")

if __name__ == "__main__":
    main()
