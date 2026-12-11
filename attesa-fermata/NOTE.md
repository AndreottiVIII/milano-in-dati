# Quanto aspetti alla fermata: note di metodo

## Capitolo «Milano si sveglia» (11 dicembre 2026)
- Quattro mappe dei 88 quartieri (NIL) alle ore 3, 5, 6 e 7 e curva dei passaggi nelle 24 ore. Prototipo h03 di `_idee/giro_2026-12-10/grafici-opus-3/`.
- Dati: `docs/attesa-fermata/data/fermate.json` (già pubblicato: passaggi per ora e per quartiere, GTFS Comune di Milano ds929, CC BY 4.0, martedì 24/11/2026). Colore di ogni quartiere = passaggi dell'ora / massimo dei passaggi in un'ora dello stesso quartiere, in cinque soglie (5, 20, 40, 60, 80%) sulla scala di blu del sito.
- Dato nuovo: `docs/attesa-fermata/data/risveglio_forme.json` (44 KB), creato da `attesa-fermata/scripts/risveglio_forme.py` a partire da `docs/caldo/data/nil.geojson` (confini NIL, Comune di Milano, CC BY): proiezione con il coseno della latitudine media, larghezza 400, un decimale. Nessun download.
- Pagina: `bozze-grafici/fonti-dicembre/capitoli/scripts/fai_attesa-fermata.py` (con `cap_attesa-fermata.html/.js`) applica il capitolo alla pagina pubblicata attuale; capitolo dopo gli strumenti e prima dei «Limiti dei dati».
- Numeri del titolo bloccati con `assert` nel programma: 966 passaggi alle 3, 32.798 alle 7.
- Idea ripresa da: Iten e Rittmeyer (SRF), «Wenn der Schweizer ÖV erwacht - Von 0 auf 6488 in vier Stunden», 14/7/2026, https://www.srf.ch/news/schweiz/wenn-der-schweizer-oev-erwacht-von-0-auf-6488-in-vier-stunden (pagina aperta l'11/12/2026).
