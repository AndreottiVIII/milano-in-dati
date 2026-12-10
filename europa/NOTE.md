# Milano tra le città d'Europa (slug di lavoro `europa`)

Bozza del 10/12/2026: `bozze-grafici/europa-v2/`, anteprima `docs/anteprima/europa/`. Non ancora pubblicata, niente menu, elenco, temi.

## Fonte e licenza
- JRC, Commissione europea: GHS Urban Centre Database 2025 (GHS-UCDB R2024A, versione 1.2 del 15/05/2026), file per l'Europa.
  Pagina: https://human-settlement.emergency.copernicus.eu/ghs_ucdb_2024.php
  Archivio: https://jeodpp.jrc.ec.europa.eu/ftp/jrc-opendata/GHSL/GHS_UCDB_GLOBE_R2024A/GHS_UCDB_REGION_R2024A/GHS_UCDB_REGION_EUROPE_R2024A/V1-2/GHS_UCDB_REGION_EUROPE_R2024A_V1_2.zip (36 MB, scaricato una volta il 10/12/2026).
  Citazione: Mari Rivero e altri (2024), doi 10.2905/1a338be6-7eaf-480c-9664-3a8ade88cbcd.
- Licenza: `raw/copyright.txt` (CC BY 4.0, riuso secondo la decisione 2011/833/UE).

## Cartelle
- `raw/`: zip, `copyright.txt`, estratto in `raw/x/` (GeoPackage, Excel, PDF di metodo, readme); `colonne.txt`, `indice.txt` (dizionario delle variabili), `metodo.txt` (testo del PDF). Non si pubblica.
- `pulito/ucdb_europa_largo.csv`: 1.165 centri urbani x 2.806 colonne, senza geometrie.
- `scripts/`:
  - `00_colonne.py`, `00_indice.py`, `00_pdf_testo.py`: orientamento (colonne, dizionario, testo del PDF).
  - `01_estrai.py`: GeoPackage -> tabella larga (salta se c'è già; `--rifai`).
  - `02_dati_pagina.py`: tabella larga -> `bozze-grafici/europa-v2/data/europa.json` (454 KB, tutte le città) e `europa_grandi.csv` (193 KB, le 44 grandi). Rifà sempre, pochi secondi.
  - `03_foto_controlli.py`: Playwright a 375 e 1280 px sul server locale 8825 (errori, scorrimento, testi piccoli, grafici vuoti) e foto in `bozze-grafici/europa-v2/screenshot/`.
  - `04_controllo_sito.py`: `strumenti/controllo.py` sulla porta 8825.
- Rifare tutto: `01_estrai.py`, `02_dati_pagina.py`, poi `python -I -X utf8 bozze-grafici/anteprima.py europa`; server `python -I -m http.server 8825 --bind 127.0.0.1` in `docs/`, poi 03 e 04.

## Scelte
- **Europa = a ovest degli Urali.** Il file JRC «Europe» comprende tutta la Russia (Novosibirsk, Chabarovsk...). Tenuti i centri con baricentro a longitudine <= 60° E (coordinate Mollweide convertite con pyproj): 1.100 su 1.165, 65 scartati. Con il gruppo JRC intero le grandi città sarebbero 46: le posizioni di Milano non cambiano (6ª per riscaldamento, 1ª/pari per PM2,5, 3ª per verde).
- **Grandi città** = almeno 1 milione di abitanti nel 2025 (`GC_POP_TOT_2025`): 44.
- **CO2** = somma dei 7 settori EDGAR (AGR, ENE, IND, RES, TRA, WAS, INT): 11 anni invece degli 8 del totale; controllo: scarto 0,0000% dal totale JRC dove c'è. Per abitante: abitanti dello stesso anno (`GH_POP_TOT`), 2024 interpolato tra 2020 e 2025. Nel grafico: trasporti = TRA+INT, centrali e altro = ENE+AGR+WAS.
- **Classifiche** calcolate dalla pagina sui dati: 1 = valore più alto (per il calo della CO2, 1 = calo più forte); a pari merito conta chi sta strettamente sopra.
- Nomi italiani per le città più note e per i paesi (dizionari in `02_dati_pagina.py`).
- **Non usati**: quote di giovani e anziani, speranza di vita, HDI, istruzione: sono valori per regione o paese (Milano, Torino e Napoli hanno lo stesso 23,08% di over 65), non per città. Morti per PM2,5: manca il dato per Milano.

## Controlli fatti
- Temperatura JRC +1,84 °C (anni '70 -> anni 2010) contro Brera +1,44 °C (1970-79 -> 2010-19, `docs/temperature/data/annuale.json`): scritto nei limiti. La serie climatica JRC parte dal 1979.
- CO2 delle centrali nel 2000: 0,47 Mt contro 1,77 (1995) e 1,84 (2005): segnata nel grafico come nota 1 e nei limiti.
- PM2,5 in numeri interi: Milano e Sofia pari a 21 nel 2020; nel 2015 Milano prima da sola (26).
- Playwright 375/1280: 0 errori, nessuno sbordamento, nessun testo sotto 12 px; `controllo.py`: solo canonical e og:url mancanti (si aggiungono alla pubblicazione con `seo.py`, come per le altre bozze nuove).
