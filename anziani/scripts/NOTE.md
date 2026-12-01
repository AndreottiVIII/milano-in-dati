# Anziani: note (15/11/2026)

Bozza: `bozze-grafici/anziani-v2/index.html` (generata da `anz_03_pagina.py` con `anz_pagina_modello.html`). Anteprima: `python -I -X utf8 bozze-grafici/anteprima.py anziani`. Dati della pagina in `docs/anziani/data/` (tutti sotto 100 KB). Non pubblicato, nessun commit.

## Passaggi (python -I -X utf8, argomento = cartella del progetto)
1. `anz_01_scarica.py`: RSA (Socrata export completo), metadati e ADI (CC0) in `anziani/raw/`. User-Agent milano-in-dati/1.0, pausa 2 s.
2. `anz_02_elabora.py`: RSA di Milano nei quartieri (punto nel poligono), over 80 per quartiere (docs/eta/data), over 80 per comune (POSAS 2026 già in hinterland/raw/posas), province lombarde, gestori, csv.
3. `anz_03_pagina.py`: compone la bozza.

## Fonti e licenze
- Regione Lombardia, «Elenco Residenze Sanitarie Assistenziali (RSA)», https://hub.dati.lombardia.it/d/jyyh-hybn, aggiornato 14/11/2026, scaricato 15/11/2026. Nessuna licenza dichiarata: art. 52 c. 2 CAD (decisione di Davide).
- ISTAT POSAS 1/1/2026 (CC BY 4.0). Comune di Milano residenti per quartiere 31/12/2025 e NIL (CC BY). Comune di Milano ADI DS618 (CC0, 15/10/2026): solo il conteggio (33 servizi) nei limiti.
- INPS lavoratori domestici: NON usato (vedi sotto).

## INPS: perché saltato
Le tavole per provincia/sesso/colf-badanti esistono solo nella banca dati interattiva (servizi2.inps.it/servizi/osservatoristatistici/12, serie 2016-2025 con provincia, sesso, colf/badante). Nessun file scaricabile trovato. Si potrebbe interrogare l'interfaccia interna del portale, ma il tentativo è stato bloccato dal sistema di permessi e non è stato aggirato. Per farlo serve l'ok esplicito di Davide, oppure i file dal Statistiche in breve (solo regioni).

## Verifiche
Posti Milano 7.784 (59 RSA), accreditati 7.728; hinterland 9.320 in 91 RSA; somma 17.104 = provincia. Over 80 Milano 115.137 (POSAS) / 116.213 (anagrafe, quartieri). 51 quartieri su 87 senza RSA (NIL 8 senza dato). Tutti i punti RSA cadono in un quartiere.

## Capitolo badanti (15/11/2026)
Dati INPS scaricati dal coordinatore (anz_04_inps.py, anz_05_domestici.py, grezzi in anziani/raw/inps/) -> docs/anziani/data/domestici.json. `anz_06_capitolo_badanti.py` (+ `anz_badanti.js`) riparte dalla pagina pubblicata docs/anziani/index.html, aggiunge il capitolo, il numero in alto "1,8 volte" (al posto di "1,7 a Buenos Aires"), limiti, metodo, file e piè di pagina, e scrive domestici.csv. Fonte: INPS, Osservatorio sui lavoratori domestici, dati annuali 2016-2025, https://servizi2.inps.it/servizi/osservatoristatistici/12, consultata il 15/11/2026; nessuna licenza dichiarata: art. 52 CAD.

## Badanti e colf per età (1/12/2026)
Dati: INPS, Osservatorio sui lavoratori domestici, dati annuali 2016-2025, provincia di Milano, numero di lavoratori per classe di età (totale, stranieri, italiani, badanti, colf-altro). **Scaricati a mano da Davide il 1/12/2026** (il sito INPS blocca i programmi); originali copiati in `anziani/raw/inps/eta_2026-12-01/`. Licenza: nelle note legali e nelle pagine dell'Osservatorio non è dichiarata (le pagine Open Data INPS parlano di IODL 2.0 dataset per dataset, ma non per l'Osservatorio): stessa formula della pagina, «nessuna licenza dichiarata: dato aperto per legge, art. 52 CAD».
- `anz_07_eta.py`: pulisce i 5 CSV (salta intestazione HTML, punto delle migliaia), controlla (classi = totale; badanti+colf = totale; stranieri+italiani = totale; coerenza con `domestici.json`) e scrive file NUOVI `docs/anziani/data/domestici_eta.csv` e `.json`.
- `anz_08_capitolo_eta.py` (+ `anz_eta.js`): parte dalla pagina PUBBLICATA, aggiunge 3 grafici al capitolo «Chi cura a casa» (piramide per età 2016/2025, linee per fascia di età con 2020 segnato, pallini collegati della quota 60+ per gruppo), sposta «chi» prima di «prov», aggiunge limiti, metodo, file e piè di pagina. Scrive `bozze-grafici/anziani-v2/index.html`.
- Limiti: provincia (Città metropolitana), solo rapporti in regola; «italiani/stranieri» sono i due gruppi dell'INPS (filtri «Nazionalità» e «Zona geografica di provenienza»), criterio non spiegato; emersione 2020 (DL 34/2020 art. 103, domande 1/6-15/8/2020; INPS circ. 68/2020) citata come possibile spiegazione, non misurata.
