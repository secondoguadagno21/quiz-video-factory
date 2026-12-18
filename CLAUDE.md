# Regole assolute — Quiz Video Factory (Quiz Divertenti Italia)

Valgono per OGNI video e OGNI sessione. Non si derogano senza un ordine esplicito di Secondo.

## Prima di tutto: regole comuni ai due canali quiz
- **Leggi `REGOLE-COMUNI-QUIZ.md` prima di ogni quiz**, italiano o di Ultimate Panda Quiz: immagini, giochi, scene, copertine e controlli validi per entrambi
  (decisione di Secondo, 16/12/2026). **Immagini quasi sempre** (`foto_domanda`, `foto_risposta`);
  solo testo nei quiz di parole (grammatica, parola difficile), che rendono bene così.

## Lingua
- Rispondi sempre in **italiano** (spagnolo solo per contenuti destinati al team spagnolo).

## Identità visiva (brand QDI) — sempre uguale in tutti i video
- Le grafiche ufficiali stanno in `assets/` (elenco in `assets/RISORSE-LEGGIMI.txt`) e
  sono collegate al motore da `brand.json` → `"risorse"`. Hanno SEMPRE la precedenza
  sulle versioni generate; il motore usa le generate solo se un file manca.
- Struttura YouTube (schema del corso La Mucca Rossa, ordine di Secondo del 10/12/2026):
  **gancio brevissimo di Kira col titolo del quiz (4-5 secondi, niente saluti)** → cartello "LIVELLO 1" →
  **prima domanda entro il 10° secondo** (ordine di Secondo dell'11/12/2026; la sigla QDI non sta più all'inizio
  ma al secondo cambio livello) → domande → **ogni 6 domande circa una frase di sfida di Kira** (`voce.SFIDE`:
  "tieni il conto", "non mollare", "se indovini la prossima sei un genio"; l'ultima è sempre "resta fino alla
  fine: l'ultima è la più difficile"), lontano da livelli, metà e iscriviti → **al 55% Kira chiede "quante ne hai indovinate
  finora? scrivilo nei commenti"** → CTA "Ti sta piacendo?" **al cambio livello più vicino ai 3/4** →
  … → finale secco (punteggio, niente "in conclusione") → outro QDI (schermata finale con 2 riquadri video, **10 s**: accorciata il 10/12/2026 come dice il corso; originale in `assets/brand/outro-originale-15s.mp4`).
- **Barra del tempo ufficiale** (`assets/brand/barra.mov`, numeri 5→1 e faccina QDI)
  negli ultimi 5 secondi di ogni domanda. Sostituisce il countdown numerico: non si
  toglie, non si sposta, non si ricolora.
- **Logo QDI** in alto a destra su domande, risposte e cartelli livello. Dal 14/12/2026 è il logo 3D
  (`assets/brand/logo-quiz-3d.png`: emoji 3D che ride + "QUIZ" nel font tondo, Q verde, U e I bianche, Z rossa); il vecchio
  `logo.png` resta come archivio. Mascotte 3D sola: `assets/brand/mascotte-3d.png`. File di lavoro e foto profilo in
  `YOUTUBE\01 CANALI ATTIVI\Quiz Divertenti Italia\01 LOGO BANNER CTA\logo-3d-proposta\`.
- **Colori (palette ufficiale, decisa da Secondo il 14/12/2026)**: sfondi **blu** (dominante); **giallo limone**
  `#FFEC00` (lo stesso delle copertine) solo come accento: numero, etichette, fasce di passaggio, scritte; **bianco**
  per le card; **blu scuro** `#0B1437` per i contorni; **verde/bianco/rosso** per logo e risposta giusta.
  Il giallo limone non tocca mai direttamente emoji o mascotte (sempre un contorno blu scuro in mezzo) e non si usano
  sfondi gialli dietro le faccine: il giallo caldo delle emoji si confonderebbe.
- Sfondo: sfumatura blu del brand + sfondo animato coi punti interrogativi
  (`assets/sfondi`, uno diverso a rotazione per ogni quiz). **Il colore dello sfondo
  cambia a ogni domanda** (blu, viola, magenta, arancio, ottanio: `brand.json` →
  `"tinte_sfondo"`); domanda e risposta hanno lo stesso colore. Mai il verde (è il colore
  della risposta giusta). Card, badge, barra e logo non cambiano colore.
- Numero della domanda: **grande cerchio giallo col numero blu scuro** in alto a
  sinistra, niente scritta "DOMANDA" (disegnato da `grafica.py`).
- Opzioni A/B/C/D: card bianche **arrotondate** con bordo blu scuro, ombra ed etichetta
  gialla sfumata; entrano una alla volta. Risposta giusta: card verde con alone; le
  altre spente e trasparenti. Grafiche disegnate da `grafica.py` (Pillow), mai
  rettangoli piatti.
- **Riferimento di stile: Quiz Blitz** (youtube.com/@QuizBlitz_) per formato, animazioni
  e transizioni, sempre con colori, font e grafiche QDI. Già adottato: cartello livello a
  tinta piena per difficoltà (verde Facile, viola Medio, rosso Difficile) con la parola
  enorme gialla che rimbalza, "LIVELLO N" sopra e stelle di difficoltà; card che entrano
  con un rimbalzo; risposta giusta che pulsa e resta più grande, con coriandoli;
  sfondo che cambia colore a ogni domanda.
- Ritmo: niente pause vuote. Lettura 3,5 s (o la durata della voce) + barra 5 s,
  risposta 3 s.
- Tutto si produce qui, nel motore: niente Canva né programmi esterni.
- **Copertine** (`miniatura.py`, analisi in `ANALISI-COPERTINE.md`): sempre due modelli.
  A "Sfida": raggiera blu, testo enorme in 3D (bianco + giallo, numeri in rosso),
  tricolore, mascotte QDI a sinistra, faccina 3D stupita a destra, bollino rosso
  "N DOMANDE", pillola di emoji. B "Anteprima": frase-sfida in alto + una domanda vera
  con le card A/B/C/D. C "Personaggio": personaggio inventato a sinistra (generato da
  `personaggi.py`, in `assets/personaggi`) + fasce colorate con scritte grandi a destra.
  D "Classico": fasce gialle sopra/sotto e raggiera azzurra (lo stile dei video vincenti del
  canale). E "Ritratto" (stile GK Smart Point): fondo scuro, 4 righe di testo enorme
  multicolore a sinistra, ritratto espressivo in cornice a destra (niente bandierina), scelto per tema da
  `assets/personaggi/ritratti/<tema>-<posa>.png`.
  Mai solo testo su fondo piatto.
- **Analisi miniature (10/12/2026)**: le copertine dei quiz che crescono **mostrano il gioco** (griglia con
  l'intruso, due immagini con VS, classifica TOP 10, griglia di personaggi), con un numero grande e al massimo
  4-5 parole. La nostra copertina migliore è il modello B "Anteprima" con una domanda vera. Quindi: preferire
  B e i modelli che mostrano il contenuto; la sfida generica ("Se ne fai 30 sei un genio") solo insieme al
  tema scritto grande. Confronto settimanale: `notizie-video-factory/scripts/miniature.py --nicchia quiz --quiz --min-minuti 4`.
- **Personaggi, film e famosi (decisione di Secondo, 01/12/2026)**: nei quiz di riconoscimento
  ("Indovina il personaggio dalla voce/dalle emoji/dalla scena") si usano le immagini dei
  personaggi originali, rielaborate nello stile QDI (cornice, sfondo, effetti), e brevi spezzoni
  audio originali (voce del personaggio, pochi secondi) come riferimento del gioco. Spezzoni il più
  corti possibile e sempre dentro la grafica del quiz, mai scene lunghe. Mai riusare il montaggio
  di altri canali. Rischio noto e accettato: Content ID può reclamare i guadagni di quel video.
  Dove trovare voci e scene: `FONTI-CLIP.md`.
- **Barra del tempo**: `assets/brand/barra.mov`, creata da `crea_barra.py` (la mascotte 3D ride, ci pensa, si spaventa).
  La vecchia è `barra-vecchia-qdi.mov`. Sigla, CTA e outro sono
  rifatti il 15/12/2026 da `crea_clip.py` (logo 3D, pezzi grafici in `logo3d.py`); le vecchie sono `*-vecchia-qdi.mp4`. I riquadri
  dell'outro stanno dove stavano prima, il cerchio al centro è per il pulsante Iscriviti di YouTube.
- **Domande a tutto schermo nel 16:9** (ok di Secondo, 15/12/2026): `"domande_grandi": true` in `brand.json`. Transizione fra i
  livelli: "Ora si fa dura!" (`crea_clip.py transizione`); la vecchia è `transizione-vecchia-qdi.mp4`.
- **Font unico dal 15/12/2026 (scelto da Secondo): QuizTondo** (`assets/fonts/QuizTondo-Regular.ttf`), per video, copertine,
  logo e banner. È Luckiest Guy (Google Fonts) sistemato da `crea_font.py`: solo maiuscole e accenti centrati. Non usare il
  Luckiest Guy originale: le minuscole escono miste. Non ha il simbolo √. Anton e Bebas restano solo per i video vecchi.
- I testi si adattano da soli allo spazio (`grafica.riquadro`): domande e spiegazioni lunghe si rimpiccioliscono. Risposte
  sopra i 22 caratteri escono piccole: meglio accorciarle.
- Il formato reel (9:16) usa barra, logo, mascotte, sfondi ed effetti QDI; le clip
  intro/CTA/outro sono 16:9 e restano solo nel formato YouTube.
- Nuove grafiche: si mettono in `assets/brand/` e si collegano in `brand.json`.

## Audio
- **Voce narrante**: legge il gancio, annuncia i livelli, legge ogni domanda e la
  risposta giusta. **Voce scelta da Secondo: "Kira" (Google AI Studio), espressione
  "promozione", stile "High energy, elongate vowels"** — femminile, giovane, squillante.
  Mai voci maschili (Puck bocciata) né voci Microsoft (robotiche).
- **Processo voce** (il piano gratuito Gemini dà solo 10 frasi TTS al giorno, niente
  fatturazione): `python voce.py --copione quiz/x.json` → Secondo legge il copione in
  AI Studio e manda un **audio unico** → `python importa_voce.py quiz/x.json --audio
  voce.wav --trascrivi` lo taglia nelle frasi (`.cache_voce/esterna`) → `build.py`.
  L'API Gemini (`voce.py`, `brand.json` → `"voce"`) serve solo a ritoccare singole frasi.
- **Gancio**: il quiz entra nel vivo entro 7–10 s (max 20 s); la voce dice subito la
  parola chiave del quiz, la stessa di titolo, descrizione e tag (`"voce": {"hook"}`).
- Se la voce non è disponibile: **solo musica di sottofondo** + effetti QDI
  (`assets/sfx`: pop alla domanda, click a ogni numero della barra, brillio alla
  risposta giusta, whoosh sui cartelli). Mai video muti.
- **Regola fissa sulla musica (Secondo, 16/12/2026)**: la musica di sottofondo si prende **sempre e solo** da `00 MUSICA` (decisione di David, 16/12/2026). Mai crearla col programma, mai scaricarne altra. Si **variano e si mescolano** brani e gruppi diversi nello stesso video, partendo da quelli usati meno di recente. Citazione in descrizione se il Word la chiede.
- Musica: sul PC dall'archivio `..\00 MUSICA` (gruppo ALLEGRA; NATALE se il titolo parla di Natale;
  altro gruppo col campo `"musica_gruppo"` nel quiz). Nel cloud e per i quiz già fatti da `assets/musica`.
  Le citazioni Creative Commons entrano da sole in descrizione. Sempre **a rotazione**: ogni quiz
  nuovo parte dal brano dopo quello del quiz precedente, i brani si susseguono con
  dissolvenza. Registro in `musica-usata.json`. La musica tace sotto le clip QDI che
  hanno il loro audio. Mai musica coperta da copyright.
- Consegna: stereo 44,1 kHz, −14 LUFS.

## Calendario e approvazione (decisi da Secondo il 10/12/2026)
- **Dal 16/12/2026 4 quiz lunghi a settimana: lunedì 18:00, mercoledì 18:00, venerdì 18:00, sabato 16:00** (deciso da Secondo il
  16/12/2026; prima erano 3: lunedì, giovedì, sabato). Orari e durata dall'analisi dei
  concorrenti (`notizie-video-factory/scripts/concorrenti.py`, 10/12/2026): i video andati meglio escono
  di sabato e giovedì, verso le 16-18, e durano 10-15 minuti.
- **Quando il pubblico di Quiz Divertenti Italia è su YouTube** (Studio, ultimi 28 giorni, letto il 17/12/2026, ora italiana; dati solo di
  questo canale, quelli delle notizie sono diversi):
  - Punta: lunedì, martedì, mercoledì e venerdì **19-21**; giovedì 20-21; **domenica 18-21, la più lunga**. Sabato nessuna punta, ma pubblico alto e costante dalle 12 alle 22.
  - Fascia forte: lunedì, mercoledì e giovedì dalle 17 alle 22, martedì e venerdì dalle 16, sabato e domenica dalle 12. Nel fine settimana il pubblico
    comincia ad arrivare dalle 9, negli altri giorni dalle 13-14.
  - Gli orari fissi vanno bene così: le 18:00 escono un'ora prima della punta, le 16:00 del sabato stanno nella fascia forte.
  - YouTube precisa che data e ora non risultano influenzare direttamente il rendimento a lungo termine.
- **Rinforzo di Natale 2026 (ordine di Secondo, 16/12/2026)**: il calendario normale resta, in più un quiz al giorno il 24, 25 e 26/12.
  Giovedì 24 ore 16:00 (uscita extra): quiz di Natale con le scene dei film (`quiz/natale-scene-film.json`, già montato; i cartoni animati restano un'idea per dopo). Venerdì 25 ore 18:00: cucina e
  dolci italiani. Sabato 26 ore 16:00: TV e spettacolo italiani dagli anni '60 ai '90. Si preparano in anticipo il 19, 21 e 23/12.
  Sono quiz per tutta la famiglia, NON "per bambini": l'impostazione YouTube resta "non per bambini". Il piano della settimana riporta questi temi.
- **Idee di Secondo da fare (16/12/2026)**: hanno la precedenza sui temi scelti dal piano, anche se il tema è uscito da meno di 2 settimane.
  1. **PRIORITÀ ALTA, lunedì 21/12 ore 18:00: quiz su "Mamma, ho perso l'aereo" (film 1 e 2).** Titolo proposto: "QUIZ MAMMA HO PERSO L'AEREO 🏠 50 Domande:
     Solo i VERI FAN Sanno Rispondere a Tutte!". Riferimento: Guessr, youtu.be/LA_iNnv1Pdg (60 domande, 15:25, 24.000 visualizzazioni in 4 giorni, 589.000
     iscritti). Da copiare solo la struttura: domande nell'ordine della storia (famiglia, desiderio e ladri, solo in casa, attori, trappole, New York, finale);
     un'immagine del film in ogni domanda con cornice di lucine e neve; colore diverso a ogni domanda; qualche "completa la battuta"; numero dentro
     un oggetto del film (il secchio di vernice); copertina con una domanda vera, "CHI È?", e 3 risposte. Domande, testi e grafica nostri, nomi e battute della versione
     italiana. Immagini: regola e rischio Content ID scritti sopra; diverse dalle scene del quiz del 24/12. Non ripetere le domande del quiz del 19/12
     (nome del bambino, volo per Parigi). Altri film di Natale famosi (Il Grinch, Una poltrona per due): stesso formato, solo se questo va bene.
     **BASE GIÀ PRONTA (notte del 16/12/2026): `quiz/mamma-ho-perso-aereo.json`**. Domenica 20/12 NON scegliere un altro tema e NON riscrivere le domande. Restano: voce
     (`importa_voce.py quiz/mamma-ho-perso-aereo.json --gemini --trascrivi`), montaggio con `build.py ... --formato youtube` (NON `fabbrica.py`: rifarebbe altre copertine), copertine già
     fatte da `python copertina_film.py quiz/mamma-ho-perso-aereo.json` (`out/mamma-ho-perso-aereo-copertina-A/B.jpg`, la A è la scelta). NON lanciare `cerca_foto.py`: toglierebbe le scene.
     Controllare con la voce vera il gancio (`gancio_scene`, 6-8 s, prima domanda entro 10 s). Trama, attori, battute e curiosità vengono da Wikipedia e Wikiquote
     in italiano; i dettagli delle trappole (domande 3, 8-11, 24, 26, 29-31) e le curiosità 18, 35, 36, 38, 46 vanno ancora verificati sul web PRIMA della voce. Neve leggera con `crea_neve.py`, se il tempo basta. Poi la cartella in DA CONTROLLARE e l'ok di Secondo.
  2. **Priorità medio-bassa, mercoledì 30/12 ore 18:00 o primo posto libero dopo le feste: 100 domande di cultura generale, circa 30 minuti.** Riferimento: Hero Quiz,
     youtu.be/MTRum5bxEJo (100 domande, 29:51, 268.000 visualizzazioni in 2 mesi, 1.550.000 iscritti). Per Secondo il formato funziona con **100 domande e durata
     vicina a 30 minuti**: eccezione al limite di 20 minuti. Circa 18 s a domanda tutto compreso, foto in ogni domanda, temi mescolati (geografia, bandiere,
     storia, vero o falso, loghi, personaggi), copertina col "100" gigante. Domande diverse dai quiz già usciti. Verificare ogni risposta: nel loro video
     il pianeta più vicino al Sole risulta Venere, ma è Mercurio.
- **Regola della costanza (Secondo, 16/12/2026)**: conta pubblicare con regolarità, non il tema o l'orario esatto. Tema e orario li
  sceglie Claude senza chiedere; mai saltare un'uscita. Obiettivo: aumentare un po' alla volta fino a **1 quiz al giorno**. L'ok sul video
  finito resta obbligatorio. Prima di preparare un quiz guardare in `pubblicati.json` (`uscita`) e in DA CONTROLLARE se il posto di
  domani è già occupato: in quel caso non si prepara niente.
- **Titoli (Secondo, 16/12/2026)**: usare parole che la gente conosce e cerca davvero + una sfida. Modello: "50 Domande di CULTURA
  GENERALE 🇮🇹 Solo i VERI ITALIANI Sanno Rispondere a Tutte!". Prima la parola chiave del tema (domande di cultura generale, quiz...),
  poi la sfida (solo i veri italiani / i veri esperti sanno rispondere). Stesse parole in descrizione e primi tag.
- Il giorno prima, la preparazione automatica fa tutto fino al video finito e manda a Secondo
  **"Video pronto per essere caricato: controllalo"**. **Niente caricamento senza il suo ok.** Se chiede
  correzioni si corregge e si rimanda; con l'ok si pubblica come dice la sezione 7 di `REGOLE-COMUNI-QUIZ.md`
  (subito, oppure non in elenco e poi pubblico all'ora stabilita: `--non-in-elenco --uscita-prevista "AAAA-MM-GG HH:MM"`, poi `rendi_pubblico.py`).
  **Dove li trova Secondo**: video, 3 copertine e `LEGGIMI-cosa-controllare.txt` (titolo, descrizione, tutte le domande con la
  risposta giusta) vanno copiati in `C:\Users\Admin\Desktop\VIDEO AI\YOUTUBE\01 CANALI ATTIVI\Quiz Divertenti Italia\02 VIDEO\DA CONTROLLARE\<data uscita> <giorno> <ora> - <tema>\`
  (`VIDEO.mp4`, `copertina-A/B/C.jpg`); nel messaggio "Video pronto" si scrive quella cartella. Dopo la pubblicazione la cartella
  si sposta in `Quiz Divertenti Italia\02 VIDEO\PUBBLICATI\`.
  Quando la qualità sarà stabile, Secondo deciderà se passare alla pubblicazione automatica.
- Catena: tema → `quiz/<nome>.json` (circa 50 domande verificate, 3 livelli) →
  `python importa_voce.py quiz/<nome>.json --gemini --trascrivi` (voce Kira in 3-4 richieste, frasi
  allineate con la trascrizione sul PC) → `python fabbrica.py quiz/<nome>.json --solo-video` (video + copertine).
- **Tema dal piano della settimana**: se esiste `C:\Users\Admin\Desktop\VIDEO AI\notizie-video-factory\piani\<lunedì della settimana>.md`, il tema e il titolo del quiz sono quelli scritti lì per quell'uscita (sezione 4). Si cambia solo se nel frattempo è uscito qualcosa di molto più forte, spiegandolo a Secondo.
- **Temi dai numeri**: prima di scegliere, `python scripts/viralita.py --nicchia quiz` e il rapporto
  concorrenti in `notizie-video-factory/viralita/`. Formati che hanno fatto il botto su canali piccoli:
  "Quanto ne sai davvero? 50 domande", "Preferiresti…? 50 scelte", "Indovina il logo in 3 secondi",
  "50 domande per veri esperti", "L'esame di quinta elementare del 1960: tu lo passeresti?",
  "Sei italiano? Allora devi sapere queste 50 risposte". Parole forti nei titoli: indovina, 50 domande,
  quanto ne sai, in 3 secondi, solo i veri esperti, riesci, davvero, sfida.
- **Gancio: vale la formula della sezione 3 di `REGOLE-COMUNI-QUIZ.md`** (nome del quiz nelle prime parole, 6-8 s, scene diverse ogni 2 s; 16/12/2026).
- **Gancio** (`"voce": {"hook"}`): niente "Benvenuto", al massimo 10-12 parole (4-5 secondi): tema con la
  parola chiave + sfida (es. "L'esame di quinta elementare: cinquanta domande. Tu lo passi? Via!"). Il "resta
  fino alla fine, l'ultima è la più difficile" non va più nel gancio: lo dice Kira in mezzo al video.
- Frasi nuove di un quiz già registrato: `python importa_voce.py quiz/x.json --mancanti --gemini --trascrivi`
  (una richiesta). Se Gemini ne legge solo una parte, le mancanti si fanno una per una con `voce.di()` e si
  copiano in `.cache_voce/esterna/<firma>.wav`.

## Interazione nei quiz lunghi (logica di Secondo, 15/12/2026: obbligatoria nei quiz nuovi)
- **Curiosità in ogni risposta**: campo `spiegazione` in tutte le domande, massimo 60 caratteri, un fatto vero e verificato che
  aggiunge qualcosa (non ripete la risposta). Nelle 10-15 più belle Kira la dice anche a voce, con `voce_risposta`
  ("Risposta B: Mercurio! Lì un anno dura solo 88 giorni."). Serve anche contro i "contenuti ripetitivi" di YouTube.
- **Pagella finale** ("Scopri il tuo punteggio!"): tre fasce (fino al 40%, all'80%, al 100%) con tre nomignoli simpatici legati al
  tema, mai offensivi. Automatica dal tema (`voce.PAGELLE`); nel quiz si può scrivere `"pagella": "calcio"` oppure tre nomignoli su
  misura `"pagella": ["Cerchi ancora la bussola", "Viaggiatore esperto", "Cristoforo Colombo"]` (massimo 28 caratteri), o `false`.
  Meglio su misura. Nei quiz nuovi NON scrivere `voce.finale`: la frase di Kira con i nomignoli si crea da sola.
- **Domanda bonus** ("Chi preferisci?", senza punti): SOLO due scelte, ognuna con un'azione diversa, e le azioni cambiano da un
  bonus all'altro (mi piace, commenta X, iscriviti, condividi). Mai una terza opzione. Nel quiz:
  `"bonus": [{"a": "Goku", "b": "Vegeta"}, {"a": "Vino", "b": "Caffè", "domanda": "A cosa non rinunci?", "emoji_a": "1f377", "emoji_b": "2615"}]`.
  Posto e azioni girano da soli; facoltativi `dopo`, `azione_a`, `azione_b`, `img_a`, `img_b` (immagini 16:9 circa). Nomi corti.
  **3-4 bonus ogni 50 domande**, sempre nei temi con personaggi (calcio, film, canzoni, anime, TV); negli altri 2-3 se viene naturale.
- **Foto vere nei bonus, quando possibile** (Secondo, 15/12/2026): nel quiz `foto_a` e `foto_b`, poi `python cerca_foto.py quiz/x.json`
  PRIMA del montaggio. Persone e luoghi (nome esatto della pagina Wikipedia): `"wiki | Alberto Sordi"`; oggetti e cibo: `"pexels | espresso coffee cup"` (in inglese);
  personaggi di film e anime: `"web | https://indirizzo/foto.jpg | Nome sito"`, trovata con Google Immagini. Guardare SEMPRE
  `out/<quiz>-provino-foto.jpg`: la prima ricerca di Totò ha dato la sua tomba. Deve essere il volto della persona, riconoscibile e da sola. Se non lo è: `python cerca_foto.py --prova "wiki | Totò"` mostra 12 alternative numerate in `out/prova-foto.jpg`, e si aggiunge `| numero` in fondo. Mai foto
  col marchio di un'agenzia. I crediti vanno da soli in descrizione. Senza foto adatta: emoji 3D, o il nome scritto grande.
  Per film e anime vale il rischio già accettato sopra (Content ID): immagini ferme, una per personaggio.
- **Durata**: con curiosità e bonus va bene fino a 20 minuti (questo vale più dei "10-15 minuti" scritti altrove).
- Da provare a vedere dai numeri: se sui bonus la curva di YouTube scende, se ne mettono meno.

## Quiz misti con scene di film (ordine di Secondo, 16/12/2026: vale per italiano e inglese)
Da sfruttare per i temi in tendenza (Natale, film, TV, cartoni). Modello: Fun Quiz Questions, "Can You Pass This Ultimate Christmas Quiz?"
(youtu.be/ytNRJLuPhkM: 65 domande, 19:51, 117.000 visualizzazioni in 11 giorni, canale da 296.000 iscritti). Si copia la **struttura**, mai montaggio o domande.
- **4 giochi che si alternano a ogni domanda**, ognuno col suo colore e il titolo del gioco in alto; circa 18 s a domanda; niente A/B/C/D:
  1. *Cultura generale*: immagine a sinistra, domanda a destra, barra, risposta scritta sotto.
  2. *Indovina il film*: scena di 5-8 s in cornice dorata → "IN PAUSA" con scena scurita e barra di 5 s → locandina o scena famosa col titolo.
  3. *Chi ha parlato?*: tabellone di 14 personaggi, onda sonora con la battuta, barra → personaggio evidenziato → scena col nome.
  4. *Come si chiama?*: una foto grande di un oggetto.
- Inizio: 12 secondi, "tieni il conto e scrivi il punteggio alla fine", poi subito la domanda 1. Voce pochissima ("Che film è?").
- **Clip**: siti in `FONTI-CLIP.md`. Audio in italiano per il canale italiano, in inglese per Panda. Scene diverse da quelle degli altri quiz e da quelle già usate da noi.
- **Diritti**: nessuno di quei siti dà il permesso di riuso, e il fatto che altri usino le scene non le rende libere. Possibili reclami (guadagni al
  proprietario), blocchi o rimozioni. Quindi: scene più corte possibile, sempre dentro la nostra grafica, mai canzoni, al massimo metà delle domande con
  scene; dopo il caricamento guardare in Studio la colonna "Restrizioni" PRIMA dell'uscita e sostituire le scene segnalate.
- **Programma**: `python quiz_misto.py quiz/x.json uscita.mp4` (esempio `quiz/natale-scene-film.json`; `--foto 3:2,3:r1.5` per i fotogrammi di prova), copertine `python copertina_misto.py quiz/x.json`.
  Controllare ogni scena: marchi, tricolori o sottotitoli stampati sopra, un solo personaggio che parla. Se la foto svela la risposta: `"copri": true`. Scene dei film senza audio.
- **SEO del modello**: titolo con sfida + parola chiave + numero ("Riesci a superare questo quiz di Natale? | 65 domande"); prime righe con la sfida e l'elenco
  dei giochi; circa 20 tag tutti sul tema (quiz di Natale, indovina il film di Natale, quiz di Natale per famiglie...); 3 hashtag; capitoli "Quiz di Natale parte 1...".
- Il nostro quiz di Natale con le voci dei film (02/12) ha fatto 235 visualizzazioni: le scene da sole non bastano, contano semplicità, varietà, titolo e copertina.

## Contenuto
- Formato YouTube di riferimento: 10–15 minuti, ~50 domande, 3 livelli di difficoltà
  crescente, capitoli in descrizione (vedi `ANALISI-RIFERIMENTI.md`).
- Ogni risposta va verificata: niente domande ambigue o con risposte contestabili.
- Risposte giuste distribuite tra A, B, C, D (mai prevedibili).

## Short promozionali (estratti del video lungo)
- Ogni video lungo pubblicato ha i suoi short: `quiz/shorts/<quiz>-shortN.json`, 5 domande
  "trappola" prese dal lungo (stesso testo e stesso ordine delle opzioni: così la voce di
  Kira è già registrata), formato reel 9:16, circa 60 s.
- Gancio clickbait nei primi 2 secondi (es. "Il 90% sbaglia queste 5 domande", "Ti sfido",
  "5 su 5? Sei un genio") e **finale che rimanda al video completo**: cartello "Prova il
  quiz completo" con la miniatura del lungo e la freccia verso il link. Mai finire sull'ultima
  domanda.
- **Pubblico 50-60+ anni: testi grandi** (domande, opzioni, titoli e intro; misure del reel in
  `build.py` → `_geometria`). Niente testi importanti nel 20% in basso, coperto dai testi di Shorts.
- Prima scena: **faccina 3D da social** per una risata (`emoji_intro` da `assets/brand/emoji3d`,
  Fluent Emoji di Microsoft, licenza MIT) con scritta a fumetto (`emoji_testo`: "AAAAH!",
  "MMM...", "MI SENTO STUPIDO!").
- Voce: `"solo_registrate": true` (una frase non registrata resta muta, mai un'altra voce).
  Frasi nuove: `python voce.py --copione quiz/shorts/*.json --mancanti` → audio di Kira →
  `python importa_voce.py quiz/shorts/*.json --mancanti --audio v.wav --trascrivi`.
- Musica: `--music` con un brano preciso, così gli short non spostano la rotazione dei quiz.
- Collegamento al lungo: link nella descrizione (automatico) + "Video correlato" impostato in
  YouTube Studio (l'API non lo permette).

## Pubblicazione
- Default: **non in elenco** (`--non-in-elenco`) finché Secondo non approva, oppure
  **pubblicato** secondo la sezione 7 di `REGOLE-COMUNI-QUIZ.md`. Mai `--pubblico` senza il suo ok sul video.
- Categoria 24 (Intrattenimento), lingua it, non per bambini.
- Ogni caricamento finisce in `pubblicati.json`; non si ricarica due volte lo stesso quiz.
- **Descrizione (modello "SEO 2BIS QDI" del corso La Mucca Rossa, automatico in `pubblica.py`)**:
  gancio con la parola chiave (2 righe, è `youtube.descrizione`) → ⏱️ CAPITOLI → 🔔 ISCRIVITI
  (`brand.json` → `iscriviti_link`) → 🔥 QUIZ SIMILI (ultimi 2 lunghi da `pubblicati.json`) →
  📂 PLAYLIST CONSIGLIATE → 💬 domanda per i commenti (`youtube.commento_cta`) → piè di pagina e hashtag.
- **Tema**: ogni quiz ha `youtube.tema` (cultura, hai_mai, loghi, bandiere, cibo, film, logica,
  grammatica, divertenti). Sceglie le 3 playlist consigliate (`brand.json` → `playlist_per_tema`)
  e il video entra da solo nella prima.
- **Parole chiave**: 2-3 principali, sempre le stesse in titolo, gancio della voce, descrizione e
  primi tag; al massimo 5 a coda lunga; il nome del canale fra i tag. Niente divagazioni.
- A mano in Studio (l'API non può): schermata finale, monetizzazione (questionario: "Nessuno dei
  contenuti precedenti"), video correlato degli short.
- Dopo 48-72 ore: percentuale di clic sotto il 3-4% → nuova copertina o titolo, al massimo 2-3 tentativi.
- **Doppiaggio automatico SPENTO** (Studio → Impostazioni → Impostazioni predefinite caricamento → Avanzate):
  le domande scritte a schermo sono in italiano, un video doppiato all'estero non si capisce e affossa il canale.
- **Seguire i numeri** (liveclass Mucca Rossa 19/11/2025): ogni settimana guardare i quiz più visti, capire cosa
  si ripete (tema, parole del titolo, copertina) e farne altri uguali finché rendono. Analisi dei titoli: all'IA
  solo il titolo, dicendo la verità su com'è andato, e chiedere perché e varianti con lo stesso schema.
- **Regola dei 33 video**: un formato o un canale si giudica dopo circa 33 video lunghi, non prima.

## Dalle lezioni del corso La Mucca Rossa (studiate il 10/12/2026)
- **Durata e pubblicità**: sopra gli 8 minuti si possono mettere le pubblicità a metà video. Una ogni 3 minuti
  circa, nelle pause fra un blocco di domande e l'altro (mai durante il countdown). Si impostano in Studio.
- **Niente saluti all'inizio**: Kira parte subito con la sfida ("Solo il 3% indovina tutte e 20...") nei primi
  7 secondi. Logo o sigla, se ci sono, solo dopo il gancio.
- **Gancio di attesa**: annunciare all'inizio che l'ultima domanda è la più difficile, per tenere fino alla fine.
- **Domanda per i commenti verso metà** ("scrivi quante ne hai indovinate finora"), invito principale a
  iscriversi verso i 3/4.
- **Finale secco**: niente "in conclusione" o saluti lunghi. Ultima risposta, punteggio, poi schermata finale di
  7-10 secondi con iscriviti + **un solo** quiz consigliato.
- **Parole chiave dette dalla voce** (YouTube usa i sottotitoli automatici per capire il tema): Kira nomina il
  tema con le parole del titolo ("quiz di cultura generale", "indovina la bandiera").
- **Scegliere i temi coi numeri**: vidIQ / ricerca YouTube sui quiz italiani, prendere i video con più
  visualizzazioni per ora e meno giorni; se i migliori hanno poche migliaia di visualizzazioni, il tema non ha mercato.
- **Rimettere in vita un quiz spento**: dopo 7-14 giorni con pochi clic, nuovo titolo e copertina.
- **Shorts su un canale separato** che rimanda ai quiz lunghi: non mischiarli sullo stesso canale.
- Guadagno medio della nicchia quiz: 1-3 dollari ogni 1.000 visualizzazioni, fra i più bassi. Conta il volume
  e la durata lunga.

## Idee di formato dal corso (da provare)
- **"Cosa preferisci?"**: due immagini, il pubblico sceglie. Kira presenta ogni sfida con una battuta
  di massimo 7 secondi ("Mangeresti più volentieri X o Y?") e passa alla successiva. Poco montaggio,
  adatto anche agli short.
- Quiz a tabella: numero, difficoltà, domanda, 4 risposte, giusta, spiegazione di massimo 30 parole
  (la spiegazione può diventare il testo della risposta letta da Kira).

## Ultimate Panda Quiz (canale inglese, 15/12/2026)
- **Prima di ogni lavoro leggi** `YOUTUBE\01 CANALI ATTIVI\Ultimate Panda Quiz\ISTRUZIONI E PROGRESSI - leggere sempre.md` e aggiornalo alla fine.
- Stesso motore, lanciato con `python panda.py <programma> ...` (marchio `brand-panda.json`, testi in `lingua_en.py`, grafiche in `assets/brand-panda/`). Senza `panda.py` resta tutto italiano.
- Quiz in `quiz/en/`. Voce: `python panda.py importa_voce.py quiz/en/x.json --gemini --trascrivi`; video: `python panda.py build.py quiz/en/x.json --formato youtube`;
  copertine `copertina_panda.py`; testi `testi_panda.py`. Curiosità detta a voce in OGNI risposta. **Caricamento**: `python pubblica_panda.py "<cartella>" --non-in-elenco --uscita-prevista "AAAA-MM-GG HH:MM"`, poi `rendi_pubblico.py` (chiave separata `YT_PANDA_REFRESH_TOKEN` nel `.env`; si ferma se il canale non è Panda). Solo dopo l'ok di Secondo. Mai `pubblica.py` per Panda.
- **Say the Word on Beat** (`say_the_word.py`): 4 parole per livello, 5 giri; le 4 parole in fila, dette ad alta voce, formano una **frase buffa**
  svelata alla fine in inglese corretto (cat-eight-hot-dog = "The cat ate a hot dog!"). La prima puntata ha la musica creata dal programma;
  **dalla prossima la base è un brano di `00 MUSICA`** (colonna "battiti" del catalogo): `say_the_word.py` va adattato prima di farne un'altra.
- **Famiglia di canali (Secondo, 16/12/2026)**: Panda e Quiz Italia hanno stesso stile e font; cambiano solo i colori (Panda azzurro e rosso).
- **Nome del canale sempre intero (David, 16/12/2026)**: di "Panda Quiz" ce ne sono tanti, noi siamo **Ultimate Panda Quiz**. Ogni volta che si cita il canale, a voce o
  scritto (iscriviti, logo, descrizione, commenti): "Subscribe to Ultimate Panda Quiz", mai solo "Panda Quiz". Il logo `logo.png` ha il nome intero. Senza esagerare: non si ripete di continuo.
- **Gancio e apertura come Quiz Divertenti Italia**: gancio brevissimo sul gioco (4-5 secondi, niente saluti né presentazioni), sempre **diverso da un video all'altro**, primo gioco entro
  10 secondi. La presentazione (livello `marchio` "Not just a panda quiz... ULTIMATE Panda Quiz!" oppure la sigla `intro.mp4`) va una volta sola, a un cambio livello; frasi da variare, non obbligatoria.
- **Il Panda è quello del profilo e del banner: non va modificato** (David, 16/12/2026). Il banner lo rifà David col font nuovo.
- **Ritmo e inviti nei giochi a immagini (David, 16/12/2026)**: tempo di risposta che cresce con la difficoltà (6,5 / 7,5 / 9 / 11 s; 3 differenze 14 / 15 / 17 / 18 s;
  ultimo livello 13 s), 1 secondo di respiro dopo ogni soluzione, una pausa col Panda ogni 6-8 livelli (tieni il conto, gioco preferito, quante finora, manda a un
  amico, iscriviti) e circa 4 "preferisci?" con un'azione diversa per ogni foto, detta da Kira (like, commenta X, iscriviti, condividi).
- **Giochi a immagini** (`gioco_immagini.py`, battute con `registra_battute.py`): intruso, ombra, pezzo mancante, oggetto nascosto, scelta fra 2 foto,
  conta, coppia uguale, memoria, segui il regalo, differenze, zoom. Musica dall'archivio (campo `musica`: titoli o gruppi). Copertine: `copertina_odd.py`. L'immagine è il gioco: niente versioni a solo testo.
- Cause della sospensione, idee recuperabili e cosa fare alla risposta di YouTube: `YOUTUBE\01 CANALI ATTIVI\Ultimate Panda Quiz\PIANO DI RIENTRO - leggere prima.md`.
