# Le merci di Milano: note

Pagina pubblicata il 22/12/2026 in `docs/merci/` (tema muoversi).
Per aggiornarla: dopo il montaggio copiare `index.html` e `data/` da `bozze-grafici/merci-v2/` in `docs/merci/`, poi `python -I -X utf8 strumenti/dopo_pubblicazione.py merci`.

## Come si rifà
1. `python -I -X utf8 merci/scripts/fai_dati.py` -> `bozze-grafici/merci-v2/data/merci.json` (circa 140 KB)
2. `python -I -X utf8 bozze-grafici/merci-v2/fai_pagina.py` -> `bozze-grafici/merci-v2/index.html`
3. Anteprima: `python -I -X utf8 bozze-grafici/anteprima.py merci`

I testi e i grafici stanno in `bozze-grafici/merci-v2/src/`. Il programma dei dati non scarica nulla.

## Fonti e licenze
| Dato | Fonte | Licenza | Dove sta il file grezzo |
|---|---|---|---|
| Merci caricate e scaricate per provincia, 2012-2025 (`road_go_na_rl3g`, `road_go_na_ru3g`) | Eurostat | CC BY 4.0 | `_idee/fonti_2026-12-22b/raw/eurostat/` |
| Popolazione per provincia (`demo_r_pjanaggr3`) | Eurostat | CC BY 4.0 | stessa cartella |
| Elenchi dei nomi: tipi di merce NST 2007 e province (API SDMX 2.1, `codelist/ESTAT/NST07` e `GEO`) | Eurostat | CC BY 4.0 | `merci/raw/nst07_en.tsv`, `eurostat_geo_en.tsv` |
| Matrice OD2016, veicoli commerciali e pesanti (`9gnt-7umh`) | Regione Lombardia | CC0 | `_idee/fonti_2026-12-22b/raw/lombardia_od_merci/` |
| Forme delle zone (`tdk6-ix8r`) | Regione Lombardia | CC0 | `merci/raw/zone_od2016.geojson` |

## Metodo
- Veicoli: viaggi con arrivo in una zona di Milano e partenza fuori da Milano, giorno feriale medio 2016 (stima della Regione). N1 fino a 3,5 t, N2 3,5-12 t, N3 oltre 12 t. Totale 32.277; i viaggi interni a Milano (2.784) sono esclusi.
- Distanze: in linea d'aria tra il centro della zona di partenza e quello della zona «Milano 1-...». Le partenze senza zona (province e regioni vicine, porti, terminal, aeroporti, estero) stanno nella fascia «da fuori».
- La zona chiamata «0» nel file delle forme è l'area di Linate (l'aeroporto è tra le partenze senza zona): in grigio sulla mappa. È una deduzione dalla posizione.
- Tipi di merce: media 2023-2025 delle scaricate in provincia (NUTS 3 ITC4C).
- Europa: tutte le province NUTS 3 con il dato 2025 (1.206), trasporto nazionale di ogni Paese. Nomi abbreviati o tradotti a mano nel programma.

## Limiti da ricordare
- Matrice del 2016: dirlo sempre in evidenza.
- Indagine a campione, solo camion del Paese, niente furgoni.
- Tonnellate (provincia) e veicoli (comune) non si dividono tra loro.
