# Il vento che non c'è: note di metodo

Pagina pubblicata il 22/12/2026 in `docs/vento/` (tema clima). La sorgente del testo e dei grafici è `bozze-grafici/vento-v2/index.html`, che resta solo sul PC: nel repo c'è `docs/vento/index.html`, la stessa pagina più i blocchi aggiunti dai programmi di `strumenti/`.

## Come si rifà
1. `python -I -X utf8 vento/scripts/prepara.py` -> `bozze-grafici/vento-v2/data/vento.json` (circa 40 KB) e, se la pagina è pubblicata, `docs/vento/data/vento.json`. Stampa a schermo i numeri della pagina.
2. Per cambiare testi o grafici: modificare la pagina, controllare le differenze con `docs/vento/index.html`, poi `python -I -X utf8 strumenti/dopo_pubblicazione.py vento`.
3. Controlli: server su `docs/` (`python -m http.server 8833 --bind 127.0.0.1 --directory docs`), poi `python -I -X utf8 vento/scripts/controlla.py http://127.0.0.1:8833/vento/`.

Il testo senza JavaScript della pagina pubblicata lo rifà `strumenti/statico.py`. Il numero in home (`docs/temi.json`) è scritto a mano: se i dati cambiano va aggiornato, e `strumenti/controlla_numeri_home.py` dice se non torna.

## Fonti (ARPA Lombardia su dati.lombardia.it, tutte CC0)
| Dato | Dataset | Sensore |
|---|---|---|
| Velocità del vento, Lambrate | hu5q-68e3, x9gp-z9xx, ed5f-uim8 | 2003 |
| Velocità del vento, via Brera | gli stessi | 19007 |
| Direzione del vento, Lambrate | purm-rsjf, ypty-e75m | 2005 |
| PM10 del giorno, Città Studi | nr8w-tj77 (2010-2017), g2hp-ar79 (dal 2018), nicp-bhqi (2026) | 10273 |
| Anagrafica delle stazioni | nf78-nj6b | |

File grezzi (solo sul PC): `_idee/fonti_2026-12-22/raw/lombardia_vento/` e `_idee/fonti_2026-12-22/bozze/vento/raw/`. Scaricati con `_idee/fonti_2026-12-22/bozze/vento/script/scarica_soda.py` (API SODA, pausa di 1,2 secondi come chiede il robots del sito).

## Metodo
- Periodo di Lambrate: 1/1/2013 - 18/11/2025; medie annue e orarie sugli anni interi 2013-2024. Brera: dal 2016 (nel 2014 solo zeri, 2015 vuoto).
- Media del giorno: valida con almeno 108 misure da 10 minuti su 144.
- Giorno di vento vero: media di almeno 3 m/s (10,8 km/h, scritto «11»).
- Punte: misura più alta di ogni giorno; si tolgono le misure di almeno 8 m/s in cui nessuna delle due vicine arriva alla metà (18,0 m/s il 6/2/2023; 8,0 il 21/8/2025).
- Inverno: novembre-febbraio; giorni ordinati per vento medio e tagliati in quattro gruppi uguali.
- Direzioni: otto settori di 45 gradi; debole 0,5-2 m/s, forte da 5 m/s.

## I due cambi di strumento a Lambrate (dedotti dai dati, non confermati da ARPA)
- 2011-2012: quattro mesi senza misure nel 2011, poi la media di uno stesso mese sale (luglio da 0,72 a 1,20 m/s) e gli zeri scendono dal 25-38% al 2-3%. L'anagrafica non segna nessun cambio.
- 19/11/2025: spariscono i valori 0,1 e 0,2 m/s.
- Da chiedere ad ARPA (Servizio Meteorologico): il sensore 2003 di Lambrate è stato sostituito nel 2011? e il 19/11/2025?
Dettagli e programmi della verifica: `_idee/fonti_2026-12-22/bozze/vento/RAPPORTO.md`.

## Differenza con via Brera
Nei giorni in comune Brera misura il 42% più di Lambrate. Con i quattro gruppi d'inverno il risultato è quasi uguale (58,7% e 15,6% contro 57,7% e 13,1%), per questo la notizia è costruita sui quarti e non su una soglia in m/s.

## Correzioni rispetto alla bozza C
- «1° gennaio: 250» è giusto nei dati (misura validata): la bozza tagliava il grafico a 160. Ora la scala arriva a 260.
- La bozza scriveva i nomi dei mesi spostati di uno (gennaio «2025», febbraio «gen»).
- Vento forte da nord o nord-ovest: 97,4% (la bozza diceva 97,5%, somma di due quote già arrotondate).

## Grafica
Otto forme, ognuna una volta: colonne giorno per giorno, tratti per anno, frecce, punti per giorno, scala verticale, linee orarie, barre affiancate, caselle mese per ora. Coppia Lambrate #0072BC e via Brera #00A651 controllata con il validatore. Nella scala a cinque blu del sito il più chiaro ha poco contrasto sul bianco: i numeri sono anche al tocco e in tabella.
