# La Gazzetta del Fantabebeto

Il giornale della lega: https://kradeee.github.io/gazzetta-fantabebeto/

Sito statico, senza dipendenze esterne. Ogni cartella con un `numero.json` è un numero del giornale. Il più recente finisce in prima pagina, gli altri nella sezione «I numeri precedenti».

## Pubblicare un nuovo numero

1. Crea una cartella, per esempio `giornata-20/`, con dentro:
   - `contenuti.json`, i testi e i dati delle pagine
   - `numero.json`, titolo, data, etichette, indirizzi delle pagine e testi alternativi (copia quello di `natale-2026/`)
   - `vignette/01.jpg`… e `pagine/01.jpg`…
   - il PDF indicato in `numero.json`
2. Lancia `python3 build.py`. Per creare le immagini leggere serve Pillow (`pip install pillow`).
3. Fai commit e push. GitHub Pages pubblica dal ramo `main`, cartella principale.

Per correggere un testo modifica `contenuti.json` e rilancia `build.py`. I file `index.html` sono generati e le modifiche fatte a mano si perdono.

Le pagine chiedono ai motori di ricerca di non indicizzarle (`noindex`).

Vignette e cronache politiche sono satira. Font Barlow Condensed, Lora e Playfair Display, licenza SIL OFL.
