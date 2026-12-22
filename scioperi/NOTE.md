# Il venerdì degli scioperi: note di metodo

Pagina pubblicata il 22/12/2026 in `docs/scioperi/` (tema muoversi). Sorgente di testo e grafici in `bozze-grafici/scioperi-v2/src/`; `giorni.json` (l'elenco delle date) resta solo sul PC e lo rifà `fai_dati.py`.
Per aggiornarla: dopo il montaggio copiare `index.html` e `data/` da `bozze-grafici/scioperi-v2/` in `docs/scioperi/`, poi `python -I -X utf8 strumenti/dopo_pubblicazione.py scioperi`.

## Come si rifà
1. `python -I -X utf8 scioperi/scripts/scarica.py --aggiorna` -> `scioperi/raw/scioperi.tsv` (2,5 secondi tra le pagine).
2. `python -I -X utf8 scioperi/scripts/fai_dati.py` -> `bozze-grafici/scioperi-v2/src/giorni.json` (finisce dentro la pagina), `data/conteggi.json` (scaricabile) e `scioperi/raw/decisioni.tsv` (una riga per proclamazione con il motivo). Prima, aggiornare la data `AL`.
3. `python -I -X utf8 bozze-grafici/scioperi-v2/fai_pagina.py` -> `index.html`. Si ferma se un titolo non è più vero.
4. `python -I -X utf8 bozze-grafici/anteprima.py scioperi`.
5. Controlli: server su `docs/`, poi `python -I -X utf8 scioperi/scripts/controlla.py <url> <cartella-immagini>`.

## Fonte e licenza
Ministero delle Infrastrutture e dei Trasporti, Osservatorio sui conflitti sindacali, elenco scioperi: https://scioperi.mit.gov.it/scioperi. Robots: tutto permesso. **Nessuna licenza scritta**: si citano conteggi e date con la fonte, nessun file scaricabile con l'elenco, l'elenco grezzo non va nel repo (`raw/` è ignorata da git).

## Regola dei giorni
Scritta in testa a `scripts/fai_dati.py`. Punti che contano:
- «ATM» vale solo nel settore trasporto pubblico locale: negli scioperi aerei vuol dire gestione del traffico aereo (Techno Sky, 6/9/2016, contato per errore nelle bozze).
- Sciopero che comincia la sera e finisce il giorno dopo: conta il giorno dopo (nelle bozze 26/10/2018, 25/10/2019 e 23/10/2020 erano contati di giovedì; sui treni Trenord la differenza è grande).
- Il 1/11/2021 (generale di 15 giorni dentro la franchigia) è «in dubbio», come 16/12/2021 e 1/5/2026.

Con queste tre correzioni: 141 giorni di cui 83 di venerdì (59%); le bozze dicevano 143 e 80 (56%). Trenord: venerdì 28%, domenica 32% (le bozze: 22% e 22%).

## Franchigie
Art. 4 dell'Accordo nazionale del 28/2/2018 sul diritto di sciopero nel trasporto pubblico locale (delibera 18/138 della Commissione di garanzia), testo letto in https://www.filtcgil.it/documenti/146-tpl.pdf: 17/12-7/1, 27/6-4/7, **28/7-3/9**, 30/10-5/11, 5 giorni prima e dopo Pasqua, giorni delle elezioni. La delibera 25/20 (ferrovie) riporta la richiesta di un'associazione che indica per l'estate «27/7-5/9»: nei dati ci sono scioperi ordinari di aziende locali il 4 e 5 settembre, quindi si usa il testo dell'accordo. Sul sito della Commissione il testo vigente non è stato trovato.

## Grafica
Quattro forme, ognuna una volta: trattini per data (con due modi di metterli in fila: giorno della settimana o anno), caselle in un blu, colonne impilate, tabella degli ultimi dieci. Il grafico per mese della bozza A è stato tolto: lo mostra la vista «Quando nell'anno».
