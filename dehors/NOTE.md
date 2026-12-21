# Pagina «I dehors del Covid» (slug di lavoro: dehors) — note di metodo (21/12/2026)

Bozza: `bozze-grafici/dehors-v2/` (index.html + data/). Anteprima: `python -I -X utf8 bozze-grafici/anteprima.py dehors` → `docs/anteprima/dehors/`.
Programmi in `script/` (si lanciano da `script/` con `python -I -X utf8 <nome>.py`, ognuno riparte da solo):

| programma | cosa fa | esce |
|---|---|---|
| d01_canone_bilancio.py | voci del canone di occupazione del suolo (COSAP, poi canone unico) dal bilancio per capitolo già pulito dal filone bilancio-comune (`bilancio-comune/pulito/bilancio_capitoli.csv`, solo lettura); per ogni anno l'edizione più recente | dati/canone_serie.csv |
| d02_ckan_cerca.py | cerca altri dataset su dehors, plateatici, suolo, canone nel catalogo CKAN del Comune | raw/ckan_dehors.json |
| d03_altre_citta.py | cerca dataset sui dehors nei portali di Torino (CKAN), Bologna (Opendatasoft), Roma (CKAN); legge prima robots.txt | raw/altre_citta.json |
| d04_osm_tavolini.py | conta bar/ristoranti/caffè/pub/gelaterie/fast food con outdoor_seating nell'estratto Geofabrik del 31/10/2026 (`ristoranti/raw/geofabrik/…pbf`, solo lettura) | dati/osm_tavolini.json |
| d05_dati_pagina.py | fa il file della pagina: concessioni 2020-2021 (ds1298, ds1532), pubblici esercizi in piano (ds58), contorni NIL, canone, OSM | bozze-grafici/dehors-v2/data/dehors.json (252 KB), dehors_quartieri.csv |
| d06_controlla.py | Playwright a 375 e 1280 px su server 127.0.0.1:8902 (lo apre e lo chiude), PNG | _idee/fonti_2026-12-21/costruiti/dehors_375.png, dehors_1280.png |

## Fonti e licenze
- Comune di Milano, occupazioni di suolo temporanee straordinarie 2020 (ds1298) e 2021 (ds1532), CC BY 4.0 (campo license_title «Creative Commons Attribution»). CSV già scaricati in `_idee/fonti_2026-12-21/raw/comune/`.
- Comune di Milano, pubblici esercizi in piano (ds58, versione 3/12/2026), CC BY 4.0.
- Comune di Milano, bilancio per capitolo, rendiconti 2015-2025 (ds397 … ds3013), CC BY 4.0. Indice FOI ISTAT (CC BY 4.0) dal filone bilancio-comune per gli euro del 2025.
- OpenStreetMap (ODbL), estratto Geofabrik nord-ovest del 31/10/2026.

## Scelte e correzioni
- Via Santa Maria Segreta 5 (2021, 7.785 m² di marciapiede): metri quadri azzerati, concessione contata. 2021 = 81.085 m².
- Righe identiche a un'altra (stesso indirizzo, civico, metri; nel 2020 anche stesso locale): 56 nel 2020 (3.360 m²), 33 nel 2021 (791 m²). Tenute; dette nei limiti. In piazza Giovine Italia (2020) 9 righe su 10 dello stesso locale allo stesso civico.
- Posti auto: stima dichiarata, carreggiata / 10-11,5 m² = 1.696-1.950 nel 2021, «circa 1.700».
- Canone: voce «COSAP (poi canone unico) temporanee e permanenti I anno – occupazioni tende, tavolini, dehors» + quote TOSAP arretrate della stessa voce. Solo primo anno: i permanenti dal II anno stanno in una voce mista. Importi = rendiconto (accertamenti).
  2019 3,08 M€ → 2020 0,93 → 2021 0,31 → 2022 0,58 → 2023 2,57 → 2024 1,69 → 2025 2,13 (euro di allora).
- Esonero dal canone: DL 34/2020 art. 181, prorogato fino al 31/3/2022 (legge di bilancio 2022, c. 706) — da stampa specializzata (Ipsoa, LentePubblica), non da testo di legge letto.
- Regolamento occupazioni temporanee «leggere»: delibera C.C. 74 del 16/12/2020, aggiornata con delibera C.C. 105 del 13/12/2021 (pagine del Comune viste solo nei risultati di ricerca: comune.milano.it non si legge con i programmi).

## Ricerca «altri dati» (21/12/2026) — esito
- Catalogo del Comune: nessun altro dataset su dehors, plateatici, tavolini, canone; ds1298 e ds1532 restano i soli elenchi. Niente concessioni ordinarie pubblicate.
- Bilancio: trovata la voce del canone per tende/tavolini/dehors 2015-2025 → usata (capitolo «Dopo il Covid»).
- ds58 pubblici esercizi: usato come ordine di grandezza per quartiere (locali di oggi, non del 2021).
- OSM: 6.642 locali, outdoor_seating yes 884, no 345, assente 5.400 → solo nota (troppo incompleto).
- Altre città: Torino e Bologna nessun dataset sui dehors; Roma robots.txt «Disallow: /» per tutti → saltata (4 richieste di ricerca partite prima del controllo, poi il programma è stato corretto per leggere robots.txt prima).
- Stampa (solo da citare, non usata in pagina): ~3.000 occupazioni straordinarie e poche centinaia di richieste di renderle permanenti (Il Giornale); 2.400 parcheggi persi secondo il Corriere citato da Linkiesta (2024); procedure semplificate nazionali prorogate più volte (Avvenire, 16/9/2025: emendamento per il 30/6/2027).

## «Dato a oggi» (richiesta di Davide, 21/12/2026)
- Cercato un conteggio ufficiale dei dehors/plateatici 2024-2026: nessuno. Catalogo del Comune senza concessioni ordinarie; ds58 senza campo dehors/tavoli; due ricerche web: solo norme, ordinanze movida, tariffe, un «1.200 concessioni / 45.000 m²» senza data (probabilmente 2020) → non usato.
- In pagina come «oggi»: (1) mappa OpenStreetMap 31/10/2026, 884 locali con outdoor_seating=yes (d04 ora salva i punti), detto chiaramente che è un minimo; (2) canone 2025 = 2,13 M€ (rendiconto) e previsione 2026 = 1,5 M€ (ds3013, stanziamento di competenza; d01 → dati/canone_previsione.csv).
- Numero in alto n. 6 cambiato: da «838 indirizzi» a «2,1 mln € di canone nel 2025».
