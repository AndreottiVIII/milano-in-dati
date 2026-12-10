# Gli animali e le piante di Milano (pagina `natura`)

Bozza del 9/12/2026. Titolo di lavoro. Anteprima: `docs/anteprima/natura/` (da bozze-grafici/natura-v2/).

## Fonte
- **GBIF** (Global Biodiversity Information Facility), servizio pubblico di ricerca `api.gbif.org/v1/`, senza account.
- Cosa: osservazioni di persone (`HUMAN_OBSERVATION`) e di strumenti (`MACHINE_OBSERVATION`), solo "presente", dentro il confine del Comune di Milano (da `docs/hinterland/data/comuni.geojson`, comune con `g = "MILANO"`), anni 2015-2026 scaricati, 2015-2025 usati (il 2026 è incompleto: 4.269 righe).
- Scaricato il 9/12/2026: 120.509 righe (116.240 nel periodo usato). Il totale per anno coincide con i conteggi a faccette di GBIF (`scripts/controllo_totali.py`: una sola riga di differenza, senza mese, nel 2021).
- Non usato iNaturalist direttamente (controllo anti-robot): c'è già dentro GBIF come "iNaturalist Research-grade Observations".
- Elenco delle specie introdotte: GRIIS Italia (Global Register of Introduced and Invasive Species), dataset GBIF `f6ae66a3-f267-4d03-8541-fdfa7ffc9eaf`, DOI 10.15468/n4iafs, CC BY 4.0, 1.720 specie (modificato 26/3/2026).
- Nomi italiani: `species/<chiave>/vernacularNames` (Catalogue of Life, EUNIS) per le specie più osservate; correzione a mano di "Scioattolo Grigio" in "Scoiattolo grigio" (errore del catalogo).

## Licenza e condizioni d'uso
- **Pagina dei termini di GBIF (https://www.gbif.org/terms): NON letta.** Il sito gbif.org risponde con controllo anti-robot (Cloudflare, "Just a moment", 403 anche per robots.txt e per la pagina dei termini). Non è stato aggirato.
- Cosa risulta invece da fonti leggibili:
  - documentazione tecnica GBIF (https://techdocs.gbif.org/en/openapi/): "Most use of the GBIF API does not require authentication"; le richieste troppo rapide o numerose possono avere errore 429; per script lunghi si consiglia l'API di download. Usata una pausa di 1,1 secondi tra le richieste, nessun errore 429, User-Agent con nome del progetto. `https://api.gbif.org/robots.txt` vieta solo `/v1/image/unsafe`.
  - https://techdocs.gbif.org/en/data-use/: "Under the terms of the GBIF data user agreement, users who download data agree to cite a DOI." Qui non c'è un download (le righe sono state lette con la ricerca): quindi non c'è un DOI di scarico; sono citati i DOI dei singoli archivi.
  - le licenze stanno su ogni archivio (campo `license`, elenco da `enumeration/license`: CC0 1.0, CC BY 4.0, CC BY-NC 4.0). Sulle 116.240 righe: 74.008 CC BY 4.0, 41.875 CC BY-NC 4.0, 357 CC0. Il sito è CC BY-NC: compatibile.
- **Da fare prima di pubblicare:** leggere a mano (da un browser) https://www.gbif.org/terms e https://www.gbif.org/citation-guidelines e confermare la frase di citazione. Si pubblicano solo conteggi aggregati: nessuna foto, nessuna riga singola, nessun nome di persona (chi osserva è contato con un codice anonimo, mai pubblicato; i codici stanno solo in `raw/`).

## Archivi principali (nel periodo usato)
eBird (Cornell Lab of Ornithology, 10.15468/aomfnb, CC BY 4.0) 60.249; iNaturalist Research-grade (10.15468/ab3s5x, CC BY-NC 4.0) 15.687; Atlas of Breeding Birds in the City of Milan 2009-2024 (Università di Milano, 10.15468/9w6arm, CC BY-NC 4.0) 14.722; Atlas of Wintering Birds in Italy AIRONE (Università di Milano, 10.15468/drf5e8, CC BY-NC 4.0) 11.825; Pl@ntNet automatically identified (10.15468/mma2ec, CC BY 4.0) 8.864; Pl@ntNet observations (10.15468/gtebaa) 2.109; vertebrati urbani (Università di Milano, 10.15468/kutmqn, CC BY 4.0) 1.525; Observation.org (10.15468/5nilie, CC BY-NC 4.0) 805.

## Metodo
1. `scripts/scarica_occorrenze.py`: ricerca a pezzi di 300 righe; dal 2021 un mese alla volta, perché oltre i 10.000 risultati per richiesta il servizio non risponde. Salva solo i campi utili in `raw/occ/` (riprende da dove si è fermato).
2. `scripts/dataset_info.py`, `scripts/griis_italia.py`, `scripts/nomi_specie.py`: titoli/DOI degli archivi, elenco GRIIS, nomi italiani.
3. `scripts/aggrega.py`: assegna ogni punto al quartiere (NIL, `docs/caldo/data/nil.geojson`), calcola i conti e scrive `bozze-grafici/natura-v2/data/` (riepilogo.json, specie.json, quartieri.json, nil.geojson).
4. `scripts/pagina_js.js` + `scripts/monta_pagina.py`: il codice dei grafici viene rimontato dentro `bozze-grafici/natura-v2/index.html`; poi `bozze-grafici/anteprima.py natura`.
5. Controlli: `scripts/controlla.py`, `scripts/foto.py`, `scripts/interazioni.py` (server su porta 8812).

Per rifare tutto: i passi 1-3 in ordine (il 3 due volte la prima volta: serve `raw/tabella.pkl` per i nomi, poi i nomi, poi di nuovo il 3).

## Scelte
- Gruppi: uccelli (classe Aves), piante (regno Plantae), insetti, mammiferi, rettili e anfibi, funghi, altri animali.
- Mappe: tolte le righe con incertezza di posizione sopra 1 km (1.240) e quelle fuori dai confini semplificati (333). Quartieri con meno di 30 righe: grigi (uno: Stephenson).
- Specie introdotte = specie GRIIS Italia presenti nei dati, **tolte la gazza (Pica pica) e la tarantola muraiola (Tarentola mauritanica)**: nell'elenco GRIIS sono segnate come introdotte, ma per Milano non si può dire che lo siano. Decisione presa da me: da confermare con Davide.
- Calendario: regola fissa (vedi "Come è fatto" nella pagina).
- Colori: nessun rosso (non c'è confronto di Milano con altre città); categorie in colori diversi, mappe in un solo blu.
- Il verde dei quartieri (pagina Parchi e verde) è stato provato come spiegazione delle segnalazioni per km²: il legame è debole (correlazione di Spearman 0,24), quindi non è nella pagina.

## Dubbi
- Termini di GBIF non letti (vedi sopra).
- Il calo di Pl@ntNet dal 2022 al 2023 (2.496 → 310) non ha una spiegazione trovata.
- Persone distinte: solo eBird e iNaturalist (gli altri archivi non indicano chi osserva).
