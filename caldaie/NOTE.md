# Come si scalda Milano: note

Pagina pubblicata il 22/12/2026 in `docs/caldaie/` (tema casa).

## Come si rifà
1. `python -I -X utf8 caldaie/scripts/fai_dati.py` -> `bozze-grafici/caldaie-v2/data/caldaie.json`
2. `python -I -X utf8 bozze-grafici/caldaie-v2/fai_pagina.py` -> `bozze-grafici/caldaie-v2/index.html`
3. Portare `index.html` e `data/caldaie.json` in `docs/caldaie/` (prima controllare le differenze), poi `python -I -X utf8 strumenti/dopo_pubblicazione.py caldaie`.

I testi e i grafici stanno in `bozze-grafici/caldaie-v2/src/`.

## Fonti e licenze
| Dato | Fonte | Licenza |
|---|---|---|
| Catasto degli impianti termici (CURIT, `d7i4-7rpy`), solo Milano, 239.577 righe, scaricato il 22/12/2026 | Regione Lombardia - ARIA, dati.lombardia.it | CC0 |
| Numeri civici con il quartiere (`citta-15-minuti/out/civici_tempi.csv`) | Comune di Milano | CC BY |
| Confini dei quartieri (`docs/altezze/data/nil.geojson`) | Comune di Milano | CC BY |
| Soglia dei 12 kW | istruzioni del libretto di impianto CURIT (solo citate) | - |
| Regolamento sul gasolio | notifica 2024/0269/IT alla Commissione europea (solo citata) | - |

Le righe grezze hanno gli indirizzi e non vanno online. Il programma le cerca in `caldaie/raw/`, poi in `_idee/fonti_2026-12-22/raw/lombardia_curit/`.
Per riscaricarle: `_idee/fonti_2026-12-22/script/scarica_soda.py d7i4-7rpy <cartella> "ubicazione_comune='MILANO'"` (filtro da ricontrollare al primo riuso: non è scritto nel registro dello scarico).

## Metodo
- Caldaie = `generatore_categoria` «Gruppi termici o caldaie». A gasolio = «GASOLIO» tra i combustibili (403 solo gasolio, 3 anche a gas).
- «Registrata» = presente nel catasto. «Controllata» = anno dell'ultimo rapporto di controllo (dal 2022 per l'età, dal 2024 per il gasolio). Mai «accesa».
- Condensazione: `generatore_tecnologia` = «A Condensazione», sul totale delle caldaie installate nell'anno (2001-2024).
- Pompe di calore: macchine con il servizio di riscaldamento invernale e almeno 12 kW. Nessun confronto con le caldaie.
- Quota del teleriscaldamento: potenza delle sottostazioni / (sottostazioni + caldaie sotto 20 MW) del quartiere.
- Quartiere: via (parole in ordine alfabetico) e numero civico; se il civico manca, la via quando sta per l'80% in un quartiere.

## Difetti trovati nei dati
- 132 sottostazioni con potenza di 1 kW o meno (valore di comodo), 69 alle Tre Torri. 5 quartieri le hanno tutte così: in mappa «potenza non scritta».
- Gallaratese: una sottostazione da 20.560 kW. Senza, la quota passa dal 53,6% al 48,6%. Lasciata, dichiarata nei limiti.
- Anno 2000: 10.080 caldaie (data di comodo).
- Condensazione 2024: 93,46%, quindi «93,5%» (la bozza A scriveva «94%» sul grafico: doppio arrotondamento).

## Da tenere d'occhio
Il numero in home (`docs/temi.json`) è scritto a mano. Ricontrollare ogni tanto se il divieto del gasolio è stato approvato.

## Capitolo sul clima (22/12/2026, pubblicato)
`python -I -X utf8 caldaie/scripts/fai_gradi.py` -> `bozze-grafici/caldaie-v2/data/gradi.json`, poi `fai_pagina.py` li scrive dentro la pagina. Fonte: Eurostat nrg_chddr2_a (CC BY 4.0), copia in `caldaie/raw/`. Sono gradi giorno, non consumi: non scrivere che le caldaie consumano meno per questo.
