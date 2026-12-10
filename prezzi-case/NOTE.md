# Prezzi delle case a Milano dal 2004: note sulla fase 1 (scaricamento e preparazione)

Data: 30 ottobre 2026. Cartella: `prezzi-case\`. Nessuna analisi dei prezzi fatta: mancano ancora le quotazioni OMI (servono lo SPID di Davide, vedi `COSA_SCARICARE.md`).
Come leggere: ogni numero dice da quale file e da quale campo viene. Tutti i programmi sono in `scripts\`, il comando per rifare tutto è in `STATO.md`.
Nessun servizio con SPID o con registrazione è stato usato. Pause di 2-5 secondi tra le richieste, User-Agent dichiarato, nessun errore "troppe richieste".

## In breve

1. **Le quotazioni OMI (prezzi di vendita e affitti per zona) si possono avere solo con SPID/CIE/credenziali Entratel/Fisconline.** Disponibili dal 1° semestre 2004 (pagina "Forniture dati OMI", aggiornata 5/10/2026), ultimo semestre pubblicato: 2026/1. Licenza CC BY 4.0. Tocca a Davide: `COSA_SCARICARE.md`.
2. **I perimetri delle zone per Milano li ho presi io, senza login**, dal servizio di mappa pubblico: 32 semestri, dal 2010/2 al 2026/1. Prima del 2010/2 non esistono.
3. **Le zone cambiano molto**: 55 zone fino al 2013/2, 41 dal 2014/1, 43 dal 2024/2. Solo 2 zone su 55 sono confrontabili uno-a-uno dal 2010 a oggi; dal 2014/1 in poi 29 zone su 43 sì. Niente viene unito in silenzio: `pulito\zone_non_1a1.csv`.
4. **Compravendite (NTN) di Milano**: serie trimestrale 2004-2026, aperta, solo per tutto il comune. Per zona OMI non esiste.
5. **Inflazione ISTAT** (FOI senza tabacchi) raccordata tra le basi: mensile dal 12/2003 al 9/2026, annuale 1996-2025.
6. **Fermate metro con data di apertura**: 134 fermate (M1-M5), `pulito\fermate_metro.csv`.
7. **Pipeline pronta** e provata su un campione FINTO e su 6 semestri veri (copie di terzi, solo come prova): legge i semestri, tiene solo Milano, calcola centro e ampiezza, reale, rapporto affitto/prezzo.

---

## 1. Quotazioni OMI (NON scaricate: serve lo SPID)

- Pagina: https://www.agenziaentrate.gov.it/portale/it/web/guest/schede/fabbricatiterreni/omi/forniture-dati-omi (letta il 30/10/2026, salvata in `raw\pagine_ae\forniture.html`).
- Dice: download gratuito delle quotazioni "a partire dal 1° semestre 2004"; perimetri (file KML) "dal 2° semestre 2010" per tutta l'Italia, una provincia o un comune; volumi di compravendita (NTN) per comune "dall'annualità 2011" (esclusi i comuni dei territori col sistema tavolare). Accesso: "utenti che accedono ai servizi telematici nell'area riservata". Licenza: CC BY 4.0, da citare «Agenzia delle Entrate – OMI».
- Come funziona (articolo Eutekne del 6/4/2018, da riverificare perché vecchio): ambito = Italia / area / regione / provincia / comune; risultato = un .zip con 2 CSV, `VALORI` e `ZONE`; ogni richiesta si scarica **una sola volta, entro 7 giorni**.
- Formato di un file vero (visto su copie di terzi, 2016-2018): separatore `;`, prima riga di titolo, intestazione `Area_territoriale;Regione;Prov;Comune_ISTAT;Comune_cat;Sez;Comune_amm;Comune_descrizione;Fascia;Zona;LinkZona;Cod_Tip;Descr_Tipologia;Stato;Stato_prev;Compr_min;Compr_max;Sup_NL_compr;Loc_min;Loc_max;Sup_NL_loc;`, numeri con la virgola. Milano = `Comune_cat` `F205`. Nome file: `QI_<numero richiesta>_1_<anno><semestre>_VALORI.csv` / `_ZONE.csv`.
- Per i semestri **prima del 2016** il "tracciato ante 2016" dell'Agenzia (https://github.com/ondata/quotazioni-immobiliari-agenzia-entrate/blob/master/doc/Tracciato_record_dati_ante2016.pdf, copia di terzi di un documento dell'Agenzia, salvato in `raw\ondata_mirror_schema\`) descrive campi separati da `|` con nomi diversi (`VALMIN`, `VALMAX`, `LOCMIN`, `LOCMAX`, `COD_TIP_PREV`...). **Non ho visto un file vero di quel periodo**: il lettore è scritto sul tracciato ma non provato su dati veri.
- Il manuale OMI 2025 (PDF) dice che il volume è proprietà dell'Agenzia e non si riproduce senza autorizzazione: vale per il testo del manuale, non per i dati (che sono CC BY 4.0).
- **Copia di terzi** (6 semestri 2016/1-2018/2, 12 MB): repository "ondata/quotazioni-immobiliari-agenzia-entrate" su GitHub, `rawData\2016-1.zip ... 2018-2.zip`, scaricati il 30/10/2026 in `raw\ondata_mirror_rawdata\`. Il progetto scrive che la licenza non è chiarita (ma i dati originali sono CC BY 4.0 per l'Agenzia). Non verificabile contro gli originali. Servono come prova del programma, non come fonte finale.

## 2. Perimetri delle zone OMI di Milano (scaricati, senza login)

- Fonte: servizio di mappa pubblico dell'Agenzia, `https://www1.agenziaentrate.gov.it/servizi/geopoi_omi/zoneomi.php?richiesta=6&codcom=F205&semestre=<AAAAS>` (è la stessa chiamata che usa la mappa; l'ho trovata leggendo `js\cittadino.js` della pagina, salvato in `raw\geopoi_probe\`). Scaricato il 30/10/2026.
- File: `raw\geopoi\F205_<AAAAS>.json`, 32 file, circa 35 MB. Da `20102` (2010 2° sem.) a `20261` (2026 1° sem.). Per `20101` e prima la risposta è vuota (coerente con "dal 2° semestre 2010").
- Il menu della mappa elenca solo 2016/1-2026/1 (campo `SEMESTRE` di `zoneomi.php?richiesta=5`), ma il servizio risponde anche per i semestri 2010/2-2015/2: li ho usati. Non è una funzione dichiarata: andrà citato come "servizio di mappa GEOPOI".
- Licenza: banche dati OMI CC BY 4.0 (stessa pagina "Forniture"). Ripubblicabile citando la fonte.
- **Il download ufficiale in KML/GML (`perimetri.php?...&formato=kml`) non funziona oggi**: 4 prove su Milano (2016/1, 2025/2, formato kml e gml) hanno dato errore 500 con il testo "Impossibile creare l'archivio ZIP". Ho usato i dati JSON della mappa. Se Davide vuole i KML ufficiali: stessa pagina "Forniture dati OMI", sezione "Perimetri di Zona" (SPID).
- **Trappola dei dati:** ogni zona arriva come un solo `Polygon` con più anelli, dove gli anelli sono spesso pezzi staccati, non buchi. Letto come GeoJSON normale, l'area totale di Milano scende a circa 100 km² (e per qualche semestre a 52 km²) invece di 181,8 km². Il programma `05_zone_corrispondenza.py` usa la regola pari/dispari sugli anelli: l'area torna a 181,3-181,8 km² in tutti i 32 semestri (campo `area_totale_km2` in `pulito\zone_periodi.csv`).
- Controllo con file veri: per il 2018/2 i 41 codici zona dei perimetri coincidono esattamente con i 41 codici del file `ZONE` ufficiale (copia di terzi). Le zone con valori sono 40: la zona rurale `R2` non ha quotazioni.

## 3. Corrispondenza tra zonizzazioni (`pulito\zone_*.csv`)

Fatta per sovrapposizione di aree (UTM 32N), con `scripts\05_zone_corrispondenza.py`. Soglie: una zona è "uguale" se si sovrappone per almeno il 90% a una sola zona dell'altro periodo, in entrambe le direzioni.

| Periodo | Semestri | Zone | Nota (da `zone_periodi.csv`) |
|---|---|---|---|
| P1 | 2010/2 - 2013/2 (7) | 55 | zonizzazione "vecchia" |
| P2 | 2014/1 (1) | 41 | prima zonizzazione con 41 zone (codici come `B15`, `R2`) |
| P3 | 2014/2 - 2019/2 (11) | 41 | perimetri quasi uguali a P2, ma 21 codici zona rinumerati |
| P4 | 2020/1 (1) | 41 | ritocco: una zona (`B21`) con sovrapposizione 0,86 |
| P5 | 2020/2 - 2021/2 (3) | 41 | ritocco: sovrapposizione minima 0,86 |
| P6 | 2022/1 - 2024/1 (5) | 41 | ritocchi, minima 0,93 |
| P7 | 2024/2 - 2026/1 (4) | 43 | revisione 2024: sparite `D15`, `D30`; nuove `D37`-`D40` |

- Da P1 a P2 (revisione del 2014): su 55 zone vecchie, solo 2 sono uno-a-uno (`zone_non_1a1.csv`: 29 "complessa", 21 "accorpata", 1 "divisa", 4 "perimetro cambiato" fra zona vecchia e nuova). **Non si può fare una serie per zona che attraversi il 2013/2-2014/1**: per quel salto serve un altro metodo (per esempio prezzi riportati su una griglia fissa con pesi d'area, da dichiarare come stima).
- Dal 2014/1 al 2026/1: 29 delle 43 zone di oggi hanno una serie uno-a-uno continua (30 se si accettano i ritocchi, colonna `id_serie_larga`).
- Il codice zona da solo **non identifica** la zona: `D38` può essere un'area diversa in due periodi. Usare `id_serie`, non il codice.
- Semestri 2004/1-2010/1: nessun perimetro. Il programma `07_prezzi.py` lascia `id_serie` vuoto; se i codici zona del file ZONE coincidono con quelli del 2010/2 si può assumere lo stesso disegno (da verificare e dichiarare).
- Il file ZONE ufficiale ha anche `LinkZona` (es. `MI00003228`): potrebbe essere un identificativo stabile. Da verificare quando arrivano i file di Davide (se resta uguale quando cambia il codice zona, è una conferma ufficiale delle corrispondenze).

## 4. Compravendite (NTN), Comune di Milano

- Serie nuova 2011-2024 (definitiva): `raw\omi_ntn\RESIDENZIALE_DEFINITIVO_2011_2024.zip` (146 kB), file `RES.csv`; provvisoria 2025-2026: `raw\omi_ntn\RESIDENZIALE_2025_2026_PROVV.zip` (49 kB). Anche non residenziale (`NON_RESIDENZIALE_*.zip`, 255 kB e 63 kB), non elaborato. Pagina: https://www.agenziaentrate.gov.it/portale/schede/fabbricatiterreni/omi/banche-dati/volumi-di-compravendita (letta il 30/10/2026). Link diretti, nessun login.
- Serie vecchia 2004-2016: `raw\omi_ntn_archivio\Residenziale_<anno>.xls` (13 file + `Residenziale_2000-2003.xls`, 2 MB), dalla pagina "Archivio volumi di compravendita". Foglio 1 = trimestrale.
- Livello: provincia e capoluogo (campo `Cap` = `cap`, riga `Prov` = `MI`). Il capoluogo di Milano è il Comune di Milano. **Non c'è dato per zona OMI né per quartiere.**
- Elaborato in `pulito\ntn_milano_trimestrale.csv` (114 righe), campi `anno`, `trimestre`, `serie`, `ntn_capoluogo`, `ntn_provincia`. Le serie NON sono fuse: dove si sovrappongono (2011-2016) `pulito\ntn_milano_confronto_2011_2016.csv` mostra le differenze: media -0,25%, da -1,27% a +0,87% (24 trimestri). Per il 2011-2016 conviene la serie nuova.
- Totali annui capoluogo (campo `ntn_capoluogo`, somma dei trimestri): 2004: 24.966; 2008: 18.977; 2012: 14.575 (minimo, serie nuova); 2019: 26.232; 2020: 21.650; 2022: 28.617; 2024: 24.003; 2025 (provvisorio): 25.173. Il 2026 ha solo 2 trimestri (12.388).
- Licenza: la pagina non la scrive per questi file; la pagina "Forniture dati OMI" dice che le banche dati OMI sono CC BY 4.0. Da citare «Agenzia delle Entrate – OMI».

## 5. Inflazione ISTAT (FOI senza tabacchi)

- Fonte: ISTAT, servizio SDMX `https://esploradati.istat.it/SDMXWS/rest/data/IT1,<flusso>,1.0/<chiave>`, scaricato il 30/10/2026 in `raw\istat\`:
  - `169_748_DF_DCSP_FOI1B2025_1.m.csv` (906 kB): mensile, 4 basi concatenate, 2003-12 -> 2026-09; `169_748_DF_DCSP_FOI1B2025_2.m.csv` (874 kB): la stessa serie in versione "tutte le basi 1996-2025" (non usato); `169_745_DF_DCSP_FOI1B2015_1.m.csv` (444 kB): base 2015 fino al 2025 (non usato, serve da controllo);
  - `169_750_DF_DCSP_FOI2B2025_1.csv` (62 kB): medie annue 1996-2025.
- Voce usata: `ECOICOP_2` = `00ST` (tutti i prodotti senza tabacchi), `MEASURE` = 4 (indice). Basi: 1995, 2010, 2015, 2025 (mensile: campo `DATA_TYPE` 4, 11, 55, 101; annuale: 5, 12, 56).
- Raccordo (`scripts\03_istat_foi.py`): il coefficiente tra una base e la precedente è la media dell'anno-base nella serie precedente diviso 100, come fa ISTAT; poi tutto è portato a 2025 = 100. Risultato in `pulito\foi_mensile.csv` e `pulito\foi_annuale.csv` (indice originale e raccordato).
- Controllo: le variazioni a 12 mesi ricalcolate coincidono con quelle pubblicate da ISTAT (campo `MEASURE` 7): 12/2010 1,92% (ISTAT 1,9), 1/2026 0,81% (0,8), 9/2026 4,04% (4,0); annuale 2025 su 2024 +1,4%. Media 2025 dei mesi = 100,00.
- Licenza: CC BY 4.0 (https://www.istat.it/note-legali/, letta il 30/10/2026). Ripubblicabile citando ISTAT.
- Trappola: il server ISTAT con chiave "tutto" non risponde entro 90 secondi per i flussi mensili; con chiave `M.IT.....` e `startPeriod=2003-12` ha risposto in circa 2 minuti.

## 6. Fermate della metro con data di apertura

- Fermate, nomi e coordinate: GTFS del Comune (AMAT) già scaricato dalla filiera 7, letto in sola lettura (`..\bici-auto-mezzi\raw\gtfs\ext_comune_new`, versione 425 del 26/10/2026); estratto l'ordine delle fermate in `raw\gtfs_metro_estratto\metro_stop_ordine.csv`.
- Date di apertura: tabelle "Apertura" e "Le date delle aperture" delle voci it.wikipedia Linea M1-M5 (lette via API, `raw\wikipedia_metro\`), controllate con en.wikipedia (Line 4 e 5) e articoli di stampa. Le date sono fatti, ma la fonte è Wikipedia (CC BY-SA): il testo non va copiato, i fatti sì.
- Risultato: `pulito\fermate_metro.csv`, 134 fermate (M1 38, M2 35, M3 21, M4 21, M5 19), campi `linea`, `fermata`, `lat`, `lon`, `data_apertura`, `tratta`, `fonte`. Tutte le fermate del GTFS hanno una data; nessuna senza. Alcune fermate sono fuori dal Comune di Milano (es. Rho, Pero, Sesto, Cologno, Gessate, Assago): da filtrare nel passo spaziale. Nello stesso nome la stazione di interscambio compare una volta per linea.
- **Date M4** (campo `data_apertura`): 26/11/2022 Linate Aeroporto, Repetti, Stazione Forlanini, Argonne, Susa, Dateo; 4/7/2023 Tricolore, San Babila; 12/10/2024 le altre 13 (Sforza-Policlinico ... San Cristoforo). Confermate da it.wikipedia, en.wikipedia, VareseNews/Il Giorno.
- **Date M5**: 10/2/2013 Bignami-Zara (7 fermate); 1/3/2014 Isola e Garibaldi FS; 29/4/2015 Domodossola, Lotto, Segesta, San Siro Ippodromo, San Siro Stadio; poi Portello 6/6/2015, Cenisio 20/6/2015, Gerusalemme 26/9/2015, Monumentale 11/10/2015, Tre Torri 14/11/2015.
- **Aperture dopo il 2004 sulle linee vecchie**: M1 Rho Fieramilano 14/9/2005 (provvisoria dal 30/3/2005) e Pero 19/12/2005; M2 Abbiategrasso 17/4/2005 (**dubbio**: la voce it.wikipedia scrive 17 aprile nel testo e 17 marzo nell'elenco; scelto aprile perché è una domenica) e Assago Milanofiori Nord e Forum 20/2/2011; M3 Dergano, Affori Centro, Affori FN, Comasina 26/3/2011.
- Non verificate con fonti ufficiali del Comune/ATM/MM: le pagine ufficiali non sono state lette (nessuna è servita per decidere). Per le date a giorno preciso delle aperture pre-2004 non ho fatto controlli incrociati: non servono per l'analisi dal 2004.

## 7. Riuso di materiale di altri filoni (solo riferimenti, niente copie)

`pulito\riferimenti_riuso.csv` elenca i percorsi assoluti: parchi, servizi e punteggi "15 minuti" (filone 9), redditi per CAP (filone 9: attenzione, sono per CAP e non per quartiere), confine del Comune e NIL vigenti (filone 9), varchi e ingressi di Area C (filone 6), GTFS (filone 7).

## 8. Pipeline pronta (codice)

- Programmi in `scripts\` (Python 3.12, `python -I`): `01_metro_da_gtfs.py`, `02_fermate_metro.py`, `03_istat_foi.py`, `04_ntn_milano.py`, `05_zone_corrispondenza.py`, `06_leggi_omi.py`, `07_prezzi.py`, `esegui_pipeline.py`. Prova: `scripts\test\make_fake.py` crea un campione finto in `test_finto\`.
- Cosa calcola `07_prezzi.py`: per ogni semestre/zona/tipologia/stato, **centro = (min+max)/2**, **ampiezza = max-min** e ampiezza relativa; versione **reale in euro 2025** (media FOI del semestre); **resa lorda annua = affitto centro × 12 / prezzo centro** e anni di affitto per pagare il prezzo; riga di stato prevalente (`Stato_prev` = P); mediana NON pesata fra le zone (non è il prezzo medio della città: non esistono pesi per zona).
- Un valore 0 o vuoto vuol dire "dato assente", non zero: diventa vuoto e la riga è segnalata (`flag_compr`, `flag_loc`).
- Prove fatte: (a) campione finto di 4 semestri (3 nel formato `;`, 1 nel formato `|` inventato, uno dentro uno zip in cp1252, con righe di un altro comune da scartare e una zona divisa in due) → tutto letto, zona divisa segnalata in `zone_non_1a1.csv`; (b) 6 semestri veri 2016/1-2018/2 (copie di terzi): 2.811 righe di Milano, nessun duplicato, nessun minimo > massimo, 40 zone con valori per semestre; esempio zona `B12`, abitazioni civili, stato prevalente: 8.100 euro/m² nel 2016/1 e 8.150 nel 2018/2 (centro di min e max; campo `Compr_min`, `Compr_max`), che in euro 2025 sono 9.866 e 9.660.
- Controlli scritti in chiaro in `pulito\omi_controlli.txt` dopo ogni lettura: buchi di semestri, righe doppie, minimo > massimo, zeri, cambi dei codici zona.

## Trappole dei dati (riassunto)

1. Perimetri GEOPOI: anelli multipli letti come buchi → area errata (vedi sezione 2).
2. Il download KML ufficiale ha dato errore 500 il 30/10/2026.
3. Codici zona rinumerati nel 2014 (2014/1 → 2014/2 senza cambio di disegno) e di nuovo nel 2024: il codice non basta.
4. Ritocchi di perimetro tra semestri (fino al 14% di area in una zona, 2020/1).
5. Revisione decennale 2014: 55 → 41 zone, quasi nessuna zona confrontabile prima/dopo.
6. Le quotazioni sono intervalli indicativi stimati dall'Agenzia, non prezzi di vendita (lo dice la pagina "Forniture dati OMI").
7. Affitti a 0 = mancanti (il progetto "ondata" stima circa il 10% di righe con affitto 0 nelle copie 2016-2018; nelle 2.811 righe di Milano che ho letto non ce n'è).
8. NTN: due serie con piccole differenze nel 2011-2016; 2025-2026 provvisorio; 2026 con soli 2 trimestri.
9. Download delle quotazioni: una volta sola, entro 7 giorni.
10. M2 Abbiategrasso: due date diverse nella stessa voce Wikipedia.


---

# Fase 2 (30/10/2026): quotazioni OMI prese dal servizio PUBBLICO, senza SPID

## In breve
1. **Le quotazioni OMI di Milano si possono avere senza SPID** dalla pagina pubblica "Banca dati delle quotazioni immobiliari - Risultato" del servizio di mappa GEOPOI (quella che si apre cliccando una zona e scegliendo la destinazione d'uso). Nessun login, nessun captcha, nessun controllo anti-robot visto. Scaricate il 30/10/2026 tra le 9:00 e le 16:20, una richiesta alla volta, pausa 2,5 s (circa 2,9 s per richiesta), nessun errore, nessun "troppe richieste".
2. **Coperti 41 semestri, dal 2006/1 al 2026/1** (non 45): per 2004/1, 2004/2, 2005/1, 2005/2 la pagina risponde "Non sono presenti risultati" per tutte le 55 zone e per le quattro destinazioni. Il servizio pubblico non ha quotazioni prima del 2006/1; la pagina "Forniture dati OMI" dice "dal 1° semestre 2004" per i file SPID. I 4 semestri mancanti si possono avere solo con SPID (o non esistere).
3. **Zone:** 55 fino al 2013/2 (anche per il 2006/1-2010/1: stessi codici, stessi LinkZona e stessi nomi, verificati; prima del 2010/2 i perimetri non esistono), 40 con valori dal 2014/1 al 2024/1 (la 41ª, R2, rurale, non ha quotazioni), 42 con valori dal 2024/2.
4. **24.556 righe** di quotazioni in 41 semestri, quattro destinazioni (residenziale, commerciale, terziaria, produttiva), 12 tipologie (abitazioni civili/economiche/signorili, ville, box, negozi, magazzini, uffici, uffici strutturati, capannoni tipici/industriali, laboratori). Nessuna riga doppia, nessun minimo > massimo, nessun valore 0 o vuoto (`pulito\omi_controlli.txt`).
5. **Controllo a mano su 5 valori casuali** (seme 30102026), aprendo la stessa pagina nel browser e leggendola (sola lettura, 30/10/2026): tutti uguali alle nostre tabelle (vendita min/max e affitto min/max): 2006/2 zona D14 magazzini normale 500-650 e 3-3,8; 2009/1 E01 ville e villini normale 1.600-2.050 e 5-6,5; 2011/1 D19 ville e villini normale 1.700-2.100 e 5,5-6,5; 2015/1 D33 abitazioni di tipo economico normale 1.750-2.100 e 5-6; 2015/2 C15 abitazioni civili normale 2.450-3.100 e 7-8,5. Il controllo conferma che la conversione non altera i numeri della pagina; non conferma che la pagina sia identica ai file SPID (non ne abbiamo).

## Come funziona il servizio (per rifarlo)
- `https://www1.agenziaentrate.gov.it/servizi/geopoi_omi/stampaomi.php?F205/<LINK_ZONA>/<AAAAS>/<R|C|T|P>/<zona>/9.19/45.46`: pagina HTML con intestazione (fascia, nome zona, tipologia prevalente) e tabella (tipologia, stato conservativo, compravendita min/max €/m², superficie L/N, locazione min/max €/m² al mese, superficie L/N). L'interrogazione è per **LinkZona + semestre**: il codice zona nell'URL è decorativo. Lo stato conservativo in MAIUSCOLO è quello prevalente (legenda della pagina). Un asterisco = valore rettificato (non incontrato).
- `https://www1.agenziaentrate.gov.it/servizi/geopoi_omi/zoneomi.php?richiesta=8&codcom=F205&semestre=<S>&zo=<codice>` (JSON): codice zona → LinkZona, solo se la zona esiste in quel semestre. Altre chiamate della mappa: `richiesta=3` (zone attuali, con LinkZona e nome), `richiesta=5` (semestri), `richiesta=6` (perimetri JSON, già usata), `richiesta=7` (KML, risponde per i semestri dal 2010/2).
- robots.txt di www1.agenziaentrate.gov.it: risposta "pagina non esiste" (nessuna regola). Il sito www.agenziaentrate.gov.it dà "Access Denied" a curl: non toccato, nessun aggiramento. Sul servizio non c'è una pagina di termini d'uso; i dati sono CC BY 4.0 (pagina Forniture dati OMI), da citare «Agenzia delle Entrate – OMI».
- Programmi (`scripts\`): `08a_omi_pubblico_zone.py` (mappa codice→LinkZona, 956 richieste), `08b_omi_pubblico_scarica.py` (7.992 pagine, riprendibile), `08c_omi_pubblico_csv.py` (CSV nel formato SPID in `raw\omi_pubblico\`, con `README.md`), `09_crescita_e_m4.py` (crescite e confronto M4). `esegui_pipeline.py` accetta ora una seconda cartella (le quotazioni). Cache delle risposte originali: `raw\omi_pubblico_cache\` (113 MB, 7.992 pagine HTML + 956 JSON + `jobs.json`, `zone_link_map.json`, log).

## Cosa dicono i dati (abitazioni civili, stato prevalente, centro min-max, euro 2025 con FOI)
- Mediana NON pesata fra le zone: 3.363 euro/m² nel 2006/1, 3.032 nel 2013/2 (-10%), 3.274 nel 2014/2, 3.206 nel 2021/2, 3.929 nel 2026/1 (+22% dal 2021/2). Fonte: `pulito\prezzi_zona_semestre_prevalente.csv`, campo `compr_centro_reale_2025`.
- Rapporto affitto/prezzo (resa lorda) mediano: 3,9% nel 2006/1, 3,8% nel 2013/2, 3,8% nel 2021/2, 4,0% nel 2026/1 (campo `resa_lorda_annua`): stabile.
- Crescita reale 2014/2-2026/1 per le 31 zone confrontabili uno-a-uno (`pulito\crescita_zone_2014_2026.csv`): mediana +27%; da -1% (B12, Duomo) a +54% (C19, Tabacchi-Sarfatti).
- Uffici e capannoni (nuovi con questa fase): uffici -12% reale 2006→2026 (2.943 → 2.603 euro/m²), uffici strutturati -15%, capannoni industriali -38% (1.261 → 786). Attenzione: il numero di zone con quel tipo cambia (capannoni industriali 43 → 24 zone), quindi la mediana cambia anche per composizione.
- Confronto M4: vedi `out\sorpresa.md`. Piccoli numeri, zone grandi: confronto, non prova.

## Trappole dei dati (nuove)
1. Il servizio pubblico non ha 2004-2005 (vuoto). Tutto il resto dei semestri è completo.
2. **LinkZona non è un'identità geometrica stabile**: 85 LinkZona distinti nelle abitazioni civili, solo 13 presenti in tutti i 41 semestri; 20 `id_serie` su 110 hanno più di un LinkZona e 39 LinkZona su 85 stanno in più di una `id_serie` (`pulito\link_vs_geometria.txt`). Quindi **non conferma** né smentisce le corrispondenze di `zone_non_1a1.csv`: restano valide quelle per area.
3. Salto 2014/1 → 2014/2: la mediana nominale passa da 2.463 a 2.700 (+10%) mentre il codice zona cambia per 21 zone: coincide con la revisione delle zone, non è un rialzo di mercato da leggere come tale.
4. Il codice zona della pagina (`Codice zona`) è copiato dall'indirizzo richiesto: i nostri codici vengono dalle chiamate `richiesta=8` e dai perimetri GEOPOI.
5. Gli intervalli OMI sono stime dell'Agenzia, non prezzi di vendita (come in fase 1).
6. Il `Cod_Tip` e le colonne territoriali nei CSV ricostruiti sono ricavati (vedi `raw\omi_pubblico\README.md`); `Microzona` = 0.

---

# Capitolo "Contratti registrati" (30 novembre 2026, bozza in anteprima)

Programma: `scripts\12_locazioni_registrate.py` (uso: `python -I -X utf8 12_locazioni_registrate.py <cartella milano-in-dati>`). Scrive file NUOVI in `docs\prezzi-case\data\`: `locazioni_registrate.csv` (153 righe: anno dei dati, segmento, città, numeri, pagina) e `locazioni_pagina.json` (numeri della pagina). I file già online non sono toccati.

## Fonte e licenza
- Agenzia delle Entrate, OMI, Rapporto immobiliare residenziale, capitolo "Le locazioni", tabelle "Dati nelle principali città" (nuovi contratti registrati nell'anno, case intere). PDF in `raw\omi_rapporti\` (non nel repo): 2022, 2023, 2024 dal sito dell'Agenzia (200 OK, User-Agent `milano-in-dati/1.0`); 2025 copia su informazionefiscale.it; 2026 copia su inumeridibolognametropolitana.it (stessa del file in `_esplorazione`). Rapporti 2019-2021 (dati 2018-2020): non trovati a indirizzo noto dell'Agenzia (404 su 4 prove), non cercati oltre: la serie parte dai dati 2021.
- Licenza: il Rapporto NON scrive CC BY 4.0. Pagina 2 di ogni edizione: informazioni di proprietà dell'Agenzia, "non è consentito vendere, affittare, trasferire, cedere i dati"; "possono essere utilizzate, anche ai fini della loro elaborazione, purché, nel caso di pubblicazione, venga citata la relativa fonte". CC BY 4.0 vale per le banche dati OMI (quotazioni). Nella pagina: "uso consentito citando la fonte".

## Pagine (PDF / stampata sul foglio) dei valori 2025 (Rapporto 2026)
| Tabella | Segmento | PDF | Stampata | Milano: abitazioni, €/m² anno |
|---|---|---|---|---|
| 54 | ORD_L libero lungo | 79 | 77 | 29.173 - 206,0 (IML 7,4%, sup. media 68,6) |
| 57 | ORD_T libero transitorio | 82 | 80 | 23.592 - 166,9 |
| 60 | AGE_L concordato lungo | 84 | 82 | 8.793 - 182,9 |
| 63 | AGE_T concordato transitorio | 86 | 84 | 2.720 - 182,9 |
Altre città nella Tabella 54: Roma 162,2; Napoli 91,8; Torino 113,3; Palermo 68,5; Genova 87,1; Bologna 156,3; Firenze 167,0; totale 8 città 155,2. Il 206 e il confronto "Firenze, Roma, Bologna 156-167" dell'esplorazione sono confermati.
Serie ORD_L Milano (dati - €/m² anno - contratti; edizione, tabella, pagina PDF): 2021: 165,0 - 39.297 (2022, T59, p.76); 2022: 181,1 - 35.029 (2023, T51, p.75); 2023: 194,2 - 31.986 (2024, T56, p.77); 2024: 208,9 - 29.671 (2025, T56, p.81); 2025: 206,0 - 29.173 (2026, T54, p.79). Pagine di ogni riga: colonne `pagina_pdf` e `pagina_stampata` del CSV.

## Controlli
Ogni riga letta dal PDF con le coordinate delle celle (PyMuPDF `find_tables`). Per ognuna delle 153 righe: canone complessivo / superficie complessiva = canone al m² (scarto 0,6% + arrotondamento 0,1 milioni) e superficie complessiva / abitazioni = superficie media. Tutti passati. Letti a occhio sull'immagine: tutte le tabelle del 2026 e due delle altre (2021 e 2024). Milano tutti i tipi 2025: 64.278 contratti, 187,9 €/m² anno (media pesata sui m²).
Mensile: 206/12 = 17,17 €/m² al mese; 50 m² = 859 €; casa media (68,6 m²) = 1.178 €/mese (412,5 milioni / 29.173 / 12).

## Confronto delle tre misure (anno 2024, stesso anno per tutte)
Stima OMI 13,74 €/m² al mese (media civici di Milano, `docs\permettersi\data\dati.json`, anno 2024) = 687 € per 50 m²; contratti ORD_L 2024: 208,9/12 = 17,41 = 871 € (+27%); annunci 22,4 (Immobiliare.it Insights, fine 2024) e 23,0 (Idealista, 3° trim. 2024) = 1.120 e 1.150 € (+63%, +67%). Gli annunci sono cifre già citate nella pagina Permettersi: i due siti rifiutano i programmi (Idealista 403), NON verificate da noi, niente scraping. Stima OMI 2021-2024: 10,15 - 10,99 - 12,45 - 13,74 (+35%); contratti 2021-2024 +27%.

## ISTAT
Flusso DF_DCSS_HUDW_1_COM, comune 015146 (Milano), anno 2021, `NPHH_AV`: famiglie 713.971; in affitto 231.364 (32,4%); proprietà 448.605; altro titolo 34.001. Somma torna. CC BY 4.0. Valore verificato.

## Limiti
- Il metodo dell'Agenzia cambia: dal Rapporto 2025 (dati 2024) contati anche i contratti sotto l'anno; nel 2026 i canoni anomali non sono esclusi ma sostituiti con il valore di mezzo e i segmenti rinominati (AGE_C -> AGE_L, AGE_S -> AGE_T; nuovo ORD_T). Effetti visibili a Milano: ORD_T 201,8 (dati 2024) -> 166,9 (dati 2025); concordato 160,9 (4.471) -> 182,9 (8.793). Non uniti in serie: la pagina mostra solo ORD_L 2021-2025, "indicativa".
- Il canone al m² di un tipo di contratto dipende dalle case affittate: un tipo può risultare più caro di un altro anche contro le regole (nota 28 del Rapporto).
- Stima OMI = case "normali" di zona, superficie lorda; contratti = tutte le case, superficie dal catasto; non è lo stesso conto. Canone registrato può non essere quello pagato.
- I 2025 non sono confrontabili con la stima OMI 2025 della pagina (il file Permettersi arriva al 2024).


---

# Capitoli "Quante case si vendono, e i mutui" e "Il canone concordato" (1 dicembre 2026, bozza in anteprima)

Dati scaricati e verificati nella raccolta del 1/12 (`_idee\raccolta_2026-12-01\casa.md`, idee 11 e 12). Programmi nuovi: `scripts\13_compravendite_mutui.py` e `scripts\14_canone_concordato.py` (uso: `python -I -X utf8 <programma> <cartella milano-in-dati>`). Scrivono file NUOVI in `docs\prezzi-case\data\`; i file già online non sono toccati. Pagina: `bozze-grafici\prezzi-case-v2\index.html`, anteprima con `bozze-grafici\anteprima.py prezzi-case`.

## Compravendite, mutui e tassi (programma 13)
- Fonti: Agenzia delle Entrate, OMI, Volumi di compravendita (NTN = compravendite normalizzate per quota di proprietà): `def\RES.csv` (2011-2024 definitivo), `prov\RES.csv` (2025 e 1°-2° trim. 2026 provvisorio), `NTN_abitazioni_PF_*` (acquisti di persone fisiche) e `NTN_IP_abitazioni_PF_*` (di cui con ipoteca, cioè con mutuo) nella cartella `_esplorazione\dati_nuovi\omi_compravendite_completo\`; 2004-2010 dal file già nella pagina (`compravendite_milano.csv`, serie d'archivio, solo Milano città). BCE Data Portal: Euribor 3 mesi (`bce_euribor\euribor3m.csv`) e tasso sui nuovi mutui casa in Italia, famiglie, dataset MIR (`bdi_tassi_mutui\mir_it_a2c_tutto.csv`, dati della Banca d'Italia; tasso annuo, non TAEG). Licenza: la pagina OMI dei volumi non scrive una licenza (si usa come le altre banche dati OMI, CC BY 4.0); BCE: uso libero citando la fonte, modifiche dichiarate (medie nostre). Il sito dell'Agenzia rifiuta i programmi sul robots.txt: i file sono stati scaricati dai link diretti offerti al pubblico.
- Metodo: tassi = media dei 3 mesi del trimestre; quota con mutuo = NTN con ipoteca / NTN persone fisiche (anno: somma / somma). Controllo automatico: la serie nuova coincide (differenze < 0,02) con quella già nella pagina per tutti i trimestri dal 2011.
- Accostamento vendite-tasso: variazione annua del logaritmo delle vendite di Milano contro variazione annua del tasso (punti), tasso spostato indietro di 0-8 trimestri; 2012-2026 senza 2020-2021 (e con); 2011 escluso (due serie diverse); Pearson, Spearman, bootstrap a blocchi di 4 trimestri (seme 12345, 3000 ripetizioni). Tutti i ritardi sono in `compravendite_pagina.json` (campo `accostamento.tutti`).
- Numeri rifatti dai file (tutti coincidono con il rapporto di raccolta): vendite Milano città 14.575 (2012, minimo), 28.617 (2022, massimo), 24.848 (2023, -13,2%), 24.003 (2024), 25.173 (2025), 1° semestre 2026 12.388 contro 11.996 (+3,3%, provvisorio); resto provincia 42.128 nel 2024 = 1,8 volte la città (da 1,4 a 1,8 negli anni 2011-2025); provincia intera 39.685 / 74.696 / 66.131 (2012 / 2022 / 2024); Euribor 3 mesi medio -0,55% (2021), 0,34% (2022), 3,43% (2023); tasso nuovi mutui 1,39% (2021), 2,14% (2022), 4,16% (2023); quota con mutuo a Milano 44,9% (2023), 47,6% (2024), 53,3% (2025), 54,1% (1° sem. 2026), resto provincia 52,7 / 55,1 / 60,4 / 60,6%. Accostamento, tasso mutui con ritardo 2 trimestri, senza 2020-21: n = 48, Pearson -0,69, Spearman -0,76, IC95% Pearson da -0,88 a -0,57; Euribor 3 mesi: Spearman -0,23 senza ritardo, -0,48 a 3 trimestri.
- Limiti: normalizzati, non atti; 2025-2026 provvisori; due serie (archivio 2004-2010, nuova dal 2011); tre livelli diversi (Euribor europeo, tasso italiano, vendite di Milano); ritardo scelto guardando i dati (gonfiato); pochi episodi (2012, 2020, 2022); variazioni annue sovrapposte (i trimestri non sono indipendenti).

## Canone concordato (programma 14)
- Fonte: Comune di Milano, Accordo locale 2023 (titolo del testo: «Accordo locale per la città metropolitana di Milano»), sottoscritto il 27/7/2023 e integrato il 20/9/2023 (`_esplorazione\dati_nuovi\comune_canone_concordato_2023\`). Allegato 2 (valori minimi e massimi per 5 zone e 3 fasce, euro al m² all'anno; stanza al mese per le zone 2-5, art. 7.2): `allegato2_canoni_zona.csv`, trascritto e ricontrollato a mano dall'immagine di Davide; il programma controlla che le fasce siano contigue e che minimo e massimo per zona coincidano con il riepilogo del Comune (100-310, 70-180, 60-170, 55-160, 50-130). Allegato 1 (mappa): solo immagine `allegati_1_2_immagine_da_davide.webp` (640 x 814 punti); il PDF scansionato dell'accordo non contiene la mappa. Licenza: documento pubblico, uso con citazione.
- Assegnazione dei 88 quartieri (NIL) e delle 42 zone OMI alle 5 zone: A VISTA da un'immagine non georeferenziata. Metodo: pixel saturi classificati per tonalità (giallo, magenta, viola, azzurro, verde), tolti strade e testi tenendo la macchia più grande; l'immagine è posizionata sulla carta (proiezione Web Mercator) facendo combaciare la macchia con l'unione dei 88 quartieri, con ricerca di scala e spostamento: sovrapposizione 0,968 e rapporto tra le scale x/y 1,001 (controllo indipendente: deve essere 1); per ogni poligono (le zone OMI con la regola pari/dispari degli anelli, vedi fase 1) la zona è quella più frequente tra i pixel. Quota di pixel scritta in `canone_concordato_nil.csv` e `canone_concordato_omi.csv`; «a cavallo» se la zona prevalente è sotto il 70% (22 quartieri, colorati più chiari sulla mappa).
- Risultato (zone OMI, affitto di mezzo del 1° sem. 2026 x 12): zona 1: 13 zone OMI, mediana 282 € al m² all'anno, 4 sopra il massimo 310; zona 2: 6, 202,5, 5 sopra 180; zona 3: 7, 165,0, 1 sopra 170; zona 4: 12, 158,7, 5 sopra 160; zona 5: 4, 117,6, 1 sopra 130. In totale 16 zone OMI su 42 hanno l'affitto di mercato sopra il massimo della propria zona del concordato.
- Contratti 2025 (da `locazioni_pagina.json`): concordati 11.513 su 64.278 = 17,9%; concordato lungo 182,9 contro libero lungo 206,0 (-11,2%). NOTA: 182,9 è sopra il massimo non solo delle zone 3, 4 e 5 (come scritto nel rapporto di raccolta) ma anche della zona 2 (180).
- Limiti: assegnazione a vista, immagine piccola (circa 40 m per punto); confini veri nella mappa e nell'elenco vie del Comune (non abbiamo); massimo di zona, canone medio dei contratti e affitto di mercato OMI non sono lo stesso conto (maggiorazioni dell'accordo fino a +15% e +10%, accordo precedente, stanze, stima OMI per case «normali»); non verificato lo stato attuale dell'accordo del 12/6/2023 firmato solo dalle associazioni.

## Capitolo «Con gli stessi soldi, che casa compri?» (10/12/2026, bozza in anteprima, non pubblicato)
- Cosa: prototipo p05 di `_idee/giro_2026-12-10/grafici-wow/prototipi/` (approvato da Davide): cursore della cifra (100.000-600.000 euro, passo 10.000, parte da 250.000) e scelta della zona (elenco di 42 zone); stanze quadrate in scala della zona più cara, di quella di mezzo, della meno cara e della tua, ognuna con un letto matrimoniale 1,6 x 2 m come misura. Cursore e elenco sono controlli nativi: si usano anche con le frecce, Home, Fine e le lettere.
- Rifare tutto: `python -I -X utf8 bozze-grafici/fonti-dicembre/capitoli/scripts/fai_prezzi-case.py` (lancia prima `prezzi-case/scripts/20_metri_quadri.py`, che scrive `docs/prezzi-case/data/metri_quadri.json` e `.csv`; poi la bozza in `bozze-grafici/fonti-dicembre/capitoli/prezzi-case/` e l'anteprima `docs/anteprima/fc-prezzi-case/`). Controlli e foto: `cc_peste_prezzi.py` e `prova_peste_prezzi.py` (porta 8824).
- Fonte, solo file già pubblicati: `docs/prezzi-case/data/zone_ultimo_semestre.csv` (OMI, CC BY 4.0, 1° semestre 2026, abitazioni civili, `compr_centro` = valore di mezzo) e `pagina_v2.json` (nomi brevi). Il programma controlla che il valore di mezzo delle 42 zone (4.000 euro al m²) sia lo stesso della serie «città» della pagina.
- Metodo: metri quadri = cifra / euro al m²; lato della stanza = radice dei metri quadri; scala fissa (la stanza più grande possibile, 600.000 euro nella zona meno cara, occupa tutta la colonna). Letto sempre della stessa misura.
- Numeri: 250.000 euro = 19 m² a Porta Nuova (13.100), 63 a «zona di mezzo» (4.000), 106 a Quarto Oggiaro, Sacco (2.350): 5,6 volte tanto, come il 5,6× della pagina. «Zona di mezzo» = 4.000 euro scritti nel listino 2026; in cima alla pagina il prezzo tipico è 3.929 perché è in euro del 2025: detto nella fonte del capitolo e nei limiti.
- Limiti: stime dell'Agenzia, valore di mezzo; superficie lorda; niente tasse, notaio, mutuo; stanze quadrate solo per disegnare.
