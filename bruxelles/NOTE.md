# Milano a Bruxelles: note di metodo

Pagina in anteprima (non pubblicata): `docs/anteprima/bruxelles/`. Bozza: `bozze-grafici/bruxelles-v2/`.

## Fonti e licenze
- **Registro per la trasparenza dell'UE** (Parlamento europeo, Consiglio, Commissione). Riuso con citazione della fonte, decisione 2011/833/UE. File completo del 15/12/2026 e 13 fotografie storiche (gennaio 2015 ... giugno 2026) dal dataset "transparency-register" su data.europa.eu.
- Il file "latest" del registro e' passato da un indirizzo ec.europa.eu che il robots.txt esclude per i robot; e' pero' il link ufficiale di riuso pubblicato su data.europa.eu. E' stato scaricato **una volta sola** (15/12/2026). Per errore e' stata fatta una sola richiesta alla scheda del catalogo (/api/hub/search/), esclusa dal robots.txt: non ripetuta.
- **Eurostat**: PIL delle aree metropolitane (met_10r_3gdp) e dei paesi (nama_10_gdp), anno 2021. Riuso libero con citazione.

## Dove stanno i dati
- Grezzi (1,1 GB, MAI pubblici, fuori da git): `_idee/giro_2026-12-16/lobby/raw/`.
- Estratti (una riga per organizzazione, nessun campo di persone; i lavoratori autonomi hanno il nome sostituito): `_idee/giro_2026-12-16/lobby/dati/org_*.csv`, `pil_metro.csv`, `quote_paese.json`, `analisi.json`.
- Per la pagina (8,6 KB, sotto i 2 MB): `bozze-grafici/bruxelles-v2/data/bruxelles.json`.

## Passi (programmi, tutti rifacibili senza scaricare nulla)
1. `_idee/giro_2026-12-16/lobby/script/scarica.py`, `estrai.py`, `pil_metro.py`, `analisi.py`: download (gia' fatto), estrazione dei campi, PIL, conti.
2. `bozze-grafici/bruxelles-v2/fai_dati.py`: rifa' `data/bruxelles.json` dai CSV gia' estratti e controlla che serie, quote, temi, fondi e movimenti siano uguali ai prototipi approvati; calcola i 6 numeri in alto.
3. `bozze-grafici/bruxelles-v2/fai_pagina.py`: assembla `index.html` da `src/shell.html`, `src/comune.js` e `src/p1..p4.js` (i 4 grafici dei prototipi in `_idee/giro_2026-12-16/lobby/prototipi/`).
4. `python -I -X utf8 bozze-grafici/anteprima.py bruxelles`: scrive `docs/anteprima/bruxelles/`.
5. `python -I -X utf8 bruxelles/controlla.py`: server locale (porta 8834), Playwright a 375 e 1280 px, PNG in `_idee/giro_2026-12-16/lobby/anteprima/`.

## Metodo dei numeri
- "Milano" = comune della sede principale dichiarata (grafie e refusi ricondotti a MILANO, CAP 201xx). Hinterland escluso: altre 15 organizzazioni con CAP 200xx fuori dal comune.
- 13a citta' del registro: classifica per citta' della sede (Milano 220); le 12 davanti sono tutte capitali; Praga e Monaco hanno 170. Controllate anche le grafie di Ginevra (74+23+1), Washington (69), New York (94): sotto Milano.
- Quota nel paese = organizzazioni della citta' / organizzazioni del paese; quota PIL = PIL area metropolitana / PIL paese; rapporto = prima / seconda (Milano 18,2% / 12,4% = 1,47).
- Serie: "generazione" = anno di iscrizione (4 fasce); movimenti = differenza dei numeri di iscrizione tra una fotografia e la successiva; 507 = numeri di iscrizione milanesi diversi in tutte le 14 fotografie; 17 = quelli del gennaio 2015 ancora presenti il 15/12/2026.
- Fondi UE e pass: somma dei valori dichiarati (ultimo anno chiuso). La spesa per la lobby (fasce) e i consulenti non sono nei grafici.
- Nessun nome di persona. Enti nominati solo nel grafico dei fondi: Snam, TIM, WeWorld, AVSI, Emergency, Bicocca, Statale.

## Differenze rispetto ai prototipi
- Testi dei grafici portati ad almeno 12 px.
- Titolo del grafico 4: "Imprese e associazioni mettono le persone..." (nel prototipo "Le associazioni di categoria mettono le persone": le imprese ne hanno 81, le associazioni 76).
- Etichetta del 2025 nel grafico 1: "salto delle iscrizioni in tutta Europa" (nel prototipo diceva che l'iscrizione serve per piu' incontri: spiegazione non verificata sui testi delle regole, ora solo nei limiti come ipotesi).
- Riquadro al tocco scuro come nelle altre pagine.
