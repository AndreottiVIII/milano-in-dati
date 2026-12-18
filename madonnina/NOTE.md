# Da dove si vede la Madonnina: note di metodo

Pagina nuova (slug madonnina), bozza in `bozze-grafici/madonnina-v2/`, anteprima con `python -I -X utf8 bozze-grafici/anteprima.py madonnina`.
Parte dalle bozze 6A e 6B di `_idee/idee_2026-12-19/ombre-madonnina/` (modelli a celle di 5 m e linee di vista, programmi s02-s09, dati pesanti solo lì, non pubblicati).

## Programmi (in ordine, ripartibili)
1. `p1_senza_dubbi.py`: rifà modelli a celle e linee di vista con i due elementi dubbi corretti/tolti (circa 1 minuto).
2. `fai_dati.py`: ricalcola conti per quartiere e distanza, immagini delle mappe, skyline, gruppi di torri, volumi; scrive `bozze-grafici/madonnina-v2/data/` (madonnina.json 63 KB, due PNG da 35 e 50 KB).
3. `bozze-grafici/madonnina-v2/fai_pagina.py`: assembla index.html (numeri e titoli presi dal JSON).
4. `prova_pagina.py`: controlli Playwright a 375 e 1280 px.

## Volumi dubbi
- 2020, unità 237731 (a 1,6 km SE del Duomo, piazzale Lodi): altezza scritta 117,85 m, ma cima 132,54 e piede 114,69 danno 17,85 m: refuso del Comune (2012: 17,9 m). Corretto a 17,85 m.
- 2012, unità 55122 (28 m2, 120,5 m, zona Ripamonti): quasi certamente una gru, esclusa.
- Effetto: edifici più alti della statua 11 -> 10 (2020), 7 -> 6 (2012); cima sopra la testa 13 -> 12 e 8 -> 7; volume sopra 108,5 m nel 2020 345 -> 341 mila m3; strade che vedono la statua 6,18% -> 6,22%.

## Fonti
Comune di Milano DBT 2020/2012 e confini NIL (CC BY 4.0), OpenStreetMap (ODbL), Wikidata (CC0).
