# Le mura invisibili: note di metodo

Pagina nuova (slug di lavoro `mura`), anteprima in `docs/anteprima/mura/`. Bozza in `bozze-grafici/mura-v2/` (index.html, data/).

## Fonti e licenze
- ISTAT, censimenti 1991, 2001, 2011 e censimento permanente 2023, per sezione di censimento (CC BY 4.0).
- Comune di Milano, open data (CC BY 4.0): confine dell'Area C, numeri civici (ds634), stradari elettorali (ds939, ds2741), europee 2024 per sezione, alberi, Database Topografico 2020.
- Agenzia delle Entrate, OMI, 1° semestre 2026 (CC BY 4.0).
- OpenStreetMap (ODbL), estratto Geofabrik della Lombardia del 29/10/2026: locali, negozi, porte e resti delle mura.
- Nessun download nuovo per questa pagina.

## Passi
1. Ricerca (18/12/2026): programmi `_idee/idee_2026-12-19/mura/script/m01-m10`, risultati in `_idee/idee_2026-12-19/mura/dati/`, spiegazioni in `RAPPORTO.md` della stessa cartella. Dati grezzi (alberi, volumi, civici) restano fuori da docs/.
2. `mura/script/m11_dati.py`: dai risultati scrive i dati della pagina, piccoli e aggregati: `data/mura.json` (65 KB), `data/mura_verdetto.csv`, `data/mura_profili.csv`. Si rilancia da capo in pochi secondi.
3. `mura/script/m12_pagina.py`: mette nel modello `pagina_tpl.html` il testo per chi non ha JavaScript e scrive `bozze-grafici/mura-v2/index.html`.
4. `python -I -X utf8 bozze-grafici/anteprima.py mura` scrive l'anteprima.

## Scelte
- Linea delle mura = confine dell'Area C (viali dei Bastioni). Distanza negativa dentro, positiva fuori; fasce di 100 m per i profili, di 300 m per i confronti.
- Verdetto: regola fissata prima (vedi pagina, «La prova delle linee finte»).
- Reddito per CAP tolto dalle misure: salta per costruzione (i CAP 20121-20123 coincidono con la città dentro le mura).
- Il censimento 2023 è da registri e campioni: si confrontano i cali in percentuale, non i livelli.
- Posizione di 6 porte ricostruita dall'incrocio del loro corso con la linea (Monforte, Magenta, Genova, Lodovica, Vigentina, Vittoria).
- L'ipotesi storica del dazio (bere fuori porta costava meno) NON è scritta in pagina: serve una fonte.
- Il perché del cambio «un isolato oltre il viale» (palazzi signorili sui viali?) è solo un'ipotesi e non è scritto come fatto.

## Dubbi aperti
- Il voto: il PD «salta», FdI-Lega-FI per un soffio no (con fasce di 150 m una linea finta su nove lo supera). Titolo della pagina neutro.
- Titoli e etichette sono «di lavoro».
- Da fare prima di pubblicare: controllo indipendente dei numeri; riga in `docs/temi.json`; riga ANNI in `strumenti/conta_sito.py`; immagine di condivisione.
