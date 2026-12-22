# L'acqua sotto Milano: note

Pagina pubblicata il 22/12/2026 in `docs/acqua-sotto/` (tema clima). Per aggiornarla: dopo il montaggio copiare `index.html` e `data/acqua.json` in `docs/acqua-sotto/`, poi `python -I -X utf8 strumenti/dopo_pubblicazione.py acqua-sotto`. Parte dalle bozze A, B e C di `_idee/fonti_2026-12-22b/bozze/acqua/`.

## Come si rifà
1. `python -I -X utf8 acqua-sotto/scripts/fai_dati.py` -> `bozze-grafici/acqua-sotto-v2/data/acqua.json` (circa 150 KB)
2. `python -I -X utf8 bozze-grafici/acqua-sotto-v2/fai_pagina.py` -> `bozze-grafici/acqua-sotto-v2/index.html`
3. `python -I -X utf8 bozze-grafici/anteprima.py acqua-sotto` -> `docs/anteprima/acqua-sotto/`
4. Controlli: server su `docs/` alla porta 8848, poi `python -I -X utf8 acqua-sotto/scripts/prova_pagina.py <cartella per le foto dei grafici>`.

## Fonti e licenze
| Dato | Fonte | Licenza |
|---|---|---|
| Pozzi, piezometri e punti di presa, marzo 2026 (`8fi9-ur23`) | Città metropolitana di Milano, dati.lombardia.it | CC0 |
| Analisi delle acque sotterranee 2018-2021 (`46wy-4ydd`) | ARPA Lombardia | CC0 |
| Confini dei quartieri | Comune di Milano | CC BY |
| Profondità della falda, marzo 2022 (`docs/fogne/data/falda_quartieri.csv`) | Città metropolitana di Milano | CC0 |
| Limiti per le falde: DM 6/7/2016, GU n. 165 del 16/7/2016, tabelle 2 e 3 | Gazzetta Ufficiale (solo citato) | - |
| Altezza del Duomo, 108,50 m: duomomilano.it/en/spire/madonnina-main-spire/ | Veneranda Fabbrica (solo citata) | - |

## Metodo
- Pozzi = tipo `POZ`, comune Milano. Uso: pompe di calore se compare tra gli usi, poi potabile, abbassamento, altri.
- Fuori da mappa e quartieri: 116 senza coordinate, 22 con coordinate oltre 50 m fuori dal comune.
- Sostanze: nomi senza distinzione tra maiuscole (nel file «Somma» e «somma» tricloroetilene + tetracloroetilene).
- Limite di 10 µg/l: vale per la somma dei due solventi; le voci singole non si contano.
- Pozzi spia: ritrovati nell'elenco dei pozzi con il codice (ultime quattro cifre), entro 50 m: 4 acquedotto, 1 abbassamento, 3 altri usi, 1 piezometro.

## Errori delle bozze corretti
- Tetracloroetilene «sopra in 17%» non era giusto: il limite è della somma con la trielina (34% delle analisi, 6 punti su 9).
- Il file ha il limite solo nelle righe 2018: preso dal decreto e applicato a tutti gli anni.
- Cromo esavalente: sopra il limite 2 volte (la bozza diceva 1).
- «L'acqua di casa arriva da pozzi più profondi» tolto: 4 pozzi spia sono dell'acquedotto. «Lo standard delle falde è molto più severo del rubinetto» tolto: non verificato per tutte le voci.
