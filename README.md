# La Gazzetta del Fantabebeto

Il giornale della lega: https://kradeee.github.io/gazzetta-fantabebeto/

Sito statico, senza dipendenze esterne. Ogni cartella con un `numero.json` è un numero del giornale. La homepage (`index.html`) mostra il più recente con classifica, risultati e squadre, e li raccoglie tutti in Edicola.

## Pubblicare un nuovo numero

1. Crea una cartella, per esempio `giornata-20/`, con dentro:
   - `contenuti.json`, i testi e i dati delle pagine
   - `numero.json`, titolo, data, etichette, indirizzi delle pagine e testi alternativi (copia quello di `natale-2026/`)
   - `vignette/01.jpg`… e `pagine/01.jpg`…
   - il PDF indicato in `numero.json`
2. Lancia `python3 redazione.py`. Rigenera le pagine dei numeri (`build.py`) e la homepage. Per creare le immagini leggere serve Pillow (`pip install pillow`).
3. Fai commit e push. GitHub Pages pubblica dal ramo `main`, cartella principale.

## Cronache delle giornate

- `cronache/testi/NN.txt`, il testo della giornata: `=== SQUADRA 2-1 SQUADRA` apre una partita, `## TITOLO` una rubrica. Tabelle, elenchi, barre e quadratini vengono impaginati da soli.
- `cronache/cronache.json`, titolo, risultati ufficiali e fantapunti. Se il testo riporta un risultato diverso, `redazione.py` avvisa.
- `cronache/vignette/NN.jpg`, la vignetta.

## Correzioni

Per correggere un testo modifica `contenuti.json` (o `cronache/testi/NN.txt`) e rilancia `redazione.py`. I file `index.html` sono generati e le modifiche fatte a mano si perdono.

Le pagine chiedono ai motori di ricerca di non indicizzarle (`noindex`).

Vignette e cronache politiche sono satira. Font Barlow Condensed, Lora e Playfair Display, licenza SIL OFL.
