# Pagina «I milanesi sono felici?» (bozza `felicita`, 9/12/2026)

Bozza: `bozze-grafici/felicita-v2/index.html`, dati in `bozze-grafici/felicita-v2/data/`. Anteprima: `docs/anteprima/felicita/` (da `bozze-grafici/anteprima.py felicita`). `docs/felicita/` NON esiste ancora: si crea solo alla pubblicazione.

## Fonti (tutte ISTAT, CC BY 4.0, scaricate il 9/12/2026 in `_idee/istat_esplorazione/vita/raw/`)
- `DF_DCSS_BEST_PPC_2_GC` «Persone di 14 anni e più per livello di soddisfazione della vita – province e grandi comuni» (censimento permanente, stime AVQ), 2022-2024, 27 grandi comuni (Rimini manca nel 2022). File `best_ppc2_soddisfazione.csv`.
- `83_63_DF_DCCV_AVQ_PERSONE_141` soddisfazione per la vita per regione e tipo di comune, 2010-2025 (`avq141_soddisfazione_tipo_comune.csv`).
- `_227` spettacoli, `_235` quotidiani e libri, `_107` incontri con amici, `_136` pratica religiosa, 2001-2025 (2004 assente).
- Tipo di comune (codelist `CL_ITTER107` in `dsd_avq141.xml`): 2 centro area metropolitana (14 capoluoghi metropolitani), 3 periferia area metropolitana, 6 fino a 2.000 ab., 7 2.001-10.000, 8 10.001-50.000, 9 oltre 50.000.
- Coordinate delle 27 città: Wikidata (CC0), una richiesta SPARQL (`scripts/coordinate_citta.py` → `raw/coordinate_citta.json`).
- Contorno d'Italia: copia di `docs/arrivi-partenze/data/mappa_aree_italia.json` (ISTAT limiti amministrativi via openpolis, semplificati) con nome nuovo `italia.json`.

## Metodo
- 27 città: quote dei voti 0-10 sulle sole risposte valide (senza «non risponde»); voto medio pesato. Per questo Milano 2024 ha 9,9% di «10» (la pagina `come-stanno`, con i non rispondenti nel totale, ha 9,6%). Controllo: voti + non risponde = totale (lo script si ferma se non torna).
- Tipo di comune e abitudini: valori HSC (per 100 persone) come pubblicati; voto medio per tipo di comune calcolato sulla distribuzione riportata a 100.
- Peso di Milano nel gruppo «14 grandi città»: popolazione 14+ 2024 (PPC_2) = 14,8%; Roma 29,8%.
- MAI confrontare numeri PPC_2 con numeri AVQ_141: Italia 2024 «10» = 13,5% (PPC_2) contro 6,5% (AVQ_141).

## Come rifare
```
python -I -X utf8 felicita/scripts/coordinate_citta.py   # solo se servono di nuovo le coordinate (1 richiesta a Wikidata)
python -I -X utf8 felicita/scripts/build_dati.py         # felicita.json, felicita.csv, italia.json
python -I -X utf8 bozze-grafici/anteprima.py felicita
python -I -m http.server 8805 --directory docs           # poi:
python -I -X utf8 felicita/scripts/controlla.py [voto]   # controlli + schermate in bozze-grafici/felicita-v2/screenshot/
```
`scripts/esplora.py` stampa le etichette dei codici usati.

## Scelte aperte per Davide
- Grafico firma: Opzione A (due classifiche unite da linee), B (27 piccoli istogrammi), C (mappa d'Italia). Alla pubblicazione resta solo quella scelta.
- Titolo di lavoro: «I milanesi sono felici?».
