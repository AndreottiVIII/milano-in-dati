# Dove va il 5 per mille (cinque-per-mille)

Pagina sugli enti con sede a Milano che ricevono il 5 per mille, anni 2019 e 2022-2025 (2020 e 2021: file non disponibili). Stato al 2/12/2026: **anteprima**, non pubblicata.

## Fonte
- Agenzia delle Entrate, "5 per mille - Elenco enti destinatari del contributo ammessi in una o più categorie di beneficiari" (elenco complessivo), CSV.
  - AF2019: 5 file, edizione del 29/9/2026 — https://www.agenziaentrate.gov.it/portale/elenco-complessivo-dei-beneficiari-2019
  - AF2022: 6 file, edizione del 13/10/2026; AF2023: 6 file, 8/10/2026; AF2024: 7 file, 15/10/2026 (scaricati a mano da Davide, copiati in raw/ dal coordinatore il 2/12/2026). Colonna ETS chiamata "ETS e ONLUS" nel 2022-2023; nei file 2023-2024 c'e' una riga di nota in fondo a ogni parte (saltata).
  - AF2025: 7 file, edizione del 5/11/2026 — https://www.agenziaentrate.gov.it/portale/elenco-complessivo-degli-enti-ammessi-in-una-o-pi%C3%B9-categorie-di-beneficiari1
- I CSV sono copiati in `raw/af2019` e `raw/af2025` dalla cartella di fattibilità `ClaudeTower/cinque-per-mille/dati/` (scaricati il 2/12/2026). I file 2025 sono identici a quelli già usati da `terzo-settore` (stesso hash).
- Licenza: non indicata dall'Agenzia. Si pubblicano solo somme, classifiche e gli enti con sede a Milano (JSON piccoli), mai i CSV interi. `raw/` è fuori da git.
- Abitanti delle 18 grandi città: `docs/terzo-settore/data/citta.csv` (ISTAT 1/1/2025, CC BY 4.0), già sul PC.
- Il sito dell'Agenzia blocca i programmi (robots.txt 403): nessuna richiesta all'Agenzia da qui.

## Programmi (`scripts/`)
- `cpm_leggi.py`: legge i CSV di un anno (righe di titolo, numeri all'italiana, apostrofo del codice fiscale, colonne che cambiano nome tra gli anni, segni X e R separati).
- `build_pagina.py`: scrive `riepilogo.json`, `grafici.json`, `cerca.json` in `bozze-grafici/cinque-per-mille-v2/data/` (o nella cartella data come argomento: alla pubblicazione `docs/cinque-per-mille/data/`).
- `controlla_anni.py`: per ogni anno controlla titoli "parte k di n", intestazioni, progressivo 1..N senza buchi, codici fiscali doppi, segni X/R; stampa totali. Esito 2/12: tutto ok per i cinque anni. I CSV non hanno il totale nazionale (sta nei PDF).
- `anni.json`: anni disponibili con data dell'edizione. `nomi_brevi.csv`: nomi corti degli enti nei grafici. `gemelli.csv`: enti da leggere insieme.
- Uso: `python -I -X utf8 cinque-per-mille/scripts/build_pagina.py`, poi `python -I -X utf8 bozze-grafici/anteprima.py cinque-per-mille`.

## Aggiungere altri anni (2020, 2021)
1. Davide scarica a mano (browser) i CSV dell'elenco complessivo dell'anno e li mette in `raw/afAAAA/parte1.csv`, `parte2.csv`, ...
2. Si aggiunge una riga in `scripts/anni.json` con la data dell'edizione e la pagina.
3. Si rilancia `build_pagina.py`: la serie per anno (`riepilogo.json` -> `serie`) e la ricerca prendono tutti gli anni; i confronti usano il primo e l'ultimo. I grafici del capitolo "chi sale e chi scende" restano primo contro ultimo anno.
Se l'anno ha una colonna nuova o un nome di colonna diverso, va aggiunto in `CATEGORIE` di `cpm_leggi.py` (il programma si ferma se trova righe senza X né R).

## Scelte di metodo
- **Milano** = sede legale con Comune MILANO e provincia MI.
- **Giganti** = enti con almeno 10.000 firme nell'anno (30 nel 2025, 28 nel 2019); **realtà cittadine** = gli altri beneficiari (importo > 0). Criterio di dimensione, scritto nella pagina.
- **R** (solo 2025, assente nel 2019 e 2022-2024; 2.035 caselle, tutte nella colonna ETS; 2.023 enti con sola R, 24,2 milioni; a Milano 90 enti, 488.767 euro): significato ignoto. Trattate **a parte**: restano nei totali (il file indica un importo erogabile; c'è anche Medici senza frontiere, 9,4 milioni, che toglierebbe a Roma 11,9 milioni di R in tutto), sono segnate nella ricerca e nel grafico degli euro per firma (cerchi vuoti) e non entrano in "chi sale e chi scende". Senza R: Milano 163,6 milioni, 28,3%.
- **Euro per firma** = importo delle scelte espresse / numero scelte (senza la quota delle firme generiche), enti con almeno 100 firme. Per questo EY risulta 1.005 euro (la fattibilità, con l'importo totale, diceva 1.006).
- **Gemelli**: associazione + fondazione Opera San Francesco (insieme da 2.046.483 a 2.065.344); Fondazione AIRC + Fondazione italiana per la ricerca sul cancro (che nel 2019 aveva "AIRC" nel nome e nel 2025 non è più nell'elenco: legame dal nome, la fusione non è verificata).
- Euro correnti, non corretti per i prezzi. Importi "erogabili", non pagamenti.

## Numeri principali (2025)
Milano 164.067.649 euro (27,2% di 603,1 milioni), 2.642 enti ammessi, 2.202 beneficiari, 440 a zero. AIRC 82,7 milioni (50,4%). Giganti 85%, realtà cittadine 2.172 enti e 15% (24,9 milioni, metà sotto 2.286 euro). Crescita 2019-2025 +24,4 milioni, di cui AIRC (con gemella) +15,4 (63%), realtà cittadine +1,1. Comune di Milano 429.529 euro da 6.777 firme (2019: 394.544 da 6.956, primo in Italia; 2025 secondo dopo Roma), 5,0 firme ogni 1.000 abitanti, 11° su 18.

## Serie 2019, 2022-2025 (aggiunte il 2/12 sera)
- Milano: 139,7 / 142,8 / 142,7 / 142,0 / 164,1 milioni; quota 27,6 / 28,0 / 27,3 / 27,2 / 27,2%; senza AIRC 14,5% -> 13,5%. Italia 505,8 / 510,7 / 522,3 / 523,0 / 603,1 milioni.
- Il salto e' tutto nel 2025 (+22,1 milioni a Milano; in Italia +80,1): firme 15,18 -> 15,56 milioni, euro medi per firma 29,6 -> 33,5.
- Comune di Milano: 394.544 / 416.821 / 421.220 / 412.038 / 429.529 euro; primo nel 2019, 2023, 2024, secondo dopo Roma nel 2022 e 2025.
- Opera San Francesco: lo spostamento dall'associazione alla fondazione avviene nel 2025 (fondazione 55.192 nel 2024, 951.498 nel 2025).
- Grafici a serie: quota per anno (cap. 1), colonne per anno e gruppo (cap. 5), Comune Milano-Roma (cap. 6), ricerca con tutti gli anni. Pallini collegati restano 2019 -> 2025 (anni in mezzo al tocco).

## Alla pubblicazione (da fare, non fatto)
- Copiare la bozza in `docs/cinque-per-mille/index.html` e lanciare `build_pagina.py docs/cinque-per-mille/data`.
- Voci in `menu.js`, elenco della home e `temi.json`; `strumenti/dopo_pubblicazione.py cinque-per-mille`.
