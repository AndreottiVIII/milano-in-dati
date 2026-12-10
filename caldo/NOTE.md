# Capitolo «L'ombra sui marciapiedi» (caldo), 9 dicembre 2026

Bozza: `bozze-grafici/fonti-dicembre/capitoli/caldo/index.html`, anteprima `docs/anteprima/fc-caldo/`.

## Fonte e licenza
- Xinyue Gu, Lukas Beuster, Xintao Liu, Eveline Van Leeuwen, Titus Venverloo, Fábio Duarte, «Neighborhood-level Shade Maps in Global Nine Cities», Zenodo, versione 1 del 18/12/2025, DOI 10.5281/zenodo.17972371; dati dell'articolo «Global patterns of inequality in pedestrian shade provision», Nature Communications 2026 (DOI 10.1038/s41467-026-69190-w).
- Licenza CC BY 4.0, letta sulla pagina della scheda Zenodo (https://zenodo.org/records/17972371).
- Scarico: Zenodo ha risposto 403 («unusual traffic from your network») alla richiesta diretta del file. Ci si è fermati, senza aggirare. Il file usato è `Milan.zip` (883.864 byte, uguale a quello indicato dalla scheda) già scaricato nella ricerca delle fonti e copiato in `raw/Milan.zip` (`scripts/00_scarica.py`). Il sito di Nature mostra un reindirizzamento per i cookie: l'articolo non è stato letto.
- Redditi: MEF per CAP, anno d'imposta 2024 (CC BY 3.0), già nella pagina Redditi (`docs/redditi/data/cap_milano.csv`, zone ricostruite `cap_zone_ricostruite.geojson`).

## Metodo
- Lo shapefile ha 6.428 righe per 5.552 sezioni di censimento 2021; per ogni sezione `Average sh` (quota di ombra 0-1) e `Total Popu` (residenti) sono costanti. Si ignorano le colonne «Home Value», «Per Capita», «Population» (valori incomprensibili).
- `scripts/01_ombra.py`: punto interno del poligono più grande di ogni sezione, assegnato al quartiere (nil.geojson semplificato) e alla zona CAP; media pesata sui residenti. Tutta Milano: 64,1% (media semplice 64,7%), 1.299.385 residenti, 89 sezioni sotto il 30%, 186.645 residenti in sezioni sotto il 50%. 87 quartieri su 88 hanno il dato (manca Parco Sempione).
- Ombra/reddito per 38 zone CAP: le 10 con più reddito 68%, le 10 con meno 62% (correlazione 0,40: legame debole, nessuna causa dichiarata).
- File nuovi in `docs/caldo/data/`: `ombra_quartieri.json`, `ombra_quartieri.csv`, `ombra_cap_redditi.csv`.

## Limiti
- È una simulazione estiva; giorno e ore per Milano non sono dichiarati nel deposito (negli esempi del programma: 21/6/2024-15/7/2024, medie sul giorno ogni 30 minuti). Il modello usa edifici in 3D e alberi dalle foto aeree.
- Quartieri piccoli o di soli parchi: pochi residenti, valori instabili (i più alti e bassi sono commentati solo se hanno almeno 5.000 residenti).
