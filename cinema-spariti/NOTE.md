# NOTE - cinema scomparsi di Milano (fase 1)
Data: 30/10/2026. Cartella: milano-in-dati\cinema-spariti. Nessun grafico, nessuna pagina.

## Risultato in due righe
Abbiamo un elenco di 170 cinema milanesi chiusi (anni di apertura e chiusura, indirizzo) più 29 cinema aperti oggi (OpenStreetMap). Mancano i cinema che erano attivi nel passato e sono ancora aperti, le sale parrocchiali e il numero di sale dei cinema chiusi.

## Fonti
1. **Elenco spazioCinema (Anteo)**. Pagina: https://www.spaziocinema.info/cinema/notizie/scegli-il-nome-delle-nuove-sale-di-anteo-tra-le-insegne-di-storici-cinema-milanesi ; PDF alla stessa pagina, link "at_download/programma". Scaricato 30/10/2026. File: raw\storiche\spaziocinema\programma.pdf (251 KB), tabella_grezza.csv (170 righe: campi sala, periodo, indirizzo). Periodo coperto: 1896-2017. Licenza: copyright Anteo, nessuna licenza aperta: il PDF non va ripubblicato. Trappola: il testo estratto "a righe" mescola le colonne, si legge bene solo con l'estrazione per tabella (script 05).
2. **OpenStreetMap (Overpass)**, estrazione del 29/10/2026 23:28 UTC, area del comune di Milano. File: raw\osm\cinema_attuali_e_storici.json (15 KB, 37 elementi), raw\osm\teatri.json (26 KB), raw\osm\oggi_vicino.json e oggi_vicino_grezzo.json (negozi e locali entro 30 m dai cinema chiusi). Campi: amenity, disused:amenity, screen (numero schermi), start_date. Trappola: solo 2 cinema "disused" e nessun "was:": OSM non ha la storia. Licenza ODbL (ripubblicabile citando OSM). Il file del settore 7 (bici-auto-mezzi) ha solo strade, quindi non usato.
3. **Wikidata (SPARQL)**, 30/10/2026. File: raw\wikidata\a_cinema_inMilano_P131.json (76 KB, 59 cinema), b_cinema_box.json (stessi 59), c_teatri_box.json (136 KB, 90 teatri). Campi: inception P571, dissolved P576, coordinate P625, indirizzo P6375. Trappola: l'anno di chiusura c'è per 1 cinema, l'apertura per 6. Licenza CC0.
4. **Wikipedia italiana (API)**, 30/10/2026. File: raw\wikipedia\categorie.json, wikitext.json (413 KB, 37 voci della categoria "Teatri di Milano"). Trappola: le categorie sui cinema di Milano non esistono. Licenza CC BY-SA.
5. **Comune di Milano, dati aperti (CKAN)**, 30/10/2026. File in raw\comune: ds157 (ingressi e spettacoli per tipo, 1995-2010, CSV 2 KB), ds252 (295 locali di pubblico spettacolo, CSV 62 KB, nessun cinema), ds59 (pubblici esercizi fuori piano, CSV 845 KB, non rilevante), _metadati.json. Licenza CC-BY. Trappola in ds157: anni 2004-2005 con campi vuoti.
6. **Nominatim (OSM)** per le coordinate: raw\storiche\geocode_nominatim.json (163 indirizzi, 12 senza risultato).
7. **Archive.org**: le guide "Milano Scelta" 1905 e 1907 (raw\storiche\archive_org, circa 2 MB l'una) quasi non parlano di cinema. Google Books: quota esaurita.

## File puliti (cartella pulito)
- `cinema.csv` (203 righe): 170 dall'elenco, 29 cinema aperti solo da OSM, 4 solo da Wikidata. Campi: id, nome, altri_nomi, indirizzo, lat, lon, precisione_posizione, fonte_posizione, anno_apertura, anno_chiusura, apertura_incerta e chiusura_incerta (1 = data "circa"), periodi_attivita, periodo_testo_originale, n_sale (solo 15 cinema aperti con tag screen), stato_2026, wikidata, osm_id, cosa_c_ora, fonti.
- `elenco_spaziocinema_parsed.csv`, `conteggi_decenni_preliminari.csv`, `wikipedia_frasi_cinema.csv` (30 frasi), `fonti_valutate.md`.
- Posizione dei 170 cinema dell'elenco: 42 con coordinate Wikidata, 70 Nominatim con civico (da controllare), 46 solo via, 12 senza.
- `cosa_c_ora`: 93 candidati OSM (negozi o locali entro 30 m), da confermare a mano; mancano per gli altri.

## Conteggi preliminari (cinema dell'elenco attivi a gennaio dell'anno; file conteggi_decenni_preliminari.csv)
1910: 23; 1920: 52; 1930: 82; 1940: 82; 1950: 98; 1960: 118; 1970: 110; 1980: 101; 1990: 50; 2000: 35; 2010: 4. Sono solo sale poi chiuse: vanno aggiunte quelle ancora aperte. Oggi (OSM 2026): 29 cinema.
Chiusure per decennio (fine dell'ultimo periodo): 1930: 20; 1940: 7; 1950: 3; 1960: 11; 1970: 21; 1980: 50; 1990: 17; 2000: 31; 2010: 4.

## Cosa manca
- Cinema attivi nel passato e ancora aperti nel 2017; sale parrocchiali, arene, cinema a luci rosse non elencati; numero di sale storico.
- "Cosa c'è ora" confermato; coordinate esatte per 58 cinema.
- Verifica indipendente delle date (Wikidata deriva forse dalla stessa lista). Possibili aggiunte: CineMi (Roaro, fino al 1955), dati Anec, Google Books.


## Fase 2 (30/10/2026): la pagina
Pagina: docs\cinema-spariti\index.html (+ data\cinema.json, data\serie.json). Costruita da scripts\pagina_dati.py con scripts\pagina_template.html; Leaflet 1.9.4, tessere OSM in grigio, un colore (arancio), mappa con cursore per decennio (1890-2010 e "oggi") e tasto Avvia, grafico a aree delle sale attive per anno, istogramma di aperture e chiusure per decennio, elenco ricercabile, sezione "Fonti e limiti".

Cosa è stato deciso o trovato:
- **Licenza**: dall'elenco spazioCinema 2017 si pubblicano solo nome, altri nomi, indirizzo e anni; niente testo originale (campo periodo_testo_originale escluso), niente PDF, niente CSV scaricabile. Resta da chiedere ad Anteo il permesso. Rischio da tenere presente: pubblicare tutte le 170 righe potrebbe contare come estrazione sostanziale di una banca dati; per questo la richiesta ad Anteo resta aperta.
- **Posizioni**: Wikidata e OSM = esatte (43 chiusi); Nominatim = "posizione approssimata" (116, cerchio vuoto sulla mappa); 12 senza posizione, fuori mappa.
- **Cinema ancora aperti con anno di apertura** (da Wikidata, Wikipedia, OSM): Cinema Centrale via Torino 1907 (tag OSM start_date, non verificato), Odeon 1929, Ducale 1938 (Wikidata P1619), Ariosto 1948 (ex sala parrocchiale anni '30), Beltrade circa 1925 ("anni venti"), Plinius 1967 (da allora solo cinema, prima teatro), Anteo 1979, Anteo CityLife 2017. Per gli altri 20 aperti oggi l'anno non si trova: compaiono solo nel passo "oggi". Wikidata ha una sola data di apertura utile (Ducale); le altre vengono da Wikipedia (CC BY-SA).
- **Odeon**: OSM lo segnala attivo, ma è chiuso dal 31/07/2023 (riconversione, 5 schermi e galleria commerciale; lo dice anche la descrizione OSM). Spostato tra le sale chiuse (171 in tutto) e tolto dagli aperti (28). UCI Certosa ha chiuso il 5/5/2024 ma è stata rilevata da Cinelandia: tenuta tra gli aperti.
- **Esclusi** 4 luoghi solo Wikidata senza date: Cinema Prada (probabile doppione del Cinema Godard di Fondazione Prada), Pussycat, Teatro Trianon, Teatro Ciak.
- **Numeri**: massimo di sale attive nel 1960 = 119 poi chiuse + 4 aperte con anno noto = 123 (la stampa dice circa 160 negli anni Settanta; il nostro 1970 è 111+5). Chiusure per decennio: 1980: 50, 2000: 31, 1970: 21, 1930: 20. Riferimenti stampa sul grafico etichettati come stime: 110 nel 1950 (VareseNews 2019), circa 160 anni Settanta e 29 nel 2022 (Il Giorno).
- **Trappola grafica**: la curva delle sale poi chiuse scende per forza vicino al presente (si vedono solo le chiuse): la pagina lo dice sotto il grafico.
- Trappola tecnica: con python -I il terminale Windows stampa in cp1252; per stampare accenti usare sys.stdout.reconfigure(encoding="utf-8").


## Fase 3 (29/12/2026): correzioni, biglietti e prezzi (pagina pubblicata)
Programmi: scripts\12_prezzi_biglietti.py e scripts\13_sale_aperte.py (dati), bozze-grafici\fonti-dicembre\capitoli\scripts\fai8_cinema-spariti.py (pagina), foto8_cinema.py (schermate e controlli). Dati in docs\cinema-spariti\data: prezzi.json, biglietti.json, cinema.json e ohm_cinema_anni.json corretti; in serie.json è cambiato solo il conto delle sale aperte. L’ordine è pagina_dati.py, poi 13_sale_aperte.py una volta sola.

**Prezzi 1948-1978** (Milano, lire): ISTAT, Annuario statistico italiano, volumi 1949-50 e 1952-1979, letti a immagine; volume, pagina e tavola di ogni anno in pulito\prezzi_1948_1978.csv. Se due volumi danno lo stesso anno vale il più recente. Dal gennaio 1953 regole nuove: non si confronta con prima. Dal volume 1980 la tavola non c'è più.

**Biglietti 1936-1941**: ISTAT, Annuario 1938-1943 (pulito\biglietti_1936_2010.csv). **1995-2010**: Comune ds157; il 2005 è vuoto, il 1998 ripete il 1999. Per il 1998 vale ISTAT, Statistiche culturali 1998, tav. 6.11 (7.525.249); l'ISTAT conferma il 1999 (6.619.809). Abitanti: Comune ds1494, popolazione calcolata. Dal 1942 al 1994 nessun dato della sola Milano.

**28 e 29**: la mappa contava anche l'Ariberto (solo OpenHistoricalMap, 1969-oggi). Zero lo classifica tra i teatri e non è negli elenchi dei cinema: nel 2026 non si conta più.

**Sale aperte oggi: 30** (controllo del 29/12/2026). MM = https://www.mymovies.it/cinema/milano/ con orari del 29/12/2026; CS = https://www.comingsoon.it/cinema/milano/ (elenco, senza date).
| Sala | Prova | Esito |
|---|---|---|
| Ducale, UCI Bicocca, Gloria, Orfeo, Arcobaleno, Ariosto, Centrale, Colosseo, Eliseo, Anteo, Anteo CityLife, Il Cinemino, Noise, Palestrina, Mexico, Beltrade, Martinitt, Plinius | MM e CS | aperte |
| UCI Certosa | MM e CS come «Cinelandia Milano Certosa» | aperta, nome cambiato |
| Cineteca Milano Arlecchino | MM; https://www.cinetecamilano.it/ (film dal 29 al 31/12/2026) | aperta |
| Cinema Godard | CS; ciclo da ottobre 2026 a maggio 2027: https://www.mentelocale.it/milano/139227-human-brains-screen-talk-al-cinema-godard-incontri-e-proiezioni-su-neuroscienze-e-studi-sul-cervello-umano.htm | aperta |
| Notorious Merlata Bloom | MM e CS; 10 sale, 15/11/2023: https://www.cinefilos.it/cinema-news/2023/notorious-cinemas-apre-il-merlata-bloom-a-milano-596507 ; nel comune di Milano, Municipio 8 (Nominatim) | AGGIUNTA |
| Wanted Clan | MM (film alle 21 del 29/12/2026) e CS, via Tertulliano 68, Municipio 4. La data di apertura, 24/10/2024, è da confermare | AGGIUNTA |
| Cineteca Milano MIC | MM; cinetecamilano.it (film il 29 e il 31/12/2026); viale Fulvio Testi 121, Municipio 9. Anno di apertura non messo: le fonti oscillano tra 2011 e 2012 | AGGIUNTA |
| Casoretto | Il Giorno 26/5/2026: chiuso da circa trent'anni, https://www.ilgiorno.it/speciali/servizi/lex-cinema-e-il-progetto-4c6edcb3 ; Zero 2020: chiuso dal 1997 | TOLTA dalle aperte, non messa tra le 171 chiuse |
| Arena Umanitaria | non è tra le quattro arene AriAnteo 2026: https://www.mentelocale.it/milano/126890-arianteo-milano-2026-programma-location-e-biglietti-per-un-estate-di-cinema-all-aperto.htm | NON confermata, lasciata |
| Cineteca Milano Meet | non compare tra le sedi su cinetecamilano.it | NON confermata, lasciata |
| Auditorium Don Bosco | Movieplayer: nessun film in programma | NON confermata, lasciata |
| Cineteatro San Carlo | Zero lo elenca, nessun film trovato | NON confermata, lasciata |
| Cine teatro Delfino | CS lo elenca, trovati solo spettacoli teatrali | NON confermata, lasciata |
| Medicinema Niguarda | attività nel 2026 (sala dell'ospedale), nessun programma di fine anno | NON confermata, lasciata |
| Nuovo Armenia | nuovoarmenia.it: «Attualmente non ci sono eventi» | NON aggiunta |

Non sono in elenco ma ComingSoon le dà come cinema: Asteria (film il 29/12/2026 su MYmovies), Osoppo, Oscar, Orizzonte, Rosetum, Gregorianum, Wagner, Stella, Santa Maria del Rosario, San Fedele. Non aggiunte.
