# Agosto 1943: la Milano bombardata

Pagina: `docs/bombardamenti/` (bozza in `bozze-grafici/bombardamenti-v2/index.html`, anteprima con `python -I -X utf8 bozze-grafici/anteprima.py bombardamenti`).
Programma: `bombardamenti/scripts/prepara_bombardamenti.py` (rilanciabile, riscrive tutto in `docs/bombardamenti/data/` e `bombardamenti/pulito/`; si ferma se i totali non tornano).

## Fonte principale
- Comune di Milano, Demanio patrimonio, «Edifici bombardati 1943», geoportale: https://gisportal.comune.milano.it/server/rest/services/D_Demanio_patrimonio/Edifici_bombardati_1943/MapServer/0
- Licenza: «Licenza Creative Commons Attribuzione (CC-BY 4.0)» (scritta nella scheda del servizio, copiata in `raw/servizio_scheda.json`). «Dati aggiornati all'ultima rilevazione del 2023».
- Il Comune cita come bibliografia: Rastelli (2000), AA.VV. Milano in guerra (1979), AA.VV. Milano nella resistenza (1975), Ganapini (1992), Ogliari Milano anno zero (1999) e Il Teatro alla Scala (2001).
- La scheda dice: «Le incursioni inglesi causarono tra 1.200 e 2.000 morti» (il testo di Colombo lo riferisce a tutti i 60 attacchi della guerra: nella pagina si usa la versione di Colombo).
- Copia: `raw/edifici_bombardati_1943.geojson` (119 edifici, scaricata il 30/11/2026, copia di `_esplorazione/dati_nuovi/bombardamenti_1943/`).
- Schede PDF per edificio: campo URL_ALLEG (gisportal.../Bombardamenti43/N.pdf; «nessuno.pdf» = senza scheda). Nella pagina c'è il link, non la copia.

## Contesto storico (fatti usati, ognuno con fonte)
- Mauro Colombo, «I bombardamenti aerei su Milano durante la II guerra mondiale», testo su https://www.comune.cinisello-balsamo.mi.it/pietre/IMG/pdf/I_bombardamenti_aerei_su_Milano_durante.pdf (usa la stessa bibliografia del Comune). NON copiato nel repository (testo con diritti): letto e riassunto.
  - 7-8 agosto: bombe dalle 1.10, 600 edifici distrutti, 161 morti, 281 feriti.
  - 12-13 agosto: 504 aerei (321 Lancaster, 183 Halifax), 380.000 spezzoni incendiari; Palazzo Marino, Castello, San Fedele, Santa Maria delle Grazie (non il Cenacolo, protetto da sacchi di sabbia), Duomo, Galleria.
  - 14-15 agosto: 140 Lancaster; Castello, Palazzo Reale, Dal Verme, Verdi.
  - 15-16 agosto: allarme 0.31, 199 Lancaster decollati; Archivio di Stato, Duomo, Scala (tetto sfondato), Rinascente.
  - Bilancio di agosto: 50% degli stabili colpiti, 15% gravemente; senza tetto almeno 250.000, sfollati 300.000; 60 attacchi in tutta la guerra, tra 1.200 e 2.000 morti; Scala riaperta l'11/5/1946 (Toscanini); Montagnetta di San Siro fatta con le macerie.
  - 24/10/1942: 135 morti; 14-15/2/1943: 133 morti, 7.950 senza tetto (non in grafici, solo in nota).
- Wikipedia, «Bombing of Milan in World War II» (CC BY-SA 4.0): controllo delle date (7/8, 12/13, 14/15, 15/16 agosto) e dell'Ospedale Maggiore colpito il 15-16. Discordanze tra fonti: 24/10/1942 171 morti (Wikipedia) contro 135 (Colombo); agosto «oltre mille morti» (Wikipedia, Linkiesta 1.033 senza fonte). Nella pagina: nessun conto per notte, solo il dato di Colombo per il 7-8; i totali di agosto non sono scritti.
- Non trovati dati aperti sui morti o sulle case distrutte per zona: scritto nei limiti.

## Metodo
1. Lettura del geojson (python -I). Controlli: 119 edifici, 109 esistenti, 10 no, «Totalmente distrutto» = «Esistente: No» (coincidono), 99 Polygon + 20 MultiPolygon.
2. Nomi: maiuscolo del Comune -> maiuscola iniziale con articoli minuscoli; refusi corretti: COLLEGGIO, «Via Olmetto3», «Ex-Ospedale ... Cà Granda» -> «Ex Ospedale ... Ca' Granda».
3. Sagome semplificate (Douglas-Peucker 1,2 m), coordinate a 5 decimali, solo anelli esterni. edifici.json 130 KB.
4. Quartiere: centroide (formula dell'area) cercato dentro `docs/alberi/data/nil.geojson` (88 NIL). 5 edifici hanno nel file un nome più corto dello stesso quartiere. Duomo 69, Brera 23, Guastalla 13, Magenta - S.Vittore 7, altri 7 quartieri con 1 (tornano con i numeri del file del Comune).
5. Riquadro della mappa: lon 9,1655-9,2095, lat 45,4525-45,48. Fuori: Palazzo detto «La Simonetta», Ex Cascina Pozzobonella, Certosa di Garegnano.
6. Meteo: Brera, giornaliero, da `docs/il-tuo-giorno/data/temperature_brera_giornaliere_1931-2026.csv` (serie Maugeri/ECA&D, uso non commerciale con citazione), 5-19 agosto 1943. Notti: 8 ago min 23,2 max 31,6; 13 ago 23,6/29,0; 15 ago 23,8/33,0; 16 ago 25,2/30,9.
7. Età palazzi: `docs/palazzi/data/nil.csv` (ISTAT 2011, CC BY 4.0), quartieri con almeno 100 edifici; Milano 35,8% prima del 1946 (64,2% dopo), Duomo 60,4% (39,6% dopo).

## Limiti (anche nella pagina)
- Edifici noti e importanti (soprattutto palazzi storici), non tutte le case: la concentrazione nel centro è in parte un effetto dell'elenco.
- Danno in 3 gradi, senza notte né dettaglio. «Esiste ancora» riguarda l'edificio di allora (Dal Verme è oggi sala per concerti).
- Meteo = giorno intero, non l'ora delle bombe.
- «Dopo il 1945» non vuol dire ricostruzione.

## Per la pubblicazione
- Aggiungere la pagina a `docs/temi.json` (tema: cultura) e a `docs/menu.js` se serve; poi `strumenti/dopo_pubblicazione.py` (statico, riserva spazio, seo, condividi). Copia in docs/bombardamenti/index.html della bozza senza striscia di anteprima.
- La pagina legge anche `../alberi/data/nil.geojson`.
- html-validate non lanciato (qui non c'è Node). Lighthouse non fatto.
