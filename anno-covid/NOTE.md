# Capitolo «La cassa integrazione» (anno-covid), 9 dicembre 2026

Bozza: `bozze-grafici/fonti-dicembre/capitoli/anno-covid/index.html`, anteprima `docs/anteprima/fc-anno-covid/`. Nessuna pagina in `docs/anno-covid/index.html` toccata.

## Fonte e licenza
- INPS, open data (opendata.inps.it): «CIG mensile per regione e provincia 2020» (file ID-5642: gennaio-agosto 2020, per provincia, tipo di cassa e classe di attività) e «CIG Ore Autorizzate mensili 2019-2021» (ID-5720: tutta Italia, mese per mese).
- Licenza letta sul sito dell'ente: nella pagina di ogni dataset (https://opendata.inps.it/opendata/dataset/cig-mensile-per-regione-e-provincia-2020 e .../cig-ore-autorizzate-mensili-2019-2021) c'è «Licenza Creative Commons Attribution»; il catalogo dati.gov.it dà CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/). Le pagine generali sugli open data dell'INPS non riportano la licenza.
- robots.txt di opendata.inps.it: vieta solo /api/, /revision/ ecc.; scarico con pause di 1 secondo.

## Metodo
- `scripts/01_dati.py` legge `raw/` e scrive in `docs/anno-covid/data/`: `cig_2020_milano_italia.json` e `cig_2020_milano_per_mese_tipo_settore.csv`. Controllo: la somma delle province del file provinciale è uguale al totale italiano del file nazionale (gen-ago 2020: 2.107 milioni di ore).
- Milano gen-ago 2020: 200,6 milioni di ore (9,5% dell'Italia, prima provincia); aprile 59,6 milioni (7,7% dell'Italia), 82 volte gennaio.
- 27 classi di attività INPS riunite in 8 gruppi + «altri»; ramo Commercio dell'INPS = commercio + servizi (alberghi, professionisti, intermediari).
- «Persone ferme per un mese» = ore del mese / 173 (40 ore x 52 / 12): è un calcolo, detto nel testo.

## Limiti
- Per la provincia solo 2020, solo gennaio-agosto: nessun 2019 né 2021 per Milano. Per l'Italia 2019, 2020 e gennaio-marzo 2021.
- Ore autorizzate, non usate. La tabella non dice se il mese è quello del fermo o dell'autorizzazione.
- Nella stessa pagina esiste già il capitolo ISTAT «Gli anni di vita persi» (pubblicato): il nuovo capitolo sta dopo «La città ferma».
