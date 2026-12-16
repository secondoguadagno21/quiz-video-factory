# Regole comuni: Quiz Divertenti Italia e Ultimate Panda Quiz

Decisione di David, 16/12/2026: i due canali parlano della stessa cosa (quiz), quindi regole, scene e tecniche stanno in un posto solo e si usano in entrambi.
**Leggere questo file prima di ogni quiz, italiano o inglese.** Qui sta ciò che vale per tutti e due; ciò che vale per un canale solo resta nella sua parte
(`CLAUDE.md` per l'italiano; `ISTRUZIONI E PROGRESSI - leggere sempre.md` nella cartella di Panda). Se due regole si contraddicono, vale la più recente di David.
Tecnica nuova che funziona su un canale: si scrive qui e si prova anche sull'altro.

## Cosa cambia fra i due canali
| | Quiz Divertenti Italia | Ultimate Panda Quiz |
|---|---|---|
| Lingua e pubblico | italiano, famiglie e over 50 | inglese, ragazzi, internazionale |
| Colori | blu e giallo limone | azzurro e rosso |
| Mascotte | faccina QDI | il Panda |
| Comando | `python build.py ...` | `python panda.py build.py ...` |
| Caricamento | `pubblica.py` | `pubblica_panda.py` |

Uguali: font QuizTondo, logo 3D, card bianche col bordo blu scuro, voce femminile squillante, stessa struttura.

## 1. Immagini: mai più quiz di solo testo (David, 16/12/2026)
- **Ogni quiz nuovo ha le foto.** Obiettivo su 50 domande: circa 10-15 domande con la foto da guardare mentre si gioca, e la foto nella risposta
  ogni volta che c'è qualcosa da mostrare (persona, città, cibo, animale, oggetto). Le altre restano a testo: serve varietà, non tutto uguale.
- **Nella risposta**: il volto, il luogo o la cosa di cui si parla. Esempio di David: "Chi ha scritto Jingle Bells?" -> foto di James Pierpont col nome.
- **Nella domanda**: la foto aiuta o incuriosisce, ma **non deve svelare la risposta** (attenzione a scritte, insegne e bandiere).
- Nel quiz, per ogni domanda: `"foto_domanda"` e `"foto_risposta"`, stesse forme dei bonus: `"wiki | Charles Dickens"`, `"pexels | poinsettia"`,
  `"web | indirizzo | sito"`, e `| 3` in fondo per il terzo risultato. Poi `python cerca_foto.py quiz/x.json` PRIMA del montaggio. Vale per `build.py`, quindi per tutti e due.
- **Guardare SEMPRE il provino** `out/<quiz>-provino-foto.jpg`: nel quiz di Natale la ricerca ha dato biscotti per "carbone", una pallina per "vischio" e una
  cartina d'Italia per "Gubbio". Alternative numerate: `python cerca_foto.py --prova "pexels | ..."`.
- Solo foto libere (Wikimedia, Pexels), crediti automatici in descrizione. Personaggi di film e cartoni: vale la regola sul rischio scritta in `CLAUDE.md`.
- Se un formato nasce con le immagini, non si trasforma in testo: lì l'immagine è il gioco.

## 2. Giochi da alternare
Non due video di fila con lo stesso gioco. In un quiz lungo, un minigioco diverso ogni 7-9 domande.
- **Quiz A/B/C/D** con foto (`build.py`).
- **Giochi a immagini** (`gioco_immagini.py`): intruso, ombra, pezzo mancante, oggetto nascosto, scelta fra 2 foto, conta, coppia uguale, memoria,
  segui il regalo, differenze, zoom. Nati su Panda. Per l'italiano il motore va ancora adattato (testi, colori, mascotte).
- **Parole a ritmo** (`say_the_word.py`): nato su Panda, in inglese.
- **Quiz misto con scene di film**: regole e limiti in `CLAUDE.md`.

## 3. Struttura del video
- Gancio di 4-5 secondi con la sfida, niente saluti, sempre diverso; prima domanda entro 10 secondi; la sigla solo a un cambio livello.
- Difficoltà che cresce; l'ultima è la più difficile e si annuncia a metà video.
- Curiosità vera in ogni risposta, mai la semplice ripetizione della risposta. In italiano Kira dice le 10-15 più belle, su Panda tutte.
- 3-4 "Chi preferisci?" con due sole scelte, ognuna con un'azione diversa. Iscriviti verso i 3/4, pagella o punteggio alla fine.

## 4. Scene
- Sfondo che cambia colore a ogni domanda, elementi che entrano con un rimbalzo, coriandoli sulla risposta giusta.
- Schermo pieno: niente zone vuote, niente cose coperte. Testi grandi, leggibili dal telefono.
- Scena con foto: foto a sinistra, risposte in colonna a destra con la barra del tempo sotto; nella soluzione, card verde e curiosità grande.
- **Atmosfera del tema**: per Natale `crea_neve.py` aggiunge una nevicata leggera al video finito. Per altri temi, un effetto altrettanto leggero.

## 5. Copertina
- Deve **mostrare il gioco**: una domanda vera con la sua foto e le risposte, massimo 4-5 parole di titolo. Niente faccine che coprono le risposte.
- Nel modello B: `"miniatura": {"domanda": 1, "foto_b": "assets/bonus/<quiz>/d02d.jpg"}`. Faccine a tema: `faccia_a`, `faccia_b`, `faccia_c`, `emoji_a`, `emoji_c`.

## 6. Musica, diritti, controlli
- Musica solo da `00 MUSICA`, brani variati, citazione in descrizione se il Word la chiede.
- Mai copiare video, montaggi o domande di altri canali: si copia solo l'idea.
- Fatti verificati, niente domande ambigue. Volume -14 LUFS, picco sotto 0. Guardare un fotogramma di ogni domanda e di ogni risposta.
- Niente caricamento senza l'ok di David.
- **Due chat insieme**: il montaggio cancella la cartella `.tmp`. Se un'altra chat sta montando, lanciare con `QDI_TMP=.tmp_nome`.
