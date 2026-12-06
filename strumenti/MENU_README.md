# Menu del sito

`docs/menu.js` (JavaScript puro, nessuna dipendenza) mette in cima a ogni pagina una barra con Home, i cinque collegamenti fissi (Dati importanti, Quante ne sai?, Il tuo quartiere, Quartiere ideale, Il sito) e il pulsante "Cerca", che apre il pannello con:

- la casella di ricerca: cerca nei titoli delle pagine e, appena arriva `docs/indice_ricerca.json`, anche nei capitoli, nei titoli dei grafici, nelle parole del testo e nei sinonimi;
- i pulsanti dei temi (filtro: un clic mostra un tema, un secondo clic lo toglie);
- l'elenco di tutte le pagine **per tema**, e dentro ogni tema in ordine alfabetico (senza contare l'articolo: "Il derby" sta alla D).

Sotto la barra, nelle pagine con almeno 4 capitoli, c'è la fila dei capitoli e la linea di lettura. Sul telefono (sotto i 600 px), scorrendo in giù la riga dei bottoni sale via e resta una riga sola; risalendo torna.

In fondo a ogni pagina (non in home, non nell'elenco) c'è la riga **"Sullo stesso tema"**: tutte le altre pagine del tema, in ordine alfabetico, e il link all'elenco.

## Una sola lista delle pagine: `docs/temi.json`

Le pagine, le etichette, le descrizioni e i temi si scrivono **solo** in `docs/temi.json`. Da lì `strumenti/pagine.py` riscrive:

- in `docs/menu.js` il blocco fra `/*pagine*/` e `/*/pagine*/` (TEMI e SEZIONI). Il menu non scarica più `temi.json`: ha già tutto. Le righe di SEZIONI restano nella forma `{ path: '...', label: '...', tema: '...', d: '...' }`, che `strumenti/conta_sito.py` sa leggere;
- in `docs/elenco/index.html` il blocco fra `<!--elenco-->` e `<!--/elenco-->` (lettere A-Z, una riga per pagina con descrizione e tema).

`python -I -X utf8 strumenti/pagine.py --controlla` esce con errore se una cartella di `docs/` con un `index.html` (tranne `anteprima/` e le sottopagine come `scala/prime`) manca in temi.json, nel menu, nell'elenco o nell'indice della ricerca, o se ci sono voci in più.

## Come aggiungere una pagina

1. Creare `docs/<nuova-pagina>/index.html` con, nel `<head>`, `<script src="../menu.js" defer></script>`.
2. Aggiungere la pagina in `docs/temi.json` (path, label, tema, descrizione, numero).
3. Lanciare `python -I -X utf8 strumenti/dopo_pubblicazione.py nuova-pagina`: rifà menu, elenco, indice della ricerca, novità e controlla che non manchi niente.

## Ricerca

`strumenti/indice_ricerca.py` scrive `docs/indice_ricerca.json` (sotto i 300 KB, altrimenti si ferma): per ogni pagina titolo, descrizione, tema e parole chiave; per ogni capitolo ancora, titolo e parole chiave (titoli dei grafici, sigle, nomi propri, termini di "Parole usate", e le parole del testo che tornano spesso nel capitolo o compaiono in poche pagine del sito). Le frasi scritte nel JavaScript delle pagine danno parole alla pagina.

`strumenti/sinonimi_ricerca.json`: parole che la gente cerca ma le pagine non usano ("smog" per Aria, "alluvione" per le piene del Seveso). Una voce entra solo se la pagina contiene la sua "prova"; altrimenti il programma la scarta e lo dice.

`strumenti/prova_ricerca.py` rifà in Python la ricerca del menu: senza argomenti prova 69 parole comuni, con argomenti prova quelle.

## Novità

`strumenti/novita.py` legge la storia git e scrive `docs/novita.json` (pagine nuove e capitoli nuovi degli ultimi 45 giorni), che la home mostra in alto. Riprende da dove si era fermato (`strumenti/novita_stato.json`).

## Programmi e modelli che scrivono una pagina (il tag c'è, così una ricostruzione lo mantiene)

- `donne-nelle-vie/scripts/15_costruisci_pagina.py` (scrive `docs/vie/index.html`)
- `acqua-del-sindaco/scripts/pagina_template.html` (usato da `pagina_dati.py`)
- `beni-culturali/scripts/pagina_template.html` (usato da `07_pagina.py`)
- `cinema-spariti/scripts/pagina_template.html` (usato da `pagina_dati.py`)
- `derby/scripts/pagina_template.html` (usato da `pagina_dati.py`)

Le altre pagine sono scritte a mano: i programmi delle loro cartelle producono solo `data/`.
