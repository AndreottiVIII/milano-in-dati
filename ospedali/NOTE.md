# Ospedali di Milano: note

Bozza: `bozze-grafici/ospedali-v2/index.html`. Dati della pagina: `docs/ospedali/data/` (tutti sotto 2 MB). Programmi in `scripts/`, da lanciare in ordine con `python -I -X utf8`, User-Agent `milano-in-dati/1.0`.

## Fonti e licenze (in `dati_grezzi/`)
| Fonte | File | Licenza |
|---|---|---|
| Comune di Milano DS683, posti letto strutture ospedaliere e case di cura 2010-2023 (file del 1/9/2025, copia dei dati del Ministero, con indirizzo, NIL, coordinate) | `ds683.csv`, `ds683.geojson` | IODL 2.0 (scheda: "Italian Open Data License v2.0"; il campo licenza CKAN dice "Other (Attribution)") |
| Ministero della Salute, posti letto per Regione e disciplina 2010-2023 | `min_regione_*.csv` | IODL 2.0 |
| Ministero della Salute, posti letto per struttura ospedaliera 2010-2023 (con comune) | `min_struttura_*.csv` | IODL 2.0 |
| Eurostat demo_r_d2jan, popolazione 1 gennaio Italia e Lombardia | `eurostat_demo_r_d2jan_IT_ITC4.json` | CC BY 4.0 |
| OpenStreetMap (Overpass, 9/11/2026): ospedali e pronto soccorso | `osm_ospedali_milano.json` | ODbL |
| ISTAT, abitanti delle città: da `docs/auto/data/confronto_citta.csv` e `popolazione/pulito/` (non copiati) | | CC BY 4.0 |
| Rete pedonale e civici: da `citta-15-minuti/out/` (sola lettura, non copiata) | | OSM ODbL, Comune CC BY |
| Confini NIL e residenti: da `docs/medici-farmacie/data/nil.geojson` (ridotti) | | Comune CC BY |

Passi: 01 scarica, 02 OSM, 03 Eurostat, 04 punti (ospedali e pronto soccorso), 05 minuti a piedi, 06 dati della pagina, 07 donazione organi, 08a controllo posizioni (Nominatim, solo rete), 08 grandi macchine.

## robots.txt
- dati.salute.gov.it: consente tutto. dati.lombardia.it: crawl-delay 1 (rispettato, solo API di catalogo).
- dati.comune.milano.it: `robots.txt` risponde 403 (pagina "accesso non consentito"). Scaricato solo il file indicato dall'API pubblica CKAN, una volta. Da segnalare a Davide.
- Il sito del Ministero chiude le connessioni di urllib: i download usano curl.

## Scelte e limiti
- Pubblico = "Ospedale a gestione diretta" + "IRCCS fondazione"; privato accreditato = IRCCS privato, casa di cura, ospedale classificato (San Giuseppe). Scelta nostra.
- Gruppi storici: Galeazzi = 30946-0/-1 + Sant'Ambrogio 30112; San Siro 30119 + 30946-2; Turro 30104+30950; Riabilitazione 30373+30949; Capitanio 30118+30389+30936-3; Policlinico 30925-1/-2. Controllo: la somma dei gruppi uguale al totale di Milano ogni anno.
- Abitanti di Milano prima del 2019 non confrontabili (ISTAT ricostruita 2010 1,25 M, anagrafe 1,32 M): niente serie per abitante nel tempo, indice 2010=100. Per il 2023 ISTAT 1.371.499 (con l'anagrafe 1.417.597: 6,4 invece di 6,6 per 1.000).
- Pronto soccorso: nessun elenco aperto ufficiale. Lista a mano da OSM (22 punti: 11 generali a Milano, 5 specialistici, 6 fuori comune). Generale/specialistico deciso da noi dai nomi. Melloni e Città Studi dipendono dal tag OSM.
- Minuti a piedi: rete pedonale di citta-15-minuti, 4,5 km/h, mediana dei civici residenziali per quartiere (equi-peso), tetto 9.000 m. Un solo punto per ospedale.
- Non trovati dati aperti su: accessi e attese al pronto soccorso (Regione Lombardia: solo "Paziente cronico", "Ricoveri per ospedale" 2010-2016 senza residenza); pazienti da fuori Milano (nessun dato aperto con la residenza di chi si ricovera).
- Nel 2021-2022 letti Covid (+448 infettive e +467 medicina generale tra 2019 e 2021).
- Posizione mancante per Tumori, Besta, Casa di cura Policlinico dal 2021: presa da anni precedenti.

## Capitoli aggiunti il 1/12/2026 (anteprima, non ancora pubblicati)
Bozza: `bozze-grafici/ospedali-v2/index.html` (riparte dalla pagina pubblicata, senza i blocchi generati da `strumenti/` condividi/seo/statico/riserva: li riscrive `dopo_pubblicazione.py`). Due capitoli nuovi in fondo alla pagina, prima dei testi chiusi.

Passi nuovi: 07 donazione organi, 08a controllo posizioni, 08 grandi macchine. Scrivono file NUOVI in `docs/ospedali/data/` (i file vecchi non sono toccati).

### "TAC, risonanze e grandi macchine"
| Fonte | File | Licenza |
|---|---|---|
| Ministero della Salute, open data "Apparecchiature sanitarie" (inventario nazionale, DM 22/4/2014), file del 30/11/2026 (scheda aggiornata il 1/12/2026, ma il file è ancora quello del 30/11), con coordinate; dizionario dei campi | `salute_apparecchiature_20261130.csv` (uguale byte per byte a quello già in `_esplorazione/dati_nuovi/salute_gov/`), `salute_apparecchiature_dizionario.pdf` | IODL 2.0 |
| ISTAT, abitanti delle città e dell'Italia al 1/1/2025 | da `docs/auto/data/confronto_citta.csv` (non copiato) | CC BY 4.0 |
| OpenStreetMap, Nominatim (1 richiesta al secondo, User-Agent milano-in-dati/1.0), solo per controllare indirizzi di strutture sanitarie | `pulito/macchine_posizioni.json` (copia delle risposte) | ODbL |

- Il robots.txt di dati.salute.gov.it consente tutto.
- **Campi**: `num_apparecchiature` = macchine per struttura, tipo, classe CND e descrizione CND. `num_app_disponibili` NON si somma: è ripetuto su ogni riga della stessa classe CND (il dizionario dice "per tipologia e classe CND"); sommandolo si conta doppio (Milano: 404 invece di 383). Si usa `num_apparecchiature` (383 a Milano); "disponibili" una volta per struttura-tipo-classe = 370.
- **Tipi** (colonna `tipo_apparecchiatura`): TAC, RMN (risonanza), PET (sempre TAC/PET), ACC (acceleratori lineari), MMI (mammografi), ANG (angiografi), ROB (robot chirurgici), GCC e GTT (gamma camere, anche con TAC) uniti in "gamma". Non c'è un campo pubblico/privato né accreditato/non accreditato.
- **Comune** letto dall'indirizzo ("... - 20100 - Milano (MI)"). Milano 383 macchine in 67 sedi (65 sulla mappa).
- **Pubblico/privato** (scelta nostra): pubblico = azienda che comincia per ASST, tre fondazioni IRCCS pubbliche (Ca' Granda, Tumori, Besta) e il Pio Albergo Trivulzio (ente pubblico, ma il file lo mette sotto l'ATS); tutto il resto privato (accreditato o no, il file non lo dice). Milano: 159 pubbliche, 224 private.
- **Posizioni sbagliate nel file** (10 codici): Istituto Clinico Città Studi (12 km), Auxologico San Michele (7,5 km), Santa Maria Nascente (68 km), Pini (mancante), Santagostino Corvetto e Repubblica (a Roma), Casa di cura San Giovanni (5 km), ASST Santi Paolo e Carlo (ufficio invece dell'ospedale San Paolo), Santagostino Susa e San Babila Bionics (stessa posizione di un'altra sede). Per gli ospedali si usa la posizione già controllata nella pagina (`riepilogo.json`); per gli altri l'indirizzo su Nominatim se il file è a più di 500 m; Susa e San Babila (4 macchine in tutto) non hanno una posizione sicura: nei totali, non sulla mappa.
- Ospedali con più codici nel file (IEO 000089 e 030941, Tumori 003554 e 030922, Sacco 002300 e 030916, Monzino, Buzzi, Igea): uniti per sede. Non si può escludere un doppio conteggio.
- **Confronto tra città**: stesse dieci della pagina; Italia = somma di tutte le regioni (8.644 macchine su 58.942.828 abitanti = 14,7 ogni 100.000). Dati poco completi in alcune regioni: Genova 9,4 ogni 100.000, nessun acceleratore lineare (Liguria ne ha 4 in tutto). Da leggere con cautela.
- Risultati (da `08_macchine.py`): Milano 28,1 ogni 100.000 (Italia 14,7; terza dopo Bari 34,2 e Napoli 31,0); risonanze prima (6,9), acceleratori, angiografi e robot seconda, TAC sesta (5,3), mammografi settima (5,4). 39 quartieri su 88 con almeno una macchina; Niguarda, San Raffaele e Policlinico 117 su 383 (30,5%).

### "Sì o no alla donazione degli organi"
- Fonte: Centro nazionale trapianti, "Indice del dono 2025" (file .ods del sito trapianti.salute.gov.it, scaricato il 1/12/2026 dal rapporto in `_idee/raccolta_2026-12-01/`), dichiarazioni di volontà raccolte dai comuni al rinnovo della carta d'identità elettronica (CIE), 1/1-31/12/2024. Contenuti CC BY 4.0, dati IODL 2.0. Copia del foglio comuni: `dati_grezzi/cnt_indice_dono_2025_comuni.csv` (7.474 comuni).
- Anno: 2024. Il foglio "INDICE" del file dice "01/01/2024 - 31/12/2025" (refuso: il file è di aprile 2025); il comunicato del CNT dice 2024.
- Controlli nel programma: sì + no = dichiarazioni; dichiarazioni + astenuti = CIE rilasciate.
- Risultati (da `07_donazione_organi.py`): Milano 64.397 sì, 31.892 no, 75.740 senza risposta su 172.029 CIE: 66,9% di sì tra chi risponde, 44,0% senza risposta; 15ª su 44 grandi città (24ª per l'indice complessivo del CNT). Italia 63,7% e 41,9%; Lombardia 65,2%. I 132 comuni della città metropolitana senza Milano: 63,0% di sì, 38,9% senza risposta. Con almeno 300 dichiarazioni (sì+no) i comuni sono 115 (rapporto del 1/12: 116): 70 stanno sotto Milano e 45 sopra; 6 hanno più della metà delle CIE senza risposta (Sesto San Giovanni 72,5% di sì e 65,1% senza risposta; Cassano d'Adda 77,5% e 57,9%).
- Mappa: geometrie da `docs/hinterland/data/comuni.geojson` (ISTAT 1/1/2021), 133 comuni di Milano + 55 di Monza e Brianza (questi ultimi in grigio chiaro, senza dato). Classi a quartili tra i comuni con almeno 300 risposte (Milano esclusa, rossa). Tutti i 188 nomi si agganciano ai dati.

