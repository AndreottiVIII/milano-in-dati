# Il sito letto dal tuo quartiere (bozza, 10/12/2026)

**Cosa fa.** Il lettore sceglie il suo quartiere una volta; la scelta resta nel browser (localStorage, chiave
`mid-tuo-quartiere`, solo id e nome del quartiere). Niente cookie, niente server, nessun dato inviato.
- Home: il riquadro nero «Il tuo quartiere» mostra nome, residenti, 4 numeri con la striscia (pallino nero = quartiere,
  tacca rossa = Milano), «cosa lo distingue», i link alla scheda, Cambia e Togli. Senza scelta: il campo per scegliere
  (menu a tendina di menu.js) e il link alle schede. Nelle tessere delle 25 pagine con dato per quartiere compare
  «Isola: 5.629 € prezzo delle case al m²».
- Pagine con dato per quartiere: sotto il titolo la riga «Nel tuo quartiere · Isola: X (Milano Y)», posto in classifica,
  «Vedi nella pagina ↓» (scorre alla sezione e, se c'è, compila il campo quartiere della pagina), «Cambia».
  Senza scelta: una riga d'invito con «No, grazie» (che la spegne per sempre su quel telefono).
- Pagina quartiere: la scheda «Isola in 25 numeri», un riquadro per pagina, subito dopo i sei numeri; bottone
  «Salva come il mio quartiere». Se c'è un quartiere salvato, la pagina si apre su quello.

**File.**
- `docs/tuo-quartiere.js`: tutto il codice, condiviso. Ogni pagina lo carica con una riga dopo menu.js.
  La tabella `PAG` dice, per ogni pagina, quale dato mostrare e a quale sezione portare.
- `tuo-quartiere/fai_anteprime.py`: scrive `docs/anteprima/tq-home|tq-prezzi-case|tq-redditi|tq-affitti-brevi|tq-quartiere/`
  partendo dalle pagine pubblicate di oggi (si rifà quando cambiano). Nella pagina quartiere scambia anche i colori
  delle strisce (quartiere nero, Milano rossa).
- `tuo-quartiere/controlla.py`: controlli Playwright a 375 e 1280 px e foto in `tuo-quartiere/foto/`.

**Dati.** `docs/quartiere/data/schede.json` (già pubblicato; 32 KB compresso), con le fonti e le licenze delle pagine
di origine. Nessun dato nuovo, nessun download.

**Per pubblicare (dopo l'ok).** Aggiungere a ogni pagina della tabella PAG, alla home e alla pagina quartiere la riga
`<script src="../tuo-quartiere.js" defer></script>` (home: `src="tuo-quartiere.js"`) subito dopo quella di menu.js;
nella pagina quartiere applicare anche i cambi di colore di `PATCH_QUARTIERE`.

## Applicato a tutto il sito (10/12/2026, approvato da Davide)
- `tuo-quartiere/applica.py` aggiunge la riga dello script alla home e alle 25 pagine con dato per quartiere, e nella
  pagina quartiere: colori invertiti, righe di pallini chiuse nel riquadro «Ogni dato accanto agli altri 87 quartieri»
  (si ridisegnano all'apertura; i link #r-/#t- lo aprono da soli). Si può rilanciare: salta ciò che è già fatto.
- `tuo-quartiere/controlla_sito.py`: controlli sulle pagine vere (27 pagine × 375/1280 × con/senza quartiere).
- Una pagina nuova con dato per quartiere: aggiungerla alla tabella PAG di `docs/tuo-quartiere.js` e a `PAGINE` di applica.py.

## Scelta sulla mappa (14/12/2026)
Bottone «Non sai il nome? Trovalo sulla mappa»: finestra a tutto schermo con Leaflet (cdnjs) e strade OpenStreetMap, caricati solo all’apertura; confini da `docs/quartiere/data/nil.geojson`. Prove: `controlla_mappa.py`, `controlla_mappa2.py` (server su docs/, porta 8823).
