# La cintura dei centri commerciali - note di metodo (22/12/2026)

Pagina pubblicata il 22/12/2026 in `docs/centri-commerciali/`; si monta da `bozze-grafici/centri-commerciali-v2/` (src/ + fai_pagina.py).
Per aggiornarla: dopo il montaggio copiare `index.html` e `data/` in `docs/centri-commerciali/`, poi `python -I -X utf8 strumenti/dopo_pubblicazione.py centri-commerciali`.
Scelta di Davide: «Mischia A, B, C» delle bozze in `_idee/fonti_2026-12-22/bozze/centri-commerciali/`.

## Fonti (dati grezzi in `raw/`, restano sul PC)
- Regione Lombardia, «Grandi Strutture di Vendita» (haxp-4dkd, rilevate al 30/6/2026) e «Serie storica» (j96c-s4w7, 2005-2026), dati.lombardia.it, CC0.
- OpenStreetMap, ODbL: estratto della Lombardia già sul PC (`bici-auto-mezzi/raw/osm_lombardia/`, 29/10/2026); in `raw/osm_negozi.json` solo i negozi. Il robots.txt di Geofabrik oggi ammette i .pbf solo a pyosmium: non è stato riscaricato nulla.
- Confini: `docs/hinterland/data/comuni.geojson` (ISTAT).
- Soglie delle grandi strutture: D.Lgs. 114/1998 art. 4 (oltre 2.500 m², oltre 1.500 nei comuni sotto i 10.000 abitanti).
- Notizie per le cinque mai aperte: i link sono in `scripts/esiti.json`. Da ilgiorno.it e comune.milano.it non è stato scaricato nulla: l'articolo del Giorno sull'ex Incis è citato dal risultato di ricerca. milanotoday.it e fanpage.it hanno risposto 403: non usati.

## Regole
- Aperta: in OpenStreetMap, entro 300 m dal punto della Regione, un centro commerciale o un grande negozio; le 12 non trovate sono decise a mano (`scripts/esiti.json`).
- Esito: 129 aperte, 4 dubbie (93.120 m²), 5 solo sulla carta (186.000 m²).
- Nomi mostrati: `scripts/nomi.csv`, uno per id_pdv, con il perché quando non è l'insegna dell'elenco. Mai nomi di persone presi dal campo «titolare».
- Cintura = Città metropolitana senza Milano (132 comuni). Monza e Brianza non c'è.
- Distanze in linea d'aria dal Duomo (9,1900 E, 45,4642 N).

## Programmi (in ordine)
1. `python -I -X utf8 centri-commerciali/scripts/verifica_osm.py` - rifà `raw/verifica_osm.csv`.
2. `python -I -X utf8 centri-commerciali/scripts/fai_dati.py` - scrive i dati in `bozze-grafici/centri-commerciali-v2/data/`; si ferma se una struttura nuova non ha nome o esito.
3. `python -I -X utf8 bozze-grafici/centri-commerciali-v2/fai_pagina.py`
4. `python -I -X utf8 bozze-grafici/anteprima.py centri-commerciali`
5. `python -I -X utf8 centri-commerciali/scripts/controlla.py <cartella_png> <appoggio>` (server su 127.0.0.1:8836 da docs/).

## Da ricontrollare
- Westfield: permesso di costruire del 10/9/2026, lavori da avviare entro un anno.
- I titoli dei grafici sulle fasce e sulle venti più grandi sono frasi fisse con numeri calcolati: rileggerli se cambiano i dati.
