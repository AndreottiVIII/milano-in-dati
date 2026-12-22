# Quanto sole prende Milano: note di metodo

Pagina pubblicata il 22/12/2026 in `docs/sole/` (tema clima); si monta da `bozze-grafici/sole-v2/`.
Per aggiornarla: dopo il montaggio copiare `index.html` e `data/sole.json` in `docs/sole/`, poi `python -I -X utf8 strumenti/dopo_pubblicazione.py sole`.

## Come si rifà
1. `python -I -X utf8 sole/scripts/fai_dati.py` -> `bozze-grafici/sole-v2/data/sole.json` (circa 43 KB) e `bozze-grafici/natale-v2/data/cielo.json` (1 KB, capitolo «Feste grigie» della pagina Natale).
2. `python -I -X utf8 bozze-grafici/sole-v2/fai_pagina.py` -> `bozze-grafici/sole-v2/index.html` (testi e grafici in `src/`).
3. `python -I -X utf8 bozze-grafici/anteprima.py sole`.
4. Controlli: `python -m http.server 8849 --bind 127.0.0.1 --directory docs`, poi `python -I -X utf8 sole/scripts/controlla.py sole sole`.

## Fonti (ARPA Lombardia su dati.lombardia.it, CC0)
- «Radiazione Globale fino al 2020» (63ns-e4tv) e «Radiazione Globale dal 2021» (cxym-eps2).
- Sensori: 6458 via Juvara (dal 1999), 2008 Lambrate (dal 2003), 19374 Brera (dal 2016).
- `sole/raw/giorni.tsv`: un rigo per sensore e giorno, ricavato dai file grezzi con `_idee/fonti_2026-12-22b/script/conta_sole.py`.
- Energia senza atmosfera: formula della radiazione extraterrestre (FAO Irrigation and Drainage Paper 56), latitudine 45,47.

## Metodo
- Giorno valido per un sensore: almeno il 90% delle misure attese.
- Quota = energia a terra / energia senza atmosfera. Sereno >= 0,60; grigio < 0,20 (soglie nostre). La quota è salvata in centesimi per difetto, così le soglie danno lo stesso conto nel programma e in pagina.
- Per ogni giorno, mediana dei sensori in funzione. Anni per sensore: solo con almeno 330 giorni.
- Medie per mese, anno e feste: anni interi 1999-2025. I dati arrivano al 28/2/2026.
- **4/12/2020 escluso**: tutti i sensori quasi a zero, misura sospetta.

## Cose da non scrivere
- Nessuna tendenza: i sensori non concordano (Lambrate sale, via Juvara quasi no).
- «Il 2022 è il più sereno per tutti e tre i sensori» non è esatto: Brera nel 2017 ha 186 giorni, nel 2022 185. Si scrive «tra i più sereni».
