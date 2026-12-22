# Natale a Milano - note di metodo (21/12/2026)

Pagina nuova in anteprima: bozza `bozze-grafici/natale-v2/` (src/ + fai_pagina.py), anteprima `docs/anteprima/natale/`.

## Fonti
- Temperature di Brera: i file per decennio della pagina Temperature, `docs/temperature/data/giorni/*.json` (solo lettura). Serie Maugeri/ECA&D fino al 1994, Linate corretta 15/11/1986-15/9/1987, ARPA Lombardia sensore 5897 dal 1995 (vedi `temperature/NOTE.md`).
- Neve 1951 - agosto 2025: `neve-e-nebbia/pulito/giorni_neve_nebbia.csv` (NOAA ISD + GSOD, Linate e Malpensa; definizioni in `neve-e-nebbia/NOTE.md`). Solo lettura.
- Dicembre 2025: NOAA ISD/GSOD/Global Hourly sono fermi ad agosto-ottobre 2025 (controllato il 21/12/2026 su ncei.noaa.gov e sui bucket S3 noaa-isd-pds, noaa-gsod-pds, noaa-global-hourly-pds). Per il Natale 2025 si usano i METAR di LIML e LIMC dall'Iowa Environmental Mesonet (`/cgi-bin/request/asos.py`, robots.txt lo consente), una sola richiesta: `raw/iem/metar_dic2025.csv`. Nessuna neve dal 20/12/2025 al 3/1/2026.
- Nota: robots.txt di ncei.noaa.gov vieta `/data*`; qui non si scarica nulla da lì.

## Regole
- Giorni: 24/12 ... 31/12 e 1/1 dell'anno dopo. Media del giorno = (minima + massima) / 2.
- Neve per giorno (Linate e Malpensa): 2 nevicava (snow_obs_strict > 0), 1 neve per terra misurata senza nevicata (profondità ISD o GSOD > 0), 0 niente con almeno 4 ore osservate, null dati scarsi. Un'osservazione di neve vale anche nei giorni con poche osservazioni. Giorno UTC.
- METAR: neve se nei codici c'è SN o SG (anche -SN, SHSN, RASN), esclusi BLSN e DRSN.
- Trent'anni contati all'indietro dall'ultimo anno (2025): 1996-2025, 1966-1995, ... ; il primo gruppo 1763-1785 ha 23 anni.

## Programmi (in ordine)
1. `python -I -X utf8 natale/scripts/scarica_metar.py [anno]` - METAR dal 20/12 al 3/1 (salta se c'è già).
2. `python -I -X utf8 natale/scripts/fai_dati.py` - scrive `bozze-grafici/natale-v2/data/natale.json` (40 KB).
3. `python -I -X utf8 bozze-grafici/natale-v2/fai_pagina.py` - monta index.html e il riassunto senza JavaScript.
4. `python -I -X utf8 bozze-grafici/anteprima.py natale` - anteprima.
5. `python -I -X utf8 natale/scripts/controlla.py <cartella_png>` - Playwright 375/1280 (server su 127.0.0.1:8825 da docs/).
`natale/scripts/numeri.py` stampa i numeri di controllo.

## Dopo Natale 2026
Quando NOAA o IEM avranno il dicembre 2026: `scarica_metar.py 2026`, poi in `fai_dati.py` il blocco METAR vale per tutti i giorni dopo il 24/8/2025 (da generalizzare se si aggiungono più inverni), poi rifare i passi 2-4. Le temperature arrivano da sole quando la pagina Temperature si aggiorna oltre il 1/1/2027.

## Capitolo «Feste grigie» (22/12/2026, pubblicato)
Dati del cielo: `python -I -X utf8 sole/scripts/fai_dati.py` -> `bozze-grafici/natale-v2/data/cielo.json`, poi `fai_pagina.py` li scrive dentro la pagina. Fonte ARPA Lombardia, radiazione globale (CC0); metodo in `sole/NOTE.md`.
