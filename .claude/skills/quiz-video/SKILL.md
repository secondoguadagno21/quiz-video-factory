---
name: quiz-video
description: Produce, dalla A alla Z, i video del canale YouTube "Quiz Divertenti Italia" (QDI) con il motore di questo repository - quiz in JSON, copione per la voce di Kira, montaggio YouTube 16:9 e short 9:16, sottotitoli SRT, copertine, titolo/descrizione/tag e pubblicazione programmata. Da usare quando David (Secondo) chiede un video quiz, un quiz nuovo, gli short di un quiz, le copertine, i tag o il caricamento su YouTube.
---

# Video quiz di Quiz Divertenti Italia

Le regole fisse del canale stanno in `CLAUDE.md` (brand, voce, musica, short, pubblicazione):
leggile sempre prima. Qui c'è il **procedimento**. Parla in italiano semplice: David non è
un tecnico e lavora su Windows.

## 1. Il quiz (`quiz/<nome>.json`)
- ~40-45 domande, 3 livelli (`"capitoli": [[0,"Livello 1 - Facile"],[14,"Livello 2 - Medio"],[28,"Livello 3 - Difficile"]]`),
  10-15 minuti. Ogni risposta verificata, giuste distribuite fra A/B/C/D.
- Per domanda: `q` (testo a schermo), `opzioni`, `giusta` (0-3), `spiegazione` (MAIUSCOLO, a schermo),
  e la voce da presentatrice: `voce_domanda` ("Domanda 1! Mela, Banana, Carota, Pera. Chi è l'intruso?
  Avete cinque secondi!") e `voce_risposta` ("L'intruso è... Carota! È un ortaggio...").
- `"voce"`: `hook` (benvenuto + parola chiave del titolo, entro 10 s), `livelli` (frase per ogni
  cambio livello, con le CTA like/iscriviti e "scrivete il punteggio"), `finale` (fasce di punteggio).
- `"youtube"`: `titolo` (≤100 caratteri), `descrizione`, `hashtag`, `tag` (≤480 caratteri, parole
  cercate davvero: autocompletamento YouTube), `categoria: 24`, `miniatura` (testi delle copertine).
- Esempio completo: `quiz/trova-intruso.json`.

## 2. La voce di Kira (la registra David)
1. `python voce.py --copione quiz/<nome>.json` → `out/<nome>-copione.txt`, una frase per blocco.
2. David lo legge con Kira in Google AI Studio (espressione "promozione", stile "High energy,
   elongate vowels") e manda **un audio unico**.
3. `python importa_voce.py quiz/<nome>.json --audio voce.wav --trascrivi` lo taglia nelle frasi
   (`.cache_voce/esterna`, non va su GitHub). Gemini TTS solo per ritoccare 1-2 frasi (10/giorno gratis).

## 3. Montaggio e controllo
- `python build.py quiz/<nome>.json --formato youtube` → `out/<nome>.mp4` (+ timeline .json per i capitoli).
- Controlla sempre qualche fotogramma (ffmpeg `-ss T -frames:v 1`) e la durata prima di consegnare.
- Sottotitoli: trascrivi il video finito con faster-whisper (parole con tempi) e allinea al testo esatto
  del copione (difflib) → `out/<nome>.srt`. Su Windows lancia Python con `-X utf8`.

## 4. Copertine
- `python miniatura.py quiz/<nome>.json` → modelli A "Sfida", B "Anteprima" (domanda vera), C "Personaggio".
- `python copertina_griglia.py <emoji> <intruso> <riga> <col> <out.jpg>`: griglia di emoji con un intruso
  (stile dei video "Trova l'intruso" più visti). Emoji in `assets/brand/emoji3d` (Fluent, MIT).
- Mai foto di persone reali o personaggi protetti. Consiglia a David "Testa e confronta" in Studio.

## 5. Pubblicazione
- `python pubblica.py quiz/<nome>.json --video out/<nome>.mp4 --miniatura out/<nome>-miniatura-b.jpg --non-in-elenco`
  `--uscita-prevista "AAAA-MM-GG HH:MM"` (ora italiana), poi `python rendi_pubblico.py ID` a quell'ora; se è già l'ora giusta, `--pubblico`.
  Regola completa: sezione 7 di `REGOLE-COMUNI-QUIZ.md`. **Sempre e solo dopo l'ok di David sul video.**
  `--prova` mostra tutto senza caricare. Ogni caricamento va in `pubblicati.json`.
- L'accesso ha anche lo scope `youtube.force-ssl`: si possono cambiare stato (videos.update), caricare
  i sottotitoli (captions.insert) e scrivere il primo commento (commentThreads.insert). Fissare il
  commento e il "Video correlato" degli short si fanno solo a mano in Studio.
- Quota API: 10.000 unità al giorno, un caricamento costa 1.600 (circa 6 video al giorno).

## 6. Short promozionali (dopo il lungo)
- `quiz/shorts/<nome>-shortN.json`: 5 domande con **stesso testo e ordine** del lungo, hook clickbait,
  `"solo_registrate": true`, CTA finale "Prova il quiz completo" con la copertina del lungo, link al lungo
  in descrizione. Esempi: `quiz/shorts/trova-intruso-short1..9.json`.
- La voce si riusa: si ritaglia dalla frase del lungo togliendo "Domanda 41!" (faster-whisper trova
  l'inizio della prima opzione) e si salva in `.cache_voce/esterna` con `voce.firma(testo_nuovo)`.
  Da registrare restano solo hook e CTA: `python voce.py --copione quiz/shorts/<nome>-short*.json --mancanti`.
- `python build.py quiz/shorts/<nome>-shortN.json --formato reel --music "assets/musica/<brano>.mp3"`
  (un brano diverso per short, così la rotazione dei lunghi non si sposta).
- Programmali **uno al giorno alle 18:00** con `--programma`, mai tutti insieme.

## Fonti per voci e scene di film
Siti segnalati da David in `FONTI-CLIP.md` (Yarn, PlayPhrase in italiano, clip.cafe, Giphy, BoxOfficeAnimationITALIANO).

## Prossimo lavoro in programma
`PIANO-trova-intruso-figure.md`: "Trova l'intruso" con le figure (griglie di emoji), Edizione Natale.
