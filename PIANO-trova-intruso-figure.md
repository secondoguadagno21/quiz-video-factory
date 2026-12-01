# Prossimo video: Trova l'intruso CON LE FIGURE (emoji)

Richiesta di David (30/11/2026): il prossimo "Trova l'intruso" si fa con le figure, come i video qui sotto.

## Video di riferimento (dati YouTube del 30/11/2026)
| Video | Canale | Visual. | Durata | Uscita |
|---|---|---|---|---|
| Trova l'intruso - Edizione Inverno ❄️☃️🤍 \| Facile, Medio, Difficile, Impossibile | Quiz Genio | 78.596 | 20:51 | 22/11/2026 |
| 50 Domande Trova l'Intruso per Mettere alla Prova il tuo QI 🍊🌈👀 | Quiz Genio | 63.023 | 18:47 | 11/10/2026 |
| Trova l'Intruso…! Edizione Estrema 😎💩🔍 | Ape Quiz | 98.946 | 58:31 | 08/03/2025 |
| Trova l'intruso \| Facile, Medio, Difficile, Impossibile - 50 livelli incredibili | Quiz Genio | 21.590 | 18:30 | 28/10/2026 |
| Trova l'intruso - Edizione Mare! 🐬🐚🦑 | Ape Quiz | 36.666 | 21:03 | 13/04/2025 |

Link: EQ3LzPXTwfQ, 7Il8SdbTvFg, zmG0RvGDbnY, D-6g7JST9gc, dhB7dqdYXr0 (youtube.com/watch?v=...)

## Cosa hanno in comune
- **Formato**: ogni livello è una griglia di emoji tutte uguali con UNA diversa. Circa 50 livelli
  in 18–21 minuti (~20 s a livello), divisi in 4 livelli: **Facile, Medio, Difficile, Impossibile**.
  Più si sale, più la griglia è fitta e la differenza è piccola.
- **L'intruso** è quasi sempre la stessa emoji ritoccata: colore diverso (barba arcobaleno, denti
  d'oro), un dettaglio in più o in meno (apparecchio, dente mancante), specchiata o ruotata. Nei
  livelli facili è un'emoji diversa ma della stessa famiglia (conchiglia fra i delfini, squalo).
- **Edizioni a tema**: Inverno, Mare, Frutti tropicali, Natale. **A dicembre: "Edizione Natale"**.
- **Copertina**: titolo enorme "TROVA L'INTRUSO" (bianco + giallo, contorno scuro) su fascia
  colorata, sotto una griglia fitta su fondo bianco con 1–2 intrusi ben visibili; a volte la parola
  del tema in giallo ("DELFINO") o il bollino "DIFFICILE".
- **Titolo**: "Trova l'intruso - Edizione <Tema> <3 emoji> | Facile, Medio, Difficile, Impossibile".
- **Tag**: trova l'intruso, trova l'emoji diversa, individua l'emoji diversa, trova il diverso,
  quiz emoji, sfida emoji, test visivo, test di vista, quiz facile medio difficile impossibile,
  quiz per adulti, quiz per bambini, quiz famiglia, + tag del tema (quiz natale, quiz inverno...).
- Nella descrizione: "Scrivi le tue risposte nei commenti" + iscriviti.

## Cosa serve nel motore (quiz-video-factory) prima di girarlo
1. Nuovo tipo di schermata in `build.py`: griglia di emoji (righe x colonne per livello) con barra
   QDI di 5 s (o 10 s nei livelli difficili), poi **cerchio rosso che rivela l'intruso** + brillio.
2. Generatore di intrusi con Pillow: dall'emoji base crea la versione diversa (cambio colore,
   specchio, rotazione, dettaglio tolto/aggiunto). Emoji 3D Microsoft Fluent (licenza MIT):
   ne abbiamo ~200 in `assets/brand/emoji3d`; per i temi (Natale) se ne aggiungono altre.
3. Voce di Kira solo per intro, livelli, qualche "dove si nasconde?" e il finale: il copione è
   corto, la parte grossa è musica + effetti.
4. Copertina "griglia" già pronta: script `copertina_griglia.py` (usato per
   `trova-intruso-miniatura-d.jpg`), da portare dentro `miniatura.py` come modello nuovo.
5. Short: 4–5 griglie difficili per short, come per il video con le parole.
