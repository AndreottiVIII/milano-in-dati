# Milano in dati — JOURNAL

Diario del progetto: fonti, date di scarico, licenze, scelte, problemi.
Ogni problema trovato nei dati va annotato: diventa materiale per la rubrica "trappole dei dati".

## Decisioni generali

- 2026-10-29 — Cartella `milano-in-dati/`, repository GitHub pubblico `AndreottiVIII/milano-in-dati`, sito `andreottiviii.github.io/milano-in-dati` (scelti da Davide).
- 2026-10-29 — Filoni indipendenti (prima 4, poi 8: aria, Area C, bici/auto/mezzi, Scala aggiunti lo stesso giorno), ognuno nella sua sottocartella: `temperature/`, `donne-nelle-vie/`, `beni-culturali/`, `elezioni/`.
- 2026-10-29 — Regola licenze: se una fonte non permette di ripubblicare, nel repo vanno solo programmi e risultati, non i dati grezzi.
- 2026-10-29 — Divisione del lavoro: Opus coordina e fa il delicato, Sonnet scrive il codice, Sonnet medio il meccanico, Haiku solo controlli di testo.

- 2026-10-29 — **Idea: film e libri ambientati a Milano** (prima "dopo"; avviata la notte del 29/10, sezione 11). Fonti individuate:
  - Wikidata: P840 "luogo dell'ambientazione" = Milano e, per i film, P915 "luogo delle riprese"; CC0, in blocco.
  - Categorie di it.wikipedia: Film ambientati a / girati a Milano, Romanzi ambientati a Milano.
  - Open Library e Library of Congress, con il soggetto "Milan (Italy) -- Fiction".
  - Catalogo SBN, con i soggetti in italiano (accesso in blocco da verificare).
  - Lombardia Film Commission ed eventuali permessi per le riprese del Comune (da verificare).
  - Da non usare: IMDb, perché i luoghi delle riprese non sono nei file scaricabili e leggere il sito pagina per pagina non è permesso.
  - Limite: le fonti dicono raramente dove, dentro Milano.
- 2026-10-30 — **Grafica della home**: 12 bozze quadrate in `bozze-home/`, fatte con la mappa vera dei NIL e i numeri del sito. Davide tiene da parte 1 mosaico, 2 metro, 6 tabellone di Centrale e 9 insegne al neon: "poi vediamo".

## 1. Temperature (Milano Brera, dal 1763)

- **Fonti:** GHCN-Daily (NOAA, stazione ITE00100554), ECA&D (serie Maugeri 1763-2008 e fuse/omogeneizzate), ARPA Lombardia (sensore 5897 Milano v.Brera, dal 1990).
- **Data di scarico:** 2026-10-29.
- **Licenze:** GHCN-D e ECA&D solo ricerca non commerciale, grezzo non ripubblicabile; ARPA Lombardia CC0, ripubblicabile.
- **Trappole dei dati:** 10 trappole, elencate più sotto nella sezione "Trappole dei dati (per la rubrica)".

### Fase 1 — scarico (2026-10-29)

**Temperature Milano Brera — NOTE di scarico (fase 1, solo download)**

Data di scarico: 2026-10-29. Nessuna registrazione fatta, nessun account creato. Berkeley Earth (richiede registrazione) NON usato.
Tutti i dati grezzi sono in `raw/`. I programmi sono in `scripts/`. I controlli di copertura sono in `controlli/`.
Le unità: ECA&D e GHCN-D danno i gradi in decimi di °C (es. -36 = -3,6 °C). ARPA dà i gradi interi con decimali.

#### In breve

- La serie lunga giornaliera 1763-2008 esiste ed è aperta (senza registrazione): massime (TX) e minime (TN) dal 1763-01-01 al 2008-11-30, medie (TG) idem.
- È la serie di Maurizio Maugeri (Università di Milano), passata a ECA&D. GHCN-D (NOAA) ne ha una copia identica per TMAX/TMIN: 89.686 giorni TMAX e 89.697 TMIN, tutti uguali valore per valore a ECA&D (confronto fatto, 0 differenze).
- Per il periodo recente c'è ARPA Lombardia, sensore 5897 "Milano v.Brera": dal 1990-03-19 al 2026-10-29, licenza CC0. Con ARPA la sovrapposizione con la serie lunga è di quasi 19 anni (1990-2008).
- Il "buco 1999": NON c'è. La serie Maugeri/ECA&D continua senza interruzioni fino al 2008-11-30, e ARPA copre dal 1990. Ma attenzione alla trappola 1 qui sotto: le due serie si separano di circa 3 °C dopo il 2000.

#### Fonte 1 — GHCN-Daily (NOAA), stazione ITE00100554 "MILAN"

- URL: https://www.ncei.noaa.gov/pub/data/ghcn/daily/by_station/ITE00100554.csv.gz (più `ghcnd-stations.txt`, `ghcnd-inventory.txt`, `readme.txt`, `status.txt` nella stessa cartella ftp).
- File: `raw/ghcnd/ITE00100554.csv.gz` (0,96 MB), `ghcnd-stations.txt` (10,9 MB), `ghcnd-inventory.txt` (34,7 MB), `readme.txt`, `status.txt`.
- Campo `elem`: TMAX dal 1763-01-01 al 2008-11-30 (89.686 righe), TMIN stesso periodo (89.697 righe), PRCP (precipitazioni) dal 1858-01-01 al 2008-12-01 (55.087 righe). Coordinate 45,4717 N 9,1892 E, quota 150 m (`ghcnd-stations.txt`).
- Completezza (da `scripts/inspect_ghcnd.py`): su 89.819 giorni possibili mancano 133 TMAX e 122 TMIN. Gli anni 1779 (342 giorni TMAX), 2007 (331) e 2008 (335) sono incompleti.
- Altre stazioni "Milano" in GHCN-D: nessuna italiana (le altre "MILAN" sono negli USA/Canada/Australia). Linate e Malpensa non sono in GHCN-D come stazioni a sé.
- Il campo `sflag` è sempre `E`: secondo `readme.txt` significa "dati ECA&D non-blended". Cioè GHCN-D non è una fonte indipendente: è la stessa serie di ECA&D.
- Controllo qualità NOAA (campo `qflag`): TMAX 482 giorni con flag `I` (incoerenza interna) e 17 con `N`; TMIN 475 con `I` e 17 con `N`. Sono concentrati nel 1700 (es. 1788, 1784, 1795 con ~11 giorni l'anno). Da decidere cosa farne più avanti.
- Licenza: la pagina NCEI di GHCN-Daily non riporta alcuna licenza né termini. I dati italiani vengono però da ECA&D: per prudenza vale il vincolo ECA&D (vedi sotto). **Ripubblicare il grezzo: no (solo programmi e risultati).**

#### Fonte 2 — ECA&D (European Climate Assessment & Dataset, ecad.eu)

- URL pagina: https://www.ecad.eu/dailydata/predefinedseries.php ; archivi: `https://knmi-ecad-assets-prd.s3.amazonaws.com/download/ECA_{blend|nonblend|homblend}_{tx|tn|tg}.zip`. Nessuna registrazione richiesta per i dati di stazione (policy punto 3a).
- Gli zip interi pesano 187-895 MB l'uno (9 zip, circa 5,2 GB in tutto). Per non scaricare 5 GB di tutta Europa ho letto solo l'indice dello zip e scaricato i soli file di Milano (HTTP Range, programma `scripts/ecad_extract.py`): la roba grezza è identica a quella degli zip. Totale scaricato circa 12 MB. Se serve l'archivio intero, gli URL sono quelli sopra.
- File di zip scaricati (data file creazione 2026-10-12, `date_timestamp.txt`; gli homblend sono del 2019-04-08):
  - `raw/ecad/nonblend_{tx,tn,tg}/`: serie originali per fonte (SOUID). Maugeri: `TX_SOUID105248.txt`, `TN_SOUID105247.txt`, `TG_SOUID105249.txt` (3,2 MB ciascuno). Poi le serie ARPA "Milano V.BRERA" già dentro ECA&D (`TX_SOUID180713`, `TN_SOUID180712`, `TG_SOUID178822`, `TX_SOUID178821`, `TN_SOUID178820`) e Via Marche/Via Feltre (180667, 180785, 178864 ecc.).
  - `raw/ecad/blend_{tx,tn,tg}/`: serie "fuse" di ECA&D. STAID 173 "MILAN" (3,3 MB), STAID 11493 "MILANO (V.BRERA)" e 11425 "MILANO (LAMBRATE)" (0,47 MB ciascuno).
  - `raw/ecad/homblend_{tx,tn,tg}/TX_STAID000173.txt` ecc.: serie omogeneizzata di Squintu et al. 2019 (Int. J. Climatol. 39, 1243-1261, doi:10.1002/joc.5874).
  - In ogni cartella: `stations.txt`, `sources.txt`, `elements.txt` (metadati ECA&D).
- Periodo e completezza (da `controlli/copertura_completa.txt`, campo valido = valore diverso da -9999 e `Q_` diverso da 9):
  - Maugeri non-blended `TX_SOUID105248.txt`: 1763-01-01 → 2008-11-30, 89.686 giorni validi su 89.819 (133 mancanti). Buchi lunghi: 2004-05-21→06-04 (15 giorni), 2007-10-02→10-31 (30 giorni). Anni con mancanze: 1779 (23 giorni), 2007 (34), 2004 (15). TN: 89.697 validi (122 mancanti). TG: 89.759 validi (60 mancanti).
  - Blended STAID 173 `TX_STAID000173.txt`: 1763-01-01 → 2017-12-05, 93.037 giorni validi, 74 mancanti nel mezzo. Dopo il 2008-11-30 NON è più Brera (vedi trappola 2). Dopo il 2017-12-05 non ci sono dati per la 173.
  - Blended STAID 11493 "MILANO (V.BRERA)" `TX_STAID011493.txt`: 1989-01-01 → 2026-09-30, 13.425 validi su 13.787. Buchi: 2017-12-06→2018-06-19 (196 giorni), 2018-07-23→08-11, 2019-10-11→10-25, 2021-08-10→10-21 (73).
  - Omogeneizzata STAID 173: TX dal 1840-01-01, TN dal 1832-01-01, TG dal 1781-01-01, tutte fino al 2008-11-30; 161 TX, 171 TN, 60 TG giorni mancanti (`controlli/copertura_completa.txt`).
- Metadati stazione (`stations.txt` STAID 173): "MILAN", +45:28:18 N, +009:11:21 E, 150 m. STAID 11493 "MILANO (V.BRERA)": +45:28:23, +009:11:21, 122 m (stesso punto, 5" di differenza).
- Qualità: `Q_` 0 valido, 1 sospetto, 9 mancante. Nella 173 TX: 1 solo giorno sospetto; nelle altre poco. Nella omogeneizzata il campo `Q_` vale -9 per tutti (marcatura propria), e i mancanti sono -9999.
- Licenza: la dicitura nei file dice "non-commercial research and education"; nei file `stations.txt` c'è invece "used freely provided source acknowledged". La Data Policy (https://www.ecad.eu/documents/ECAD_datapolicy.pdf, punto 1b) dice: dati "strictly for use in non-commercial research and education projects only", con citazione obbligatoria (Klein Tank et al. 2002, Int. J. Climatol. 22, 1441-1453) e per le omogeneizzate Squintu et al. 2019. **Ripubblicare il grezzo: no** (non è un permesso esplicito di ridistribuzione; sito pubblico del progetto = rischio). Solo programmi e risultati derivati, con citazione. Se vogliamo certezza: scrivere a eca@knmi.nl (suggerito dal punto 1b della policy).

#### Fonte 3 — ARPA Lombardia, dati.lombardia.it (Socrata)

- Anagrafica: dataset `nf78-nj6b` "Stazioni Idro Nivo Meteorologiche" → `raw/arpa/nf78-nj6b_stazioni.csv` (0,26 MB, 1.462 sensori). Trovata la stazione **Milano v.Brera** (idstazione 620, quota 122 m, 45,47166 N 9,18911 E) con il sensore **temperatura idsensore 5897**, `datastart` 1990-03-19, in funzione (`datastop` vuoto, `storico` N).
- Dati temperatura (non esistono archivi "Dati sensori meteo <anno>": i dati di temperatura sono in tre archivi per periodo più uno del periodo in corso), scaricati con `scripts/arpa_download.py` filtrando `idsensore='5897'`:
  - `6eu4-4tja` "Temperatura fino al 2010" → `raw/arpa/brera_5897_6eu4-4tja.csv` (7,6 MB, 174.516 righe, 1990-03-19 01:00 → 2011-01-01 00:00, passo orario).
  - `d4kj-kbpj` "Temperatura dal 2011 al 2020" → `brera_5897_d4kj-kbpj.csv` (16,5 MB, 379.155 righe, 2011-01-01 01:00 → 2021-01-01 00:00, orario).
  - `w9wd-u6jh` "Temperatura dal 2021" → `brera_5897_w9wd-u6jh.csv` (11,8 MB, 271.088 righe, 2021-01-01 00:10 → 2026-03-01 00:00, ogni 10 minuti).
  - `647i-nhxk` "Dati sensori meteo" (mese in corso, in realtà dal 2026-03-30) → `brera_5897_647i-nhxk.csv` (1,5 MB, 30.683 righe, 2026-03-30 00:10 → 2026-10-29 12:20, ogni 10 minuti).
  - Totale 855.442 righe, nessun timestamp duplicato né sovrapposto tra i file.
- Campi: `idsensore`, `data`, `valore`, `stato` (e `idoperatore` nell'ultimo file). Orario in **ora solare**, riferito alla **fine** dell'intervallo di misura (dalle descrizioni dei dataset).
- Completezza (da `controlli/copertura_completa.txt`): 12.808 giorni con almeno un dato valido dal 1990-03-19 al 2026-10-29, 566 giorni senza dati. Buchi lunghi: 1990-04-09→07-09 (92 giorni), 1993-06-04→10-14 (133), 2010-07-18→10-04 (79), 2013-09-05→10-13 (39), 2014-02-26→04-13 (circa 46, con 1 giorno in mezzo), 2026-03-01→03-29 (29 giorni, tra la fine di `w9wd-u6jh` e l'inizio di `647i-nhxk`). Anni quasi interi: tutti dal 1994 al 2009, e 2015-2025. Anni con più buchi: 1990 (195 giorni, parte dal 19 marzo), 1993 (232), 2010 (280), 2013-2014 (315-319).
- Licenza: CC0 1.0 (pubblico dominio) per tutti i dataset, attribuzione "ARPA Lombardia" (`/api/views/<id>.json`, campo `license`). **Ripubblicare il grezzo: sì**, senza vincoli.
- Per i confronti futuri, nella stessa anagrafica ci sono altri sensori di temperatura a Milano non scaricati ora: Zavattari 5920 (dal 1989), Juvara 5909 (1989), Marche 5911 (1989), Feltre 8162 (2000), Lambrate 2001 (2001).

#### Domanda: buco tra 1999 e l'inizio dei dati ARPA?

No. La serie Maugeri (ECA&D/GHCN-D) va senza interruzione fino al 2008-11-30, quindi copre tutto il 1999. ARPA Brera inizia nel 1990-03, quindi le due serie si sovrappongono per 1990-03 → 2008-11. Dopo il 2008-11-30 la serie lunga finisce: per il periodo successivo vale ARPA (dal 2008-12 in poi, con i buchi sopra).

#### Cambi di stazione e strumenti DOCUMENTATI (da citare, non ancora analizzati)

Fonti trovate: Maugeri, Buffoni e Chlistovsky 2002 (storia delle osservazioni, Climatic Change 53, 101-117, doi:10.1023/A:1014970825579); Maugeri, Buffoni, Delmonte e Fassina 2002 (completamento e omogeneizzazione, Climatic Change 53, 119-149, doi:10.1023/A:1014923027396); Meda, Asnaghi e Ricciardi, Nimbus 49-50 (cronologia di Brera, copia in `raw/letteratura/nimbus_4904_brera.pdf` e `.txt`). I due articoli del 2002 non sono ad accesso aperto (il repository dell'Università di Milano non ha il pdf): ho letto solo gli abstract. I dettagli esatti degli spostamenti 1763-1998 stanno nel testo completo dei due articoli e non li ho.

- 1763: inizio delle osservazioni, padre Luigi Lagrange (scritto "La Grange" in Nimbus) alla specola di Palazzo Brera, 148 m (Nimbus).
- 1763-1804: periodo più problematico per omogeneità (abstract Maugeri et al. 2002).
- 1835: riforma di Francesco Carlini, strumenti in una collocazione più idonea e più osservazioni al giorno: è il principale punto di rottura, divide la serie in due grandi periodi (abstract Maugeri et al. 2002; Nimbus).
- 1948: osservazioni affidate a meteorologi professionisti (Luigi Santomauro) (Nimbus).
- 1963-oggi: anch'esso indicato come periodo problematico (abstract Maugeri et al. 2002).
- 1971: l'Osservatorio astronomico sospende la meteorologia; le osservazioni continuano a Palazzo Brera con un osservatorio meteorologico autonomo (associazione privata dal 1983) (Nimbus).
- 1987: l'osservatorio meteorologico autonomo si trasferisce in piazza Duomo (Osservatorio Milano-Duomo, tetto, 154 m; fino al 1994 "Brera-Duomo"); nello stesso anno Brera reintroduce la meteorologia con una stazione automatica (Nimbus). Il sensore ARPA 5897 parte nel 1990-03-19.
- Le coordinate ECA&D della "MILAN" (150 m) e quelle ARPA Brera (122 m) sono praticamente lo stesso punto (45,47166 / 9,18911): differenza di quota di 28 m, perché sono sensori/fonti diversi.
- Dopo il 1998: non ho trovato documentazione sul cambio di sito o strumento. Brunetti et al. 2006 (Int. J. Climatol., "Temperature and precipitation variability in Italy in the last two centuries", tabella delle stazioni) elenca Milano fino al 2003, quindi la serie era stata estesa oltre il 1998 (non verificato il come).

#### Sovrapposizioni utili per la fase successiva

- Maugeri (ECA&D `TX_SOUID105248`/`TN_SOUID105247`) e ARPA Brera (5897): 1990-03-19 → 2008-11-30, quasi 19 anni, circa 6.400 giorni con dati di entrambe le serie. Nel file ECA&D ci sono anche le serie ARPA Brera (`TX_SOUID180713` ecc.): coincidono con il sensore 5897 (differenza media 0,00 °C 1995-2013, `controlli/`).
- Stazioni vicine con dati dal 1989: Via Marche, Zavattari, Juvara (ARPA, in ECA&D come serie 0-0 LT oraria e come TX3/TG3).
- Linate (SOUID 916080, GTS) è in ECA&D solo nelle serie fuse (STAID 11425 e 11493): 1982-01-12 → 2026-09-30. Linate è a circa 7 km, 103 m, aeroporto: non è Brera.

#### Trappole dei dati (per la rubrica)

1. **La serie lunga e il sensore ARPA si separano di circa 3 °C dopo il 2000.** Media annua della differenza ARPA Brera meno Maugeri, giornaliera, da `controlli/sovrapposizione_ARPA_Maugeri_annuale.csv`: massime 1994-2000 tra -0,3 e -0,7 °C; 2001 -1,7; 2002 -2,9; 2006 -3,5 °C; minime da +1,1 (1994-1999) a -2,3 (2006). Medie annue delle massime (nostri conti sugli stessi file): Maugeri 18,4 °C nel 2000, 22,1 °C nel 2006; ARPA 17,8 e 18,5. Non so ancora perché: forse la serie Maugeri dopo il 1998 è un'altra fonte o un altro punto (non omogeneizzata), o è il sensore ARPA a derivare. **Da chiarire prima di mettere insieme le due serie.**
2. **La serie omogeneizzata ECA&D (Squintu 2019) è più calda della grezza prima del 2001.** `TX_STAID000173.txt` omogeneizzata meno non-blended: es. medie annue massime 1990 20,93 contro 18,57 °C; dal 2002 le due coincidono (20,31 = 20,31). Cioè l'omogeneizzazione ha portato i valori vecchi al livello della parte recente, che è quella sospetta (trappola 1).
3. **La serie fusa "MILAN" (STAID 173) cambia stazione senza dirlo.** Fino al 2008-11-30 è Maugeri; poi è Via Marche (fonti 80667 fino al 2014-06-18, poi 78863 fino al 2017-12-05) e Via Feltre (fonte 80785, 48 giorni); il nome resta "MILAN". Fonte: colonna `SOUID` di `TX_STAID000173.txt` e `sources.txt` (conteggi in `controlli/copertura_completa.txt`). Via Marche e Via Feltre servono anche a riempire alcuni giorni mancanti della serie Maugeri tra 2001-06-07 e 2008 (fonte 80667: 2.038 giorni in tutto, di cui la gran parte dopo il 2008-11-30). Ancora: la serie fusa "MILANO (V.BRERA)" (STAID 11493) dal 2017-12-06 è solo Milano/Linate (fonti 916080 e 916081), con un buco di 196 giorni (2017-12-06 → 2018-06-19): non è Brera.
4. **GHCN-D non è indipendente da ECA&D.** Stessi identici valori (0 differenze su 89.686 TMAX e 89.697 TMIN) e il flag di fonte `E` lo dice.
5. **Unità e sentinelle diverse.** ECA&D e GHCN-D: decimi di °C, -9999 = mancante (ECA&D, insieme a `Q_`=9). ARPA: °C con decimali, e nei dati compare il valore -999,0 come "mancante" con `stato` vuoto: 2.518 righe in `6eu4-4tja`, 5.045 in `d4kj-kbpj`, 1.836 in `w9wd-u6jh`. Vanno scartate le righe con `stato` diverso da `VA`.
6. **Passo temporale e ora ARPA cambiano.** Orario fino al 2020, ogni 10 minuti dal 2021; ora solare; il timestamp è la fine dell'intervallo, quindi 00:00 appartiene al giorno prima. Le massime e minime giornaliere da dati orari non sono confrontabili con quelle da dati ogni 10 minuti (le massime vere sono più alte di quelle orarie).
7. **Definizione giornaliera diversa.** ECA&D usa codici diversi per l'intervallo di osservazione: Maugeri TX1/TN1 "intervallo non noto", TG5 "mattina→mattina"; le serie ARPA in ECA&D TX14/TN13 "0-0 ora locale da dati orari", TX3 "0-0 UT" (`elements.txt`). Le massime non sono da mettere insieme senza controllare.
8. **ECA&D ha intestazioni diverse nello stesso file di licenza.** `stations.txt` dice "usabili liberamente", `sources.txt` e i file dati dicono "solo ricerca e istruzione non commerciale". Vale la più restrittiva (policy punto 1b).
9. **Il dataset ARPA "mese in corso" non è solo un mese.** `647i-nhxk` contiene da 2026-03-30; se viene aggiornato a inizio mese, i dati più vecchi passano nell'archivio semestrale e il buco di marzo 2026 può chiudersi: ricontrollare prima di pubblicare.
10. **Nel GHCN-D il flag NOAA `I`/`N` colpisce soprattutto il Settecento** (circa 10 giorni l'anno 1767-1803): possibili letture vere ma insolite, o errori di trascrizione. Da valutare.

#### Programmi

- `scripts/inspect_ghcnd.py` (copertura GHCN-D), `scripts/ecad_list_zip.py` e `ecad_extract.py` / `ecad_extract_souid.py` (estrazione dei soli file di Milano dagli zip ECA&D via HTTP Range), `scripts/arpa_download.py` (scarico a pagine da Socrata), `scripts/check_coverage.py` (copertura e buchi), `scripts/overlap_check.py` (differenze annue ARPA-Maugeri).
- Per rilanciare: `python -I scripts/<nome>.py <argomenti>` (gli argomenti sono scritti nella prima riga di ogni programma).

#### Cose non fatte / da fare

- Nessuna analisi di omogeneità (fatta solo la tabella di confronto annuale come controllo).
- Non ho scaricato i testi completi degli articoli Maugeri 2002 (non aperti): chi ha accesso all'università o a Springer può leggere le date esatte dei cambi.
- Non scaricati gli archivi ECA&D interi (5,2 GB, tutta Europa).
- Non scaricati gli altri sensori ARPA di Milano (Zavattari, Juvara, Marche, Feltre, Lambrate).

### Fase 2 — la discrepanza e la serie unica (2026-10-29)

- **Sbagliata è la serie storica (Maugeri), non ARPA.** Confrontata con la media di tre altre stazioni ARPA di Milano (Juvara, Marche, Zavattari), Brera ARPA resta piatta dal 1995 al 2007; la serie Maugeri invece si scalda d'estate dal 1995, fa un salto il 21/6/2001 (Maugeri meno Brera sulle massime da +1,06 a +3,54 °C) e un altro di circa 1 °C nella primavera 2006. Nessuno documenta da dove vengano i dati Maugeri dopo il 1998 (l'omogeneizzazione del 2002 si ferma lì). Dettagli e numeri: `temperature/discrepanza/RAPPORTO.md`.
- **Cucitura scelta** (`temperature/splice.json`, costruita da `temperature/discrepanza/scripts/giunzione.py`): Maugeri 1763 → 14/11/1986; Linate (NOAA GSOD) corretto 15/11/1986 → 15/9/1987, durante il trasloco dell'osservatorio; Maugeri 16/9/1987 → 1994; ARPA Brera dal 1995, solo letture orarie, con scarti mensili (`discrepanza/out/giunzione_scarti.csv`); buchi riempiti con la media delle vicine ARPA. Incertezza della giunzione: 0,2-0,4 °C.
- **Problema aperto**: Brera ARPA è più calda delle vicine di 0,5-1,7 °C sulle massime nel 2008-2016. Non corretto: servirebbe un'omogeneizzazione con più stazioni.
- **Trappole dei dati**:
  - La serie "omogeneizzata" di ECA&D prende per buona la parte rotta recente e alza tutto il 1781-2001 di 2-2,5 °C: da non usare.
  - ARPA passa ai dati ogni 10 minuti il 19/3/2014, non nel 2021: con le letture ogni 10 minuti le massime salgono di +0,28 °C.
  - Il codice GHCN-D di Linate (ITM00016080) non esiste.
  - Prima del 1835 le minime Maugeri sono sospette: troppe notti tropicali.
- **Effetto sui numeri**: la differenza tra le normali 1961-90 e 1991-2020 passa da +1,3 °C (cucitura provvisoria) a +0,5 °C. Anno più caldo: 2022, con 16,2 °C.
- **Licenza**: nel sito solo valori aggregati; la serie giornaliera prima del 1995 (ECA&D/GHCN, non ridistribuibile) resta sul PC.

- **2026-10-29, giorno singolo e 2026**: Davide ha deciso di pubblicare anche la serie giornaliera completa (pagina "Un giorno a scelta"), citando Maugeri et al. 2002, ECA&D (Klein Tank et al. 2002), NOAA GHCN-D e GSOD, ARPA; sito non commerciale. Il 2026 (dati fino al 28/10) entra in tutte le tabelle come anno in corso; nelle classifiche annuali c'è un confronto a parte "2026 finora", fatto sugli stessi 271 giorni di calendario per tutti gli anni.
- **Verificato il 29/10 sera** (`temperature/discrepanza/verifica_2026.md`): anche le stazioni vicine hanno l'estate 2026 più calda del 2022 (Juvara +0,62, Marche +0,50, Zavattari +0,84, Lambrate 0,00; Brera +0,63); Brera meno la media delle vicine nel 2026 = -0,11. Il record 2026 non è un difetto del sensore. Prima: il 2026 risulta il più caldo di sempre nello stesso periodo (19,3 °C contro i 18,7 del 2022). L'estate 2026 a Brera ha una media di 28,1 °C, contro i 27,4 del 2022. Il confronto con le stazioni vicine per il 2026 non è stato possibile: l'API di ARPA ha risposto "too many requests". Da rifare.
- **2026-10-29 notte, Brera 2008-2016** (`temperature/discrepanza/RAPPORTO_2008_2016.md`): con 10 stazioni ARPA vicine (6 scaricate ora, solo letture :00, CC0, `temperature/raw/arpa_omog/`) e il test SNHT, il sensore di Brera risulta più caldo di circa 0,65 °C (massime e minime) dal 11/12/2007 al 29/9/2016. Inizio e fine subito dopo ore di dati non validi (7-11/12/2007; 29/9/2016); sensori nuovi a Brera a luglio 2016 (anagrafica ARPA). Causa scritta non trovata. Correzione mese per mese proposta e **spenta** in `splice.json` (`"attivo": false`): decide il coordinatore. Se accesa: normale 1991-2020 da 14,45 a 14,26 °C, tendenza dal 1980 da +4,2 a +3,6 °C/secolo, 2022 resta l'anno più caldo, 2026 resta primo "finora".
- **Trappola dei dati**: quasi tutte le stazioni ARPA dell'area milanese hanno salti propri di 0,4-2 °C tra il 2002 e il 2019 (per esempio Lambrate luglio 2008-gennaio 2012): confrontare Brera con una sola vicina inganna.
- 2026-10-30 — **Brera 2008-2016** (`temperature/discrepanza/RAPPORTO_2008_2016.md`, agente Opus):
  - **Rottura del sensore Brera**: dall'11/12/2007 al 29/9/2016, cioè subito dopo dati non validi; nuovi sensori nel luglio 2016. Confermata in 6-7 coppie di stazioni su 10 (test SNHT).
  - **Ampiezza**: Tmax -0,64 °C (90%: -0,87 / -0,52), Tmin -0,65 °C. Causa non documentata.
  - **Effetto della correzione**: tendenza dal 1980 da +4,24 a +3,59 °C per secolo; record giornalieri del 2008-2016 da 70 a 40; il 2022 resta l'anno più caldo.
  - **Decisione di Davide**: nessuna correzione, solo una nota in pagina. In `splice.json` la correzione è pronta con `attivo: false`.

## 2. Donne nelle vie

- **Fonti:** OpenStreetMap (Overpass), Wikidata, Comune di Milano (registro civici ds634, vie storiche ds2914), Mapping Diversity (solo controllo).
- **Data di scarico:** 2026-10-29 (dati OSM al 2026-10-29T14:21:50Z).
- **Licenze:** OSM ODbL (share-alike), Wikidata CC0, Comune di Milano CC BY, Mapping Diversity CC BY 4.0 (citare la fonte).
- **Trappole dei dati:** 8 trappole, elencate più sotto nella sezione "4. Trappole dei dati (problemi trovati)".

### Fase 1 — scarico (2026-10-29)

**Donne nelle vie — NOTE fase 1 (scarico + primo conteggio)**

Data di scarico: 2026-10-29. Tutto in `milano-in-dati/donne-nelle-vie/`. Nulla è stato pubblicato, nessun git.
Programmi in `scripts/` (numerati 01-09, si rilanciano in ordine). I dati scaricati sono in `raw/` (copie originali, non modificate). I file ricavati sono in `out/` e nella cartella principale.

#### 1. Fonti scaricate

##### 1.1 OpenStreetMap (strade e tag `name:etymology:wikidata`)
- **Come:** una sola richiesta Overpass (`https://overpass-api.de/api/interpreter`) sull'area del Comune di Milano (relazione amministrativa con `admin_level=8` e `wikidata=Q490`, quindi solo il comune, non la città metropolitana). Contenuto: tutte le `way` con `highway=*` e `name`, più `place=square` e le aree pedonali con nome. Il testo della richiesta è in `scripts/01_overpass.py`.
- **File:** `raw/osm/overpass_milano.json`, 11,26 MB. 31.950 elementi (31.886 `way`, 64 `relation`). Campo `osm3s.timestamp_osm_base` = **2026-10-29T14:21:50Z** (questo è il momento dei dati OSM).
- **Completezza:** una sola richiesta, finita senza errori. Tag tenuti: `name`, `name:etymology`, `name:etymology:wikidata`, `subject:wikidata`, `old_name`, `highway`, `loc_ref`, id dell'elemento (nel JSON c'è tutto).
- **Licenza:** ODbL (OpenStreetMap contributors). Si può ripubblicare, ma con la citazione e con la stessa licenza per i database derivati (obbligo "share-alike"). Regola del JOURNAL: nel repo meglio solo risultati e programmi, non il JSON grezzo.
- **Aggregazione:** `scripts/03_aggregate_osm.py` → `out/osm_strade_aggregate.csv` (una riga per nome). Campi: `name`, `n_elementi`, `highway`, `etymology_wikidata`, `loc_ref_codes`.

##### 1.2 Wikidata (chi è la persona)
- **Come:** query SPARQL a `https://query.wikidata.org/sparql` con User-Agent proprio, blocchi di 150 QID (8 blocchi, pausa di 5 s). Campi chiesti: tipo (P31), sesso (P21), professioni in italiano (P106), anno di nascita (P569), anno di morte (P570), cittadinanza (P27), etichetta e descrizione in italiano. Programma: `scripts/04_wikidata_fetch.py`; lettura: `scripts/07_parse_wikidata.py`.
- **File:** `raw/wikidata/osm_etymology_batches/batch_000.json … batch_007.json` (circa 1,2 MB in tutto) → `out/etimologie_wikidata.csv` (0,15 MB, una riga per QID).
- **Completezza:** chiesti 1.173 QID (tutti i QID unici trovati nel campo `name:etymology:wikidata`, separati da `;`), ricevuti 1.173, nessuno mancante.
- **Licenza:** CC0 (pubblico dominio). Si può ripubblicare liberamente.
- **Secondo scarico, per il matching:** `raw/wikidata/matching_untagged/search_results.json` (1,4 MB, ricerca `wbsearchentities` per 3.047 nomi) e `entities.json` (2,4 MB, dettagli `wbgetentities` di 10.307 candidati). Stessa licenza CC0.

##### 1.3 Comune di Milano — registro dei numeri civici (la fonte ufficiale)
- **URL:** `https://dati.comune.milano.it/dataset/ds634-numeri-civici-coordinate` (CKAN, API `package_show`). Risorsa CSV zip: `…/ds634_civici_coordinategeografiche_20261001_final_csv.zip` (4,35 MB). Ultimo aggiornamento sul portale: 2026-10-04, frequenza mensile.
- **File:** `raw/comune/ds634/ds634_civici_coordinategeografiche_20261001_final.csv` (21,90 MB, 65.160 righe = civici, 41 colonne, separatore `;`) e lo zip originale.
- **Cosa contiene (importante):** una riga per civico, ma ogni via ha un `CODICE_VIA` (numero ufficiale). Vie uniche per `CODICE_VIA`: **4.030**. Colonne utili: `CODICE_VIA`, `TIPO` (Via, Piazza, Viale…), `DENOMINAZIONE` (formato "COGNOME NOME", es. "GENTILE GIOVANNI"), `DESCRITTIVO` (formato "NOME COGNOME"), **`DATA_INTITOLAZIONE`** (formato AAAAMMGG), `STATOVIA` (sempre "Intitolata"), `ANNO_SOPPRESSIONE`.
- **Licenza:** CC BY (campo `license_id` = `cc-by` nella scheda CKAN). Si può ripubblicare citando il Comune di Milano.
- **Limite:** contiene solo le vie che hanno civici. Vie senza civici (alcune piazze, giardini, sottopassi) possono mancare. Nella tabella dei campi non ho trovato la spiegazione ufficiale di `DATA_INTITOLAZIONE` (il "Data Dictionary" della pagina si carica con JavaScript e non l'ho letto): quello che scrivo sulla data è dedotto dai dati.

##### 1.4 Comune di Milano — vie e nomi storici (mappe dal 1884)
- **URL:** `https://dati.comune.milano.it/dataset/ds2914-vie-di-milano-e-corrispondenza-toponomastica-nelle-mappe-storiche-dal-1884`. File: `raw/comune/ds2914/ds2914_vie.csv` (0,01 MB). Licenza CC BY.
- **Contenuto:** solo una selezione di vie (progetto LetMi), con il nome in 10 mappe storiche (1884-2012). Non ha date di intitolazione né codice via (solo un `identificativo` interno). Utile solo come curiosità sui cambi di nome; non per la data.

##### 1.5 Mapping Diversity (OBC Transeuropa / EDJNet) — solo per controllo incrociato
- **URL:** `https://github.com/EDJNet/mapping_diversity` (file `street names aggregate results.xlsx`), pagina del dataset `https://www.europeandatajournalism.eu/cp_dataset/street-names-in-european-cities/`. Scaricato in `raw/altri/mapping_diversity/`: l'xlsx (0,08 MB), `README.md`, `LICENSE.md`. È un file di sole somme per città (non vie una per una). I dati via-per-via sono su Google Sheet (non scaricati).
- **Licenza:** il repository GitHub dichiara CC BY 4.0; il testo del README dice a un certo punto CC BY-SA (incoerenza interna); nomi delle vie e dati geografici sono © OpenStreetMap (ODbL), dati Wikidata CC0. Per un confronto basta citare la fonte.
- **Dato per Milano** (`street_names_aggregate_results.xlsx`, fogli `overview` e `gender gap`, riga "Milano", febbraio 2023): vie totali **4.480**; vie dedicate a persone **2.677**; a uomini **2.523**; a donne **135** (5,04%); genere misto/incerto **19**. Persone uniche con Wikidata: 2.426.

##### 1.6 Toponomastica femminile (associazione)
- Nessun file aperto scaricabile trovato (solo censimenti nei comunicati). Cifra riportata da un articolo de Il Giorno (visto solo come risultato di ricerca, non scaricato né verificato): censimento 2019, 4.250 strade a Milano, 2.538 a uomini, 141 a donne. Licenza dei loro dati: non trovata, da chiedere se servisse.

##### 1.7 Ricerca di altre fonti sulle date di intitolazione
Sul portale `dati.comune.milano.it` ho cercato `stradario`, `toponomastica`, `viario`, `intitolazione`, `denominazione`, `toponimi`, `grafo stradale`, `arco viario`: i risultati sono solo gli "stradari elettorali" (strade con sezioni elettorali, nessuna data), i civici (ds634) e le mappe storiche (ds2914). Nessun registro separato con delibere. Nessuna fonte ha richiesto registrazione.

#### 2. Data di intitolazione: esiste?
**Sì, in parte.** Il campo `DATA_INTITOLAZIONE` di ds634 è compilato per **1.232 vie su 4.030 (30,6%)**; per le altre 2.798 è vuoto (file `raw/comune/ds634/…csv`, campo `DATA_INTITOLAZIONE`, righe uniche per `CODICE_VIA`). Mancano soprattutto le vie storiche (Manzoni, Dante, Garibaldi, Verdi non hanno data). Sono segnaposto 14 valori: `17000101` (Piazza del Duomo) e 13 valori `19000101` (= "prima del 1900", presumibilmente). Le date più comuni sono dal 1921 al 1930. Nel 2017 o dopo risultano 23 vie con data. **Chiave per unire con OSM:** il tag OSM `loc_ref` ha la forma `CODICE_VIA_progressivo` (es. `7238_35162`): la prima parte è il `CODICE_VIA` del Comune. Su 4.030 vie del Comune, 3.979 si agganciano al codice; 4.012 con codice o nome (18 non risultano in OSM). Lo scrive `out/strade_unite.csv` (campo `in_osm`).
Nel registro Comune le vie dedicate a donne (con la nostra classificazione) sono 104 e di queste solo 29 hanno la data (`strade_persone.csv`, campi `sesso` e `data_intitolazione`).

#### 3. Copertura (primo conteggio grezzo)
Tutti i numeri vengono da `copertura.json` (calcolato da `scripts/09_coverage.py` sul file `strade_persone.csv`). Il file `out/strade_unite.csv` unisce registro Comune e OSM.

**Quante strade ci sono**
- Nomi unici in OSM (`out/osm_strade_aggregate.csv`, campo `name`): **5.168**. Includono anche sentieri, marciapiedi, banchine, ecc.
- Vie nel registro del Comune (ds634, `CODICE_VIA`): **4.030**.
- Nomi presenti solo in OSM: 1.061, ma solo 250 sono vere strade (residenziali, secondarie, piazze, pedonali); gli altri 811 sono soprattutto `footway` (560) e `platform` (141).
- **Universo di lavoro** ("core"): 4.030 + 250 = **4.280**.

**Con il tag OSM (`name:etymology:wikidata`)**
- Nomi unici OSM con il tag: **1.186** (`out/osm_strade_aggregate.csv`, campo `etymology_wikidata` non vuoto). Elementi con il tag: 10.846 su 31.950.
- Nell'universo di lavoro: **1.202 strade con tag (28,1%)**, 3.078 senza.
- Dei 1.202 tag: **882** puntano a una persona (Wikidata P31 = essere umano, più 4 "esistenza discussa" come Omero e Alberto da Giussano); **874** con sesso noto (`strade_persone.csv`, campo `sesso`); 8 con più persone di sesso diverso o sesso non indicato; **320** puntano a luoghi o altro (non persone: comuni, fiumi, quartieri, specie…).
- Sesso tra le 874: **28 donne**, **846 uomini**.
- Persone uniche nei tag: 826 QID umani su 1.173 QID unici (`out/etimologie_wikidata.csv`, campo `umano`): 30 donne, 796 uomini. (La differenza con le 28 strade deriva da donne con una sola strada o con più strade/tag.)

**Senza tag: 3.078 strade, primo giro di matching** (`matching_candidati.csv`, campi `categoria` e `confidenza`)
- **sicuro: 756** (un solo umano con nome identico o chiaramente prevalente): 33 donne, 722 uomini, 1 sesso non indicato.
- **incerto: 692** (omonimi, nome parziale, o legame con l'Italia non chiaro): sesso del primo candidato 53 donne, 632 uomini, 7 non indicato.
- **nessuno: 1.630**, di cui: 419 luoghi (comune, fiume…), 16 date/eventi, 404 altra cosa non umana su Wikidata, **791 senza alcun candidato** (non si sa se persone o luoghi).
- Quindi "chiaramente non persone" in tutto: 320 (tag) + 419 + 16 + 404 = **1.159** strade (l'ultimo gruppo di 404 è "altra cosa non umana", meno sicuro).

**Conta grezza donne/uomini** (solo tag + match "sicuro", senza gli incerti): **61 donne e 1.568 uomini**, cioè 3,7% donne su 1.629 persone trovate. Se si aggiungono i primi candidati degli "incerti": +53 donne, +632 uomini. Per confronto Mapping Diversity (feb 2023, controllo manuale): 135 donne su 2.677 vie dedicate a persone (5,04%) e il registro Comune ne conta 104 con la nostra classificazione: la nostra cifra è per ora **sicuramente troppo bassa** per le donne (vedi limiti).

#### 4. Trappole dei dati (problemi trovati)
1. **Il tag OSM non è completo né sempre una persona.** Solo 28% delle strade ha il tag; di quelle che lo hanno, 27% (320/1.202) non punta a una persona. Un tag può contenere più QID: 149 strade ne hanno più di uno (es. "Gioacchino Murat" con due QID; "Della Scala" con due; "Sesto San Giovanni" due).
2. **Un nome OSM non è una strada.** 5.168 "nomi" ma 4.280 strade vere; la stessa via può avere più `way` e anche nomi leggermente diversi (es. "Via Johann Gutemberg" e "Via Johannes Gutenberg" compaiono insieme come strade separate solo in OSM). 704 nomi OSM hanno più di un codice `loc_ref`; ci sono codici non nel registro ufficiale (205 su 4.184 codici distinti, fra cui `-9999` e `100058`).
3. **Il registro del Comune ha due ordini del nome:** `DENOMINAZIONE` = "COGNOME NOME", `DESCRITTIVO` = "NOME COGNOME", e usa maiuscole, apostrofi al posto degli accenti ("NICCOLO'") e parentesi per particelle ("VIVARINI (F.LLI)"). Per cercare su Wikidata serve il `DESCRITTIVO`.
4. **Data di intitolazione presente solo per il 31% delle vie**, con 14 valori segnaposto (1700-01-01, 1900-01-01), vuota proprio per le vie storiche. Per le donne sono 29 su 104.
5. **Wikidata:** 5 elementi su 1.173 non hanno etichetta in italiano né in inglese (la query restituisce il codice QID come nome, es. Q7186 = Marie Curie); 12 persone senza anno di nascita, 10 senza anno di morte, 10 senza professione. Le professioni sono molte e disordinate (Santa Cecilia = "musicista"; Caterina Sforza = "scrittore, politico"). "Fratelli X" o famiglie (Della Scala, Visconti) non sono persone singole.
6. **Matching dei senza tag (primo giro):** funziona bene sui nomi completi (Nome Cognome), male su titoli e nomi parziali: "Via Don Carlo Porro", "Fra Giovanni Pantaleo", "Padre G.B. Martini", "Madre Cabrini" (trovata), "Via del Caravaggio", "Via Piermarini" ricadono in "nessuno" o in "incerto". I santi e le sante ("Santa Lucia", "San Clemente") sono difficili da distinguere da chiese e luoghi. Alcuni "sicuri" potrebbero comunque essere omonimi sbagliati: il controllo manuale resta da fare. Le strade intitolate a donne con ruolo religioso o titolo (Santa, Madre, Regina, Suor) sono quelle più perse.
7. **Mapping Diversity ha cifre diverse dalle nostre** (4.480 vie, 135 donne, febbraio 2023) perché usa altro metodo e altra data: confrontare con cautela. Il Giorno/Toponomastica femminile danno 141 donne su 4.250 (2019).
8. **Overpass:** il timestamp dei dati OSM è del 29/10/2026 14:21 UTC; tra qualche mese i conteggi dei tag cambieranno (OSM è modificato di continuo). Da citare sempre con la data.

#### 5. File prodotti (cartella `donne-nelle-vie/`)
| File | Contenuto | MB |
|---|---|---|
| `raw/osm/overpass_milano.json` | risposta Overpass grezza | 11,26 |
| `raw/wikidata/osm_etymology_batches/` | 8 risposte SPARQL grezze | 1,2 |
| `raw/wikidata/matching_untagged/` | ricerca e dettagli per il matching | 3,7 |
| `raw/comune/ds634/` | civici Comune (CSV + zip) | 26,25 |
| `raw/comune/ds2914/ds2914_vie.csv` | vie e mappe storiche | 0,01 |
| `raw/altri/mapping_diversity/` | xlsx + README + licenza | 0,10 |
| `out/osm_strade_aggregate.csv` | 5.168 nomi unici OSM | 0,42 |
| `out/etimologie_wikidata.csv` | 1.173 QID: sesso, professioni, anni | 0,15 |
| `out/strade_unite.csv` | 5.091 righe: registro Comune + solo OSM | 0,45 |
| `matching_candidati.csv` | 3.078 strade senza tag: candidato, motivo, confidenza | 0,53 |
| `strade_persone.csv` | tabella unica: strada, persona, sesso, anni, data intitolazione, fonte | 0,69 |
| `copertura.json` | tutti i conteggi di questa nota | <0,01 |

#### 6. Da decidere / prossimi passi suggeriti (non fatti)
- Secondo giro sul matching togliendo i titoli (Don, Fra, Padre, Madre, San/Santa, Beato) e provando le due varianti del nome.
- Controllo manuale degli incerti, partendo dai 53 con primo candidato donna, e delle 33+28 donne trovate.
- Per ogni donna: professione leggibile (le professioni Wikidata vanno raggruppate in poche categorie).
- Data di intitolazione solo dove c'è (30,6%): decidere se basta o se cercare le delibere altrove.

### Fase 2 — percentuali e mappa (2026-10-29)

- **Percentuali** (`donne-nelle-vie/out/percentuali.json`; "certe" = tag OSM o abbinamento sicuro, la forchetta aggiunge i casi incerti): tra le vie intitolate a persone, donne **4,7%** (96 su 2.063), forchetta 4,7-5,8%; senza le sante 4,2% (83 su 1.986). Su tutte le 4.278 vie: 2,2% (forchetta 2,2-3,5%).
- **Per periodo di intitolazione** (solo le vie con data nel registro del Comune, ds634): fino al 1949 2,6%, 1950-79 4,3%, 1980-99 7,0%, dal 2000 11,0%.
- **Confronti**: Mapping Diversity (feb. 2023) 5,04% (135 su 2.677); censimento giornalistico 2019 141 su 4.250 (3,3%). Le differenze sono spiegate in `donne-nelle-vie/NOTE.md`, "Fase 2".
- **Da verificare**: 55 casi in `donne-nelle-vie/da_verificare_donne.csv` (decide Davide).
- **Controllo del coordinatore**: su 25 vie "certe" estratte a caso, una era sbagliata: Via Donna Prassede abbinata a una santa (Santa Prassede / Adelaide di Kiev), ma è il personaggio dei Promessi Sposi. Da correggere nella revisione.
- **Trappole dei dati**:
  - Wikidata ha restituito risposte vuote "too busy" con codice 200 (737 ricerche).
  - Il codice via del Comune (`loc_ref`) raggruppa più nomi OSM, e un tag finiva sulla via sbagliata (Via Fezzan = Caterina Sforza).
  - Gaetanina Calvi non ha la via su OSM.
  - Lo sfondo cartografico CARTO ora chiede una chiave: si usano le tessere OSM in grigio.
  - L'elenco completo delle trappole è in NOTE.md.
- **2026-10-29, decisioni di Davide sui 56 casi dubbi** (`donne-nelle-vie/decisioni_davide.csv`, applicate da `scripts/11c_decisioni.py`; le tabelle di prima sono in `out/prima_delle_decisioni/`):
  - Contano come donna: Anita Garibaldi, Maria Drago, Maria Teresa, Mafalda di Savoia, Isabella d'Aragona (probabilmente la duchessa di Milano, da confermare), Bianca Maria Visconti, Maddalena (santa), le 23 vie "Santa…/Sant'…" (le "Santa Maria" come la Madonna), le 2 "Madre…", le 12 vie con nome e cognome di donna, e Donna Prassede come personaggio dei Promessi Sposi.
  - Non contano: Emilia, Postumia, Sabina e Teano sono luoghi; Zuccaro, Braschi e Garofalo sono uomini; Costanza, Letizia e Marinella sono persone non identificate.
  - Via Santa Croce è stata tolta dal gruppo delle sante dal coordinatore: è la croce, non una persona.
- **Nuove percentuali**: tra le vie intitolate a persone, donne **6,6%** (140 su 2.110); senza sante **5,1%** (103 su 2.009). Su tutte le vie 3,3%. Contando le 486 vie incerte, quasi tutte di uomini, la quota scende a 5,4%.
- 2026-10-30 — **Isabella d'Aragona confermata da Davide**: è la duchessa di Milano (1470-1524), moglie di Gian Galeazzo Sforza (`decisioni_davide.csv`); pagina delle vie ripubblicata.

## 3. Opere d'arte e beni culturali

- Fonti: ArCo knowledge graph 2.0 (dump del 2023-12-01, CNR-ISTC, http://arco.istc.cnr.it/arco-data/2.0/)
- Data di scarico: 2026-10-29
- Licenze: non chiarita (CC BY 4.0 secondo il catalogo, CC BY-SA 4.0 secondo Zenodo e ICCD); per prudenza CC BY-SA 4.0 con attribuzione a ICCD
- Trappole dei dati: vedi l'elenco più sotto

### Fase 1 — scarico (2026-10-29)

**Beni culturali di Milano (Catalogo generale ICCD / ArCo) - note della fase 1**

Data del lavoro: 2026-10-29. Fase 1 = solo scarico e controlli di completezza, nessuna analisi.

#### In breve

- Fonte scelta: **dump ArCo 2.0 del 1 dicembre 2023** (grafo di conoscenza del Catalogo generale dei beni culturali, ICCD), scaricato da `http://arco.istc.cnr.it/arco-data/2.0/` (server del CNR-ISTC). E' l'ultima versione pubblica che ho trovato.
- Nel dump ci sono **2.640.709 schede** in tutta Italia (file `work/conteggi_nazionali.json`, campo `proprieta_nazionali_totale`).
- **Milano**: `beni_culturali_milano.csv` ha **30.721 schede**, divise in due gruppi (campo `ambito`):
  - **27.459 `sede_milano`**: il bene e' a Milano (campo riassuntivo `dc:coverage` = "Milano (MI)" e indirizzo del bene = Comune di Milano). E' il numero da usare come "schede di Milano".
  - **3.262 `solo_luogo_collegato`**: il bene NON e' a Milano, ma una sua localizzazione "altra" (luogo di fabbricazione, di ritrovamento, collocazione precedente o successiva) e' a Milano. Esempio: una coppa del Museo della Valle di Formazza fatta a Milano. Vanno tenute a parte.
- Il dato e' fermo al **2022-2023** (colonna `ultimo_aggiornamento`: 26.806 schede del 2022 e 653 del 2023 tra le `sede_milano`). Il catalogo vivo, oggi, e' piu' avanti e non si riesce a raggiungerlo (vedi "Cosa non ho potuto fare").
- Licenza: vedi sezione apposita. Sintesi: metadati CC BY 4.0 dichiarati dal catalogo, ma il grafo ArCo e' pubblicato altrove come CC BY-SA 4.0. Nessuna immagine scaricata.

#### Fonti confrontate

| Fonte | Esito | Note |
|---|---|---|
| Endpoint SPARQL `dati.beniculturali.it/sparql` | **Non raggiungibile**: il nome non esiste piu' nel DNS (risposta NXDOMAIN da 8.8.8.8, 1.1.1.1 e Cloudflare, 2026-10-29) | Stessa cosa per `dati.cultura.gov.it`, `sparql.dati.cultura.gov.it`, `arco.beniculturali.it`. Quindi niente interrogazioni a pagine (LIMIT/OFFSET): non c'e' a chi farle. |
| Catalogo `catalogo.beniculturali.it` / `catalogo.cultura.gov.it` (con sezione OpenICCD `/opendata/`) | **Bloccato da un controllo anti-bot** (Anubis, "Making sure you're not a bot!", risposta HTTP 401/403) | Non ho aggirato il controllo (regola: niente bot-detection). Nessun download da qui. Non ho creato account e nessuno e' stato richiesto. |
| Zenodo, ArCo Knowledge Graph v1.0 (2019-04-05), record 3242580 | Non scaricato | 3,7 GB, licenza CC BY-SA 4.0. Obsoleto. |
| Zenodo, ArCo v0.1 (giugno 2020), record 3872004 | Non scaricato | 285,6 MB, CC BY-SA 4.0. Obsoleto. |
| CNR-ISTC `arco-data/1.1` (2020-10-29) | Non scaricato | un solo file di 5.121.864.209 byte (`Content-Length`) |
| CNR-ISTC `arco-data/1.2` (2021-01-10) | Non scaricato | circa 5,9 GB (43 parti) |
| **CNR-ISTC `arco-data/2.0` (2023-12-01)** | **SCARICATO** | 97 parti + indice. Il file unico `arco-knowledge-graph-2.0.nt.gz` da 13 GB non e' stato scaricato (stesso contenuto delle parti). |
| GitHub `ICCD-MiBACT/ArCo` | Solo lettura di testi | Il codice e' attivo (ultimi commit 2026-10-19), ma non ci sono release dati dopo il dump 2.0: `KG_release_notes.md` si ferma alla 1.1 e la cartella `release_notes` ha solo `1.1.md`. |

Conteggi per Milano per fonte: solo il dump 2.0 e' stato letto, quindi **30.721 (27.459 + 3.262)** e' l'unico conteggio. Le versioni 1.x e 0.x non le ho scaricate (piu' vecchie e piu' piccole: 5,1 e 5,9 GB contro 14,2 GB di oggi) e non ho un numero di Milano per loro. Per confronto: il lavoro scientifico del 2019 parla di circa 820.000 entita' nel grafo, il dump 2.0 ne ha 2.640.709.

#### Cosa ho scaricato

Cartella `raw\arco-2.0\` (dati grezzi, non toccati):

- `arco-knowledge-graph-2.0_part_0.nt.gz` ... `_part_96.nt.gz`: 97 file, **14.236.239.680 byte (circa 13,3 GiB, 13.577 MB per `du`)**. Ogni file e' un pezzo di RDF in formato N-Triples compresso; le prime 96 parti hanno 10.000.000 di righe ciascuna, la parte 96 e' piu' piccola (96,9 MB). Righe totali lette: **966.591.725** (`logs/estrazione2.log`, seconda colonna).
- `index.txt` (3.773 byte): elenco dei file, copia dall'indice del server.
- Verifica: ogni parte ha la dimensione attesa (`Content-Length` del server, `logs/download.log`), tutte sono state lette per intero senza errori di compressione, SHA-256 in `logs/sha256_arco2.0.txt`.
- Non scaricato: `quarantine.nt.gz` (18 MB, triple scartate dal controllo di qualita' di ArCo): non serve.

Come: `scripts\01_download_arco20.sh` (una parte alla volta, pausa di 1 s, ripresa se interrotto), partito alle 15:24 e finito alle 16:30.

#### File prodotti

| File | Cosa contiene |
|---|---|
| `beni_culturali_milano.csv` (18,3 MB, 30.721 righe, UTF-8) | una riga per scheda di Milano; colonne qui sotto |
| `controlli_completezza.txt` | tutti i conteggi di questa nota |
| `controllo_istituzioni.txt` | controllo: le istituzioni milanesi hanno schede fuori dall'elenco? |
| `work\conteggi_nazionali.json` | conteggi Italia per classe di bene |
| `work\tsv\` (6,9 GB, 97 file) | passaggio intermedio: solo i triple utili, riscrivibile in circa 10 minuti con `scripts\02_estrai_triple.py`; si puo' cancellare |
| `scripts\` | 01 scarico, 02 estrazione, 03 costruzione tabella, 04 controlli, 05 verifica istituzioni, 00 lancio automatico |
| `logs\` | log di scarico e di esecuzione, SHA-256 |

Colonne del CSV: `iri` (identificativo unico della scheda nel grafo, da usare come chiave), `id` (numero di catalogo generale, NON unico), `ambito`, `classe_bene`, `tipo_scheda`, `codice_catalogo` (ICCD...), `url_catalogo` (pagina della scheda), `titolo`, `tipo_oggetto`, `soggetto`, `autore`, `datazione`, `materia_tecnica`, `categoria_catalogazione`, `diritti` (proprieta' del bene, non licenza), `copertura_dc`, quattro colonne 0/1 per i criteri di Milano (`cov_milano`, `indirizzo_milano`, `loc_attuale_mi`, `loc_altra_mi`), `indirizzo_bene`, `localizzazione_attuale`, `altre_localizzazioni`, `istituzione`, `codice_sito`, `lat`, `long`, `ultimo_aggiornamento`, `ente_catalogatore` (codice, non nome).

##### Come ho deciso che una scheda e' "di Milano"

Il dump e' un grafo: la localizzazione e' una catena (bene -> localizzazione nel tempo -> luogo o sito -> indirizzo -> comune). Ho seguito la catena con lo script `03_milano.py` e salvato quattro criteri separati:

1. `cov_milano`: il campo riassuntivo `dc:coverage` e' esattamente "Milano (MI)" (27.459 schede in tutta Italia, `logs\milano3.log`).
2. `indirizzo_milano`: l'indirizzo del bene (`hasCulturalPropertyAddress`) ha `clv:hasCity` = `City/milano`. Si usa il **comune** (City), non la provincia: i comuni della provincia di Milano (Sesto San Giovanni, Rho...) restano fuori.
3. `loc_attuale_mi`: la localizzazione fisica attuale (`CurrentPhysicalLocation`) porta a un indirizzo del Comune di Milano (15.788 schede).
4. `loc_altra_mi`: una localizzazione di altro tipo (precedente, ritrovamento, fabbricazione...) porta a Milano, sia da luoghi (`Feature`) sia da siti (`Site`).

`sede_milano` = almeno uno tra 1, 2, 3. Nei dati i tre criteri coincidono quasi sempre: tutte le schede con criterio 1 hanno anche il 2, e tutte quelle con criterio 3 hanno anche 1 e 2 (`controlli_completezza.txt`, righe "di cui ...").

Controllo "oggetti in musei milanesi ma venuti da fuori": `controllo_istituzioni.txt` mostra che le istituzioni milanesi (Brera, Castello Sforzesco, Poldi Pezzoli, Bertarelli, Villa Necchi, ecc.) hanno tutte le loro schede dentro l'elenco (fuori = 0). Le uniche eccezioni sono istituzioni che hanno sedi in piu' citta': Archivio Franca Rame Dario Fo (764 a Milano, 170 a Verona), Pinacoteca Civica Alberto Martini (261 a Milano, 216 a Oderzo). Quelle fuori Milano sono giustamente escluse.

#### Conteggi (campo `tipo_scheda`, solo `sede_milano`, 27.459)

Il tipo di scheda e' preso dal nome della scheda collegata (`CatalogueRecordOA`, `...D`, ecc.) in `dc:source`; nelle 30.721 righe non e' mai vuoto.

| Tipo | Schede | | Tipo | Schede |
|---|---|---|---|---|
| OA (opere d'arte) | 17.292 | | OAC | 166 |
| D (disegni) | 4.464 | | MA | 38 |
| RA (reperti archeologici) | 2.204 | | F (fotografie) | 36 |
| S (stampe) | 1.578 | | NU (numismatica) | 16 |
| PST (strumenti scientifici) | 788 | | CA | 11 |
| A (architettura) | 665 | | PG | 2 |
| BDM (demoetnoantropologici) | 199 | | | |

Fonte: `controlli_completezza.txt`, sezione "SOLO sede_milano: PER TIPO DI SCHEDA". Il totale 27.459 e' la somma. Le sigle sono quelle delle schede ICCD: disegni `D` e stampe `S` sono schede a parte rispetto a OA.

Per classe del bene (percorso nell'IRI): HistoricOrArtisticProperty 23.500, ArchaeologicalProperty 2.253, ScientificOrTechnologicalHeritage 788, ArchitecturalOrLandscapeHeritage 667, DemoEthnoAnthropologicalHeritage 199, PhotographicHeritage 36, NumismaticProperty 16. (`controlli_completezza.txt`, sezione "SOLO sede_milano: PER CLASSE DEL BENE").

##### Primi 20 detentori (campo `istituzione`, `sede_milano`)

| Istituzione | Schede |
|---|---|
| `CulturalInstituteOrSite/DBunicoCG106788` (nome non presente nel dump) | 3.195 |
| Raccolte storiche dell'Accademia di Brera | 1.593 |
| Civica Raccolta delle Stampe "Achille Bertarelli" | 1.256 |
| Raccolte Grafiche e Fotografiche del Castello Sforzesco | 1.137 |
| Raccolte Artistiche del Castello Sforzesco | 1.081 |
| Museo Poldi Pezzoli | 1.076 |
| Museo Archeologico | 636 |
| Villa Necchi Campiglio | 633 |
| Museo Teatrale alla Scala, medagliere Eisner von Eisenhof Angelo | 322 |
| Collezione Istituto dei Ciechi di Milano | 236 |
| Collezione Torno | 211 |
| Soprintendenza Archeologica | 206 |
| Museo Teatrale alla Scala | 93 |
| Polo del Novecento e Arte Contemporanea | 84 |
| `CulturalInstituteOrSite/ICCD_CG_7658429273461` (senza nome) | 67 |
| Pinacoteca di Brera Archivio Cagnola | 19 |
| Fondo Alfredo Coppola, scatola 2 | 11 |
| Pinacoteca di Brera Collezione Vitali | 5 |
| Collezione dell'Accademia di Belle Arti di Brera | 3 |
| Universita' degli Studi di Milano | 2 |

Fonte: `controlli_completezza.txt`, sezione "SOLO sede_milano: PRIMI 20 ISTITUZIONI". Attenzione: il nome e' il campo `istituzione`, una stessa raccolta puo' comparire con identificatori diversi, quindi alcune righe vanno unite.

##### Campi mancanti (`sede_milano`, 27.459 schede)

| Campo | Mancano | % |
|---|---|---|
| titolo (`dc:title`) | 0 | 0,0 |
| datazione (`dc:date`) | 1.543 | 5,6 |
| autore (`dc:creator`/`pico:author`) | 14.565 | 53,0 |
| soggetto | 183 | 0,7 |
| materia/tecnica | 732 | 2,7 |
| localizzazione fisica attuale (`CurrentPhysicalLocation`) | 11.671 | 42,5 |
| coordinate (lat/long) | 14.265 | 52,0 |
| istituzione detentrice | 15.587 | 56,8 |
| link alla pagina del catalogo | 0 | 0,0 |

Fonte: `controlli_completezza.txt`, sezione "SOLO sede_milano: CAMPI MANCANTI". "Autore mancante" e' normale: molti beni (reperti, architetture, stampe anonime) non hanno autore.

#### Licenza (cosa so e cosa no)

Trovati tre testi diversi:

1. **Pagina del catalogo** (`catalogo.cultura.gov.it`, letta solo tramite un motore di ricerca perche' il sito e' dietro il controllo anti-bot): "LICENZA METADATI CC-BY 4.0". Cioe' i metadati delle schede sono attribuzione semplice.
2. **Zenodo** (ArCo Knowledge Graph v1.0 2019 e v0.1 2020, record 3242580 e 3872004): licenza **CC BY-SA 4.0**. Un articolo del 2024 (GARR) dice lo stesso del nodo di grafo costruito sul dataset ICCD. La pagina del singolo record sul sito lodview dell'ICCD risulta anch'essa CC BY-SA 4.0, con "eccezioni".
3. **Ontologia ArCo** (file `arco.owl` nel repository GitHub, ultima modifica 2023-12-01 = data del dump): `dct:license` CC BY 4.0.

Il dump 2.0 in se' non contiene dichiarazioni di licenza (ho cercato "licen" e "creativecommons" nelle parti 0 e 3: nessun triple di licenza, solo parole italiane nei testi).

Quindi la sintesi onesta e': **metadati CC BY 4.0 secondo il catalogo; CC BY-SA 4.0 secondo la pubblicazione ArCo su Zenodo e sul sito ICCD**. Non l'ho risolto. Le immagini possono avere condizioni diverse (non le abbiamo scaricate; la colonna immagine non e' nel CSV).

Ripubblicare nel repo pubblico: i dati sono aperti e riusabili con **citazione della fonte** (ICCD - Catalogo generale dei beni culturali, ArCo). Per stare sul sicuro conviene ripubblicare **solo il CSV derivato** (non i 14 GB di grezzi), dichiarare **CC BY-SA 4.0** (la piu' restrittiva tra le due, compatibile con la CC BY) e linkare le pagine originali. Il testo preciso della licenza va confermato dall'ICCD (indirizzo indicato dal sito del Ministero: redazione.mic@cultura.gov.it) o aprendo a mano la pagina "Termini d'uso" del catalogo in un browser. **Questa decisione resta al coordinatore.**

#### Trappole dei dati (tutte verificate)

1. **Gli indirizzi sono quasi sempre solo "Milano".** Tra le `sede_milano`, 12.845 + 10.456 + 2.158 + 199 hanno un indirizzo del bene fatto solo da "Italia, Lombardia, MI, Milano" (varianti di maiuscole); solo 1.745 contengono una via o piazza (`indirizzo_bene`, ricerca di via/piazza/corso). La piazza Castello (Castello Sforzesco) da sola vale 1.141 schede. Quindi niente mappa dettagliata dai soli indirizzi: gli indirizzi precisi sono nelle istituzioni, che nel dump hanno solo il nome (e a volte neppure quello).
2. **Il numero di catalogo `id` non e' unico**: 4.366 righe condividono l'`id` con un'altra (esempio: `0100127418-2`, `-21`, `-23`, `-24` sono parti dello stesso bene, tutte con `id` 0100127418). La chiave giusta e' `iri` (zero duplicati) oppure `codice_catalogo`/`url_catalogo` (zero duplicati).
3. **Il dump ha moltissime righe doppie**: 966.591.725 righe lette, ma dopo avere tolto le doppie nei triple che ci servono ne restano 83.583.345 (circa 850.000 per parte; somma della terza colonna di `logs/estrazione2.log`). Lo stesso fatto e' ripetuto decine di volte, quindi non si possono contare le righe grezze.
4. **Un bene e' sparso su piu' parti del dump**: i triple di una scheda stanno in file diversi. Non basta cercare "Milano" in una parte: serve leggere tutte le 97 e unire.
5. **`dc:coverage` e `localizzazione fisica attuale` non coincidono**: 11.671 schede `sede_milano` hanno `dc:coverage` Milano ma nessuna localizzazione attuale che arrivi a un indirizzo di Milano. Tutte e 11.671 hanno invece un "sito" con un codice numerico (colonna `codice_sito`) che nel dump non ha nome ne' indirizzo. Per questo ho usato `dc:coverage`+indirizzo come criterio principale e non la sola localizzazione.
6. **Istituzione senza nome**: 3.195 schede (la voce piu' grande) hanno come istituzione solo `CulturalInstituteOrSite/DBunicoCG106788`, senza etichetta nel dump. Sono 2.863 dipinti OA e 332 disegni D (ad esempio Hayez, Voghera), catalogati dall'ente `033c02867cc5...`: probabilmente raccolta di Brera, ma e' una mia ipotesi, non scritta nel dump. Idem `ICCD_CG_7658429273461` (67). In totale il 56,8% delle `sede_milano` non ha istituzione.
7. **Coordinate con latitudine e longitudine scambiate**: su 13.194 schede con coordinate, 2 sono fuori dal rettangolo di Milano perche' invertite (es. scheda 0300101865 Palazzo Gallarati Scotti: lat 9,19 e long 45,47). Le altre 13.192 cadono nel rettangolo 45,38-45,54 N / 9,04-9,28 E.
8. **Ente catalogatore e istituzioni: solo codici/hash** (`ente_catalogatore` e' un codice di 32 caratteri); i nomi stanno in altre parti del grafo che non ho estratto. Il piu' frequente (19.287 schede) ha come nome, nelle schede che ho visto a campione, la Soprintendenza per i beni storici artistici ed etnoantropologici per le province di Milano e di altre (scheda 0300004394).
9. **Titoli con aggiunte tra parentesi**: il titolo `dc:title` include la forma della catalogazione, es. "dipinto (opera isolata)", "capitello composito (serie)", oppure frasi molto lunghe. Per i nomi puliti usare `tipo_oggetto` e `categoria_catalogazione`.
10. **Tipo scheda `D`, `S`, `OAC`**: in ArCo sono tipi diversi da OA; se si vuole "opere d'arte" nel senso comune vanno sommati OA, D, S (circa 23.300). Decisione per la fase 2.
11. **Il sito DNS `dati.beniculturali.it` e' sparito**: tutti i link di vecchi articoli e README (`dati.beniculturali.it/arco`, `.../sparql`) sono morti. Nel dump restano migliaia di URI `http://dati.beniculturali.it/iccd/cf/resource/CulturalInstituteOrSite/<numero>` che non portano piu' a nulla.
12. **Link di catalogo**: `url_catalogo` e' del tipo `http://www.catalogo.beniculturali.it/sigecSSU_FE/dettaglioScheda.action?keycode=ICCD...` (indirizzo vecchio, per ora il nome esiste ancora nel DNS ma e' dietro il controllo anti-bot). Il nuovo sito e' `catalogo.cultura.gov.it`; il formato dei nuovi indirizzi di scheda non e' verificato.
13. **Le 3.262 `solo_luogo_collegato` sono beni di altre citta'**: per tipo sono OA 1.447, D 1.407, F 237, S 74, BDM 62, PST 16, RA 14, altri 5. Le fotografie (F) sono 237 di questo gruppo contro 36 di `sede_milano`: Milano e' spesso solo il luogo della ripresa. Non contarle come patrimonio "di Milano".
14. **Aggiornamento**: il dump e' del 2023-12-01 ma le schede sono state aggiornate l'ultima volta nel 2022 o 2023 (colonna `ultimo_aggiornamento`). Il catalogo di oggi ha certamente piu' schede.

#### Cosa non ho potuto fare

- Nessun accesso all'endpoint SPARQL (non esiste piu' nel DNS) e nessun download diretto dal catalogo (controllo anti-bot Anubis, non aggirato). Quindi non so quante schede di Milano ci sono oggi nel catalogo vivo, solo nel dump di fine 2023. Se serve il dato piu' recente, un essere umano puo' aprire `catalogo.cultura.gov.it` nel browser, oppure scrivere a redazione.mic@cultura.gov.it chiedendo un dump piu' nuovo.
- Nessun conteggio per Milano delle versioni vecchie del grafo (non scaricate).
- Nessun nome per gli enti catalogatori e per alcuni istituti (mancano nel dump).
- Nessuna immagine scaricata (come richiesto).
- Nessun account creato; nessun sito ha chiesto registrazione.
- Nessun git, nessuna pubblicazione.

#### Come rifare tutto

```
bash scripts/01_download_arco20.sh raw/arco-2.0
python -I scripts/02_estrai_triple.py raw/arco-2.0 work/tsv 8 logs/download.log
python -I scripts/03_milano.py work/tsv beni_culturali_milano.csv work/conteggi_nazionali.json
python -I scripts/04_controlli.py beni_culturali_milano.csv work/conteggi_nazionali.json controlli_completezza.txt
python -I scripts/05_verifica_istituzioni.py work/tsv beni_culturali_milano.csv controllo_istituzioni.txt
```

Tempi: scarico circa 66 minuti, estrazione circa 10 minuti, tabella Milano circa 10 minuti, 7-8 GB di RAM al massimo.

### Fase 2 — tabella pulita e pagina (2026-10-29)

- `beni-culturali/pulito/beni_milano.csv`: 30.721 righe, chiave `iri` (l'`id` non è unico). Trappole in `pulito/problemi.md` (34).
- **Completezza** (27.459 schede con sede a Milano):
  - autore indicato nel 47,0%;
  - datazione nel 94,4%;
  - ente che le conserva nel 31,4%;
  - luogo più preciso di "Milano" nel 21,7%;
  - coordinate dentro il Comune nel 48,0% (13.193 schede in 769 punti).
- **Correzioni**: 2 coordinate con latitudine e longitudine scambiate, corrette; una (Cascina Mirabello) cade fuori dal Comune e non è sulla mappa.
- **Da verificare**:
  - Le 3.195 schede senza ente hanno tutte le coordinate di Brera; restano con l'ente "non indicata".
  - Link alle schede (`https://catalogo.beniculturali.it/detail/<Classe>/<codice>`): **verificati da Davide il 29/10 alle 21:36**. Il link di prova (HistoricOrArtisticProperty/0100106854) apre la scheda giusta: "Circoncisione di Gesù Bambino", dipinto di Benvenuti Giovanni Battista detto l'Ortolano.
- Pagina `docs/beni-culturali/`; dati derivati CC BY-SA 4.0 con attribuzione a ICCD (ArCo 2.0).

## 4. Elezioni milanesi

- **Fonti:** portale open data del Comune di Milano (dati.comune.milano.it, CKAN): 328 dataset elettorali, 658 file pubblicati.
- **Data di scarico:** 2026-10-29.
- **Licenze:** tutti i dataset CC BY (grezzo ripubblicabile citando il Comune di Milano; attenzione ai dataset "dati ufficiosi").
- **Trappole dei dati:** 18 trappole, elencate più sotto nella sezione "6. Trappole dei dati (materiale per la rubrica)".

### Fase 1 — scarico (2026-10-29)

**Elezioni milanesi per sezione — note di fase 1 (solo scarico)**

Data di scarico: **2026-10-29**. Nessuna analisi, nessuna pulizia, nessun git, niente pubblicato.
Fonte: portale open data del Comune di Milano, `https://dati.comune.milano.it` (CKAN).

Dove non è scritto altro, "file X, campo Y" si riferisce ai file in questa cartella:
`inventario_dataset.csv` (un riga per dataset), `inventario_risorse.csv` (una riga per file pubblicato),
e a `meta\*.csv` (controlli). I dati grezzi sono in `raw\<nome-dataset>\` (il nome è tagliato a 80 caratteri).

#### 1. Domande fatte all'API (nessuna pagina web guardata)

Tutte con `GET https://dati.comune.milano.it/api/3/action/...` (script `scripts\01_search.py`, pausa di 1 secondo tra le richieste):

- `package_search?q=elezioni&rows=1000` → 337 risultati (campo `result.count`). Stessa cosa con
  `q=referendum` (106), `voti` (271), `sezioni` (384), `elettorale` (331), `sezione elettorale` (327),
  `politiche` (97), `europee` (215), `regionali` (103), `affluenza` (5), `comunali` (325), `municipali` (19),
  `seggi` (5), `plessi` (143). Il motore cerca parole anche vicine e non solo esatte, quindi i conteggi sono gonfiati.
  Le 14 ricerche insieme danno 1.003 dataset diversi (`meta\all_search.json`).
- `group_list` → 13 gruppi tematici, nessuno è "elezioni" (le elezioni stanno in `gove` = governo).
- `tag_list?query=elezion` → 47 tag, uno per elezione (es. `elezioni_comunali_2021`, `elezioni_politiche_2022`); `tag_list?query=vot` → solo `sede_votazione`.
- `package_list` → 2.611 nomi in tutto il portale (`meta\package_list.json`). Controllo di completezza: ho cercato nei
  nomi le parole elez, referend, elett, plessi, affluen, votaz, voti, seggi, sedi, collegi: **nessun dataset elettorale
  manca** rispetto a quelli già trovati (gli altri nomi trovati sono fuori tema: sedi dei municipi, energia elettrica, ecc.).
- `organization_list?all_fields=true` → **errore 500 del server** (non risolto, ma inutile: tutto è dell'organizzazione `comunedimilano`).

Filtro per tenere solo i dataset elettorali (script `scripts\02_inventory.py`): titolo con elezion/referendum/elettoral/elettori,
tolti Censimento, Prezzi al consumo, Votazioni del Consiglio comunale, ecc. Risultato: **328 dataset, 658 file pubblicati**.

#### 2. Inventario in sintesi

Tipo di dato (campo `kind` in `inventario_dataset.csv`), numero di dataset, MB scaricati, righe totali nei CSV:

| tipo | dataset | MB | righe |
|---|---|---|---|
| risultati_sezione (votanti, validi, nulli per sezione) | 153 | 7,76 | 241.535 |
| riepilogo_sezione (come sopra, nome usato nel 2021) | 4 | 0,36 | 4.992 |
| voti_lista_sezione (voti a liste/candidati per sezione) | 83 | 24,47 | 1.673.768 |
| stradario_civici_sezioni (via+civico → sezione) | 33 | 26,36 | 1.701.659 |
| sezioni_sedi (sezione → indirizzo del seggio) | 29 | 1,13 | 36.249 |
| indirizzi_plessi (scuole usate come seggi) | 9 | 0,35 | 3.636 |
| elettori (iscritti per sezione 2016 e 2019; serie semestrale) | 3 | 0,10 | 2.569 |
| affluenza (2021, per municipio e per ora) | 5 | 0,03 | 440 |
| candidati_liste (2021) | 3 | 0,09 | 1.229 |
| seggi_accessibili (senza barriere) | 3 | 0,01 | 250 |
| collegi_geo (confini dei collegi 2018, 2022) | 2 | 0,89 | — |
| visualizzatore_html (banca dati interattiva SIEL) | 1 | — | — |
| **totale** | **328** | **61,56** | |

- Licenza: **tutti i 328 dataset sono `license_id = cc-by`** ("Creative Commons Attribution", campo `license` in `inventario_dataset.csv`).
  A livello di file: 652 file dichiarano CC BY 4.0 (`license_type` = A21_CCBY40), 6 file CC BY 3.0 IT (A23_CCBY30IT): sono i file del dataset ds1993 (collegi 2022).
  Titolare: Comune di Milano, "Unità Servizi Statistici" (campi `holder_name`, `maintainer`). Frequenza di aggiornamento: quasi tutti `NEVER`.
- **I dati grezzi si possono ripubblicare**, citando la fonte (CC BY: attribuzione obbligatoria). Attenzione:
  (a) alcuni dataset sono marcati "dati ufficiosi" nel titolo (Politiche 2018 e 2022, Regionali 2023): citare la cosa;
  (b) il dataset ds504 (collegi 2018) cita come fonte il Servizio Studi di Camera e Senato: non scaricato, licenza da verificare se servirà.
- Date dei metadati: i dataset sono stati creati tra 2017-11-16 e 2026-03-25 (`metadata_created`); 327 su 328 risultano modificati il 2026-05-08 (`metadata_modified`) — è una data di migrazione del portale, non una correzione dei dati.
- Nessuna richiesta di registrazione o account incontrata. Tutti i file scaricati senza login.

##### Cosa è stato scaricato

- 330 file tentati, **329 scaricati**: 182 ZIP (ognuno contiene un CSV) + 145 CSV diretti + 2 GeoJSON (collegi 2022). Registro in `meta\download_log.csv` (con SHA-256).
- Gli ZIP sono stati aperti in `raw\<dataset>\unzipped_<nome>\`; il file ZIP originale resta accanto.
- **Non scaricati di proposito**: 327 file JSON, copie degli stessi CSV (campo `format` = JSON in `inventario_risorse.csv`; 750,8 MB dichiarati nel campo `size_bytes`).
- Dimensione su disco di `raw\`: 257,9 MB (511 file): 14,6 MB di ZIP, 242,4 MB di CSV (327 file, 3.666.332 righe in tutto, campo `rows` di `meta\profilo_csv.csv`).
- **Bloccato**: ds504 "Collegi elettorali 2018" ha come unico file un link a `geoportale.comune.milano.it/ATOM/SIT/...xml` (campo `url`): il nome del sito non si risolve dal mio computer (errore DNS). Non scaricato. La cartella vuota è stata tolta.
- ds23 "banca dati interattiva" è solo un link a `https://siel.comune.milano.it/` (pagina con moduli, risponde 200, senza registrazione). Il testo del dataset dice: risultati ufficiali 1979 → oggi, a livelli "comune, collegi sub-comunali, zone di decentramento, sezioni". Non l'ho esplorata né scaricata; potrebbe servire in fase 2 per controllare i numeri.

#### 3. Tabella di completezza

Per ogni tipo di elezione: quali tornate sono presenti nei dataset "risultati" + "voti di lista" (quasi sempre in coppia: tutti gli 83 dataset "voti" hanno il corrispondente "risultati", con lo stesso numero di sezioni; confronto fatto sui campi `sezioni_distinte`).
Gli anni vengono dal titolo e dal campo `Sessione`.

| tipo | presenti (anno) | mancano / note |
|---|---|---|
| Comunali (Consiglio) | 1980, 1985, 1990, 1993, 1997, 2001, 2006, 2011, 2016, 2021 | — (21 dataset risultati) |
| Comunali (Sindaco) | 1993, 1997, 2001, 2006, 2011, 2016, 2021 | — |
| Ballottaggio sindaco | 1993, 1997, 2011, 2016 | 2001, 2006, 2021 non servito (non risulta un ballottaggio: da verificare fuori portale) |
| Municipali (Presidente, Consiglio) | 2016, 2021 | prima del 2016 esistevano i Consigli di zona/circoscrizione |
| Circoscrizionali | 2011 (coalizioni + liste) | 1980–2006: nessun dataset (da verificare se si votavano) |
| Politiche, Camera | 1979, 1983, 1987, 1992, 1994 (maggioritario + proporzionale), 1996 (idem), 2001 (idem), 2006, 2008, 2013, 2018, 2022 | 2018 e 2022 solo "candidati nel collegio uninominale" e "liste nel collegio uninominale", dati ufficiosi |
| Politiche, Senato | 1996, 2001, 2006, 2008, 2013, 2018, 2022 | **1979, 1983, 1987, 1992, 1994: nessun dataset Senato** |
| Europee | 1979, 1984, 1989, 1994, 1999, 2004, 2009, 2014, 2019, 2024 | — (tutte) |
| Regionali | 1980, 1985, 1990, 1995, 2000, 2005, 2010, 2013, 2018, 2023 | — (tutte; "liste regionali" e "provinciali" separate dal 1995) |
| Provinciali | 2009 (presidente, consiglio, ballottaggio) | 1995, 1999, 2004 (probabilmente votate: nessun dataset) |
| Referendum nazionali/regionali | 1981 (5), 1985, 1987 (5), 1989 (consultivo), 1995 (12), 1997 (7), 1999, 2000 (7), 2001, 2003 (2), 2005 (4), 2006, 2009 (3), 2011 (4), 2016 (aprile e dicembre), 2017 (Lombardia), 2020, 2022 (5), 2025 (5), 2026 | **1990, 1991, 1993**: nessun dataset (probabilmente votati: da verificare) |
| Referendum cittadini di Milano | 2011 (5 quesiti, ds1426–ds1430) | — |
| Affluenza oraria | solo 2021 (ds1618–ds1622), per municipio, non per sezione | tutte le altre tornate: nessuna |
| Candidati e liste | solo 2021 (ds1615–ds1617) | tutte le altre |

Conti di controllo (campo `election_type` in `inventario_dataset.csv`): 157 dataset "risultati/riepilogo" = 74 referendum + 26 politiche + 21 comunali + 17 regionali + 10 europee + 4 municipali + 3 provinciali + 2 circoscrizionali.

**Dataset sulle sezioni (indirizzi, stradari) per anno**: ci sono per le tornate dal **2001** in poi (sedi + stradario: 13/5/2001, 7/10/2001, 12/6/2004, 3/4/2005, 12/6/2005, 9/4/2006, 28/5/2006, 25/6/2006, 13/4/2008, 6/6/2009, 21/6/2009, 28/3/2010, 15/5/2011, 12/6/2011, 24/2/2013, 25/5/2014, 17/4/2016, 5/6/2016, 4/12/2016, 22/10/2017, 4/3/2018, 26/5/2019, 2020, 2021, 2022, 12/2/2023, 8/6/2024, 8/6/2025, 22/3/2026; Politiche 2022 solo stradario + plessi). **Per le elezioni 1979–2000 non c'è nessun elenco di indirizzi dei seggi né stradario.**

#### 4. Le sezioni nel tempo (risposta alla domanda 3)

**Il numero cambia molto, la numerazione molto meno.**

Numero di sezioni con risultati (campo `sezioni_distinte` di `inventario_dataset.csv`, calcolato sul campo `Sezione` di ogni CSV; file `meta\sezioni_per_elezione.csv`):

| periodo | sezioni | esempi (file) |
|---|---|---|
| 1979–1990 | 2.157–2.160 (referendum 1981: 2.162) | ds1195 Politiche 1979: 2.157; ds1198 Comunali 1980: 2.160; ds1372 ref. 1981: 2.162; ds1206 Comunali 1990: 2.157 |
| 1992–1997 | 2.086–2.087 | ds1207 Politiche 1992: 2.087; ds1219 Comunali 1997: 2.086 |
| 1999 → | scende a circa 1.250 | ds1222 Europee 1999: 1.250 |
| 2001–2013 | 1.247–1.253 | ds1228 Comunali 2001: 1.251; ds1235 Comunali 2006: 1.253; ds1250 Politiche 2013: 1.250 |
| 2014–2024 | 1.247–1.248 | ds1255 Comunali 2016: 1.248; ds1624 Comunali 2021: 1.248; ds2746 Europee 2024: 1.248 |
| 2025 | 1.260 (1.249 normali + 11 speciali numerate 9001–9011) | ds2930 referendum 2025, campo `Sezione` |
| 2026 | 1.249 | ds2975 referendum 2026 |

- Conferma indipendente: il dataset **ds720** (serie semestrale del corpo elettorale, campo `TOTALE SEZIONI`, 74 righe dal 31/12/1988 al 31/12/2025) mostra lo stesso salto: 2.086 (giugno 1997) → 2.055 (dicembre 1997) → 1.949 (giugno 1998) → **1.250 (dicembre 1998)**; poi tra 1.247 e 1.254 fino a 1.249 a fine 2025.
- **La numerazione resta quella "vecchia"**: in tutti i file il numero di sezione va da 1 a **2.243** (campo `sez_max` di `meta\profilo_csv.csv`); dal 1999 mancano circa 1.000 numeri (buchi), cioè i numeri delle sezioni soppresse non sono stati riutilizzati. Fanno eccezione le 11 sezioni 9001–9011 del 2025.
- Confronto tra elezioni consecutive (`meta\stabilita_territorio.csv`): dal 2001 in poi gli stessi numeri sono quasi sempre gli stessi sezioni: da 2016 a 2018 identici 1.248 su 1.248; 2018→2021 1.247 in comune; 2021→2022 1.248. Tra due tornate vicine cambiano da 0 a 13 sezioni (es. 2024→2025: 13 nuove; 2025→2026: 11 tolte).
- **Il salto 1997 → 1999–2001 è un vero cambio di sistema**: 836 numeri spariscono (2.086 → 1.251) e il codice territoriale passa da 20 circoscrizioni a 9 zone: nel confronto 1997 → 2001 il codice coincide solo in 287 casi su 1.250 comuni (valore casuale, `meta\stabilita_territorio.csv`). Prima del 1999 il campo si chiama `Circoscrizione` (valori 1–20), dal 1999 `Zona` (1–9), dal 2016 `Municipio` (1–9). **Non si possono confrontare i territori a cavallo del 1999 senza una tabella di corrispondenza.**
- Dentro lo stesso periodo la zona/municipio di una sezione cambia pochissimo: 2001→2006 uguale in 1.241 su 1.245; 2006→2011 in 1.246 su 1.247; 2011→2016 in 1.245 su 1.245 (zona 1–9 → municipio 1–9, stessi numeri).
- **Lo stesso numero non è lo stesso posto**: confrontando l'indirizzo del seggio (testo senza punteggiatura, campo `INDIRIZZO_SEDE`/`Sede`) tra tornate in ordine di data, il seggio cambia per 0–18% delle sezioni a ogni giro (`meta\stabilita_sedi_consecutive.csv`; es. 2018→2019: 83,2% uguali; 2004→2005: 91,4%); **tra il 13/5/2001 e il 22/3/2026 solo 618 sezioni su 1.233 hanno lo stesso indirizzo scritto**. È un confronto di testo, quindi sovrastima i cambi (alcuni indirizzi sono solo scritti in modo diverso); per fase 2.
- **Corrispondenza ufficiale sezione → municipio/zona**: c'è, ed è dentro i file dei risultati (campo `Circoscrizione`/`Zona`/`Municipio`, 1 valore per sezione e per elezione). Copre tutte le tornate 1979–2026.
- **Corrispondenza ufficiale sezione → NIL (quartiere)**: **esiste in un solo dataset**, ds939 (stradario del referendum del 20-21/9/2020), che ha i campi `ID_NIL` e `NIL` accanto a `SEZIONE` e `MUNICIPIO` per ogni civico (51.323 righe, 1.238 sezioni, 89 NIL). Ma la corrispondenza è per **civico**, non per sezione: **345 sezioni su 1.238 contengono civici di più di un NIL (fino a 4)**, quindi serve una regola (es. NIL prevalente). Solo un riferimento: nessun dataset di sezione → NIL per le altre date. Non è stato costruito nessun abbinamento.
- **Sezione → indirizzo**: dal 2001 in poi con i dataset "sezioni e sedi"/"elenco delle sedi" (una riga per sezione, 1.247–1.260 righe, campo `SEZIONE`). Sezione → via/civico (tutti i civici serviti da una sezione) con gli stradari (33 dataset; il più grande ds505, Politiche 2018: 52.496 righe).
- **Non esiste nel portale un file con i confini (poligoni) delle sezioni elettorali.** Ci sono solo i collegi (ds1993, 2022; ds504, 2018, non scaricabile) e, in altri filoni del portale, i confini di NIL (`ds61_infogeo_nil_localizzazione_`), municipi (`ds379-infogeo-municipi-superficie`), sezioni di **censimento** 2011 e 2021 (`ds98_infogeo_sezioni_censimento_localizzazione_2011c`, `ds2845-...2021`) — che sono un'altra cosa.
- Attenzione al municipio della **sede**: in `ds2920` (referendum 2025) i campi `MUNICIPIO_SEZ` e `MUNICIPIO_SEDE` sono diversi per 96 sezioni su 1.260; in ds1609 (2021) e ds2742 (2024) `ZD_SEZ` ≠ `ZD_SEDE` per 99 e 96 sezioni su 1.248. Quindi **il municipio dell'indirizzo del seggio non è sempre quello della sezione**: usare il campo della sezione, non geocodificare l'indirizzo.

#### 5. Formati, codifiche, nomi di colonna (solo elenco, la pulizia è fase 2)

Fonte: `meta\profilo_csv.csv` (327 CSV; campi `encoding`, `delimiter`, `header`).

- Separatore `;` in 325 file; `,` in 2 (ds1621 affluenza 2021, ds2741 stradario Europee 2024).
- Codifica: 317 file UTF-8 (nessun BOM), **10 file in Windows-1252** (non UTF-8): ds1610, ds1617, ds1847, ds1848, ds1980, ds2175, ds2740, ds2747 (voti di lista Europee 2024), ds938, ds940.
- Fine riga `\r\n` in tutti.
- Intestazioni tra virgolette in 69 file (es. `"Sessione";"Elezione";...`).
- Nomi dei campi che cambiano per lo stesso concetto: territorio = `Circoscrizione` / `Zona` / `Municipio`; sezione = `Sezione` (285 file), `SEZIONE` (20), `Sezione Elettorale` (1); sede = `Sede` / `INDIRIZZO_SEDE` / `INDIRIZZO` / `UBICAZIONE`; stradario = `Via`/`DESCRIZIONE_VIA`/`INDIRIZZO_SEDE`, `Civico`/`CIVICO`/`Esponente Civico`.
- Colonne in più, secondo la tornata: `Nome_Elezione` (assente nei referendum con Sì/No), `CollCam/CollSen/CollPro` (presenti solo in parte dei file; assenti in alcuni file 2018–2023), `Si/No` (referendum), `Voti validi solo Candidato Sindaco` / `Presidente Municipio` / `Liste Regionali` / `Coalizioni` / `Voti solo candidato uninominale` / `Voti da ripartire tra le liste in coalizione`, `Di cui al solo candidato uninominale` (nei voti di lista).
- **28 intestazioni diverse** (togliendo le virgolette) tra i soli file "risultati/riepilogo" (19) e "voti di lista" (9 in aggiunta, alcune uguali) (campo `header` di `meta\profilo_csv.csv`).
- Formati data nel campo `Sessione`: `gg/mm/aaaa` in 246 file; `aaaa-mm-gg` in 26 (dal referendum 2020); date senza zeri (`15/6/2003`) negli stradari di referendum; vuoto in 41 file (sezioni e sedi 2021 ecc.); `2022-06-12` e codici `114`, `117` (vedi trappole).
- 41 file CSV senza campo di data (es. ds1609, ds1610, ds1614–ds1617; campo `dates` vuoto in `meta\profilo_csv.csv`).

#### 6. Trappole dei dati (materiale per la rubrica)

Ogni voce nomina file e campo.

1. **Il ballottaggio porta la data del primo turno.** ds1210 (Comunali 1993 ballottaggio): `Sessione` = 06/06/1993, ma il ballottaggio fu dopo; ds1247 (2011): `Sessione` = 15/05/2011, mentre il titolo di ds1111 dice "Ballottaggio del 29-30/5/2011"; ds1257 (2016): 05/06/2016, mentre ds1117 dice "Ballottaggio del 19/6/2016". I votanti sono diversi dal primo turno (ds1210: 827.953 contro 934.166 in ds1208, somma del campo `Votanti`), quindi i dati sono davvero del ballottaggio: sbagliata solo la data.
2. **Date sbagliate nel referendum 2025.** ds2931, ds2932, ds2933, ds2934: `Sessione` = `2022-06-12` (data del referendum 2022), mentre ds2930 ha 2025-06-08. I file si chiamano "20250608_Voti_E2" ma dentro la data è sbagliata.
3. **`Sessione` a volte non è una data.** ds1369 (referendum trivelle 17/4/2016): `Sessione` = `114`; ds1371 (referendum Lombardia 22/10/2017): `Sessione` = `117`. È un codice interno.
4. **Titolo tagliato.** ds1889: titolo "...Incandidabilità per reati non colposi: Risultati di Sez" (campo `title` del portale). Inoltre in molti titoli il carattere accentato è diventato `�` (es. "Unit�", "Indennit�", "Servit�", ds274, ds1377, ds1413...) già nei metadati del portale: non è un errore di scarico.
5. **Il file "Elettori" è a zero.** Nei 9 file ds1195, ds1196, ds1197, ds1198, ds1199, ds1200, ds1203, ds1204, ds1207 (Politiche 1979/83/87/92, Europee 1979/84/89, Regionali e Comunali 1980) il campo `Elettori` è 0 in tutte le righe (somma del campo = 0). Non si può calcolare l'affluenza.
6. **Elettori a zero in alcune sezioni, votanti > elettori in altre.** In quasi tutte le tornate dal 1985 in poi (esclusi i referendum 1981–1989, 1997 e 2017) ci sono da 2 a 24 sezioni con `Elettori` = 0 e da 4 a 39 con `Votanti` > `Elettori` (es. ds1624 Comunali 2021: 15 con elettori zero e 22 con votanti > elettori; `meta\controlli_coerenza_totali.csv`, campi `righe_elettori_zero`, `righe_votanti_gt_elettori`). Probabili sezioni ospedaliere/speciali (ds720 dichiara 24–31 sezioni ospedaliere): da verificare.
7. **Camera 1994 maggioritario: elettori diversi dal proporzionale.** ds1211: somma di `Elettori` 1.053.043 e ben 827 sezioni con votanti > elettori; ds1212 (stesso giorno, proporzionale): 1.183.474.
8. **`Votanti` a zero.** ds1216 (Senato 1996), ds1225 (Senato 2001), ds1240/ds1241/ds1242 (Provinciali 2009), ds1248/ds1249 (Circoscrizionali 2011): campo `Votanti` = 0 in tutte le righe (somma = 0).
9. **I conti non tornano.** In 39 dataset `Votanti` ≠ `Validi` + `Non validi` in molte righe (es. ds1209 Comunali 1993 Consiglio: 2.077 righe su 2.087; ds1220: 2.079 su 2.086; ds1396 caccia 1997: solo 4 righe; ds1216 e ds1225: tutte le righe, ma lì `Votanti` è 0). Elenco in `meta\controlli_coerenza_totali.csv`, campo `righe_votanti_ne_validi_piu_nonvalidi`. Nei referendum invece `Si` + `No` = `Validi` in tutte le righe di tutti i 74 dataset (campo `righe_si_piu_no_ne_validi` = 0).
10. **Sì/No con virgola decimale.** ds1369 e ds1371: campi `Si` e `No` scritti come `113,00` (testo con ",00"); negli altri referendum sono interi.
11. **Le 11 sezioni "9001–9011" del 2025.** ds2930–ds2934, ds2920: numeri fuori dalla numerazione (max 2.243), indirizzi `VIA S.VITTORE 35` (9001–9005) e `PZA ASCOLI GRAZIADIO ISAIA 2/A` (9006–9011), ciascuna con ~880–960 elettori e affluenza tra 82% e 92% (campi `Votanti`/`Elettori` di ds2930) mentre l'intera città è al 36,8% (354.138 / 961.877, somme degli stessi campi): probabilmente seggi per elettori fuori sede (ipotesi mia, da verificare). Contano nelle somme di `Elettori` del 2025 (961.877).
12. **Stesso giorno, numero di sezioni diverso tra file.** Politiche 2001 (13/5/2001): ds1225 (Senato) 1.247 sezioni, ds1226/ds1227 (Camera) e ds1228 (Comunali) 1.251 (campo `sezioni_distinte`). Dettaglio in `meta\sezioni_per_elezione.csv`.
13. **Il campo "CAP" dello stradario 2020 contiene solo le ultime 3 cifre** (es. `138` per 20138): ds939, campo `CAP` (valori 54–162).
14. **Il nome "Zona" cambia significato:** nei referendum 1985–1997 (ds1377–ds1402) la colonna `Zona` contiene le 20 circoscrizioni (1–20), dal 1999 le 9 zone; nei 5 referendum del 1981 (ds1372–ds1376) è vuota.
15. **Dati "ufficiosi".** Politiche 2018 (ds1188–ds1191, ds1260–ds1263), Politiche 2022 (ds1983–ds1990), Regionali 2023 (ds2204–ds2207): il titolo dice "dati ufficiosi", non ufficiali. Il portale non dice se sono stati sostituiti da quelli ufficiali.
16. **Metadati di migrazione.** 327 dataset su 328 hanno `metadata_modified` = 2026-05-08; non usarlo come data di aggiornamento reale.
17. **Il motore di ricerca del portale è impreciso**: `q=elezioni` restituisce 337 risultati (inclusi Censimento, Prezzi, ecc.); l'unico modo affidabile è filtrare per titolo e confrontare con `package_list`.
18. **Stesso campo, due scritture:** ds376 (elettori 2016) ha `INDIRIZZO SEDE` (con spazio), ds725 (elettori 2019) ha `INDIRIZZO_SEDE` (con underscore).

#### 7. File prodotti in questa cartella

- `NOTE.md` — questo file.
- `inventario_dataset.csv` — 328 righe, un dataset per riga (tipo, anno, righe, sezioni distinte, codifica, intestazione).
- `inventario_risorse.csv` — 658 righe, un file pubblicato per riga (url, formato, dimensione dichiarata, licenza).
- `raw\` — dati grezzi (257,9 MB, 511 file); `scripts\01_search.py … 06_master.py` — i programmi (vanno eseguiti con `python -I`).
- `meta\` — risposte grezze dell'API (`all_search.json`, `package_list.json`, `election_candidates.json`), `download_log.csv`, `profilo_csv.csv`,
  `controlli_coerenza_totali.csv`, `sezioni_per_elezione.csv`, `stabilita_territorio.csv`, `stabilita_sedi_consecutive.csv`.

#### 8. Per la fase 2 (promemoria, non fatto)

- Unificare nomi di colonna e codifiche; decidere come trattare ballottaggi (data) e sezioni 9001–9011.
- Tabella di corrispondenza circoscrizione (1–20) ↔ zona (1–9) per i confronti a cavallo del 1999.
- Sezione → NIL: partire da ds939 (per civico) e ripetere con gli altri stradari (ds1614, ds1862, ds2169, ds2741, ds2922, ds2973) per vedere se la sezione cambia NIL negli anni; poi decidere la regola per le 345 sezioni a cavallo.
- Valutare SIEL (ds23) per controllare i totali delle elezioni 1979–2000.
- 2026-10-29 sera — **Senato 1983-1994** aggiunto da Eligendo (i 6 collegi di Milano sommati; votanti di almeno 25 anni; nel 1994 le "liste" sono coalizioni): la serie del Senato ora va dal 1948 al 2022 senza buchi. Le 28 liste nuove sono state rivedute dal coordinatore: Polo delle Libertà nel Centrodestra, Progressisti nel Centrosinistra, Patto per l'Italia nel Centro. Il sito ha 167 elezioni.
- 2026-10-30 notte — **Elezioni per quartiere (NIL) dal 2016**:
  - 30 elezioni 2016-2026, con il legame ufficiale sezione-civico del 2020 (ds939); sezioni ritrovate tra il 98,2% e il 99,2%.
  - I voti di ogni sezione sono divisi tra i NIL in proporzione ai civici. La variante "NIL prevalente" differisce in media di 0,2 punti.
  - Prima del 2016 non si pubblica: il legame tiene solo per il 92-98% dei civici.
  - Esempi: comunali 2021, centrosinistra primo in tutti gli 88 NIL (dal 39% di Comasina al 61% di Porta Vigentina); europee 2024, destra prima in 6 NIL, tra cui Quarto Oggiaro (27%).

## 5. Qualità dell'aria, centralina per centralina

_Fonti, date di scarico, licenze, scelte, problemi. Cartella `aria/`._

### Fase 1 — scarico (2026-10-29)

**Aria, stazione per stazione: note sul download (fase 1)**

Scaricato il 29/10/2026. Nessuna analisi, nessuna pagina del sito. Cartella: `milano-in-dati\aria\`.
Script in `scripts\` (01 ricerca, 02 scarico Comune, 03 scarico ARPA, 04-07 inventari e confronto). Risultati in `out\`.

#### 1. Fonti scaricate

##### A. Comune di Milano, dati aperti (CKAN, dati.comune.milano.it)
- Ricerca: `package_search?q=Rilevazione qualità aria` (risultato salvato in `raw\ckan_search.json`).
- Cartella: `raw\comune\` (36 file, 6,5 MB in totale; l'elenco con URL e date è in `raw\comune\_manifest.json`).
- **Rilevazione qualità aria 2002-2026** (uno per anno, 25 file CSV, nomi `ds4xx_qaria_datoariagiornostazione_year-AAAA.csv` fino al 2020 e `qaria_datoariagiornostazione_<data>.csv` dal 2021). Colonne: `stazione_id;data;inquinante;valore`. Un valore al giorno per stazione e inquinante. Il file 2026 (`ds2969`, `qaria_datoariagiornostazione_2026-10-29.csv`) viene aggiornato ogni giorno: arriva fino al 28/10/2026.
- **Report qualità aria 2005-2024** (20 file, `*_reportariagiorno_*.csv`). Colonne: `data;descrizione;previsione;tendenza`. Sono bollettini scritti a parole (per esempio "Superamento del Valore Limite per il PM10"), non numeri. Fermi al 16/04/2024 (`qaria_reportariagiorno_2024-05-08.csv`, 74 righe). Per il 2025 e il 2026 non esiste il report.
- **Stazioni monitoraggio inquinanti** (`ds484`): `qaria_stazione.csv`, `qaria_stazione.geojson`, `qaria_stazione_shp.zip`. 9 stazioni, con coordinate, id Comune (`id_amat`), id ARPA (`id_arpa`), inizio e fine attività.
- **Valori rilevati per i principali inquinanti 2004-2023** (`ds573_inquinanti_aria.csv`, 4,6 KB): solo riassunti annuali (media annua PM10 e NO2, giorni di superamento PM10 e O3). Utile come controllo, non come dato.
- Licenza: CC-BY (campo `license_id` = `cc-by` in `raw\ckan_search.json`). I dati grezzi si possono ripubblicare citando la fonte (Comune di Milano).

##### B. ARPA Lombardia, dati.lombardia.it (Socrata)
- Registro stazioni: dataset `ib47-atvt` "Stazioni qualità dell'aria", 998 righe in tutta la Lombardia; salvato intero in `raw\arpa\ib47-atvt_stazioni_tutte.csv`. Le righe con `comune` = Milano sono 71 sensori su 9 stazioni. Esiste anche `9xaz-9vbz` (stazioni NRT, 222 righe): `raw\arpa\9xaz-9vbz_stazioni_NRT.csv`.
- Dati orari/giornalieri dei sensori, scaricati solo per i 71 sensori di Milano, un file per sensore in ognuna di queste cartelle (`raw\arpa\<dataset>\sensore_<id>.csv`; 424 MB in totale, 8.838.896 righe):
  - `evzn-32bs_fino1999` (Dati sensori aria fino al 1999): 134 MB, 2.792.469 righe
  - `cthp-zqrr_2000-2009`: 122 MB, 2.536.542 righe
  - `nr8w-tj77_2010-2017`: 97 MB, 2.026.524 righe
  - `g2hp-ar79_dal2018` (2018-2025): 63 MB, 1.302.209 righe
  - `nicp-bhqi_corrente` ("Dati sensori aria", 2026): 9 MB, 180.936 righe
  - `ykhg-b8rs_NRT` (ultimi giorni, in tempo quasi reale): 1 MB, 216 righe. Sono doppioni degli ultimi giorni di `nicp-bhqi`.
- Colonne dati: `idsensore, data, valore, stato, idoperatore`. Colonne registro: `idsensore, nometiposensore, unitamisura, idstazione, nomestazione, quota, provincia, comune, storico, datastart, datastop, utm_nord, utm_est, lat, lng`.
- Licenza: CC0 (Creative Commons 1.0 Universal, dedica al pubblico dominio), attribuzione ARPA Lombardia (dai metadati Socrata `api/views/<id>.json`, campi `license` e `attribution`). Si possono ripubblicare i dati grezzi.
- Nessuna registrazione, nessun accesso, nessuna accettazione di licenza richiesta, né per il Comune né per ARPA.

#### 2. Le stazioni (9) e come si corrispondono

Il Comune e ARPA usano **codici diversi**. Il legame va fatto a mano, con i nomi e le coordinate (distanza tra i due punti in metri, da `qaria_stazione.csv` e dal registro ARPA, campi lat/lng):

| Comune `id_amat` | Nome Comune | ARPA `idstazione` | Nome ARPA | Distanza |
|---|---|---|---|---|
| 1 | p.le Abbiategrasso | 549 | P.zza Abbiategrasso | 12 m |
| 2 | via Pascal * | 705 | Pascal Città Studi | **531 m** |
| 3 | viale Liguria | 539 | v.Liguria | 123 m |
| 4 | viale Marche | 501 | v.Marche | 8 m |
| 5 | Parco Lambro | 547 | Parco Lambro | 3 m |
| 6 | via Senato * | 548 | v.Senato | 36 m |
| 7 | Verziere | 528 | Verziere | 17 m |
| 8 | p.le Zavattari | 503 | P.zza Zavattari | 4 m |
| 9 | via Juvara | 502 | v.Juvara | 149 m |

Il campo `id_arpa` del Comune (126, 100, 107, 2, 124, 125, 85, 7, 7) **non coincide** con `idstazione` di ARPA, e il valore "7" è usato due volte (Zavattari e Juvara). Non va usato per fare il collegamento. Le due stazioni col asterisco (Pascal, Senato) nel nome: il significato non è spiegato nei dati.

#### 3. Cosa c'è, stazione per stazione (inventario completo in file)
- `out\inventario_stazioni_inquinanti.csv`: per ogni stazione e inquinante, prima/ultima data e buchi, per ARPA e per il Comune insieme.
- `out\inventario_arpa.csv` (71 sensori: tipo, unità, prima/ultima data, passo, buco più lungo, stati) e `out\inventario_arpa_per_anno.csv` (valori validi per sensore e anno).
- `out\inventario_comune.csv` (63 coppie stazione-inquinante: righe, validi, vuoti, prima/ultima data, buco più lungo) e `out\inventario_comune_per_anno.csv`.
- `out\confronto_comune_arpa.csv`: confronto giorno per giorno.

Sintesi (da `inventario_comune.csv`, campi `prima`, `ultima`; da `inventario_arpa.csv`):
- Chiuse: Zavattari, Parco Lambro, Abbiategrasso (dati Comune fino al 31/08/2017 per NO2; ARPA registro `datastop` = 30/07/2018; i dati ARPA finiscono con il 2016). Juvara chiusa l'11/06/2007.
- Aperte oggi: Pascal (ARPA 705), Senato (548), Marche (501), Verziere (528), Liguria (539, ma il CO è spento dal 03/10/2023, `inventario_arpa.csv` sensore 5823).
- Inquinanti nel dato giornaliero del Comune: NO2, CO (CO_8h), PM10, PM25, O3, benzene (C6H6), SO2. In ARPA ci sono anche ossidi di azoto, Black Carbon, ammoniaca, metalli (arsenico, cadmio, nichel, piombo) e benzo(a)pirene, solo a Senato e Pascal.
- Il Comune non ha dati di SO2 dopo il 2007 tranne Pascal (SO2, `inventario_comune.csv`, stazione 2, fino al 28/10/2026); gli altri SO2 sono righe sempre vuote.
- Il NO2 ha la serie più lunga (ARPA: Marche dal 1980; Verziere dal 1988; Liguria dal 1991; Senato dal 1995; Pascal dal 2007). Il PM10 inizia a Juvara nel 1998 (ARPA sensore 6905), a Verziere nel 2001, a Senato nel 2007, a Pascal nel 2007, a Marche nel 2018.
- Il PM2.5: Juvara 2005-2007 (sensore 9874), Pascal dal 2007, Senato dal 2012, Marche dal 2021 (sensore 20529; il registro dice 2022, i dati partono dal 30/09/2021).

#### 4. Il Comune e ARPA si sovrappongono? Chi è più lungo?
**Sì, sono le stesse misure.** Il Comune pubblica un riassunto giornaliero dei dati ARPA. Confronto fatto su tutti i giorni in comune (`out\confronto_comune_arpa.csv`):
- **La data del Comune è il giorno dopo la misura.** Se spostiamo la data ARPA di un giorno avanti, il PM10 coincide nel 98-100% dei giorni (differenza entro ±1 µg/m³, colonna `uguali_1_mean`; per esempio stazione 6 PM10: 0,993, 4.740 giorni). Senza spostamento la coincidenza scende al 10%.
- **Cosa rappresenta il valore giornaliero del Comune** (trovato per confronto, non dichiarato nei metadati):
  - PM10 e PM2.5: media giornaliera (coincidenza 99%).
  - NO2 e O3: **massimo orario del giorno**, non la media (coincidenza entro il 5%: 94-99% per il NO2, 90-99% per l'O3; colonne `uguali_5pc_max`).
  - CO (`CO_8h`): massimo della media mobile su 8 ore (coincidenza 95-99%, colonna `uguali_1_max8h`).
  - Benzene e SO2: più vicini alla media giornaliera (benzene entro 1 µg/m³ nel 82-95% dei giorni; SO2 solo 60-70%, da verificare in fase 2).
- **Lunghezza**: ARPA è molto più lunga (NO2 dal 1977, SO2 dal 1971, polveri totali dal 1976, `inventario_arpa.csv`, campo `prima`; il Comune parte dal 2002) e ha il dato **orario**. Il Comune è più comodo (un valore al giorno già pronto) e **ha dati che ARPA non ha** in alcuni periodi (vedi trappole 9 e 10).
- Consiglio per la fase 2: ARPA per le serie lunghe, per l'orario e per i metalli; il Comune per riempire i buchi di ARPA (trappole 15 e 16), dopo aver riallineato la data e l'indicatore.

#### 5. Unità, medie, flag, codici di dato mancante
- Unità (campo `unitamisura` del registro ARPA): µg/m³ per tutto tranne CO (mg/m³) e metalli/benzo(a)pirene (ng/m³). Il Comune non scrive le unità nei file: CO_8h è in mg/m³ (valori 0-10), gli altri in µg/m³.
- ARPA: NO2, CO, SO2, O3, benzene, black carbon, ammoniaca, NOx sono **orari** (`inventario_arpa.csv`, `passo_mediano` = 0 days 01:00:00). PM10, PM2.5 e polveri totali sono **giornalieri** (passo 1 giorno). Metalli e benzo(a)pirene sono giornalieri a intervalli: passo mediano 3-6 giorni.
- ARPA: l'ora è "a fine ora": la prima riga di ogni anno è alle 01:00 e l'ultima è alle 00:00 del 1° gennaio dell'anno dopo. Per questo ogni sensore ha 1 riga isolata nel primo giorno dell'anno successivo. Per i PM la data è il giorno stesso alle 00:00.
- ARPA: codice di dato mancante **`-9999`** nel campo `valore` (380.679 righe su 8,8 milioni; sempre insieme a `stato` vuoto). `stato` vale `VA` (valido, 8.458.001 righe) oppure vuoto (380.895). `idoperatore` quasi sempre 1 (restano 51 righe con 39 e 29 con 10). Nessun altro valore negativo.
- Il Comune: dato mancante = **cella vuota** nel campo `valore`; nessun flag di validazione. Decimali con il punto. Valori 0 presenti in 45 righe (benzene, CO, PM10: da guardare in fase 2, possono essere dati sotto soglia).
- 22 righe ARPA hanno orari non tondi (per esempio 16:00:03).

#### 6. Trappole dei dati (non sono cambiamenti dell'aria)

**Cambi di stazione, strumento o posizione**
1. **Juvara è stata sostituita da Pascal.** Juvara (Comune 9 / ARPA 502) chiude l'11/06/2007 (`datastop` ARPA dei sensori NO2, PM10; campo `fine_operativita` Comune); Pascal (Comune 2 / ARPA 705) apre il 16/06/2007 (NO2) a circa 925 m (calcolato sulle coordinate ARPA). Nel Comune la stazione 2 inizia il 12/06/2007 (PM10) e il 17/06/2007 (NO2). Una linea "unica" Juvara+Pascal mescola due posti diversi.
2. **Le coordinate della stazione Pascal divergono di 531 m** tra Comune (45,4741 N; 9,2348 E, `qaria_stazione.csv`) e ARPA (45,4783 N; 9,2317 E). Per la mappa conviene usare ARPA.
3. **Chiusure**: Abbiategrasso (1), Parco Lambro (5), Zavattari (8) chiudono nel 2017 (Comune; NO2 fino al 31/08/2017, O3 e CO fino al 28/12/2017). Il registro ARPA dice 30/07/2018 per le stesse. I loro dati ARPA finiscono con l'anno 2016.
4. **Gli inquinanti si accendono e si spengono**: CO a Verziere fino al 04/07/2011; CO a Liguria fino al 03/10/2023; SO2 a Marche fino al 1999, a Liguria fino al 1999, a Verziere fino al 2004, a Abbiategrasso fino al 2003, a Zavattari fino al 2010; benzene a Senato dal 1999, a Zavattari dal 2000, a Marche e Pascal dal 12/09/2012; O3 a Parco Lambro fino al 01/01/2018 (registro ARPA).
5. **Doppioni di sensori per lo stesso inquinante** (cambio strumento): Black Carbon a Marche (29001 fino al 2015; 20455 dal 2020), a Senato (20005 fino al 2019; 20465 dal 2020), a Pascal (20004 dal 2013; 20581 dal 2023); ammoniaca a Pascal (20020 dal 2007; 20484 dal 2020). Il codice del sensore cambia quando cambia lo strumento: la serie va ricomposta a mano. Le polveri totali sospese (PTS) finiscono tra 1996 e 2013 e sono sostituite dal PM10.
6. **Il nome dello strumento per il PM10** è "PM10 (SM2005)" in tutte le stazioni (campo `nometiposensore`): i dati non dicono se il metodo di misura è cambiato nel tempo.
7. Le date di inizio nel registro ARPA non sempre coincidono con i dati: PM2.5 Marche registro 01/01/2022, dati dal 30/09/2021 (sensore 20529); NO2 Pascal registro 16/06/2007, prima riga 16/06/2007 (ok); ammoniaca Pascal 20020 registro 30/03/2007, dati dal 15/06/2007.

**Buchi e difetti nei file Comune** (da `out\inventario_comune.csv`, `_per_anno.csv`, e dai file annuali)
8. **Dal 2016 i file del Comune contengono solo i giorni da lunedì a venerdì** (nelle date): 229-242 giorni distinti all'anno (2016: 229; 2017: 236; 2018: 242). Fa eccezione il 2019, completo (365 giorni). Il 2020 ha 271 giorni. Sabato e domenica quasi assenti. Poiché la data è il giorno dopo la misura, probabilmente mancano le misure di venerdì e sabato (deduzione, non verificata). Le medie annuali vanno calcolate con questo avvertimento (per questo conviene usare ARPA, che ha tutti i giorni).
9. **2013: mancano 47 giorni** (`ds464`, 318 giorni distinti, ultimo 23/12/2013). 2014 e 2015 sono completi.
10. **Dal 2024 il Comune ha solo 5 stazioni** (2, 3, 4, 6, 7) e pochi giorni: 139 giorni nel 2024 (ultimo 24/12/2024), 99 nel 2025 (7/1-17/12/2025), 57 nel 2026 (10/2-28/10/2026). Il file 2024 e 2025 non è completo.
11. **Righe doppie con una cella vuota**: 56 coppie stazione-data-inquinante duplicate nei file del 2021, 2022 e 2025 (una riga col valore e una riga vuota). Se si legge il file senza eliminare i vuoti si contano giorni di troppo.
12. Righe di "stazione-inquinante" che non esistono davvero (per esempio la stazione 1 con O3, PM10) appaiono con una sola riga vuota: sono segnaposto, non misure.
13. Il valore del Comune non è lo stesso indicatore per tutti gli inquinanti (vedi sezione 4): non si può mettere NO2 del Comune (massimo orario) accanto a un NO2 medio ARPA.
14. Il file 2020 e 2019 sono stati ricaricati il 30/04/2021 (campo `last_modified` in `_manifest.json`), 2002-2013 il 29/04/2019: ci sono versioni diverse dello stesso anno, non verificate.

**Buchi nei file ARPA** (da `out\inventario_arpa_per_anno.csv`)
15. **Il dataset 2018-2025 (`g2hp-ar79`) manca di alcuni sensori attivi.** Benzene (Marche 17127, Pascal 17126), Black Carbon Pascal (20004) e ammoniaca Pascal (20020) **non hanno nessun dato nel 2018-2025**, pur avendone prima e dal 2026 (verificato anche con una richiesta diretta: `g2hp-ar79`, `nicp-bhqi`, `nr8w-tj77` per il sensore 17127). Marche PM10 (20429), PM2.5 (20529), Black Carbon (20455 e Senato 20465), ammoniaca (20484) **non hanno il 2025**. Per il benzene di Marche il Comune ha invece i dati (`inventario_comune.csv`, stazione 4, C6H6, 2012-2026).
16. **ARPA non ha il 2017 (e il 2018) per le stazioni chiuse nel 2017**: i dati di Zavattari, Parco Lambro, Abbiategrasso finiscono al 31/12/2016, mentre il Comune li ha fino all'agosto-dicembre 2017.
17. **Vecchi anni con anni incompleti** (inizio e chiusura): NO2 Juvara 2007 solo 3.857 ore (fino all'11/06); sensori con buchi di anni all'inizio (1977, 1979, 1986 NO2 Juvara).
18. **Buchi lunghi in singoli sensori**: i valori `max_buco_giorni` di `inventario_arpa.csv` arrivano a 2.922 giorni per i sensori citati al punto 15 e a 365 giorni per quelli recenti. NO2 di Marche ha un buco di 130 giorni; CO Senato 29 giorni (stesso campo).
19. **Una riga isolata al 1° gennaio dell'anno dopo** per ogni sensore (vedi sezione 5). In `inventario_arpa_per_anno.csv` sembra un anno con 1 dato: non è un buco.
20. **Sovrapposizioni tra archivi**: i dataset ARPA si sovrappongono sul confine (`nicp-bhqi` e `g2hp-ar79`, `ykhg-b8rs`): 17 righe duplicate per ogni sensore (`righe_duplicate_t` in `inventario_arpa.csv`). Vanno tolte prima di sommare.
21. Il dataset `nicp-bhqi` ("Dati sensori aria") si aggiorna ogni giorno e contiene solo l'anno in corso (2026): il conteggio righe cambia a ogni scarico.

#### 7. Cosa NON ho scaricato / limiti
- ARPA: solo i 71 sensori con `comune` = Milano. Non ho scaricato le stazioni vicine (Pioltello, Cinisello, Rho, Limito…) né le stime comunali (`ysm5-jwrn` e simili), né i dati meteo.
- Il file `out\_arpa_all.pkl` (535 MB) è stato cancellato; si rigenera con `python -I scripts\05_inventario_arpa.py raw\arpa out` (serve anche per rilanciare `scripts\06_confronto.py out`).
- Il confronto Comune-ARPA è fatto con tutti i giorni in comune ma non per ogni inquinante e per ogni anno a parte: i risultati per stazione sono in `out\confronto_comune_arpa.csv`.
- Non ho verificato le posizioni dei punti con fonti esterne né la causa dell'asterisco nei nomi "via Pascal *" e "via Senato *".
- Il significato esatto degli indicatori del Comune (max orario, max 8 ore) è dedotto dal confronto: da confermare con chi pubblica il dataset.

### Fase 2 — serie pulita e pagina (2026-10-29)

- File pulito `aria/pulito/aria_giornaliera.csv` (337.417 righe giornaliere, 1977-28/10/2026; ARPA prima, Comune solo dove ARPA manca, con la data spostata di -1 giorno); storia delle stazioni in `stazioni_storia.csv`; trappole in `aria/pulito/problemi.md` (23).
- Primi numeri (ARPA, CC0; nessuno è una stima di causa, mancano i dati meteo):
  - PM10 2021-25: Senato ha una media di 33,3 µg/m³, con 55,6 giorni l'anno sopra 50 (la UE ne ammette 35). Ricalcolato dal coordinatore: torna.
  - NO2 2021-25: Marche ha una media di 41,9, sopra il limite UE di 40 e 4,2 volte il valore OMS 2021.
  - Area C, 12 mesi prima e dopo il 16/1/2012: NO2 -16,9% a Senato e Verziere (le due centraline dentro Area C), -5,1% nelle altre di Milano, -6,7% fuori Milano. Negli altri anni lo stesso confronto per il centro va da -9,2% a +9,5%.
  - Lockdown 2020 contro 2017-19: NO2 -37,8% a Milano e -39,0% fuori Milano.
- **Controllo del coordinatore**: sul poligono ufficiale di Area C (`area-c/raw/ds51.../disciplina_aree.geojson`, tipo AREA_C) cadono dentro solo Senato e Verziere, come ipotizzato dall'agente.
- Scaricati anche NO2 e PM10 di 5 stazioni ARPA fuori Milano (Pioltello, Magenta, Sesto, Rho, Cinisello) come confronto: tutte le stazioni di Milano sono dentro Area B.
- Ipotesi da ricordare: un anno conta come valido se ha almeno il 75% dei giorni (la UE chiede il 90%).

## 6. Ingressi in Area C

_Fonti, date di scarico, licenze, scelte, problemi. Cartella `area-c/`._

### Fase 1 — scarico (2026-10-29)

**Area C (ingressi nel centro di Milano) - note sul download, fase 1**

Data del download: 29/10/2026. Nessuna analisi fatta: solo scaricamento e controllo dei file.
Tutto in `area-c\raw\` (558 MB, 185 file). Scripts in `area-c\scripts\`. Controlli in `area-c\verifica\`.

#### Fonte unica
Open data del Comune di Milano (CKAN): https://dati.comune.milano.it/api/3/action/package_search?q=area%20c
(ricerche fatte: area c, ecopass, area b, varchi, accessi, ztl, congestion, ingressi; il catalogo trovato e' in `raw\_catalogo\catalogo.json`).
Gestore dei dati: AMAT (Agenzia Mobilita' Ambiente Territorio). Licenza di tutti i 175 dataset scaricati: **CC-BY (Creative Commons Attribution)**.
Si possono ripubblicare anche i dati grezzi, citando "Comune di Milano / AMAT" come fonte.
Nessuna registrazione o clic di licenza richiesti. Nessun errore di download (`raw\_download_log.tsv`).

#### Cosa c'e' (tre serie diverse, con livelli di dettaglio diversi)

##### A. 01/01/2012 - 18/09/2016: serie "vecchia", solo aggregata (niente varchi)
- 5 anni x 7 tipi di tabella x 2 (giornaliere ds779-ds813, "orarie" ds814-ds848). I tipi: totale, per classe Euro, per categoria veicolo (persone, merci, bus, altro, NC), per autorizzati/non autorizzati, per residenti/non residenti, per alimentazione, per veicoli di servizio.
- File: `raw\ds779_...` ... `raw\ds848_...` (CSV; i JSON uguali non sono stati scaricati).
- Le tabelle "orarie" sono in realta' **a mezz'ora** (campo `data` + `timeIndex` 00:00, 00:30, ...; 48 righe al giorno). I giornalieri hanno `timeIndex` (data) e `totale`; il campo `areac` = 1 se Area C era attiva in quel momento.
- Controllo: per ogni anno la somma dei giornalieri `totale` e' identica alla somma delle mezz'ore `totale` (es. 2012: 46.601.227 transiti in entrambi).

##### B. 01/09/2016 - 31/12/2018: ds1085 (solo totale giornaliero)
- `raw\ds1085_area-c-accessi-giornalieri-2016-2018\ds1085_ingressi_areac_precedenti.csv`: 850 righe, campi `data_giorno`, `numero_transiti_giornalieri`.

##### C. 09/2016 - 11/2024: file mensili, a mezz'ora e PER VARCO
- 99 zip, uno per mese (ds862-ds896, ds899-ds958, ds1070-ds2885), da settembre 2016 a novembre 2024, mesi tutti presenti. Ognuno contiene un CSV con le colonne: `dataora, id_varco, esenti, moto, residenti, veicoli_servizio, categoria_euro, tipologia_alimentazione, categoria_veicolo, classe_areac, fap, areac, numero_transiti` (13 colonne, uguali in tutti i mesi). Una riga = una mezz'ora x un varco x una combinazione di caratteristiche del veicolo; `numero_transiti` = quanti passaggi. 0,6-1,6 milioni di righe al mese, 5-7 MB per zip.
- I codici dei campi sono decodificati in `raw\ds861_area-c-decodifica-dei-campi\ingressi_areac_decode.csv` (es. categoria_veicolo: 1 altro, 2 bus, 3 merci, 4 persone; classe_areac: 1 autorizzati, 2 ecologici, 3 paganti residenti, 4 paganti di servizio, 5 altri paganti, 6 moto; categoria_euro 0-7; tipologia_alimentazione 0-14).
- Posizione dei varchi: `raw\ds82_varchi-area-c\ingressi_areac_varchi.csv` (+ geojson e shapefile): 42 varchi, `id_amat` 57-98, nome, longitudine, latitudine. **I dati mensili si collegano ai varchi**: `id_varco` mensile = `id_amat` (verificato: tutti gli id coincidono).
- Orario: `dataora` e' ora locale con scostamento (+01 inverno, +02 estate); nel giorno del cambio d'ora di marzo 2024 ci sono 46 mezz'ore, come atteso.

##### D. Serie giornaliera ufficiale 2019-2024 (ds1072), due file
- `raw\ds1072_...\ingressi_areac_2019-2023_no_dic.csv`: 1781 righe, 01/01/2019 - 30/11/2023, solo totale (`numero_transiti_giornalieri`). Manca dicembre 2023 (da qui "no_dic").
- `raw\ds1072_...\ingressi_areac_2025-01-17.csv`: 305 righe, 01/12/2023 - 30/11/2024, con totale h24 e dettaglio autoveicoli / ciclomotori-moto, nelle fasce 7.30-19.30 (Area C attiva), 00.00-7.29 e 19.30-23.59.

##### E. Altri dataset utili (piccoli)
- `raw\ds959_varchi-areab`: varchi di Area B (188 righe: nome, stato, atto autorizzativo, coordinate; 149 attivi e sanzionanti, 22 in pre-esercizio, 17 da programmare). Aggiornato 07/11/2023. **Non ci sono dati di accessi Area B.**
- `raw\ds51_aree-pedonali-e-ztl`: poligoni di aree pedonali, ZTL, Area C e Area B (aggiornato 02/05/2023). La riga di Area C ha solo `val_inizio` 2000-01-01 e `val_fine` 2050-01-01: **valori segnaposto, non la vera data di inizio**. Nessuna ordinanza o tariffa e' indicata.
- **Ecopass (2008-2011): nessun dataset trovato** nel portale (ricerca "ecopass" = 0 risultati). Il primo anno disponibile e' il 2012.

#### Risposte alle domande della fase 1

**Granularita'.** Cambia negli anni. 2012 - 18/09/2016: totale per mezz'ora o per giorno, con spaccati per tipo di veicolo, ma senza varco. Dal 09/2016: mezz'ora x varco x caratteristiche del veicolo (file mensili). Serie ds1072 2019-2024: solo giornaliera.

**Copertura 2012 - 11/2024.**
- Serie A, giorni mancanti nei giornalieri: 2012 31/3 e 1/4 (2 giorni); 2014 6/2, 1/6 e 4-17/8 (16); 2015 dal 25/10 al 15/12 (52); 2016 dall'8/1 al 29/1 tranne il 28/1 (21). 2013 completo. Le tabelle "orarie" hanno gli stessi giorni vuoti (NaN o zero) piu' alcuni giorni a zero (es. 30/5/2015, 24/10/2015) e restano vuote dopo il 18/9/2016, anche se i file arrivano a fine anno.
- Dal 01/09/2016 i file mensili sono tutti presenti. Giorni senza nessun dato in nessuna serie: 27/01/2018, 29/07/2018, 20-26/12/2021, 25-31/12/2022 (16 giorni). La nota del dataset ds1072 dichiara solo gli ultimi due buchi (2021 e 2022).
- Nei file mensili mancano anche 27-31/01/2020, 17-23/02/2020, 20-26/06/2022, 13-19/11/2022, 19-25/02/2023, 21-27/05/2023: ci sono pero' nella serie giornaliera ds1072. Per avere una serie giornaliera completa vanno unite ds1085 + ds1072 + mensili.
- Il file ds1072 "nuovo" (12/2023-11/2024) manca di 61 giorni (2/5-1/6/2024 e 2-31/8/2024), presenti nei mensili.
- Dopo il 30/11/2024: **nulla**. Mancano tutto il 2025 e il 2026 (ds1072 aggiornato al 17/01/2025).

**Varchi.** 42 varchi (id 57-98) da 09/2016 a 05/2022. Da giugno 2022 i file mensili hanno 40 varchi: spariscono 87 (SANT'AGOSTINO) e 89 (OLIVETANI). Il file dei varchi li elenca ancora tutti e 42 (aggiornato 25/10/2026) e non dice quando sono stati tolti.

**Date di cambio delle regole.** Nessun dataset le elenca. Pagina ufficiale citata dai dataset: https://www.comune.milano.it/aree-tematiche/mobilita/area-c (non consultata). Da verificare con fonti ufficiali prima di usarle: avvio di Area C (gennaio 2012), eventuali cambi di tariffa e divieti per classe Euro.

#### Trappole dei dati
1. **Rottura di livello nel 2016.** Fino a fine 2015 la serie A ha una media di circa 130.000-140.000 transiti/giorno (campo `totale`; con agosto piu' basso). Da gennaio 2016 la stessa serie scende a circa 45.000 (tutte le categorie, anche merci e bus, calano di circa 3 volte). Nei 18 giorni in comune (1-18/9/2016) la serie A dice 43.179 al giorno in media contro 162.262 di ds1085. Non spiegato nei dataset: probabilmente conteggio parziale (pochi varchi o solo alcuni transiti) da gennaio a settembre 2016. **Non unire la serie A del 2016 al resto senza correggerla.**
2. Agosto e' ovunque molto basso (es. agosto 2012: 73.921 al giorno contro circa 137.000 dei mesi normali): e' reale, non un buco.
3. Le tabelle "orarie" sono a mezz'ora.
4. La somma dei mensili coincide con le serie giornaliere (rapporto 0,999-1,02; identico per il ds1072 nuovo). Scarti oltre l'1% in 6 giorni di ds1085 (dic 2017-mar 2018) e 23 giorni del ds1072 vecchio (soprattutto 2020). Vedi `verifica\` e script 04.
5. Formati diversi: nei mensili 2024 i numeri sono tra virgolette, nei mensili 2020 la data ha le barre (`2020/03/01`), negli altri i trattini; nei file mensili 2016-2018 `id_varco` e' senza virgolette.
6. Il ds1072 dice che "dall'anno 2024" c'e' il dettaglio auto/moto, ma la colonna `moto` esiste nei mensili da sempre. Il totale ds1072 comprende moto e ciclomotori.
7. File non scaricati di proposito: i JSON identici ai CSV dei dataset 2012-2016.
8. Il portale segna "ultima modifica" 08/05/2026 per quasi tutti i dataset, ma i dati finiscono nel 2024: la data di aggiornamento non indica nuovi dati.

#### File di controllo
`verifica\copertura_mensili.csv` (per mese: righe, giorni, varchi, transiti, giorni mancanti; le colonne `dt`, `n`, `day` non ci sono: la colonna `col` e' 16 perche' include 3 campi di servizio aggiunti dal controllo, il file originale ne ha 13), `verifica\varchi_per_mese.csv`, `verifica\giornaliero_da_mensili.csv` (totale, moto, auto per giorno sommando i varchi, 2016-2024).
Script: 01_catalogo.py (catalogo), 02_scarica.py (download, riprendibile), 03_verifica.py, 04_confronto_giornaliero.py.

### Fase 2 — serie pulita e pagina (2026-10-29)

- Serie giornaliera `area-c/pulito/ingressi_giornalieri.csv`: 3.013 giorni, dall'1/9/2016 al 30/11/2024 (ds1085 e ds1072, moto comprese), con le suddivisioni per tipo di veicolo, classe Euro e paganti. Ingressi per varco in `ingressi_varco_giorno.csv`. Trappole in `area-c/pulito/problemi.md`.
- **La serie 2012-2015 resta a parte**: nei 18 giorni in comune legge 43.179 ingressi al giorno contro 153.474 (rapporto 0,28; sulle sole auto 0,345, quasi uguale per tutte le categorie). Sembra contare circa un terzo delle auto e nessuna moto. Non è un sottoinsieme di varchi. Non è stata corretta; da chiedere ad AMAT.
- Primi numeri (feriali di settembre-novembre): 163.933 al giorno nel 2017, 163.981 nel 2019, 137.788 nel 2024 (-16%). Ad aprile 2020 40.072 contro 153.559 ad aprile 2019 (-74%). Il varco più usato è Turati, con 11.828 al giorno; il picco è alle 8:30 nel 2019 e alle 9:00 nel 2023.
- **Controllo del coordinatore**: ricalcolato sulla serie pulita, includendo i festivi: 163.165 nel 2019 e 136.985 nel 2024 (-16%), aprile 2020 -73%. Torna.
- **Altre trappole**:
  - Il campo `areac` resta a 1 anche durante le sospensioni Covid.
  - Le date di Covid e regole vengono dalla stampa (il sito del Comune risponde 403 ai programmi): sono "da verificare".
  - Non esiste un elenco aperto degli scioperi.
  - I varchi 87 e 89 spariscono dal 30/5/2022.
- **Per il legame con l'aria**: dentro Area C ci sono Senato e Verziere; nessuna centralina fuori Area C sta entro 1 km dal confine (Liguria e Juvara a circa 1,2 km).

### Legame con l'aria (filone 5) — 2026-10-29

- **Metodo**:
  - Differenze nello stesso giorno: NO2 dentro Area C (Senato, Verziere) meno fuori, cioè Marche, Liguria e Pascal più 5 centraline fuori Milano.
  - Solo feriali, dall'1/9/2016 al 30/11/2024.
  - Si tengono fermi giorno della settimana, mese, anno e meteo ARPA di Brera (vento, pioggia, temperatura).
  - Intervalli al 95%.
  - Dettagli in `area-c/legame_aria/RISULTATI.md`.
- **Risultato**:
  - Nessun legame stabile: 10.000 ingressi in più vanno con -0,08 µg/m³ [-0,71; +0,54] nella differenza dentro meno resto di Milano.
  - Gli esperimenti naturali non vanno nello stesso senso: agosto -2,3, lockdown stretto -8,2, Natale +1,5, seconda sospensione Covid +6,0.
  - Dal 2016 al 2024 gli ingressi calano di un quarto, ma la differenza resta piatta.
  - Prima e dopo il 16/1/2012: -17,5% dentro contro -4,2% nel resto di Milano. Su 13 altre coppie di anni, 5 mostrano cambi altrettanto grandi.
- **Cosa si può dire**: con queste stazioni non si vede un legame, e non si riesce a misurarlo; effetti fino a circa 0,5 µg/m³ ogni 10.000 ingressi non si vedrebbero. Non vuol dire che Area C non conti. La pagina lo dice così.

## 7. Bici contro auto contro mezzi

_Fonti, date di scarico, licenze, ipotesi, scelte, problemi. Cartella `bici-auto-mezzi/`._

### Fase 1 — scarico (2026-10-29)

**NOTE - filone 7: bici contro auto contro mezzi pubblici (fase 1, solo scarico)**

Scaricato il 29 ottobre 2026. Nessuna analisi fatta. Scripts in `scripts\`, dati in `raw\`.

#### 1. Rete stradale OpenStreetMap
- **Fonte**: estratto della Lombardia di openstreetmap.fr, `https://download.openstreetmap.fr/extracts/europe/italy/lombardia-latest.osm.pbf` (340 MB). Dati OSM aggiornati al **29/10/2026 ore 01:08 UTC** (file `lombardia.state.txt`, sequenza 7349062).
- **Perche' questa strada**: Overpass (tutti i server provati) rispondeva "pieno/timeout"; Geofabrik "nord-ovest" (594 MB, 28/10/2026) funzionava ma e' piu' grande. Nessun programma di ritaglio (osmium) sul PC, quindi ho scritto un ritagliatore in Python (`scripts\clip_pbf.py`, usa solo numpy).
- **Ritaglio**: rettangolo lat 45.350-45.572, lon 8.990-9.330 (Comune di Milano piu' circa 4 km intorno). File `raw\osm_milano\milano_buffer.osm.gz` (17,9 MB compresso, XML OSM standard, anche letto da molti programmi). Statistiche con `scripts\osm_stats.py`.
- **Contenuto** (conteggi dal file, tag `highway`, `oneway`, `maxspeed`, ecc.): 181.476 strade/percorsi con tag `highway` (73.376 footway, 33.415 service, 24.802 residential, 9.519 tertiary, 6.716 cycleway, 2.838 pedestrian, ecc.); 779.196 nodi; `oneway=yes` su 39.964 strade, `oneway:bicycle` su 939 (no=469, yes=467, -1=3); `maxspeed` su 18.433 strade; 4.072 semafori (`highway=traffic_signals`), 40.175 attraversamenti pedonali (`highway=crossing`), 3.426 stop, 4.524 dare-precedenza. Relazioni: 4.380 divieti di svolta (`type=restriction`), 61 itinerari (`route=bicycle`), 28 multipoligoni stradali.
- **Piste ciclabili**: `highway=cycleway` 6.716 strade; il conteggio "ciclabile" che esce dallo script (15.712) e' troppo largo perche' conta anche `cycleway:*=no`. Da rifare con regole precise in fase 2.
- **Licenza**: ODbL 1.0, (c) contributori OpenStreetMap. Si puo' ripubblicare citando la fonte; chi ripubblica una versione modificata deve usare la stessa licenza.
- **Trappole**: i nodi con tag sono tenuti solo se `highway`, `crossing`, `barrier`, `traffic_calming`; le strade sono troncate al rettangolo (nessun nodo fuori). Nel file ci sono anche strade `proposed`/`construction` (298) e `platform`/`corridor`: da scartare in fase 2. Il tag `maxspeed` c'e' solo su ~10% delle strade: per le altre servono velocita' tipiche per tipo di strada.

#### 2. GTFS (orari mezzi pubblici)
Nessun account, chiave o clic di accettazione necessari.
- **ATM / Comune di Milano (AMAT)**: `https://dati.comune.milano.it/gtfs.zip` (scheda `ds929-orari-del-trasporto-pubblico-locale-nel-comune-di-milano-in-formato-gtfs`, mantenuto da AMAT, aggiornato ogni 2-4 settimane). File `raw\gtfs\gtfs_comune_milano_amat.zip`, 25,4 MB (la scheda dichiara 60 MB, errata). Estratto in `raw\gtfs\ext_comune\`.
  - `feed_info.txt`: versione 424, inizio 16/10/2026. **Validita': 16/10/2026 - 20/11/2026** (`calendar_dates.txt`, 36 giorni; `calendar.txt` e' vuoto, tutto e' per data). Oggi (29/10) e' coperto, ma scade tra tre settimane: va riscaricato.
  - Un solo ente (`agency.txt`: ATM). `routes.txt`: 169 linee = 5 metro (M1-M5, `route_type` 1), 17 tram (`route_type` 0), 147 bus/filobus (`route_type` 3). `stops.txt`: 4.915 fermate. `trips.txt`: 124.020 corse. `stop_times.txt`: 2.900.116 righe (307 MB estratto). Ha anche `shapes.txt`. Tutte le fermate sono dentro il rettangolo di Milano.
  - **Non ci sono** treni suburbani/Passante, ne' linee extraurbane ATM: sono nell'altro file.
  - Licenza: CC-BY (scheda CKAN "Creative Commons Attribution"): ripubblicabile citando Comune di Milano / AMAT.
- **Trenord (treni regionali, S, RE, R)**: portale Regione Lombardia, scheda `3z4k-mxz9` "Orario Ferroviario Regionale Gtfs", `https://www.dati.lombardia.it/api/views/3z4k-mxz9/files/d893b62a-6f97-44fc-b31b-e92a9c37b057?download=true&filename=trenord_gtfs.zip`. File `raw\gtfs\trenord_gtfs.zip`, 1,66 MB, estratto in `ext_trenord\`.
  - File datato 03/08/2026; **validita' fino al 12/12/2026** (`calendar_dates.txt`: 140 date da 26/07 al 12/12/2026, include oggi). Un ente (Trenord). 63 linee (60 `route_type` 2, 3 di tipo bus), 566 stazioni (38 nel rettangolo di Milano), 8.470 corse, 90.553 righe di `stop_times` (circa 10,7 fermate per corsa).
  - Ci sono le S (S1-S13, S19, S30-S50), RE, R e RE51/RE54 per Malpensa. Non ho verificato se il Malpensa Express e' completo.
  - Licenza: CC BY 4.0 (Trenord, via PoliS-Lombardia/Regione): ripubblicabile citando.
- **Trappole**: il feed ATM non ha `calendar.txt` (solo date); il feed Trenord non ha ne' `calendar.txt` ne' `shapes`, ogni corsa ha un suo `service_id`. Le due fonti hanno ID fermate diversi: i trasferimenti metro-treno vanno costruiti a mano (distanza a piedi). Nessun orario in tempo reale. Le corse Trenord hanno poche fermate per corsa (mediana 10): da controllare in fase 2 che i tempi di percorrenza bastino.

#### 3. BikeMi e incidenti
##### BikeMi
- Scheda `ds65_infogeo_aree_sosta_bike_sharing_localizzazione_` (Stazioni BikeMi). File `raw\bikemi\bikemi_stazioni.csv` (61 KB, separatore `;`) e `.geojson` (127 KB). Campi: `id_amat, stato, numero, nome, tipo, stalli, sede, indirizzo, zd_attuale, anno, LONG_X_4326, LAT_Y_4326`.
- 325 stazioni, tutte `attiva` (264 monofacciali, 58 bifacciali, 3 virtuali), 9.452 stalli in totale; anno di installazione fino al **2021**. **Trappola**: i file risalgono a settembre 2022 (il Comune ha toccato la scheda il 08/05/2026 ma non i file): il numero attuale di stazioni potrebbe essere diverso. Niente disponibilita' in tempo reale (non richiesta). Licenza CC-BY.

##### Incidenti stradali
Nessuna fonte aperta con le coordinate di ogni incidente a Milano: ISTAT non le pubblica nei file aperti; il Comune pubblica solo conteggi mensili.
- **Migliore con luogo (strada/civico)**: Regione Lombardia / PoliS-Lombardia, "Incidenti Stradali - Microdati - Anno AAAA" (dati ISTAT, rilevazione IST-00142, incidenti con lesioni a persone). Un file per anno, schede Socrata su dati.lombardia.it (ID in `scripts\incidenti_ids.json`; per es. 2024 = `san9-3hvn`). Scaricato solo il Comune di Milano (`denominazione_comune = MILANO`) per **2010-2024**: `raw\incidenti\lombardia_microdati\incidenti_microdati_lombardia_AAAA_MILANO.json`, 15 file, ~66 MB. Righe per anno: 12.085 (2010), 8.263 (2019), 4.856 (2020), 7.743 (2024). Script: `scripts\scarica_incidenti.py`. Il 2025 non c'e' ancora.
  - Campi: anno, mese (niente giorno ne' ora), `nome_strada` (testo libero: "via Monte Rosa, 57", "via Padova, palo luce 124", "via Valtellina incrocio viale Jenner"), `tipo_strada`, `localizzazione_incidente`, `intersezione_nonintersezione`, `natura_incidente`, tipo veicolo A/B/(C), eta' conducenti, pedoni morti/feriti, morti entro 24 ore/30 giorni, feriti. **Niente coordinate**: per metterli su mappa serve geocodificare `nome_strada` (circa 46% ha civico o palo luce, 49% e' un incrocio). Granularita': via/incrocio.
  - Licenza: CC BY 4.0 (PoliS-Lombardia - ISTAT). Ripubblicabile citando.
- **Conteggi del Comune** (totali mensili, senza luogo preciso): `raw\incidenti\comune_milano\` - `ds175` per mese 2001-2025 (300 righe; campi `Anno, Mese, IncidentiMortali, IncidentiSoliFeriti, Morti, Feriti`), `ds176` per natura dell'incidente (2.698 righe), `ds177` per municipio 2020-2025 (703 righe), `ds179` per numero di veicoli (300 righe). Dati Polizia Locale; licenza CC-BY. Il 2025 e' completo fino a dicembre.
- **Trappola dei numeri**: i due archivi non coincidono. 2024: Comune `ds175` 7.602 incidenti (IncidentiMortali + IncidentiSoliFeriti), 9.384 feriti; microdati 7.743 righe, 9.585 feriti. Il 2020 (Covid) ha circa meta' dei casi. I morti nei microdati vanno letti da `tot_morti_a_24ore_incidente` o `..._30gg`, che sono due definizioni diverse.

#### 4. Strumenti di calcolo percorsi su questo PC (non installato nulla)
PC: Intel i5-12600K (10 core, 16 thread), 31,8 GB RAM, 78 GB liberi su disco, Windows 11.
- **Presenti**: Python 3.12.10 con numpy 2.5, scipy 1.18, networkx 3.6, pandas 3.1, numba 0.67, scikit-learn, matplotlib, lxml, requests; Git Bash con `pdftotext`.
- **Assenti**: Java (`java -version` non trovato), Docker (non trovato), WSL (non installato); anche igraph, osmium, shapely, pyproj, geopandas, pyarrow, r5py, osmnx, pyrosm.
- **Installabili da pip** (esistono pacchetti per Windows, non installati): r5py 1.1.7, pyvalhalla 3.9.1, igraph 1.0.0, osmium 4.3.2, shapely 2.2.0, pyproj 3.8.0, pandana 0.8, pyarrow 26.0.
- **Valutazione**:
  - r5py e OpenTripPlanner: vanno bene su carta (bici, piedi, GTFS insieme), ma servono Java (JDK 21 o simile) che qui non c'e'; l'OSM va in formato `.pbf` (si converte con osmium da pip). Pro: motore completo, mappe di tempi gia' pronte. Contro: installare Java, 4-8 GB RAM, poco controllo sulle ipotesi (semafori, auto).
  - OSRM/Valhalla: OSRM ha bisogno di Docker (assente). Valhalla ha pacchetto pip per Windows (pyvalhalla), ma e' solo strade (bici/auto/piedi), non i mezzi pubblici.
  - **Consigliato: approccio in Python puro** con `scipy.sparse.csgraph` (Dijkstra veloce) sui grafi bici, auto e piedi costruiti dal file OSM, piu' un percorso mezzi pubblici di tipo "connection scan / RAPTOR" scritto con numba sul GTFS, con camminata fino alla fermata e attesa. Pro: nessuna installazione grossa, tutte le ipotesi (velocita' per tipo di strada, semafori, sensi unici per bici, Area C, tempo di parcheggio) in chiaro e modificabili, mappe a colori per punto di partenza con un solo calcolo da un punto verso tutti. Contro: da scrivere e collaudare (alcune settimane di lavoro in piu'), serve `shapely/pyproj` o equivalenti per le coordinate (si possono evitare con formule semplici su Milano).
  - Piano B se il Python puro e' troppo lento o impreciso: installare un JDK e usare r5py solo per i mezzi pubblici + piedi, tenendo bici e auto in Python.

#### 5. Area C: tariffa e orari
- **Tariffe**: PDF ufficiale del Comune "Area C: ticket in vigore dal 30 ottobre 2023", `https://www.comune.milano.it/documents/20118/35188/Area+C+nuove+tariffe+dal+2023+Area+C.pdf/5ee21a73-7301-60c7-d2fe-5e2f77e8a158?version=1.0&t=1746021538283&download=true`, salvato in `raw\areac\area_c_tariffe_2023.pdf` (45 KB). Valori: tutti i veicoli **7,50 euro**; residenti (e assimilati) con veicolo registrato **3,00 euro dal 51° accesso/anno**; veicoli "di servizio" 4,50; veicoli in sosta in autorimesse in Area C 4,50; pagamento tardivo (entro 7 giorni) 22,50; NCC oltre nove posti 60 / 97,50 / 150 secondo la lunghezza. Il PDF e' versione 1.0 caricata ad aprile 2025.
- **Orari**: lunedi'-venerdi' 7:30-19:30, festivi esclusi; nel fine settimana non e' attiva. Un biglietto vale per tutti i passaggi dello stesso veicolo nel giorno. Fonte: riassunto dei risultati di ricerca sulle pagine FAQ ufficiali del Comune (`https://servizicrm.comune.milano.it/centro-supporto/KA-01151/Orari-di-attivazione-Area-C`, "Quando e' attiva Area C?"; `.../KA-01642/Costo-accesso-giornaliero-Area-C`; `.../KA-01156/Ingressi-gratuiti-residenti-Area-C`). **Non ho potuto leggere le pagine ufficiali**: il sito del Comune risponde "403 Forbidden" a qualsiasi programma (curl, WebFetch, anche la copia di web.archive.org). Gli orari vanno quindi verificati a mano su `https://www.comune.milano.it/aree-tematiche/mobilita/area-c` prima di usarli. Alcuni siti terzi indicano 5 euro: sono vecchi o sbagliati, vale il PDF.
- Il confine di Area C (poligono) non e' scaricato qui: probabilmente e' nei dati del filone `area-c`.
- Licenza del PDF: non indicata, non ripubblicare il file; i valori sono un fatto pubblico e si possono citare.

#### Cosa manca / bloccato
- Orari e regole Area C da pagina ufficiale (sito del Comune blocca i programmi); il poligono di Area C.
- Incidenti con coordinate: non esiste in forma aperta; serve geocodificare le strade (fase 2).
- Stazioni BikeMi aggiornate a oggi (file del 2022).
- Velocita' reali del traffico auto: nessun dato aperto, come previsto.

### Fase 2 — motore dei percorsi e taratura (2026-10-29)

- **Motore in Python** (numpy/scipy/numba, niente servizi a pagamento né chiavi):
  - grafi a piedi, in bici e in auto da OSM;
  - Connection Scan sugli orari GTFS: ATM aggiornato alla v425, valido dal 26/10 al 30/11/2026, più Trenord;
  - mezzi: fino a 800 m a piedi per la fermata, cambi con al massimo 300 m a piedi, media di 6 partenze;
  - griglia di 2.915 celle da 250 m; da un punto a tutte le celle in 0,1-0,3 secondi.
- **Ipotesi da tarare** (tabella in `bici-auto-mezzi/NOTE.md`, "Fase 2"):
  - bici 15 km/h sulle ciclabili e 13 km/h su strada, con attese ai semafori (in pratica circa 12 km/h);
  - auto alle 8:00 tarata su TomTom 2025 (38'43" ogni 10 km); alle 12:00 e alle 21:00 sono ipotesi;
  - minuti per parcheggiare per zona;
  - Area C 7,50 €, orari "da verificare".
- **Primi risultati** (ore 8:00, 300 origini casuali verso tutte le celle):
  - 0-2 km vince la bici nel 92% dei casi;
  - 2-4 km la bici nel 78%;
  - 4-6 km bici 44%, auto 39%, mezzi 17%;
  - 6-8 km l'auto nel 55%;
  - 8-12 km l'auto nel 68%.
  - Provvisori fino alla taratura.
- **Taratura**: `bici-auto-mezzi/tragitti_prova.csv` (20 tragitti, martedì 3/11/2026 alle 8:00, 12:00 e 21:00) con le istruzioni in `COME_CONTROLLARE.md`. Davide riempie i tempi di Google Maps.
- **Incidenti**: su 500 righe di prova, il 74% si colloca bene sulla mappa (28,6% al civico esatto, 45,4% all'incrocio), il 17% solo con la via, l'8% non si trova.
- 2026-10-29 sera — **Taratura su Google Maps**: un agente ha letto nel browser i tempi di Google Maps per i 20 tragitti (martedì 3/11/2026, senza account né controlli anti-robot; per l'auto il punto medio della forchetta indicata da Google). Mediana del rapporto nostra stima / Google:
  - bici 1,45 (le nostre stime sono troppo lente);
  - auto 0,87 (alle 8:00 1,05, alle 12:00 0,72, alle 21:00 0,75);
  - mezzi 0,91.
  - Dettagli in `bici-auto-mezzi/out/taratura_confronto.md`. Nel sito non si pubblicano i tempi di Google, solo i nostri errori in percentuale.
- 2026-10-30 notte — **Taratura finale e pubblicazione**:
  - **Verifica dei mezzi** (`out/verifica_mezzi.md`): il 14,5% delle celle non ha una fermata a meno di 800 m a piedi (parchi, campi, scali, bordo della città). Non è un errore. Corretti due errori veri:
    - un minuto di accesso "da stazione" applicato a ogni fermata d'autobus;
    - mancavano i cambi tra linee oltre i 300 m (Loreto M1-M2, Centrale): ora si usa `transfers.txt` di ATM.
  - **Taratura su 120 tragitti Google** (84 per tarare, 36 per controllare). Errore mediano sui 36 di controllo:
    - bici dal 38% al 6%;
    - auto dal 17% al 10%;
    - mezzi dal 13% al 7,5%.
  - **Parametri finali** in `docs/bici-auto-mezzi/data/taratura.json`:
    - bici 16-19 km/h, con 6 s per semaforo;
    - auto con fattori 0,92 alle 8:00, 0,77 alle 12:00, 0,85 alle 21:00;
    - mezzi con 180 s di margine nei cambi e 60 s di accesso alle stazioni.
  - **Risultati**: alle 8:00 la bici vince nell'88% delle coppie, l'auto nell'11%, i mezzi nell'1%; alle 21:00 l'auto nel 57%. Il risultato dipende molto dalla velocità della bici: la pagina lo dice.
  - Nel sito non ci sono i tempi di Google, solo i nostri errori. Pagina `docs/bici-auto-mezzi/` pubblicata.
- 2026-10-30 notte — **Incidenti in bici (fase 4)**:
  - **Collocazione sulla mappa**: 131.435 incidenti 2010-2024 collocati solo con dati locali (civici e incroci OSM): l'80,1% ha una posizione (incidenti in bici: 83,8%). Gli incroci, confrontati con i civici, distano in mediana 30 m.
  - **Numeri**: la bici è coinvolta in 16.067 incidenti con feriti in 15 anni (dall'8% al 13% del totale), 74 morti in quegli incidenti; 573 incidenti con monopattino nel 2024.
  - **Punti critici**: corso Buenos Aires / piazzale Loreto (47), via Gioia / viale Lunigiana (24), corso Buenos Aires / piazza Oberdan (21). Sono conteggi, non rischio per viaggio: mancano i conteggi delle bici che passano.
  - **Trappola**: `morti24` e `morti30` si sommano, non sono uno dentro l'altro.
  - Sezione "Dove la bici è più a rischio" pubblicata nella pagina bici-auto-mezzi.

## 8. La Scala, cartellone dal 1778 a oggi

_Fonti, date di scarico, licenze, scelte, problemi. Cartella `scala/`._

- 2026-10-29 — **Archivio online della Scala (dal 1943-44)**: il robots.txt di teatroallascala.org vieta ai programmi le pagine dell'archivio, e al primo giro l'agente si è fermato. Davide comunica di aver ricevuto l'autorizzazione dal Teatro alla Scala: si raccoglie con un programma, lentamente (pause di alcuni secondi), citando la fonte "©Teatro alla Scala".
- 2026-10-29 — **Cambiasi**: si usa l'edizione 1778-1881 (Internet Archive) più la cronologia di Romani 1862 per i confronti; la quinta edizione (1778-1906) è solo su HathiTrust, non accessibile dall'Italia, e va bene così (decisione di Davide).

### Fase 1 — scarico (2026-10-29)

**La Scala, spettacoli dal 1778 a oggi - note della fase 1 (scaricamento)**
Aggiornato il 29/10/2026. Cartella: `scala\`. Fase 1 = solo scaricare e capire le fonti; nessuna analisi, nessuna pagina del sito.

#### Riassunto
- **1778-1881 (e 1862): fatto.** Le cronologie di Cambiasi (1872, 1881) e di Romani (1862) sono scaricate, libere, con testo OCR già pronto.
- **1943-oggi: FERMATO.** L'archivio storico della Scala è nella parte del sito che `robots.txt` vieta ai programmi. Non ho raccolto nulla.
- **1906-1943: buco.** Solo riempimento parziale da Wikidata e Wikipedia. Pista nuova: Marangoni-Vanbianchi copre 1906-1920.
- **Cambiasi 5a edizione (1778-1906): non scaricabile dall'Italia** (HathiTrust la apre solo agli USA).

#### 1. Cambiasi e le altre cronologie dell'Ottocento
Tutto da Internet Archive (`https://archive.org/download/<id>/<file>`), scaricato il 29/10/2026 con `scripts\scarica_cambiasi.py`. Nessun account, nessun clic di licenza.

| Cartella in `raw\` | Che cos'è | File (MB) |
|---|---|---|
| `cambiasi\teatroallascala100camb` | **Cambiasi, "Teatro alla Scala 1778-1881"** (Ricordi 1881), copia Getty/Internet Archive, 168 pagine, scansione 300 dpi. **È la copia migliore.** | pdf 12,5; testo OCR `_djvu.txt` 0,35; **hOCR con riquadri delle parole** 11,1; immagini JP2 (zip) 88,8 |
| `cambiasi\teatroallascala00cambgoog` | Stessa edizione 1881, copia Google, più scadente | pdf 5,1; testo 0,34 |
| `cambiasi\bub_gb_e864LY_9qOUC` | **Cambiasi, "Rappresentazioni date nei reali teatri di Milano 1778-1872"** (Ricordi 1872) | pdf 7,6; testo 0,27 |
| `romani\teatroallascalac00romauoft` | **Luigi Romani, "Teatro alla Scala. Cronologia di tutti gli spettacoli" (1862)**, copia Toronto, 224 pagine. Seconda cronologia indipendente 1778-1862: serve per controllare Cambiasi | pdf 17,2; testo 0,47 |
| `cambiasi\pdf24_merged-16` | **Marangoni e Vanbianchi, "La Scala. Studi e ricerche, note storiche e statistiche 1906-1920"** (1922). **Solo il testo OCR** (il pdf pesa 520 MB, non scaricato) | testo 1,35 |

**Cosa copre e cosa no.**
- Il volume 1881 non è un elenco di tutte le sere: è una *serie delle opere in musica* e una *serie dei balli*, per stagione (anno, stagione, mese, giorno, titolo, maestro, poeta, tipo, esecutori principali, esito). In una stagione ogni opera compare una volta (la riga "id." ripete la stagione), non con tutte le repliche. Vale lo stesso per il 1872.
- La tabella delle opere occupa **due pagine affiancate**: a sinistra anno/stagione/mese/giorno/titolo/maestro (PDF pagina 25, hOCR pagina 24), a destra poeta/tipo/esecutori/esito (pagina seguente). Per fare una riga sola bisogna riunire le due metà in ordine.
- La "Spiegazione delle abbreviature" (pag. 400 originale) dice: asterisco = opera scritta apposta per la Scala; esiti = ottimo, buonissimo, buono, mediocre, cattivo, pessimo; C. carnevale, Q. quaresima, P. primavera, E. estate, A. autunno, Aw. avvento. Le note a piè di pagina `(1)`, `(2)` sono mescolate nei campi data.
- Romani (1862) è invece prosa per stagione: "1781 CARNEVALE / Antigono. D. s. Musica ..." con attori e balli, quindi più difficile da tabulare ma ricco di nomi.
- Marangoni-Vanbianchi riporta i cartelloni delle stagioni 1906-1920 (titoli, autori, elenco artistico) in testo continuo. **È la prima pista concreta per il buco 1906-1943, ma solo fino al 1920.**

**Prova OCR (8 pagine).** Tesseract **non è installato** (`tesseract: command not found`, nessuna cartella Program Files); non l'ho installato. Ho fatto così:
1. Il testo e le coordinate di Internet Archive (motore ABBYY FineReader) esistono già per tutto il libro: per l'1881 non serve rifare l'OCR. L'hOCR dà ogni parola con il suo riquadro (pagina 24: 513 parole). Raggruppando per altezza si ricostruiscono bene le righe: x circa 680 anno, 840 stagione, 1090 mese, 1250 giorno, 1400 titolo, 2280 maestro. Difetti visti: nomi dei maestri storpiati ("Sftlieri" = Salieri, "Mjsliweczek" = Myslivecek, "Yaleutini" = Valentini), "id." a volte perso, accenti sporchi. Serve una lista di nomi (Wikidata) per correggere.
2. Ho provato anche il **motore OCR integrato di Windows 11 (it-IT, senza installare nulla)** su 8 pagine (`test_layout\c1881_p*_winocr.txt` e immagini `.png`). Funziona ma peggio di ABBYY: legge colonna per colonna, sbaglia sulle colonne strette ("Rub:nelli", "Baldueci"). Va bene come ripiego, e per le foto di Gatti (script al punto 4).
Opzioni se serve di meglio: installare Tesseract con i dati `ita` (decisione di Davide), oppure usare l'hOCR già pronto per Cambiasi.

**Cambiasi 5a edizione 1778-1906** (Ricordi 1906, "completamente rifusa", 350 illustrazioni): è su HathiTrust (record 100371822, copia Harvard `hvd.32044082278698`, codice diritti `pdus` = pubblico dominio solo negli USA). Dall'Italia la pagina risponde 403 e l'Online Books Page scrive "US access only". Non l'ho aggirato. Una copia Google esisterebbe (scheda della Biblioteca Nazionale di Israele) ma l'API di Google Books oggi ha la quota esaurita. **Da fare**: cercare la copia 1906 su Google Books con "scarica PDF", o chiedere a una biblioteca (Braidense, Biblioteca del Museo Teatrale alla Scala) o a qualcuno negli USA.

**Licenza.** Cambiasi e Romani sono morti da ben più di 70 anni: opere di pubblico dominio. Internet Archive segna `NOT_IN_COPYRIGHT` per Romani e per l'edizione Google 1881 e "Public Domain Mark 1.0" per il 1872. Le scansioni (Google, Getty, Toronto) chiedono in genere uso non commerciale e di non togliere le note di provenienza: **i pdf e le immagini non li ripubblicherei**; i *dati* estratti (titoli, date, nomi) sono fatti, citando la fonte. Marangoni-Vanbianchi: la licenza "CC BY-NC-ND" l'ha messa chi ha caricato il file (un privato), non gli autori, e non ho verificato le date di morte: **solo pista, nessuna ripubblicazione**. (Valutazione mia, non parere legale.)

#### 2. Archivio storico della Scala dal 1943 - FERMATO
- `https://www.teatroallascala.org/robots.txt` (letto il 29/10/2026): `User-agent: *` ... `Disallow: /it/archivio` e `Disallow: /en/archive` (più `/api/`, `/web/`). L'archivio storico è proprio su `/it/archivio/archivio-storico.html`.
- Il dominio `www.archiviolascala.org` (citato dal sito come "DAM Digital Archive") **rimanda alla stessa pagina** vietata; `archivio.teatroallascala.org` non risponde.
- Per il mandato ("se robots.txt o i termini lo vietano, STOP") **non ho raccolto stagioni né record**. Nota onesta: seguendo il rimando di archiviolascala.org ho scaricato una sola pagina (la maschera di ricerca, 116 kB) che sta nella zona vietata; non l'ho conservata e ne ho letto solo il menu (filtri per tipo di spettacolo, titolo, autore, artista, luogo; sezioni Locandine, Fotografie, Libretto, Opera in breve, Discografia, Costumi, Accessori). Non ho aperto il `disclaimer` (anch'esso sotto `/it/archivio/`).
- Termini d'uso: le pagine `disclaimer` e `contatti` dell'archivio stanno nella zona vietata, quindi non le ho lette. **Strada giusta: chiedere il permesso e i dati direttamente alla Scala** (archivio storico / ufficio stampa). Il sito dice che la versione online è "limitata e semplificata" rispetto all'archivio completo. Copyright: ©Teatro alla Scala, da citare.
- Stima del totale: non fatta (richiederebbe interrogare l'archivio).

#### 3. Buco 1906-1943: riempimento parziale da fonti aperte
**Wikidata** (CC0). Interrogazioni SPARQL del 29/10/2026 con `scripts\wikidata_scala.py` (Q5471 = Teatro alla Scala):
- `raw\wikidata\premiere_p4647.json` (0,70 MB): 580 righe, 456 opere con "luogo della prima rappresentazione" (P4647) = Scala; 442 con data (P1191). Per decennio: 1900-09: 15, 1910: 15, 1920: 24, 1930: 22, 1940: 7. Tipi (P31): opera 489 righe, balletto 19.
- `raw\wikidata\premiere_p276_event.json` (0,82 MB): 1248 righe, 1008 voci con "luogo" (P276) = Scala; **426 "stagione del Teatro alla Scala", 107 "serata inaugurale della stagione", 479 "produzione operistica", 59 "prima mondiale"**; solo 514 voci hanno la data (P585).
- `raw\wikidata\premiere_location_any.json` (0,52 MB): 822 righe, 772 voci con data di prima e luogo Scala (P291/P276/P4647 uniti). Per decennio 1900: 48, 1910: 15, 1920: 33, 1930: 24, 1940: 6; nel 2010 ce ne sono 60 (produzioni recenti).
- Le voci Wikidata Q52277762 / Q52277360 sono proprio il libro di Romani 1862.

**Wikipedia italiana** (CC BY-SA 4.0), via API MediaWiki, `scripts\wikipedia_scala.py`, in `raw\wikipedia\`:
- `Stagioni_liriche_del_Teatro_alla_Scala.json` (0,28 MB, revisione 152735080 del 03/10/2026): cronistoria 1778-2020 con opere per anno, direttore, interpreti, regia. Per 1906-1943 è **molto rado**: circa 2-5 titoli all'anno (es. 1930: Turandot, La Sagredo, La fanciulla del West), mentre le stagioni vere ne avevano molti di più. Contiene anche "Opere più rappresentate" e "Apertura della stagione lirica".
- `Prime_stagionali_al_Teatro_alla_Scala.json` (rev. 150788130), `Stagioni_di_balletto_del_Teatro_alla_Scala.json` (rev. 148776796), `Teatro_alla_Scala.json` (rev. 152968485).
- Il buco **non è chiuso**: l'unica fonte completa resta Gatti vol. 2 (carta) più, per 1906-1920, Marangoni-Vanbianchi.

#### 4. Programma per le foto di Gatti (solo scheletro)
`scripts\gatti_foto_ocr.py` + `scripts\winocr.ps1`: cartella di foto -> pretrattamento (grigi, contrasto, ingrandimento) -> OCR con riquadri (Tesseract se c'è, altrimenti motore Windows) -> righe -> due CSV (`gatti_grezzo.csv` righe con data, `gatti_da_rivedere.csv` il resto). Colonne comuni a tutto il progetto: fonte, pagina_o_foto, data_iso, stagione, luogo, tipo, titolo, compositore, direttore, interpreti, regia_coreografia, note, testo_riga, affidabilita_ocr. Provato su una pagina di prova (gira, 50 righe); il riconoscimento del formato di Gatti va adattato guardando 3-4 foto vere.

#### 5. Come confrontare le fonti più avanti
- **Cambiasi 1881 / 1872 / Romani 1862** (stessi anni 1778-1862): confronto per (anno, stagione, titolo normalizzato, maestro). Tre fonti indipendenti permettono di trovare errori di OCR e di stampa.
- **Cambiasi vs Wikidata**: per ogni opera con P4647 = Scala e data, cercare nella serie di Cambiasi lo stesso anno + titolo normalizzato (senza articoli e accenti, varianti ortografiche) e controllare la data (Cambiasi dà mese e giorno della prima).
- **Wikipedia (stagioni) vs Cambiasi**: per 1778-1881 trova i titoli che mancano in Wikipedia; per 1906-1943 il contrario.
- **Dopo il 1943**: Wikipedia vs archivio Scala solo se la Scala concede i dati.
- Il collegamento tra tutte è una tabella di titoli normalizzati e compositori (Wikidata ha anche gli alias).

#### Trappole dei dati
- Il libro 1881 elenca opere per stagione, non rappresentazioni: non si contano le sere di spettacolo.
- Tabelle su due pagine; note `(1)`, `(2)` dentro le celle; "id." per ripetere la stagione.
- Nomi storpiati dall'OCR; accenti e ligature diventano `�`.
- La copia Google 1881 ha nel titolo "1776-1881" per errore del catalogo: l'inizio è il 1778.
- Wikidata: lo stesso spettacolo può comparire come opera (P4647) e come produzione/evento (P276): contare per voce, non per riga (580 righe = 456 opere).
- L'API di Google Books ha oggi la quota esaurita.

#### Archivio Scala (fase 2, 29/10/2026) - in attesa
- La Scala ha autorizzato la raccolta (vedi JOURNAL 29/10/2026). Citazione: "(c) Teatro alla Scala".
- Struttura: l'archivio storico non ha elenchi di stagioni ne' indirizzi fissi per spettacolo: si arriva ai dati solo da una maschera di ricerca (`/it/archivio/ricerca.html`) con filtri su tipo, titolo, autore, artista, luogo e stagioni (86 stagioni dalla 1943-44 alla 2025-26). Non ci sono servizi JSON dietro.
- Problema: la ricerca funziona solo se il browser invia un codice "info" prodotto da uno script anti-bot (`etnobot.js`). Senza, il sito risponde "Non sono stati trovati spettacoli" (provato su stagione 1946 e su "Callas"). Falsificare quel codice vorrebbe dire aggirare l'anti-bot: non l'ho fatto.
- Risultato: nessuna stagione ne' spettacolo raccolti, nessun `pulito/archivio_scala.csv`. Serve che la Scala tolga l'anti-bot per questa raccolta o mandi i dati direttamente (dettagli in STATO.md).
- 2026-10-29 — **Locandine della Scala dal 1943 (archivio-storico-locandine)**: la ricerca funziona solo con il campo `info`, prodotto da uno script anti-robot (`etnobot.js`) con i movimenti del mouse e il tempo passato sulla pagina. Senza quel campo risponde "Non sono stati trovati oggetti" (prova del 29/10, una sola richiesta). Davide riferisce che la Scala permette la raccolta anche con Chrome "headless". Il coordinatore (Claude) non lo esegue: superare con un programma un controllo anti-robot ancora attivo è un'azione che non fa, nemmeno su richiesta o con un'autorizzazione riferita a voce. Strade possibili:
  1. Davide salva le pagine dei risultati dal suo browser in `scala/locandine_salvate/`, e un programma le legge.
  2. La Scala manda un file con i dati, oppure toglie il controllo per il programma del progetto (eccezione per indirizzo o User-Agent). A quel punto la raccolta automatica, lenta e con citazione, è possibile.
  - Filone in pausa per decisione di Davide. L'agente della tabella unica (Cambiasi, Romani, Wikipedia) è stato fermato a metà, con lo stato salvato in `scala/STATO.md`.
- 2026-10-29 sera — **PDF da Davide (iCloud)**, salvato in `scala/raw/programmi_davide/programmi_scala.pdf` (146 MB, 682 pagine). È Gatti, "Il Teatro alla Scala nella storia e nell'arte (1778-1963)", **volume 1** (il racconto), copia Internet Archive `owo_W8-BSY-089` della Seattle Public Library, con il testo già riconosciuto. Non contiene la cronologia: "Cronologia" compare una sola volta, a pagina 449, e la premessa rimanda al secondo volume. Come deciso all'inizio da Davide, il volume 1 non si usa come fonte di dati. Il libro è del 1964 e ancora protetto: resta solo sul PC. Per il cartellone 1906-1963 serve il volume 2.
- 2026-10-29 notte — **Fonti dopo il 1963** (`scala/FONTI_POST_1963.md`):
  - (1) **Catalogo SBN**: programmi di sala, una scheda per produzione, 1964-2023, spesso con direttore, regista e cast; manca il giorno. Esempi: 18 produzioni nel 1975-76, 14 nel 1985-86, 13 nel 1965-66. Si legge dall'interfaccia JSON che il sito stesso usa (robots permette, nessuna chiave, nessun anti-robot). Licenza non indicata: si usano solo fatti, con citazione. Raccolta avviata, lenta (circa 300 richieste).
  - (2) **Tintori, "Duecento anni di Teatro alla Scala"**, vol. 2, cronologia 1778-1977 (1979): solo su carta, in 55 biblioteche (anche Braidense e Biblioteche di Milano). Darebbe i giorni del 1964-77: Davide può fotografare le pagine.
  - (3) **MusicBrainz** (CC0): utile solo per controllo, con 38 date.
  - Non utilizzabili: gli archivi dei giornali, che non si raggiungono da questo PC, ed Europeana, che chiede una chiave.
  - Per il 1978-2022 nessuna fonte libera dà le date dei singoli giorni.
- 2026-10-29 notte — **Tabella unica del cartellone** (`scala/pulito/cartellone.csv`, 5.146 righe; copertura in `copertura.csv`):
  - **Righe per fonte**: Cambiasi 1.076 (1778-1881), Romani 750, Wikipedia 1.092, prime assolute da Wikidata 772, Marangoni 118, Gatti vol. 1 951 (1882-1962), stagioni della Scala 2023-27 387.
  - **1906-1963**: le stagioni con almeno 5 titoli passano da 14 su 57 (solo Wikipedia) a 55 su 57 con Gatti. Gatti nomina però circa 10 titoli a stagione su 20-30 reali.
  - **Ancora scoperto**: 1964-2022 ha circa 4 titoli all'anno (arriverà SBN).
  - **Estrazione da Gatti**: titolo e stagione giusti nell'87% di 70 casi controllati a mano; i nomi nel 79%. I collegamenti incerti sono lasciati vuoti.
  - **Fonti non ripubblicabili** (`ripubblicabile=no`): Gatti e Marangoni. I brani di Gatti (`_gatti_contesti_locali.csv`) restano solo sul PC.
  - **Problemi aperti**:
    - i balli di Cambiasi non sono ancora letti;
    - mancano Cambiasi 1832 e 1835;
    - Marangoni non ha i cast;
    - in Gatti le tournée sono mescolate agli spettacoli in sede.
- 2026-10-30 notte — **Raccolta SBN finita** (`scala/sbn/`):
  - 318 ricerche e 1.240 schede complete, nessun blocco; 1.725 righe dopo aver unito 347 doppioni del catalogo.
  - Contenuto: 920 produzioni, 498 concerti, 224 libretti di stagione.
  - Produzioni per decennio: 1963-69 80, anni '70 167, '80 136, '90 167, 2000 183, 2010 148, 2020-24 47.
  - Copertura: circa 14-18 all'anno nel 1970-2019, contro le 15-20 di una stagione tipica; il calo dal 2020 dipende dal ritardo di catalogazione.
  - Accordo con Wikipedia: 45 aperture su 56 (80%); 67 titoli su 93 nelle stagioni complete.
  - Limiti:
    - c'è l'anno di stampa; la data si ricava dalle note (683 produzioni);
    - il direttore è indicato solo nel 14% dei casi, il regista nel 16%, il cast nel 4%.
  - Licenza non indicata: si usano solo fatti, con la citazione "Catalogo SBN – ICCU".
- 2026-10-30 notte — **Pagina della Scala pubblicata** (`docs/scala/`, dati da `scala/scripts/pagina_dati.py`):
  - 4.635 titoli per anno dopo l'unione delle fonti.
  - Copertura per anno con i buchi segnati: A 1882-1905; B 1919-21, probabile chiusura; C 1943-46; D le date dopo il 1977.
  - Fonti con licenza e citazione, compreso "(c) Teatro alla Scala" per le stagioni 2023-27: autorizzazione riferita da Davide ("poi li citiamo").
  - Da Gatti si pubblicano solo titolo, autore, stagione e direttore; Marangoni compare solo nei conteggi.
  - Sistemato in pubblicazione un difetto di `sbn_parse.py`: il numero d'ordine del libretto finiva nel titolo (181 righe).
- 2026-10-30 notte — **Libri e locandine in biblioteca** (`scala/LIBRI_E_LOCANDINE.md`):
  - **Locandine**: nel catalogo SBN ce ne sono solo una quarantina, sparse. La Biblioteca Livia Simoni (Museo Teatrale) ne conserva circa 3.000, consultabili su appuntamento e senza catalogo online.
  - **Libri**:
    - Tintori vol. 2 (1964-77, con i giorni) si trova alla Braidense, alla Civica d'Arte e nelle Biblioteche di Milano.
    - Dopo il 1977 non risulta in SBN nessuna cronologia.
    - Da verificare di persona: Tintori, "Cronologia" [1993?], e gli annuari EDT "Opera '87-2012".
  - **Programmi di sala**: il Conservatorio Verdi ha i programmi del 62% delle produzioni 1964-2022.
  - **Visita consigliata**: la biblioteca del Conservatorio Verdi.
- 2026-10-30 — **Scala, tre lavori aggiunti**:
  - **Registrazioni dal vivo dal catalogo SBN**: scaricate tutte le 2.994 schede, senza blocchi. 111 sono serate alla Scala (68 con il giorno, 89 con il direttore, 76 con i solisti); 98 entrano nel cartellone. 145 schede "registrate alla Scala" non dicono se dal vivo e sono escluse come dubbie.
  - **Balli di Cambiasi**: 871 balli in 104 anni su 104, controllati su 3 stagioni.
  - **Programmi su Internet Archive**: ne sono aperti solo 14, non circa 40.
  - **Copertura 1946-2022**: righe con il giorno da 907 a 951, con il direttore da 369 a 423, con i solisti da 170 a 214.
  - In pagina il coordinatore ha corretto due frasi superate: la media del Cambiasi, ora 18 titoli l'anno tra opere e balli, e la legenda SBN.
- 2026-10-30 — **Focus sulle prime di stagione** (`scala/pulito/aperture.csv`, pagina `docs/scala/prime/`):
  - **Dal 1951**: 76 prime del 7 dicembre su 76, con titolo, compositore, data, direttore e regia. Il direttore è confermato da almeno due fonti in 74 casi; 41 prime sono documentate anche con il cast. Il 2020 è il gala TV "A riveder le stelle", senza opera; il 2026 è la serata in programma.
  - **Prima del 1951**: 174 aperture (26 dicembre / Carnevale) dal 1778, con l'affidabilità segnata (69 alta, 73 media, 27 bassa, 5 stagioni con il teatro chiuso).
  - **Classifiche**: Verdi 36 prime; direttori Muti 20, Chailly 12 (compreso il gala 2020), Abbado 10, Gavazzeni 9.
  - **Aperti**: cast mancante per 34 prime; dubbi sul 1954 (direttore della Vestale) e sul 1978 (apertura o replica?) in `aperture_differenze.md`.
- 2026-10-30 — **Prime: risolti i due dubbi con ricerca online.**
  - **1954**: il direttore della Vestale è Antonino Votto. Lo confermano la registrazione dal vivo del 7/12/1954 (Warner Classics, cataloghi NYPL), Wikidata, la lista WP ed en.wikipedia. La cronistoria SL scrive De Sabata, che però era il direttore artistico del teatro. È anche l'esordio alla Scala di Franco Corelli.
  - **1978**: fu una vera apertura. Il programma di sala della Scala (copia su teatrodel900.it) scrive «Prima rappresentazione 7 dicembre 1978»: Simon Boccanegra di Abbado e Strehler, ripresa dell'allestimento del 1971 dopo la tournée all'Opéra di Parigi (ottobre-novembre 1978). La «replica» della lista WP va letta come ripresa di un vecchio allestimento. La scheda SBN PAV0199737 (Boris Godunov datato 7/12/1978) sbaglia l'anno: il Boris è del 7/12/1979.
  - Aggiunti i cast di entrambe (1978 dal programma di sala, 1954 dalla registrazione). Ora 43 prime complete, 31 senza cast, 0 disaccordi aperti. Modifiche in `scripts/aperture_costruisci.py` (voci HAND, cast, log «RISOLTO») e `scripts/aperture_pagina.py`.
  - **Trappola**: «replica» nella lista WP non vuol dire «serata non inaugurale». A volte indica solo un allestimento ripreso.
- 2026-10-30 — **Prime: cast cercati online per le 32 serate che non li avevano** (due agenti Sonnet, file `scala/pulito/_cast_web_A.csv` 1953-1983 e `_cast_web_B.csv` 1984-2003, letti da `aperture_costruisci.py`).
  - 22 serate con fonte datata al 7 dicembre: registrazioni dal vivo (Operadis), programmi di sala (teatrodel900.it), Opera Annals, Parterre, video RAI, schede di registrazioni Radio3/RAI su YouTube. Per 1984, 1990, 1991, 1996 e 1998 la data viene da schede di appassionati o da OperaOnVideo: fonti più deboli, annotate nella colonna `nota` dei file.
  - 10 serate con il solo «cast della produzione», segnato nella nota della riga sulla pagina: 1974, 1982, 1983, 1986, 1987, 1988, 1997, 1999, 2002 e 2003. Nel 1999 ci sono solo Meier e Moser.
  - Sostituzioni nella serata: nel 1965 Cappuccilli canta solo il primo atto, poi Meliciani (Sky TG24); nel 1985 Amonasro passa da Cappuccilli a Juan Pons (Le Salon Musical).
  - 1973: Abbado confermato anche dal programma di sala e da Operadis (seconda fonte).
  - Risultato: 75 prime su 76 con il cast, il 2020 è il gala; 0 disaccordi aperti.
  - Da tenere d'occhio: per il 1970 un articolo dell'Unità del 1989, letto solo nel riassunto della ricerca, darebbe la regia dei Vespri a Pizzi. Probabile confusione: Pizzi era lo scenografo abituale di De Lullo. Tenuto De Lullo.
  - Fonti non raggiungibili: archivio.unita.news (dominio non risolto il 30/10/2026); Repubblica, Corriere e La Stampa bloccati dallo strumento di ricerca. L'archivio storico della Scala non è stato toccato (anti-bot).

## 9. Redditi e servizi: la città dei 15 minuti

_Fonti, date di scarico, licenze, ipotesi (velocità a piedi 4,5 km/h), scelte, problemi. Cartella `citta-15-minuti/`._

- 2026-10-29 — Punti di partenza: i numeri civici del Comune con coordinate (circa 51 mila), non una griglia (scelta di Davide). Media per quartiere (NIL) pesata sugli abitanti. Velocità a piedi: 4,5 km/h, lungo le strade.

### Fase 1 — scarico (2026-10-29)

**Città dei 15 minuti: note sulla fase 1 (scaricamento e controlli)**

Data: 29 ottobre 2026. Cartella: `citta-15-minuti\`. Nessun calcolo di tempi a piedi fatto (è la fase 2).
Come leggere: ogni numero dice da quale file e da quale campo viene. Dove non c'è scritto altro, i file sono in `raw\comune_milano\<cartella>\`.
Tutti i controlli sono rifacibili con `scripts\controlli.py` e `scripts\analisi_collegamenti.py` (risultati in `controlli_risultati.json` e `collegamenti_risultati.json`).

#### In breve (le cose che decidono il resto del lavoro)

1. **I redditi sono per CAP, non per quartiere.** 38 CAP (da 20121 a 20162), 6 anni di imposta (2019-2024). Un CAP non coincide con un NIL: il confronto con i redditi si può fare con precisione solo a livello di CAP (38 zone), non di 88 NIL. Dettagli nel paragrafo "Redditi".
2. **I punti (civici) ci sono e sono buoni:** 65.160 righe, 57.405 "applicati" (in vigore), 51.917 numeri civici distinti (via + numero + lettera): è questo il numero "circa 51.000" scelto da Davide.
3. **Le poste ci sono nei dati del Comune** (85 uffici): OSM serve solo come controllo incrociato.
4. **Gli asili nido sono vecchi** (anno scolastico 2018/19, l'ultimo) e per il 16,5% delle righe mancano le coordinate. Va segnalato nei risultati o integrato con OSM.
5. **I parchi sono poligoni**, 1.065 pezzi, di cui 737 sotto i 500 m²: per "arrivare a un parco" non basta il centro del parco (le coordinate nel CSV sono centroidi). Servono i bordi/ingressi e una soglia di dimensione.
6. **La rete pedonale c'è già:** la fase 1 della filiera "bici-auto-mezzi" (strand 7) ha già ritagliato OSM per Milano + circa 3 km di margine. Non copiato, solo referenziato (vedi "Rete pedonale").
7. **Nessun blocco:** nessun sito ha chiesto registrazione o accettazione di licenze con un clic.

---

#### 1. Servizi con una posizione (portale dati del Comune, CKAN, `https://dati.comune.milano.it/api/3/action/package_show?id=<id>`)

Scaricato il 29/10/2026. Per ogni cartella ci sono anche i metadati originali in `_metadati.json`. Le coordinate sono sempre gradi WGS84 (EPSG:4326), tranne dove scritto. La data "metadata_modified" è la data in cui il file è stato caricato sul portale (molti sono stati ricaricati in blocco l'8/5/2026): **non** dice quanto sono aggiornati i dati. Dove si legge un anno vero, è indicato.

Controlli fatti su ogni set (script `scripts\controlli.py`): coordinate mancanti o a zero; punti fuori dal confine del Comune (`confine_comune`); NIL dichiarato nel file diverso dal NIL calcolato dal poligono (`nil_vigenti`); punti dentro un poligono di parco (`parchi`); duplicati (stesso nome+indirizzo, stesso punto, righe identiche).

| Servizio | Dataset (id) | Cartella | Record | Dati di | Coordinate (campi) | Licenza |
|---|---|---|---|---|---|---|
| Farmacie | `ds501_farmacie-nel-comune-di-milano` | `farmacie` | 422 | elenco regionale, aggiornato 15/10/2026 | `LONGITUDINE`, `LATITUDINE` | CC0 |
| Medici di medicina generale | `ds234-sociale-medici-medicina-generale` | `mmg` | 1.189 righe = 428 punti distinti | 29/10/2026 | `LONG_X_4326`, `LAT_Y_4326` | **CC BY-NC (non commerciale)** |
| Asili nido | `ds47-istruzione-asili-nido-localizzazione-delle-strutture` | `nidi` | 1.790 righe (3 anni) | a.s. 2016/17, 2017/18, 2018/19 (`CODANNOSCOLASTICO`) | `LONG_WGS84`, `LAT_WGS84` | CC BY |
| Scuole infanzia | `ds3014-...-2025-2026` (e storico `ds671`) | `scuole_infanzia_2025`, `scuole_infanzia_ds671` | 294 (a.s. 2025/26); `ds671` ha 3.640 righe = 12 anni | 2025/26 | `LONG_X_4326`, `LAT_Y_4326` | CC BY |
| Scuole primarie | `ds40-infogeo-scuole-primarie-localizzazione` | `scuole_primarie` | 2.604 righe = 12 anni; ultimo anno 216 | 2025/26 | idem | CC BY |
| Scuole secondarie I grado | `ds3016-...-2025-2026` (e storico `ds46`) | `scuole_sec1_2025`, `scuole_sec1_ds46` | 147 (2025/26); `ds46` 1.736 = 12 anni | 2025/26 | idem | CC BY |
| Scuole secondarie II grado | `ds78_infogeo_scuole_secondarie_ii_grado_localizzazione_` | `scuole_sec2` | 174 righe = 109 punti distinti | anno non dichiarato | idem | CC BY |
| Edifici scolastici statali (controllo) | `ds1863-...-as-2020-2021` | `scuole_edifici_statali_2020` | 560 | a.s. 2020/21 | idem | altro (attribuzione) |
| Scuole paritarie (controllo) | `ds1582-...-2020-2021` | `scuole_paritarie_2020` | 461 | a.s. 2020/21 | `LONG_X_4326`, `LAT_Y_4326` (non controllate) | altro (attribuzione) |
| Biblioteche | `ds1306-sistema-bibliotecario-milano` | `biblioteche_sistema` | 26 | caricato 10/7/2026 | `long`, `lat` | CC BY |
| Biblioteche (vecchi, solo confronto) | `ds41...` (2007), `ds287` (2013-15, senza coordinate) | `biblioteche_loc_2007`, `biblioteche_rionali_2013` | 232 e 81 | 2007; 2013-2015 | non controllate | CC BY |
| Mercati comunali coperti | `ds2471-mercati-comunali-coperti` | `mercati_coperti` | 26 (21 attivi, 5 no: Selinunte, Ca' Granda, Umbria, Gorla, QT8; campo `attivo`) | "mag24" nel nome file = maggio 2024 | `LONG_X_4326`, `LAT_Y_4326` | CC BY |
| Mercati settimanali scoperti | `ds291-economia-mercati-settimanali-scoperti` | `mercati_settimanali` | 85 (tutti `status mss`=attivo) | maggio 2024 | idem | CC BY |
| Mercati degli agricoltori | `ds2629-mercati-degli-agricoltori` | `mercati_agricoltori` | 9 | non dichiarato | `LONG_WGS84`, `LAT_WGS84` | CC BY |
| Parchi e giardini | `ds89_infogeo_parchi_giardini_localizzazione_` | `parchi` | 1.065 poligoni | non dichiarato | GeoJSON (poligoni); CSV = centroidi `LONG_X_4326_CENTROID`, `LAT_Y_4326_CENTROID` | CC BY |
| Impianti sportivi (punti) | `ds34_infogeo_impianti_sportivi_localizzazione_` | `sport_ds34` | 1.041 | non dichiarato | `LONG_X_4326`, `LAT_Y_4326` | CC BY |
| Impianti sportivi (poligoni di campi) | `ds1640_infogeo_impianti_sportivi_localizzazione` | `sport_ds1640` | 502 poligoni; date dei rilievi da 23/11/2000 a 25/3/2024 (campo `data_ini`) | 2000-2024 | solo GeoJSON (il CSV non ha coordinate) | CC BY |
| Uffici postali | `ds555_uffici_postali_milano` | `poste` | 85 (tutti `Ente`="Ufficio PT") | non dichiarato | `LONG_X_4326`, `LAT_Y_4326` | CC BY |
| Esercizi di vicinato | `ds49-economia-esercizi-vicinato-sede-fissa` | `vicinato` | 28.131 righe = 13.370 punti distinti | caricato 31/8/2026 | `LONG_X_4326`, `LAT_Y_4326` | CC BY |

Dimensioni: tutta la cartella `raw\comune_milano` pesa circa 243 MB (il grosso sono i 164 MB del CSV della popolazione estratto dallo zip da 13 MB e i 23 MB dei civici estratti).

##### Problemi trovati ("trappole dei dati")

- **Farmacie** (`farmacie`): pulite. 422 righe, 0 coordinate mancanti, 0 fuori confine, 0 dentro un parco, 0 duplicati, NIL dichiarato sempre uguale a quello del poligono. Confronto con OSM: 413 delle 422 hanno una farmacia OSM entro 100 m; OSM dentro Milano ne ha 451 (`collegamenti_risultati.json`, campi `farmacie_Comune_con_OSM_entro_100m`, `OSM_farmacie_dentro`).
- **Medici di base** (`mmg`): il file è una riga per medico, non per ambulatorio. 1.189 righe ma solo 428 punti distinti (`duplicati_stesso_punto` = 761): contare i medici come "servizi" gonfierebbe le zone con ambulatori di gruppo. 154 medici hanno `attivo`=0 (1.035 attivi; 414 punti distinti attivi). 38 hanno `ambulatorioPrincipale`=0. 6 medici sono **fuori dal confine del Comune** (per esempio Via Stradivari, Via Ampere, Via Beatrice d'Este: indirizzi che sono a Milano, quindi coordinate sbagliate, spostate fino a lat 45,63) e hanno `ID_NIL` mancante; 5 cadono dentro un poligono di parco. **Il file contiene nomi, cognomi e data di nascita dei medici (`dataNascita`) e la licenza è CC BY-NC: non ripubblicare il file grezzo.** Il nome del file cambia ogni giorno (`20261029_mmg_final.csv`).
- **Asili nido** (`nidi`): i dati arrivano solo fino all'a.s. 2018/19 (600 righe quell'anno, 377 nomi distinti, 295 punti distinti). **99 righe su 600 (anno 2018/19) non hanno coordinate né NIL né CAP** (in tutto 295 righe su 1.790). Una riga è una sezione/fascia d'età, non un edificio: bisogna ridurre a un punto per edificio. Non esiste un dataset più recente sul portale (cercato: "nidi", "servizi prima infanzia 0-3"; c'è anche `ds709` "servizi integrativi all'infanzia", non scaricato). Per i nidi serve OSM (`amenity=kindergarten` / `childcare`) o accettare il limite. 3 punti dentro un poligono di parco.
- **Scuole infanzia/primarie/secondarie I grado**: i file storici (`ds671`, `ds40`, `ds46`) hanno una riga per scuola per anno scolastico (12 anni, 2014/15-2025/26): **va filtrato l'ultimo anno** (`ANNOSCOL`=2025/2026) o si contano le scuole 12 volte. Ultimo anno: infanzia 294 (166 comunali, 27 statali, 40 enti privati laici, 36 enti religiosi, 17 privati, 6 privati convenzionati, 2 privati accreditati), primarie 216 (215 punti distinti), secondarie I grado 147 (146 punti distinti). Il campo `NIL` dichiarato differisce dal poligono in 1 scuola infanzia, 2 secondarie I grado (ultimo anno). Dentro un parco: 4 infanzia, 0 secondarie (normale: scuole in giardino). Le **superiori** (`scuole_sec2`) hanno 174 righe ma 109 punti (65 righe sono "stesso punto", più istituti nello stesso edificio) e nessun anno scolastico dichiarato.
- **Biblioteche** (`biblioteche_sistema`): solo 26 sedi del Sistema Bibliotecario Milanese. OSM ha 57 punti `amenity=library` dentro Milano (`collegamenti_risultati.json`, `OSM_library_dentro`), ma comprendono biblioteche di scuole/università/condominio: non sono confrontabili uno a uno. Una cade dentro un parco.
- **Mercati**: coperti 26 righe di cui 5 inattivi (filtrare `attivo`='SI'); settimanali 85, tutti attivi ma ognuno funziona solo certi giorni (campi `LUNEDI`...`DOMENICA`, `giorno`, `orari`): un mercato aperto un giorno a settimana non è un servizio quotidiano; agricoltori 9. Dati di maggio 2024 per i primi due. OSM: 35 `amenity=marketplace` dentro Milano.
- **Parchi** (`parchi`): 1.065 poligoni, area totale 7,74 milioni di m² (campo `AREA_MQ`, somma). Mediana 78 m², 737 poligoni sotto 500 m² (aiuole), 18 sopra 10 ha. Il più grande: Parco delle Cave (59,4 ha); lo stesso nome compare su più poligoni (non è un duplicato, il parco è diviso in pezzi: 991 righe hanno nome+codice ripetuto). 22 righe identiche e 22 punti duplicati. Il CSV ha solo centroidi: inutile per l'accessibilità a piedi, serve il GeoJSON. Non è dichiarato l'anno dei dati. Confronto: OSM ha 817 `leisure=park` + 879 `leisure=garden` dentro Milano.
- **Impianti sportivi**: due set diversi. `ds34` (1.041 punti, tipo nel campo `info`: 232 centri sportivi, 159 calcio a 11, 113 pallacanestro, 93 ginnastica, 85 fitness, 77 tennis, 34 nuoto, 13 piscina...) e `ds1640` (502 poligoni di singoli campi pubblici, con 34 piste ciclabili, 26 piste di schettinaggio ecc., rilevati dal 2000 al 2024): **in `ds1640` ci sono piste ciclabili che non sono impianti sportivi nel senso del servizio**; filtrare per `descrizione_codice`. Nessun centroide fuori confine in nessuno dei due. Anno non dichiarato per `ds34`. Il problema "sport" dipende da cosa si intende: per la fase 2 conviene `ds34` come "luogo dove fare sport" e `ds1640` come "campo libero nel quartiere".
- **Poste** (`poste`): pulite (85 righe, 0 problemi). Il Comune ha quindi gli uffici postali, **non serve OSM**. Controllo incrociato: 74 delle 85 hanno un punto OSM `amenity=post_office` entro 150 m; OSM ha 111 `post_office` dentro Milano, di cui 95 con operatore "Poste Italiane", 8 senza operatore e 8 di corrieri (DHL, GLS, Nexive, Mail Boxes Etc., Posta Express). Quindi OSM sembra contare anche sportelli/punti non ufficiali o uffici più recenti; i due elenchi non coincidono perfettamente.
- **Esercizi di vicinato** (`vicinato`): 28.131 righe, 245 senza coordinate, 13.370 punti distinti (`duplicati_stesso_punto`=14.516: più negozi allo stesso civico), 8 dentro un parco. Il campo `settore_merceologico` è sporco: scritto in maiuscolo/minuscolo diverso e concatenato ("Non AlimentareAlimentare", "tabella speciale monopolio" = tabaccai, "tabella speciale farmacie", "tabella speciale carburanti"): per dire "negozio alimentare" serve normalizzare. Alimentari puri (`Alimentare`+`alimentare`): 5.005 righe; circa 10.557+8.130 sono non alimentari. Il campo `tipologia` è 'vicinato' in 28.039 righe, 'ND' in 91, 'media SV' in 1. `Area di Competenza` è sempre "VENDITA - In sede fissa". Il file è una fotografia dell'autorizzazione commerciale: negozi chiusi di fatto possono esserci ancora.
- **Tutti i set con ID_NIL**: il NIL dichiarato coincide con il NIL calcolato dal poligono tranne i pochi casi indicati sopra (`nil_dichiarato_diverso_dal_poligono` in `controlli_risultati.json`).

#### 2. Civici con coordinate (`ds634-numeri-civici-coordinate`, cartella `civici`)

- File originale: `ds634_civici_coordinategeografiche_20261001_final_csv.zip` (4,6 MB), estratto in `civici\estratto\` (23 MB, 65.160 righe, 41 colonne, aggiornato al 1/10/2026). Licenza CC BY.
- `STATOCIVICO`: Applicato 57.405; Iter in corso 7.649; In attesa Fine Lavori 106. `RESIDENZIALE`: 1 = 47.238, 0 = 17.917, vuoto 5. Livello stradale quasi sempre (65.123 su 65.160).
- **Applicati**: 57.405 punti, tutti distinti; **numeri civici distinti** (chiave `CODICE_VIA`+`NUMERO`+`LETTERA`): 51.917, ed è questo il numero "circa 51.000". Applicati residenziali: 46.896. Mi sembra la scelta migliore tenere gli "Applicati" e decidere in fase 2 se partire da 51.917 (numeri) o da 57.405 (punti con i "barrati").
- Coordinate in gradi: **`LONG_WGS84` / `LAT_WGS84`** (con il punto). **Trappola**: le colonne `WGS84_X`/`WGS84_Y` si chiamano "WGS84" ma contengono metri UTM 32N (es. `514817,0392`), con la virgola decimale; le colonne `GAUSSB_X/Y` sono Gauss-Boaga, `WEBMERC_X/Y` Web Mercator.
- Controlli: 0 coordinate mancanti, 1 punto fuori dal confine del Comune, 2 senza `ID_NIL` (anche fuori da ogni poligono NIL), nessun `IDMASTER` duplicato, `ID_NIL` dichiarato = NIL del poligono per tutti. Applicati per NIL: da 12 a 2.902.
- Nel file **non c'è il CAP**: per i redditi serve stimarlo (vedi sotto).

#### 3. Redditi (Irpef sub-comunale) e come collegarli ai NIL

- Dataset: `ds1590` (anno di imposta 2019), `ds1830` (2020), `ds2275` (2021), `ds2734` (2022), `ds2946` (2023), `ds3009` (2024, caricato 26/8/2026): cartelle `redditi_<anno>_ai<anno-imposta>`. CSV con 4 colonne: `Anno di imposta`, `CAP`, `Redditi e variabili Irpef`, `Importi`. Licenza CC BY. **Sono 6 anni (2019-2024); più indietro non c'è un dataset sub-comunale** (quelli del 2000-2018 sono solo a livello comunale: `ds941`...`ds1267`, non scaricati).
- **Zone: 38 CAP**, da 20121 a 20162 (stessi 38 in tutti gli anni). Nessun dato per NIL, né per sezione di censimento.
- 43 variabili nei primi cinque anni, 45 nel 2024: per ogni tipo di reddito un numero di contribuenti (`- Frequenza`) e un importo (`- Ammontare in euro`), più le classi di reddito complessivo (fino a 10.000, 10-15, 15-26, 26-55, 55-75, 75-120, oltre 120 mila euro). Il "reddito medio" non è dato: va calcolato come `Reddito complessivo - Ammontare in euro` / `Reddito complessivo - Frequenza` (o diviso per `Numero contribuenti`). Il "Numero contribuenti" è di chi presenta dichiarazione, non di tutti i residenti. Esempio 2024 (`ds3009`): `Numero contribuenti` da 13.625 (CAP 20136) a 46.726 (CAP 20146).
- **Collegamento CAP → NIL.** Non ho trovato i confini dei CAP né sul portale (cercato "CAP") né in OSM (nessuna relazione `boundary=postal_code` per Milano: 0 risultati). Ho quindi usato i 27.721 punti (vicinato, farmacie, poste, medici) che hanno **sia CAP sia NIL** (`collegamento_CAP_NIL_tabella_punti.csv`) e i civici (`collegamento_CAP_NIL_tabella_civici_stimati.csv`, CAP del punto noto più vicino).
  - La tabella CAP × NIL ha 186 celle non vuote (punti) o 233 (civici stimati): un NIL tocca più CAP e viceversa.
  - Solo 1 CAP su 38 ha un NIL dominante ≥ 90%; in media il NIL più frequente di un CAP ne copre il 56,6% dei punti. Nell'altro verso (NIL → CAP) 44 NIL su 87 hanno un CAP che ne copre ≥ 90%, ma 44 NIL toccano due o più CAP con almeno il 10% ciascuno; in media il CAP dominante di un NIL copre l'81,9% dei punti (81,3% con i civici).
  - Test sul CAP stimato col punto più vicino (12.839 punti distinti, ciascuno escluso da sé stesso): lo stesso CAP nel 96,6% dei casi. Dei 57.405 civici applicati, 47.901 hanno un punto con CAP noto entro 100 m (mediana 37 m, 95° percentile 192 m).
  - **Conclusione:** il confronto con i redditi si fa **a livello di CAP (38 zone)**: punteggio dei servizi medio per CAP, calcolato sui civici assegnati a ciascun CAP (pesati con i residenti stimati), contro reddito per contribuente di quel CAP. Distribuire i redditi sui NIL richiederebbe ipotesi (peso per superficie o per residenti) e darebbe false precisioni; se serve, farlo come analisi secondaria e dichiararlo.
- Il CAP stimato per i civici resta una stima (96,6%): i confini veri non sono scaricabili (Poste Italiane non li pubblica liberamente). Non fatto: ricerca di confini CAP su altre fonti (ISTAT, Regione Lombardia), da valutare se serve più precisione.

#### 4. Popolazione per quartiere (NIL)

- `ds27-popolazione-residenti-cittadinanza-quartiere-serie-storica` (cartella `pop_cittadinanza_quartiere`): `ds27_pop_sto_quartiere.zip` (13 MB), estratto `estratto\ds27_pop_sto_quartiere.csv` (164 MB, 3.131.527 righe). Campi: `Anno` (1999-2025), `IdNil`, `Nil`, `Eta` (0-99 e "100 e più"), `Genere`, `Cittadinanza`, `Residenti`. Licenza CC BY.
  - **Ultimo anno: 2025, 1.399.079 residenti** (somma di `Residenti`, `Anno`=2025), in **87 NIL su 88**: manca il NIL 8 `PARCO SEMPIONE` (nessun residente). Per i NIL più piccoli i numeri sono bassi (min 38 residenti nel 2025, max 61.964).
  - Si può ricavare per ogni NIL: totale, età (anno per anno), genere, cittadinanza. Non c'è il reddito.
- `ds205-sociale-caratteristiche-demografiche-territoriali-quartiere` (cartella `pop_caratteristiche_quartiere`): 2011-2024, 1.243 righe, totale 2024 = 1.407.044 (campo `Totale`), con `Minori`, `Stranieri`, `65 e +`, `80 e +`, numero di scuole, `Area (metri quadrati)`. Ha 89 righe per anno: l'ultima è "N.D." (senza NIL, `Totale` vuoto). Utile per la superficie.
- Differenza di data: ds27 arriva al 2025, ds205 al 2024, i redditi sono del 2024 (anno di imposta) → per un confronto coerente usare 2024 per tutti.

#### 5. Confini

- NIL vigenti (`ds964-nil-vigenti-pgt-2030`, cartella `nil_vigenti`): `ds964_nil_wm.geojson` (88 poligoni, 1 MB; nonostante "wm" nel nome le coordinate sono in gradi EPSG:4326) e `ds964_nil_wm_4326.csv` (centroidi). Valido dal 5/2/2020, fonte PGT Milano 2030. Licenza CC BY. Campi `ID_NIL`, `NIL`. Esiste anche la versione "OBSOLETI" (`ds61`, non scaricata).
- Confine del Comune (`ds2841-confini-amministrativi-del-comune-di-milano`, cartella `confine_comune`): `confine_comune_milano_layer_0_confine_comune_milano.geojson`, 1 poligono, 1,9 MB, EPSG:4326, 19.553 vertici; la superficie calcolata dal poligono è circa 180,6 km². Attenzione: i campi `Shape_Area` (369.827.250) e `Shape_Length` (155.386) valgono circa il doppio e non sono in m² reali: non usarli. Licenza CC BY.

#### 6. Rete pedonale (OpenStreetMap)

- **Già scaricata dalla filiera 7** (`..\bici-auto-mezzi\`): non copiata, solo referenziata.
  - `C:\Users\davide\Desktop\ClaudeTower\milano-in-dati\bici-auto-mezzi\raw\osm_milano\milano_buffer.osm.gz` (17,9 MB, formato XML OSM compresso). Riquadro: lat 45,350-45,572, lon 8,99-9,33 (dichiarato nell'intestazione `<bounds>`; i nodi vanno da 45,35 a 45,572 e da 8,99 a 9,33): copre tutto il Comune con circa 2,5-3 km di margine. Contiene 779.196 nodi, 181.476 strade (way con tag `highway`), 4.469 relazioni (restrizioni/rotte bici). Estratto da `lombardia-latest.osm.pbf` (356 MB, Geofabrik, nella stessa filiera in `raw\osm_lombardia\`, scaricato 29/10/2026 17:21).
  - Percorribili a piedi: `footway` 73.376 tag, `residential` 24.802, `service` 33.415, `pedestrian` 2.866, `path` 2.927, `steps` 3.309, `crossing` (nodi) 40.175 ecc. (conteggio dei tag `highway=*` nel file, nodi e strade insieme). Le strade sono troncate al riquadro.
  - Sistema di riferimento: lat/lon OSM. Licenza ODbL: attribuzione obbligatoria, ridistribuzione con la stessa licenza. Se serve ritagliare di nuovo: comando in `..\bici-auto-mezzi\STATO.md`.
- **Limite:** il ritaglio tiene solo le strade e i nodi relativi (nessun punto d'interesse), per questo i servizi del bordo vanno presi dal file seguente.

#### 7. Effetto bordo e punti di interesse OSM

- File: `raw\osm_poi\overpass_poi_milano.json` (2,9 MB) = una sola interrogazione Overpass (`scripts\overpass_poi.py`), data base OSM 29/10/2026 16:36 UTC, rettangolo lat 45,36-45,56 / lon 9,00-9,32, 11.518 elementi. Tabella estratta e classificata: `raw\osm_poi\osm_poi_milano_estratto.csv` (campo `fascia`: dentro il Comune / fuori entro 1.500 m / fuori oltre).
- **Comuni confinanti** (confini OSM `admin_level=8`, `raw\osm_poi\overpass_comuni_admin8.json`, 3 MB; confinante = un vertice a meno di 150 m dal confine): Rozzano, Opera, Assago, San Donato Milanese, Buccinasco, Cesano Boscone, Peschiera Borromeo, Settimo Milanese, Segrate, Pero, Sesto San Giovanni, Novate Milanese, Baranzate, Trezzano sul Naviglio, Cusago, Corsico, Rho, Vimodrone, Cologno Monzese, Cormano, Bresso, Arese, Bollate, Cornaredo (24). Vicini ma non confinanti (entro 3 km): San Giuliano Milanese (616 m), Cinisello Balsamo, Pieve Emanuele, Cusano Milanino, Locate di Triulzi, Bareggio, Pioltello, Gaggiano, Paderno Dugnano, Cernusco sul Naviglio, Cisliano, Pregnana Milanese, Basiglio, Zibido San Giacomo, Senago. (La verifica è fatta sui vertici, non è una verifica ufficiale dei confini.)
- I servizi di questi comuni **non sono nei dati del Comune**. Chi abita al margine rischia un punteggio più basso solo perché il servizio più vicino è oltre il confine. OSM può riempire il bordo: nel rettangolo, fra 0 e 1.500 m fuori dal confine ci sono (campo `fascia`=`fuori_entro_1500m`, `collegamenti_risultati.json`, `OSM_poi_per_tag_e_fascia`): `amenity=pharmacy` 90, `amenity=school` 125, `amenity=kindergarten` 72, `amenity=library` 27, `amenity=doctors` 37, `amenity=post_office` 27, `amenity=marketplace` 10, `shop=supermarket` 77, `shop=bakery`/`butcher`/`greengrocer`/`convenience` (non riportati qui), `leisure=park` 337, `leisure=garden` 550, `leisure=sports_centre` 99, `leisure=swimming_pool` 107.
- **Non riempito ancora**, come da mandato: solo valutazione. Limiti di OSM: le scuole con tag `amenity=school` includono scuole di ogni grado senza una distinzione unica; i medici di base di fuori non sono su OSM in modo completo (`doctors` 37 entro 1,5 km); `amenity=post_office` mescola uffici e punti Poste/corrieri. Per scuole e farmacie OSM è il candidato migliore per il bordo (le farmacie OSM coincidono con quelle del Comune per il 98%, 413/422).
- Licenza OSM: ODbL (attribuzione, stessa licenza se si ripubblica).

#### 8. Licenze e ripubblicazione

- Dataset del Comune: **CC BY** (si può ripubblicare citando la fonte), eccetto: **farmacie CC0** (libere) e **medici di base CC BY-NC (uso non commerciale: non ripubblicare il grezzo, e comunque contiene nomi e date di nascita dei medici)**; `ds1863` e `ds1582` (scuole 2020/21) hanno licenza "altro (attribuzione)".
- Il file `ds27` e il CSV dei civici sono grandi (164 MB e 23 MB estratti): se si ripubblica qualcosa, solo risultati aggregati, non il grezzo.
- OSM: ODbL.

#### 9. Cosa non ho fatto / aperto

- Non ho scaricato i file JSON/RDF dei dataset (solo CSV e GeoJSON, che bastano).
- Non ho cercato i confini dei CAP su fonti diverse da Comune e OSM.
- Nessun calcolo di tempi di cammino (fase 2).
- Non ho scaricato `ds709` (servizi integrativi all'infanzia), né le liste di scuole paritarie più recenti (esistono per anno scolastico: `ds2286` infanzia paritarie 2021/22, `ds1582` 2020/21 qui scaricata). Le paritarie recenti sono già nei file scuole 2025/26 (`PARITARIA`, `TIPO` privati/enti religiosi).
- Il campo `Shape_Area` del confine comunale è circa il doppio della superficie vera (180,6 km² calcolati dal poligono): la superficie va calcolata dal poligono.
- I file `scuole_paritarie_2020`, `biblioteche_loc_2007` e `biblioteche_rionali_2013` sono solo di confronto: non ho fatto i controlli geografici su di loro (colonne e righe sì).

### Fase 2 e 3 — calcolo e pagina (2026-10-29)

- **Metodo**:
  - Rete pedonale OSM del filone 7: 647 mila nodi, 12.299 km.
  - 57.405 civici in vigore, agganciati alla rete (mediana 14,5 m).
  - 4,5 km/h, quindi 15 minuti = 1.125 m lungo le strade.
  - Un calcolo di distanza da tutti i servizi insieme per ogni tipo.
  - **10 tipi** di servizio: i tre mercati contano come uno; l'"11" del mandato era un errore del coordinatore.
  - Parchi da 5.000 m² in su, con l'ingresso dal bordo.
  - Abitanti 2025 di ogni NIL distribuiti in parti uguali sui suoi civici residenziali.
  - Dettagli in `citta-15-minuti/NOTE.md`, "FASE 2".
- **Risultati**:
  - Punteggio medio della città 8,97 su 10; il 35,2% dei residenti ha tutti e 10 i tipi entro 15 minuti.
  - La biblioteca è il servizio che manca: la raggiunge il 46,5% dei residenti (59% con le biblioteche OSM).
  - Redditi per CAP (38 zone, `cap_redditi_servizi.csv`): Spearman 0,54 (IC 95% 0,28-0,71) senza Cascina Merlata; il terzo più povero ha un punteggio di 8,7, il più ricco di 9,4; per la sola biblioteca la correlazione è 0,00.
  - Meglio serviti: Tibaldi, Porta Vigentina, Guastalla, Ortomercato, XXII Marzo. Peggio serviti: Chiaravalle, Muggiano, Parco Forlanini, Figino, Monluè.
- **Controlli**:
  - La distanza lungo la rete non è mai minore di quella in linea d'aria.
  - 20 civici ricalcolati uno per uno: differenza massima 0,005 minuti.
  - L'effetto bordo (servizi OSM entro 1,5 km fuori dal Comune) è trascurabile, salvo nei NIL minuscoli di confine.
- **Trappola Cascina Merlata** (controllo del coordinatore): nel registro dei civici del Comune ha solo 13 indirizzi, tutti in via Cristina Belgioioso. È il quartiere nuovo dell'ex villaggio Expo, e anche i servizi recenti mancano nei dati. Il suo punteggio di 0,33 non vale: è in grigio, fuori dalle classifiche e dal confronto con i redditi.
- **Classifiche**: entrano solo i NIL con almeno 30 civici e 1.000 abitanti (75 su 88).
- **Dati personali**: il file dei medici di base (nomi e date di nascita, licenza CC BY-NC) non è pubblicato; nel sito ci sono solo i tempi a piedi aggregati.
- Pagina `docs/citta-15-minuti/`, approvata da Davide dopo la "sorpresa".

### Fase 3 — servizi extra (2026-10-30)

- **Dieci servizi extra scelti da Davide**, con la quota di residenti entro 15 minuti:
  - aree gioco 99,6%;
  - aree cani 99,1%;
  - supermercati 96,4%;
  - metro 74,1%;
  - teatri e musei 72,5%;
  - BikeMi (dato 2022) 69,6%;
  - librerie 67,2%;
  - piscine 44,2%;
  - cinema 35,2% (29 aperti);
  - ospedali 32,5%.
- Il punteggio a 10 resta invariato (8,967). Punteggio esteso: in media 15,9 su 20; solo il 3,8% dei residenti li ha tutti e 20.
- **Reddito**: legame (Spearman, per CAP) di 0,54 con i servizi essenziali e di 0,88 con i soli extra. Il reddito conta poco per i servizi di base e molto per quelli in più. È un'associazione, non una causa.
- **Trappole**: il file ospedali della Regione ha x e y scambiate, è del 2018 e ha 3 sedi sbagliate. Le posizioni sono prese dal Comune (ds683, 2023); l'indicazione del pronto soccorso viene da OSM ed è incompleta.

- 2026-10-30 — **Esagoni cliccabili, esagoni premium, esagoni e reddito** (richiesta di Davide: i NIL restano la vista principale).
  - Clic su un esagono: scheda con punteggio su 10 e su 20, civici, CAP e reddito del CAP, minuti mediani per ognuno dei 20 servizi.
  - **Premium** = esagono in cui tutti i civici hanno 20 su 20 (media dei civici = 20). Sono 305 su 10.776, con 3.190 civici (5,6%). Sono in oro sulla mappa, in tutte e due le modalità.
  - Programma `scripts/f5_esagoni_reddito.py`: CAP dell'esagono = quello della maggioranza dei civici. Esce `docs/citta-15-minuti/data/esagoni_cap.json` e `out/esagoni_cap_reddito.csv`.
  - Risultati (Cascina Merlata esclusa): Spearman esagono-reddito del CAP 0,30 con i 10 essenziali e 0,71 con gli extra. Tutti i 305 premium sono nel terzo di esagoni con il reddito più alto: nessuno nei CAP sotto i 36.027 euro. Il 20122 Guastalla da solo ne ha 123. Quota della variabilità che sta tra un CAP e l'altro: 21% (10 essenziali), 53% (con gli extra).
  - **Trappole**: il reddito è del CAP, non dell'esagono (legame «ecologico»); i CAP ricchi sono anche quelli centrali, quindi il reddito non si separa dalla centralità. Scritto sulla pagina.

## 10. Violenza politica a Milano dal 1900

_Fonti, date di scarico, licenze, scelte, problemi. Cartella `violenza-politica/`._

- 2026-10-29 — Filone chiesto da Davide: dove e quando sono avvenuti gli attentati a Milano dal 1900, su una mappa collegata a Wikipedia. Si contano bombe, stragi e omicidi politici (scelta di Davide); non si contano ordigni inesplosi, incendi e gambizzazioni senza morti. Nome della cartella e della sezione: `violenza-politica` (scelta di Davide). Fonti: Wikidata e Wikipedia. La Global Terrorism Database (1970-2020) chiede la registrazione: non la usiamo, salvo che Davide si registri lui.
- 2026-10-29 notte — **Fase 1 e 2** (`violenza-politica/NOTE.md`, `pulito/eventi.csv`):
  - **65 eventi, 1919-2003, 167 morti indicati.** Per decennio: 1910 5, 1920 10, 1940 5, 1960 4, 1970 22, 1980 17, 1990 1, 2000 1; negli anni '50 nessuno.
  - **Fonti**: le tabelle di Wikipedia "Persone uccise negli anni di piombo", la "Cronologia dello squadrismo", le voci dedicate e Wikidata (39 eventi con QID). 21 eventi senza coordinate compaiono solo nell'elenco.
  - **Revisione del coordinatore** (`pulito/correzioni_coordinatore.csv`, applicata da `scripts/09_pubblica.py`):
    - Arena 1943, piazzale Loreto e viale Tibaldi 1944 passano dal tipo "strage/bomba" al nuovo tipo "rappresaglia o esecuzione";
    - l'agguato di via Schievano 1980 diventa "omicidio politico".
  - **Da decidere (Davide), prima di pubblicare**:
    1. L'agente ha aggiunto il tipo "scontro o custodia" (16 morti: polizia ai comizi del 1919-20, Pinelli, Saltarelli, Franceschi, Zibecchi, Luca Rossi, brigatisti uccisi negli scontri a fuoco…), che è fuori dalla definizione scelta (bombe, stragi, omicidi politici).
    2. Le rapine di autofinanziamento con morti (Saporito 1977, Carloni 1982) sono contate come omicidio politico.
    3. I casi "DA DECIDERE" in `esclusi.csv`: Ambrosoli, Abbruciati, Saronio, Lahderi, Pasqua Rossa.
  - **Mancano**: la bomba al Cova (1920) e l'attentato alla caserma Santa Barbara (2009), senza voce su it.wikipedia; il 1946-68 e il dopo 1993 sono poco coperti.
  - **Pagina** `docs/violenza-politica/` pronta e provata, **non pubblicata** in attesa dell'ok di Davide.
- 2026-10-30 notte — **Decisioni di Davide (con i clic)**:
  1. I morti negli scontri o in custodia contano a tutti gli effetti.
  2. Le rapine di autofinanziamento (Saporito 1977, Carloni 1982) restano, con la nota "rapina di autofinanziamento" (`pulito/correzioni_coordinatore.csv`, colonna `nota`).
  3. I 5 casi incerti (Saronio, Ambrosoli, Abbruciati, Lahderi, Pasqua Rossa) entrano, ciascuno con una nota "caso incerto"; li aggiunge l'agente che riempie i buchi.
  - **Pagina pubblicata** con 65 eventi; i casi incerti e le aggiunte arriveranno con il prossimo aggiornamento.
- 2026-10-30 notte — **Fase 3, buchi riempiti** (`violenza-politica/pulito/aggiunte_fase3.md`):
  - Ora 84 eventi (+19) e 202 morti indicati.
  - Aggiunti: bombe al Cova e a un albergo (1920); viale Abruzzi 1944; Volante Rossa 1947-49; Pasqua Rossa 1946; Ambrosoli, Lahderi e Abbruciati (con nota "caso incerto"); attentati con feriti 2009 (caserma Santa Barbara), 2017 e 2019 (Stazione Centrale).
  - Saronio resta escluso: la voce non dice che morì a Milano.
  - Per il 1900-1918 e il 1950-1968 non si è trovato nulla.
  - Conflitti tra le fonti risolti: Mazzanti a Milano (via Orseolo); Tavecchio, scontri l'11 marzo e morte il 14; Fiera 1928, 20 morti.
  - Pagina ripubblicata.

## 11. Film e libri ambientati a Milano

_Fonti, date di scarico, licenze, scelte, problemi. Cartella `film-e-libri/` (nome proposto dal coordinatore, da confermare con Davide)._

- 2026-10-29 notte — Avviata la fase 1 su richiesta di Davide ("continua, più agenti in parallelo"). Le fonti sono quelle dell'idea in attesa, nelle Decisioni generali.

### Fase 1 — scarico (2026-10-30)

**NOTE - Film e libri ambientati a Milano (fase 1: scarico e controllo)**

Data di scarico: 29/10/2026. Nessuna pagina del sito, nessun git. Tutti i numeri vengono da `pulito/_statistiche.json` (costruito da `scripts/costruisci_pulito.py`).

#### Risposta breve

- Film: **435** (in `pulito/film.csv`). Serie TV: 17 (`serie_tv.csv`). Libri: **280** righe (`libri.csv`: 125 da Wikidata/Wikipedia, 123 nuovi da Open Library, 32 nuovi da Library of Congress; 44 record LoC e 1 di Open Library erano gia fra i primi). Altro (videogiochi, quadri, opere liriche): 12 (`altro.csv`).
- Con un luogo **piu preciso di "Milano"**: solo **10 film** e **4 libri** (campo `ha_luogo_preciso`, tutti con coordinate). Per una mappa sono pochissimi. Gli altri dicono solo "Milano".
- Il collo di bottiglia e Wikidata: P840 (ambientazione) quasi sempre punta alla citta intera; solo 7 opere hanno un luogo interno (Teatro alla Scala, viale Bligny, Palazzo del Monte di Pietà, Mediolanum). P915 (luogo delle riprese) e piu preciso: 10 film su 83 hanno una piazza, una strada, una stazione o un teatro.
- Per mappare serve una fase 2 diversa (per esempio leggere le trame su Wikipedia o schedare a mano i casi famosi). Questo non e stato fatto.

#### Film per decennio (campo `decennio`, da `anno` = prima data di P577; 12 film senza data)

1930: 5 - 1940: 14 - 1950: 38 - 1960: 43 - **1970: 95** - 1980: 64 - 1990: 37 - 2000: 43 - 2010: 54 - 2020: 30.
Il picco degli anni Settanta (poliziotteschi, commedie) e netto. Dopo il 1990 c'e un calo e poi una ripresa.

#### Libri per decennio (242 con data su 280)

Prima del 1900: 25 - 1920: 1 - 1930: 2 - 1940: 8 - 1950: 4 - 1960: 12 - 1970: 17 - 1980: 17 - 1990: 34 - **2000: 58 - 2010: 55** - 2020: 9 (il decennio 2020 e ancora in corso).
Attenzione: i conteggi dei libri dipendono molto da chi ha schedato (Wikidata + Open Library), non misurano quanto si e scritto davvero.

#### Fonti, una per una

##### 1. Wikidata (SPARQL, CC0) - `raw/wikidata\`
- Endpoint `https://query.wikidata.org/sparql`. Filtro: opere con P840 o P915 che puntano a Milano (Q490) o a un luogo con P131* = Milano (6.486 luoghi in Milano su Wikidata).
- File: `luoghi_p840.json` (1,8 MB), `luoghi_p915.json` (0,4 MB), `opere_*.json` (titoli it/en, classi, anno, regia/autore, genere, IMDb id, link Wikipedia), `etichette_extra.json`. Totale 3,4 MB.
- Risultato: **393 opere** (339 con P840, 83 con P915; sovrapposte 29). Classi (campo `tipo_wikidata`): 291 film, 70 "opera letteraria", 11 serie TV, 2 miniserie, resto vario.
- Completezza: Wikidata e **incompleto**. Dei 484 articoli nelle categorie di it.wikipedia, 196 non hanno P840/P915 dentro Milano (116 non hanno P840 per niente, 80 lo hanno ma su altro luogo, es. Q220 Roma). Quindi Wikidata da solo perde circa un terzo.
- Licenza: CC0, si puo ripubblicare.
- Trappole: (a) un film con piu P31/piu luoghi genera piu righe: il file `luoghi_p840.json` ha 2.025 righe per 339 opere; si deduplica per QID (fatto). (b) Alcuni libri e film non hanno etichetta italiana/inglese (restano col QID come titolo). (c) Le serie TV non hanno P577 (hanno P580, data d'inizio, non scaricata): solo 3 su 17 hanno l'anno. (d) Il numero di "libri" in Wikidata e basso: i romanzi usano quasi sempre "opera letteraria" (Q7725634) e P840 e raro.
- Non usato: query con P31/P279* sulle classi (andava in timeout; basta P31 diretto, controllato).

##### 2. Categorie di it.wikipedia (API MediaWiki) - `raw/wikipedia\`
- `categorie.json`: "Film ambientati a Milano" 351 pagine, "Film girati a Milano" 156, "Romanzi ambientati a Milano" 71, "Opere ambientate a Milano" (1 pagina + 4 sottocategorie), "Serie televisive ambientate a Milano" 2, "Opere teatrali ambientate a Milano" 9. La categoria "Opere letterarie ambientate a Milano" **non esiste** (0 pagine). Profondita 2: le sottocategorie non hanno altre sottocategorie. Totale 484 pagine uniche; una ("Rider (film)") senza QID.
- `pagine_qid.json` (QID Wikidata di ogni pagina), `mancanti_wikidata.json` (dati base delle 196 pagine fuori da Wikidata-Milano).
- Resa: film solo da categoria 142; da Wikidata e categoria insieme 256; solo Wikidata 37. Libri: solo categoria 46, entrambe 29, solo Wikidata 50.
- Licenza: i nomi delle pagine/categorie sono fatti; il testo di Wikipedia e CC BY-SA. Non abbiamo scaricato testi, solo titoli e appartenenza alle categorie.
- Trappola: "Film girati a Milano" contiene film girati a Milano ma ambientati altrove; la categoria dice dove si gira, non dove si svolge la storia. Nel CSV l'origine e nel campo `fonte_itwiki_categoria`.

##### 3. Open Library - `raw/openlibrary\` (2,1 MB)
- API `https://openlibrary.org/search.json`, 1 richiesta ogni 2 s. Query: `place:"Milan (Italy)"` 2.738 libri; `subject:"Milan (Italy)"` 1.578; `place:"Milano"` 46; `subject:"Milano"` 710; `subject:"Milan (Italy) -- Fiction"` solo **2**; `place:"Milan (Italy)" AND subject:fiction` 82. Unione: **4.562 libri** (tutti in `pulito/openlibrary_tutti.csv`).
- Il soggetto esatto "Milan (Italy) -- Fiction" quasi non esiste su Open Library: i romanzi sono etichettati con soggetti separati (Fiction + luogo Milan). Ho preso come narrativa i libri con un soggetto che contiene fiction / narrativa / novel / romanz / racconti / detective / mystery: **124**, di cui 1 gia in Wikidata/Wikipedia (agganciati per titolo e cognome). 123 sono nuovi in `libri.csv`.
- Trappole: il luogo "Milan (Italy)" vale anche per "Ducato di Milano" (romanzi storici su Leonardo, Sforza), per libri di storia o per opere solo citate; non e sinonimo di "ambientato a Milano". Il controllo manuale e necessario. Molti libri sono inglesi di serie rosa (Harlequin) con un tocco milanese.
- Licenza: Open Library dichiara i metadati liberi (pubblico dominio/CC0); da verificare nei termini prima di ripubblicare.

##### 4. Library of Congress - `raw/loc\` (0,2 MB)
- L'API `loc.gov/books` risponde 403 (Cloudflare "Just a moment"): **non aggirato**, come da regole. Usato invece il catalogo pubblico SRU `http://lx2.loc.gov:210/lcdb` (nessun login).
- `bath.subject="Milan (Italy)--Fiction"`: **76 record** (tutti scaricati, 2 file XML; 44 agganciati a libri gia presenti, 32 nuovi). `bath.subject="Milan (Italy)"` in generale: 4.830 (solo conteggio in `tutti_milan_italy_conteggio.xml`).
- Licenza: record bibliografici della LoC (opera del governo USA, pubblico dominio); la condizione esatta non e stata verificata.

##### 5. SBN OPAC - `raw/sbn\` (0,2 MB, solo conteggi)
- Stessa interfaccia JSON della fase scala (`opac.sbn.it/opacmobilegw/search.json`, parametro `subject`), cliente educato (3 s). Conteggi in `raw/sbn/_conteggi.json`: "Milano - Narrativa" 6, "Milano - Romanzi" 3, "Milano - Racconti" 6, "Milano - Letteratura" 63, "Milano - Film" 29, "Milano - Cinema" 31, "Milano" 30.987.
- Fattibile ma inutile per i romanzi: i soggetti italiani per la narrativa non portano il luogo, quindi quasi nessun romanzo e indicizzato come "Milano - Narrativa". Il parametro `subject` sembra anche abbastanza largo (alcuni risultati non c'entrano: "romanzi cavallereschi"). Non entra in `libri.csv` (colonna `fonte_sbn` vuota). Utile al massimo per saggi su Milano e cinema.
- Licenza: non verificata (fase 1 solo conteggi).

##### 6. Lombardia Film Commission e Comune di Milano
- Il sito vero e `https://www.filmcomlombardia.it` (i domini lombardiafilmcommission.* non esistono). Ha un database di location (oltre 25.000 foto secondo la stampa) e un elenco "produzioni", ma il suo `robots.txt` dice `User-agent: * Disallow: /`: **tutto vietato ai programmi**. Non scaricato (ho letto solo la home e il robots.txt). Nessun download aperto. Possibile contatto: filmcom@filmcomlombardia.it (da fare solo se Davide vuole).
- Portale open data del Comune (CKAN): ricerche "riprese", "set cinematografici", "film", "fiction", "audiovisivo" = 0 risultati; "cinema" 3 risultati non pertinenti (ingressi spettacoli, musei). Esistono solo "Occupazioni suolo temporanee straordinarie 2020 e 2021", che non riguardano le riprese. Elenco delle ricerche in `raw/altro/ckan_milano_ricerche.json`.
- dati.lombardia.it (Socrata): "film", "riprese", "audiovisivo" 0; "cinema" solo cinema di altri comuni.
- IMDb: non usato.

#### Cosa manca

- Luoghi precisi: vedi sopra, 14 opere su circa 730.
- Serie TV: anno quasi sempre mancante; 17 sono poche (Wikipedia ne ha 2 in categoria).
- Non cercati: categorie di en.wikipedia (es. "Films set in Milan"), altri sottoinsiemi di Wikidata (P840 su luoghi senza P131 verso Milano, per esempio un quartiere o una via senza "comune"), cortometraggi e documentari fuori dalla classe film, fumetti, canzoni.
- Libri: nessun controllo se l'ambientazione e davvero Milano; la fonte forte e Wikidata/Wikipedia (125), Open Library e LoC sono rumorosi.
- Titoli senza etichetta: pochi (es. `Q17150542`, `Q18327213` rimasti col solo QID).

#### File

- `pulito\film.csv`, `serie_tv.csv`, `libri.csv`, `altro.csv`: una riga per opera, colonne `fonte_wikidata_P840`, `fonte_wikidata_P915`, `fonte_itwiki_categoria`, `fonte_openlibrary`, `fonte_loc`, `fonte_sbn`, `imdb_id` (solo identificatore, nessun dato IMDb), `luogo_preciso`, `lat_lon_primo_luogo_preciso`.
- `pulito\openlibrary_tutti.csv` (4.562 righe, con colonna `narrativa_probabile`), `pulito\_statistiche.json`.
- Programmi in `scripts\`; `raw\` non va pubblicato intero (le parti Wikipedia/Open Library sono comunque ripubblicabili, vedi licenze sopra).

### Fase 2 — luoghi e pagina (2026-10-30)

- I luoghi precisi di Milano sono estratti dalle voci di Wikipedia (trama, produzione, riprese) con un elenco di luoghi preparato da noi (stradario, NIL, luoghi OSM, monumenti). Le opere con un luogo preciso passano da 14 a 185 (144 film e serie, 37 libri): 426 collegamenti opera-luogo, 179 luoghi diversi.
- Precisione controllata a mano: 28 su 30 nell'ultimo giro, 111 su 120 su quattro giri.
- Luoghi più raccontati: Stazione Centrale 26, Scala 26, Duomo 23, San Siro 13, San Vittore 12, San Babila 11.
- Le frasi di Wikipedia restano solo sul PC (`pulito/_frasi_locali.csv`); nel sito ci sono solo fatti e link.
- **Nome della sezione scelto da Davide: `milano-raccontata`** (pagina `docs/milano-raccontata/`); la cartella dei dati resta `film-e-libri/`.

## 12. Prezzi delle case dal 2004

_Fonti, date di scarico, licenze, scelte, problemi. Cartella `prezzi-case/` (nome scelto da Davide); i file OMI scaricati da Davide con SPID vanno in `prezzi-case/omi_da_davide/`._

- 2026-10-30 — Filone chiesto da Davide (nella sua richiesta "filone 10", rinumerato 12 perché il 10 è la violenza politica e l'11 Milano raccontata). Domanda: come sono cambiati i prezzi zona per zona dal 2004, e se le zone vicine a cose nuove (M4, M5, parchi, riqualificazioni, Area C) si sono mosse diversamente.
- **Regole specifiche**:
  - Le quotazioni OMI sono stime, non prezzi di vendite reali: va sempre scritto accanto ai grafici.
  - Per la M4 si presenta un confronto, non una prova.
  - Prima del sito, Davide riceve la cosa più sorprendente in due righe e dà l'ok.
  - Niente SPID per Claude: gli scarichi con SPID li fa Davide.
- Avvio: si fa solo la parte senza SPID (Davide, consumo oltre il 90%).

### Fase 1 — raccolta (2026-10-30)

**Prezzi delle case a Milano dal 2004: note sulla fase 1 (scaricamento e preparazione)**

Data: 30 ottobre 2026. Cartella: `prezzi-case\`. Nessuna analisi dei prezzi fatta: mancano ancora le quotazioni OMI (servono lo SPID di Davide, vedi `COSA_SCARICARE.md`).
Come leggere: ogni numero dice da quale file e da quale campo viene. Tutti i programmi sono in `scripts\`, il comando per rifare tutto è in `STATO.md`.
Nessun servizio con SPID o con registrazione è stato usato. Pause di 2-5 secondi tra le richieste, User-Agent dichiarato, nessun errore "troppe richieste".

#### In breve

1. **Le quotazioni OMI (prezzi di vendita e affitti per zona) si possono avere solo con SPID/CIE/credenziali Entratel/Fisconline.** Disponibili dal 1° semestre 2004 (pagina "Forniture dati OMI", aggiornata 5/10/2026), ultimo semestre pubblicato: 2026/1. Licenza CC BY 4.0. Tocca a Davide: `COSA_SCARICARE.md`.
2. **I perimetri delle zone per Milano li ho presi io, senza login**, dal servizio di mappa pubblico: 32 semestri, dal 2010/2 al 2026/1. Prima del 2010/2 non esistono.
3. **Le zone cambiano molto**: 55 zone fino al 2013/2, 41 dal 2014/1, 43 dal 2024/2. Solo 2 zone su 55 sono confrontabili uno-a-uno dal 2010 a oggi; dal 2014/1 in poi 29 zone su 43 sì. Niente viene unito in silenzio: `pulito\zone_non_1a1.csv`.
4. **Compravendite (NTN) di Milano**: serie trimestrale 2004-2026, aperta, solo per tutto il comune. Per zona OMI non esiste.
5. **Inflazione ISTAT** (FOI senza tabacchi) raccordata tra le basi: mensile dal 12/2003 al 9/2026, annuale 1996-2025.
6. **Fermate metro con data di apertura**: 134 fermate (M1-M5), `pulito\fermate_metro.csv`.
7. **Pipeline pronta** e provata su un campione FINTO e su 6 semestri veri (copie di terzi, solo come prova): legge i semestri, tiene solo Milano, calcola centro e ampiezza, reale, rapporto affitto/prezzo.

---

#### 1. Quotazioni OMI (NON scaricate: serve lo SPID)

- Pagina: https://www.agenziaentrate.gov.it/portale/it/web/guest/schede/fabbricatiterreni/omi/forniture-dati-omi (letta il 30/10/2026, salvata in `raw\pagine_ae\forniture.html`).
- Dice: download gratuito delle quotazioni "a partire dal 1° semestre 2004"; perimetri (file KML) "dal 2° semestre 2010" per tutta l'Italia, una provincia o un comune; volumi di compravendita (NTN) per comune "dall'annualità 2011" (esclusi i comuni dei territori col sistema tavolare). Accesso: "utenti che accedono ai servizi telematici nell'area riservata". Licenza: CC BY 4.0, da citare «Agenzia delle Entrate – OMI».
- Come funziona (articolo Eutekne del 6/4/2018, da riverificare perché vecchio): ambito = Italia / area / regione / provincia / comune; risultato = un .zip con 2 CSV, `VALORI` e `ZONE`; ogni richiesta si scarica **una sola volta, entro 7 giorni**.
- Formato di un file vero (visto su copie di terzi, 2016-2018): separatore `;`, prima riga di titolo, intestazione `Area_territoriale;Regione;Prov;Comune_ISTAT;Comune_cat;Sez;Comune_amm;Comune_descrizione;Fascia;Zona;LinkZona;Cod_Tip;Descr_Tipologia;Stato;Stato_prev;Compr_min;Compr_max;Sup_NL_compr;Loc_min;Loc_max;Sup_NL_loc;`, numeri con la virgola. Milano = `Comune_cat` `F205`. Nome file: `QI_<numero richiesta>_1_<anno><semestre>_VALORI.csv` / `_ZONE.csv`.
- Per i semestri **prima del 2016** il "tracciato ante 2016" dell'Agenzia (https://github.com/ondata/quotazioni-immobiliari-agenzia-entrate/blob/master/doc/Tracciato_record_dati_ante2016.pdf, copia di terzi di un documento dell'Agenzia, salvato in `raw\ondata_mirror_schema\`) descrive campi separati da `|` con nomi diversi (`VALMIN`, `VALMAX`, `LOCMIN`, `LOCMAX`, `COD_TIP_PREV`...). **Non ho visto un file vero di quel periodo**: il lettore è scritto sul tracciato ma non provato su dati veri.
- Il manuale OMI 2025 (PDF) dice che il volume è proprietà dell'Agenzia e non si riproduce senza autorizzazione: vale per il testo del manuale, non per i dati (che sono CC BY 4.0).
- **Copia di terzi** (6 semestri 2016/1-2018/2, 12 MB): repository "ondata/quotazioni-immobiliari-agenzia-entrate" su GitHub, `rawData\2016-1.zip ... 2018-2.zip`, scaricati il 30/10/2026 in `raw\ondata_mirror_rawdata\`. Il progetto scrive che la licenza non è chiarita (ma i dati originali sono CC BY 4.0 per l'Agenzia). Non verificabile contro gli originali. Servono come prova del programma, non come fonte finale.

#### 2. Perimetri delle zone OMI di Milano (scaricati, senza login)

- Fonte: servizio di mappa pubblico dell'Agenzia, `https://www1.agenziaentrate.gov.it/servizi/geopoi_omi/zoneomi.php?richiesta=6&codcom=F205&semestre=<AAAAS>` (è la stessa chiamata che usa la mappa; l'ho trovata leggendo `js\cittadino.js` della pagina, salvato in `raw\geopoi_probe\`). Scaricato il 30/10/2026.
- File: `raw\geopoi\F205_<AAAAS>.json`, 32 file, circa 35 MB. Da `20102` (2010 2° sem.) a `20261` (2026 1° sem.). Per `20101` e prima la risposta è vuota (coerente con "dal 2° semestre 2010").
- Il menu della mappa elenca solo 2016/1-2026/1 (campo `SEMESTRE` di `zoneomi.php?richiesta=5`), ma il servizio risponde anche per i semestri 2010/2-2015/2: li ho usati. Non è una funzione dichiarata: andrà citato come "servizio di mappa GEOPOI".
- Licenza: banche dati OMI CC BY 4.0 (stessa pagina "Forniture"). Ripubblicabile citando la fonte.
- **Il download ufficiale in KML/GML (`perimetri.php?...&formato=kml`) non funziona oggi**: 4 prove su Milano (2016/1, 2025/2, formato kml e gml) hanno dato errore 500 con il testo "Impossibile creare l'archivio ZIP". Ho usato i dati JSON della mappa. Se Davide vuole i KML ufficiali: stessa pagina "Forniture dati OMI", sezione "Perimetri di Zona" (SPID).
- **Trappola dei dati:** ogni zona arriva come un solo `Polygon` con più anelli, dove gli anelli sono spesso pezzi staccati, non buchi. Letto come GeoJSON normale, l'area totale di Milano scende a circa 100 km² (e per qualche semestre a 52 km²) invece di 181,8 km². Il programma `05_zone_corrispondenza.py` usa la regola pari/dispari sugli anelli: l'area torna a 181,3-181,8 km² in tutti i 32 semestri (campo `area_totale_km2` in `pulito\zone_periodi.csv`).
- Controllo con file veri: per il 2018/2 i 41 codici zona dei perimetri coincidono esattamente con i 41 codici del file `ZONE` ufficiale (copia di terzi). Le zone con valori sono 40: la zona rurale `R2` non ha quotazioni.

#### 3. Corrispondenza tra zonizzazioni (`pulito\zone_*.csv`)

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

#### 4. Compravendite (NTN), Comune di Milano

- Serie nuova 2011-2024 (definitiva): `raw\omi_ntn\RESIDENZIALE_DEFINITIVO_2011_2024.zip` (146 kB), file `RES.csv`; provvisoria 2025-2026: `raw\omi_ntn\RESIDENZIALE_2025_2026_PROVV.zip` (49 kB). Anche non residenziale (`NON_RESIDENZIALE_*.zip`, 255 kB e 63 kB), non elaborato. Pagina: https://www.agenziaentrate.gov.it/portale/schede/fabbricatiterreni/omi/banche-dati/volumi-di-compravendita (letta il 30/10/2026). Link diretti, nessun login.
- Serie vecchia 2004-2016: `raw\omi_ntn_archivio\Residenziale_<anno>.xls` (13 file + `Residenziale_2000-2003.xls`, 2 MB), dalla pagina "Archivio volumi di compravendita". Foglio 1 = trimestrale.
- Livello: provincia e capoluogo (campo `Cap` = `cap`, riga `Prov` = `MI`). Il capoluogo di Milano è il Comune di Milano. **Non c'è dato per zona OMI né per quartiere.**
- Elaborato in `pulito\ntn_milano_trimestrale.csv` (114 righe), campi `anno`, `trimestre`, `serie`, `ntn_capoluogo`, `ntn_provincia`. Le serie NON sono fuse: dove si sovrappongono (2011-2016) `pulito\ntn_milano_confronto_2011_2016.csv` mostra le differenze: media -0,25%, da -1,27% a +0,87% (24 trimestri). Per il 2011-2016 conviene la serie nuova.
- Totali annui capoluogo (campo `ntn_capoluogo`, somma dei trimestri): 2004: 24.966; 2008: 18.977; 2012: 14.575 (minimo, serie nuova); 2019: 26.232; 2020: 21.650; 2022: 28.617; 2024: 24.003; 2025 (provvisorio): 25.173. Il 2026 ha solo 2 trimestri (12.388).
- Licenza: la pagina non la scrive per questi file; la pagina "Forniture dati OMI" dice che le banche dati OMI sono CC BY 4.0. Da citare «Agenzia delle Entrate – OMI».

#### 5. Inflazione ISTAT (FOI senza tabacchi)

- Fonte: ISTAT, servizio SDMX `https://esploradati.istat.it/SDMXWS/rest/data/IT1,<flusso>,1.0/<chiave>`, scaricato il 30/10/2026 in `raw\istat\`:
  - `169_748_DF_DCSP_FOI1B2025_1.m.csv` (906 kB): mensile, 4 basi concatenate, 2003-12 -> 2026-09; `169_748_DF_DCSP_FOI1B2025_2.m.csv` (874 kB): la stessa serie in versione "tutte le basi 1996-2025" (non usato); `169_745_DF_DCSP_FOI1B2015_1.m.csv` (444 kB): base 2015 fino al 2025 (non usato, serve da controllo);
  - `169_750_DF_DCSP_FOI2B2025_1.csv` (62 kB): medie annue 1996-2025.
- Voce usata: `ECOICOP_2` = `00ST` (tutti i prodotti senza tabacchi), `MEASURE` = 4 (indice). Basi: 1995, 2010, 2015, 2025 (mensile: campo `DATA_TYPE` 4, 11, 55, 101; annuale: 5, 12, 56).
- Raccordo (`scripts\03_istat_foi.py`): il coefficiente tra una base e la precedente è la media dell'anno-base nella serie precedente diviso 100, come fa ISTAT; poi tutto è portato a 2025 = 100. Risultato in `pulito\foi_mensile.csv` e `pulito\foi_annuale.csv` (indice originale e raccordato).
- Controllo: le variazioni a 12 mesi ricalcolate coincidono con quelle pubblicate da ISTAT (campo `MEASURE` 7): 12/2010 1,92% (ISTAT 1,9), 1/2026 0,81% (0,8), 9/2026 4,04% (4,0); annuale 2025 su 2024 +1,4%. Media 2025 dei mesi = 100,00.
- Licenza: CC BY 4.0 (https://www.istat.it/note-legali/, letta il 30/10/2026). Ripubblicabile citando ISTAT.
- Trappola: il server ISTAT con chiave "tutto" non risponde entro 90 secondi per i flussi mensili; con chiave `M.IT.....` e `startPeriod=2003-12` ha risposto in circa 2 minuti.

#### 6. Fermate della metro con data di apertura

- Fermate, nomi e coordinate: GTFS del Comune (AMAT) già scaricato dalla filiera 7, letto in sola lettura (`..\bici-auto-mezzi\raw\gtfs\ext_comune_new`, versione 425 del 26/10/2026); estratto l'ordine delle fermate in `raw\gtfs_metro_estratto\metro_stop_ordine.csv`.
- Date di apertura: tabelle "Apertura" e "Le date delle aperture" delle voci it.wikipedia Linea M1-M5 (lette via API, `raw\wikipedia_metro\`), controllate con en.wikipedia (Line 4 e 5) e articoli di stampa. Le date sono fatti, ma la fonte è Wikipedia (CC BY-SA): il testo non va copiato, i fatti sì.
- Risultato: `pulito\fermate_metro.csv`, 134 fermate (M1 38, M2 35, M3 21, M4 21, M5 19), campi `linea`, `fermata`, `lat`, `lon`, `data_apertura`, `tratta`, `fonte`. Tutte le fermate del GTFS hanno una data; nessuna senza. Alcune fermate sono fuori dal Comune di Milano (es. Rho, Pero, Sesto, Cologno, Gessate, Assago): da filtrare nel passo spaziale. Nello stesso nome la stazione di interscambio compare una volta per linea.
- **Date M4** (campo `data_apertura`): 26/11/2022 Linate Aeroporto, Repetti, Stazione Forlanini, Argonne, Susa, Dateo; 4/7/2023 Tricolore, San Babila; 12/10/2024 le altre 13 (Sforza-Policlinico ... San Cristoforo). Confermate da it.wikipedia, en.wikipedia, VareseNews/Il Giorno.
- **Date M5**: 10/2/2013 Bignami-Zara (7 fermate); 1/3/2014 Isola e Garibaldi FS; 29/4/2015 Domodossola, Lotto, Segesta, San Siro Ippodromo, San Siro Stadio; poi Portello 6/6/2015, Cenisio 20/6/2015, Gerusalemme 26/9/2015, Monumentale 11/10/2015, Tre Torri 14/11/2015.
- **Aperture dopo il 2004 sulle linee vecchie**: M1 Rho Fieramilano 14/9/2005 (provvisoria dal 30/3/2005) e Pero 19/12/2005; M2 Abbiategrasso 17/4/2005 (**dubbio**: la voce it.wikipedia scrive 17 aprile nel testo e 17 marzo nell'elenco; scelto aprile perché è una domenica) e Assago Milanofiori Nord e Forum 20/2/2011; M3 Dergano, Affori Centro, Affori FN, Comasina 26/3/2011.
- Non verificate con fonti ufficiali del Comune/ATM/MM: le pagine ufficiali non sono state lette (nessuna è servita per decidere). Per le date a giorno preciso delle aperture pre-2004 non ho fatto controlli incrociati: non servono per l'analisi dal 2004.

#### 7. Riuso di materiale di altri filoni (solo riferimenti, niente copie)

`pulito\riferimenti_riuso.csv` elenca i percorsi assoluti: parchi, servizi e punteggi "15 minuti" (filone 9), redditi per CAP (filone 9: attenzione, sono per CAP e non per quartiere), confine del Comune e NIL vigenti (filone 9), varchi e ingressi di Area C (filone 6), GTFS (filone 7).

#### 8. Pipeline pronta (codice)

- Programmi in `scripts\` (Python 3.12, `python -I`): `01_metro_da_gtfs.py`, `02_fermate_metro.py`, `03_istat_foi.py`, `04_ntn_milano.py`, `05_zone_corrispondenza.py`, `06_leggi_omi.py`, `07_prezzi.py`, `esegui_pipeline.py`. Prova: `scripts\test\make_fake.py` crea un campione finto in `test_finto\`.
- Cosa calcola `07_prezzi.py`: per ogni semestre/zona/tipologia/stato, **centro = (min+max)/2**, **ampiezza = max-min** e ampiezza relativa; versione **reale in euro 2025** (media FOI del semestre); **resa lorda annua = affitto centro × 12 / prezzo centro** e anni di affitto per pagare il prezzo; riga di stato prevalente (`Stato_prev` = P); mediana NON pesata fra le zone (non è il prezzo medio della città: non esistono pesi per zona).
- Un valore 0 o vuoto vuol dire "dato assente", non zero: diventa vuoto e la riga è segnalata (`flag_compr`, `flag_loc`).
- Prove fatte: (a) campione finto di 4 semestri (3 nel formato `;`, 1 nel formato `|` inventato, uno dentro uno zip in cp1252, con righe di un altro comune da scartare e una zona divisa in due) → tutto letto, zona divisa segnalata in `zone_non_1a1.csv`; (b) 6 semestri veri 2016/1-2018/2 (copie di terzi): 2.811 righe di Milano, nessun duplicato, nessun minimo > massimo, 40 zone con valori per semestre; esempio zona `B12`, abitazioni civili, stato prevalente: 8.100 euro/m² nel 2016/1 e 8.150 nel 2018/2 (centro di min e max; campo `Compr_min`, `Compr_max`), che in euro 2025 sono 9.866 e 9.660.
- Controlli scritti in chiaro in `pulito\omi_controlli.txt` dopo ogni lettura: buchi di semestri, righe doppie, minimo > massimo, zeri, cambi dei codici zona.

#### Trappole dei dati (riassunto)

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


- 2026-10-30 — **Quotazioni OMI dalla consultazione pubblica, senza SPID.** Fonte: le pagine "stampaomi.php" del servizio GEOPOI, CC BY 4.0, una richiesta ogni 2,5-3 s (dettagli in `prezzi-case/STATO.md`). Il servizio pubblico non ha valori per il 2004 e il 2005, quindi la serie parte dal 2006/1: 41 semestri.
- 2026-10-30 — **Pagina pubblicata** (`docs/prezzi-case/`, programma `scripts/10_pagina.py`; Davide ha detto sì prima della fine degli scarichi di uffici e capannoni).
  - Sorpresa: in euro 2025 la mediana delle zone (abitazioni civili) è 3.363 €/m² nel 2006/1, 3.206 nel 2021/2 e 3.929 nel 2026/1 (+22,5% in meno di cinque anni). In euro del momento 2.400 → 4.000 (+67%), in euro 2025 solo +17%.
  - Dal 2014/2 il centro (B12) fa −1,3%; C19 Tabacchi-Sarfatti +53%, C16 +48%, C18 +45%; mediana delle 31 zone confrontabili +27%.
  - M4 (confronto, non prova): dopo il 2021 +13,9% contro +20,8% (altra metro) e +18,1% (senza metro). Prima del 2021 le zone M4 erano già avanti: +4,2% / +1,2% / −0,2%.
  - Anni di affitto per pagare la casa: circa 25, sempre tra 25 e 27 dal 2006; per zona da 19 a 30. Negozi: prezzo reale −4%, affitto +27%. Compravendite (NTN): minimo 14.575 nel 2012, massimo 28.617 nel 2022.
  - **Trappola**: tra 2014/1 e 2014/2 la mediana sale del 9,6% nominale, ma le 35 zone rimaste uguali sono ferme (+0,0%). Il salto è un effetto del cambio delle zone, non dei prezzi; è scritto sulla pagina. Nel 2024/2, invece, sulle zone uguali la crescita è in parte vera (+4,1% reale).
  - **Da fare**: quando finiscono gli scarichi di uffici (T) e capannoni (P), rilanciare 08c, la pipeline, `09_crescita_e_m4.py` e `10_pagina.py`. La sezione "Uffici e capannoni" compare da sola (soglia: 8 semestri e 10 zone).
- 2026-10-30 — **Uffici e capannoni aggiunti.** Scarichi finiti: 7.992 pagine, 24.556 righe, 41 semestri, quattro classi (abitazioni, negozi, uffici, capannoni), nessun errore, 5 controlli a mano su 5 uguali. Rilanciati 08c, pipeline, 09 e 10: sono cambiati solo `riepilogo.json` e `serie_citta.csv`; i numeri di case e negozi sono identici.
  - Dal 2006/1 all'ultimo semestre, in euro 2025 (mediana delle zone che hanno quel tipo): uffici prezzo −12% e affitto +12%; uffici strutturati −15% / −10%; laboratori −25% / −15%; capannoni tipici (fino al 2024/1) −26% / −18%; capannoni industriali −38% / −31%.
  - **Trappola**: le zone con capannoni industriali passano da 43 a 24 (le aree industriali spariscono o vengono riclassificate). La mediana cambia anche perché cambiano le zone: si legge solo l'andamento generale. La pagina scrive sotto ogni tipo quante zone ci sono all'inizio e alla fine.
  - Pagina: aggiunta per ogni tipo una riga con prezzo, affitto e numero di zone; sistemati i numeri dell'asse degli affitti (prima 6,5 appariva come "6").

## 13. La neve (e la nebbia) a Milano

_Fonti, date di scarico, licenze, scelte, problemi. Cartella `neve-e-nebbia/`._

- 2026-10-30 — Filone chiesto da Davide (nella sua richiesta numerato 11; rinumerato perché 10-12 erano già occupati). Domanda: quanti giorni di neve per inverno dagli anni '50, se nevica meno o diversamente; con la stessa fonte (NOAA, Linate e Malpensa) i giorni di nebbia. Attenzione ai cambi di strumento (osservatore umano poi sensori automatici). Nomi delle cartelle scelti da Davide ("cinema" diventa `cinema-spariti`). Fase 1: solo raccolta, poi un riassunto e la cosa più sorprendente prima di grafici e pagine.

### Fase 1 — raccolta (2026-10-30)

**Neve e nebbia a Milano - note della fase 1 (raccolta e controllo)**

Domanda: a Milano nevica meno, o in modo diverso (meno episodi ma più forti)? E "che fine ha fatto la nebbia?".
Stato: fase 1 finita il 30/10/2026. Nessun grafico, nessuna pagina. Tutto scaricato in blocco con programmi (nessun login, nessuna registrazione).

#### 1. Fonti, indirizzi, data di scarico (30/10/2026)

| Fonte | Indirizzo | Cosa è | File scaricati |
|---|---|---|---|
| NOAA ISD (Integrated Surface Database), versione completa (non "Lite": la Lite non ha il tempo presente) | https://www.ncei.noaa.gov/pub/data/noaa/AAAA/USAF-WBAN-AAAA.gz | osservazioni orarie/tri-orarie, un file per stazione e anno | `raw\noaa\isd\160800-99999\` (80 file, 21 MB), `raw\noaa\isd\160660-99999\` (60 file, 22 MB), `raw\noaa\isd\160810-99999\` (9 file, 1,4 MB) |
| NOAA GSOD (Global Summary of the Day) | https://www.ncei.noaa.gov/data/global-summary-of-the-day/access/AAAA/16080099999.csv | riassunto giornaliero (flag FRSHTT, SNDP, VISIB, PRCP, TEMP) | `raw\noaa\gsod\16080099999\` (69 file, 5,5 MB), `...\16066099999\` (60 file, 4,9 MB), `...\16081099999\` (9 file, 0,4 MB) |
| Storia delle stazioni ISD | https://www.ncei.noaa.gov/pub/data/noaa/isd-history.csv (e .txt) | date di inizio/fine, coordinate, quota | `raw\isd_history\isd-history.csv` (2,9 MB) |
| Inventario ISD | https://www.ncei.noaa.gov/pub/data/noaa/isd-inventory.txt | n. osservazioni per mese | `raw\isd_history\isd-inventory.txt` (17,8 MB). TRAPPOLA: per queste stazioni mostra solo il 2020-2025, non è usabile per gli anni vecchi; i conteggi veri li ho fatti io dai file |
| Documentazione | isd-format-document.pdf, isd readme, gsod readme (stessa cartella NOAA) | codici e licenza | `raw\isd_history\` |

Totale scaricato: circa 55 MB. Download riprendibile: `python -I scripts\scarica_isd_gsod.py <percorso_assoluto>\raw\noaa` (salta i file già presenti). Registro: `raw\noaa\log_download.txt`. Nessun errore, solo i 404 degli anni in cui NOAA non ha il file.

Stazioni (da isd-history.csv):
- **LINATE**: USAF-WBAN 160800-99999, WMO 16080, ICAO LIML, 107 m, inizio record 1931. È la serie principale.
- **MALPENSA**: 160660-99999, WMO 16066, ICAO LIMC, 234 m, inizio 1965. Serve di confronto.
- **LINATE_160810**: 160810-99999, "MILANO/LINATE", solo SYNOP 2005-2009 e 2015-2018 (1480 giorni). Duplicato del SYNOP di Linate sotto un altro numero. NON usato nei totali; tenuto nel file giornaliero con il nome `LINATE_160810`.
- Brera (strand 1) non esiste in ISD: per la temperatura uso `..\temperature\serie\serie_unica.csv` (solo lettura).

GSOD di Linate 1975-2025 era già in `..\temperature\raw\gsod_linate\`: ho verificato che i 51 file sono identici byte per byte a quelli che ho riscaricato (stesso hash). Il programma legge la mia copia, ma sono gli stessi dati.

#### 2. Copertura (da `pulito\completezza_per_anno.csv`)

LINATE ISD (giorni con almeno 4 ore di osservazioni, per anno):
- 1931-1938: solo 1-2 osservazioni al giorno, con buchi (167-356 giorni/anno). Non utilizzabile per contare giorni di neve/nebbia.
- 1939-1950: NESSUN file.
- 1951-1955: ogni ora (24 ore/giorno), anno completo (il 1951 solo da ottobre). 1956 completo a metà (274 giorni). 1957: 2,5 osservazioni/giorno, mezzo anno. 1958: 4/giorno. 1959-1961: UNA osservazione al giorno (non basta). 1962-1963: nessun file. 1964: solo 113 giorni.
- 1965-1970: ogni 3 ore (8/giorno), anni completi. 1971: solo gennaio-marzo. 1972: nessun file.
- 1973-1983: ogni ora (METAR + SYNOP), completo.
- 1984-1989: solo SYNOP ogni 3 ore (i METAR mancano nell'ISD, anche se l'aeroporto li emetteva), completo ma più rado.
- 1990-2025: ogni ora, completo. Dal 1994 al 1998 le osservazioni orarie sono circa 16-20 al giorno (mancano alcune ore, soprattutto di notte). 2019: 351 giorni; 2024: 359; 2025 solo fino al 24 agosto.
- Inverni (novembre-marzo) con dati sufficienti (almeno 90% dei giorni con 4 ore o più): 65 inverni a Linate (1952-1956, 1958, 1965-1971, 1974-2025, mancano 1957, 1959-1964, 1972, 1973 e prima del 1952).

MALPENSA ISD: 1965 (solo 14 giorni), 1966-1971 (3-orario), 1972 mancante, 1973-2025 ore. 57 inverni sufficienti (1967-1971, 1974-2025).

GSOD Linate: 1951-1958, 1964-1971, 1973-2025 (mancano 1959-1963 e 1972). GSOD Malpensa: 1965, 1966-1971, 1973-2025 (manca 1972).

#### 3. Tabelle prodotte (`pulito\`)

- `giorni_neve_nebbia.csv` - una riga per stazione e giorno (50.313 righe; Linate 27.600, Malpensa 21.233, LINATE_160810 1.480). Il "giorno" è il giorno UTC (come in GSOD), non quello locale. Colonne principali: `isd_n_obs`, `isd_n_hours` (ore diverse con almeno un rapporto), `isd_n_synoptic_hours` (ore 00,03,...,21 UTC), le bandiere di neve e nebbia (sotto), `min_vis_m`, le bandiere GSOD (`gsod_snow`, `gsod_fog`, `gsod_sndp_cm`, `gsod_prcp_mm`, `gsod_tmean_c`) e `report_types` (quanti rapporti per tipo). Vuoto = dato non esistente per quel giorno (ISD o GSOD assente), non zero.
- `inverni_neve_nebbia.csv` - totali per stazione e inverno (novembre-marzo, etichetta = anno di gennaio: inverno 2012 = nov 2011 - mar 2012). Contiene giorni attesi, giorni con dati (`pct_days_ge4h`, `winter_complete_isd` = "si" se almeno 90%), tutte le definizioni, profondità massima, pioggia equivalente nei giorni di neve GSOD, temperatura media nov-mar di Brera (`brera_tmean_nov_mar`, dalla serie unica del strand 1) e di Linate (GSOD).
- `totali_annuali.csv` - lo stesso per anno solare (la nebbia c'è anche in ottobre e aprile).
- `completezza_per_anno.csv` - per stazione e anno: giorni con dati, ore medie al giorno, quota di osservazioni con tempo presente e con visibilità, n. rapporti SYNOP e METAR/SPECI, rapporti con testo METAR completo, quota di METAR "AUTO", n. rapporti di profondità neve.
- `isd\isd_giorni_*.csv` e `isd\isd_diagnostica_*.csv` - passaggio intermedio (un file per stazione ISD). Programmi: `scripts\estrai_isd.py` poi `scripts\costruisci_giorni.py` (si rifà tutto con `python -I scripts\estrai_isd.py <abs>\raw\noaa\isd <abs>\pulito\isd` e `python -I scripts\costruisci_giorni.py <abs cartella strand>`).

#### 4. Definizioni (tutte mantenute, mai mescolate)

Neve (un giorno conta se c'è almeno una osservazione che soddisfa):
- `snow_obs_strict`: tempo presente "neve in atto" - codici WMO 4677 (MW) 70-75, 77, 78, 85, 86; codici automatici (AW) 70-73, 85-87; METAR automatico (AU) neve o granuli di neve. Esclusi diamond dust (76) e ice pellets (79). QUESTA è la definizione principale.
- `snow_obs_wide`: strict + pioggia e neve mista (MW 68, 69, 83, 84; AW 45, 46, 67, 68) + neve nell'ora precedente (MW 22, 23, 26; AW 24).
- `snow_heavy_obs`: neve forte (MW 74-75, AW 73/87, AU intensità forte). Pochissimi casi, serve solo come indizio per "meno episodi ma più forti".
- `snow_synoptic_hours`: come strict ma contando solo le osservazioni delle ore 00,03,...,21 UTC (al massimo 8 al giorno): campione omogeneo nel tempo, utile per confrontare anni con 8 e anni con 24 osservazioni al giorno.
- `snow_metar_text`: neve letta direttamente nel testo del METAR (SN, SG; esclusi BLSN e DRSN), solo dal 2006.
- `snow_depth_isd_gt0` e `gsod_snow_depth_gt0`: profondità di neve al suolo maggiore di zero (campo ISD AJ1 e GSOD SNDP).
- `gsod_snow`: flag neve/ice pellets di GSOD (terza cifra di FRSHTT).
- Nelle tabelle inverno c'è anche `snow_days_union_any` = neve strict OPPURE profondità > 0 OPPURE flag GSOD.

Nebbia:
- `fog_code_strict`: almeno un'osservazione con codice di nebbia sulla stazione (MW 41-49, AW 30-35, AU nebbia FG senza descrittore).
- `fog_code_wide`: strict + nebbia nell'ora precedente, nebbia lontana, nebbia bassa (MW 28, 40, 11, 12; AW 20; AU qualunque FG).
- `fog_code_vis_lt1km`: nebbia (wide) nello stesso rapporto con visibilità sotto 1000 m. **Consigliata per confrontare gli anni**, perché la definizione internazionale di nebbia è visibilità < 1 km.
- `vis_lt1km_any`: la visibilità minima del giorno è sotto 1000 m, a prescindere dal codice (comprende anche foschia fitta, pioggia/neve forte).
- `fog_synoptic_code` e `fog_synoptic_code_vis_lt1km`: come sopra, solo ore sinottiche.
- `fog_metar_text` (FG/BCFG/MIFG/PRFG/FZFG nel testo) e `fog_metar_text_dense` (FG, FZFG, PRFG): dal 2006.
- `gsod_fog`: flag nebbia GSOD (prima cifra di FRSHTT).
- Qualità: scartati i valori con codice di qualità 2, 3, 6, 7 (sospetto/errato).

#### 5. Risultati preliminari (solo numeri, nessuna interpretazione; inverni completi, medie per decennio dell'etichetta)

Linate, giorni di neve per inverno nov-mar (`snow_days_strict`): anni 1950 (1952-56,58): 10,5; 1960 (1965-69): 8,0; 1970: 10,5; 1980: 9,0; 1990: 5,8; 2000: 7,1; 2010: 8,3; 2020 (2020-2025): 2,0. Singoli inverni: da 0 (1990, 2025) a 21 (1986). Neve forte (codici "forte"): 0-3 giorni per inverno, mai oltre. Correlazione inverno per inverno tra giorni di neve e temperatura media nov-mar di Brera: circa -0,6 (Linate, 65 inverni).
Linate, giorni di nebbia per anno solare (`fog_code_vis_lt1km`, anni con dati completi): 1950: 121; 1960: 121; 1970: 108; 1980: 85; 1990: 79; 2000: 62; 2010: 53; 2020-2024: 52.
Malpensa: neve strict 7, 11, 12, 7, 9, 10, 2 (decenni 1960-2020); nebbia (vis<1 km) 90, 101, 123, 106, 55, 34, 32 giorni per anno.
Questi numeri sono preliminari: vedi le trappole sotto prima di usarli.

#### 6. Cambi di strumenti/modalità trovati (non è clima)

1. **1984-1989, Linate**: nell'ISD ci sono solo i SYNOP ogni 3 ore (i METAR mancano). I conteggi con l'insieme completo delle osservazioni sono quindi meno sensibili; per questo ho creato le colonne "sinottiche" (stesse 8 ore in tutti gli anni).
2. **1994-1998, entrambe le stazioni**: le osservazioni scendono a circa 9.000 l'anno (da 20.000-27.000) e la quota di rapporti con "tempo presente" scende al 40%; dal 1999 risale al 98%. In quegli stessi anni i giorni di nebbia calano insieme a Linate e a Malpensa (Malpensa: 142 giorni nel 1994, 95 nel 1995, 58 nel 1998). Sospetto di cambio di codifica/di flusso dati, non solo di clima.
3. **1999-2004**: quasi ogni rapporto METAR ha un codice di tempo presente anche se non c'è nulla (92%); dal 2006 il codice c'è solo quando c'è un fenomeno (circa 30%). Quindi "assenza di codice" non vuol dire "dato mancante" dopo il 2005, ma lo vuol dire prima. Per questo non ho usato la quota di tempo presente come misura di completezza dei giorni.
4. **2006**: nell'ISD compare per la prima volta il testo completo del METAR (campo REM). Da lì i giorni di nebbia per codice di Linate salgono (SYNOP a ore sinottiche: 46 nel 2005, 69 nel 2006) mentre i giorni con codice di nebbia E visibilità < 1 km non salgono: dal 2006 il codice nebbia comprende anche nebbia a banchi (BCFG, MIFG) con visibilità sopra 1 km. A Malpensa lo stesso stacco si vede dal 2016-2018. Per questo motivo `fog_code_vis_lt1km` è più omogenea di `fog_code_strict` e di `gsod_fog`.
5. **Differenza Linate-Malpensa (giorni di nebbia con vis<1 km)**: Malpensa ha 28-70 giorni in più per anno nel 1982-1994, differenza vicino a zero nel 1998-2005, poi Linate ha 15-30 giorni in più dal 2006. Salti a 1982, 1995-1998, 2006: sono candidati a cambi non climatici (strumenti di visibilità, metadati: Malpensa ha quota 211/234 m e coordinate che cambiano nel 1981, nel 1998 e nel 2013; Linate cambia coordinate nel 1986, 1998-2000, 2010, 2013).
6. **Automazione**: nell'ISD i METAR di Linate con la parola AUTO compaiono dal 2018 (1,1% nel 2018, 5,1% nel 2019, 23,1% nel 2020, 11,6% nel 2021, poi 1-5%). Sono quasi tutti emessi di notte (ore 21-04 UTC). Nello stesso periodo compaiono i gruppi AW (tempo presente automatico: 77 rapporti nel 2018, 500 nel 2020). Controllo fatto sulle notti nov-feb 2019-2025: nei METAR AUTO la visibilità è sotto 1 km nel 22% dei casi e nel testo c'è FG nel 19,5%; nei METAR non automatici 11,6% e 11,3%. Non c'è quindi sottostima da parte dei sensori, ma il campione AUTO è piccolo e non confrontabile (periodi di chiusura notturna/Covid). Il tipo di rapporto "AUTO" nel campo tipo (non nel testo) compare solo 8 volte (2005-2012). Non c'è nessun file che dichiari quando i sensori sono entrati in servizio: andrebbe chiesto a ENAV/Aeronautica o all'ARPA.
7. **2013-2017**: la visibilità manca nel 18-36% dei rapporti ISD di Linate (probabilmente i CAVOK); torna a posto nel 2018. Non tocca `vis_lt1km_any` (se c'è nebbia c'è la visibilità).
8. **Coordinate Linate**: SYNOP e METAR hanno posizioni diverse in ISD dal 2010 (SYNOP 45,450 N 9,267 E, 104 m; METAR 45,445 N 9,277 E, 108 m): due punti di osservazione o due codifiche. Prima del 1956 la quota era 120 m, poi 103-107 m.

Nessun salto improvviso "pulito" è stato attribuito al clima prima di aver escluso questi cambi; la parte di analisi spetta alla fase 2.

#### 7. Trappole dei dati

- **Profondità della neve inaffidabile**: tutti i rapporti ISD di profondità (campo AJ1, 11.011 rapporti) hanno il codice di condizione "9 = mancante" anche con un valore presente, e compaiono valori assurdi (264, 287 cm a Linate nel gennaio 1991; 225 cm nel febbraio 1985; 179 e 269 cm nel 2002-2003 in giorni senza neve). GSOD SNDP copia questi valori. Nel file giornaliero i valori oltre 60 cm sono tolti da `snow_depth_isd_cm` e `gsod_sndp_cm` (restano in `snow_depth_isd_cm_raw` e segnalati con `snow_depth_suspect_gt60`). Dal 2012 quasi non ci sono più rapporti. Non usare la profondità per la frase "episodi più forti" senza un'altra fonte (ARPA/Brera).
- **Giorno UTC**, non locale: alcune nebbie/nevicate notturne vengono spezzate tra due giorni.
- **Numero di ore osservate cambia molto** (da 1 a 24 al giorno, vedi sezione 2): un conteggio "giorni con almeno una osservazione di nebbia" favorisce gli anni con più osservazioni. Usare `isd_n_hours`, le colonne sinottiche e la colonna `winter_complete_isd`.
- **Inverni incompleti**: gli inverni con meno del 90% dei giorni utili hanno `winter_complete_isd` = "no"; i totali ci sono lo stesso nella tabella ma non vanno confrontati. Sono tutti i 1931-1938, 1957, 1959-1964, 1972, 1973 (solo gennaio-marzo) a Linate.
- **GSOD ≠ ISD per la nebbia**: GSOD segnala nebbia con una regola che comprende anche i casi larghi (nebbia a banchi, ora precedente). Dal 2006 i giorni di nebbia GSOD sono 10-30 più alti di quelli con vis<1 km. Per la neve, GSOD e ISD strict concordano quasi sempre (GSOD un po' più alto perché comprende ice pellets).
- Il testo METAR dà qualche giorno di neve in più del codice ISD (126 contro 115 giorni a Linate da giugno 2006): nei METAR le nevicate miste (RASN) e le segnalazioni "SG" non sempre diventano codici ISD.
- **Inventario ISD inutilizzabile** per gli anni vecchi (vedi sezione 1).
- **Neve in Linate 1988-1990** (1, 1, 0 giorni): inverni davvero poveri di neve, ma in quegli anni il campione è solo sinottico ogni 3 ore; non confrontare direttamente con gli anni a 24 ore senza usare le colonne sinottiche.
- Anni non coperti da ISD né GSOD: 1939-1950, 1962-1963, 1972 (Linate); 1972 (Malpensa).

#### 8. Licenza

I dati NOAA sono pubblici e gratuiti per uso di ricerca e non commerciale. Ma NOAA scrive (readme ISD): "The non-U.S. data in ISD are subject to WMO Resolution 40 restrictions, and cannot be redistributed to other users or customers" e (readme GSOD) che per i dati non statunitensi "the data or any derived product shall not be provided to other users or be used for the re-export of commercial services". I dati italiani sono quindi dati WMO Risoluzione 40.
Conseguenza pratica: **NON ripubblicare i file raw** (`raw\`) né, per prudenza, il file giornaliero completo sul sito pubblico. Sul sito si possono mostrare grafici e totali per inverno/anno con citazione "NOAA NCEI, Integrated Surface Database e Global Summary of the Day, stazioni Milano Linate e Malpensa". Il punto "prodotti derivati" va deciso da Davide prima di pubblicare tabelle scaricabili.

#### 9. Cosa manca / da fare

- Una seconda fonte di verifica per la neve e la profondità (ARPA Lombardia, Osservatorio di Brera, Servizio Meteorologico AM): il progetto "temperature" ha già Brera per la temperatura.
- Informazioni ufficiali su quando Linate e Malpensa hanno cambiato strumenti di visibilità/tempo presente (non nei dati NOAA).
- Anni mancanti 1939-1950, 1962-1963, 1972; l'inverno 2026 (nov 2025 - mar 2026) non esiste ancora nei dati (ultimo giorno 24/08/2025).
- Non è stata fatta nessuna analisi di tendenza e nessun grafico (fase 2).

### Fase 2 — pagina (2026-10-30)

- Pagina `docs/neve-e-nebbia/`: si pubblicano solo conteggi derivati (WMO Resolution 40), mai le osservazioni grezze.
- Sei periodi dubbi (A-F, cambi nel modo di registrare il tempo) segnati in grigio su ogni grafico; regola di completezza: 90% dei giorni.
- Il legame con Brera è presentato come associazione, con la nota sul periodo 2008-2016.

## 14. I cinema spariti di Milano

_Fonti, date di scarico, licenze, scelte, problemi. Cartella `cinema-spariti/`._

- 2026-10-30 — Filone chiesto da Davide (nella sua richiesta numerato 12; rinumerato perché 10-12 erano già occupati). Domanda: quante sale c'erano e dove, decennio per decennio; quando e dove sono sparite e cosa c'è al loro posto. Fonti: OSM (anche disused/was:amenity=cinema), Wikipedia, Wikidata, Comune; elenchi storici solo dopo averne verificato l'affidabilità. Nomi delle cartelle scelti da Davide ("cinema" diventa `cinema-spariti`). Fase 1: solo raccolta, poi un riassunto e la cosa più sorprendente prima di grafici e pagine.

### Fase 1 — raccolta (2026-10-30)

**NOTE - cinema scomparsi di Milano (fase 1)**
Data: 30/10/2026. Cartella: milano-in-dati\cinema-spariti. Nessun grafico, nessuna pagina.

#### Risultato in due righe
Abbiamo un elenco di 170 cinema milanesi chiusi (anni di apertura e chiusura, indirizzo) più 29 cinema aperti oggi (OpenStreetMap). Mancano i cinema che erano attivi nel passato e sono ancora aperti, le sale parrocchiali e il numero di sale dei cinema chiusi.

#### Fonti
1. **Elenco spazioCinema (Anteo)**. Pagina: https://www.spaziocinema.info/cinema/notizie/scegli-il-nome-delle-nuove-sale-di-anteo-tra-le-insegne-di-storici-cinema-milanesi ; PDF alla stessa pagina, link "at_download/programma". Scaricato 30/10/2026. File: raw\storiche\spaziocinema\programma.pdf (251 KB), tabella_grezza.csv (170 righe: campi sala, periodo, indirizzo). Periodo coperto: 1896-2017. Licenza: copyright Anteo, nessuna licenza aperta: il PDF non va ripubblicato. Trappola: il testo estratto "a righe" mescola le colonne, si legge bene solo con l'estrazione per tabella (script 05).
2. **OpenStreetMap (Overpass)**, estrazione del 29/10/2026 23:28 UTC, area del comune di Milano. File: raw\osm\cinema_attuali_e_storici.json (15 KB, 37 elementi), raw\osm\teatri.json (26 KB), raw\osm\oggi_vicino.json e oggi_vicino_grezzo.json (negozi e locali entro 30 m dai cinema chiusi). Campi: amenity, disused:amenity, screen (numero schermi), start_date. Trappola: solo 2 cinema "disused" e nessun "was:": OSM non ha la storia. Licenza ODbL (ripubblicabile citando OSM). Il file del settore 7 (bici-auto-mezzi) ha solo strade, quindi non usato.
3. **Wikidata (SPARQL)**, 30/10/2026. File: raw\wikidata\a_cinema_inMilano_P131.json (76 KB, 59 cinema), b_cinema_box.json (stessi 59), c_teatri_box.json (136 KB, 90 teatri). Campi: inception P571, dissolved P576, coordinate P625, indirizzo P6375. Trappola: l'anno di chiusura c'è per 1 cinema, l'apertura per 6. Licenza CC0.
4. **Wikipedia italiana (API)**, 30/10/2026. File: raw\wikipedia\categorie.json, wikitext.json (413 KB, 37 voci della categoria "Teatri di Milano"). Trappola: le categorie sui cinema di Milano non esistono. Licenza CC BY-SA.
5. **Comune di Milano, dati aperti (CKAN)**, 30/10/2026. File in raw\comune: ds157 (ingressi e spettacoli per tipo, 1995-2010, CSV 2 KB), ds252 (295 locali di pubblico spettacolo, CSV 62 KB, nessun cinema), ds59 (pubblici esercizi fuori piano, CSV 845 KB, non rilevante), _metadati.json. Licenza CC-BY. Trappola in ds157: anni 2004-2005 con campi vuoti.
6. **Nominatim (OSM)** per le coordinate: raw\storiche\geocode_nominatim.json (163 indirizzi, 12 senza risultato).
7. **Archive.org**: le guide "Milano Scelta" 1905 e 1907 (raw\storiche\archive_org, circa 2 MB l'una) quasi non parlano di cinema. Google Books: quota esaurita.

#### File puliti (cartella pulito)
- `cinema.csv` (203 righe): 170 dall'elenco, 29 cinema aperti solo da OSM, 4 solo da Wikidata. Campi: id, nome, altri_nomi, indirizzo, lat, lon, precisione_posizione, fonte_posizione, anno_apertura, anno_chiusura, apertura_incerta e chiusura_incerta (1 = data "circa"), periodi_attivita, periodo_testo_originale, n_sale (solo 15 cinema aperti con tag screen), stato_2026, wikidata, osm_id, cosa_c_ora, fonti.
- `elenco_spaziocinema_parsed.csv`, `conteggi_decenni_preliminari.csv`, `wikipedia_frasi_cinema.csv` (30 frasi), `fonti_valutate.md`.
- Posizione dei 170 cinema dell'elenco: 42 con coordinate Wikidata, 70 Nominatim con civico (da controllare), 46 solo via, 12 senza.
- `cosa_c_ora`: 93 candidati OSM (negozi o locali entro 30 m), da confermare a mano; mancano per gli altri.

#### Conteggi preliminari (cinema dell'elenco attivi a gennaio dell'anno; file conteggi_decenni_preliminari.csv)
1910: 23; 1920: 52; 1930: 82; 1940: 82; 1950: 98; 1960: 118; 1970: 110; 1980: 101; 1990: 50; 2000: 35; 2010: 4. Sono solo sale poi chiuse: vanno aggiunte quelle ancora aperte. Oggi (OSM 2026): 29 cinema.
Chiusure per decennio (fine dell'ultimo periodo): 1930: 20; 1940: 7; 1950: 3; 1960: 11; 1970: 21; 1980: 50; 1990: 17; 2000: 31; 2010: 4.

#### Cosa manca
- Cinema attivi nel passato e ancora aperti nel 2017; sale parrocchiali, arene, cinema a luci rosse non elencati; numero di sale storico.
- "Cosa c'è ora" confermato; coordinate esatte per 58 cinema.
- Verifica indipendente delle date (Wikidata deriva forse dalla stessa lista). Possibili aggiunte: CineMi (Roaro, fino al 1955), dati Anec, Google Books.

### Fase 2 — pagina (2026-10-30)

- Pagina `docs/cinema-spariti/`:
  - 171 sale chiuse: le 170 dell'elenco spazioCinema/Anteo 2017, più l'Odeon, chiuso nel 2023 anche se OSM lo dà aperto;
  - 28 cinema aperti oggi (OSM), di cui solo 7 con l'anno di apertura;
  - massimo di 123 sale attive nel 1960 (almeno).
- **Decisione di Davide**: pubblicare tutte le sale citando la fonte, sapendo che pubblicare l'intero elenco potrebbe contare come estrazione di una banca dati (diritto sui generis UE). Il coordinatore aveva consigliato di pubblicare solo i conteggi e le sale confermate da altre fonti. Il PDF e il testo dell'elenco non sono pubblicati. Se l'Anteo chiede di togliere i dati, si torna alla versione con conteggi e sale confermate.

## 15. Il derby Inter-Milan dal 1909

_Fonti, date di scarico, licenze, scelte, problemi. Cartella `derby/`._

- 2026-10-30 — Filone chiesto da Davide (nella sua richiesta numerato 13; rinumerato perché 10-12 erano già occupati). Domanda: tutti i derby ufficiali con risultati, marcatori e competizione; epoche, serie più lunghe, effetto "casa" nello stesso stadio dal 1947. Almeno due fonti incrociate; amichevoli e campionati di guerra tenuti a parte. Nomi delle cartelle scelti da Davide ("cinema" diventa `cinema-spariti`). Fase 1: solo raccolta, poi un riassunto e la cosa più sorprendente prima di grafici e pagine.

### Fase 1 — raccolta (2026-10-30)

**NOTE - derby di Milano dal 1909 (filone 15, fase 1: solo raccolta e controllo)**

Cartella: `milano-in-dati\derby\`. Data del lavoro: 30 ottobre 2026. Nessun grafico, nessuna pagina, niente git.

#### Che cosa c'e' di pronto

| File | Che cosa contiene |
|---|---|
| `pulito\derby.csv` | una riga per partita giocata: 246 derby (244 ufficiali + 2 del campionato di guerra 1944). Colonne: id, data, stagione, competizione, turno, stato (ufficiale / `wartime_honorary`), squadra di casa e ospite (e il nome di allora: Ambrosiana, Ambrosiana-Inter, Milano), gol, vincitore, stadio, stadio neutro, arbitro, note sul risultato, quante fonti hanno controllato e quante concordano, `home_label_disputed` |
| `pulito\marcatori.csv` | una riga per gol: 663 righe (partita, squadra a cui va il gol, giocatore, minuto, autogol, rigore, club del giocatore) |
| `pulito\differenze.md` | tutte le differenze trovate tra le fonti (data, punteggio, casa, stadio, arbitro, marcatori) |
| `pulito\differenze_marcatori.csv` | stesso elenco dei marcatori, in forma di tabella |
| `pulito\non_ufficiali_riepilogo.csv` | le 72 partite non ufficiali: SOLO i totali per torneo (le singole partite non le ho trovate in fonti libere) |
| `pulito\_*.csv` | file intermedi (uno per fonte), si rigenerano con gli script |
| `scripts\01..12` | gli script (si rilanciano con `python -I`; ordine: 01, 02, 03, 04, 05, 06, 07, 08, 09, 11, 12, poi 10) |
| `raw\` | i file scaricati, intatti |

Totali (identici alla tabella riassuntiva di it.wikipedia): 246 derby ufficiali in senso largo = 91 vittorie Inter, 71 pareggi, 84 vittorie Milan; gol Inter 341, gol Milan 324.
Per competizione (derby / Inter-pari-Milan): Prima Categoria 14 (5-2-7); Divisione Nazionale 1926-28 e 1945-46 8 (3-1-4); Serie A 184 (70-57-57); Coppa Italia 29 (9-9-11); Supercoppa 3 (1-0-2); Champions League 6 (2-2-2); Campionato Alta Italia 1944 2 (1-0-1, stato `wartime_honorary`, riconosciuto solo a titolo onorifico).
Non incluse: la partita del 31 ottobre 2026 (domani, Serie A 2026-27) e quella di febbraio 2027, che it.wikipedia gia' elenca come "da giocare".

#### Le fonti (URL, data di scarico, file, periodo, licenza)

Scarico: 30 ottobre 2026. User-Agent con contatto, pause di 1-3 secondi, nessun login, nessuna registrazione.

1. **it.wikipedia, "Derby di Milano"** - API MediaWiki, revisione 153044197 del 24/10/2026. File `raw\wikipedia\it_Derby_di_Milano.json` e `.wiki` (203 KB). Lista completa dal 1909: data, stadio, competizione, squadra di casa, punteggio, marcatori (con minuto, rigori, autogol), arbitro, link al referto. Ho tolto le 2 partite future. **E' la spina dorsale** di `derby.csv`. Licenza CC BY-SA 4.0: si prendono solo i fatti (date, punteggi, nomi), non il testo; citare "Wikipedia, CC BY-SA".
2. **en.wikipedia, "Derby della Madonnina"** - revisione 1382484836 del 28/10/2026 (`raw\wikipedia\en_Derby_della_Madonnina.*`, 99 KB). Data, competizione con turno, casa, punteggio; note a pie' di pagina (partita sospesa 2005, supplementari 2017). Stessa licenza. E' un'altra pagina ma scritta dalla stessa comunita': non e' un controllo del tutto indipendente.
3. **35 pagine di edizione di it.wikipedia** (campionati 1909-1928, 1944, 1945-46; Coppa Italia; Supercoppa; Champions) in `raw\wikipedia\seasons\`. Dove c'e' il riquadro "Incontro di club" danno turno, stadio, arbitro, marcatori: 23 partite controllate (Coppa Italia 1958-2000 e Supercoppa).
4. **engsoccerdata** (James Curley) - `https://raw.githubusercontent.com/jalapic/engsoccerdata/master/data-raw/italy.csv`, 1,9 MB, 28.824 partite di Serie A 1929-30 / 2024-25 (186 derby). Licenza del pacchetto: GPL (>= 2) (file `raw\engsoccerdata\DESCRIPTION`). Uso solo come controllo; non ripubblicare il file grezzo. Tratta la Divisione Nazionale 1945-46 come Serie A; non ha le stagioni di guerra.
5. **football-data.co.uk** - 31 CSV 1993-94 / 2023-24 dalla copia `footballcsv/cache.footballdata` (CC0 per la copia) + 3 CSV 2024-26 direttamente dal sito (`raw\footballdata\`, 0,9 MB). **Attenzione ai termini del sito**: dati gratuiti ma "solo per privati, non per prodotti commerciali o di addestramento con bot/scraper/IA". Qui servono solo a controllare data e punteggio di 66 partite; non vanno ripubblicati e non fanno parte dei file finali.
6. **openfootball/italy** (CC0, pubblico dominio) - `https://github.com/openfootball/italy`, stagioni 2013-14 / 2026-27 (anche Serie B e C, scaricate per errore, inutili). 31 derby controllati (campionato 2013-26 + Coppa Italia 2020-25). Il file `2025-26_1-seriea-full.txt` ha marcatori con minuto e spettatori dei 2 derby 2025-26.
7. **RSSSF** (Rec.Sport.Soccer Statistics Foundation) - `https://www.rsssf.org/tablesi/ital{AA}.html`, 107 pagine di stagione dal 1925-26 + pagine Coppa dei Campioni (`raw\rsssf\`, 6 MB). robots.txt assente (404). Licenza: "libera copia citando RSSSF". Elenchi partita per partita con data della giornata e marcatori. Il mio programma non legge le pagine 2012, 2026, 81 e 83 (nel 1980-81 e 1982-83 il Milan era in B: niente derby). Pagine Champions League: confermano i 3 incroci.
8. **Almanacco nerazzurro di interfc.it**, copia di web.archive.org del febbraio 2017 (link nella colonna "Referto" di it.wikipedia): data, risultato, marcatori con minuto, arbitro delle partite ufficiali dell'Inter fino al 2000. Contenuto dell'Inter: serve solo come controllo dei fatti, non si ripubblica. Scaricate 149 pagine (circa 17 KB l'una) in `raw\interfc_archive\`, con pause di 3 secondi.
9. **Wikidata** (SPARQL, `raw\wikidata\`): provato, **non utilizzabile**. Le partite non sono modellate: ci sono solo le stagioni dei campionati, 3 finali di Coppa Italia/Supercoppa e un elemento "derby". Nessun dato partita per partita.
10. **footballcsv/italy**: nel repository ci sono solo la specifica del formato e la licenza (CC0), nessun dato.

#### Come concordano le fonti

Confronto partita per partita con la lista di it.wikipedia (dettaglio in `pulito\differenze.md`). Prima ho **corretto 4 voci di it.wikipedia** dove 3 fonti indipendenti da Wikipedia (engsoccerdata, RSSSF, Almanacco Inter) dicono la stessa cosa contro it.wikipedia ed en.wikipedia:
- 1931-03-19 -> 1931-03-15 (il 19 marzo 1931 era un giovedi', festa di San Giuseppe); 1948-10-16 -> 1948-10-17;
- 1955-10-16 e 1956-03-11: la squadra "di casa" era invertita in tutte e due (e i link "Referto" sono scambiati). Giusto: 16/10/1955 Milan-Inter 1-2; 11/3/1956 Inter-Milan 2-1.
Dopo le correzioni:
- **Almanacco Inter (archive.org)**: 149 partite (tutte le ufficiali dal 1909 al 27/1/2000 con link), 149 concordano su data, casa e punteggio. Differenze: 1 arbitro (1993-02-10), 3 minuti di gol.
- **engsoccerdata** (186): 177 identiche; 9 diverse: 4 con casa/ospite invertiti (1960-11-20, 1961-03-26, 1964-11-15, 1965-03-28) e 5 date (1948-04-15, 1963-11-03 invece del 1964-01-19, 1974-11-04, 1995-04-14, 2001-05-13).
- **RSSSF** (196 lette dal programma): 188 identiche; 8 diverse: 2 con casa invertita (1964-11-15, 1965-03-28) e 6 date (di giornata, vedi trappole).
- **football-data** (66): 65 identiche; 1 data (1995-04-14 invece del 15).
- **openfootball** (31): tutte identiche.
- **en.wikipedia** (246): 238 identiche; 8 diverse: le 2 partite 1955-56 (stesso errore di it.wikipedia) e 6 date diverse (1931-03-19, 1948-10-16, 1958-06-16, 1972-06-08, 1975-05-16, 1999-10-24).
- **Pagine edizione it.wikipedia** (23 Coppa Italia/Supercoppa): 22 identiche; 1 data (1972-06-08). Stadio: 1909-01-10 (Arena Civica contro Porta Monforte); arbitri scritti in modo diverso.
- **RSSSF Champions League**: i 6 punteggi confermati.
- Il punteggio e' concorde tra tutte le fonti su 240 partite su 246. Le 6 eccezioni sono solo di **etichetta casa/ospite** (il vincitore non cambia mai): le 2 del 1955-56 (en.wikipedia ripete l'errore di it.wikipedia, corretto sopra) e le 4 del 1960-61 e 1964-65: per il 1960-61 RSSSF e Almanacco stanno con it.wikipedia contro engsoccerdata; per il 1964-65 it.wikipedia, en.wikipedia e Almanacco Inter contro engsoccerdata e RSSSF (ho lasciato la versione di it.wikipedia). Colonna `home_label_disputed` = 1 se almeno una fonte discorda.
- **Marcatori**: i gol di it.wikipedia tornano col punteggio in tutte le partite (tranne la assegnata del 2005). Confronto con RSSSF, Almanacco e pagine edizione: 23 segnalazioni, quasi tutte differenze di 1 minuto; casi piu' grossi: 1946-05-30 (ultimo gol al 75' in Wikipedia, al 47' in RSSSF e Almanacco), 1956-10-21 (12' e 16' contro 17' e 17'), 1983-11-06, 1999-10-23. Non corretti, solo segnalati.

#### Trappole dei dati (da non dimenticare)

1. **"Casa" nel derby e' un'etichetta**: dal 1947 le due squadre dividono San Siro, e anche prima il calendario assegnava la "casa" a una delle due ma non sempre si giocava nel suo stadio (anni 1930-40: partite col Milan "di casa" all'Arena Civica). Per studiare l'effetto campo servono la colonna `venue` e le 6 partite con etichetta contestata (4 dopo le correzioni: 1960-11-20, 1961-03-26, 1964-11-15, 1965-03-28; piu' le 2 del 1955-56 gia' corrette).
2. **Stadi**: Campo Milan di Porta Monforte (6), Arena Civica (23), Campo di via Goldoni (5, campo dell'Ambrosiana), San Siro (208), 3 stadi esteri per le Supercoppe (`neutral_venue` = 1: Pechino 2011, Riad 2023 e 2025). La partita del 1909-01-10: it.wikipedia dice Porta Monforte, la pagina del campionato 1909 dice Arena Civica (differenza registrata). Una partita (1921-01-30) non ha lo stadio.
3. **Nomi**: Inter si chiama Ambrosiana (4 partite, 1929-31) e Ambrosiana-Inter (26 partite, 1931-44); il Milan si chiama Milano (10 partite, 1939-44). Colonne `home_club_name`, `away_club_name`.
4. **Partita assegnata a tavolino**: Inter-Milan 12/4/2005, Champions (quarti, ritorno). Sospesa al 73' sullo 0-1 per i fumogeni; UEFA ha dato 0-3. In `derby.csv` il risultato e' 0-3 (come nelle statistiche ufficiali, che sommano 246 partite e 341-324 gol), nei marcatori c'e' solo il gol vero (Sevcenko 30'). Per questo i gol in `marcatori.csv` sono 663 e non 665.
5. **Campionato Alta Italia 1944** (guerra, gironi regionali): riconosciuto solo a titolo onorifico. L'ho tenuto a parte: `status = wartime_honorary`, `official = 0`. Con lui il totale e' 246 come Wikipedia; senza, 244. RSSSF lo mostra come un solo incrocio con andata e ritorno e concorda.
6. **Interruzione 1915-1920**: nessun derby tra il 2/5/1915 (Prima Categoria) e il 19/12/1920. Poi nessuno fino al 3/4/1927; nel 1928-29 non si sono incontrati (nelle fonti non c'e' nessun derby).
7. **Stagioni**: "Coppa Italia 1958" e' l'edizione 1957-58 giocata a giugno-luglio 1958 (idem altre edizioni "estive" 1968, 1972, 1975, 1977, 1985). Nel campo `season` ho usato l'edizione. Il campionato 1909 e' una stagione solo (gennaio-aprile 1909).
8. **Tornei interrotti da piu' fasi** (Coppa Italia a gironi 1958, 1968, 1981...) hanno il turno in `round` (da en.wikipedia) e in `round_it_box` (dalle pagine edizione). Per il campionato di Serie A non ho il numero di giornata.
9. **Punteggi dopo supplementari/rigori**: solo il derby di Coppa Italia 27/12/2017 e' finito dopo i supplementari (1-0, gol di Cutrone al 104'); nei dati non risulta nessun derby deciso ai rigori.
10. **Marcatori**: i gol sono assegnati alla squadra che li ha segnati sul tabellino (autogol compresi: `team_credited`); `scorer_club` dice di che squadra era il giocatore. 14 gol del 1911-1914 non hanno minuto. `penalty = some` quando in una riga con piu' gol c'e' un solo rigore e non si sa quale. Gli accenti dei nomi (Sevcenko/Ševčenko) cambiano tra fonti.
11. **Date RSSSF**: RSSSF usa la data della giornata; partite spostate hanno data diversa. Le differenze di data della sola RSSSF non vanno considerate errori.
12. **engsoccerdata e 1945-46**: contiene i 4 derby della Divisione Nazionale 1945-46 come "Serie A" (livello 1); in `derby.csv` restano "Divisione Nazionale" come in it.wikipedia. Non ha le stagioni di guerra.
13. **football-data.co.uk**: termini d'uso restrittivi (solo privati). Tenerlo come controllo, non come fonte del sito.

#### Cosa manca

- Le **72 partite non ufficiali** (amichevoli, tornei minori, coppe di guerra, Mundialito, ecc.): ho solo i totali per torneo (`non_ufficiali_riepilogo.csv`), non le singole partite. Non esiste una lista libera e completa; servirebbe il PDF dell'almanacco di magliarossonera.it (fonte citata da Wikipedia) o altre ricerche.
- Il **numero di giornata** per le partite di campionato e il **turno** per la Coppa Italia delle prime edizioni.
- Punteggio/data senza nessun controllo indipendente da Wikipedia: le 3 Supercoppe (2011, 2022, gennaio 2025: solo it.wikipedia, en.wikipedia e la pagina dell'edizione). Tutto il resto ha almeno un'altra fonte non Wikipedia (Almanacco Inter fino al 27/1/2000, poi football-data, engsoccerdata, openfootball, RSSSF).
- Marcatori dal 2000 al 2025: oltre a it.wikipedia c'e' solo RSSSF (non in tutte le stagioni: mancano i minuti per molte partite 2012-2025) e le pagine edizione per alcune coppe. Sono quindi i meno controllati.
- I gol delle partite 2025-26 hanno come controllo il file `full` di openfootball (minuti concordano).

### Fase 2 — pagina (2026-10-30)

- Pagina `docs/derby/`: 246 derby (Inter 91, pareggi 71, Milan 84; gol 341-324). I 2 del 1944 sono contati come fa Wikipedia, con la nota "solo a titolo onorifico"; senza, i derby sono 244.
- Le partite non ufficiali sono 72 (non 73: Perth vale 1); compare solo il totale.
- Dati pubblicati con licenza CC BY-SA 4.0; i dati di football-data.co.uk sono usati solo per i controlli e tolti dai file pubblici.

## 16. Da chi prendono il nome le fermate

_Fonti, date di scarico, licenze, scelte, problemi. Cartella `nomi-fermate/`._

- 2026-10-30 — Filone chiesto da Davide (nella sua richiesta numerato 14; rinumerato perché 10-12 erano già occupati). Domanda: da chi o da cosa prendono il nome le fermate della metro (e, se fattibile, di tram e bus principali): persone (donne e uomini, mestieri, epoche), luoghi, santi, eventi. Riusa il filone "donne nelle vie"; i casi incerti vanno segnalati. Nomi delle cartelle scelti da Davide ("cinema" diventa `cinema-spariti`). Fase 1: solo raccolta, poi un riassunto e la cosa più sorprendente prima di grafici e pagine.

### Fase 1 — raccolta (2026-10-30)

**NOTE - A chi sono intitolate le fermate (filone 16)**

Data del lavoro: 30/10/2026. FASE 1: raccolta e classificazione, nessun grafico, nessuna pagina.

#### Fonti usate

1. **Orari ATM (GTFS), gia' scaricati dal filone bici-auto-mezzi**
   File: `..\bici-auto-mezzi\raw\gtfs\ext_comune_new\` (stops.txt, routes.txt, trips.txt, stop_times.txt). Versione feed 425, dal 26/10/2026.
   Metro = route_type 1 (M1-M5), tram = route_type 0 (17 linee). Le fermate sono quelle servite da almeno una corsa.
   Risultati: `raw\metro_stops_gtfs.csv` (130 fermate fisiche -> 125 stazioni, perche' Duomo, Cadorna, Loreto, Lotto e Sant'Ambrogio hanno due fermate), `raw\tram_stops_gtfs.csv` (724 fermate, 341 nomi diversi).
   Licenza: dati del Comune/ATM, gia' valutata dal filone bici-auto-mezzi; qui non si ripubblica il file grezzo.
2. **Wikidata (SPARQL, query.wikidata.org), 30/10/2026**
   Stazioni metro nel riquadro di Milano con la proprieta' "intitolato a" (P138): `raw\wd_metro_stations.csv` (250 KB). Poi due-tre salti lungo la catena stazione -> via/piazza -> persona/luogo: `raw\wd_hop2.csv`. Mestieri delle persone: `raw\wd_persone.csv`. Santi: `raw\wd_santi.csv`.
   Licenza: CC0 (si puo' ripubblicare).
3. **donne-nelle-vie (filone 2)**, solo lettura: `strade_classificate_arricchite_v2.csv` (4.278 vie, categoria uomo/donna/non_persona, mestieri, anni) e `decisioni_davide.csv`. Serve per controllare le persone delle stazioni e per classificare i tram.
4. **OpenStreetMap (Overpass)**: provato due volte, il server ha risposto 502 e poi e' andato in timeout. Saltato. Non cambia molto: il filone 2 usa gia' i tag OSM "name:etymology:wikidata" per le vie (campo `fonte` = tag_osm).

#### Come ho classificato (metro) - script `scripts\06_build_metro.py`

- Il nome della stazione si collega, con Wikidata, alla via/piazza/luogo da cui prende il nome. Da li si scende fino alla persona (es. Pasteur: stazione -> via Luigi Pasteur -> Louis Pasteur).
- Si scende solo attraverso vie, piazze, porte e stazioni ferroviarie. Non si scende da quartieri, comuni, edifici (Duomo resta "edificio", non diventa "festa dell'Assunta").
- Categorie: persona (uomo/donna, mestiere, anni), santo/santa, luogo (comune, quartiere, citta', regione/stato, natura), evento/data, edificio/istituzione, altro.
- Il mestiere e il gruppo di mestiere vengono da donne-nelle-vie quando la via c'e', altrimenti da Wikidata. Il "gruppo di mestiere" e' una regola a parole chiave sulla descrizione (la prima professione citata).
- Pochi casi a mano, tutti in `scripts\override_metro.json` e tutti segnalati: santi (Wikidata non ha la persona), stazioni senza dati Wikidata (Comasina, Cassina de' Pecchi, Cascina Burrona, ecc.), nomi doppi (Lodi T.I.B.B., Sforza-Policlinico, Sesto 1 Maggio).
- Ogni dubbio e' in `pulito\da_verificare.csv` (27 stazioni). Niente e' stato deciso in silenzio.

#### Come ho classificato (tram) - script `scripts\09_build_tram.py`

- Le fermate tram sono incroci ("via Farini v.le Stelvio"): ho separato le strade e abbreviazioni (v.le, p.za, s., l.go...). Ogni strada e' una riga (375 denominazioni). `n_fermate` = quante fermate fisiche la contengono.
- Abbinamento col registro vie del filone 2: nome uguale (con iniziali), poi parte finale del nome ("via meda" = Giuseppe Meda), poi parte iniziale solo se unica. Il metodo usato e' scritto in `registro_via`.
- Per i "non persona" uso il motivo scritto dal filone 2 (luogo su Wikidata, data/evento, parola chiave): quindi "luogo/altro" e' una categoria larga, non distingue edifici da luoghi.
- Nomi senza tipo di via (Teatro alla Scala, Stazione Centrale, ecc.): stessa classificazione della stazione metro con lo stesso nome oppure parola chiave.
- Fermate nei comuni vicini (Rozzano, Cinisello, Sesto) non sono nel registro di Milano: restano "fuori Milano (non classificato)".
- Dubbi in `pulito\da_verificare_tram.csv` (79 righe).

#### Trappole dei dati

- Le fermate GTFS delle stazioni hanno nomi doppi (DUOMO M1 / DUOMO M3) e sigle (P.TA GENOVA F.S., VILLA S.G.): ho unito le fermate della stessa stazione. Una stazione serve piu' linee: la colonna `linee` le elenca.
- La stazione e' intitolata a una via/piazza, che e' a sua volta intitolata a qualcuno. "Cadorna" = piazzale Luigi Cadorna = il generale (persona), non un luogo.
- Wikidata sbaglia o e' incerto in alcuni punti: Dateo ha la data di morte 878 (dubbia), Romolo e' una figura leggendaria, la via della Moscova e' collegata al fiume ma ricorda la battaglia, le descrizioni in italiano mancano spesso.
- **Il filone 2 ha tre vie che non risultano persona ma lo sono**: piazza Simone Bolivar (Simon Bolivar), piazzale Dateo (arcivescovo), viale Romolo (leggendario, dubbio). Segnalo per eventuale correzione di donne-nelle-vie (non l'ho toccato).
- Santa Sofia: potrebbe essere la martire romana oppure la Sapienza divina; sesso e identita' da confermare.
- Ogni fermata "da santo" ma che indica un quartiere (San Siro, San Leonardo, San Donato, Villa San Giovanni) l'ho messa in "luogo" e non in "santo", con nota.
- Sul tram il registro vie ha anche vie con "cognome" (es. Cusani, Tibaldi, Negroli): probabili persone, ma non identificate. Sono in "non classificato".
- I conteggi per "persona" contano le stazioni, non i passeggeri.

#### File prodotti (cartella `pulito\`)

- `fermate_metro_nomi.csv` - 125 stazioni (stazione, linee, categoria, sottocategoria, riferimento diretto, intitolato a, persona, sesso, mestiere, gruppo di mestiere, nascita-morte, QID, fonte, confidenza, controllo con filone 2, note, da verificare)
- `da_verificare.csv` - 27 stazioni dubbie
- `fermate_tram_nomi.csv` - 375 denominazioni di strade/luoghi sulle fermate tram
- `da_verificare_tram.csv` - 79 righe dubbie
- `riepilogo.json` - conteggi

#### Come rifare tutto

`cd nomi-fermate` poi `python -I scripts\01_metro.py raw\metro_stops_gtfs.csv` (come da STATO.md), poi 02, 03, 03b, 05, 07 (Wikidata), poi `06_build_metro.py`, `08_tram_stops.py raw\tram_stops_gtfs.csv`, `09_build_tram.py`, `10_riepilogo.py`.

### Fase 2 — decisioni e pagina (2026-10-30)

- Decisioni di Davide sulle 27 stazioni dubbie: tutti i consigli del coordinatore (`pulito/decisioni_davide.csv`, applicate da `scripts/11_applica_decisioni.py`).
  - Località come luogo.
  - Argonne, Coni Zugna, Moscova, Repubblica, Sesto 1° Maggio come evento.
  - Bolivar, Dateo, Inganni, Sforza come persona.
  - Romolo come persona leggendaria.
  - Santa Sofia come santa.
  - Cordusio e Tre Torri come edificio.
  - Gelsomini e Tricolore come altro.
- **Risultato**: tra le 33 persone reali c'è una sola donna (Veronica Gambara, M1) e ci sono 32 uomini. 5 santi e Romolo sono contati a parte. Su 125 stazioni, 33 (26,4%) ricordano una persona reale.
- Tram: le 79 righe incerte restano "da verificare". Pagina `docs/nomi-fermate/` pubblicata.

## 17. Dove vanno i soldi del Comune

_Fonti, date di scarico, licenze, scelte, problemi. Cartella `bilancio-comune/` (nome scelto da Davide)._

- 2026-10-30 — Filone chiesto da Davide (nella sua richiesta numerato 15). Domanda: come spende Milano, voce per voce, e come è cambiato; quanto per abitante.
- **Regole**:
  - Distinguere sempre la previsione dal consuntivo.
  - Costruire la corrispondenza tra le voci prima e dopo la riforma 2015-16.
  - Dare i valori a prezzi costanti e per abitante, e mostrare anche le entrate.
  - Nessun giudizio sulla spesa.
  - Anni più vecchi (OpenBilanci, BDAP): prima dire a Davide se vale la pena.

### Fase 1 — raccolta (2026-10-30)

**Filone 17 - Dove vanno i soldi del Comune (FASE 1: raccolta e controlli)**

Scaricato il 29-30 ottobre 2026. Niente grafici, niente pagine, nessun giudizio sulla spesa. Tutti gli script sono in `scripts/` (si lanciano da questa cartella con `python -I scripts/<nome>.py`). Dati grezzi in `raw/`, tabelle pulite in `pulito/`.

#### 1. Cosa c'e' (in breve)

- **Bilancio del Comune di Milano, anni di rendiconto 2015-2025** (11 anni) a livello di singolo capitolo, con missione e programma per le uscite. Dieci "edizioni" (dataset), una per anno, ognuna con 2 anni di rendiconto + 3 anni di previsione.
- **Anni 2012, 2013**: solo spesa corrente (2012 a programma, 2013 piu' dettagliato) e, per il 2013, entrate correnti. **2014: manca il consuntivo** (c'e' solo una previsione di febbraio 2014).
- **Prima del 2012**: non sul portale del Comune. Esiste per via diversa (vedi punto 5): Ministero dell'Interno dal 1998.
- **Licenza**: tutti i dataset del Comune sono CC-BY 4.0 ("Creative Commons Attribution" nel catalogo). Si possono ripubblicare citando la fonte (Comune di Milano, dati.comune.milano.it). Quindi anche i file grezzi si possono ripubblicare.

#### 2. Fonti e file (ogni dato dice il suo file)

Tutte le fonti del Comune sono su `https://dati.comune.milano.it/api/3/action/package_search?q=...` (CKAN). Ricerca fatta con 21 parole chiave (bilancio, rendiconto, spesa, entrate, PEG, missioni, tributi, sanzioni...), 687 dataset trovati in tutto; elenco in `raw/search_all.json`. Tutto in `pulito/inventario.csv` (39 righe).

| id | cosa | anni | dettaglio | file in raw/ |
|---|---|---|---|---|
| ds397 | Bilancio comunale, rendiconto 2015-16 e previsioni 2017-19 | rend. 2015, 2016 | capitolo PEG | ckan_ds397 |
| ds396 | idem, rendiconto 2016-17, previsioni 2018-20 | rend. 2016, 2017 | capitolo | ckan_ds396 |
| ds399 | idem, 2017-18, previsioni 2019-21 | rend. 2017, 2018 | capitolo | ckan_ds399 |
| ds400 | idem, 2018-19, previsioni 2020-22 | rend. 2018, 2019 | capitolo | ckan_ds400 |
| ds401 | idem, 2019-20, previsioni 2021-23 | rend. 2019, 2020 | capitolo | ckan_ds401 |
| ds1936 | idem, 2020-21, previsioni 2022-24 | rend. 2020, 2021 | capitolo | ckan_ds1936 |
| ds2352 | idem, 2021-22, previsioni 2023-25 | rend. 2021, 2022 | capitolo | ckan_ds2352 |
| ds2738 | idem, 2022-23, previsioni 2024-26 | rend. 2022, 2023 | capitolo | ckan_ds2738 |
| ds2956 | idem, 2023-24, previsioni 2025-27 | rend. 2023, 2024 | capitolo | ckan_ds2956 |
| ds3013 | idem, 2024-25, previsioni 2026-28 (aggiornato 21/8/2026) | rend. 2024, 2025 | capitolo | ckan_ds3013 |
| ds227 | Bilancio trasparente: spesa corrente per missioni e programmi | consuntivo 2012; assestato 2013; previsione 2014 | missione/programma (solo nomi) | ckan_ds227 |
| ds284 | PEG spese correnti, consuntivo 2013 | 2013 | titolo/macroaggregato/missione/programma/centro di costo | ckan_ds284 |
| ds285 | PEG entrate correnti, consuntivo 2013 | 2013 | titolo/tipologia/voce | ckan_ds285 |

Ogni dataset ha CSV + JSON (i piu' recenti anche ODS). Scaricati tutti: 102 MB circa per questi 13. I JSON e gli ODS sono copie degli stessi dati, non servono.

**Altri file scaricati (utili ma secondari):**
- SIOPE spese del Comune: 2017 e 2018 (annuale), poi 62 file mensili da settembre 2019 a luglio 2025 (`raw/ckan_siope_spese/`, `raw/ckan_ds738`, `ckan_ds739`). Sono PAGAMENTI (cassa) per codice SIOPE (natura economica), NON per missione. Servono solo come controllo. **Mesi che nel catalogo non esistono**: nov 2019, feb-mar-apr 2020, set-ott 2020, giu 2023, ago 2023, dic 2023; niente dopo luglio 2025 (cercati uno per uno, non trovati). Le colonne cambiano da un file all'altro (`importo_2017`, `imp_uscite_att`...).
- ds478 (pernottamenti con imposta di soggiorno, non euro), ds312 (addizionale IRPEF dovuta per anno d'imposta), ds697 (incassi PagoPA), ds633 (bilancio partecipativo: NON e' il bilancio del Comune, da ignorare).
- Popolazione: `raw/ckan_pop/` (ds71, ds73).
- Indici prezzi NIC di Milano per gruppi di spesa: `raw/ckan_nic/` (ds240, ds241, ds1431, ds2977). **Non hanno la riga "indice generale"**: per deflazionare conviene l'indice nazionale FOI gia' scaricato dal filone 12 (vedi punto 6).

#### 3. Come e' fatto il dato del Comune (colonne, unita')

Colonne comuni alle dieci edizioni: Tipo (ENTRATE/USCITE); PDC-Missione, PDC-Programma (solo uscite); PDC-Livello1..4 (per le uscite: titolo, macroaggregato...; per le entrate: titolo, tipologia, categoria, IV livello) con descrizioni; Centro di costo; Capitolo (+ Articolo, Numero fino a ds2956); Centro di responsabilita'; **due colonne Rendiconto, tre Stanziamento, una Stanziamento di cassa**; Direzione. Importi in euro (non migliaia). Ogni riga e' un capitolo di bilancio: ~5.200-6.700 righe per edizione (ds1936: 6.699; ds3013: 5.183).

**Prevision vs consuntivo - come l'ho separato.** Nelle tabelle pulite c'e' sempre la colonna `fase`:
- `consuntivo` = colonne "Rendiconto" (misura `rendiconto`; per le entrate sono accertamenti, per le uscite impegni - il dataset non lo dice, lo deduco dal fatto che nelle entrate il totale supera le uscite di 0,5-0,9 miliardi e dal confronto col Ministero, vedi sotto);
- `previsione` = colonne "Stanziamento" (misura `stanziamento_competenza`) e "Stanziamento di cassa" (misura `stanziamento_cassa`, solo primo anno);
- colonna `anni_dopo_ultimo_rendiconto` (1, 2, 3) dice quanto lontano e' lo stanziamento.
- colonna `da_usare` = 1 sulle righe consigliate per non contare due volte la stessa cosa (rendiconto: edizione piu' recente che contiene quell'anno; previsione: solo il primo anno di stanziamento).

#### 4. Tabelle pulite (cartella `pulito/`)

- `spesa_missioni.csv` (8.826 righe): anno, fase, misura, titolo di spesa (1 correnti, 2 conto capitale, 3 attivita' finanziarie, 4 rimborso prestiti, 5 anticipazioni, 7 conto terzi), missione, programma, importo in euro. Contiene anche ds227 (2012-2014) e ds284 (2013) con i codici ricostruiti dai nomi. Separatore `;`, punto decimale. **Per "quanto spende il Comune" filtrare titolo = 1 (spese correnti) e/o escludere titolo 7 (partite di giro).**
- `entrate.csv` (5.690 righe): anno, fase, titolo/tipologia/categoria/IV livello con descrizioni, importo. Per il 2013 (ds285) i livelli numerici sono -1 e ci sono solo i nomi.
- `bilancio_capitoli.csv` (245 mila righe, 33 MB): tutti i capitoli con importo diverso da zero, entrate e uscite, tutte le edizioni - serve per cercare voci precise (Area C, multe, ...). Descrizione capitolo come nel dato.
- `inventario.csv`: tutte le risorse, con anni, fase, dettaglio, unita', codifica, formato numeri, licenza, URL.
- `controllo_coerenza.csv`: i controlli del punto 7.
- `corrispondenza_funzioni_missioni.csv`: vecchia classificazione (DPR 194/1996) -> nuova (D.Lgs. 118/2011), a mano, con "1:1 / 1:n / n:1 / nessuna".
- `popolazione_milano.csv`: abitanti per anno (due definizioni, vedi sotto).
- `indice_prezzi_annuo_FOI_da_strand12.csv`: copia (non modificata) dal filone 12.

**Entrate che interessano alla domanda (livello capitolo, in `bilancio_capitoli.csv`, rendiconto in milioni di euro):**
- Area C (capitolo "PROVENTI DA ZTL AREA C"): 2016 32,3; 2019 32,9; 2023 28,8; 2025 33,7 (corretto il 1/11/2026: i primi valori sommavano due edizioni dello stesso anno; nel 2020 16,1). Dal 2023 compare anche "PROVENTI DA ZTL - NUOVA TARIFFAZIONE ACCESSO AL CENTRO STORICO" (1,7; 1,0).
- Sanzioni codice della strada: 2016 278,3; 2019 243,9; 2023 244,1; 2024 320,2; 2025 260,8 (+33,6 "esercizi precedenti") (corretto il 1/11/2026: i primi valori sommavano due edizioni). Nel 2013 (ds285) "AMMENDE PER CONTRAVV." 410,5. Il nome del capitolo cambia quasi ogni anno: **per le serie storiche serve un elenco di capitoli equivalenti, da fare in fase 2**.
- "Recupero spese postali notifica verbali" 2016 60,3; 2023 92,7; 2025 39,5 (e' un'entrata per rimborso spese, non una multa).
- Imposta di soggiorno: 2016 41,4; 2019 59,1; 2023 62,7; 2025 114,0 (corretto il 1/11/2026: i primi valori sommavano due edizioni).
- Tributi, trasferimenti, extratributarie: livello titolo/tipologia in `entrate.csv`.

#### 5. Anni piu' vecchi: verdetto

**Conviene? Si', ma con il Ministero dell'Interno, non con OpenBilanci.** Da decidere con Davide.

1. **Ministero dell'Interno - Finanza locale - "Certificati Consuntivi"** (`finanzalocale.interno.gov.it/apps/floc.php/certificati/index/codice_ente/1030491450/cod/4/anno/ANNO/md/0/cod_modello/CCOU/tipo_modello/U/cod_quadro/QUADRO`, codice ente di Milano = 1030491450). Accesso libero senza login, ma e' **una pagina HTML per anno e per quadro**, nessun file da scaricare in blocco. Provato: Milano ha dati dal **1998** (1996 = "dati assenti"; 1997 non provato) al 2015 almeno. Quadro 3 = riepilogo spese per titolo (impegni, pagamenti); Quadro 4 = spese correnti per **funzione e servizio** x **intervento** (personale, beni, servizi, trasferimenti, interessi...); Quadro 5 = investimenti. Scaricate 8 pagine di prova in `raw/ministero_interno_campione/`.
   - Controllo: Titolo I 2013 = 2.615.331.335,35 euro = esattamente la somma di ds284. Titolo I 2015 = 2.793.159.486,27 = ds397 (2.793,2 M). Quindi i due mondi si agganciano.
   - 2014 (anno mancante nel Comune): Titolo I impegni 2.626,9 M; 2012: 2.505,3 M (ds227 dice 2.443,7 M: 61,6 M di differenza, da capire).
   - Licenza: la pagina non dice nulla. E' dato pubblico del Ministero, ma **da chiedere/verificare prima di ripubblicare i file grezzi**; i numeri si possono citare con la fonte.
   - Costo per fare tutta la serie: circa 18 anni x 3-4 quadri = ~70 pagine; con pause educate e' una mezz'ora.
2. **BDAP Open Data** (`bdap-opendata.rgs.mef.gov.it`, CKAN anche questo, licenza CC-BY). Ha dataset "20NN - Regione - Gestione finanziaria Entrate/Spese Enti Locali" per **2013, 2014, 2015 soltanto** (vecchia classificazione), un file per regione e anno: la Lombardia entrate pesa 46 MB per anno (Milano = 96 righe). **Le SPESE della Lombardia non ci sono** (19 regioni su 20), le entrate si'. Quindi: per le entrate 2013-2015 va bene (con risorsa per risorsa: ad es. 2013 Codice della strada 408,2 M, TPL 376,4 M, addizionale IRPEF 177,4 M, tutto coerente con ds285), per le spese no. Dal 2016 in poi i rendiconti armonizzati non sono su questo CKAN (c'e' un altro portale `openbdap.rgs.mef.gov.it`, a interfaccia web, non verificato). Scaricato: solo l'estratto di Milano 2013 (`raw/bdap_campione/entrate_2013_MILANO_estratto.csv`). Il file della Lombardia intero l'ho tenuto solo in streaming e cancellato.
3. **OpenBilanci** (Openpolis): non ha API pubblica (`/api/` = 404); riporta gli stessi certificati del Ministero (dichiarato nella pagina licenze); serie vecchia fino al 2015, nuova classificazione dal 2016; copertura dichiarata 2005-2022 (preventivi), consuntivi fino al 2021. **Licenza CC BY-NC-SA 4.0**: non commerciale e "condividi allo stesso modo" - scomoda per un sito. Verdetto: non serve, il Ministero e' la fonte originale e dal Ministero si ha di piu'.

#### 6. Denominatori

- **Abitanti**: Comune di Milano ds71/ds73 = "popolazione calcolata ISTAT" a fine anno, 1880-2024 (**manca il 2025**). `pulito/popolazione_milano.csv` mette accanto la somma dei quartieri dell'anagrafe (ds205, del filone 15 minuti, letta senza modificarla). **Trappola: le due serie non coincidono** (2012: 1.263.087 calcolata vs 1.366.409 anagrafe, differenza 103 mila perche' la serie "calcolata" ha la rottura del censimento 2011; 2024: 1.365.698 vs 1.407.044). BDAP riporta per il 2013 "Popolazione ISTAT" = 1.345.851, che nel file del Comune e' il valore del 2015: serie ancora diversa. Per il "pro capite" bisogna scegliere una definizione e dirlo. Per il 2025 si puo' prendere ISTAT (demo.istat.it) quando serve.
- **Prezzi**: `indice_prezzi_annuo_FOI_da_strand12.csv` = FOI (famiglie operai e impiegati) senza tabacchi, Italia, medie annue 1996-2025 raccordate tra le basi, 2025 = 100 (es. 2015 = 82,372; 2025 = 100). Fatto dal filone 12, non rifatto. E' nazionale, non di Milano.

#### 7. Controlli di coerenza (dettaglio in `pulito/controllo_coerenza.csv`)

1. **Stesso anno di rendiconto in due edizioni**: per 2016-2023 i valori sono identici capitolo per capitolo (differenza 0,00 euro, totali di entrate e uscite uguali). Per il **2024** i totali sono uguali (uscite 4.401,6 M; entrate 4.960,7 M) ma l'edizione 2024-2028 ha rinumerato tutti i capitoli (3.059 su 5.263 diversi) e ha spostato **90,4 M da 12/1 (Infanzia, minori, nidi) al nuovo programma 12/11 (Asili nido)**. Quindi 12/1 + 12/11 vanno sommati per avere continuita'.
2. **Pareggio delle previsioni**: in ogni edizione e anno, stanziamento entrate = stanziamento uscite (differenza 0,0 M). Quindi i totali previsti (6-11 miliardi) comprendono tutto, anche prestiti, fondi, partite di giro, anticipazioni.
3. **Previsione contro consuntivo (solo titolo 1, spese correnti)**: la previsione del primo anno e' sempre sopra il consuntivo: es. 2017 previsione 3.161 vs consuntivo 2.679; 2025 3.711 vs 3.209 (milioni). Dentro la previsione ci sono accantonamenti (fondo crediti di dubbia esigibilita' ecc.) e capitoli non impegnati. **Non vanno confrontati come se fossero la stessa cosa.**
4. **Stesso anno di previsione in edizioni diverse**: cambia molto (es. uscite 2022: 6.472 M nell'edizione 2018-22, 11.629 M in 2019-23, 10.266 M in 2020-24). Il "terzo anno" di ogni edizione e' una cifra di programmazione, non confrontabile con il resto. Usare solo il primo anno (flag `da_usare`).
5. **ds227 (milioni) vs ds284 (euro) per il 2013**: spesa corrente "assestato" 2.911,0 M (include 338,8 M di fondo svalutazione crediti) contro impegni a consuntivo 2.615,3 M. Coerente se si toglie il fondo (2.572 M, 43 M sotto: non e' lo stesso istante). In ds227 il TOTALE di ogni missione e il TOTALE generale quadrano con la somma dei programmi (differenza 0,00).
6. **PEG vs Ministero**: Titolo I 2013 e 2015 coincidono (punto 5). Il Ministero parla di "spese correnti al netto della spesa per alimentazione del fondo di solidarieta' comunale (FSC)" per 2013-2015: il trattamento del FSC cambia nel tempo, da verificare nei PEG.

#### 8. Trappole dei dati (da non dimenticare)

1. **Formati dei numeri diversi per edizione**: ds397, ds396, ds399, ds400 usano "3.800.930,47" (punto migliaia, virgola decimale); ds401 usa "19,406.40" (virgola migliaia, punto decimale); ds1936 e successive "12222.22". ds399 ha "-" al posto di zero; ds396 ha celle di soli spazi (8.251). Parsing per file in `scripts/common.py`. Letto male = errori di 1000x.
2. **Codifiche diverse**: ds397, ds399, ds400, ds227, ds284, ds285 sono cp1252/ASCII; ds396, ds401 e le piu' recenti UTF-8. In ds227/ds284/ds285 accenti e apostrofi sono persi ("COMPETITIVIT+", "MOBILITA").
3. **Intestazioni delle colonne cambiano ogni anno** ("RENDICONTO 2015", "Rendiconto 2024", "STANZIAMENTO  2018" con doppio spazio, " RENDICONTO 2016 " con spazi in ds396; ds401 ha "ASSESTATO DI CASSA" senza anno; ds3013 ha 27 colonne, non 29).
4. **Codici di missione/programma scritti "1" o "01"** a seconda dell'edizione: vanno convertiti in numeri (fatto).
5. **Il rimborso dei prestiti (Titolo 4) e' distribuito su molte missioni**: nel rendiconto 2015 la missione 10 (trasporti) vale 1.324 M con tutti i titoli, ma solo 952 M di spese correnti (Titolo 1); 90 M sono rimborso prestiti (Titolo 4), nel 2025 99 M. Dal 2018 compare anche la missione 50 "Debito pubblico" che raccoglie solo una parte del Titolo 4 (41 M nel 2018, 31 M nel 2023, 109 M nel 2025 su 279 M di Titolo 4 totale). **Per sapere "quanto va ai trasporti" usare il Titolo 1 (e il Titolo 2 per gli investimenti), non il totale della missione.**
6. **Missione 99 (conto terzi/partite di giro)** vale 280-624 M all'anno e salta a 623,7 M nel 2023 (era 280,6 M nel 2022 e 357,2 M nel 2024). Non e' spesa del Comune.
7. **I totali di spesa del rendiconto cambiano di molto nel tempo** (4,0 miliardi 2015 -> 4,7 miliardi 2025) ma includono capitale, prestiti e partite di giro: per le serie da chiamare "spesa" usare spese correnti (Titolo 1: 2,8 -> 3,2 miliardi).
8. **Riclassificazioni possibili tra anni consecutivi** (non verificate): a rendiconto missione 1 sale da 285 M (2018) a 337 M (2019) e missione 3 scende da 216 a 177 M; la missione 14 (sviluppo economico) scende da 96 M (2015) a 14 M (2016) nel Titolo 1. Probabilmente cambio di assegnazione di costi (personale, trasferimenti) non cambiamento di spesa: controllare prima di commentare.
9. **Programmi che compaiono o spariscono**: 12/11 "Asili nido" ha importi solo nell'edizione 2024-2028 (88,3 M nel 2024, 90,8 M nel 2025, in Titolo 1), mentre 12/1 scende di conseguenza; 10/1 (ferroviario) e 10/4 (altre modalita') esistono come codici solo in alcune edizioni ma senza spese correnti; 12/5, 17/1, 20/3 hanno importi quasi nulli. Per l'elenco dei programmi per edizione vedere `pulito/spesa_missioni.csv`.
10. **Il "rendiconto" non e' denominato come tipo di dato**: le tabelle non dicono se sono impegni/accertamenti o pagamenti. Il confronto col Ministero (impegni) quadra al centesimo per il Titolo 1 2013 e 2015, quindi sono impegni/accertamenti di competenza.
11. **Il primo stanziamento di ogni edizione non e' dichiarato come "iniziale" o "assestato"**: l'edizione e' pubblicata a primavera dell'anno dopo il rendiconto, senza data di riferimento. Per il 2013 ds227 dice esplicitamente "assestato"; per il 2014 "al 27/02/2014".
12. **Il solo anno 2012 in ds227** ha 61,6 M in meno del Ministero (2.443,7 vs 2.505,3): non spiegato.
13. **Date di aggiornamento**: ds397 (2019), ds396 (2018/2022 JSON), alcuni JSON piu' recenti dei CSV: CSV e JSON potrebbero non coincidere. Ho usato i CSV.
14. **Le tabelle non hanno la "Direzione" stabile**: ds3013 ha codici tipo "2_C", prima codici "DIR14"; la riorganizzazione degli uffici impedisce confronti per direzione.
15. **Popolazione**: due definizioni e una rottura nel 2012 (punto 6).
16. **Pro capite 2025**: manca la popolazione del 2025 in ds71/ds73.

#### 9. Cosa manca / cosa resta da decidere

- Consuntivo **2014** per missione: solo dal Ministero (Quadro 4, per funzioni vecchie) o dal PEG 2014 non pubblicato come dato aperto.
- Anni 2012-2013: solo spesa corrente (e 2013 entrate correnti); niente spese in conto capitale nelle fonti del Comune.
- Anni prima del 2012: decidere se fare la raccolta dal Ministero (70 pagine HTML) - con la corrispondenza vecchio/nuovo in `corrispondenza_funzioni_missioni.csv`: molte righe sono 1:1 o n:1, ma **non esiste una corrispondenza 1:1 per**: personale (interventi vs macroaggregati), assistenza/beneficenza (si spezza in 5-6 programmi), biblioteche/musei, anagrafe/statistica, farmacie e servizi produttivi, affissioni e pubblicita', e per le voci nuove (fondi, debito, giovani, lavoro, sicurezza urbana). Inoltre dal 2015 cambia il metodo di contabilizzazione (competenza finanziaria potenziata): le spese in conto capitale (3,0 miliardi di impegni nel 2008, 0,75 nel 2015) non sono confrontabili.
- Popolazione 2025.
- Elenco dei capitoli equivalenti per le serie storiche di multe, Area C, sosta, imposta di soggiorno.


### Fase 3 — pagina (2026-11-01)

- Pagina `docs/bilancio-comune/` (programma `scripts/pagina.py`), voluta da Davide il 1/11/2026. Spese correnti per missione in euro 2025 per abitante, entrate per tipo, tributi, voci concrete (trasporto pubblico, multe, Area C, imposta di soggiorno, dividendi), metodo.
- **Trappola nuova**: `bilancio_capitoli.csv` ha ogni anno 2016-2024 in due edizioni; sommarle raddoppia (Area C, multe e imposta di soggiorno della fase 1 erano doppie, corrette sopra). Regola: una sola edizione per (tipo, anno).
- Sorprese: spesa corrente per abitante in euro 2025 da 2.520 (2015) a 2.350 (2025, −6,7%; 2025 con gli abitanti 2024, segnato come stima). I biglietti coprono il 52,6% del trasporto pubblico nel 2015 e il 37,9% nel 2025 (spesa 803,5 → 1.066,6 milioni). Nel 2020 le entrate correnti calano solo del 2,8%: −553,8 milioni di entrate proprie, +554,8 di trasferimenti. Dividendi da 56,6 a 203,2 milioni.
- Possibili riclassificazioni tra missioni (1, 2, 3, 14: segnate con asterisco, scritte come "sembra"); sosta a pagamento non mostrata (capitoli piccoli e nomi cambiati nel 2020); multe, imposta di soggiorno e trasferimenti TPL sono somme di capitoli scelti per nome (`capitoli_usati.csv`), segnate come stima.

## 18. L'acqua del rubinetto, zona per zona

_Fonti, date di scarico, licenze, scelte, problemi. Cartella `acqua-del-sindaco/` (nome scelto da Davide)._

- 2026-10-30 — Filone chiesto da Davide (nella sua richiesta numerato 16). Domanda: com'è l'acqua nelle diverse zone MM (durezza, minerali, nitrati), nelle stagioni e negli anni; più le perdite della rete.
- **Regole**:
  - I valori sotto soglia ("<0,05") restano "sotto soglia".
  - Gli accenti rovinati si correggono e si annotano qui.
  - L'acqua sotto i limiti di legge è acqua a norma: le differenze tra zone non vanno presentate come rischi.
  - Servizio "scrivi il tuo indirizzo" con i civici aggregati per zona.

### Fase 1 — raccolta (2026-10-30)

**NOTE - L'acqua del sindaco, zona per zona (fase 1: raccolta e controllo)**

Data di lavoro: 30 ottobre 2026. Nessun grafico, nessuna pagina. Tutto in locale, niente git.
Regola di tono: se un valore e' sotto il limite di legge, l'acqua e' conforme. Mai linguaggio di rischio.

#### 1. Le fonti (tutte dal portale dati.comune.milano.it, CKAN, senza login)

Ricerca fatta con l'API `package_search` (parole: "analisi dell'acqua", "trimestre", "perdite", "acquedotto", "potabile", "rete idrica") e con `package_list` (2.611 dataset in tutto). Ho scaricato 15 dataset = 30 file (CSV + JSON di ognuno, il JSON di ds1827 e' uno zip), totale 13,3 MB in `raw\<dataset>\`. Elenco con dimensioni e licenze: `pulito\inventario_fonti.csv`; elenco grezzo: `raw\_inventario.json`. Comando per rifare: `scripts\01_scarica.py`.

| Dataset (CKAN) | Che cosa contiene | Periodo | File (byte) |
|---|---|---|---|
| ds1828, ds1829, ds1861, ds1915, ds1948, ds2970 "Analisi dell'acqua 2021 ... 2026" | un valore per parametro, zona MM, mese (colonne `parametroMisurato, limitiLegge, valoreRilevato, unitaMisura, zonaNome, zonaId, mese, anno, dataCaricamento, info`) | gen 2021 - set 2026 (67 mesi su 69 attesi, vedi sotto) | CSV da 142.791 a 215.103 byte, 576-864 righe ciascuno |
| ds679 (4T 2018), ds737 (2T 2019), ds712 (4T 2020), ds1586/1605/1646/1670 (1T-4T 2021) "Ambiente: Analisi dell'acqua N trimestre" | un solo valore per parametro per tutta Milano ("Acqua di Milano"), senza zona e senza mese (colonne `Parametro, Limiti di legge, Acqua di Milano, Unita' di misura`) | 7 trimestri sparsi: 2018-Q4, 2019-Q2, 2020-Q4, 2021-Q1..Q4 | CSV di ~590 byte, 18 righe ciascuno |
| ds1827 "civici aggregati per zone MM" | civico -> zona MM (+ municipio, NIL, coordinate) | foto del 2022 | `civici_zone_mm_no_dupl.csv`, 8.258.347 byte, 62.587 righe |
| ds1571 "Acqua immessa, erogata e perdite idriche - Anno 2018" | 1 sola riga | 2018 | CSV 220 byte |

Non esistono altri trimestri (1T-3T 2018, 1T/3T/4T 2019, 1T-3T 2020): non ci sono sul portale. Non esiste un dataset con i **poligoni** delle zone MM (cercato per "zone", "milanoblu", "acquedotto"): le zone vanno ricostruite dai civici (vedi sotto).
Extra visti ma NON scaricati (fuori mandato): ds502 fontanelle, ds625 case dell'acqua, ds523 consumo di acqua pro capite 2000-2011.

**Licenza.** Tutti i dataset sono `cc-by` su CKAN; per le analisi e per ds1827 la risorsa dichiara CC BY 4.0 (A21_CCBY40), per ds1571 CC BY 3.0 IT (A23_CCBY30IT): la fonte vera dei dati di ds1571 e' ISTAT (tavola 17 GMA 2021), il Comune li ha estratti. Si possono ripubblicare citando la fonte ("Comune di Milano - dati.comune.milano.it, CC BY 4.0"; per le perdite anche ISTAT). Il file dei civici del Comune (ds634, in `citta-15-minuti`) e' letto soltanto, non copiato.

#### 2. Il problema degli accenti (per il JOURNAL)

Controllati byte per byte tutti i CSV e JSON di dati. Risultato: **solo 3 file hanno un problema**, gli altri sono UTF-8 pulito (nessun "Ã¨" da nessuna parte; il "\x88" non c'e').

1. **`getdatiqualitaacqua_2024.csv` (e anche il suo .json)**, solo le righe di **dicembre 2024** (48 righe, 16 campi): doppia codifica **cp850 -> letto come cp1252 -> salvato in UTF-8**. Segni: "µ" appare come `æ` (cp850 0xE6), "°" come `ø` (0xF8), "à" come `…` (0x85, che in cp1252 e' i puntini). Esempi: `æg/l`, `æS/cm`, `øF`, `Residuo Fisso A 180ø`, `Conducibilit…`, `Unit… pH`. Riparazione: `testo.encode('cp1252').decode('cp850')` applicata ai campi che contengono uno di quei tre caratteri.
2. **`ds737_qualita_acqua_.csv`** (2T 2019): una sola parola, `conducibilitŕ` (ŕ = U+0155). E' una "à" scritta in cp1252 e letta come cp1250. Riparazione: `encode('cp1250').decode('cp1252')`. (Lo stesso difetto e' nel .json di ds679, che non uso.)
3. **`ds679_analisi_acqua.csv`** (4T 2018): non e' UTF-8 ma **cp1252** (byte singoli 0xE0, 0xB0, 0xB5). Letto come cp1252 e' corretto. Il suo .json invece e' UTF-8 corretto (tranne la parola del punto 2).

Altre sporcizie di testo: spazi non separabili (U+00A0) nei limiti ("valori consigliati", "da  6,5 a 9,5": ripuliti); `Unita'` e `conducibilita'` con apostrofo al posto della "à" nei trimestrali 2020-2021 (normalizzati al nome del parametro); l'unita' della conducibilita' nei mensili e' scritta `µS/cm a 20°` (manca la "C"). Dopo le riparazioni nei campi tenuti restano solo `°`, `à`, `µ`, tutti attesi (controllo automatico nello script). Dettaglio: `pulito\_controlli\codifica_riparazioni.csv`, `pulito\_log_pulizia.txt`.

#### 3. Valori sotto la soglia di rilevabilita' ("<0,05")

Tengo il testo originale (`valore_testo`), poi `sotto_soglia` = 1, `soglia` = numero dopo il "<", e `valore` VUOTO. Mai convertito in 0 e mai nella soglia.
- Sul totale: 1.239 righe su 4.699 misurate sono sotto soglia = **26,4%** (nei soli mensili 1.200 su 4.573 = 26,2%).
- Per parametro (quota sotto soglia sulle misurate): ammonio 100%, fluoruri 100%, nitriti 100% (in tutta la serie non c'e' mai un numero), manganese 91%, cloro residuo 56%, arsenico 33%; tutti gli altri 0%. File: `pulito\_controlli\sotto_soglia_per_parametro.csv`.
- **Trappola: la soglia cambia nel tempo** (cambia il laboratorio/metodo, non l'acqua). Ammonio da <0,10 a <0,05; nitriti da <0,20 a <0,05; fluoruri da <0,5 a <0,15; cloro residuo da <0,01 a <0,04; manganese da <1 a <1,25 (sale!). Il cambio e' nel 2022 (convivono nello stesso anno). Quindi la "quota sotto soglia" per anno non si puo' confrontare e non si puo' mai fare un grafico delle soglie come se fossero valori. File: `soglie_sotto_limite_per_parametro_anno.csv`.
- Scritti anche con il punto ("<0.10", "<0.5") nei file 2021, 2024 (e dic 2024): tutti letti.
- 4 valori di manganese "0" (mag-giu 2023, NE/NO/SO): sono quasi certamente "sotto soglia" scritti 0. Li tengo come numero ma con una nota (`nota_valore`).

#### 4. La tavola pulita `pulito\analisi.csv` (4.926 righe, 33 colonne, separatore `;`, UTF-8)

- 4.800 righe mensili per zona (2021-01 .. 2026-09) + 126 righe trimestrali "Tutta Milano" (7 trimestri x 18 parametri). Le righe trimestrali hanno `periodo_tipo = trimestre`, `zona_codice = MI`, `zona_id` vuoto; NON si sommano ai mensili (nel 2021 si sovrappongono).
- Colonne chiave: `periodo` (2024-03 o 2021-Q2), `anno`, `mese`, `trimestre`, `data_riferimento`, `zona_codice/nome/id`, `parametro` (nome normalizzato), `valore`, `unita`, `sotto_soglia`, `soglia`, `qualita_dato` (ok / sotto_soglia / non_misurato / anomalo), `valore_testo` (originale), `limite_testo`, `limite_tipo` (legge / consigliato / nessuno), `limite_min`, `limite_max`, `entro_limite_legge`, `entro_valore_consigliato`, `data_caricamento`, `file_origine`, `riga_origine`.
- **18 parametri** (nomi uniformati; unita' uniformate): pH; residuo fisso a 180 °C (mg/L); durezza (°F); conducibilita' a 20 °C (µS/cm); calcio, magnesio, sodio, potassio, bicarbonati, cloruri, solfati, fluoruri, nitrati, nitriti, ammonio, cloro residuo (mg/L); arsenico, manganese (µg/L). Nomi: nei trimestrali sono minuscoli e "bicarbonato", nei mensili "Bicarbonati"; "Cloro Residuo" ecc. Nessun parametro e' cambiato nome o unita' in modo sostanziale (controllo automatico: 1 sola unita' per parametro dopo la normalizzazione). `pulito\parametri_info.csv` contiene la spiegazione in italiano di ogni parametro (colonna `info` dei file, un solo testo per parametro).
- **Limiti.** Cloruri 250, solfati 250, sodio 200, potassio 10, nitrati 50, nitriti 0,5, ammonio 0,5, fluoruri 1,5, arsenico 10, manganese 50, conducibilita' 2500, pH 6,5-9,5 sono "limiti di legge" come li chiama il file. Durezza 15-50 °F, residuo fisso 1500 mg/L (asterisco) e cloro residuo 0,2 (asterisco) sono solo **valori consigliati** (i trimestrali lo scrivono: "valori consigliati", "valore max consigliato", "valore consigliato 0,2"). Calcio, magnesio, bicarbonati: "non previsto". Per questo ho due colonne separate, `entro_limite_legge` e `entro_valore_consigliato`. Il cloro residuo 0,2: il file dice "massimo consigliato", ma nella pratica quel valore e' spesso citato come minimo: **da verificare con MM prima di scriverlo in pagina**. Due valori (1,43 mg/L ott 2024 NE; 1,33 mg/L set 2026 SO) sono sopra quel 0,2 consigliato: sono valori di cloro, non un superamento di legge.
- Valori fuori dai limiti di legge in tutta la tavola: **zero** (controllo: `valori_oltre_limite.csv` contiene solo i 2 casi di cloro "consigliato"). Nessuna riga sotto soglia con soglia piu' alta del limite.
- Duplicati: nessuno (chiave periodo + zona + parametro; nessuna riga identica).
- Valori estremi (z robusto > 6): 14, quasi tutti cloruri/solfati di singoli mesi e i due cloro sopra; elencati in `valori_estremi_z_robusto_oltre_6.csv`, NON tolti.

#### 5. Trappole dei dati (da non dimenticare)

1. **Lacune nei mesi**: mancano **novembre 2025** e **maggio 2026** per intero. Ottobre 2026 non c'e' ancora. Il 2026 va da gennaio a settembre.
2. **Dicembre 2024 e' strano**: solo 3 zone (manca Sud-Ovest), Sud-Est ha 12 parametri su 18, il campo `info` contiene "Lorem ispum" (testo finto), data di caricamento 15/06/2024 (sei mesi PRIMA del mese a cui si riferisce) e proprio queste righe hanno la codifica sbagliata. Va trattato come dato sospetto/provvisorio, non come serie regolare.
3. **`dataCaricamento` non e' una data di pubblicazione affidabile**: ottobre 2021-aprile 2022 risultano caricati tra marzo e maggio 2021, dicembre 2025 risulta caricato il 14/01/2025 (probabile refuso per 2026), ecc. Elenco in `caricamento_prima_della_fine_del_mese.csv`. Non usarla per niente. Settembre 2021 ha una data diversa quasi per ogni riga (dal 9 ottobre al 28 dicembre 2021): date evidentemente generate.
4. **Il 2024 e' un anno "a metà" per i parametri**: il 24% delle righe del 2024 e' `-` (non misurato; 227 righe in tutto, di cui 24 a gennaio 2025). Nel 2024 (e a gennaio 2025) i parametri sono misurati a rotazione, in due gruppi: gruppo A = ammonio, cloruri, fluoruri, nitrati, nitriti, solfati (6); gruppo B = arsenico, calcio, durezza, magnesio, manganese, potassio, sodio (7). Ogni mese ne manca uno dei due gruppi (si misurano 11 o 12 parametri su 18; pH, residuo fisso, conducibilita', bicarbonati e cloro sempre). Quindi per calcio, magnesio e durezza nel 2024 ci sono valori solo in alcuni mesi (e per zona in modo diverso, vedi `parametri_misurati_per_mese_zona.csv`). `-` NON e' zero: e' "non misurato" (`qualita_dato = non_misurato`).
5. **Valori ripetuti**: nel 2021 il 74% dei valori e' identico a quello del mese prima (stessa zona, stesso parametro): i valori mensili 2021 sono a blocchi di 2-3 mesi uguali, cioe' sono in pratica trimestrali. Nel 2022 il 15%, 2023 30%, 2024 14%, 2025 44%, 2026 49% (es. gennaio e febbraio 2025 hanno gli stessi calcio e durezza). Non e' un errore di lettura: e' come il Comune pubblica. Impatto: la "stagionalita'" mensile non e' misurata mese per mese in tutti gli anni. Controllo: `valori_uguali_al_mese_precedente_per_anno.csv`.
6. Due valori non leggibili tenuti ma NON numerici (`qualita_dato = anomalo`): calcio NO maggio 2022 = `7'`; cloro residuo SE ottobre 2024 = `>0,04` (probabile "<0,04" scritto male). Non li ho "corretti".
7. Decimali con virgola e con punto mescolati (es. "0,2*" e "0.2*", "Da 6.5 a 9.5"); asterischi sui limiti; tutti normalizzati ma il testo originale e' in `valore_testo` / `limite_testo`.
8. Ordine delle righe: nei JSON 2021-2024 le righe sono in ordine diverso dai CSV. Confrontati per chiave: CSV e JSON sono identici in tutti i campi di dati (0 celle diverse). Uso i CSV.
9. Controllo di coerenza: le medie mensili 2021 delle 4 zone sono vicine ai 4 valori trimestrali "Tutta Milano" 2021 (differenza mediana 0,9%, massima 12,5% su potassio che vale 1-2 mg/L, quindi arrotondamento). `confronto_2021_trimestrale_vs_mensile.csv`.
10. I valori sono di **4 zone**, non dei singoli quartieri: ogni zona e' una grande area di rete (Nord-Ovest id 6, Sud-Ovest id 15, Sud-Est id 16, Nord-Est id 18). I codici id non sono mai cambiati nel tempo e i nomi coincidono con quelli dei civici ("Milano Nord Ovest" = "Nord-Ovest").
11. Sulle differenze tra zone: sono differenze tra acque diverse tutte conformi (durezza tra 20 e 36 °F in tutta la serie, sempre dentro 15-50). Vietato dire "peggiore/migliore" o "a rischio".

#### 6. Zone e indirizzi

- **4 zone MM**, nessun poligono ufficiale. Il file dei civici (ds1827, 62.587 civici, 8 senza zona) assegna ogni civico a una zona. Municipio -> zone: il 4 e' tutto Sud-Est, l'8 e il 9 tutto Nord-Ovest, il 6 tutto Sud-Ovest; il 1 contiene tutte e 4 le zone, il 2/3/5/7 ne hanno due.
- Le zone sono **spazialmente compatte**: controllo a vicini (7 civici piu' vicini): il 99,68% dei civici ha la stessa zona della maggioranza dei vicini; solo lo 0,18% ha il vicino piu' prossimo in un'altra zona. Quindi i confini esistono davvero e si possono ricostruire. File: `zone_civici_incoerenti_con_i_vicini.csv` (quelli che non tornano).
- **Centro storico**: il confine passa dentro il quartiere: il NIL Duomo ha civici in tutte e 4 le zone (50% Sud-Ovest), Stazione Centrale 52%/48%, Guastalla 73%, Magenta-S.Vittore 64%, Stadio-Ippodromi 60%. 72 NIL su 88 sono interamente in una zona. In centro anche la stessa piazza (Piazza del Duomo) ha civici in zone diverse: con il solo quartiere non si puo' rispondere, serve l'indirizzo. `nil_zone.csv`.
- **Zone approssimate**: celle di 100 m classificate con i 15 civici piu' vicini, levigate, ritagliate sul confine del Comune: `zone_approx.geojson` (4 poligoni, EPSG:4326, etichettati come APPROSSIMATI) e `zone_celle.csv` (18.802 celle con confidenza). Aree: Nord-Ovest 60,7 km2 (33%), Sud-Ovest 56,6 (31%), Sud-Est 51,4 (28%), Nord-Est 14,1 (8%). Il Nord-Est ha l'8% dell'area ma il 16% dei civici (edificato fitto). Sono ricostruzioni, **non confini ufficiali**: 292 celle (1,6%) hanno confidenza < 0,7 (aree di confine) e 491 celle sono a oltre 500 m dal civico piu' vicino (parchi, aree non edificate: zona assegnata per vicinanza). Chiedere a MM i confini veri se si vuole una mappa definitiva.
- **Tavola per "scrivi il tuo indirizzo"**: `civici_zone.csv` (66.826 civici: 62.579 con zona MM ufficiale, 4.247 con zona STIMATA dai vicini perche' non erano in ds1827 o avevano zona vuota; colonna `fonte_zona` e `confidenza`; 4.199 hanno confidenza >= 0,9), `indirizzi_zona.csv` (55.242 coppie via + numero + lettera, ignorando le barre/interni, con zona prevalente: 3 soli indirizzi hanno civici in piu zone), `strade_zona.csv` (4.039 vie: 80 attraversano piu' zone; per queste una via sola non basta, serve il numero). Chiavi di ricerca senza accenti e minuscole: `chiave_via` (es. "via ciccotti ettore") e `chiave_via_token` (parole ordinate, senza "di/del/della": "via ettore ciccotti" e "via ciccotti ettore" danno lo stesso). Le coordinate arrivano dal file civici del Comune di ottobre 2026 (ds634, unite per `IDMASTER`: 60.921 civici su 62.587 combaciano); per gli altri 1.666 restano quelle di ds1827 (probabilmente civici soppressi). Le coordinate dei due file coincidono entro pochi cm (mediana).
- **Trappole indirizzi**: i civici contengono "barre" tipo `15N05`, `1M01`, `93P01` (negozi/interni): il numero che scrive un cittadino e' il numero base. 150 nomi di via compaiono in piu' municipi (vie lunghe che li attraversano o omonime): i 6 indirizzi che risultano in due municipi vanno disambiguati. I nomi nel Comune sono "COGNOME NOME" (es. "CICCOTTI ETTORE") mentre la gente scrive "Ettore Ciccotti".
- I 4.239 civici del file Comune senza zona in ds1827: 2.856 "Iter in corso", 1.298 "Applicato", 85 "In attesa fine lavori".

#### 7. Perdite idriche (`pulito\perdite.csv`)

Una sola riga, **anno 2018** (periodo 1/1-31/12/2018): acqua immessa 213.352, erogata 182.776, pro capite 426 e 365, perdite 14,3%. Le unita' NON sono scritte nel file: ho dedotto **migliaia di m3** (volume) e **litri per abitante al giorno** (pro capite) perche' tornano i conti: (213.352-182.776)/213.352 = 14,33% (= 14,3 dichiarato) e 213.352.000 m3 / (426 L x 365 g) = 1.372.127 abitanti (Milano ha circa 1,37 milioni). Fonte: ISTAT tavola 17 GMA 2021. Niente serie storica, niente suddivisione per zona. Solo un numero di contesto.

#### 8. Quello che manca / da chiedere

- Un confine ufficiale delle 4 zone (MM / Comune): da chiedere.
- Perche' nel 2024 meta' dei parametri manca a mesi alterni (cambio del piano di controlli? da chiedere).
- Il significato esatto di 0,2 mg/L di cloro residuo ("massimo" o "minimo consigliato").
- Altri trimestri 2018-2020 e altri anni di perdite: non pubblicati.

#### 9. Come rifare tutto

`python -I scripts\01_scarica.py <strand>` (download, riprendibile) -> `02_pulisci.py <strand>` -> `03_zone.py <strand> <...\citta-15-minuti\raw\comune_milano>` -> `04_perdite_inventario.py <strand>`. Controlli e log: `pulito\_controlli\`, `pulito\_log_pulizia.txt`, `pulito\_log_zone.txt`.

### Fase 2 — pagina (2026-10-30)

- Pagina `docs/acqua-del-sindaco/`:
  - servizio "scrivi il tuo indirizzo" (l'indirizzo resta nel browser);
  - mappa delle 4 zone (confini approssimati);
  - schede per zona come le etichette delle acque in bottiglia;
  - serie mensili 2021-2026.
- Nessun valore oltre i limiti di legge in nessun mese pubblicato; nessuna stagionalità visibile.
- Quattro valori di manganese scritti "0" (maggio-giugno 2023) sono trattati come probabili "sotto soglia", mai disegnati come zero.

## 19. I censimenti di Milano

_Fonti, date di scarico, licenze, scelte, problemi. Cartella `censimenti/` (nome proposto dal coordinatore; Davide può cambiarlo)._

- 2026-10-30 — Davide: "dati censimento, scaricali fino da quando ci sono, poi per il nuovo filone". Fase 1: scaricare in blocco tutto quello che c'è, dal primo censimento disponibile (1861) a oggi, per il Comune di Milano e, dove esiste, per sezione di censimento o per quartiere.

### Fase 1 — scarico (2026-10-30)

**Censimenti di Milano - fase 1 (scaricamento e controllo)**

Scaricato il 30 ottobre 2026. Niente grafici, niente pagine, niente git. Tutti gli script sono in `scripts\`, i dati originali in `raw\`, i file ripuliti in `pulito\`. L'elenco completo delle fonti, con dimensioni e licenze, e' in `pulito\inventario.csv`.

#### In breve

- Milano ha i dati dei censimenti **per sezione di censimento** per 1991, 2001, 2011, 2021 e anche per il censimento permanente del 31.12.2023. Prima del 1991 il dettaglio e' solo per comune (1861-1981).
- Il Comune ha anche pubblicato i **record individuali** (una riga per persona, famiglia, abitazione) dei censimenti 1991 e 2001, con il codice di sezione. Il numero di righe coincide con il totale ufficiale ISTAT (1.369.231 e 1.256.211 persone).
- I **codici delle sezioni non sono confrontabili** da un censimento all'altro (vedi sotto). ISTAT non ha una tabella di corrispondenza che io abbia trovato.
- Licenza: ISTAT dichiara CC BY 4.0 su tutto il sito (pagina "Note legali", letta il 30/10/2026). I dati del Comune sono "Creative Commons Attribution" (campo license_id = cc-by in tutti gli 80 pacchetti). Si possono ripubblicare citando la fonte.

#### Quali anni, a quale livello

| Anno | Comune | ACE (86) | Municipi/NIL | Sezione | Fonte |
|---|---|---|---|---|---|
| 1861-1981 | si | no | no | no | volume ISTAT 1994 (pdf), ds303 Comune |
| 1991 | si | no | via tabella ds1635 (zone 9/20) | si, 5.583 sezioni con dati | ISTAT CPA 1991, Comune ds1636-1639 |
| 2001 | si | no | via ds1529 (zone 9/20, NIL) | si, 5.983 | ISTAT CPA 2001, Comune ds1518-1529 |
| 2011 | si | si | si | si, 6.017 | ISTAT CPA 2011, Comune ds382-385, ds364 |
| 2021 | si | no | si (COM_ASC1 municipio, COM_ASC2 NIL dentro il file) | si, 6.055 con indicatori (7.095 poligoni) | ISTAT Dati_regionali_2021 |
| 2023 | si | no | si | si, 6.059 | ISTAT Comuni_2023 |

Totali dei residenti, controllati sommando le sezioni (campo P1 di `pulito\sezioni_<anno>.csv`): 1991 = 1.369.231; 2001 = 1.256.211; 2011 = 1.242.123 (uguale alla popolazione legale 2011); 2021 = 1.349.930; 2023 = 1.371.499.

#### Variabili disponibili

- **1991 e 2001** (`sezioni_1991.csv`, `sezioni_2001.csv`, 207 e 204 colonne): popolazione per sesso, eta', stato civile, cittadinanza, titolo di studio, condizione professionale, famiglie, abitazioni, edifici. Il significato di ogni colonna e' in `variabili_1991.csv` e `variabili_2001.csv` (foglio "Metadati" originale; righe di intestazione sporche, da ripulire in fase 2).
- **2011** (`sezioni_2011.csv`, circa 140 colonne): come sopra, piu' cittadinanza, istruzione, occupazione, famiglie, abitazioni, edifici. Tracciato in `variabili_2011_sezioni.csv`. Esistono anche ACE (`ace_2011.csv`, 86 righe) e municipi (`aree_subcomunali_2011.csv`, 9 righe).
- **2021 e 2023** (`sezioni_2021.csv`, `sezioni_2023.csv`, circa 120 e 148 colonne): popolazione, eta', cittadinanza, paese di nascita, istruzione, occupazione, famiglie, auto (2023), abitazioni. Tracciati in `variabili_2021.csv` e `variabili_2023.csv`.
- **Attivita' economiche per sezione** (imprese, unita' locali, addetti per gruppo ATECO): `sezioni_1991_attivita.csv`, `sezioni_2001_attivita.csv`, `sezioni_2011_attivita.csv`.
- **Record individuali del Comune** (in `raw\comune_ckan\ds1636...`, `ds1518...`, ecc., dentro zip): persone con sesso, eta' singola, stato civile, cittadinanza (singolo paese), titolo di studio, condizione e posizione professionale, settore, pendolarismo (2001), anno di arrivo in Italia (1991). Tracciati nei file `...descriz-col.csv` e `...decodifiche.csv`. Non li ho estratti: pesano 100-180 MB ciascuno.
- **Pendolarismo 2011** per sezione di origine e di destinazione (ds390-395), indicatori 1991-2001-2011 (ds361-366), stranieri 2011 (ds386-389): scaricati.

#### Le sezioni cambiano: i codici non sono confrontabili

- Il codice e' sempre 15146 + 7 cifre (per es. 151460000001), ma il numero progressivo viene riutilizzato con confini diversi. Prova: dei codici presenti sia nel 1991 sia nel 2001 (5.509), solo 14 hanno la stessa popolazione; tra 2011 e 2021, 141 su 5.633. Quindi "stesso codice" non vuol dire "stessa sezione".
- Numero di sezioni con dati: 5.583 (1991), 5.983 (2001), 6.017 (2011), 6.055 (2021). I poligoni sono piu' numerosi (5.831, 6.083, 6.085, 7.095): alcune sezioni hanno piu' pezzi o sono senza residenti.
- La nota ISTAT sulle basi territoriali 2021 riporta che le sezioni in Italia sono molto piu' numerose nel 2021 (402.677 nel 2011, 756.376 nel 2021). (Non ho verificato l'affermazione, letta in un riassunto, che i confini 2011 derivino da quelli 2001.) Non ho trovato una tabella ufficiale di corrispondenza sezione per sezione. Per confrontare nel tempo servira' la sovrapposizione geometrica (le geometrie di Milano sono in `pulito\geometrie\`) oppure l'aggregazione a NIL.
- Il Comune fornisce, per 1991 e 2001, una tabella che collega ogni sezione alle sue zone (ds1635, ds1529: Zona9, Zona20, e NIL per il 2001), cosi' si puo' confrontare a livello di zona.
- Il codice di sezione dei record del Comune coincide con quello ISTAT per il 97% (1991) e il 99% (2001) delle sezioni; le differenze sono piccole (in totale 1.234 persone nel 1991, 2.450 nel 2001).
- Per 2011 e 2021 i NIL esistono nei file ISTAT del 2021 (88 NIL) e nei dati del Comune; per il 2011 c'e' l'ACE e il campo COD_ASC.

#### Popolazione del comune 1861-2021 (e confini)

File: `pulito\popolazione_comune_1861_2021.csv`, con due serie:
1. `confini_dell_epoca` (Comune ds303, dati ISTAT): popolazione e superficie, 14 censimenti, dal 1861 al 2011.
2. `confini_al_20_ott_1991` (volume ISTAT 1994, Tavola 3): popolazione ricalcolata ai confini del 1991. Valori ricostruiti da ISTAT con proporzioni, non contati; per il 1971 il volume da' 1.732.000 (cifra tonda) contro 1.728.686 della serie dell'epoca.
Piu' le righe 2001, 2011, 2021, 2023 (somma delle sezioni). La serie annuale calcolata dal Comune (1880-2025, ds1494) e' in `popolazione_milano_annuale_1880_calcolata.csv`.

Cambi di confine che si vedono nei dati:
- Tra 1871 e 1881 la superficie passa da 9,7 a 72,9 km2 e la popolazione da 199.009 a 321.839: e' l'annessione dei Corpi Santi (ricavata dai dati; la data 1873 e' dalla mia memoria, da verificare).
- Tra 1921 e 1931 la superficie passa da 76,3 a 187,2 km2 e la serie annuale salta da 697.368 (1922) a 826.469 (1923): sono le annessioni del 1923. Dalla mia memoria: undici comuni (Affori, Baggio, Chiaravalle Milanese, Crescenzago, Gorla Primo, Greco Milanese, Lambrate, Musocco, Niguarda, Trenno, Vigentino). **Elenco e decreto da verificare con una fonte in fase 2**, non li ho trovati in nessun file scaricato.
- Tra 1971 e 1981 la superficie scende da 181,7 a 171,7 km2 e poi risale a 181,6 nel 1991: dato strano nel file ds303, da controllare (puo' essere un errore di misura o un cambiamento di metodo).
- Mancano il 1891 (censimento non fatto) e il 1941 (guerra); il 1936 e' nel volume ISTAT ma non in ds303.

#### Trappole dei dati

1. Il volume ISTAT 1861-1991 e' un PDF scansionato con OCR: ho letto a mano solo la riga di Milano e l'ho controllata sull'immagine. Per altri comuni servirebbe lavoro in piu'.
2. I file ISTAT 2011 sono in codifica Windows-1252 (apostrofo = byte 0x92); letti cosi' nei file ripuliti.
3. I file dbf 2001 e 2011 scrivono i numeri in notazione scientifica ("3.00000000000e+000"); ho convertito PRO_COM con float.
4. Nel file ISTAT 2021 "base" (`sezioni_2021_base.csv`) ci sono 7.095 sezioni, di cui 5.937 con residenti; nel file con gli indicatori ce ne sono 6.055. Non ho verificato quali mancano.
5. I nomi delle variabili (P1, P2, ...) hanno lo stesso prefisso in tutti gli anni, ma solo P1 (popolazione totale) ho verificato che e' uguale; per il resto serve una tabella di raccordo nomi 1991-2001-2011-2021 (da fare in fase 2).
6. Nei file 2023 ci sono sezioni "fittizie" (codici 888888x = senza fissa dimora iscritti in anagrafe; 999999x = zone contese): vedi nota ISTAT del 9 giugno 2026. In Milano compaiono con codice 15146888888x.
7. Il censimento 2021 e 2023 non e' "porta a porta" ma permanente (registri + campioni): i numeri per sezione sono stime assegnate con il collegamento anagrafe-luoghi, non conteggi. Il confronto con 1991-2011 va fatto con cautela (nota ISTAT sul passaggio al censimento permanente).
8. Il censimento del 1991, per le attivita' economiche, ha solo i record "significativi" (con almeno un contatore diverso da zero).
9. Le geometrie di Milano 1991 e 2001 le ho estratte con un lettore di shapefile scritto in Python (`scripts\shp_milano.py`), senza programmi GIS; sistema di coordinate EPSG:32632 (UTM 32N). Non le ho confrontate con altre fonti; il numero di poligoni per anno e' sopra.

#### Cosa non c'e' o non ho potuto prendere

- **Volumi digitalizzati dei censimenti 1861-2011 (ebiblio.istat.it)**: il sito oggi risponde 403 e rimanda a avvisi.istat.it. Per il solo volume 1861-1991 ho usato la copia salvata da Internet Archive (6 ottobre 2026). Gli altri volumi (per es. popolazione residente e presente 1861-1981, volumi provinciali 1961/1971/1981) non sono stati scaricati. Non ho tabelle per comune di famiglie, abitazioni o professioni prima del 1991 se non gli aggregati di Milano dei dataset ds300-302.
- **Serie 1951-2011 per comune ai confini 2011 (8milaCensus)**: il sito e' fermo; Internet Archive era momentaneamente fuori servizio quando ho provato. Non fondamentale per Milano.
- **Dati annuali del censimento permanente 2018-2024 per comune**: sono su IstatData (esploradati.istat.it), che si interroga con un'API che non ha risposto (nessuna risposta in tre tentativi, fino a 120 s). Un terzo tentativo con un'identita' di browser finta e' stato bloccato dal sistema e non l'ho fatto. Per Milano abbiamo comunque il 2021 e il 2023 per sezione. **Da decidere con Davide**: scaricare a mano dal browser, oppure cercare un altro percorso.
- **Tabella di corrispondenza sezioni tra censimenti**: non trovata (cercata sul sito ISTAT e nelle note).
- **Censimenti per ACE/sezione prima del 1991** (1951, 1961, 1971, 1981): nessun dato digitale trovato (la ricerca "censimento 1951/1971" sul portale del Comune da' 0 risultati).
- Il file regionale 2023 (`Dati_regionali_2023.zip`, 261 MB) e' scaricato ma non aperto: Milano e' gia' nel file dei capoluoghi.
- Le sezioni 2021 in `Sezioni_21-kmz.zip`, `Limiti`, `Localita` nazionali non sono scaricate (non servono).

#### Cosa c'e' in raw (circa 1,9 GB)

Vedi `pulito\inventario.csv` per una riga per fonte con URL, dimensione e righe di Milano. In sintesi: `istat_sezioni_<anno>` (shapefile regionali Lombardia), `istat_variabili_cpa` (zip nazionali 1991/2001/2011, 182 MB), `istat_variabili_cis` (attivita'), `istat_variabili_2021` e `2023` (xlsx), `istat_aree_subcomunali`, `istat_volumi_storici` (2 pdf), `istat_documentazione`, `istat_pagine` (pagine HTML salvate), `comune_ckan` (80 pacchetti, 353 file; elenco in `pacchetti_censimento.json`), `estratti` (R03 e Milano estratti dagli zip nazionali: dati originali, non modificati).

#### Comandi per rifare tutto

```
python -I scripts\dl_istat.py <cartella censimenti>
python -I scripts\ckan_list.py <cartella censimenti>     (poi filtrare: pacchetti_censimento.json)
python -I scripts\dl_ckan.py <cartella censimenti>
python -I scripts\extract.py <cartella censimenti>
python -I scripts\build_sezioni.py <cartella censimenti>
python -I scripts\build_2023.py <cartella censimenti>
python -I scripts\shp_milano.py <cartella censimenti>
python -I scripts\build_popolazione.py <cartella censimenti>
python -I scripts\inventario.py <cartella censimenti>
```
(Il filtro dei pacchetti con "censim" e' stato fatto a mano in una riga e non e' salvato come script; il risultato e' in `raw\comune_ckan\pacchetti_censimento.json`.)

- 2026-10-30 — Storie scelte da Davide: com'è cambiata Milano 1991-2023 quartiere per quartiere; Milano dal 1861; dove invecchia o ringiovanisce; chi è arrivato. La serie annuale 2018-2024 si cerca per vie aperte, senza chiedere scarichi a Davide.

### Fase 2 — confronti e sorpresa (2026-10-30)

- **Sezioni portate sugli 88 NIL** con la sovrapposizione geometrica: popolazione collocata dal 99,3% al 100% secondo l'anno.
  - Le sezioni dei "senza dimora" sono tenute fuori.
  - La sezione fittizia del 2023 (10.038 persone, codificata nel Duomo) è esclusa: altrimenti il Duomo segnerebbe +37,5% invece di -15%.
  - Gli indicatori coincidono con quelli del Comune entro 0,1 punti.
- **Numeri principali** (`censimenti/out/risultati.md`):
  - Rogoredo-Santa Giulia passa da 4.208 a 11.443 abitanti (+172%); Barona -22%.
  - Trenno: età media da 36,6 a 50,6 anni.
  - Stranieri: dall'1,9% al 19,6% (Comasina dallo 0,5% al 38%).
  - Laureati: dal 9,3% al 31,7%.
- **Annessione 1923**: R.D. 2/9/1923 n. 1912 (Normattiva), 11 comuni.
- **Serie 2018-2025**: da demo.istat.it. Circa -50,6 mila del calo 2019-2021 sono una correzione statistica, non persone partite.
- **Sorpresa**: nel 2023 Milano ha gli stessi residenti del 1991 (1.371.499 contro 1.369.231), ma 240.561 cittadini italiani in meno e 242.829 stranieri in più. E abita in 159.387 famiglie in più; le famiglie di una persona passano dal 32,0% al 55,6%. Attenzione: chi ha preso la cittadinanza italiana conta tra gli italiani.

### Fase 3 — pagina (2026-10-30)

- Pagina `docs/censimenti/` pubblicata, nel menu del sito. Contiene:
  - la sorpresa in cima;
  - la mappa degli 88 NIL dal 1991 al 2023, con gli indicatori da scegliere; i 22 NIL non robusti sono tratteggiati in grigio;
  - le sezioni "più giovani o più vecchi" e "chi è arrivato";
  - Milano dal 1861, con le annessioni.

### Fase 3 — PFAS (2026-10-30)

- **Sezione PFAS** nella pagina dell'acqua (`#pfas`, `acqua-del-sindaco/PFAS.md`). Solo fatti con le fonti, dati di sintesi in `data/pfas.json`; le tabelle di MM non sono ricopiate.
  - **MM 2025**: 1.260 analisi, massimo 0,087 µg/L, tutte sotto il limite di 0,10.
  - **ATS** (area metropolitana): nel 2025 3 campioni su 160 sopra 0,10.
  - **Greenpeace**, autunno 2024: massimo 90,1 ng/L.
  - **Falda ARPA**: PFOS 42 ng/L nel 2024 contro una soglia ambientale di 30 (acqua grezza, non del rubinetto).
- **Correzione del coordinatore**, dopo il controllo dei testi in Gazzetta Ufficiale: il limite "PFAS totale" di 0,50 µg/L è stato tolto dal D.Lgs. 102/2025, e l'elenco del 2023 conta 24 sostanze, non 20. Il rinvio per 4 PFAS riportato dalla stampa non è verificato ed è segnato come tale in pagina.

## 20. Appalti pubblici (Focus Milano)

- 2026-11-01 — La chat del progetto `appalti-anac` (analisi open data ANAC 2019-2025) gira il "Focus Milano" su richiesta di Davide. Pagina `docs/appalti/`, programma `appalti/scripts/pagina.py` che legge in sola lettura `appalti-anac/risultati/60_*.csv` e ricontrolla i numeri del testo. Dettagli in `appalti/NOTE.md`.
- **Fonte**: open data ANAC (dati.anticorruzione.it), CC BY-SA 4.0; i file derivati in `docs/appalti/data/` sono CC BY-SA 4.0. "Milano" = enti con sede nel Comune: ANAC registra la sede dell'ente, non il luogo del lavoro. ARIA (centrale acquisti regionale) è il 61% del valore e compra per tutta la Lombardia.
- **Regole**: un'anomalia non è una prova, sempre con la spiegazione innocua accanto; nomi solo di ARIA e Comune di Milano (e gruppi di enti), nessuna impresa e nessuna persona. Il paper nazionale non è linkato: Davide ha detto di pubblicare senza link, da aggiungere quando esce.
- Numeri: soglia dell'affidamento diretto 21,8% contro 20,0% atteso (nella norma); un solo offerente a Milano città 54,5% contro 43,0% atteso, senza ARIA 38,2% contro 35,4%; lavori senza fine registrata 39,7% contro 39,9% atteso a parità di dimensione; PNRR 40,8% dei lavori 2023-2025, quasi tutto un solo operatore della fibra (senza, 7,6%).

## 21. I servizi sotto casa fanno il prezzo? (incrocio filoni 9 e 12)

- 2026-11-01 — Fase 1 e pagina (`case-servizi-reddito/`, `docs/case-servizi-reddito/`). Dettagli e numeri con la loro fonte in `case-servizi-reddito/NOTE.md`.
- Metodo: 57.405 civici assegnati alle zone OMI 2026/1; 41 zone (tolte R2 agricola e D39 Cascina Merlata). Prezzo = centro di min-max, abitazioni civili, stato prevalente. **Le quotazioni OMI sono stime, non prezzi di vendita.**
- Risultato: prezzo e servizi su 20 vanno insieme (Spearman 0,87), ma a parità di distanza dal Duomo e reddito del CAP resta +3,0% per servizio (IC 95% da −0,1% a +7,5%); circa +120 €/m², un tetto massimo e non un prezzo. Correlazione non vuol dire causa.
- Sorpresa: Quarto Oggiaro ha più servizi essenziali (9,28 su 10) di CityLife, Porta Nuova e Sant'Ambrogio ed è la zona più economica (2.350 €/m²). Si pagano il metrò e i servizi extra, non quelli essenziali.
- Trappole: anelli multipli dei poligoni GEOPOI (regola pari-dispari); zone OMI che si sovrappongono (58.681 m²); D39 con punteggio falsato da pochi civici; zone "OTTIMO" (nuove costruzioni) non confrontabili; reddito solo per CAP.

## 22. Alberi della città

- 2026-11-01 — Fase 1 e pagina (`alberi/`, `docs/alberi/`). Dettagli in `alberi/NOTE.md`.
- Fonte: censimento degli alberi del Comune, ds2484 (CC BY), edizioni 31/3/2023 (dalla Wayback Machine: non più sul portale), 2024, 2025; scaricato il 1/11/2026. Solo alberi gestiti dal Comune, non giardini privati. Famiglie e nomi comuni aggiunti a mano (da far vedere a un botanico). Forestami: solo totali, il sito è "tutti i diritti riservati". Copernicus Street Tree Layer saltato: serve un login.
- Numeri 2025: 251.165 alberi, 178,5 ogni 1.000 abitanti; regola 10-20-30 rispettata in città (specie 6,6%, genere 11,0%, famiglia 13,4%), non in 56 NIL su 88. Da 763 (Musocco, cimiteri) a 47 (Bovisa) per 1.000 abitanti.
- Sorpresa: 2023→2025 −3.910 alberi (−1,5%); dei 21.815 spariti il 29% ha una scheda del 2019 o dopo (contro il 14,7% di tutti gli alberi): spariscono soprattutto alberi giovani. Il dato non dice perché.
- Trappole: misure segnaposto (24% con 8 cm, 5 m, 2 m) e mai rimisurate; il 46% delle date è il 21 ottobre; il perimetro cambia tra edizioni; **ds205 (abitanti per NIL) ha le superfici scambiate fra Porta Vigentina, Gorla e Villapizzone**: da controllare nel filone 9, che cita ds205 per le superfici.

## 23. Affitti brevi

- 2026-11-01 — Fase 1 e pagina (`affitti-brevi/`, `docs/affitti-brevi/`). Dettagli in `affitti-brevi/NOTE.md`.
- Fonti: Inside Airbnb Milano, 4 snapshot (26/12/2025-19/9/2026), CC BY 4.0 ma "Do not republish the data": nel repo e nella pagina solo programmi e tabelle aggregate (per NIL, zona OMI, anno, fascia). PoliS-Lombardia/ISTAT (strutture e flussi, 2019-2025), Comune (ds2955, imposta di soggiorno). Registri CIN e CIR non aperti. Davide ha scelto di non chiedere a Inside Airbnb lo storico d'archivio.
- Numeri (settembre 2026): 25.338 annunci, 88% case intere; 3,06 ogni 100 abitazioni (Duomo 12,3); 1,2% dei proprietari (20 o più annunci) ha il 29,9% degli annunci; servono 5,8 notti al mese per eguagliare un affitto OMI di 60 m² (stima).
- Sorpresa: 2019-2025 le notti dei turisti in albergo calano del 6,4%, quelle fuori dagli alberghi ×2,9; la quota fuori dagli alberghi passa dal 22,3% al 46,9%.
- Trappole: snapshot di marzo incompleto; prezzi in euro anche se il campo dice "$"; le recensioni vecchie spariscono (−11,9% in 9 mesi per il 2024); tre serie ufficiali con tre numeri diversi; ds2955 cambia definizione dei posti letto nel 2019.

## 24. Nomi dei bambini (in pausa)

- 2026-11-01 — Fase 1 in `nomi-bambini/`. Il Comune di Milano non pubblica i nomi dei nati (cercati 2.611 dataset): ci sono solo classifiche parziali date alla stampa. ISTAT "Conta nomi" non ha un file scaricabile. Bergamo (dati.lombardia.it, CC0) ha tutti i nomi dal 1987, Rozzano 2007-2017. Davide ha deciso di lasciar stare il filone.

## 25. Cani di Milano

- 2026-11-01 — Fase 1 in `cani/`. Aperte solo le 423 aree cani (ds52, CC BY). Quanti cani, di che razza e dove: nessun dato aperto (anagrafe canina ATS non pubblicata); solo due totali dalla stampa (104.067 nel 2018, 118.292 "animali registrati" nel 2020). Trappola: `data_ini` di ds52 è la data della scheda, non dell'apertura.
- 2026-11-01 — Pagina `docs/cani/` (programma `cani/scripts/pagina.py`), voluta da Davide: mappa delle 423 aree, aree per 100.000 abitanti per NIL (da 4,6 De Angeli-Monte Rosa a 79,2 Lorenteggio; i sei più poveri sono centrali o vicini al centro), crescita per anno di scheda con l'avvertenza, riquadro "quello che non sappiamo" con i totali di stampa dichiarati come tali.

## 26. Morti giorno per giorno

- 2026-11-01 — Fase 1 e pagina (`morti/`, `docs/morti/`), volute da Davide. Dettagli in `morti/NOTE.md`.
- Fonte: ISTAT "Decessi e cause di morte: dati giornalieri comunali", release 25/8/2026 (1/1/2011-30/6/2026), CC BY 4.0, scaricata il 1/11/2026; nella pagina solo tabelle aggregate.
- Scelta del coordinatore: il "normale" è la media dello stesso giorno nei 5 anni precedenti senza 2020-2021, lisciata a 15 giorni (B); soglie di caldo (≥3 giorni con massima ≥33 °C a Brera) e di freddo sono nostre e dichiarate.
- Numeri: 2020 18.487 morti (+28,7%); 3/4/2020 137 morti contro 38,9 normali; primavera 2020 Milano +83% contro Lombardia senza Milano +117%; luglio 2022 +260. 2025 13.639, il minimo dal 2011. Sorpresa: estati con gli stessi giorni oltre 33 °C (2015, 2022, 2024) danno +10%, +15%, −4%.
- Trappole: residenza, non luogo del decesso; righe a zero assenti; dati provvisori (giugno 2025 sottocontato del 3,5% nella release di agosto 2025); il normale non segue l'invecchiamento; Brera 2008-2016 +0,65 °C.

## 27. Matrimoni e separazioni

- 2026-11-01 — Fase 1 e pagina (`matrimoni/`, `docs/matrimoni/`), volute da Davide. Dettagli in `matrimoni/NOTE.md`.
- Fonti: Comune di Milano (ds1496 rito 1948-2024, ds138/ds1947 cittadinanza, ds132/ds1949, ds1950/ds1952 età, ds398 unioni civili; CC BY), ISTAT demo.istat.it (CC BY 4.0) per Italia, provincia, età, separazioni e divorzi 2007-2024 per provincia del tribunale.
- Numeri: 12.398 matrimoni nel 1963, 2.492 nel 2024; civili oltre i religiosi nel 2002 a Milano, nel 2018 in Italia; civili 81% contro 61%. Sorpresa: i civili non sono mai cresciuti (3.308 nel 1972, 2.018 nel 2024); sono spariti i religiosi (10.525 nel 1961, 474 nel 2024); almeno il 61% dei matrimoni in chiesa dei milanesi si celebra fuori Milano.
- Trappole: **refuso in ds1496** (civili 2024 = 2.218, le altre fonti 2.018: usato 2.018); **ds132/ds1949 descritti come "celebrati a Milano" ma sono nozze di residenti** (2019 e 2024 incompleti); ISTAT e Comune non coincidono nel 2010; Monza e Brianza dentro Milano nelle tavole ISTAT fino al 2009; divorzio breve 2014-2015 spezza la serie. Da segnalare al Comune.

## 28. Biblioteche

- 2026-11-01 — Fase 1 e pagina (`biblioteche/`, `docs/biblioteche/`), volute da Davide. Dettagli in `biblioteche/NOTE.md`.
- Fonti: Comune di Milano (CC BY): ds2986 prestiti mensili per punto di prestito ed età, gen 2013-mag 2026; 138 file di dettaglio (un prestito per riga, 11,3 milioni, gen 2013-giu 2024, la serie si ferma lì); statistiche annuali per biblioteca; ds3012/ds1306 posizioni. ICCU (CC0) solo anagrafe. Prestiti digitali (MLOL) non aperti. Nella pagina solo dati aggregati.
- Numeri: prestiti 1.301.765 (2013), 428.989 (2020), 986.954 (2025). Sorpresa: i libri non sono calati (861.254 nel 2013, 783.700 nel 2023; primo semestre 2024 +14,5% sul 2019), sono spariti DVD e CD (−75%, l'85% del calo). Sopra i 65 anni dal 19,2% al 26,6% dei prestiti.
- Trappole: chiusure per lavori (Dergano 2018-2019 e altre) falsano i confronti per biblioteca; "interbibliotecario" registrato solo dal 2017; periodici contati solo dal 2018; nessun codice lettore (non si contano i lettori); le classifiche dei titoli dipendono anche dalle copie comprate; ds286 scrive il 2015 con il punto delle migliaia.

## 29. Redditi dei milanesi dal 2000

- 2026-11-01 — Fase 1 e pagina (`redditi/`, `docs/redditi/`), volute da Davide. Dettagli in `redditi/NOTE.md`.
- Fonti: MEF Dipartimento Finanze, dichiarazioni IRPEF per comune 2000-2024 e per CAP (2011, 2015, 2019-2024), per regione e classe 2016-2024: CC BY 3.0 dai metadati RDF (la pagina web MEF lascia vuoto il campo); ISTAT popolazione (CC BY 4.0); FOI da `prezzi-case`. Niente poligoni dei CAP su disco: i CAP sono un grafico a barre.
- Numeri (euro 2025 per contribuente): Milano 35.714 (2000), 40.595 (2006), 40.889 (2024); Italia 23.199 → 25.482. Dal 2006 Milano +0,7%, Roma −3,7%, Napoli −8,0%. Gini da classi 0,50 → 0,54 (sottostima, solo per confronti). Pensione per pensionato +30% reale dal 2002, reddito per dipendente fermo.
- Trappole: contribuenti ≠ residenti (77 ogni 100); soglie delle classi fisse in euro nominali (rifatte con soglie reali); cedolare secca 2011, IMU 2012, forfettario 2019 cambiano cosa c'è nel reddito; definizione "dipendente" cambia nel 2008; CAP 20121 e 20122 riassegnati; **dal 2023 il MEF oscura la classe oltre 120.000 € in molti comuni (si perde il 2,4% del reddito italiano sommando i comuni)**: usati i file regionali; anomalia nazionale 2017 nella classe ≤0.

## 30. Scuole

- 2026-11-01 — Fase 1 e pagina (`scuole/`, `docs/scuole/`), volute da Davide. Dettagli in `scuole/NOTE.md`.
- Fonti: Ministero dell'Istruzione (dati.istruzione.it, IODL 2.0: testo letto, condizioni dell'art. 2 riportate in pagina), 2015/16-2024/25; Comune di Milano (CC BY) ds224-226 scuola per scuola 2009/10-2024/25 con private non paritarie, serie per municipio, residenti per età.
- Scelte: quota di cittadinanza non italiana dal Comune (copre le private e i NIL), Ministero per le superiori e nel confronto; **Davide ha scelto di mostrare i nomi delle scuole** nel confronto scuola-quartiere, con testo neutro e l'avviso "cittadinanza non italiana ≠ nato all'estero" (almeno il 56% è nato in Italia).
- Numeri: infanzia −19,6% dal picco, primaria −9,6%; i nati sono −26% dal 2012 (le scuole si svuotano soprattutto per questo); primaria statale −11,1%, paritaria −1,6% (2015-2024); il 54% dei bambini di primaria va a scuola fuori dal proprio NIL. Sorpresa: indice di dissimilarità 0,415 tra scuole contro 0,29 tra quartieri, uguale dal 2012.
- Trappole: Comune e Ministero divergono per le statali dal 2020 (primaria 26,1% contro 30,4%), causa non trovata; il Ministero non ha le private non paritarie; salto dell'infanzia nel 2020/21; fusioni di scuole; dati fermi al 2024/25.

## 31. Pioggia e caldo (due pagine)

- 2026-11-01 — Fase 1 in `pioggia-e-caldo/`, pagine `docs/pioggia/` e `docs/caldo/` (Davide ha voluto due pagine separate). Dettagli in `pioggia-e-caldo/NOTE.md`.
- Fonti: ARPA Lombardia (dati.lombardia.it, CC0): 95 sensori entro 36 km dal Duomo, 58,9 milioni di righe; non esistono zip annuali, scaricato per blocchi con filtro sui sensori (il portale risponde 429 alle raffiche). ECA&D pioggia Milano 1858-2008 (solo ricerca non commerciale: in pagina solo aggregati annuali e pochi giorni citati). NOAA GSOD Linate per controllo.
- Pioggia: metà della pioggia dell'anno cade nell'1% delle ore (circa 88); nessuna tendenza distinguibile da zero 2003-2025; totale piatto 1858-2008 (media 986 mm). Sorpresa: la pioggia è molto locale (26/9/2007 Parco Nord 131 mm, Brera ECA&D 15) e un "record" di 212 mm (Juvara, 21/10/1999) sparisce al controllo coi vicini. Le date delle esondazioni del Seveso non sono nei dati: non collegate.
- Caldo (2017-2025): di giorno città e campagna pari (−0,1/−0,4 °C), di notte +2 °C (fino a +3 al centro); notti tropicali per estate Juvara 68, Lambrate 38; estate 2026 da record (79-80 notti su 92 al centro). Alberi entro 500 m: confronto su 6 punti, non prova.
- Trappole: buco 2011-2020 in 16 pluviometri su 47 (tra cui Juvara); pluviometri che "inventano" (regola: giorno ≥40 mm non confermato dai vicini → tolto, 100 giorni); Brera pioggia solo da luglio 2016; salti dei termometri (Parco Nord, Lambrate, Zavattari 2019, Feltre); notti tropicali prima del 1996 sospette; campagna scelta da noi (±0,5 °C); ora = fine osservazione in ora solare.

## 32. Quanto costa vivere a Milano

- 2026-11-01 — Fase 1 e pagina (`costo-vita/`, `docs/costo-vita/`), volute da Davide. Il primo agente è stato fermato perché ripeteva il rapporto; la pagina l'ha fatta un agente nuovo. Dettagli in `costo-vita/NOTE.md`.
- Fonti: indici NIC di Milano (ISTAT, via Comune CC BY e ISTAT SDMX CC BY 4.0) 2005-set 2026; MIMIT Osservatorio prezzi (prezzi in euro gen 2021-set 2026: licenza dei dati non dichiarata, in pagina solo le medie aggregate con citazione); MIMIT carburanti (IODL 2.0); ATM e stampa solo per le tariffe; affitti OMI (stime).
- Numeri: Milano +58,0% dal 2000 contro Italia +63,3%; luce +160% dal 2005; biglietto ATM 1,00 → 2,20 € (1,51 se fosse salito come i prezzi; abbonamento fermo a 39 € dal 2019); espresso 1,02 → 1,26 €; benzina 2,108 €/l a settembre 2026, sopra il picco 2022. Sorpresa: un mese d'affitto di 60 m² (stima OMI) pesa il 31,9% del reddito mensile mediano nel 2006, il 27,8% nel 2021, il 34,5% nel 2024.
- Biglietto: 1,50 € dal 2011 confermato da tre fonti; 1,00 € dal gennaio 2002 un solo riscontro (Il Giorno), scritto così in pagina.
- Limiti dei dati: il Ministero dice che i prezzi in euro non vanno confrontati tra mesi (marche e confezioni cambiano); il bar esce dall'indice nel 2016; aprile 2024 manca nei file del Comune; mediana dei redditi interpolata dalle classi.

- 2026-11-01 — **Davide: nelle pagine non si scrive più "trappole" ("sembriamo amatoriali")**, ma "limiti dei dati". Sostituito in 17 pagine, nei due `problemi.md` e nei modelli di beni culturali e derby. Nel JOURNAL e nelle NOTE la parola resta.

## 33. Il metrò

- 2026-11-01 — Fase 1 e pagina (`metro/`, `docs/metro/`), volute da Davide. Dettagli in `metro/NOTE.md`.
- **Ingressi per stazione e per giorno: non esistono in dati aperti** (cercati Comune, ATM, AMAT, Regione, ISTAT). Nessun accesso civico (Davide non deve fare lavoro operativo).
- Fonti: Comune (CC BY) per km di rete e veicoli; AMAT Report della Mobilità 2024 ("tutti i diritti riservati": citati solo i numeri, nessun grafico copiato) per i passeggeri per linea 2016-2024; Carte della Mobilità e bilanci ATM (© ATM, solo numeri); Wikipedia (CC BY-SA) per il 2025 per linea, segnato come non verificato sul Report AMAT 2025; Regione Lombardia/Trenord (CC0) per le stazioni ferroviarie; GTFS (CC BY).
- Numeri: rete 96,8 → 111,3 km (+15%), passeggeri 384,9 → 352,4 milioni (−8,4%), per km −20% (2019 → 2025); 2020 −56,6%; nel 2025 M4 +21,1 milioni, M1+M2+M3 −9,7 (confronto, non prova). Stazioni del treno a novembre 2025 all'81% del 2019; la teoria "uffici e università" non regge (correlazione −0,10).
- Limiti dei dati: passeggeri = ingressi ai tornelli; l'anno della Carta ATM è quello dei dati dell'anno prima; lo stesso anno ha totali diversi secondo la definizione; 134 stazioni-linea ma 125 stazioni; GTFS solo l'orario di oggi.

## 34. Cosa si mangia a Milano

- 2026-11-01 — Fase 1 e pagina (`ristoranti/`, `docs/ristoranti/`). Condizione di Davide: "solo se ben aggiornato". Verdetto: aggiornato con riserve, scritto in una barra sempre visibile in cima alla pagina. Dettagli in `ristoranti/NOTE.md`.
- Fonti: registro dei pubblici esercizi del Comune (ds58 in piano, ds59 fuori piano, ds250 artigianato; CC BY), ricaricato ad agosto 2026 ma senza data di riferimento nei file; OpenStreetMap (ODbL, file derivati share-alike): 70% dei locali modificati negli ultimi 3 anni, conta il 72% del registro (meno in periferia), 62% delle modifiche 2025-26 di 5 utenti. Nessun Google, TripAdvisor o TheFork. Insegne del registro non pubblicate (possibili nomi di persona).
- Numeri: 6,5 pratiche ogni 1.000 residenti (Duomo 41,7, Gallaratese 1,0); cucine: pizza 30,6%, italiana 28,0%, giapponese 11,1%; cinesi a Sarpi (indice 4,6), indiani a Porta Venezia, latinoamericani a NoLo. Sorpresa: NoLo ha tante cucine straniere quante Sarpi (66,7% contro 65,2%) ma molto più varie. La cucina milanese non si può contare (24 locali in tutto).
- Limiti dei dati: il registro conta pratiche, non locali aperti; nessuna cucina nel registro; tag cucina solo nel 69% dei locali OSM; pratiche 2019-2026 soprattutto cambi di gestione; ds2954 cambia definizione tra 2023 e 2024.

## 35. Turisti per nazionalità

- 2026-11-01 — Fase 1 e pagina (`turisti/`, `docs/turisti/`), volute da Davide. Dettagli in `turisti/NOTE.md`.
- Fonti: Comune di Milano (CC BY, dati ISTAT/PoliS per il comune): annuale per paese 2005-2025 (ds211/ds213) e 2000-2004 dalla serie vecchia (ds210/ds212), mensile 2015-2025, albergo/extra-albergo per paese 2008-2025; Banca d'Italia, indagine sul turismo internazionale (microdati 1997-2025, solo il totale di spesa del comune, con avvertenze). ISTAT esploradati non ha Milano per paese. Scelte: solo il comune, niente provincia; voce "Altri Paesi del Medio Oriente" (mai "Golfo").
- Numeri: notti 5,04 milioni (2000), 12,95 (2019), 3,52 (2020), 17,75 (2025); stranieri 78% nel 2025; USA primi dal 2019 (×1,83), Cina al 94% del 2019; spesa dei turisti stranieri 3.858 → 5.532 milioni (2019-2025). Sorpresa: cala il turista italiano (−12,8% di notti, −34,2% negli alberghi).
- Limiti dei dati: due serie con numeri diversi per lo stesso anno; punti delle migliaia in ds212 e ds219; refusi nei nomi dei paesi; salti dell'extra-albergo nel 2013, 2018 e 2025 (dal 2025 l'ISTAT conta anche le locazioni brevi non imprenditoriali); residenza, non nazionalità; Olimpiadi 2026 non ancora nei dati.

## 36. Pietre d'inciampo

- 2026-11-01 — Fase 1 e pagina (`pietre-inciampo/`, `docs/pietre-inciampo/`), volute da Davide; Davide ha scelto di mostrare il nome sulla mappa con il link alla scheda del Comitato. Dettagli in `pietre-inciampo/NOTE.md`.
- Fonti: Comitato Pietre d'Inciampo Milano (pietredinciampomilano.it, "libero accesso e diritto di riproduzione": pubblicati solo i fatti, niente biografie né foto), Wikipedia (CC BY-SA) per le date di posa, OSM (ODbL) e CDEC solo per controllo. Il vecchio sito nomidellashoah.it ora mostra un sito di casinò: non usarlo.
- Numeri: 265 pietre (262 persone e 3 agenti della Questura); 134 politici, 123 razziali, 5 internati militari; tutti morti; Auschwitz 104, Mauthausen 94. Sorpresa: il 43% degli arresti in due mesi (dicembre 1943 e marzo 1944).
- Anni di posa controllati: Milla e Neppi 2019 (Wikipedia sbaglia), Pogliaghi 2025 (AGI), Bortolotti 2025 annunciato, De Benedetti 2023 da verificare; Cibeno 2024 (Fondazione Fossoli, ANED) mentre le schede del Comitato scrivono 2026.

## 37. I luoghi di Milano più cercati

- 2026-11-01 — Fase 1 e pagina (`luoghi-cercati/`, `docs/luoghi-cercati/`), volute da Davide. Dettagli in `luoghi-cercati/NOTE.md`.
- Fonti: Wikidata (CC0) per 1.802 elementi con coordinate a Milano; Wikimedia Pageviews API (dataset Analytics CC0), mensile lug 2015-ott 2026, 201 lingue, 4 richieste al secondo (a 10 risponde 429).
- Scelte del coordinatore: istituzioni (università, ospedali), opere (Ultima Cena), marchi e la voce "Milano" fuori classifica in un riquadro a parte; Santa Maria delle Grazie unita alla voce Unesco; ogni evento annotato verificato su Wikipedia, gli altri picchi "non spiegati".
- Numeri: San Siro 16,7 milioni di letture contro Duomo 15,8 (84% dall'estero); Bosco Verticale settimo; l'Ultima Cena 33,2 milioni (fuori classifica). Le letture in italiano calano come tutta Wikipedia in italiano (per milione stabili), in inglese crescono.
- Limiti dei dati: letture non visite, lingua non nazionalità, redirect non contati (Torre UniCredit, Unipol Dome, Monumentale sottostimati), NIL deciso dalla coordinata.

- 2026-11-01 sera — **Davide autorizza il lavoro notturno**: quando una fase 1 è pronta e i dati reggono, si fa la pagina e si pubblica, con i limiti scritti; riepilogo il mattino dopo.

## 38. Quali scuole si svuoteranno

- 2026-11-01 notte — Analisi e pagina (`scuole-domani/`, `docs/scuole-domani/`), pubblicata con l'autorizzazione notturna di Davide. Dettagli in `scuole-domani/NOTE.md`.
- Metodo: coorti dei residenti per età singola e NIL (ds27) che invecchiano; iscritti 2024 × variazione dei bambini dell'area (metà città, metà NIL e confinanti, scelto col test sul passato); tre scenari di nascite. Prova sul passato: errore di città 0-2% a 5 anni; per singola scuola 12-17%, quindi in pagina solo infanzia e primaria scuola per scuola, la secondaria di I grado solo per città e NIL.
- Numeri (2034 su 2024, scenario centrale): infanzia −8,8%, primaria −19,2%, secondaria di I grado −20,8% (già scritto: quei bambini sono nati). "A rischio di scendere sotto il 70% del 2015": 74 infanzie su 284, 92 primarie su 210. Sorpresa: il quartiere dove vivono i bambini dice poco delle sue scuole (correlazione 0,23-0,42).
- Limiti dei dati: niente matrice residenza→scuola; iscritti fermi al 2024/25; fusioni e cambi di codice; migrazione e case nuove non nel modello. È uno scenario, non una previsione; nessuna "chiusura" annunciata.

## 39. I quartieri che cambiano

- 2026-11-01 notte — Analisi e pagina (`quartieri-che-cambiano/`, `docs/quartieri-che-cambiano/`), pubblicata con l'autorizzazione notturna di Davide. Dettagli in `quartieri-che-cambiano/NOTE.md`.
- Indice di cambiamento per 73 NIL (almeno 2.000 residenti): sette indicatori a pesi uguali (reddito per CAP 2011→2024, prezzo e affitto OMI 2014/2→2026/1 in euro reali, Airbnb ogni 100 abitazioni, saldo di bar e ristoranti 2019→2026, quota 25-34 anni 2014→2025, laureati 2011→2023), collegati ai NIL tramite i civici. Botteghe storiche e costruzioni non ancora incluse ("in arrivo").
- Risultati: in testa Sarpi, Isola, Ghisolfa, Lambrate-Ortica, Farini; i 4 NIL del Municipio 1 tra il 59° e il 69° posto. Sorpresa: il cambiamento non è dove abitano i ricchi; Lambrate-Ortica 4° con affitti +114%.
- Robustezza: Spearman 0,92-1,00 su 20 varianti; gli estremi tengono, il centro della classifica no (in pagina il posto ha sempre il suo intervallo). Gli indicatori concordano poco (alfa 0,31): l'indice mescola tre storie.
- Limiti dei dati: OMI sono stime; reddito su 38 CAP e OMI su ~42 zone (NIL vicini condividono valori); CAP 20121/20122 esclusi; Airbnb una sola fotografia; censimenti 2011 e 2023 di tipo diverso; l'indice non misura espulsioni né cause. "Gentrificazione" solo definita, mai come etichetta.

## 40. Pollini: la pianura attorno a Milano

- 2026-11-01 notte — Fase 1 e pagina (`pollini/`, `docs/pollini/`), pubblicata con l'autorizzazione notturna di Davide. Dettagli in `pollini/NOTE.md`.
- **Per Milano città non esiste una serie aperta**: il monitoraggio lo fa ATS Città Metropolitana, che pubblica solo il bollettino a classi e il calendario; la Lombardia non ha stazioni POLLnet. Usate le 6 stazioni POLLnet più vicine (ISPRA/SNPA, CC BY 4.0; Novara a 45 km). Dal calendario ATS 2016-2025 (PDF, licenza non dichiarata) solo le classi per decade, ricavate dai colori; PDF non ripubblicato. Nessuna richiesta ad ATS.
- Numeri: graminacee partono 8,2 giorni prima per decennio (IC da −17,2 a −0,3) e durano 16 giorni in più; urticacee e artemisia partono più tardi; platano, betulla e frassino partono 4-7 giorni prima per grado di febbraio-marzo a Brera (confronto). Sorpresa: ambrosia crollata nel 2013 in tutte le stazioni (Novara −86%); la Regione lo attribuisce al coleottero Ophraella communa, i dati non mostrano la causa.
- Limiti dei dati: non è Milano; alcune stazioni registrano solo valori sopra zero; taxon e metodi cambiano; serie corte (11-20 anni); 55 test di tendenza.

## 41. Case popolari vuote

- 2026-11-01 notte — Fase 1 e pagina (`case-popolari/`, `docs/case-popolari/`), pubblicata con l'autorizzazione notturna di Davide. Dettagli in `case-popolari/NOTE.md`.
- **Nessun dataset aperto** su patrimonio ERP, alloggi vuoti o graduatorie (Comune CKAN e Regione Socrata cercati): tutti i numeri vengono da PDF ufficiali (rapporti regionali al Consiglio 2014-2025, prospetti e bilanci ALER Milano, documenti del Comune), citati con file e pagina, PDF non ripubblicati. comune.milano.it e mmspa.eu rispondono 403/503: non aggirati.
- Numeri: 59.054 alloggi pubblici a Milano (26.010 Comune/MM, 33.044 ALER) = 7,1% delle abitazioni; marzo 2023: 8.420 vuoti su 58.506 (14,4%); domande per alloggio offerto 24-40 l'anno. Sorpresa: gli "sfitti" ALER calano del 38% 2021→2025 ma i vuoti per qualunque motivo solo del 7% (dal 2022 valorizzazione, vendita e demolizione sono righe a parte).
- Limiti dei dati: perimetri diversi (città contro territorio ALER); una sola fotografia dei vuoti in città; nessun dato per NIL sui vuoti; mappa ALER 2016 basata sull'affitto fatturato, non sugli alloggi; occupazioni senza titolo tenute separate dai vuoti.

## 42. Beni confiscati alla mafia

- 2026-11-01 notte — Fase 1 e pagina (`beni-confiscati/`, `docs/beni-confiscati/`), pubblicata con l'autorizzazione notturna di Davide. Dettagli in `beni-confiscati/NOTE.md`.
- Fonti: ANBSC OpenRE.G.I.O. (export nazionali, IODL 2.0, filtrati in locale), Aziende Confiscate Unioncamere-ANBSC (CC BY 4.0, senza nomi), elenco del Comune ds147 (CC BY, giugno 2026), copie Wayback di Confiscati Bene (sito spento) per 2014 e 2024. Geocodifica solo con i civici del Comune. Un tentativo dell'agente con intestazioni da browser è stato fermato dai controlli e non ripetuto: regola ribadita, mai imitare un browser.
- Nessun nome di persone, aziende o assegnatari: solo il tipo di assegnatario ("Impresa/privato" unito ad "Altro").
- Numeri: 665 beni a Milano (477 immobili, 188 aziende), primo comune del Nord ma 49 ogni 100.000 abitanti (Roma 78, Palermo 645); immobili ancora in gestione 33% (Roma 79%). Sorpresa: le aziende confiscate non sopravvivono (95% liquidate in Italia, 68 su 73 a Milano), le case sì (193 unità su 274 del Comune in uso); il blocco più grande sono i 18 box di un solo palazzo, 18 anni dopo il decreto.
- Limiti dei dati: niente data di confisca; beni in gestione senza indirizzo; si contano unità, non edifici; ANBSC e Comune non coincidono; "in attesa" non vuol dire "mai usato"; ANBSC avverte di una possibile sottostima.

## 43. Come votano le zone ricche e povere

- 2026-11-01 notte — Analisi e pagina (`voto-reddito/`, `docs/voto-reddito/`), pubblicata con l'autorizzazione notturna di Davide. Dettagli in `voto-reddito/NOTE.md`.
- Metodo: sezione → CAP dallo stradario ds939 (CAP ufficiale per civico); reddito medio per contribuente del CAP 2019-22 in euro 2025; decili di sezione pesati per elettori; 25 elezioni 2016-2026 (Senato e municipali fuori dal selettore, CSM 2022 scartato perché identico ai Consigli giudiziari nel file del Comune); intervalli col bootstrap sui 38 CAP; controlli per NIL con stranieri e over 65 dal filone popolazione.
- Numeri: centrosinistra D10-D1 da +9,5 a +14,7 punti nel 2016-2021, circa zero dal 2022 ("non ha più la forte salita del 2016-2021": senza i 3 CAP instabili resta un legame debole); il Centro sale da 13% a 37% fra i decili nelle Politiche 2022; M5S sempre più forte nelle zone povere (Spearman −0,90/−0,94). Affluenza: sale col reddito alle Politiche, piatta alle amministrative.
- Limiti dei dati: confronto fra zone (nessun voto individuale noto); reddito dei contribuenti, non degli elettori; D10 = 4 CAP; famiglie di partiti non sono coalizioni; Politiche 2018/2022 e Regionali 2023 dati ufficiosi; ipotesi del registro elettorale gonfiato nelle zone ricche non provata.

## 44. Le antenne dei cellulari

- 2026-11-01 notte — Fase 1 e pagina (`antenne/`, `docs/antenne/`), pubblicata con l'autorizzazione notturna di Davide. Dettagli in `antenne/NOTE.md`.
- Fonte: catasto CASTEL di ARPA ripubblicato dal Comune (ds718, CC BY, giugno 2025) e 5 versioni storiche dalla Wayback Machine; niente tecnologia 2G-5G, niente date, misure di campo elettrico di Milano non aperte (viewer CASTEL non toccato). ds1864 (scuole) solo sì/no di scheda, non usato.
- Limite di legge verificato su Normattiva: L. 214/2023 art. 10 porta il valore di attenzione a 15 V/m "in via provvisoria e cautelativa" (prima 6 V/m); in pagina con la citazione.
- Numeri: 2.097 impianti di telefonia mobile accesi (11,5 per km²); sorpresa: il terzo gestore è una società di infrastrutture (CommsCon, 373 microcelle); il sito più affollato è la torre radio-TV di corso Sempione (84 impianti); le scuole sono un po' meno vicine alle antenne di un indirizzo qualunque (26,9% contro 33,7% entro 100 m). "Vicinanza non è esposizione."

## 45. Dove si costruisce

- 2026-11-01 notte — Fase 1 e pagina (`costruzioni/`, `docs/costruzioni/`), pubblicata con l'autorizzazione notturna di Davide. Dettagli in `costruzioni/NOTE.md`.
- Fonti: Comune, 5 dataset "Edilizia" (nuovi fabbricati e ampliamenti 2014-2024, CC BY); database topografico 2012 (di fatto 2006) e 2020 (CC BY); ISTAT permessi solo per la Città metropolitana. Niente SCIA/CILA, ristrutturazioni, demolizioni separate o cantieri: non misurabili. Nessuna richiesta al Comune.
- Numeri: 725 nuovi edifici residenziali e 26.174 abitazioni in 11 anni (46 ogni 100 residenti in più, lordo); picco 2022, minimo 2024 (forse incompleto). Sorpresa: dal 2022 metà dei nuovi edifici residenziali sostituisce un edificio demolito (92 su 185), due terzi con SCIA alternativa.
- Indirizzi di privati (310) mai pubblicati; nei grandi interventi solo imprese, cooperative ed enti; nessun nome di progetto dedotto; cronologia 2024-25 solo con tre voci verificate.

## 46. Popolazione: arrivi e partenze, comunità, età (tre pagine)

- 2026-11-01 notte — Fase 1 in `popolazione/` e tre pagine `docs/arrivi-partenze/`, `docs/comunita/`, `docs/eta/`, pubblicate con l'autorizzazione notturna di Davide. Dettagli in `popolazione/NOTE.md`.
- Fonti: Comune di Milano (CC BY): ds27 residenti per NIL, età singola, genere e cittadinanza 1999-2025; flussi per NIL ds1596/1600/1954/1956; ds1957-1960 per età e destinazione 2020-2024; ISTAT demo (CC BY 4.0). Matrice ISTAT origine/destinazione non ottenuta (servizio non risponde).
- Sorprese: dal 2020 Milano perde ogni anno abitanti verso la sua provincia (−39.473 in 5 anni) e li compensa con estero e Sud; a Comasina il 23,6% dei residenti ha cittadinanza cinese (38 persone nel 1999), il NIL con più cinesi è Villapizzone; i centenari passano da 249 a 835 ma la quota di over 65 è sotto il picco del 2008.
- Limiti dei dati: anagrafe, non conteggio vero (dal 2020 il registro supera ISTAT, stranieri +10,4%); salti per revisioni (2002-03, 2011-12); tre contabilità dei trasferimenti; cittadinanza non è origine (naturalizzazioni); niente età per NIL nei flussi; ds205 sbagliato in 3 punti.

## 47. Il benessere della Città metropolitana (BES ISTAT)

- 2026-11-01 notte — Fase 1 e pagina (`benessere/`, `docs/benessere/`), pubblicata con l'autorizzazione notturna di Davide. Dettagli in `benessere/NOTE.md`.
- Fonte: ISTAT "Il Bes dei territori", edizione 2025 (CC BY 4.0), 67 indicatori, 107 province. "Milano" = Città metropolitana.
- Polarità: 48 dalla nota metodologica ISTAT, 10 dal testo del Report ISTAT città metropolitane 2024 (pagine citate in `alias_polarita.csv`), 5 derivate e fuori dalla media, 3 solo valori; tasso di default bancario escluso (ISTAT scrive "+", quasi certamente un refuso).
- Numeri: 3ª su 14 città metropolitane per media dei percentili (nostra media, non un indice ISTAT); prima di 107 su reddito, stipendi, pensioni, posti-km del trasporto pubblico, perdite della rete idrica. Sorpresa: bambini di 4-5 anni a scuola 91,8%, 102ª di 107, in calo dal 2013. Ultima su suolo sigillato e rinnovabili quasi.

## 48. Statue e monumenti

- 2026-11-01 notte — Fase 1 e pagina (`statue/`, `docs/statue/`), pubblicata con l'autorizzazione notturna di Davide. Dettagli in `statue/NOTE.md` (sezione 0 con i numeri finali).
- Fonti: nessun registro ufficiale; Wikidata (CC0), OpenStreetMap (ODbL, file derivati share-alike), ICCD (CC BY-SA come beni culturali): 777 opere, soggetto noto per il 28%, anno per il 18%. Genere solo da P21 di Wikidata della persona ritratta, mai dai nomi. 8 soggetti dubbi tolti a mano; 31 persone aggiunte dalle iscrizioni delle lapidi (solo testo che lo dice).
- Numeri: donne 9 su 194 persone (4,6%), "poche, nello stesso ordine di grandezza delle vie" (6,6%). Sorpresa: nessun monumento o statua datato a una donna reale prima del 2021 (Belgiojoso 2021, Hack 2022). Nessuno domina (massimo 4 opere, Manzoni).

## 49. Incroci e incidenti

- 2026-11-01 notte — Fase 1 e pagina (`incroci/`, `docs/incroci/`), pubblicata con l'autorizzazione notturna di Davide. Dettagli in `incroci/NOTE.md`.
- Fonti: microdati ISTAT/PoliS-Lombardia degli incidenti con lesioni 2010-2024 (CC BY 4.0; via in testo libero, solo mese), Comune ds175/ds177 (totali mensili 2001-2025), ds1438 zone a velocità limitata, Regione y7qm-hfqy (fasce orarie 2000-2011), OSM per gli incroci (ODbL). Nessuna fonte aperta con le coordinate dei singoli incidenti a Milano.
- Numeri: 131.435 incidenti con lesioni, 676 morti in 15 anni; 46% agganciati a uno dei 5.382 incroci; il peggiore (viale Marche/viale Zara) ha lo 0,5% degli incidenti. Sorpresa: nessun incrocio "killer", ma i peggiori restano i peggiori (11 dei primi 20 del 2010-14 lo sono ancora nel 2020-24); pedoni 1 incidente su 7 ma circa 4 mortali su 10. Zone 30: nessun effetto chiaro (confronto).
- Limiti dei dati: posizione ricostruita da indirizzi in testo; niente traffico (concentrazione, non rischio); solo mese dal 2012; data di avvio di Area C non confermata; in ds175 un campo vuoto dei morti vale 0 (corretto).

## 50. Chi governa Milano

- 2026-11-01 notte — Fase 1 e pagina (`amministratori/`, `docs/amministratori/`), pubblicata con l'autorizzazione notturna di Davide. Dettagli in `amministratori/NOTE.md`.
- Fonti: Ministero dell'Interno (DAIT), Anagrafe degli amministratori locali, fotografie al 31/12 2007-2025 e al 24/8/2026 (CC BY 4.0 secondo dati.gov.it e Comune; la pagina DAIT non scrive la licenza); Wikipedia/Wikidata per i 13 sindaci dal 1946. Prima del 2007 nessun file aperto delle persone.
- Privacy: online solo aggregati e l'elenco in carica di Milano (nome, ruolo, lista, sesso, fascia d'età, titolo, categoria di professione); niente data o luogo di nascita.
- Numeri: donne in consiglio 11,7% (2007) → 39,6% (2016) → 35,4% (2025); giunta da 1 donna su 16 (2010) a 6 su 11 (2011); una sola sindaca dal 1946 (Moratti). Sorpresa: le donne in consiglio triplicano, ma tra i sindaci delle dieci maggiori città no (3 nel 2007, 2 oggi).
- Limiti dei dati: professione indicata sempre meno (98% nel 2006, 12 su 48 oggi), mostrata solo per il 2007; liste non raggruppate in schieramenti.

## 51. Botteghe storiche

- 2026-11-01 notte — Fase 1 e pagina (`botteghe/`, `docs/botteghe/`), pubblicata con l'autorizzazione notturna di Davide. Dettagli in `botteghe/NOTE.md`.
- Fonti: Albo Botteghe Storiche del Comune (ds290 2017, ds2858 2024 con stato attiva/cessata; CC BY), elenco regionale Negozi e Locali Storici (ds612 e dati.lombardia.it, CC0) con 10 edizioni ricostruite dalla Wayback Machine, OSM (solo sì/no in pagina), registri commerciali 2026. 760 attività uniche; solo insegne, mai ragioni sociali.
- Controllo a campione su 40 schede: 24 su 25 con stato deciso coerenti; 35% "probabili" non verificabili (scritto in pagina). 18 unioni incerte (fonti a oltre 1 km) escluse da mappa e schede.
- Numeri: 120 cessate su 625 nell'Albo 2024 ("cessata secondo l'Albo del Comune, data non indicata"); Duomo ha il 28% delle botteghe. Sorpresa: bar storici 1 chiuso su 45, panifici e pasticcerie 12 su 34; chiudono di più le nate nel dopoguerra.

## 52. Quanto suolo si consuma

- 2026-11-01 notte — Fase 1 e pagina (`suolo/`, `docs/suolo/`), pubblicata con l'autorizzazione notturna di Davide. Dettagli in `suolo/NOTE.md`.
- Fonti: ISPRA/SNPA, edizione 2026 (dati 27/10/2026): indicatori per comune 2006-2025 (CC BY 4.0), mappe a 10 m 2006-2025 (licenza citata alla lettera: "Attribuzione 3.0 Italia (CC BY 4.0 IT)", incoerente), strato logistica (solo centroidi). Raster non ripubblicati: in pagina solo tabelle e immagini PNG delle aree.
- Numeri: Milano 10.679 ha consumati, 58,8% del comune (3ª tra le città sopra 100.000 abitanti), 78 m² per abitante; +3,0% dal 2006 con residenti +8,2%. Sorpresa: le grandi trasformazioni quasi non contano come nuovo consumo (scali, Portello) e CityLife e Porta Nuova hanno restituito suolo; entro 3 km dal Duomo il saldo è −8,4 ha; il nuovo consumo è in periferia e per il 36% è suolo di cantiere. La logistica pesa circa l'8% nella Città metropolitana.
- Limiti dei dati: "consumato" = superficie artificiale, cantieri compresi; revisioni tra edizioni; mappe v6 e v8; classe 1 "non specificata nella legenda"; confronto con le costruzioni solo indicativo.

## 53. Pendolari

- 2026-11-01 notte — Fase 1 e pagina (`pendolari/`, `docs/pendolari/`), pubblicata con l'autorizzazione notturna di Davide. Dettagli in `pendolari/NOTE.md`.
- Fonti: ISTAT matrici del pendolarismo 1991, 2001, 2011 (CC BY 4.0, totali verificati) e stima 2021 da archivi amministrativi (modello, senza mezzo né durata); ISTAT distanze tra comuni; Regione Lombardia OD 2016 (CC0) solo per confronto sui mezzi (contraddice il censimento oltre 80 km: citate entrambe).
- Numeri: entrano a Milano ogni giorno 470.331 (1991) → 489.785 (2021, stima) persone per lavoro o studio; un posto di lavoro su due è di un non residente (51,5%); distanza mediana 24 km; nel 2011 auto o moto 55%, treno/tram/metro 36%; un terzo oltre un'ora. Sorpresa: Assago è l'unico comune vicino che riceve da Milano più persone di quante ne manda (ipotesi Milanofiori e Forum, dichiarata come ipotesi).
- Limiti dei dati: 2021 modellato, soglie diverse tra anni, correzione ISTAT 1991 sul treno a lunga distanza, salto sospetto degli studenti milanesi fuori Milano 2011-2021.
- 2026-11-01 notte — **Quartieri che cambiano aggiornato a 9 segnali**: aggiunti botteghe storiche cessate 2017→2024 (solo 23 NIL con almeno 5 botteghe) e abitazioni nuove 2014-2024 ogni 1.000 residenti; indice con almeno 6 segnali su 9. Nuovi primi: Lambrate-Ortica, Porta Ticinese-Conchetta, Maggiore-Musocco-Certosa, Ghisolfa, Bovisa; Sarpi da 1° a 6°. Spearman 0,95 con la versione a 7 segnali (conservata in `out/prima_sette_indicatori/`). Il Municipio 1 resta in fondo.

## 54. Reati denunciati

- 2026-11-01 notte — Fase 1 e pagina (`reati/`, `docs/reati/`), pubblicata con l'autorizzazione notturna di Davide. Dettagli in `reati/NOTE.md`.
- Fonti: ISTAT DCCV_DELITTIPS 2006-2024 (CC BY 4.0) per Italia, province e 12 grandi comuni; Comune ds564 2004-2023 (CC BY, uguale a ISTAT dal 2006, corretti un anno sbagliato e celle vuote); pendolari 2011 e turisti per la popolazione presente (solo Milano). Cittadinanza degli autori volutamente non scaricata né usata.
- Numeri: denunce nel comune 140.974 nel 2024 come nel 2004 (141.636), 19% sotto il picco 2007, con circa 120.000 residenti in più; il divario con l'Italia è quasi tutto furti (66%) e danneggiamenti (13%); omicidi 6 nel 2024. Il primato provinciale dipende dai confini: con Monza unita Milano è 1ª solo nel 2011 e 2023, 3ª nel 2024 (l'agente aveva prima omesso questo per un errore di calcolo, poi corretto). Per persona presente (turisti e pendolari) il tasso scende da 10.343 a 7.863.
- Limiti dei dati: denunciato non è commesso; provincia non è città; salto Milano/Monza 2011; denominatori censuari; luogo del reato; nessuna affermazione causale.

## 55. Il tuo quartiere

- 2026-11-01 notte — Pagina `docs/quartiere/` (programmi in `quartiere/scripts/`), voluta da Davide: una scheda per ognuno degli 88 NIL con 42 indicatori presi dalle altre pagine (file e campo citati per ogni riga), confronto con la città e con un secondo quartiere (#nil=11&vs=27), link alla pagina e ai dati di origine. Idea presa dai progetti simili (Mapparoma "Scopri la tua Roma", NYU Furman), vedi `_idee/progetti_simili.md`.
- Regole: mai valori stimati al posto dei mancanti ("non disponibile" con il motivo); valori poco affidabili segnati e fuori dalle classifiche; stime da CAP, zone OMI, sezioni o proiezioni con etichetta grigia; "cose che saltano all'occhio" solo per valori affidabili nel primo o ultimo 5%.
- Escluse: donne nelle vie e beni culturali (senza NIL), voto-reddito, redditi e prezzi (già dentro tramite quartieri-che-cambiano), parcheggi (stime), luoghi cercati, incroci, aria, pollini.

## 56. Chi può permettersi di vivere dove

- 2026-11-01 notte — Analisi e pagina (`permettersi/`, `docs/permettersi/`), pubblicata con l'autorizzazione notturna di Davide; idea dai progetti simili (Mietenwatch Berlino, NYU Furman). Dettagli in `permettersi/NOTE.md`.
- Metodo: affitto OMI (stima) per civico e semestre 2011-2024, mediato per NIL; percentili del reddito di città stimati dalle classi MEF e reddito di quartiere da miscela dei CAP; quota = affitto × 12 / reddito lordo; case di 40/60/80 m² scelte da noi. Stipendi ufficiali ARAN con pagina (infermiere CCNL Sanità 2022-24 p. 106; docenti CCNL Istruzione e Ricerca 2022-24 p. 49); autista non incluso (contratto privato senza tabella aperta).
- Numeri: con il reddito mediano e 60 m², NIL entro il 30% 42 (2011) → 52 (2019) → 18 (2024); usciti dal 2015 28, entrati 0. Sorpresa: fino al 2022 non era peggiorato; il crollo è 2022-24, in gran parte il salto delle quotazioni OMI (stime). Il quarto più basso dei redditi non sta nel 30% con 60 m² in nessun quartiere e anno.
- Limiti dei dati: OMI stime; zone ridisegnate (confronti dal 2015); contribuenti ≠ famiglie; reddito lordo; stipendi di base senza indennità.

## 57. Un viaggio in tram (e in metrò)

- 2026-11-01 notte — Pagina `docs/viaggio-linea/` (programmi in `viaggio-linea/scripts/`), pubblicata con l'autorizzazione notturna di Davide; idea dalla storia della linea M29 del Berliner Morgenpost. Dettagli in `viaggio-linea/NOTE.md`.
- 9 linee (M1-M5, tram 9 e 15, filobus 90 e 91) dal GTFS ATM/AMAT (orario 26/10-30/11/2026); per ogni fermata i valori del suo NIL o zona OMI (reddito, prezzo, età, stranieri, alberi, Airbnb, 15 minuti, scuole, voto 2021 centrosinistra/centrodestra), da docs/*/data.
- Salti più grandi tra fermate vicine: Airbnb Famagosta → Romolo (M2); voto centrosinistra stessa coppia (50,0% → 68,4%); età Ca' Granda → Bicocca (M5). Il reddito cambia soprattutto tra capolinea: M1 da Pagano (92.141 €) a Turro (29.098 €).
- Limiti dei dati: valori del quartiere, non della fermata; anni diversi; NIL sotto 5.000 residenti esclusi da testi e salti; diramazioni M1 Bisceglie e M2 Assago non incluse; 90/91 forse deviati per lavori.

## 58. Quanto si vive

- 2026-11-01 notte — Fase 1 e pagina (`speranza-vita/`, `docs/speranza-vita/`), pubblicata con l'autorizzazione notturna di Davide; idea dai progetti simili (Mapparoma, Londra). Dettagli in `speranza-vita/NOTE.md`.
- Dati aperti: morti di residenti per NIL × sesso senza età (Comune ds137 2003-2020, ds1940 2021-2024, CC BY); età dei morti solo per la città (ISTAT, CC BY 4.0). Nessuna tavola di mortalità sotto il livello comunale (Comune, ISTAT, ATS). Quindi modello: standardizzazione indiretta (SMR con IC Poisson) e speranza di vita stimata con la tavola della città scalata per lo SMR. Controllo: speranza di vita della città 84,6 (2019) contro 84,2 ISTAT per la provincia.
- Numeri: tra i NIL con almeno 10.000 residenti, 2012-2019, da 85,6 anni (Pagano) a 82,1 (Lambrate-Ortica); quinto più ricco contro quinto più povero 1,7 anni (uomini 2,2-2,4, donne 1,0-1,3); reddito e SMR Spearman −0,60. Sorpresa: il divario è soprattutto maschile, il reddito per CAP spiega circa un terzo delle differenze, la geografia è stabile nel tempo.
- Limiti dei dati: valori per NIL da modello (stesso divario proporzionale a ogni età, probabilmente sottostima); Morivione con SMR 1,54 probabilmente per una residenza per anziani (ipotesi non verificata), escluso dalle classifiche; registro anagrafico sopra ISTAT; nessuna causa di morte per NIL.

## 59. Le case vuote

- 2026-11-01 notte — Fase 1 e pagina (`case-vuote/`, `docs/case-vuote/`), pubblicata con l'autorizzazione notturna di Davide. Dettagli in `case-vuote/NOTE.md`.
- Fonti: ISTAT abitazioni per sezione 1991-2023 (CC BY 4.0, dal filone censimenti), comunicati ISTAT 2024 e 2026; MEF/Agenzia Entrate "Gli immobili in Italia" 2019-2026 (nessuna licenza aperta: in pagina solo pochi numeri citati con tabella, nessuna tabella copiata); Inside Airbnb solo come conteggi per NIL. Il dato "oltre 109.000" del Politecnico coincide col censimento permanente 2021 (109.404 abitazioni non occupate da residenti, 13,5%).
- Numeri: 10,0% (1991), 6,0% (2011), 13,5% (2021), 12,7% (2023); Duomo 39%. Sorpresa: il salto 2011→2021 c'è anche fuori Milano (Lombardia 15,2% → 21,2%): è soprattutto il passaggio ISTAT ai registri, non un'esplosione; dal 2021 al 2023 il numero cala del 3,7%; 4 case non occupate su 5 sono fuori dal Municipio 1.
- Limiti dei dati: 2011-2021 non alla pari (abitazioni del Municipio 1 +49%, forse studi e uffici a catasto, ipotesi non verificata); 2021-23 stime che non distinguono vuote da non residenti; i pezzi (a disposizione, Airbnb, popolari vuote) non si sommano.

## 60. I soldi per i quartieri popolari

- 2026-11-01 notte — Fase 1 e pagina (`fondi-quartieri/`, `docs/fondi-quartieri/`), voluta da Davide e pubblicata con l'autorizzazione notturna. Dettagli in `fondi-quartieri/NOTE.md`.
- Fonti: OpenCoesione (dati al 30/6/2026, CC BY 4.0), Italia Domani/ReGiS (estrazione 13/6/2026, CC BY 4.0), OpenCUP (registro, solo confronto), bilancio del Comune missione 8. ANAC senza CUP: nessun aggancio. Scadenze PNRR da fonti secondarie, dichiarate.
- Perimetro "nucleo" scelto a mano (regole nel programma): 47 progetti, 240,7 milioni finanziati, 61% pagati; Lorenteggio-Giambellino 98,5 milioni, Gratosoglio 54,4; Quarto Oggiaro nessun progetto nel nucleo. Sorpresa: del PINQuA a Milano (223,7 milioni) solo il 57% va a edifici di case popolari; il progetto più grande (via dei Giaggioli, MM) ha fine prevista dopo il 30/6/2026.
- Correzione del coordinatore: alla frase sul registro dei CUP (139 progetti, 2,0 miliardi di costo dichiarato, solo 11 nei dati di pagamento) aggiunto che il registro non dice come sono finanziati e che il costo non è un finanziamento.
- Limiti dei dati: importi di natura diversa tra fonti; pagato non vuol dire finito; quartiere ricavato dal testo (34 milioni non localizzati); niente dati dopo il 13/6/2026.

## 61. Il mio quartiere ideale

- 2026-11-01 notte — Pagina `docs/quartiere-ideale/` (programma `quartiere-ideale/scripts/pagina.py`), voluta da Davide; idea da Opportunity Atlas e Amsterdam. Legge solo `docs/quartiere/data/schede.json`.
- 9 criteri a scelta (parchi, alberi, poco cemento, case a prezzo basso — stima OMI —, servizi a 15 minuti, metrò, tranquillità o vita in strada, residenti giovani), percentili tra 70 NIL ammessi (esclusi parchi e NIL sotto 3.000 residenti), punteggio medio pesato. La cittadinanza non è un criterio, per scelta. Un gioco con dati veri, non un consiglio: scritto in pagina.

## 62. Quanto è divisa Milano

- 2026-11-02 notte — Analisi e pagina (`divisa/`, `docs/divisa/`), pubblicata con l'autorizzazione notturna di Davide; idea da City Observatory. Dettagli in `divisa/NOTE.md`.
- Misure: dissimilarità D, isolamento, H di Theil, entropia a ordine di rango (Reardon) per reddito ed età; intervalli da ricampionamento. Dati su disco: MEF per CAP (8 anni d'imposta, 22 città), ds27 per NIL 1999-2025, censimenti per i laureati.
- Numeri: reddito, quota spiegata dal CAP 2,08% (2011) → 2,34% (2024), ferma dal 2015, Milano 8ª su 22 città (Napoli e Roma più separate); italiani/stranieri D 17,1% (1999) → 22,1% (2015) → 18,8% (2025); età D al minimo nel 2025; laureati D 31,4% → 19,8%. Sorpresa: Milano non si sta dividendo di più dal 2015 nonostante più stranieri e più redditi alti; Cina e Bangladesh si disperdono.
- Limiti dei dati: la fascia "≤0 euro" svuotata dal MEF dal 2019 gonfiava l'indice (unita a "fino a 10.000"); celle oltre 120.000 nascoste nel 2023-24 ricostruite per differenza; CAP 20121/20122; registro anagrafico; CAP e NIL non confrontabili tra loro; cittadinanza non è origine.

## 63. Gli sfratti

- 2026-11-02 notte — Fase 1 e pagina (`sfratti/`, `docs/sfratti/`), pubblicata con l'autorizzazione notturna di Davide. Dettagli in `sfratti/NOTE.md`.
- Fonti: Ministero dell'Interno, UCS, indagine sulle procedure di rilascio (Excel 2013-2025, PDF 2004-2015; licenza non aperta: riproduzione con citazione, in pagina solo tabelle riassunte); ISTAT famiglie (CC BY 4.0). Il file 2020 del Ministero non risponde: 2020 ricostruito dal 2021 e segnato. "Eseguiti" = con l'ufficiale giudiziario, non con la forza pubblica.
- Numeri: ordini di sfratto per 1.000 famiglie, provincia di Milano con Monza, 3,57 (2014) → 1,25 (2025), −65% (Italia −55%), sotto la media italiana dal 2017; comune di Milano 2.802 (2013) → 1.107 (2025); morosità dal 95% al 69% nel comune. Sorpresa: gli ordini calano di due terzi mentre gli affitti salgono (confronto, non causa).
- Limiti dei dati: richieste ed eseguiti di Milano incoerenti (salti di 10-30 volte), mostrati ma non usati; salto 2009-2010 non spiegato; famiglie interpolate e cambio di metodo ISTAT; date del blocco Covid da riassunti giuridici.

## 64. Il lavoro quartiere per quartiere

- 2026-11-02 notte — Analisi e pagina (`lavoro/`, `docs/lavoro/`), pubblicata con l'autorizzazione notturna di Davide. Dettagli in `lavoro/NOTE.md`.
- Fonti (già su disco): censimenti ISTAT per sezione 1991, 2001, 2011 e censimento permanente 2021, 2023 (CC BY 4.0, dal filone censimenti); record individuali del Comune 1991 e 2001 solo per controllo; reddito per CAP→NIL.
- Numeri: occupati ogni 100 residenti di 15-64 anni 56,6 (1991) → 71,2 (2011) → 71,1 (2023); donne 44,4 → 66,3, divario uomini-donne da 25,2 a 9,3 punti; casalinghe e casalinghi da 227.501 a 81.743. Sorpresa: occupati quasi uguali nel 1991 e nel 2011 con 127.108 residenti in meno, ma è uno scambio (−38.795 uomini, +35.763 donne).
- Limiti dei dati: rottura 2011→2021 (serie a parte, nessun confronto quartiere per quartiere; definizione 2021 non trovata nei documenti ISTAT); 2021-23 solo occupati 15-64 per sesso; fino al 2011 occupati con 65+; 22 NIL non robusti in grigio.

## 65. I progetti di rigenerazione

- 2026-11-02 notte — Fase 1 e pagina (`rigenerazione/`, `docs/rigenerazione/`), pubblicata con l'autorizzazione notturna di Davide. Dettagli in `rigenerazione/NOTE.md`.
- L'Atlante della rigenerazione del Comune non è riusabile ("Copyright Comune di Milano. Solo consultazione autorizzata"): dati non scaricati; la pagina del Comune risponde 403 e non è stata aggirata. Usato il PGT Milano 2030, Tavola R02 (CC BY 4.0, 2020): 277 ambiti in trasformazione, 978 ha (5,4% della città). Senza Atlante: niente alloggi, volumi, quota sociale, verde, date, operatori.
- Numeri: i più grandi Montecito Rogoredo 111 ha, Cascina Merlata 92, MIND 87, Farini 62. Sorpresa: gli ambiti sono il 5,4% della città ma contengono il 41% del suolo diventato consumato nel 2012-25 (più della metà in MIND e Cascina Merlata); i prezzi OMI non seguono gli ambiti (+27,3% contro +27,2%).
- Limiti dei dati: stato al 2020; perimetri di piano, non cantieri; prezzi e case per NIL interi; confronti, non cause.

## 66. Rifiuti e raccolta differenziata

- 2026-11-02 notte — Fase 1 e pagina (`rifiuti/`, `docs/rifiuti/`), pubblicata con l'autorizzazione notturna di Davide. Dettagli in `rifiuti/NOTE.md`.
- Fonti: ISPRA Catasto rifiuti, rifiuti per comune 2010-2024 e costi pro capite 2011-2024 (CC BY 4.0 dalle note legali ISPRA); Comune (ds857-860) per controllo; TARI dal filone bilancio; turisti; BES. Una volta ISPRA ha risposto con una verifica JavaScript: non eseguita né aggirata, la stessa richiesta ripetuta dopo 20 secondi è passata.
- Numeri: raccolta differenziata 33,8% (2010) → 63,3% (2024), Italia 67,7%, hinterland 73,4%; indifferenziato da 356 a 177 kg a testa; rifiuti per abitante fermi dal 2013; costo 219 € per abitante nel 2024, il più basso delle sette grandi città. Sorpresa: Milano ha dimezzato l'indifferenziato senza fare meno rifiuti (il salto è l'umido 2012-2014); intorno a Milano si ricicla di più (123 comuni su 132).
- Limiti dei dati: abitanti 2011-12 censuari (buco nei grafici); dal 2016 la differenziata conta anche macerie e spazzamento (serie "vecchio calcolo" tratteggiata); costi dichiarati dai comuni con voci cambiate dal 2020; differenziata non vuol dire riciclata.

## 67. Povertà educativa

- 2026-11-02 notte — Fase 1 e pagina (`poverta-educativa/`, `docs/poverta-educativa/`), pubblicata con l'autorizzazione notturna di Davide; idea da Openpolis "Con i bambini" (nessun loro file usato: numeri presi alla fonte ISTAT). Dettagli in `poverta-educativa/NOTE.md`.
- Fonti: ISTAT nidi per comune 2013-2024 (CC BY 4.0); MIM tempo scuola e spazio mensa (IODL 2.0); INVALSI dispersione implicita per comune (sezione open data, senza registrazione); BES per NEET; Comune ds47 sedi nido.
- Numeri: nidi 49,3 posti ogni 100 bambini 0-2 (Italia 33,2), metà privati; tempo pieno 82,1% (96,8% nelle statali, il più alto delle 14 città), fermo da dieci anni; spazio mensa 94,2% degli alunni delle statali (Napoli 2,5%); dispersione implicita in terza media 6,9% (Italia 12,3%). Sorpresa: la differenza sul tempo pieno è tra statale e paritaria, e i CAP ricchi hanno più paritarie.
- Limiti dei dati: salti non spiegati nella serie ISTAT dei nidi di Milano 2019-2022 (affidabile solo 2022-24); posti e liste d'attesa per quartiere non aperti; mensa = spazio nell'edificio, non servizio; dispersione implicita non è abbandono.

## 68. Parcheggi: quanto spazio alle auto

- 2026-11-02 — Fase 1 e pagina (`parcheggi/`, `docs/parcheggi/`). Pubblicata dopo l'ok di Davide "con avviso sulla fonte": il Comune non pubblica gli stalli su strada; il totale (~297.000 stalli, quote per tipo) viene da una presentazione del Comune riportata da Sicurauto (7/2/2025), non verificabile sul PDF (risponde 403 ai programmi, non aggirato). Avviso aggiunto dal coordinatore in cima alla pagina. Controllo indipendente OSM: 286.000-312.000.
- Altre fonti: Comune (ds83 ambiti, ds342 e ds45 parcheggi in struttura e di interscambio, ds60 ciclabili, ds51 aree pedonali; CC BY), ACI Autoritratto 2024 (CC BY 4.0), tariffe ATM (solo valori).
- Numeri (stime, 12 m² a stallo): circa 3,6 km² di sosta su strada, il 2% del comune, circa 500 campi da calcio; 0,42 stalli per auto. Sorpresa: lo spazio per le auto ferme è circa 10 volte quello delle ciclabili e 12 volte quello delle aree pedonali.
- Limiti dei dati: posti per quartiere solo modellati (densità uniforme per km di strada); box privati assenti; larghezze delle ciclabili ipotizzate.

## 69. Lapidi e targhe

- 2026-11-02 — Fase 1 e pagina piccola (`targhe/`, `docs/targhe/`), scelta di Davide dopo il verdetto: non esiste un archivio aperto. L'unico archivio vero, Pietre della Memoria (ANMIG: 496 voci per Milano, 326 targhe), è "tutti i diritti riservati": citato con link, non usato; le sue pagine scaricate restano in `raw/pdm` e non vanno pubblicate. Il Comune non pubblica nulla.
- Fonti usate: OSM (ODbL), Wikidata (CC0), 10 foto di Wikimedia Commons (solo titolo e coordinate), lapidi del filone statue: 228 targhe, una su otto delle circa 1.800 stimate. Sesso solo da Wikidata P21: 3 donne su 80 persone (3,8%).
- Limiti dei dati: soggetto mancante nel 62%; anno di posa noto per 13 targhe; categorie da regole semplici; centro sovra-rappresentato.
- 2026-11-02 — **Davide: "ANMIG mi autorizza"** a usare i dati di Pietre della Memoria (pietredellamemoria.it) per la pagina targhe. Autorizzazione dichiarata da Davide in chat, nessun documento scritto nel progetto. Si usano solo campi fattuali con citazione; niente foto dei volontari. Fase 2 delle targhe avviata.
- 2026-11-02 — **Targhe, fase 2 con Pietre della Memoria (autorizzazione ANMIG dichiarata da Davide)**: 395 schede scaricate a 1 richiesta ogni 1,3 s (pietre d'inciampo escluse), pubblicati solo campi fattuali e link alle schede, niente foto. 519 targhe in tutto; solo 40 delle 334 di Pietre della Memoria compaiono anche nei dati aperti. Resistenza 159 targhe; donne 4 su 114 persone di sesso noto (solo Wikidata P21, sottostima dichiarata); anno di posa noto per 89. Il risultato "i dati aperti vedono una targa su otto" resta a parte.

## 70. Quanto sono vecchi i palazzi

- 2026-11-02 — Analisi e pagina (`palazzi/`, `docs/palazzi/`). Dettagli in `palazzi/NOTE.md`.
- Fonti: censimento 2011 per sezione (epoca di costruzione degli edifici, ISTAT CC BY 4.0, dal filone censimenti); abitazioni per epoca solo per municipio (Comune ds1456) e per NIL nel 1991. Il 2021 non ha l'epoca; il DBT non ha l'anno di costruzione.
- Numeri: 54% delle abitazioni abitate in edifici del 1946-1970, 90% prima del 1981, 6% dopo il 1990. Più vecchi Magenta-S. Vittore e Porta Venezia; più nuovi Barona, Rogoredo-Santa Giulia, Gratosoglio; boom del dopoguerra a Lorenteggio (83%). Prezzi OMI più alti dove i palazzi sono più vecchi (confronto, centralità).

- 2026-11-02 — **Controllo generale del sito** (report in `_controllo/controllo_sito.md`): corretti un link rotto, un fetch senza no-cache, sbordi a 375 px; aggiunta la sezione "Limiti dei dati" a 7 pagine (testi presi solo da NOTE e JOURNAL), titolo uniforme "Limiti dei dati" in 13 pagine, favicon vuota su tutte, titoli "Milano in dati · …", frase della home aggiornata. Generatori aggiornati di conseguenza (vie, censimenti, beni culturali, popolazione e altri modelli).

## 71. Reati e sicurezza in città

- 2026-11-02 — Ricerca e pagina (`reati-citta/`, `docs/reati-citta/`), richiesta di Davide ("qualcosa sui reati commessi in città"). Dettagli in `reati-citta/NOTE.md`.
- Verdetto: nessun dato aperto sui reati sotto il livello del comune (Comune, Regione, Polizia Locale, ATM cercati). Pagina fatta con tre serie ufficiali aperte non presenti in `reati/`: ISTAT "altri delitti" mensili per provincia (maltrattamenti in famiglia, stalking, diffusione di immagini intime), ISTAT sicurezza percepita nei 27 grandi comuni 2022-2024, Comune ds516 interventi per aggressioni 2004-2015 (serie chiusa). Tutto CC BY.
- Numeri: maltrattamenti in famiglia 2024 47,5 ogni 100.000 abitanti (Italia 49,0), dal 2018 +25% (Italia +68%); stalking 30,4 (Italia 36,1). Milano 1ª su 27 grandi comuni per chi si sente insicuro a camminare da solo al buio (43,2% nel 2024).
- Limiti dei dati: provincia, non città; reati denunciati, non commessi; la percezione non è un conteggio dei reati.

## 72. Nascite e mamme

- 2026-11-02 — Fase 1 e pagina (`nascite/`, `docs/nascite/`). Dettagli in `nascite/NOTE.md`.
- Fonti: Comune ds141 (2003-2020) e ds1943 (2021-2024), nati da madri residenti per NIL e cittadinanza della madre (somme uguali a ds1495 in tutti gli anni); ds27 per le donne 15-49; ds1944 età della madre solo per la città; ISTAT (CC BY 4.0) fecondità ed età media solo per la provincia. Fecondità del comune stimata da noi (0,98 nel 2024; ISTAT provincia 1,13), dichiarata come stima.
- Numeri: donne 15-49 quasi uguali (288.000 nel 2008, 300.000 nel 2024) ma nati da 12.467 a 9.147 (−26,6%), da 43,3 a 30,5 ogni 1.000 donne; calo in 66 quartieri su 70; due terzi del calo 2014-2024 da madri con cittadinanza straniera.
- Limiti dei dati: niente età della madre per quartiere; la convergenza dei tassi italiane/straniere non vuol dire uguale fecondità (ISTAT 1,55 contro 1,06); Maggiore-Musocco-Certosa fuori scala (causa non verificata).

## 73. Il tribunale di Milano

- 2026-11-02 — Fase 1 e pagina (`tribunale/`, `docs/tribunale/`). Dettagli in `tribunale/NOTE.md`.
- Fonte: Ministero della Giustizia, file xlsx su datiestatistiche.giustizia.it (12 file); nessuna licenza aperta, le note legali ammettono il riuso non commerciale con citazione: pubblicate solo tabelle ricalcolate. webstat.giustizia.it blocca i programmi: non usato. 54 controlli superati (tempo di smaltimento ricalcolato uguale a quello del Ministero in 2.366 confronti).
- Numeri: civile, solo il 6,9% delle cause aperte ha più di 3 anni (Italia 15,1%), ma il tempo di smaltimento sale da 417 a 435 giorni mentre l'Italia scende da 556 a 435; il 35% delle cause civili è protezione internazionale (senza: 317 giorni, calcolo nostro); Corte d'appello 2ª su 29 nel civile. Obiettivi PNRR nazionali, non per tribunale.
- Limiti dei dati: flussi civili diversi dal monitoraggio distrettuale dello 0,5-2,7%; ipotesi su Venezia (cittadinanza) non verificata; obiettivo PNRR 2024 non ricostruibile, citato solo come dichiarazione del Ministero.

## 74. Le auto dei milanesi

- 2026-11-02 — Fase 1 e pagina (`auto/`, `docs/auto/`). Dettagli in `auto/NOTE.md`.
- Fonti: ACI Autoritratto 2019-2025 (CC BY 4.0), Comune ds529, ds1081, ds530, ds545 (CC BY), ISTAT. Totali ACI uguali al Comune 2019-2025.
- Trappole del dato (per il JOURNAL): **ds530 del Comune non ha le righe Euro 0 nel 2007-2023** e il totale non coincide con ds529 (usati ds1081 + ACI; da segnalare al Comune); **ds545 è un elenco di veicoli uno per uno con dati personali**: usato solo per conteggi aggregati, mai pubblicato; picco di radiazioni 2024-25 (60.765 contro 28.487 nel 2022) non spiegato.
- Numeri: 519 auto ogni 1.000 abitanti (584 nel 2007, minimo 491 nel 2019); tra i 10 grandi comuni solo Genova ne ha meno (Torino e Firenze gonfiate dal noleggio a lungo termine); moto +47%; in provincia diesel dal 33% al 21%, ibride dal 2,1% al 13,8%; 68.968 auto Euro 0 rimaste; il calo delle Euro 0-3 non accelera dopo Area B. SUV non misurabili.

## 75. Le carceri di Milano

- 2026-11-02 — Fase 1 e pagina (`carceri/`, `docs/carceri/`). Dettagli in `carceri/NOTE.md`.
- Fonte: Ministero della Giustizia (giustizia.it), tabelle mensili per istituto gen 2019-set 2026, schede dei 3 istituti, PDF del minorile Beccaria; termini: uso non commerciale con citazione, nessuna licenza aperta. Antigone e Garante non usati per i numeri.
- Numeri (30/9/2026): San Vittore 1.219 detenuti per 748 posti, 163 ogni 100 (massimo della serie; circa 229 sui posti davvero disponibili); Bollate da 101 a 127; Opera stabile a 148; Italia 129. Beccaria da 33 presenze medie (2020) a 72 (2025). Nessuna eccezione milanese: 131 carceri italiane su 172 sopra il 100%.
- Limiti dei dati: posizione giuridica solo per regione; morti e suicidi solo nazionali; capienza del Ministero senza togliere i posti non disponibili; salto di dicembre 2025 (San Vittore −285, Bollate +178) senza causa nei dati (frase resa neutra dal coordinatore).

## 76. Musei

- 2026-11-02 — Fase 1 e pagina (`musei/`, `docs/musei/`). Dettagli in `musei/NOTE.md`.
- Fonti: Comune ds575 (musei civici mensili 2007-2017, CC BY), ds513 (Brera, Cenacolo, Anfiteatro 1996-2024, CC BY), MiC tavole 2024 (senza licenza scritta: solo cifre con fonte), Regione Lombardia (tutti i diritti riservati: solo totali e i primi 10 musei 2024 citati con fonte). ds160 inaffidabile (Brera e Cenacolo scambiati nel 2009), usato solo per controllo.
- Numeri: Brera +31% e Cenacolo +19% sul 2019 (nel 2020 −73% e −70%); Cenacolo +57% visitatori ma +272% introiti dal 2010; musei civici +100% 2007-2017, il 44% dalla crescita di Novecento e Mudec.

## 77. Aeroporti

- 2026-11-02 — Fase 1 e pagina (`aeroporti/`, `docs/aeroporti/`). Dettagli in `aeroporti/NOTE.md`.
- Fonti: Eurostat avia_paoa/avia_gooa (CC BY 4.0, dal 2004), ENAC Annuario 2003 per il 1994-2003 (pagine citate). Assaeroporti non usato: le sue note legali vietano la riproduzione senza consenso scritto. Eurostat e ENAC coincidono entro lo 0,5%.
- Numeri: Bergamo da 1,17 a 17,4 milioni di passeggeri (2000-2024), davanti a Linate dal 2015; Malpensa il 62% delle merci aeree italiane; Linate dal 27% al 57% di passeggeri internazionali. Sorpresa: con Linate chiuso tra agosto e ottobre 2019 i tre aeroporti insieme crescono del 2,7%.
- Limiti dei dati: "voli" Eurostat diversi dai movimenti ENAC; date della chiusura di Linate dalla stampa; aviazione generale assente.
- 2026-11-02 — **Comunità, richiesta di Davide**: scheda del quartiere con tutte le cittadinanze straniere (prime 15 e le altre a richiesta) e nuova sezione "Tutte le cittadinanze di Milano" con tabella ordinabile. Cittadinanze diverse presenti: 173 nel 2025, 157 nel 1999 (172 e 155 senza "Altre nazioni o n.d." e "Apolide"). ds27 non ha i continenti: nessun raggruppamento. Dati per anno caricati a richiesta.

## 78. BikeMi e bici in città

- 2026-11-02 — Fase 1 e pagina (`bici/`, `docs/bici/`). Dettagli in `bici/NOTE.md`.
- Fonti: Comune ds574 (bike sharing 2011-2025), ds65 (stazioni), ds60 (tratti ciclabili con anno di fine lavori), CC BY; archivio Zenodo BikeMi 2011-2013 (Trentini, CC BY 4.0) per ore e stagioni (indice, ordine di grandezza); feed GBFS di BikeMi letto una volta con l'identificativo richiesto, solo totali. Contatori di bici: nessun dato aperto.
- Numeri: noleggi BikeMi 11.740 al giorno nel 2017, 8.321 nel 2025 (−29%) con più stazioni e bici; e-bike 21% della flotta e 42% dei noleggi; 2020 noleggi −41,5% mentre le piste fanno il record (32 km). 62 km su 213 con norma "ordinanza lavori stradali" (lettura come provvedimento temporaneo non verificata).

## 79. Medici e farmacie

- 2026-11-02 — Fase 1 e pagina (`medici-farmacie/`, `docs/medici-farmacie/`). Dettagli in `medici-farmacie/NOTE.md`.
- Fonti: Comune ds234/ds235 medici e pediatri (CC BY-NC: sito non commerciale, in pagina solo conteggi aggregati e fasce d'età con fonte, mai nomi, date di nascita o codici), Ministero della Salute elenco farmacie con date dal 2005, tempi a piedi dal filone 15 minuti, PDF ATS 2022 degli ambiti carenti (con data). Nessun dato aperto sui pazienti per medico.
- Numeri: 677 medici di famiglia titolari, il 27% ha 65 anni o più (190 avranno 70 anni entro il 2031); 322 incaricati provvisori, 291 a tre indirizzi di servizio (esclusi dai conteggi per quartiere); "sulla carta" 708 medici × 1.500 coprono l'85% dei residenti di 14+ anni; pediatri forse incompleti (118); farmacie 423 (2005) → 427, residenti per farmacia da 3.091 a 3.277; mediana 3,9 minuti a piedi da una farmacia.

## 80. Il consiglio comunale: presenze

- 2026-11-02 — Fase 1 e pagina (`consiglio/`, `docs/consiglio/`). Dettagli in `consiglio/NOTE.md`.
- Fonti: Comune ds743, ds1643 (fino a maggio 2026), ds1914 (CC BY). I dati aperti non hanno il voto dei singoli consiglieri né i titoli delle delibere: niente analisi di chi vota con chi (detto in pagina).
- Numeri: presenze alle sedute 86% ma partecipazione alle votazioni 63% nel 2021-26 (89% e 66% nel 2016-21); il divario va da 15 punti (PD) a 41 (FdI e Forza Italia); minimo a metà mandato. Donne e uomini: differenza piccola, scritta con cautela (congedi non distinguibili).
- Limiti dei dati: ds1914 incompleto (4 righe contro 10 ingressi e 10 uscite visti); cumulati che scendono; refusi nei nomi corretti; il sindaco escluso dai confronti; presenza non vuol dire lavoro.

## 81. Parchi e verde, quartiere per quartiere

- 2026-11-02 — Fase 1 e pagina (`verde/`, `docs/verde/`). Dettagli in `verde/NOTE.md`.
- Fonti: Comune ds89 (74 parchi come poligoni), ds339 (2.917 aree, 2014, senza mappa), ds1323 (verde in città 2011-2024), ds2926/2927 (copie ISTAT); OSM solo controllo. Nessuna mappa completa del verde: stima per NIL con i poligoni più le aree ds339 collocate tramite il censimento degli alberi (95% dell'area nel NIL giusto sui 71 parchi controllabili).
- Numeri: 10,7 m² di verde pubblico per residente (7,3 senza i 4 parchi oltre 40 ha); 44 NIL su 64 sotto i 9 m², il 73,5% dei residenti; mediana 8,7 minuti a piedi dal parco più vicino. Lo standard dei 9 m² (DI 1444/1968 art. 3, testo letto) vale per i nuovi insediamenti, non per i quartieri esistenti: detto in pagina.
- Limiti dei dati: stima per NIL ferma al 2014; Bosco in città non collocato; legame con gli alberi in parte costruito dal metodo.

## 82. Impianti sportivi

- 2026-11-02 — Fase 1 e pagina (`sport/`, `docs/sport/`). Dettagli in `sport/NOTE.md`.
- Fonti: Comune ds34 (base dichiarata 2011), ds2941 (concessioni, febbraio 2025), ds32, ds1640, ds1867 (CC BY); Regione qkfs-wmmh (CC0, 2016); OSM (ODbL: i file con dati OSM sono share-alike, detto in pagina). Censimento CONI/Sport e Salute non aperto.
- Numeri: 851 impianti (6,1 ogni 10.000 abitanti) più 593 campi sparsi; solo 124 comunali; il 99,2% dei residenti ha un impianto entro 15 minuti a piedi, solo il 62,2% una piscina (36,6% una piscina Milanosport). Duomo 21 impianti, nessuno comunale.
- Limiti dei dati: 411 impianti in una sola fonte; classifiche per quartiere poco stabili tra fonti; il totale dipende dal raggio di unione dei punti; la classe "Milanosport" dal campo concessionario, non verificata sul sito.

## 83. Violenza contro le donne

- 2026-11-02 — Fase 1 e pagina (`violenza-donne/`, `docs/violenza-donne/`). Dettagli in `violenza-donne/NOTE.md`.
- Fonti: ISTAT chiamate al 1522 (2013-2025, solo per regione), ISTAT centri antiviolenza 2024, Regione Lombardia (CC0: albo dei centri e case rifugio; parola chiave giusta "antiviolenza"), ISTAT omicidi 2024 (solo nazionale). Comune: nessun dato.
- Numeri: chiamate valide al 1522 da 17.616 (2017) a 65.048 (2024); 2023→2024 +38,6% in Lombardia (Italia +25,8%); il 25 novembre 2024 684 chiamate contro una mediana di 173; centri antiviolenza 1,04 ogni 100.000 donne in Lombardia (Italia 1,21). Femminicidi per Lombardia o Milano non disponibili in forma aperta.
- Limiti dei dati: le chiamate misurano chi chiede aiuto, non quanta violenza c'è; regione ignota per il 34-44% delle chiamate; serie spezzata nel 2023 e nel 2025; nessun caso singolo, nome o indirizzo (case rifugio segrete).

## 84. Associazioni e terzo settore

- 2026-11-02 — Fase 1 e pagina (`terzo-settore/`, `docs/terzo-settore/`). Dettagli in `terzo-settore/NOTE.md`.
- Fonti: RUNTS, lista pubblica degli enti (registro pubblico per legge, licenza non indicata: pubblicati nome, sezione, anno e 5 per mille degli enti, mai i legali rappresentanti); Comune ds1332 (registro associazioni), ds562 (cooperative sociali), Regione ds606 (persone giuridiche); ISTAT censimento non profit 2011. Il RUNTS non ha indirizzo: niente quartieri dal RUNTS, la mappa usa gli elenchi minori, non sommabili.
- Numeri: 3.986 enti RUNTS con sede a Milano, 29,2 ogni 10.000 abitanti (Italia 26,2), 9ª su 18 grandi città; prima per "altri enti", ultima per APS; il RUNTS copre il 37% delle istituzioni non profit ISTAT della provincia (spiega la differenza con il BES).
- Limiti dei dati (trappole per il diario): la sigla provincia "NA" letta come dato mancante azzerava Napoli (corretto); la data RUNTS è l'iscrizione (36% nel 2022 per la trasmigrazione); ISTAT per comune solo 2011.

## 85. Imprese che nascono e muoiono

- 2026-11-02 — Fase 1 e pagina (`imprese/`, `docs/imprese/`). Dettagli in `imprese/NOTE.md`.
- Fonti: Movimprese (InfoCamere/Unioncamere) file annuali 2000-2025, archivio pubblico con citazione (il modulo "Scarica CSV" ha un reCAPTCHA: non usato); Camera di commercio Milano Monza Brianza Lodi, rapporti "Milano Produttiva" 2019-2026 (solo cifre citate); Comune ds691/ds1481 (CC BY). ISTAT ASIA per comune non ottenuto (esploradati ha smesso di rispondere).
- Numeri 2025 (provincia): 26.262 iscrizioni, 17.083 cessazioni senza le cancellazioni d'ufficio, saldo +9.179; 2ª provincia per crescita dopo Roma; società di capitali 57% delle nuove imprese (36% nel 2009).
- Limiti dei dati: iscrizione non vuol dire attività; le cancellazioni d'ufficio gonfiano le chiusure; 40% delle nuove senza settore; dal 2007 Monza e Brianza separata (grafico dal 2000 sommato).
- 2026-11-02 — **Temi, home di prova e pagine vicine**: `docs/temi.json` assegna le 87 pagine a 10 temi (clima, casa, persone, soldi, muoversi, servizi, sicurezza, cultura, politica, strumenti) con descrizione e un numero preso dalla pagina; `docs/prova-home/` è la bozza della home a tessere (dalla bozza 21), non collegata; `docs/menu.js` aggiunge in fondo a ogni pagina il blocco "Pagine vicine" dello stesso tema.
- 2026-11-02 — **Nuova home a tessere** (ok di Davide): la bozza `prova-home` diventa `docs/index.html`, divisa per i 10 temi di `docs/temi.json`, con ricerca e filtri. La vecchia lista passa a `docs/elenco/`, nel menu come "Elenco di tutte le pagine". Una pagina nuova va aggiunta a `menu.js`, `elenco/index.html`, `MENU_README.md` e **`temi.json`** (senza quest'ultimo non compare nella home).

## 86. Fonti e metodo

- 2026-11-02 — Pagina `docs/fonti/` (programma `fonti/scripts/pagina.py`, voluta da Davide): tutte le fonti di tutte le pagine con licenza, data e limiti, come lavoriamo, e 32 frasi sui dati che non esistono in forma aperta. 87 pagine, 305 righe pagina × editore, 50 editori (Comune di Milano in 66 pagine, OpenStreetMap 55, ISTAT 35). Estrazione automatica dalle pagine, corretta a mano su circa 45 pagine in `fonti/scripts/correzioni.json`; alcune righe restano approssimate (segnalate); 16 righe senza data.

## 87. Incroci tra tutti i dati

- 2026-11-02 — Studio esplorativo chiesto da Davide prima di fare nuove schede (`incroci-esplorativi/`, risultati e limiti in `RAPPORTO.md`). Nessuna pagina, nessun dato nuovo scaricato, `docs/` non toccato.
- Metodo: 70 quartieri con almeno 3.000 residenti, 11.439 coppie di variabili, correzione per le prove multiple, controlli per distanza dal Duomo, reddito, età e densità, permutazioni spaziali; serie mensili e annuali senza stagione, tendenza e Covid. Poi un secondo agente ha rifatto i calcoli da zero senza leggere le conclusioni (`verifica/`). Dove i giudizi divergono vale la tabella in testa al rapporto.
- Reggono: affluenza e mortalità (-0,68 a parità); il reddito per CAP descrive male San Siro, Giambellino e Rogoredo-Santa Giulia; la pioggia toglie moto dall'Area C (da -22% a -33%) e quasi non cambia le auto; le Olimpiadi raddoppiano le letture dall'estero, ma su poche voci; i municipi spiegano poco; la mappa del Covid 2020 per quartiere non si distingue dal caso.
- Ridimensionati: voto e laureati ("il reddito non conta" non si può dire), laureati del 1991, denunce da fine 2023 (solo maltrattamenti), Airbnb e aree gioco (il primo studio sbagliava sulla vicinanza). Riaperto come indizio: Airbnb e bambini 2019-2024. Morti al ricontrollo: famiglie piccole e sinistra, divario di lavoro e affluenza, notti in albergo e Linate.
- Difetti nei programmi segnati in testa al rapporto e non corretti: da sistemare prima di riusare quelle colonne.
- Confronti tra zone, non tra persone; correlazione non è causa. Nessuna scoperta su cittadinanza o comunità straniere: usate solo come controllo.

## 88. Oltre il reddito

- 2026-11-02 — Pagina `docs/oltre-il-reddito/` (programma `oltre-il-reddito/scripts/build.py`, dettagli in `oltre-il-reddito/NOTE.md`), scelta da Davide tra i risultati di `incroci-esplorativi/`.
- Numeri: 70 quartieri. Nel terzo con meno affluenza alla Camera 2022 16.913 morti 2022-2024 contro 15.661 attese (+8%), nel terzo con più affluenza 13.445 contro 14.665 (-8%); legame -0,80, a parità di reddito, età, distanza e densità -0,69. Un indice senza reddito, senza morti e senza affluenza segue la mortalità meglio del reddito (-0,61 contro -0,03; con le morti 2012-2019 -0,47 contro -0,29). Con 5.000 pesi casuali restano stabili solo Giambellino, San Siro e Rogoredo-Santa Giulia.
- Limiti dei dati: confronto tra zone, non tra persone; tenendo pari i laureati il legame va da -0,57 a -0,30 secondo la misura; residenze per anziani non note (Morivione segnato con cautela); indice in parte del 2011.
- Scelta rispetto ai primi calcoli: nella fascia di reddito più bassa i rapporti sono 1,11 e 1,02 sommando le morti; 1,15 e 0,98 sono la media semplice, indicata sotto il grafico.
- Avviso sul reddito per CAP aggiunto ai limiti dei dati di `speranza-vita`, `lavoro` (anche nel template), `voto-reddito`, `quartiere`, chiesto da Davide.
- Davide: le 100 pagine non hanno fretta, gli interessava capire cosa emerge dai dati.
- Pagina Fonti e metodo rigenerata con la pagina nuova: 88 pagine, 311 righe.

## 89. Hinterland

- 2026-11-02 — Pagina `docs/hinterland/` (programma `hinterland/scripts/build.py`, dettagli in `hinterland/NOTE.md`), chiesta da Davide con le aggiunte redditi, voto, età e metropolitana. Perimetro scelto da lui: 187 comuni, 132 della Città metropolitana senza Milano e 55 di Monza e Brianza, visibili anche separati.
- Numeri: 2.773.644 residenti contro 1.362.863 a Milano (1/1/2026, stima); dal 2001 hinterland +13,2%, Milano +8,5%. Stranieri 316.894 contro 267.986, ma 11,4 contro 19,7 su 100. Over 65 nel 2002 15,9% contro 22,9%, sorpasso nel 2021, nel 2026 24,1% contro 22,7%. Reddito medio 2024 29.278 contro 40.316 euro, sopra Milano solo Basiglio e Cusago. Dal 2015 nell'hinterland i morti superano i nati. Pendolari verso Milano 341.731 (stima 2021), 338.646 nel 1991. Sinistra e centrosinistra nei 40 comuni con il PCI sopra il 45% nel 1976: 64% nel 1976, 27% nel 2022; resto dell'hinterland 48% e 25%.
- Metropolitana: 12 comuni con fermata; crescita sopra il confronto in 8 casi su 12, con San Donato 7 su 13: nessuna differenza chiara, scritto sulla pagina.
- Scelte del coordinatore dopo il ricontrollo: PCI riportato in Sinistra (l'agente lo aveva messo in Centrosinistra, contro la scelta di Davide); età allungata al 2002 con la ricostruzione ISTAT già in `redditi/raw/istat_pop/`; fermate ricontrollate sui confini ISTAT più precisi; tolte dalla pagina le scritte interne.
- Limiti dei dati: ricalcolo ISTAT 2020-2021 (Milano -27.193 e -23.365 persone), che coincide con il primo anno del sorpasso sull'età; pendolari 2021 da modello; matrice ISTAT dei trasferimenti tra comuni non ottenuta (nessuna risposta in 90 s); nazionalità per comune non disponibili come file; licenza Eligendo non indicata, online solo percentuali per famiglia.

## 90. Telefoni pubblici

- 2026-11-02 — Pagina `docs/telefoni-pubblici/` (programmi in `telefoni-pubblici/scripts/`, dettagli in `telefoni-pubblici/NOTE.md`), chiesta da Davide come pagina piccola.
- Numeri: elenco TIM al 1/7/2026, Milano 627 telefoni (624 attivi, 3 in rimozione; 444 in strada, 68 in locali o negozi, 115 altro), Italia 10.002. Tra i 12 comuni più popolosi Milano è seconda in assoluto (Roma 772) e per abitante (4,6 ogni 10.000; Firenze 5,3). OpenStreetMap: 273 punti, 142 con data di controllo.
- Fonti: TIM `cabine01072026.json`, il file pubblico caricato dalla pagina Trova Telefono; OpenStreetMap (ODbL); ISTAT stima 1/1/2026; Il Giorno e Il Post per la storia.
- Licenza: le note legali TIM vietano di ripubblicare senza consenso scritto, quindi online solo conteggi e nessun indirizzo. Il programma si ferma se trova una via TIM nei file pubblicati; ricontrollo separato del coordinatore con esito zero.
- Ricontrollo del coordinatore dai file originali: conteggi TIM, abitanti e rapporti tornano. Corretto il testo dell'agente, che diceva che non esistono dati sulle chiamate: Il Post riporta il dato nazionale AGCOM, 277 chiamate l'anno per postazione nel 2019 e 118 nel 2021. Corretta anche la frase sul confronto OSM-TIM: non è vietato, semplicemente non è stato fatto.
- Limiti dei dati: "attivo" è lo stato dichiarato da TIM; niente chiamate per Milano; 468 cabine del progetto e 627 dell'elenco non si spiegano insieme; 78 righe con indirizzo ripetuto non verificate; una sola data; il campo ACCESSO non è spiegato nel file, la lettura è nostra.

## 91. Tasse

- 2026-11-03 — Pagina `docs/tasse/` (programmi in `tasse/scripts/`, dettagli in `tasse/NOTE.md`), chiesta da Davide: incassi del Comune, quanto paga un milanese, IRPEF allo Stato, chi non paga; Milano sempre al centro, altre sei città solo come confronto.
- Numeri: 2025 accertati 1.445 milioni (IMU 777, TARI 304, addizionale 250, soggiorno 114), 37,4% delle entrate correnti. Cassa per abitante, media 2019-2025, senza Fondo di solidarietà e compartecipazioni: Milano 965, Roma 904, Firenze 861, Bologna 845, Genova 766, Torino 712, Napoli 504. IRPEF 2024: 10,56 miliardi, 10.036 euro per contribuente; addizionale dovuta 275,9 milioni, 2,6 euro ogni 100 di IRPEF. Residui del titolo 1 a fine 2025: 715 milioni, 340,5 dell'anno e 374,5 di anni prima.
- Ricontrollo del coordinatore dai file originali: IRPEF e classi (MEF), confronto di cassa (SIOPE), residui, accertati e incassi nel parere dei revisori 2025, aliquote IMU nel prospetto ministeriale, tariffe di soggiorno e TARI negli articoli: tornano.
- Correzioni del coordinatore al testo dell'agente: gli esempi TARI comprendono la TEFA (l'articolo lo dice, la pagina diceva di non saperlo); tolta la frase "non sono tutti evasori" e spiegato che 156 milioni dei residui sono addizionale che arriva l'anno dopo; gli stralci non vanno attribuiti alle tasse, i revisori non dicono di quali entrate siano; soggiorno "quasi il doppio", non il doppio; scritta la dipendenza del confronto dal Fondo di solidarietà (contandolo Milano 977 e dietro Firenze, Genova e Roma); ordine della pagina con la scoperta prima del glossario.
- Limiti dei dati: l'evasione vera non è misurata e non è stimata; arretrati per tributo solo 2016-2018 e 2024-2025; Ministero senza licenza dichiarata, online solo numeri aggregati citati; addizionale 0,8% con soglia 23.000 e tariffa TARI da fonti indirette, perché le pagine di servizio del Comune rispondono 403 ai programmi (non aggirato); tariffe di soggiorno da aprile 2026 da una sola fonte; confronto degli arretrati tra città non alla pari; IMU e Fondo di solidarietà non verificati per le altre città.

## 92. Il respiro di Milano

- 2026-11-03 — Pagina `docs/vibrazioni/` (programmi in `vibrazioni/scripts/`, dettagli in `vibrazioni/NOTE.md`), chiesta da Davide dopo la domanda "signit su Milano": capire la città dai segnali. Il sismografo INGV di Milano (IV.MILN, CC BY 4.0) mostra il ritmo della città. La chat CLOUD citata da Davide non è leggibile da qui; il senso di "signit" è stato confermato con lui.
- Numeri: settimana di lockdown, ore 8-19 feriali, 442 contro 604 di marzo 2019 (-27%) e 588 di febbraio 2020 (-25%); notte -23% su entrambe. Ferragosto 2019: 402, come una domenica (418); feriali di quella settimana 490. San Siro, tre partite: differenze tra -3% e +5% dalle 21 alle 23, gol che non spiccano.
- Ricontrollo del coordinatore: `pagina.json` confrontato con le uscite dei programmi di analisi. Partite e gol su Wikipedia in inglese, serate di confronto contro i calendari di Inter e Milan.
- Correzioni: la serata del 3/5/2023, scelta a memoria come senza partita, aveva Milan-Cremonese a San Siro ed è stata scartata. I link alle partite puntano alle pagine davvero lette. Aggiunta la spiegazione dei valori più alti a Capodanno.
- Limiti dei dati: salto di livello quasi triplo tra marzo e dicembre 2021, causa non verificata, prima e dopo non si confrontano; una sola stazione a circa 8,4 km da San Siro; non sappiamo quanto pesino traffico, metrò o altro; Ferragosto su un solo anno e confrontato con un'altra stagione; il calo notturno quasi uguale a quello diurno non è spiegato; serate di confronto controllate solo per le partite di Inter e Milan.
- Valutate per "signit" e non fatte: aerei (adsb.lol: a chiamata solo il momento attuale o un singolo aereo, archivio circa 3,5 GB al giorno), rumore (2 sensori in 12 km), satelliti (da verificare). Scartate: webcam; radio, telefoni e Wi-Fi.

## 93. Quanta corrente, quanta acqua

- 2026-11-03 — Pagina `docs/consumi/` (programmi in `consumi/scripts/`, dettagli in `consumi/NOTE.md`), chiesta da Davide: consumi d'acqua e di elettricità, con il confronto tra corrente e caldo. Fonti: Comune di Milano ds1574 (corrente A2A al giorno, 2019-2020), ds1537, ds523, ds1571 (CC BY); ISTAT, serie Energia 2003-2024, tavole Ambiente urbano 2024, tavole dell'acqua 2018, 2020 e 2022 (CC BY 4.0); ARPA Lombardia, Milano Brera (CC0).
- Numeri: sopra circa 26 °C di massima la corrente sale di 0,78 GWh al giorno per grado (da 0,50 a 1,10), su 375 giorni feriali; con 35 °C o più la mediana è 28,4 GWh contro 18,5 dei giorni tra 20 e 25 °C (+54%). Lockdown 23-27/3/2020: 15,0 GWh, -20% su marzo 2019, -24% su febbraio 2020. Ferragosto 2019: 15,5 GWh. Elettricità 2015-2024: da 6.824 a 6.396 GWh, per abitante -7,8%; 3ª tra 14 grandi città. Acqua 2024: 358 litri erogati per abitante al giorno, 272 domestici, perdite 11,1% contro una mediana delle altre 13 città del 38%.
- Ricontrollo del coordinatore: rifatti da capo dai file originali, senza i programmi della pagina, somme, giorni, soglie e pendenze del modello, fasce, correlazione, kWh per abitante e città, acqua delle 14 città: tutto coincide. Letta la nota ISTAT sulla rottura 2014-2015. Il modello resta sensibile alla soglia: 0,62 GWh per grado da 24 °C, 1,04 da 28 °C, dentro l'intervallo dichiarato.
- Correzioni alla pagina dell'agente: "l'estate consuma più dell'inverno" valeva solo per il 2019 (luglio e gennaio 2020 quasi pari: 20,7 e 20,5), riscritta; "le due buche più larghe" era falsa per agosto (Pasqua 2019 è più bassa); "il lockdown comincia a fine febbraio" era sbagliata; tolta l'idea che i pendolari spieghino la parte domestica dell'acqua, perché quella cifra alta non è spiegata; "esiste" e "niente" sostituiti con "pubblica" e "non abbiamo trovato", dove non è dimostrato che un dato non esista.
- Limiti dei dati: corrente giornaliera solo 2019-2020; legame col caldo misurato, causa no (condizionatori solo ipotesi); A2A supera ISTAT del 6,6% e del 4,8% senza spiegazione nelle note; salto ISTAT 2009-2010 di Milano (elettricità -13%, gas +41%) non spiegato, serie mostrata dal 2015; definizioni dell'acqua nei quattro anni date per uguali, non verificate riga per riga; 16/4/2020 isolato e non spiegato; niente ore e niente quartieri.
- Non fatto: Terna non provata fino in fondo (centro download non scaricato, l'accesso automatico sembra chiedere un'iscrizione); vecchie edizioni ISTAT 2010-2011 non lette; certificati energetici ds604 non aperti, ds623 senza indirizzo.
- Le organizzazioni di volontariato, chieste da Davide nella stessa conversazione, sono già nella pagina del terzo settore (RUNTS, 560 a Milano): nessuna modifica.
- 2026-11-04 — Pulizia della pagina, chiesta da Davide: testo visibile da 20.730 a 7.288 caratteri (-65%), tabelle, metodo e dettagli dei limiti in sezioni chiuse. Aggiunte chieste con un click: gas e freddo, settori dal 2000, lampade a LED.
- Gas (Comune ds1573, CC BY): sotto circa 19 °C di media il gas sale di circa 443.000 Smc per grado in meno (da 407.000 a 474.000), 507 feriali. A2A supera ISTAT del 14,2% e del 15,0% senza spiegazione.
- Settori (Terna, centro download, licenza non indicata: solo somme annue con citazione, file in `consumi/raw/terna/` non pubblicato): Milano più Monza e Brianza, perché Terna le separa dal 2010. Totale 19.448 GWh nel 2000, massimo 21.977 nel 2008, 20.182 nel 2024. Le categorie cambiano tra 2018 e 2019: rottura dedotta dai dati, il comunicato di Terna del 5/1/2021 non indica l'anno.
- Lampade (Comune ds1576, CC BY): LED da 0 nel 2013 a 151.409 nel 2020, il 99% di 152.966. Nessuna frase sull'energia risparmiata.
- Correzione: la pagina diceva che per Terna sembrava servire un'iscrizione. Il centro download è aperto, verificato il 4/11/2026: ogni 15 minuti per zone, non per Milano. Il limite è stato riscritto.
- Ricontrollo del coordinatore: rifatti dai file originali somme del gas, soglia e pendenza, settori e lampade, tutto coincide; pagina riletta intera.
- Ricerca senza esito: l'acqua di Milano non è nei due file ISTAT più recenti (GMA 2025 e 2026); dei rapporti di MM, A2A e Unareti visti solo estratti di ricerca, cifre sparse. Non letti per intero.
- Terzo settore: nessuna modifica, scelta di Davide.

## 94. Impianti sportivi: prova sulle palestre private

- 2026-11-04 — Chiesta da Davide. `sport/scripts/prova_catene.py`: 41 sedi di 5 catene dai loro siti contro OpenStreetMap e la pagina: 31 trovate (76%). Vale solo per le catene; nessun elenco per le indipendenti. Aggiunta una riga nei limiti di `docs/sport/`; numeri della pagina non toccati. Dettagli in `sport/NOTE.md`.

## 95. La Scala: serata per serata dalle locandine

- 2026-11-04/05 — Davide ha scaricato con un suo strumento l'archivio delle locandine (17.340 immagini, 26/12/1943-17/7/2026) in `Downloads\Scala_Locandine_Archivio`. I programmi di scarico sono suoi, non li ho lanciati né modificati. Quella zona del sito è vietata ai programmi da robots.txt; termini d'uso non letti. Glielo ho detto. Sua scelta sul testo pubblico: "Dal 1943 usiamo le locandine dell'archivio storico del teatro; le immagini non sono ripubblicate", senza nominare il divieto. Immagini e nomi dei file non sono online.
- Regola di Davide: per il 1944-2023 le locandine sostituiscono tutte le altre fonti; dal 2024 restano i dati del sito della Scala (sulle locandine i concerti recenti mancano). Tutto nella pagina `docs/scala/`, niente pagina nuova.
- Programmi: `scala/scripts/locandine_*` (conta, ocr, titoli_ocr, lavori, persone, excel, pagina). Lettura col motore di Windows, ingrandita 3 volte. Dettagli in `scala/NOTE.md`. Risultati in `scala/locandine/`, non tracciati.
- Numeri, ricontati dai nomi dei file senza passare dai programmi: 17.340 file, 17.282 recite, 16.943 date e ore, 14.757 giorni, 2.896 recite prima delle 18. Serate "circa 17.000".
- Controlli: 428 date su 459 di altre fonti hanno la locandina quel giorno (93%). Direttori su 326 confronti: 248 giusti, 15 sbagliati, 63 non letti. Prezzi a vista: 11 giusti su 14. Interpreti solo da un elenco scelto, come minimo; controllo: Callas su 112 locandine, tutte 1950-1961.
- Limiti trovati: 6 locandine del 7 dicembre mancano su 75 dal 1951; 7 aperture senza locandina restano con le altre fonti; il catalogo a volte accoppia scheda e immagine sbagliate (58 scartate); una sigla può valere lavori diversi (MANO, ANNA, CAMP, ORFE, SERV: regole in `scala/scripts/locandine_regole_fogli.csv`); i compositori dei balletti della lettura automatica erano sbagliati (Romeo e Giulietta a Puccini): tabella a mano in `locandine_pagina.py`, fuori da lì vuoti. Prime assolute: 13 aggiunte a mano, tra quelle lette, da ricordo verificabile ma non controllate una per una su una fonte.
- Corretta anche la frase in `docs/scala/prime/` che diceva che l'archivio non era stato usato. Riscritte dall'agente: note del grafico, buchi C e D, testo della ricerca.
- 2026-11-05 — Davide nota che la danza premia chi balla adesso. Verificato: lette tutte le 17.340 locandine, nessun errore; i fogli recenti non elencano più nomi di quelli vecchi (mediana 21-31 per decennio) e solo pochi danno più interpreti con le date (111 fogli di balletto su 3.646, quasi tutti dal 1990). Le cause vere: l'elenco scelto trascurava i danzatori storici, Perugini e Majocchi erano segnati come cantanti, e negli anni 2010 ci sono 672 recite di balletto contro 207 negli anni '50. Elenco allargato a 62 nomi di danza, classifica decennio per decennio in testa, quella unica in una parte chiusa. Il numero resta "locandine col nome", non serate in scena.
- 2026-11-05 — Davide nota il doppione CO2. Erano tre righe: CO2 da locandina, CO<sub>2</sub> da Wikipedia, An Inconvenient Truth da Wikidata. Resta una sola, CO2.
- 2026-11-05 — Davide dubita del conteggio di Carla Fracci. Controllato: il programma non legge sempre il nome (Giselle del 25/7/1981 lo riporta, la lettura no) e cercava nome e cognome su una riga sola. Ora anche su due righe vicine e sui fogli "altro": da 271 a 286, cognome presente su circa 340 fogli di balletto. Resta sotto i fissi della compagnia perché si contano i fogli col nome, in qualsiasi ruolo, non i ruoli principali.
- 2026-11-05 — Chiesti da Davide: prezzi dell'opera in euro 2025, serie anche in euro, biglietto meno caro. La lettura automatica non regge (colonne spezzate sui fogli vecchi, cifre piccole su quelli recenti: resta in `locandine/prezzi5x_testo*.jsonl`, non usata). Letti a vista: 177 righe 1944-2001 e 134 dal 2002, in `scala/scripts/locandine_prezzi_lire_letti.csv` e `locandine_prezzi_euro_letti.csv`. Coefficienti ISTAT 1861-2025 in `scala/raw/istat_moneta/`, non pubblicati; 1996 = 1,718, coincide col FOI già usato in altre pagine. Valore dell'anno: mediana del campione. La serie è un campione piccolo: nessuna frase sul singolo anno.
- 2026-11-05 — Ruoli principali, chiesti da Davide dopo il dubbio su Fracci. Prima prova su righe: circa 1 errore su 4, colonne mescolate. Seconda: rilettura di 5.054 fogli con la posizione di ogni parola (`locandine_ocr.ps1 -Parole`), `scala/scripts/locandine_ruoli2.py`, personaggi di 42 titoli in `locandine_ruoli.py`, solo nomi sulla stessa fila. Controllo a occhio delle righe lette su 40 casi nuovi: 1 persona sbagliata, per un'unione di nomi simili poi corretta (Armiato, Barbato), 1 dubbio; qualche nome storpiato. Ruolo letto su 2.670 fogli su 5.054: i numeri sono un minimo, titoli rari esclusi. Fracci prima nella danza (83), in testa negli anni '60-'70.
- 2026-11-05 — Davide nota che i concerti non hanno autori: il catalogo dà un brano solo. `scala/scripts/locandine_concerti.py`: cognomi di un elenco di compositori cercati sul programma delle locandine. Visti a occhio 8 fogli: trovati giusti, in 3 ne manca qualcuno. Tolti i falsi trovati (nono concerto, Gabriele, Conservatorio G. Verdi). Nella ricerca per data e in una classifica.
- 2026-11-05 — Costo della Prima, chiesto da Davide. Locandine: prezzo solo 1970, 1972, 1977, 1978. Stampa: 2011, 2023, 2024, 2025 da pagine aperte; 2019, 2021, 2022, 2026 di seconda mano o incerti, segnati come da confermare. Mancano 1979-2010, 2012-2018, 2020: archivi dei giornali chiusi, non aggirati. Fonti in `scala/locandine/prezzi_prima_stampa.csv`.
- 2026-11-05 — Appalti: nuova sezione "Quanti appalti senza gara", Comune di Milano, chiesta da Davide dopo aver visto dovevannoinostrisoldi.com. `appalti/scripts/diretti_comune.py`, dettagli in `appalti/NOTE.md`. Ricontrollo del coordinatore con una query separata sul database ANAC: quote 2019-2025 da 5.000 euro su numero e valore coincidono. Il titolo diceva "pochi euro": erano 109 milioni nel 2025, riscritto. Nella quota sul valore 2021 e 2022 restano fuori due importi anomali da 2,4 miliardi.
- 2026-11-05 — Fonti: nuova sezione "Stato delle fonti", chiesta da Davide, separa se il link risponde e a quando risale il dato. `fonti/scripts/stato.py`, si lancia a mano: 157 link, 140 rispondono, 4 no, 4 rifiutano i programmi, 9 non controllati per il robots.txt; 189 righe citano solo il nome del sito. "Dato aggiornato a" solo se scritto: 116 dataset del Comune e 23 righe da `fonti/scripts/periodi.json`, il resto "non indicato". Controllato su una sola data: un 200 non garantisce che il dato ci sia ancora. Conti ricontrollati sul file dati, dettagli in `fonti/NOTE.md`.
- 2026-11-05 — Fonti: tolta la frase "niente blocchi aggirati", non più vera con le locandine della Scala. Scelta di Davide, che ora scrive solo "niente registrazioni".
- 2026-11-05 — Morti: griglia anno per settimana come primo grafico, scelta da Davide tra le bozze. Metodo del normale invariato. Ricontrollo del coordinatore dal file di partenza: 3/4/2020 137 morti e 39 attesi, settimana 839 e 274, estate 2022 +15,2%, estate 2024 -4,1%: coincidono. Attenzione: `attesi_A` dà numeri diversi, la pagina usa `attesi_B`.
- 2026-11-05 — Il tuo quartiere: strisce con il punto per i 42 indicatori, scelta di Davide tra le bozze. Componente riusabile `docs/strisce.js`. L'agente ha controllato tutti i valori di 4 quartieri contro `schede.json`; il coordinatore in anteprima ha visto mappa e scheda, non le strisce, e nessun telefono vero.
- 2026-11-05 — Menu: stesse voci, in più un filtro per temi e un campo di ricerca, chiesti da Davide (il menu non aveva una ricerca per testo). `docs/menu.js`, dettagli in `docs/MENU_README.md`.
- 2026-11-05 — Il tuo quartiere, osservazioni di Davide: "Città: Egitto" non si capiva, ora "In tutta Milano: Egitto"; il punto vuoto si leggeva poco, ora i due punti sono pieni con gli stessi colori della mappa (`colA`, `colB` in `docs/strisce.js`). I numeri tagliati nella sua schermata non sono un difetto: a 1.255 px nessun elemento esce dalla pagina.
- 2026-11-05 — Un viaggio in tram: pagina rifatta, scelta di Davide "A più B" tra le idee di Fable (`_idee/viaggio_in_tram.md`). Schema verticale della linea con barra e mediana, più "Prossima fermata" a tutto schermo; mappa e salti in fondo, a richiesta. Dati invariati. Colori di tram (arancione) e filobus (nero) scelti dall'agente, da far vedere a Davide. Controlli del coordinatore: 278 fermate su 283 nella zona dei prezzi indicata (le altre 5 cadono sul bordo o fuori dalle zone disegnate, non corrette); tolta la parola "filone" dalle fonti; punto "prima" pieno invece che vuoto. Provato a 375 px in finestra, non su un telefono vero. "filone" resta visibile su una ventina di altre pagine: da togliere dopo le correzioni della review.
- 2026-11-05 — Elezioni: striscia di 100 tessere per le 13 comunali 1964-2021, bozza approvata da Davide. Dati in `docs/elezioni/data/comunali_blocchi.json` da `elezioni/scripts/50_comunali_blocchi.py`; tessere ricalcolate e uguali alla pagina per tutte le 13 elezioni.
- 2026-11-05 — Derby: torri delle vittorie per decennio, scelta di Davide al posto dei gol per minuto (statistica giudicata inutile). I 246 derby della pagina sono 244 ufficiali più 2 onorari del 1944. Controllati 3 decenni contro la tabella.
- 2026-11-05 — Bozze: scartate griglia Scala (illeggibile) e respiro in 24 ore (brutta); voto e reddito illeggibile, in attesa di decisione. INVALSI per scuola o quartiere non è aperto: si prova coi campioni nazionali e coi rapporti di autovalutazione.
- 2026-11-05 — Scuole: quadrante alunni contro bambini residenti, approvato da Davide (31 quartieri sotto la linea, 32 sopra, ricalcolato dai file). Cinema spariti: una linea per sala, 178 sale più 21 senza anno di apertura. Coordinatore: guardati entrambi al computer; a 375 px misure dell'agente, in Scuole i caratteri del quadrante sono piccoli. In `cinema-spariti` il file pulito ha 203 righe contro 199 della pagina: differenza non indagata.
- 2026-11-05 — Voto e reddito: Davide contesta "Centro non presente nel 2016". Verificato: nessuna lista contata come Centro nelle comunali 2016 e nel 2021 solo due liste minuscole; i Riformisti stanno nel Centrosinistra nel 2021. La somma Centrosinistra più Centro non crolla nel 2022: la frase "ha cambiato partito" è da ricontrollare.
- 2026-11-05 — Correzioni della review indipendente, scelta di Davide "tutti gli errori sicuri": 19 correzioni, elenco e prove in `_idee/review_correzioni.md`. Scala: 47 date di prime corrette, prime da 541 a 506 righe. Numeri allineati in Quartieri che cambiano, Violenza politica, Home, Morti, Permettersi, Carceri; Temperature e Area C ripulite da note di lavoro e percorsi. Derby: dati fermi all'8 marzo 2026, manca il derby del 31 ottobre 2026; rilanciare `derby/scripts/pagina_dati.py` cancellerebbe il grafico dei decenni, che non è nel modello. Non provate a 375 px le pagine cambiate, tranne Consumi.
- 2026-11-05 — Tolta la parola "filone" dal testo pubblico su 42 file, con un programma: nelle pagine diventa "pagina", nella tabella delle liste "linea PCI". Corretti anche i programmi che scrivono quel testo. Fonti rigenerata: 93 pagine, 345 righe di fonte, 63 editori. Restano commenti interni ai programmi, non pubblici.
- 2026-11-05 — Voto e reddito: grafico a tre linee (Centrosinistra, Centro, somma) in cima alla pagina, scelta di Davide dopo la sua obiezione sul "Centro non presente nel 2016". Tolta la frase "ha cambiato partito": il vantaggio di Centrosinistra e Centro nelle zone ricche resta dopo il 2022 (+15,3, +22,7, +13,1) e parte del passaggio dipende da come sono contate le liste (I Riformisti nel Centrosinistra nel 2021, Azione-Italia Viva e +Europa nel Centro nel 2022). Coordinatore: guardato al computer, somme uguali al calcolo fatto a parte. Bottoni e selettori esistenti non provati uno per uno.
- 2026-11-05 — La Scala: quattro grafici nuovi approvati da Davide: forbice dei prezzi (discreta), ora d'inizio (ridotta), repertorio, compositori. Scartata la griglia dei giorni. Dati in `docs/scala/data/grafici.json` da `scala/scripts/pagina_grafici.py`. Spiegata la differenza tra 406 opere (anche i lavori in seconda posizione, solo locandine) e 381 (titolo principale, locandine più sito); Turandot 133 più 3 in seconda posizione dà il 136 della tabella. Il conto rifatto con i lavori in più dà 414, non 406: scarto di 8 non spiegato, forse nomi uniti dal programma. Coordinatore: guardati a 375 px sipario, forbice e repertorio, al computer i compositori.
- 2026-11-05 — Derby: aggiunta la partita del 31 ottobre 2026 (Milan-Inter 3-1, due fonti ufficiali e Il Post coincidono), ora 247 derby, 91-71-85; il grafico dei decenni è nel modello e non si perde più. D247 è a mano in `derby/pulito/`: vedi `derby/NOTE.md`. Il tuo quartiere: "nove segnali", parole attaccate, "0 · 24°" tolto dalla tabella. Restano "a pari con altri 64" nelle strisce e "sette segnali" in una nota di `schede.json`. Area C: anello pronto sul PC, non pubblicato finché Davide non lo vede. −16% (feriali set-nov, 2024 su 2019, tutto il traffico) e −10% (feriali normali, 2023 su 2019, 40 varchi) sono due definizioni vere.
- 2026-11-05 — Area C: anello dei varchi pubblicato, Davide lo ha visto in immagine da telefono e ha detto sì; schema a distanza uguale, non mappa. Tolti dal testo quattro nomi di file. INVALSI e alunni stranieri: prova in `_idee/invalsi_stranieri.md`. Campioni nazionali: in Lombardia classi con più stranieri circa −2 punti ogni 10 di quota, ma dentro la stessa scuola il segnale è compatibile con zero (Nord, 1.077 classi). Niente dato per Milano. Attenzione: l'agente ha fatto circa 50 richieste al portale SNV, il cui robots.txt risponde 503, e Scuola in Chiaro dà 403 sul robots al nostro User-Agent: nessun blocco aggirato, ma la raccolta di tutti gli istituti non si fa senza decisione di Davide e senza leggere la licenza.
- 2026-11-05 — Programmi: tolti dai programmi di scaricamento lo User-Agent che imitava un browser e l'indirizzo email di Davide, ora `milano-in-dati/1.0`. I programmi vecchi non sono stati rilanciati: se un sito rifiuta il nuovo nome, va detto, non aggirato. Nella storia di git del repo pubblico l'email resta in 30 commit: decisione di Davide.
- 2026-11-05 — Voto e reddito rifatta con due linee, Centrosinistra e Centrodestra, scelta di Davide ("non Centro ma Centrodestra", "poco chiara"): esempio vero in cima (Comunali 2021, 58,1% contro 43,3%), nota sulle liste. Il +10,3 del 2018 viene da 10,25 arrotondato come il resto della pagina. Comunità: classifica 1999-2025. Benessere: 55 indicatori su 67 tra le 107 province, parte dal tema Salute. Quanto si vive: quartieri in fila con il margine di errore, nomi per intero. Coordinatore: guardate tutte a 375 px in immagine, nessuno scorrimento orizzontale, nessun errore; su telefono vero no. Fonti da rifare al prossimo giro.
- 2026-11-05 — Omicidi: pagina nuova, chiesta da Davide ("numeri nel tempo", niente nomi né casi). Area milanese 1983-2024, comune 2004-2024, ISTAT; 18 numeri ricontrollati da un programma separato. −82% è calcolato sui tassi mostrati (0,41 su 2,24); sui valori esatti −81,5%. Note in `omicidi/NOTE.md`. Scuole: punti stranieri per quartiere e grafico INVALSI con i campioni nazionali (Lombardia e Nord, non Milano). Tibaldi: unica elementare, paritaria. Quartiere ideale: 4 errori corretti, 10 servizi in un menu, compresi parcheggi (stima) e palestre; `quartiere-ideale/scripts/servizi.py`. Raccolta INVALSI degli istituti dal portale SNV, decisione esplicita di Davide: 135 istituti, 71 con punteggi, solo sul PC, ignorati da git; robots illeggibile, nessuna licenza del portale: non pubblicati. Fonti rigenerata.
- 2026-11-05 — Pagine nuove scelte da Davide tra le bozze di Fable: Il tuo giorno a Milano (riusa i dati del sito, link con la data) e Quante volte Milano ha tremato (INGV DBMI15, CC BY 4.0). Corretti rispetto alle bozze: anni 1800 e 1900 non bisestili nelle temperature, sigle dei gradi. In programma dopo l'azzeramento: Indovina il quartiere, Attesa alla fermata, Chilometri dal Duomo.
- 2026-11-05 — Scuole: grafico a due assi degli istituti statali con punteggi e nomi (53-57 per vista), decisione esplicita di Davide ("i nomi devono comparire"), licenza del portale segnalata come non esplicita in pagina. Abbinamenti nome-codice-punteggio riletti dall'agente sulle 167 righe, 0 errori; quota stranieri non riletta in modo indipendente. Coordinatore: corretta una frase che dava "circa 3 punti" dal conto aritmetico, numero valido sulla scala INVALSI ma non sui punti percentuali della 5ª primaria: ora la frase non dà la cifra. Metrò: schema a 45° del 2025 in pagina (`metro/scripts/schema45.py`), dato 2025 da Wikipedia non verificato sull'originale tranne M4.
- 2026-11-05 — Mappe: la rotella del mouse ora fa scorrere la pagina invece di fare zoom, su 56 pagine, scelta di Davide; zoom con i tasti e le dita. Provato con un programma su tutte le 56: la pagina scorre, nessun errore. Davide ha deciso di lasciare la sua email nella vecchia storia di git.
- 2026-11-05 — Il tuo quartiere: nelle strisce, con valore zero, niente posto a pari merito (scelta di Davide).
- 2026-11-05 — Verde: barre larghe quanto gli abitanti in "I 9 metri quadri", scelta di Davide. 64 barre, 44 quartieri sotto i 9 m², controllati sul file. Provato a 375 px e al computer con misure; il tocco no.
- 2026-11-05 — Quartiere ideale: profili pronti (Famiglia, Studente, Pensionato, Cane, Senza auto) e budget come filtro, approvati da Davide sulle immagini. 650 € lasciano 17 quartieri su 70, 900 € 54. Pesi scelti dall'agente, dichiarati come scelte nostre. Coordinatore: guardata la mappa col budget a 375 px; il tratteggio si vede poco. Sette pagine: primo grafico più in alto (Beni culturali 1.137 px; Terzo settore, Consiglio, Fondi quartieri, Reati in città, Case popolari, Amministratori tra 1.644 e 2.541, perché il blocco in alto è già lungo). Provate con misure a 375 px; l'ordine nuovo non è stato riletto a occhio.
- 2026-11-05 — Prezzi delle case: tre grafici nuovi scelti da Davide al posto delle linee per zona: torri +17% al netto dell'inflazione e +67% in euro dell'epoca, classifica di 42 zone, anni di affitto per fascia. Numeri controllati sui file; tolta dalla bozza la frase "due terzi inflazione" (i conti danno circa tre quarti). Resta visibile in "Come è fatto" il nome di un programma, come in altre pagine: da togliere in un giro apposito.
- 2026-11-05 — Pagine nuove scelte da Davide: Indovina il quartiere, Quanto aspetti alla fermata (GTFS ds929, un martedì tipo), Milano per chilometri dal Duomo. Il "tutta Milano 15.150" della bozza era la mediana dei quartieri: ora ogni indizio dice quale riferimento usa. Valori ricontrollati dall'agente, immagini a 375 px guardate dal coordinatore; telefono vero no.
- 2026-11-05 — Tolti dal testo visibile di 50 pagine i nomi di programmi e i percorsi interni, scelta di Davide, anche nei modelli e programmi che le generano. Controllo finale su tutte le pagine: 0 casi, 0 errori; controllo sul diff: nessun numero nuovo. Fonti: aggiunto INGV come editore, ora Milano trema è letta; restano senza fonti proprie Il tuo quartiere e Quartiere ideale, per scelta.
- 2026-11-05 — Giro su tutte le 102 pagine online a 375 px: nessun errore, nessun file mancante, nessuno scorrimento orizzontale, nessuna parola vietata (il "Claude" trovato sono nomi propri nei dati, non verificato uno per uno). Stato delle fonti rifatto: una prima corsa dava 15 siti "non trovati" per un problema di rete del PC, scartata; ora `fonti/scripts/stato.py` riprova prima di scriverlo. Il tuo quartiere: "nove segnali" anche nella nota del dato.
- 2026-11-05 — INVALSI istituti: i "71 su 135" non erano dati mancanti. I 71 sono 68 comprensivi più 3 istituti del primo ciclo; le 56 superiori hanno punteggi sul portale, ma la lettura non capiva le loro tabelle; 8 codici non hanno pagina (404). Corretta la frase in pagina; `scuole/scripts/invalsi_rav_superiori.py` le legge: solo righe per tipo di scuola, mai plessi o sezioni. Eduscopio: report tecnico letto, nessun dato per scuola né licenza nel documento.
- 2026-11-05 — Scuole: Setti Carraro e Longone ora nel grafico degli istituti con primaria e media: punteggi sotto MIVE01000P e MIVC01000Q, stranieri dai codici annessi (elementari dal Comune). Chiesto da Davide. Analisi per zone e tipi in `scuole/scripts/invalsi_analisi_milano.py`, non pubblicata.
- 2026-11-05 — Eduscopio: Davide ha chiesto di usarlo come sua scelta. Non raccolto: il robots.txt del sito vieta per nome i programmi di Anthropic (ClaudeBot, anthropic-ai, Claude-Web) e riserva i diritti in base alla direttiva 2019/790 (use=reference, ai-train=no); il sito prevede anche la creazione di un profilo. Lette solo home, robots e due file di codice una volta, poi cancellati; nessun dato di scuole.
- 2026-11-05 — INVALSI paritarie: 212 provate, circa 100 con punteggi, 69 del 2024/25, solo sul PC. Le pagine del portale riportano spesso righe di altri ordini dello stesso gestore: stesso punteggio su più codici, licei su pagine di elementari; il primo confronto per tipo (licei paritarie −10) era sbagliato per questo. Dopo il filtro i licei paritari sono circa alla pari. Non pubblicato. Davide ha rinunciato a Eduscopio.
- 2026-11-06 — Scuole: pubblicata l'analisi INVALSI per Milano, scelta di Davide ("pubblica in Scuole") invece delle bozze: quartieri (primo ciclo, punteggio e contesto simile), licei e superiori per tipo con i nomi, statali e paritarie con i limiti. Solo 2024/25: 49 superiori statali su 57 con pagina, circa 70 paritarie. Dati in `docs/scuole/data/invalsi_milano.json` da `scuole/scripts/invalsi_milano_pagina.py`. Coordinatore: guardate le immagini dei quartieri e del confronto; numeri chiave ricontrollati dall'agente sui file.
- 2026-11-06 — Storia nuova "Il centro cambia: più case senza residenti, più turisti", nove passi sui 10 quartieri entro 2 km dal Duomo, titolo scelto da Davide al posto di "Il centro si svuota" perché i residenti dal 2011 risalgono. Numeri ricalcolati dai file del sito da `bozze-grafici/genera_storia_centro.py --sito`. Il salto delle case senza residenti al 27% è in parte cambio di metodo del censimento, scritto in pagina.
- 2026-11-06 — Donne nelle vie: "Cerca la tua via" con l'anno di intitolazione dal registro dei civici ds634 (1.218 date vere su 4.030 vie, campione non casuale: scritto in pagina) e i nomi sulle mappe dal 1884 per le 36 vie del dataset ds2914 (progetto LetMi). Scelta di Davide dopo che nessuna fonte aperta più ampia è risultata utile (OSM, Wikidata, Wikipedia). Programma in `vie-storiche/scripts/pagina_vie_anno_nomi.py`, lanciato anche dal generatore della pagina.
- 2026-11-06 — Home, Case popolari: il numero «5.175 sfitti nel 2025 (8.350 nel 2021)» confrontava due definizioni diverse (dal 2022 ALER toglie dagli sfitti gli alloggi da vendere, valorizzare o demolire). Ora 7.735 vuoti nel 2025 contati come nel 2021, dal file della pagina. Tolto anche «quasi» davanti a 59.054. Trovato dalla storia sulle case sfitte (bozza).
- 2026-11-06 — Storia nuova "Le case vuote di Milano: quante, dove, e di che vuoto si parla", otto passi, chiesta e approvata da Davide. Tiene separati senza residenti (105.375, censimento 2023), case popolari vuote (8.420, marzo 2023) e case intere su Airbnb (22.309). Generata da `bozze-grafici/genera_storia_case.py --sito`, numeri dai file del sito.
- 2026-11-06 — Statue senza lapidi (scelta di Davide, dopo il controllo dei doppioni: 101 pagine, statue e targhe si sovrapponevano). `statue/scripts/pagina.py` toglie le 218 lapidi e targhe da conti, mappa, grafici e file pubblicati (opere da 777 a 559); la pagina manda a `targhe/`. La chiave `overlap` resta in pagina.json perché la legge `targhe/scripts/pagina.py`. Da sapere: la scheda di `quartiere/` ha ancora l'indicatore "statue, lapidi e murali per km²" calcolato prima; se si rigenera, da `docs/statue/data/per_nil.csv` usciranno numeri senza lapidi e va cambiata l'etichetta.
- 2026-11-06 — Rifiuti rifatta (pubblicata su richiesta di Davide, che manderà i ritocchi): 6 numeri in alto, 13 grafici di forme diverse, limiti/parole/come è fatto/file chiusi in fondo. Prima prova del nuovo schema delle pagine. Bozza in bozze-grafici/rifiuti-v2.html (non su git); la pagina non è generata da un programma, rifiuti/scripts/pagina.py prepara solo i dati.
- 2026-11-06 — Rifiuti, ritocchi di Davide: colori della home con precedenza ai 5 del metrò (Milano rosso M1, comuni intorno blu M4, umido verde M2, vetro/plastica giallo M3, altre viola M5); i 6 numeri in alto portano al loro grafico; la tabella 2010-2024 ha la variazione %; tolta la parte Covid (grafici messi da parte in bozze-grafici/covid_rifiuti_grafici.*) per la pagina nuova «L'anno del Covid»; al suo posto in alto il costo a testa al netto dell'inflazione (−25% dal 2011).
- 2026-11-06 — Barra in alto nuova su tutte le pagine (docs/menu.js), scelta da Davide: sempre visibile, Home nera, Il tuo quartiere, Quartiere ideale, Cerca (apre l'elenco con la ricerca anche nelle descrizioni di temi.json); sotto, i capitoli della pagina dove ce ne sono almeno 4 (88 pagine; non nelle storie, che hanno la loro barra) e la linea di lettura. Gli elementi sticky delle pagine con top vicino a 0 vengono spostati sotto la barra (attributo data-mid-top). Provata su 105 pagine a 375 e 320 px.
- 2026-11-06 — Pagina nuova «L'anno del Covid» (docs/anno-covid/, approvata da Davide): 6 numeri e 12 grafici dal 2020 di 14 pagine del sito, legge i dati delle altre pagine, nessun file suo; in menu, elenco, temi (Persone) e fonti. Rifiuti, altri ritocchi di Davide: i 6 numeri con 6 colori diversi (metrò + arancio), quadretti a fasce allineate con nome e chili in mezzo, i comuni intorno su due mappe colorate (differenziata e chili a testa, Milano rossa; confini da hinterland/data/comuni.geojson, dove Milano ha g=MILANO), inflazione a due linee con la fascia in mezzo al posto di colonne e punti; link a L'anno del Covid.
- 2026-11-06 — Aeroporti rifatta con le linee guida (bozza Sonnet, approvata da Davide, colori Malpensa rosso, Linate blu, Bergamo arancio): 9 numeri, tabelle diventate grafici, Covid tolto con link ad anno-covid. Corretto il numero degli aeroporti italiani nei dati (33-37 per anno, non 34-36).
- 2026-11-06 — Temperature rifatta con le linee guida (bozza Opus, approvata da Davide): 8 numeri, Un giorno a scelta con minima e massima di quel giorno in tutti gli anni (file piccoli docs/temperature/data/calendario/MM-DD.json da temperature/scripts/calendario.py), strisce, mappa mesi per decennio, gelate e notti tropicali, record per decennio; avviso 2008-2016 spostato vicino ai grafici e nei limiti; aggiunto il limite «Brera è in centro» e la data nell'indirizzo (#AAAA-MM-GG), approvati.
- 2026-11-06 — Musei rifatta con le linee guida (bozza Sonnet, approvata da Davide): 9 numeri, tabelle diventate grafici, Covid con link. Il grafico in euro di oggi legge l'indice dei prezzi da ../rifiuti/data/riepilogo.json (dipendenza da ricordare).
- 2026-11-06 — Imprese rifatta con le linee guida (bozza Sonnet, approvata da Davide): 9 numeri, niente tabelle e menu a tendina; corretto il testo: Milano è 2ª su 105 province per crescita (dietro Roma), non prima.
- 2026-11-06 — Consumi rifatta con le linee guida e i grafici creativi (bozza Sonnet, vista da Davide in anteprima: «bel grafico» il caldo, messo per primo): calendario di ogni giorno 2019-2020 con «scegli un giorno», cursore del caldo, orologio dell'anno, lampade da gialle a LED con cursore, acqua in gocce e bicchieri. Terna: solo somme annue.
- 2026-11-06 — Auto rifatta con le linee guida e i grafici creativi (bozza Sonnet, approvata da Davide in anteprima): parcheggio di 100 auto per classe Euro con cursore sugli anni, «scrivi il tuo comune» con mappa dei 133 comuni (file nuovo docs/auto/data/auto_comuni_provincia_2025.csv), dieci città a file di auto, classifica dei carburanti con i sorpassi.
- 2026-11-06 — Tasse rifatta con le linee guida e i grafici creativi (bozza Sonnet, approvata da Davide in anteprima dopo il rifacimento del grafico del reddito): 100 monete con cursore sugli anni, calcolatrice (addizionale, IRPEF stimata con gli scaglioni 2026 da fonti indirette, IMU seconda casa), fasce di reddito con persone e reddito su 100 e la fascia «TU». «Non incassato» sempre con «non è evasione».
- 2026-11-06 — Pagina nuova «Acqua e fogne» (docs/fogne/, nome scelto da Davide; lavoro in fogne-depurazione/, bozza Opus): viaggio dell'acqua 2020 (ISTAT + EEA, CC BY 4.0), Lambro come linea del metrò (ARPA, CC0), calendario delle piene del Seveso (ARPA, CC0), tariffe di fogna e depurazione MM e altre città (senza licenza: solo numeri citati). Scala ufficiale dei colori per la qualità dei fiumi, scelta da Davide. Il sito di MM risponde 403 ai programmi: non usato. Mancano dati aperti su età delle fogne, allagamenti, esondazioni ufficiali.
- 2026-11-06 — Temperature: su richiesta di Davide («prima per anno che per giorno») «Un giorno a scelta» spostato dopo i grafici per anno; con una data nell'indirizzo la pagina scorre alla scheda del giorno. Menu: i nomi dei capitoli si rileggono dopo il caricamento (prima «Il» restava senza l'anno).
- 2026-11-06 — Carceri rifatta con le linee guida e i grafici creativi (bozza Sonnet, approvata da Davide: «non mi entusiasma ma ok così pubblica»): tre carceri come edifici di quadretti con chi sta fuori dai posti e cursore sui mesi, cerca un carcere tra i 172 italiani, stranieri su 100, Beccaria in quadretti.
- 2026-11-06 — Violenza contro le donne rifatta con le linee guida e i grafici creativi (bozza Sonnet, numeri in alto ridotti a 6 su richiesta di Davide: tolti «senza regione nota» e «29 centri in provincia», che restano nei grafici): 1522 in evidenza e chiamabile, 100 quadretti dei motivi delle chiamate, calendario dei mesi, percorso chiamate-centri-case rifugio, 12 province lombarde.
- 2026-11-06 — Medici e farmacie rifatta con le linee guida e i grafici creativi (bozza Sonnet, approvata da Davide dopo due ritocchi: mappa vera dei quartieri al posto della griglia a tessere, 6 numeri in alto; tolto dai numeri «25 quartieri senza pediatra» perché l'elenco del Comune sembra incompleto): scrivi il tuo quartiere, medici che compiono 70 anni entro il 2031 a mattoncini, 100 omini per i minuti a piedi, mappa delle 422 farmacie.
- 2026-11-06 — Biblioteche rifatta con le linee guida e i grafici creativi (bozza Sonnet, approvata da Davide: «bene»): scaffale degli anni (libri e DVD), calendario dei mesi, 100 omini per età, pila dei 10 libri più prestati con cursore, mappa vera con le 25 biblioteche e scrivi il tuo quartiere. La mappa legge i confini da ../medici-farmacie/data/nil.geojson (dipendenza da ricordare).
- 2026-11-07 — Aria rifatta (bozza Sonnet, approvata da Davide: «molto bene»): calendario dei giorni per PM10 e ozono, scegli la centralina sulla mappa, giorni fuori legge a quadretti. Dati nuovi docs/aria/data/giorni.json da aria/scripts/giorni_calendario.py.
- 2026-11-07 — Alberi della città rifatta (bozza Sonnet, approvata da Davide): se gli alberi fossero 100, mappe dei quartieri per alberi e genere, scrivi la tua via o il tuo quartiere, monumentali.
- 2026-11-07 — Isola di calore (nuovo nome scelto da Davide, prima «Il quartiere più caldo») rifatta (bozza Sonnet, approvata): 24 ore città contro campagna, termometri a tubo, mappa dei quartieri per indice da satellite, scrivi il tuo quartiere. Link aggiornati in pioggia, quartiere, alberi, verde.
- 2026-11-07 — Pendolari rifatta (bozza Sonnet, approvata da Davide): frecce che sommano tutti i 490.000 pendolari, 100 omini per mezzo, scrivi il tuo comune.
- 2026-11-07 — Pollini rifatta (bozza Sonnet, approvata da Davide con «scegli il tuo polline» spostato prima dell'ambrosia): nastro dell'anno per 11 pollini, stagioni che si spostano, ambrosia a Novara.
- 2026-11-07 — Pioggia rifatta (bozza Sonnet, approvata da Davide dopo il rifacimento del grafico dei giorni di pioggia, prima «illeggibile»: ora una riga per decennio e un quadretto per settimana), scheda dell'anno, cascata dei giorni più forti, pluviometri che sbagliano, giorno a scelta. Dati nuovi in docs/pioggia/data/ da pioggia/scripts/dati_pagina_v2.py; serie giornaliera pubblicata come per Temperature.
- 2026-11-07 — Incroci e incidenti rifatta (bozza Sonnet, approvata da Davide dopo il rifacimento del grafico «chi si fa male»: pallini collegati 2010-2024 e 100 omini per i morti a piedi): i 20 incroci peggiori sulla mappa, scrivi il tuo incrocio, via o quartiere.
- 2026-11-07 — Menu a tendina su tutto il sito (docs/menu.js): ogni campo con datalist mostra l'elenco delle scelte al tocco, filtrato mentre si scrive (richiesta di Davide). Controllato che tutte le pagine rifatte e le anteprime abbiano i numeri in alto cliccabili verso il loro grafico; le pagine non ancora rifatte li avranno con il rifacimento.
- 2026-11-07 — Neve e nebbia rifatta e pubblicata (ritocchi di Davide: un solo grafico sull'asse del tempo, una colonna per inverno, medie per decennio).
- 2026-11-07 — Parchi e verde rifatta e pubblicata (ritocchi di Davide: i 100 milanesi come pallini sull'asse dei minuti a piedi, anche nella scheda del quartiere; nuovo docs/verde/data/minuti_parco_distribuzione.json).
- 2026-11-07 — Il metrò rifatto e pubblicato (ritocchi di Davide: tre numeri che cambiano con l'anno al posto delle barre, tolta la parte sulle stazioni dei treni).
- 2026-11-07 — BikeMi e bici rifatta e pubblicata (ritocco di Davide: tolta la parte sull'uso nel 2013).
- 2026-11-07 — Censimenti rifatta e pubblicata (ritocchi di Davide: Milano dal 1861 come linea semplice, famiglie in due barre 1991-2023).
- 2026-11-07 — Età e centenari rifatta e pubblicata (ritocchi di Davide: uomini blu e donne rosa #F06EAA, generazioni con il loro nome in linee, i coetanei spiegati a parole).
- 2026-11-07 — Nascite e mamme rifatta e pubblicata (ritocchi di Davide: blu e rosa solo per maschi e femmine, nuovo grafico dei nati per sesso, mamme italiane in verde acqua).
- 2026-11-07 — Quanto si vive rifatta e pubblicata (approvata da Davide: «ottimo»): la speranza di vita lungo la M3, mappa dei quartieri, scrivi il tuo quartiere; uomini blu e donne rosa.
- 2026-11-07 — Turisti rifatta e pubblicata (approvata da Davide: «top»): mappa per aree che conta tutti i turisti, barre italiani/stranieri, omini, calendario dei mesi, scrivi un paese.
- 2026-11-07 — Impianti sportivi rifatta e pubblicata (approvata da Davide): 100 milanesi a piedi da piscina e palestra, tre mappe, piscine solo per iscritti a parte (15 in più, 65% invece di 62%).
- 2026-11-07 — Voto e reddito rifatta e pubblicata (approvata da Davide): Centrosinistra e Centrodestra larghi (scelta di Davide), 38 CAP in fila con cursore sulle elezioni, mappe dei CAP, affluenza per reddito, scrivi il tuo CAP.
- 2026-11-07 — Chi arriva e chi lascia rifatta e pubblicata (ritocco di Davide: il saldo anno per anno in barre sopra e sotto lo zero, divise tra estero e resto d'Italia).
- 2026-11-07 — Le comunità rifatta e pubblicata (ritocco di Davide: mappa degli stranieri per quartiere prima delle comunità).
- 2026-11-07 — Quanto è divisa Milano rifatta e pubblicata (ritocco di Davide: spiegata meglio con l'esempio dei 100 stranieri, mappe «com'è oggi / come sarebbe», tolta una mappa dei redditi).
- 2026-11-07 — Oltre il reddito rifatta e pubblicata (ritocco di Davide: il grafico «più si vota, meno morti» per primo).
- 2026-11-07 — Scuole di domani rifatta e pubblicata (ritocco di Davide: la prova sul passato tolta dai grafici e messa nelle note).
- 2026-11-07 — Redditi rifatta e pubblicata (ritocchi di Davide: le città 2006-2024 come linee in euro di oggi con Milano rossa, la scala dei redditi con i gradini scritti a parole e persone/soldi spiegati). I confini dei CAP sono ricostruiti, detto in pagina.
- 2026-11-07 — Il lavoro per quartiere rifatta e pubblicata (ritocchi di Davide: barre appaiate 1991-2011 al posto degli omini, mappa con classi bilanciate e senza rosso/verde, nuova mappa delle donne che lavorano in rosa).
- 2026-11-07 — prezzi-case: pubblicata definitiva nel nuovo schema (mattoncini 2014/oggi, zone, anni di reddito, comprare o affittare), ok di Davide.
- 2026-11-07 — affitti-brevi: pubblicata definitiva nel nuovo schema; tolta la griglia da 100 (host/annunci in barre), riquadro col legame con le case senza residenti.
- 2026-11-07 — case-popolari: pubblicata definitiva; la griglia da 100 degli alloggi ALER vuoti diventa una linea per motivo 2018-2025 (Davide).
- 2026-11-07 — case-vuote: pubblicata definitiva come «Case senza residenti»; nuovo grafico a punti con Airbnb (69 quartieri, legame forte, debole oltre 4 km dal Duomo, non causale); griglia da 100 sostituita da barre.
- 2026-11-07 — sfratti: pubblicata definitiva; «Perché si viene sfrattati» passa dalle griglie da 100 a linee 2013-2025, Milano piena e Italia tratteggiata (Davide).
- 2026-11-07 — costruzioni: rifatta da capo su richiesta di Davide ("noiosa") e pubblicata: mappa con bolle che crescono anno per anno, linea col crollo 2024, barre a farfalla permesso/SCIA, demolito vs nuovo, skyline dei 10 più grandi, trimestri.
- 2026-11-07 — palazzi: pubblicata definitiva; le epoche di costruzione su un asse vero degli anni (Davide: "sposta su asse x").
- 2026-11-08 — reati: pubblicata definitiva nel nuovo schema, ok di Davide.
- 2026-11-08 — omicidi: pubblicata definitiva nel nuovo schema, ok di Davide.
- 2026-11-08 — matrimoni: pubblicata definitiva nel nuovo schema, ok di Davide.
- 2026-11-08 — antenne: pubblicata definitiva nel nuovo schema, ok di Davide.
- 2026-11-08 — tribunale: pubblicata definitiva nel nuovo schema, ok di Davide.
- 2026-11-08 — area-c: pubblicata definitiva; colore verde di Area C (#00843D, scelta nostra ispirata ai segnali) e distintivo «C» disegnato da noi, non il logo del Comune (Davide).
- 2026-11-08 — cani: pubblicata definitiva; il riquadro «Quanti sono i cani?» chiuso in fondo, si apre al click (Davide).
- 2026-11-08 — suolo: pubblicata definitiva; primo grafico rifatto in barre con «già costruito nel 2006 / costruito dopo / ancora libero» e spiegazione di «suolo consumato» (Davide); via le griglie da 100.
- 2026-11-08 — costo-vita: pubblicata definitiva e arricchita su richiesta di Davide: «Con 100 euro», voce di spesa a scelta (menu vero), «La tua inflazione» con esempi e cursori; dati già nel progetto.
- 2026-11-08 — bilancio-comune: pubblicata definitiva; la voce di spesa è un menu a tendina vero (Davide: «così è macchinoso»). menu.js: le tendine mostrano tutte le scelte al tocco, freccia ▾, elenchi corti diventano <select>.
Benessere pubblicata definitiva: tenuto il profilo a ragnatela (opzione C); 'com'è cambiata dal 2019' verde dove migliora, rosso dove peggiora.
Chi governa Milano pubblicata definitiva: staffetta dei sindaci (opzione A) con i colori del partito.
Povertà educativa pubblicata definitiva: strisce di pallini (opzione A), confronto CAP ricchi/altri più chiaro, colori fissi in tutta la pagina.
Elezioni pubblicata definitiva: fasce dei voti per anno e mappe in serie (opzioni A e C).
Bici, auto o mezzi pubblicata definitiva: mappe e tabellone (opzioni A e C).
Derby pubblicata definitiva: saldo derby dopo derby (opzione C), marcatori in barre orizzontali semplici.
Acqua del sindaco pubblicata definitiva: etichetta con prima la media di Milano e menu a tendina delle zone (opzione B).
Appalti pubblicata definitiva: quadranti (opzione C) con il riquadro che spiega ARIA e le altre voci.
Servizi e prezzi delle case pubblicata definitiva: grafico servizi/prezzo (opzione B) spiegato meglio, cerchi facili da toccare, CityLife unificato.
Scuole pubblicata definitiva: opzione A; 'ragazzi' per medie e superiori, quadranti bambini/alunni rifatti, retta e R sui punteggi, istituto sceglibile.
Ristoranti pubblicata definitiva: sei piccole mappe (opzione B) più l'elenco delle 130 cucine.
Morti pubblicata definitiva: una riga per anno (opzione A).
Botteghe pubblicata definitiva: barre per decennio (opzione A).
Hinterland pubblicata definitiva: barre per anno (opzione B); mappa del cambiamento verde/rosso.
Donne nelle vie pubblicata definitiva: mestieri e anni di nascita (opzioni A e C).
Beni culturali pubblicata definitiva: strati per secolo (opzione C).
Città dei 15 minuti pubblicata definitiva: cursore dei minuti e mappa di quello che manca (opzioni A e C).
La Scala pubblicata definitiva: compositori e direttori (opzioni A e B).
Pietre d'inciampo pubblicata definitiva: pallini sopra i mesi (opzione B).
Beni confiscati pubblicata definitiva: flussi (opzione A).
Violenza politica pubblicata definitiva: morti sommati anno per anno (opzione B).
Telefoni pubblici pubblicata definitiva: punti telefoni per abitante e quota in strada (opzione A).
Fondi ai quartieri popolari pubblicata definitiva: flusso dai programmi agli interventi (opzione B).
Rigenerazione pubblicata definitiva: mappa degli ambiti (opzione A).
Luoghi più cercati pubblicata definitiva: barre per lingua (opzione A).
Targhe pubblicata definitiva: flussi e pallini per anno (opzioni A e B).
Vibrazioni pubblicata definitiva: linee ora per ora (opzione B).
Reati in città pubblicata definitiva: denunce e paura al buio (opzione B).
Parcheggi pubblicata definitiva: i tre grafici A, B e C insieme, ognuno con il suo titolo.
Chi può permettersi dove pubblicata definitiva: reddito tipico in testa, semaforo 30/40%, mestieri più mappa del mestiere.
Consiglio comunale pubblicata definitiva: una riga per consigliere con tutti i nomi (opzione B rifatta).
Terzo settore pubblicata definitiva: fasce min-max (opzione C) con le schede che spiegano i tipi di ente dal Codice del Terzo settore.
Quartieri che cambiano pubblicata definitiva: livello contro cambiamento (opzione A) con quadranti spiegati e tutti i nomi.
Statue pubblicata definitiva: opzioni A e B, senza le opere di soggetto non determinato.
Elezioni ripubblicata: grafico dei quartieri rifatto a barre ordinate con la riga di Milano.
Milano nei film e nei libri pubblicata definitiva: specchio film/libri (opzione A) con 9 immagini libere da Wikimedia Commons, autore e licenza sotto ognuna.
Nomi delle fermate pubblicata definitiva: binari per linea (opzione A), confronto metro-tram spiegato in parole semplici.
Cinema spariti pubblicata definitiva: sale attive anno per anno (opzione B) e farfalla aperture/chiusure più in basso (C).
Viaggio in linea pubblicata definitiva: schema del metrò con barre per fermata e salti più grandi in giallo (idea A).
Milano nei dati più importanti pubblicata: 12 dati scelti da Davide con il loro grafico; voce 'Dati importanti' nella barra in alto.
- 2026-11-08: Dati importanti, grafico 9 rifatto sul 5% che dichiara di più (stesso taglio nel 2000 e nel 2024: 30% → 33%); tolta l'etichetta 'il dato più importante'. Barra in alto: 'Dati importanti' accanto a Home, collegamenti che scorrono di lato sui telefoni stretti.
Redditi: il confronto 43% dal 9% sostituito dal grafico col cursore su quanto prende chi dichiara di più (1-50%), stesso gruppo nel 2000 e nel 2024.
Dati importanti: sezione 9 con il grafico col cursore su quanto prende chi dichiara di più.
Il sito pubblicata: pagine, grafici, numeri, fonti, anni e file contati da strumenti/conta_sito.py, ricalcolati da una GitHub Action a ogni push; autore Davide Caniatti con sito e Substack. Voce 'Il sito' nella barra in alto. Favicon: Duomo rosso nella ciambella delle cinque linee del metrò, in tutte le pagine.
Anteprime dei link (stile A scelto da Davide): un'immagine condividi.png e i meta Open Graph/Twitter per tutte le 108 pagine, create da strumenti/anteprime_link.py. Va rilanciato dopo ogni pubblicazione di pagina.
Correzioni dopo il controllo del sito dell'8/11: numeri della home allineati alle pagine (temi.json, con strumenti/controlla_numeri_home.py), una sola definizione di pagina (107, le voci del menu) in home, Il sito e Fonti, anni d'inizio giusti in conta_sito.py, "all'8 novembre", 240,7 milioni senza M, link rotti, nomi di file tolti dal testo, testi sotto 12 px in 6 pagine, 30 licenze trovate e messe nel programma della pagina Fonti (fonti/scripts/licenze.json), permettersi con le due misure spiegate.
Pronto per Google: strumenti/seo.py (description, canonical, JSON-LD Dataset/WebSite/Person, sitemap.xml, 404.html, manifest), strumenti/statico.py (numeri in alto e titoli dei grafici scritti nell'HTML, tolti da menu.js con JavaScript), strumenti/controllo.py e strumenti/dopo_pubblicazione.py da lanciare dopo ogni pubblicazione. menu.js corregge da solo "il 8%" in "l'8%" anche nei testi scritti dai grafici.
Aeroporti: la griglia su 100 delle merci sostituita dalle barre per aeroporto (opzione A scelta da Davide); numeri in alto da 9 a 6.
Pendolari: griglie su 100 sostituite (lavoro: linea che supera la metà; mezzi 1991-2011: barre; il tuo comune: barra divisa), scelte di Davide.
Reati: griglia su 100 sostituita dalle barre per tipo Milano contro Italia con il cursore degli anni (opzione A).
Redditi: griglia su 100 dei tipi di reddito sostituita da due barre divise 2010 e 2024 (opzione B).
Impianti sportivi: griglie su 100 sostituite (minuti a piedi: barre divise; piscine: barra divisa; gestione: barre divise), scelte di Davide.
Matrimoni: griglia su 100 cerimonie sostituita da due barre divise 1963 e 2024 (opzione A).
Età: griglia su 100 sostituita dalla curva per età con la tua segnata (opzione B); scheda del quartiere parte da Isola.
Imprese: griglia su 100 dei settori sostituita da barre doppie 2009/2025, verde se il settore pesa di più e rosso se di meno; numeri in alto da 9 a 6.
Incroci: griglie su 100 sostituite dalla linea dei pedoni morti anno per anno e dai punti su asse per la concentrazione degli incidenti (opzioni B a colori).
Medici e farmacie: griglia su 100 sostituita dalle linee entro 5, 10, 15 minuti a piedi (opzione B).
Musei: griglia su 100 sostituita dai 10 musei più visitati (opzione B); numeri in alto da 9 a 6; musei civici fermi al 2017 detto chiaro.
Omicidi: griglia su 100 vittime sostituita da barre rosa/blu per periodo con il cambio della quota di donne (misto delle opzioni A e B).
Affitti brevi: griglia su 100 casette sostituita dalle barre del quartiere scelto contro Milano e i primi 3 (opzione A).
Area C: griglia su 100 dei motori sostituita dalle linee 2017-2024 per tipo di motore (opzione B); Covid tolto (numero, grafico e fasce), resta il link; distintivo senza scritta piccola; 6 colori in ordine.
Biblioteche: griglia su 100 omini per età sostituita da due barre divise 2013 e 2025 (opzione A); Covid tolto dai numeri in alto, resta il link.
Comunità: griglie su 100 sostituite dalle barre per cittadinanza con il cursore e dalle barre doppie quartiere contro Milano (opzioni A).
Quanto è divisa Milano: griglia su 100 sostituita dalle barre 'X su 100 dovrebbero cambiare quartiere' (opzione A).
auto: correzioni della revisione del 9/11 (regole, etichette, confronti e numeri allineati).
consumi: correzioni della revisione del 9/11 (regole, etichette, confronti e numeri allineati).
carceri: correzioni della revisione del 9/11 (regole, etichette, confronti e numeri allineati).
poverta-educativa: correzioni della revisione del 9/11 (regole, etichette, confronti e numeri allineati).
imprese: correzioni della revisione del 9/11 (regole, etichette, confronti e numeri allineati).
rigenerazione: correzioni della revisione del 9/11 (regole, etichette, confronti e numeri allineati).
bici-auto-mezzi: correzioni della revisione del 9/11 (regole, etichette, confronti e numeri allineati).
fondi-quartieri: correzioni della revisione del 9/11 (regole, etichette, confronti e numeri allineati).
case-servizi-reddito: correzioni della revisione del 9/11 (regole, etichette, confronti e numeri allineati).
omicidi: correzioni della revisione del 9/11 (regole, etichette, confronti e numeri allineati).
area-c: correzioni della revisione del 9/11 (regole, etichette, confronti e numeri allineati).
metro: correzioni della revisione del 9/11 (regole, etichette, confronti e numeri allineati).
prezzi-case: correzioni della revisione del 9/11 (regole, etichette, confronti e numeri allineati).
dati-importanti: correzioni della revisione del 9/11 (regole, etichette, confronti e numeri allineati).
appalti: correzioni della revisione del 9/11 (regole, etichette, confronti e numeri allineati).
censimenti: correzioni della revisione del 9/11 (regole, etichette, confronti e numeri allineati).
derby: correzioni della revisione del 9/11 (regole, etichette, confronti e numeri allineati).
turisti: correzioni della revisione del 9/11 (regole, etichette, confronti e numeri allineati).
affitti-brevi: correzioni della revisione del 9/11 (regole, etichette, confronti e numeri allineati).
temperature: correzioni della revisione del 9/11 (regole, etichette, confronti e numeri allineati).
musei: correzioni della revisione del 9/11 (regole, etichette, confronti e numeri allineati).
permettersi: correzioni della revisione del 9/11 (regole, etichette, confronti e numeri allineati).
hinterland: correzioni della revisione del 9/11 (regole, etichette, confronti e numeri allineati).
verde: correzioni della revisione del 9/11 (regole, etichette, confronti e numeri allineati).
redditi: correzioni della revisione del 9/11 (regole, etichette, confronti e numeri allineati).
voto-reddito: correzioni della revisione del 9/11 (regole, etichette, confronti e numeri allineati).
viaggio-linea: correzioni della revisione del 9/11 (regole, etichette, confronti e numeri allineati).
bilancio-comune: correzioni della revisione del 9/11 (regole, etichette, confronti e numeri allineati).
tasse: correzioni della revisione del 9/11 (regole, etichette, confronti e numeri allineati).
caldo: correzioni della revisione del 9/11 (regole, etichette, confronti e numeri allineati).
incroci: correzioni della revisione del 9/11 (regole, etichette, confronti e numeri allineati).
sfratti: correzioni della revisione del 9/11 (regole, etichette, confronti e numeri allineati).
divisa: correzioni della revisione del 9/11 (regole, etichette, confronti e numeri allineati).
costo-vita: correzioni della revisione del 9/11 (regole, etichette, confronti e numeri allineati).
elezioni: aggiunto chi non vota (mappa dei quartieri e barre non votanti contro primo candidato, Comunali 2021); sistemato il campo del voto dove abiti.
parcheggi: aggiunto lo spazio delle auto ferme contro quello dei parchi, per quartiere (posti in strada stimati sui km di strada).
eta: aggiunto il sorpasso degli over 80 sui bambini sotto i 10 anni (dal 2019).
arrivi-partenze: aggiunti i quattro quadranti nati meno morti e arrivi meno partenze per quartiere.
universita: pagina nuova, iscritti agli atenei di Milano dal 2000, da dove arrivano (mappa d'Italia), cosa studiano (MUR, Comune).
ospedali: pagina nuova, posti letto dal 2010, pubblici e privati, mappa degli ospedali, minuti a piedi dal pronto soccorso (Ministero della Salute, Comune, OpenStreetMap).
catasto: pagina nuova, categorie catastali di Milano contro le altre città, due grafici (cerchi e 103 capoluoghi), box e negozi per abitante (Agenzia delle Entrate 2018-2025).
arrivi-partenze: aggiunto il grafico residenti per età contro nati nell'anno di nascita (due trentenni per ogni nato).
matrimoni: aggiunti gli adulti sposati dal 2012 (sotto la metà dal 2018) e lo strumento alla tua età quanti sono sposati.
nascite: aggiunti nati e morti dal 1880 (nel 2024 meno nati che nel 1880).
comunita: aggiunto il capitolo dei milanesi all'estero (AIRE 2016-2022).
verde: aggiunto il capitolo dei pappagalli (quota del parrocchetto sulle segnalazioni di uccelli, GBIF).
scuole: aggiunto il capitolo degli ascensori nelle scuole (2020/21); etichette dei piccoli grafici sistemate.
proverbi: pagina nuova, otto proverbi sul tempo provati con le temperature di Brera dal 1763 e la pioggia dal 1858.
il-tuo-anno: pagina nuova, scrivi l'anno di nascita e vedi nati, abitanti, coetanei di oggi e sposati (Comune dal 1880).
economia: pagina nuova, quota di Milano sul PIL italiano, PIL a testa contro le province, Milano tra i paesi UE e le aree metropolitane europee (Eurostat).
occupazione: pagina nuova, occupati e disoccupati contro l'Italia, divario donne-uomini, durata dei contratti, giovani, lavoro da casa.
olimpiadi: pagina nuova, le 98 opere dei Giochi Milano-Cortina a sei mesi dalla fine (Simico, 28/8/2026).
case-energia: pagina nuova, classi energetiche delle case per epoca e quartiere, riscaldamento, colonnine (CENED, Comune).
negozi: pagina nuova, negozi di vicinato dal 2003, settori, vie e quartieri, mercati (Comune).
Quante ne sai di Milano?: gioco a 10 domande (tutta Milano, quartiere, per tema), 136 domande dalle pagine del sito con fonte e licenza; grafica come le altre pagine; link nella barra in alto
consumi: grafici rifatti dopo la review del 13/11 (niente pittogrammi a unità, griglie da 100 o forme radiali; forme più leggibili)
nascite: grafici rifatti dopo la review del 13/11 (niente pittogrammi a unità, griglie da 100 o forme radiali; forme più leggibili)
carceri: grafici rifatti dopo la review del 13/11 (niente pittogrammi a unità, griglie da 100 o forme radiali; forme più leggibili)
comunita: grafici rifatti dopo la review del 13/11 (niente pittogrammi a unità, griglie da 100 o forme radiali; forme più leggibili)
elezioni: grafici rifatti dopo la review del 13/11 (niente pittogrammi a unità, griglie da 100 o forme radiali; forme più leggibili)
scala: grafici rifatti dopo la review del 13/11 (niente pittogrammi a unità, griglie da 100 o forme radiali; forme più leggibili)
occupazione: grafici rifatti dopo la review del 13/11 (niente pittogrammi a unità, griglie da 100 o forme radiali; forme più leggibili)
costo-vita: grafici rifatti dopo la review del 13/11 (niente pittogrammi a unità, griglie da 100 o forme radiali; forme più leggibili)
aria: grafici rifatti dopo la review del 13/11 (niente pittogrammi a unità, griglie da 100 o forme radiali; forme più leggibili)
dati-importanti: grafici rifatti dopo la review del 13/11 (niente pittogrammi a unità, griglie da 100 o forme radiali; forme più leggibili)
turisti: grafici rifatti dopo la review del 13/11 (niente pittogrammi a unità, griglie da 100 o forme radiali; forme più leggibili)
prezzi-case: grafici rifatti dopo la review del 13/11 (niente pittogrammi a unità, griglie da 100 o forme radiali; forme più leggibili)
quartiere: grafici rifatti dopo la review del 13/11 (niente pittogrammi a unità, griglie da 100 o forme radiali; forme più leggibili)
antenne: grafici rifatti dopo la review del 13/11 (niente pittogrammi a unità, griglie da 100 o forme radiali; forme più leggibili)
arrivi-partenze: grafici rifatti dopo la review del 13/11 (niente pittogrammi a unità, griglie da 100 o forme radiali; forme più leggibili)
auto: grafici rifatti dopo la review del 13/11 (niente pittogrammi a unità, griglie da 100 o forme radiali; forme più leggibili)
bici: grafici rifatti dopo la review del 13/11 (niente pittogrammi a unità, griglie da 100 o forme radiali; forme più leggibili)
palazzi: grafici rifatti dopo la review del 13/11 (niente pittogrammi a unità, griglie da 100 o forme radiali; forme più leggibili)
reati-citta: grafici rifatti dopo la review del 13/11 (niente pittogrammi a unità, griglie da 100 o forme radiali; forme più leggibili)
rifiuti: grafici rifatti dopo la review del 13/11 (niente pittogrammi a unità, griglie da 100 o forme radiali; forme più leggibili)
tasse: grafici rifatti dopo la review del 13/11 (niente pittogrammi a unità, griglie da 100 o forme radiali; forme più leggibili)
violenza-donne: grafici rifatti dopo la review del 13/11 (niente pittogrammi a unità, griglie da 100 o forme radiali; forme più leggibili)
verde: grafici rifatti dopo la review del 13/11 (niente pittogrammi a unità, griglie da 100 o forme radiali; forme più leggibili)
appalti: grafici rifatti dopo la review del 13/11 (niente pittogrammi a unità, griglie da 100 o forme radiali; forme più leggibili)
medici-farmacie: grafici rifatti dopo la review del 13/11 (niente pittogrammi a unità, griglie da 100 o forme radiali; forme più leggibili)
reati: grafici rifatti dopo la review del 13/11 (niente pittogrammi a unità, griglie da 100 o forme radiali; forme più leggibili)
proverbi: grafici rifatti dopo la review del 13/11 (niente pittogrammi a unità, griglie da 100 o forme radiali; forme più leggibili)
redditi: grafici rifatti dopo la review del 13/11 (niente pittogrammi a unità, griglie da 100 o forme radiali; forme più leggibili)
sport: grafici rifatti dopo la review del 13/11 (niente pittogrammi a unità, griglie da 100 o forme radiali; forme più leggibili)
biblioteche: grafici rifatti dopo la review del 13/11 (niente pittogrammi a unità, griglie da 100 o forme radiali; forme più leggibili)
Dove si vola da Milano: pagina nuova, rotte da Linate, Malpensa e Bergamo 2004-2024 (Eurostat), Roma in aereo con il dato FS sul treno citato
Quanto è alta Milano: pagina nuova, altezze degli edifici 2012 e 2020 dal Database topografico del Comune
Quanto vanno veloci tram e bus: pagina nuova, velocità tratto per tratto e ora per ora secondo l'orario GTFS
Monopattini, scooter e auto in condivisione: pagina nuova, noleggi 2011-2025 e incidenti con monopattini
Senza dimora: pagina nuova, iscritti all'anagrafe senza dimora (censimento ISTAT 2021 e 2023), età, cittadinanza, grandi città
Metrò: capitolo nuovo Quanto ci metti (tempi di percorrenza da GTFS, da/a con mappa) e passeggeri per linea 2024-2025 a pallini collegati
Voli: testi dei grafici portati a 12 px
Acqua e fogne: capitolo nuovo La falda sotto i piedi (soggiacenza per quartiere, quota 2007-2022, stazioni del metrò; Città metropolitana su Open Data Lombardia)
Acqua del sindaco: link al capitolo sulla falda
Voli: tutti i testi dei grafici almeno a 12 px
Anziani: pagina nuova Chi si prende cura degli anziani (RSA per quartiere, hinterland e province; Regione Lombardia, dato aperto per legge art. 52 CAD; ISTAT; Comune di Milano)
Anziani: capitolo nuovo Chi cura a casa: badanti e colf (INPS, Osservatorio sui lavoratori domestici 2016-2025, dato aperto per legge art. 52 CAD); numero in alto 1,8 volte
Benessere: radar sostituito da righe con pallini (Milano contro la città di mezzo, 11 temi)
Area C: anello dei varchi sostituito da barre ordinate accanto alla mappa

- 2026-11-15 sera — **Dominio e rifiniture**: sito su milanoindati.it (Search Console verificata, sitemap 126 pagine). Google Analytics solo con consenso (avviso cookie con Accetto/Rifiuto di pari peso). "Come citarci" CC BY-NC 4.0 con email di Davide (scelta di Davide: solo non commerciale, solo in fondo alle pagine). Lentezza: le pagine si aprivano in meno di 1 s ma "saltavano" quando arrivavano i grafici; nuovo strumenti/riserva_spazio.py (riserve min-height nella head, :not(:has(*)) così spariscono da sole, tetto 1500 px, spazio per il menu, .js .statico nascosto subito). Immagini di Milano raccontata 680 -> 320 KB.
- 2026-11-16 — **Appalti, soglia 2020 corretta** (segnalazione della chat Appalti, verificata su Normattiva): dal 17/7 al 14/9/2020 la soglia era 150.000 per tutti (d.l. 76/2020), i 75.000 per servizi e forniture valgono dal 15/9/2020 (legge 120/2020). Conti del Focus Milano rifatti dalla chat Appalti; cambia solo la sezione 1 (Milano 22,1% contro 20,2%, era 21,8% contro 20,0%; rapporto 1,09 uguale; 5 periodi). Link al paper nazionale davidecaniatti.com/appalti/. Conclusioni invariate.

- 16/11 sera: Lighthouse (chat davidecaniatti.com) segnalava CLS 0,88 sulla home da computer. Causa: <main id="temi"> vuoto al primo disegno, escluso da riserva_spazio.py (misurava solo dentro <main>). Ora misura tutto <body>; home rifatta, Lighthouse computer 100/100/100/100, CLS 0 (commit 0c2d85d). Le altre pagine prendono la nuova misura alla prossima pubblicazione.

- 17/11: Davide approva l'idea dei nomi dei paesi (anteprima hinterland, "figo!") e decide una pagina nuova "Il milanese" (/milanese/) con due parti: nomi dei paesi (capitolo completo spostato lì) e parole del milanese per lingua d'origine (Wiktionary lmo, CC BY-SA). Nell'hinterland resta un pezzo breve con la mappa dei 188 comuni e il link.

- 17/11 pomeriggio: Davide, sulle anteprime: "meno microtesti e più chiaro da dove vengano toponimi, poi pubblica". Fatto: riquadro "da dove vengono le finali" in testa al capitolo paesi (-ago celtico, -ate discusso, -engo longobardo, -ano latino, con esempi; Milano da Mediolanum); sottotitoli a una riga, note lunghe tolte o ridotte a una frase (i dettagli restano nei Limiti), origini tolte da sotto le barre, una sola riga di fonti per capitolo, testi dei 6 numeri accorciati. Pubblicate /milanese/ (tema Cultura, tessera in home "36 su 180", menu, elenco) e l'hinterland col pezzo breve. Cherubini: secondo giro, da fare.

- 18/11: **Instagram con Milano Bella da Dio.** Gio vuole parlare di Milano in dati sul profilo Milano Bella da Dio, circa un post a settimana usando le nostre pagine. Davide decide: (1) profilo Instagram di Milano in dati, da aprire lui, e post in Collab sui due profili; (2) 3-4 bozze grafiche, alcune nello stile del sito e altre vicine a Milano Bella da Dio; (3) ogni settimana proponiamo 3 temi e Gio sceglie. Slide generate da un programma (carosello 1080x1350, storie 1080x1920), fonte e firma su ogni slide, link con etichetta di provenienza per Analytics.
- 18/11: bozze Instagram A-D (bozze-grafici/instagram/). Davide sceglie A (Metrò) e C (Pop rosso): "costruiamo su quelli". Nome del profilo: @milanoindati (lo apre Davide).
- 18/11: modello scelto da Davide: "misto, ma meno bianco e più rosso mbdd e loro logo anche dentro". Fatto: copertina e chiusura Pop rosso, interno rosso con pannelli bianchi per i grafici, posto del logo Milano Bella da Dio in ogni slide (generatore bozze-grafici/instagram/genera_carosello.py). In attesa: logo e rosso di Milano Bella da Dio.
- 18/11: arrivato il logo di Milano Bella da Dio (bianco, trasparente, 113 px: piccolo, serve una versione più grande) in bozze-grafici/instagram/loghi/; messo nella firma di ogni slide. Rosso: resta #E30613 del sito finché non arriva il loro codice. Temi proposti per la prima settimana: Il milanese (pronto), Negozi (+40% dal 2003), Neve e nebbia (2 giorni di neve a inverno contro 10,5 negli anni Settanta).
- 18/11: profilo @milanoindati creato da Davide. Media kit di Milano Bella da Dio (ottobre 2026): rosso #FF311A, nero #101010, carattere stretto e alto, etichette nere; logo grande ricavato dalla copertina del media kit (loghi/mbdd_bianco_grande.png). Carosello aggiornato con il loro rosso e il loro logo. Preparati in bozze-grafici/instagram/materiali/: 3 foto profilo dal favicon del sito, post di presentazione in 3 slide, storia per lanciare il post, carosello milanese in 5 slide; bio e didascalia scritte in chat.
- 18/11: foto profilo di @milanoindati: opzione 1, Duomo su bianco (icona del sito), file materiali/pr1.png.
- 18/11: controllo prima del manuale (misure + revisore esterno Sonnet: cool 7/10, si legge 6/10). Corretti: testi piccoli portati ad almeno 36-40 px su 1080 (12-14 px dal telefono), grigio -ano #6B7280 anche nella mappa, verde delle barre #008A43, legenda con -erio ed esclusi, titoli interni nel carattere stretto (Anton), striscia a 4 colori senza rosso su tutte le slide, chiusura con "Segui @milanoindati" come azione principale, storia fuori dalle zone coperte da Instagram, foto profilo con anello più grande. Regola per il manuale: nessun testo sotto i 36 px su 1080.
- 18/11: Search Console (segnalazione della chat davidecaniatti.com, mail del 16 e 17/11 "Missing field license"): aggiunto license ai Dataset. Comune di Milano "CC BY" senza versione -> https://opendefinition.org/licenses/cc-by/ (è l'indirizzo che il portale dati.comune.milano.it dà per cc-by, 2.385 dataset su 2.617, API CKAN). Rigenerato fonti.json (entra la pagina Il milanese: ISTAT CC BY 4.0, Wikimedia CC BY-SA 4.0). Quiz ora WebPage, non Dataset. Restano senza licenza, perché la fonte non ne dichiara una aperta: carceri e tribunale (Ministero della Giustizia), neve-e-nebbia (NOAA, citata come "uso con citazione").
- 18/11: profilo Instagram https://www.instagram.com/milanoindati/ aperto. Rimando su tutte le pagine (menu.js, riga "Milano in dati è anche su Instagram: @milanoindati" subito sotto "Come citarci"). Da oggi nei commit di questo repo pubblico niente righe Co-Authored-By (regola del CLAUDE.md globale).
- 18/11: Davide: "basta il milanese, subito cose importanti e che pressano le persone". Nuova lista temi Instagram: casa e affitti, redditi fermi (+1% dal 2006), medico di famiglia (1.775 residenti per medico), sicurezza percepita, case vuote e ALER, smog. Primo post: casa (pagina permettersi): 18 quartieri su 73 alla portata di 25.926 € lordi per 60 m², erano 46 nel 2015. Nuovo generatore generico bozze-grafici/instagram/genera_post.py con i post in posts/<nome>.json (tipi di slide: copertina, colonne, immagine, semaforo, limite, chiusura) e controllo automatico che niente entri nella firma.
- 18/11: verifica lordo/netto chiesta da Davide sul post casa. Reddito che serve = affitto OMI (valore centrale, civili) × m² × 12 / 0,30, su reddito LORDO MEF: Gratosoglio 7,36 €/m² -> 442 €/mese -> 17.664 €; Duomo 25,05 -> 1.503 -> 60.120 (tornano). Il 30% del lordo (648 €/mese su 25.926) è circa il 37-40% del netto di un dipendente (stima mia, regole 2024); gli OMI sono di solito sotto gli annunci: i numeri sono per difetto. Slide 5 del post riscritta ("E la realtà è più dura") e didascalia con "reddito lordo".
- 18/11: Davide: "aggiorna prima la pagina, poi le slide"; poi "ok interruttore" e "modalità coppia". Lavoro affidato a un agente (Sonnet, sforzo alto) in bozza bozze-grafici/permettersi-v2/: interruttore Lordo/Netto su tutta la pagina (netto stimato anno per anno 2011-2024 per un dipendente senza carichi a Milano, calcolatore permettersi/scripts/netto.py con fonti ufficiali, dati docs/permettersi/data/netto.json), modalità Da solo/In coppia con due redditi diversi (netto calcolato su ciascuno), testi "Lordo, non netto" e "Affitti stimati" (OMI 13,7 €/m² contro annunci 22-23 €/m², Immobiliare.it e Idealista 2024), limiti aggiornati. Poi anteprima a Davide, ok, pubblicazione, e solo dopo le slide sulla casa con i numeri nuovi.
- 18/11: bozza pagina casa pronta (agente Sonnet). Netto stimato 2024 su 25.926 € lordi = 20.879 € (1.740 €/mese su 12); 2015 = 19.418. 2024, 60 m², quartieri alla portata: mediano 18 lordo -> 2 netto; infermiere 31 -> 2; coppia di due mediani in netto 66. Calcolatore controllato su circolari AdE 4/E 2022 e 2/E 2024, dossier Camera DL 3/2020, INPS circ. 11/2024 (scarti sotto 1 €). Ipotesi incerte: addizionale Lombardia 2012-2013 = aliquote 2014; comunale Milano 2012 testo del Comune; bonus 200 € 2022 non contato. Anteprima online (commit 8cd0b89): milanoindati.it/anteprima/permettersi/.
- 18/11: Davide, vista l'anteprima: "abbassa a 40 m² opzione base e vediamo cosa esce". Chiesto all'agente di portare la casa di riferimento da 60 a 40 m² in tutta la bozza.
- 18/11: bozza a 40 m² (2024, quartieri su 73, tra parentesi 2015): mediano lordo 60 (66), netto 51 (58); infermiere lordo 65, netto 52; 25° percentile lordo 2, netto 1; coppia di due mediani in netto 73. Reddito che serve nel quartiere mediano 18.240 €. Anteprima ripubblicata.
- 18/11: decisioni di Davide sulla pagina casa: casa di base 40 m² da soli e 60 m² in coppia; la pagina parte dal netto. Dopo l'ultimo ritocco si pubblica definitiva.
- 18/11: pubblicata definitiva la pagina Chi può permettersi dove: interruttore lordo/netto (parte dal netto), da solo 40 m² / in coppia 60 m², due redditi separati, spiegazioni "Lordo, non netto" e "Affitti stimati", limiti aggiornati. Numeri all'apertura (netto, 40 m², 2024): 54 su 69 col reddito tipico del quartiere, 51 su 73 col mediano, 1 su 73 per il quarto più povero (5 nel 2015), infermiere 52. Tessera in home: "1 su 73". Il controllo locale a 1000 px ha dato "connessione rifiutata" dal server locale (non dalla pagina): verificata online.
- 18/11: metratura di mezzo (conti mediano 2024, quartieri su 73, lordo/netto; netto 2015): 40 m² 60/51 (58); 45 m² 54/37 (49); 50 m² 51/9 (43); 55 m² 43/5 (32); 60 m² 18/2 (26). Il salto tra 45 e 50 m² è vero: una trentina di quartieri ha affitti OMI tra 10,5 e 11,5 €/m², e il 30% di 1.740 € netti (522 €/mese) li taglia fuori. Davide sceglie 50 m² da soli (60 in coppia).
- 18/11: anteprima a 50 m² online. Numeri all'apertura (netto, 50 m², 2024): 5 su 69 col reddito tipico del quartiere (2015: 41), 9 su 73 col mediano (2015: 43), 0 su 73 per il quarto più basso, 22.800 € netti nel quartiere mediano, 39% del reddito mediano netto (2015: 35%), infermiere 18 su 73. In attesa dell'ok di Davide per pubblicare.
- 18/11: Davide: "bella, tieni solo il netto e rifai carousel per mbdd". Pagina casa pubblicata definitiva SOLO SUL NETTO (interruttore tolto), 50 m² da soli e 60 in coppia; paragrafo "Dal lordo al netto"; tessera home "9 su 73". Carosello casa rifatto sul netto (9 su 73, erano 43 nel 2015; infermiere 18, insegnante inizio carriera 9, coppia 66 in 60 m²; affitti stimati 13,7 contro 22-23 €/m² negli annunci), anteprima su milanoindati.it/anteprima/instagram/.
- 18/11: carosello casa finale per Gio, 5 slide: tolta la riga coppia (con 80 m² la coppia di due mediani ha 51 quartieri su 73, non pochi; una famiglia monoreddito in 80 m² ne ha 0) e al suo posto "E questi dati sottostimano" (affitti stimati sotto gli annunci; solo affitto, senza condominio e bollette); tolta la slide del limite che ripeteva. Scraping di Idealista/Subito escluso (condizioni d'uso e blocchi anti-robot).
- 20/11: Gio: "presentazione dei dati perfetta, font e colori un po' troppo strong". Fatte 4 varianti più morbide con la stessa impaginazione (genera_post.py <nome> <tema>: morbido, bianco, rosa, notte; caratteri Archivo al posto di Anton, etichette dritte, niente fasce nere sotto i titoli; loghi MBDD rosso e nero ricavati da quello bianco). Anteprima fuori dal sito: https://andreottiviii-progetti.github.io/anteprime-ig/stili/ (repo pubblico andreottiviii-progetti/anteprime-ig, creato il 18/11 con la pagina /casa/).

## 22/11/2026 · Instagram: stile definitivo del post casa
- Gio e Davide hanno mandato tre slide modello (rosso tenue #F2533D, logo MBDD centrato in alto, Archivo Black, parole chiave su fondo nero, firma "Milanoindati.it x MilanobelladaDio", niente adesivi). Nuovo generatore bozze-grafici/instagram/genera_gio.py con posts/casa_gio.json; fatte anche slide 4 (mestieri) e 5 (chiusura).
- Correzioni rispetto ai modelli: 1750€ -> 1.740 € (netto mediano 2024, uguale nelle altre slide), "50 m'" -> 50 m², numerazione 1/5-5/5, fonte "Agenzia delle Entrate e MEF" (il reddito viene dal MEF).
- Anteprima aggiornata su andreottiviii-progetti.github.io/anteprime-ig/casa/.
- 22/11 (dopo): Davide vuole 1.750 € invece di 1.740 (arrotondato; verificato: stessi risultati 9/44/20). Riga insegnante: "Maestra a inizio carriera, 1.670 € netti" (ARAN primaria 0-8 anni, 24.289 € lordi -> 19.993 netti, 1.666 al mese). Testo del post aggiornato, copia in materiali/casa_testo_post.txt.
- 22/11: testo del post riscritto più semplice (domanda + risposta, mestieri in elenco, regola del 30% spiegata, invito a commentare); 'in tre anni' perché da 47 (2021) a 9 (2024).

## 24/11/2026 · Link a LinkedIn al posto di Substack
- Su richiesta di Davide: nella pagina Il sito (Chi l'ha fatto) «La sua rubrica Milano da Bere» diventa «Il suo profilo LinkedIn» (linkedin.com/in/davide-caniatti-86b54b174); anche nei dati per Google (sameAs dell'autore) di tutte le pagine e in strumenti/sito.py.
- 24/11: nel riquadro Chi l'ha fatto aggiunta la frase scelta da Davide (versione C): sito senza scopi politici, esercizio di un milanese con l'aiuto dell'IA, chiusa con il finale dei Promessi sposi («Se non v'è dispiaciuta affatto... non s'è fatto apposta»).

## 26/11/2026 · Richiesta di uno studente: incidenti a piazza Spotorno / viale Stelvio
- Davide ha ricevuto una mail (studente del Politecnico, corso di circolazione e sicurezza stradale) che chiede gli incidenti 2016-2026 dell'incrocio con giorno, mese, ora, veicoli, tipo, coordinate, feriti/morti. Niente ancora inviato.
- Nuovo programma incroci/scripts/estrai_incrocio.py (stesso aggancio di analisi.py, codici decodificati dalla scheda metadati, senza età dei conducenti). Uscita: incroci/richieste/incidenti_piazza_Spotorno_viale_Stelvio_2016-2024.xlsx: 91 incidenti, 134 feriti, 0 morti, 2 pedoni feriti; 69 con verbale Spotorno-Stelvio, 22 con via Menabrea / via Thaon di Revel (stessa piazza). Incrocio 27° in città per incidenti 2010-2024 (134).
- Mancano: giorno e ora (non sono nei dati aperti per singolo incidente), coordinate vere (solo punto dell'incrocio), 2025-2026 (microdati non ancora pubblicati, controllato il catalogo Lombardia il 26/11).
- 26/11 10:32: su ordine di Davide mail inviata dalla sua Gmail allo studente (mattia.carrera@mail.polimi.it), con l'Excel allegato, fonte, limiti, richiesta di citare Milano in dati e di tenerci aggiornati. Un primo invio all'indirizzo senza punto è tornato indietro (non recapitato); rimandata subito all'indirizzo giusto.

## 30/11/2026 · Instagram: tema della settimana
- Proposti a Gio 3 temi (stipendi fermi, medico di famiglia, smog). Davide sceglie il 1, stipendi fermi agganciato alla tredicesima (reddito medio 40.889 € nel 2024 come nel 2006 a prezzi di oggi; dipendenti −2%, pensioni +15%), ma per ora IN STANDBY: non preparare il carosello finché non lo dice.
- Lanciati due agenti Fable: correlazioni nascoste tra i dati del sito (_idee/CORRELAZIONI_2026-11-30.md) e ricerca di dati nuovi, liberi o ottenibili da Davide (_idee/DATI_NUOVI_2026-11-30.md).
- 30/11 (dopo): rapporti in _idee/CORRELAZIONI_2026-11-30.md e _idee/DATI_NUOVI_2026-11-30.md. Decisioni di Davide: (1) speranza-vita: correggere il numero di punta (Lambrate-Ortica gonfiato dalle RSA; ultimo diventa Quarto Oggiaro, circa 3,35 anni) con prima/dopo e ok prima di pubblicare; (2) in anteprima: sezione RSA in speranza-vita + slope affluenza in voto-reddito, pagina peste 1630 (peste/), pagina treni e stazioni (stazioni/); (3) poi le altre fonti libere in coda (cause di morte ISTAT, droghe nelle acque, rumore, vigili del fuoco, bombardamenti 1943, affitti dei contratti registrati), tre lavori alla volta. Accesso civico: testi pronti nel rapporto, li manda Davide se vuole.
- 30/11: PUBBLICATE speranza-vita (numero di punta 3,4 anni Pagano–Quarto Oggiaro-Vialba, Lambrate-Ortica senza stima come Morivione, sezione «Dove sono le case di riposo conta») e voto-reddito (slope affluenza Camera 2018-2022 per terzi di reddito, divario 4,5 → 8,8 punti). Card home aggiornata in temi.json. Ok di Davide.
- 30/11: PUBBLICATA peste/ (La peste del 1630, tema cultura, numero in home 176; dati Galli e altri, iScience 2023, Apache-2.0). Aggiunta a menu.js, elenco, temi.json, conta_sito (anni 1630). Il sito ora copre dal 1630: descrizione della home aggiornata in strumenti/sito.py. Ok di Davide.
- 30/11: PUBBLICATA stazioni/ (I treni e le stazioni, tema muoversi, numero in home −27% a Cadorna; Regione Lombardia/Trenord CC0). Aggiunta a menu.js, elenco, temi.json, conta_sito (2015-2025). Ok di Davide.
- 30/11: PUBBLICATO in fogne/ il capitolo «Cosa dicono le fogne» (droghe nelle acque di scarico, EUDA/SCORE 2011-2023); tra i numeri in alto «+79% di cocaina dal 2015» al posto del Lambro «3 su 3». Ok di Davide.
- 30/11: PUBBLICATA bombardamenti/ (Agosto 1943: la Milano bombardata, tema cultura, 119 in home; Comune di Milano CC BY 4.0, storia da M. Colombo). Teatro Dal Verme: nota «ricostruito, oggi è di nuovo un teatro» accanto al nome, su scelta di Davide. Ok di Davide.
- 30/11: PUBBLICATA rumore/ (Il rumore di Milano, tema clima, 47,6% in home; Piano d'azione 2024 Regione, EEA, classificazione acustica Comune). Ok di Davide. Davide: d'ora in poi prima le idee, poi lui sceglie quali pagine fare (niente pagine nuove senza ok).
- 30/11: anteprime pronte di cause-morte/ (tassi per causa a parità di età solo per Lombardia: ISTAT non li dà per Milano) e del capitolo affitti registrati in prezzi-case (contratti nuovi 17,2 €/m² mese contro stima OMI 13,7: +27% per 50 m²; serie 2021-2025). Da approvare.
- 30/11: PUBBLICATI cause-morte/ (Di cosa si muore a Milano, tema persone, 29% in home) e in prezzi-case/ il capitolo sui contratti di affitto registrati (numeri in alto invariati). Ok di Davide. Davide sceglie le prossime idee: C Milano dopo il 2019, F permessi di soggiorno, G fondi europei alla ricerca, H TAC/risonanze (Ospedali) + 5 per mille (Terzo settore).
- 30/11 sera: limite d'uso raggiunto. Anteprima vigili-fuoco/ messa online (2024 come anno pieno: il 2025 ha un buco nei dati da giugno), da approvare. FERMATI a metà, da rilanciare dopo l'azzeramento: dopo-il-2019 (pagina nuova), permessi di soggiorno (capitolo in comunita), fondi europei CORDIS (capitolo in universita). In coda: TAC/risonanze in ospedali + 5 per mille in terzo-settore. File parziali in bozze-grafici/*-v2 e docs/*/data: nulla pubblicato.

## 1/12/2026 · Raccolta di 23 idee e piano
- Raccolte in _idee/raccolta_2026-12-01/ (6 file). Piano deciso con la regola di Davide (prima arricchire pagine esistenti):
  capitoli in pagine esistenti: scuole (edifici MIM + riquadro maturità), rigenerazione (fabbriche storiche), universita (Erasmus + ricerca OpenAlex + fondi CORDIS), caldo (vulnerabilità), verde (orti), prezzi-case (compravendite e mutui + canone concordato), hinterland (proprietà/affitto per comune + costruito GHSL), suolo (costruito dal 1975), censimenti (residenti ANPR oggi), ospedali (donazione organi + TAC/risonanze), negozi (mercati), palazzi (architetti Wikidata), alberi (monumentali MASAF), imprese (partite IVA, solo somme: licenza MEF riservata), anziani (badanti e colf INPS, scaricati da Davide), comunita (permessi di soggiorno), terzo-settore (5 per mille);
  pagine nuove: infortuni (INAIL), dopo-il-2019 (accostamenti);
  scartate: PRG 1953-80 (solo scansioni), qualità della vita UE (Milano non c'è), multe (nessun open data), traffico provinciali (solo post), Terna (già in consumi), fotovoltaico (solo provincia, licenza GSE BY-NC-SA).
- Avviso: la raccolta ha trovato che consumi/scripts/scarica_terna.py (3/11) usava /api/ di dati.terna.it, vietato da robots.txt. Da regolarizzare (scarico a mano di Davide o togliere).
- In costruzione: anziani (badanti), universita, prezzi-case, infortuni. Fogne aggiornata al 2025 in anteprima, in attesa di ok.
- 1/12: PUBBLICATI con ok di Davide: fogne (droghe EUDA edizione 2026 fino al 2025, +106% cocaina dal 2015, sezione «Alcol e fumo», Nosedo 1,09 milioni serviti; pubblicata dall'anteprima approvata cf846dc, non dalla bozza su cui lavora l'agente EGMS), anziani (badanti e colf per età, INPS scaricati da Davide; il capitolo badanti esisteva già dal 15/11 ed è stato esteso), prezzi-case (compravendite e mutui, canone concordato con tabella e mappa dall'immagine di Davide), universita (Erasmus, ricerca OpenAlex, fondi CORDIS: 2,0 miliardi, seconda dopo Roma), infortuni/ pagina nuova (tema sicurezza, 37.078 in home).
- Decisioni: Terna lo scarica Davide a mano (dati.terna.it, energia-elettrica-settore); contatore automatico dei residenti ANPR in home: SÌ (lavoro notturno su GitHub, da fare).
- ISTAT esploradati e sdmx.istat.it irraggiungibili da questo PC (filtro 01a-filtro.istat.it, blocco del collegamento dopo le richieste del 30/11); www.istat.it e demo.istat.it ok. Niente aggiramenti: controllo una richiesta ogni 30 minuti per 24 ore.
- EGMS scaricato da Davide (E42N24 U 2020-2025, 89 MB) in _esplorazione/dati_nuovi/egms_ortho_vertical/; in costruzione capitolo «Il terreno si muove?» in fogne.
- 1/12: PUBBLICATI fogne (capitoli «L'altimetria di Milano» con DTM 5x5 Regione Lombardia CC BY 4.0: media 120,6 m, Duomo 120,4, Monte Stella 182 collina di macerie, pianura 102-143, 2,7 m/km verso sud-sudest; «Il terreno si muove?» EGMS: −0,39 mm/anno, 95% fermo) e censimenti (capitolo «E oggi? Giorno per giorno», ANPR). Attivato il lavoro automatico .github/workflows/anpr_notturno.yml (ogni giorno 11:17 UTC, commit del bot solo se cambia). Contatore NON in home, per scelta di Davide.
- Anteprime online da approvare: scuole (edifici MIM al posto degli ascensori 2020/21, voti di maturità per provincia), hinterland (affitto per comune, costruito dal 1975), suolo (prima del 2006, GHSL: +74% a 40-50 km dal Duomo, Milano +12,9%).
- 1/12: PUBBLICATE scuole (edifici MIM 2024/25 al posto degli ascensori 2020/21, voti di maturità per provincia), hinterland (affitto per comune ISTAT 2021, costruito GHSL 1975-2020), suolo (capitolo «Prima del 2006»). Ok di Davide.
- 1/12: PUBBLICATI rigenerazione (fabbriche storiche, geoportale Comune CC BY 4.0), verde (orti: mappatura Politecnico 2017 su Zenodo CC BY 4.0 contro statistiche del Comune), negozi (mercati: banchi, agricoltori, quartieri senza mercato e minuti a piedi; corretto il tooltip della mappa che mostrava solo i banchi alimentari). Ok di Davide.
- 1/12: PUBBLICATI caldo (chi lo soffre di più: indice di Dunne e altri, Zenodo CC BY 4.0), palazzi (chi ha disegnato Milano, Wikidata CC0, copertura 27%), alberi (26 monumentali dall'elenco nazionale MASAF CC BY 4.0). Ok di Davide. Anteprime online: ospedali (donazione organi + grandi macchine), comunita (permessi di soggiorno, solo Milano: mancano paesi e altre province perché ISTAT è bloccato), terzo-settore (5 per mille), imprese (partite IVA, solo somme annue).
- 1/12 sera: il Validatore HTML falliva dalle 10:46 (mail "run failed" a Davide). Causa: un blocco <style> dentro un <div> in docs/anteprima/home-contatore/ (anteprima scartata da Davide). Spostato nel <head>. Trovato con html-validate lanciato in locale con Node portatile (nodejs.org, impronta verificata) nello scratchpad: il registro di GitHub si tronca prima delle pagine di anteprima. Lezione: prima di ogni push lanciare html-validate in locale.
- 1/12 sera: PUBBLICATI ospedali (grandi macchine Ministero Salute + donazione organi CNT 2024), comunita (permessi di soggiorno ISTAT, solo Milano), terzo-settore (5 per mille 2025), imprese (partite IVA MEF, solo somme annue), dopo-il-2019/ pagina nuova (32 misure, 2019 = 100, tema persone, +27% turisti in home). Validatore locale 0 errori prima del push. Ok di Davide.

## 1/12/2026 — Consumi: Terna senza API
- Dati Terna per settore ora dalle esportazioni Excel scaricate a mano da Davide dal centro download (Milano e Monza e della Brianza, 2000-2025), programma consumi/scripts/terna_da_excel.py. Il vecchio scarica_terna.py usava /api/, vietato dal robots.txt: bloccato. Pagina ferma al 2024; differenze col vecchio al massimo 1,3 GWh (revisioni Terna), nessuna frase cambiata. Commit d1ccef0, validatore verde.
- Stesso giorno, ok di Davide senza anteprima: aggiunto il 2025 (totale Milano + Monza 20.401 GWh). Commit cd43c03.

## 1/12/2026 — Jet privati su Linate (idea da EUNUCO)
- Studio di fattibilita in _idee/jet_privati_fattibilita.md: fattibile con limiti (adsb.lol 2023-2026 ODbL, OpenSky Zenodo 2019-2022 non commerciale, totali SEA Prime per controllo). Davide: per ora no, nulla scaricato.

## 1/12/2026 — Tre idee da EUNUCO: fattibilita
- Luna cane o bambina (_idee/nomi_cani_bambini_fattibilita.md): a Milano nessun dato aperto ne sui nomi dei nati (solo classifiche nei comunicati) ne sui cani (anagrafe ATS chiusa). Aperti: Zurigo (cani 2014-2025 e nati 1993-2025, CC0), Basilea, New York. Nota: l agente ha fatto poche richieste a /api/ del catalogo di Zurigo, vietato ai crawler dal robots.txt: da non ripetere.
- Milano di notte (_idee/milano_notte_satellite_fattibilita.md): fattibile solo la storia della citta intera e dei LED (Black Marble 2012-2025, serve account Earthdata gratuito di Davide); quartieri, lockdown e luminarie non reggono.
- 118 per ora (_idee/areu_118_fattibilita.md): non fattibile con dati aperti; solo ds516 Comune 2004-2015 annuale; servirebbe richiesta ad AREU.
- Davide: per ora no a tutte e tre (nomi, notte, 118). Restano salvate in _idee/.

## 1/12/2026 — Tutti gli Ambrogini (idea da EUNUCO, scadenza 7/12)
- Fattibilita in _idee/ambrogini_fattibilita.md: fattibile 2008-2026 (Wikipedia CC BY-SA 1.078 voci 1946-2025, completa dal 2008; motivazioni 2007-2023 da copie web.archive.org delle pagine del Comune; 2026: 43 premiati annunciati il 12/11). Dal 1946 non fattibile (1950-1966 vuoti).
- Davide: si, anche gli anni prima del 2008 (buchi dichiarati; conti per decennio solo dove completo). Avviata la tabella in ambrogini/ (agente Sonnet). Anteprima entro 5-6/12, online solo dopo ok.
- Tabella pronta: 4.693 premiati 1946-2026 (PDF ufficiale "Tutti i premiati fino al 2011" in archivio copre anche 1950-1966), 71 anni completi e 10 parziali; 2024-2026 tornano coi totali dichiarati (41, 42, 43). Controllo mio: nessun anno mancante, nessun doppione, campione coerente. Avviata la bozza della pagina (agente Sonnet), anteprima in docs/anteprima/ambrogini.
- Anteprima online: milanoindati.it/anteprima/ambrogini/ (commit 8a55e8d). Aggiunto da me il titolo del primo grafico (73 l anno negli anni 50-60, max 140 nel 1953, circa 40 dal 2016).
- 2/12: PUBBLICATA Tutti gli Ambrogini (docs/ambrogini/, tema cultura, menu ed elenco), ok di Davide "pubblica subito". Commit bef641a. Motivazioni del Comune e raw restano fuori dal repo. Da rifare il 2026 quando esce l elenco ufficiale del Comune.
- 2/12: ISTAT di nuovo raggiungibile (1/12 22:00). Davide: "prendine il più possibile": agente che scarica in istat_scarico_2026-12/ con una richiesta ogni 20 s, stop al primo segnale di blocco.
- 2/12: idea alberi da EUNUCO: la pagina alberi/ copre gia quasi tutto. Davide: si a due capitoli nuovi (tempesta luglio 2023: -7.296 tra 3/2023 e 3/2024; cosa si pianta oggi). Agente Sonnet sulla bozza, anteprima prima di pubblicare.
- 2/12: Davide: ISTAT su Milano tutto il giorno, finche non si blocca o finiscono i dati; catalogo aggiornato man mano (istat_scarico_2026-12/CATALOGO.md), analisi insieme a fine scarico. Tolto il tetto di 6 ore, stesse regole (1 richiesta ogni 20 s, stop al primo blocco).
- 2/12: anteprima alberi con capitoli tempesta (spariti 15.249 nel 2023-24 contro 6.989 nel 2024-25; Comune 5.426 caduti, da giornali) e cosa si pianta oggi. Numero in alto viola: da -3.910 a -7.296. Commit 73edf61.
- 2/12: PUBBLICATI i capitoli alberi (tempesta, cosa si pianta), ok di Davide.

## 2/12/2026 pomeriggio
- Contatore ANPR: GitHub ha saltato il run programmato delle 11:17 UTC; avviato a mano alle 15:24, salvato "Residenti ANPR del 2026-12-02". Aggiunto un secondo orario di riserva (15:47 UTC) nel workflow: se il dato e' gia' salvato non fa nulla.
- ISTAT 2/12 sera: Davide allarga a "tutto tutto tutto" (anche vita quotidiana, cultura, sport), avanti tutta la notte. Scarico affidato a istat_scarico_2026-12/scripts/supervisore.py (processo staccato, 30 s tra richieste, pause 30/60 min dopo due timeout, stop vero solo 429/403/filtro o servizio giu' >2 h). Piano ~3.500 richieste (>26 ore). Update ogni 30 min a Davide (senza notifica 00-07). Avviato agente di analisi: idee in istat_scarico_2026-12/analisi/IDEE.md.
- 2/12: anteprima lavoro, capitolo nuovo "Quanto hanno studiato i milanesi" (idea 3 ISTAT): laureati ogni 100 residenti di 25-49 anni 2018-2024, censimento permanente (DF_DCSS_ISTR_LAV_PEN_2_TV_1, controllo con TV_2): Milano 43,3 -> 49,9, Citta metropolitana 39,9, Lombardia 32,1, Italia 29,3. Programma lavoro/scripts/05_laureati.py -> docs/lavoro/data/laureati.json; bozza bozze-grafici/lavoro-v2 ripartita da docs (era piu vecchia). Validatore 0 errori. Non pubblicato.
- Scelte: un grafico a quattro linee (comune, Citta metropolitana, Lombardia, Italia); donne e uomini non nel grafico (sarebbero 8-12 linee) ma nella nota e nel riquadro al tocco (Milano 2024: donne 54,6, uomini 45,4); capitolo dopo "Che cosa fanno i milanesi"; settimo numero in alto (49,9) a tutta riga; 3 limiti nuovi (stime, cosa conta come laurea, chi arriva e chi parte); differenze nella nota calcolate sui valori arrotondati (6,6 punti, non 6,5).
- 2/12: anteprima ISTAT idee 2 e 11 come DUE CAPITOLI NUOVI di economia/ (non pagina nuova: economia/ copre gia' occupati e settori): "Un milione di posti di lavoro in citta'" (addetti imprese comune 780.285 -> 1.022.833, +31,1% contro +12,7% Italia, milione superato nel 2023) e "Milano capitale della consulenza" (quota comune sugli addetti italiani: consulenza 21,6%, pubblicita' 28,5%, tutti i settori 5,4%). Dati da economia/scripts/04_addetti_asia.py (ASIA unita' locali, controlli totale=sezioni=divisioni, TERRIFDATA e file a 3 cifre) in docs/economia/data/addetti*.
- Scelte: trasporto aereo escluso (effetto sede, +515%); in nota la consulenza senza le sedi centrali (70.2: 53.711, 21,8%); due numeri in alto in piu' (8 riquadri); bozza ripartita da docs/economia/ (la vecchia bozza del 10/11 era superata). Non pubblicato.
- 2/12 sera: ANTEPRIMA comunita (non pubblicata) con due novita dai dati ISTAT del 2/12: capitolo nuovo "Oltre la cittadinanza" (29,6% dei residenti del comune con almeno un genitore nato all'estero nel 2023, 27,7% nel 2021, Italia 16,1%; bambini 0-9 anni 40,9%) e grafico delle partenze per l'estero in testa al capitolo "I milanesi all'estero" (provincia: 9.567 italiani cancellati nel 2024, 2.285 nel 2002; 18-39 anni 5.997; 2025 provvisorio 7.703). Dati da comunita/scripts/istat_origini_partenze.py -> docs/comunita/data/genitori_estero.json e partenze_estero.json, controlli superati.
- Scelte: le partenze sono un grafico dentro il capitolo esistente sui milanesi all'estero (non un h2 nuovo, per non duplicarlo), con l'intro riscritta "due misure diverse"; barre per eta' rosse (Milano) con tacca nera dell'Italia; limite "cittadinanza non e' origine" collegato al capitolo nuovo; tre limiti, due voci di "Parole usate", due righe di "Come e' fatto", fonti e file aggiornati. Riserva di spazio e blocco statico non rigenerati (da fare alla pubblicazione).

## 2/12/2026 — Dove va il 5 per mille (pagina nuova, anteprima)
- Bozza in bozze-grafici/cinque-per-mille-v2/, dati da cinque-per-mille/scripts/build_pagina.py (CSV AdE 2019 ed. 29/9/2026 e 2025 ed. 5/11/2026 copiati in cinque-per-mille/raw/), anteprima docs/anteprima/cinque-per-mille/. Capitoli: Milano 164,1 mln (27,2%), AIRC 50%, giganti (>=10.000 firme) 85% / 2.172 realta cittadine 15%, euro per firma (EY 1.005), crescita 2019-25 +24,4 mln (63% AIRC), Comune 429.529 euro.
- Righe R (significato ignoto) tenute nei totali ma segnate a parte: escluderle toglierebbe Medici senza frontiere a Roma. Validatore 0 errori. Non pubblicata: da mostrare a Davide.
- 2/12 sera: aggiunti AF2022-2024 (scaricati a mano da Davide), controllati con cinque-per-mille/scripts/controlla_anni.py (parti complete, colonne uguali, R solo nel 2025). Serie nella pagina: Milano ferma 139,7-142,8 mln dal 2019 al 2024, +22,1 nel 2025; Comune di Milano primo nel 2019, 2023, 2024, Roma nel 2022 e 2025. cerca.json 342 KB, validatore 0 errori.

## 2/12/2026 — Senza dimora: capitolo «Fuori da una casa» (anteprima)
- Bozza bozze-grafici/senza-dimora-v2/ (ripartita da docs, era più vecchia), dati docs/senza-dimora/data/fuori_casa.json da senza-dimora/scripts/fuori_casa.py (tabelle ISTAT per comune 2021-2024): campi attrezzati 778 -> 540 (96% cittadinanza italiana), strutture per immigrati 2.702 -> 3.963 (+47%, strutture 32 -> 63), senza tetto 8.545 -> 9.617. Validatore 0 errori, controllo.py senza problemi; anteprima docs/anteprima/senza-dimora/.
- Scelte: barre 2021 (grigio) contro 2024 per i tre gruppi, note numerate; il 96% di italiani non è spiegato (i dati danno solo la cittadinanza), solo confronto Lombardia 95% e Italia 82%; il calo 10.038 (2023, sezioni) -> 9.617 (2024, tabella per comune) segnalato con prudenza; nessun riquadro nuovo in alto; riserva di spazio, blocco statico e SEO non rigenerati (da fare alla pubblicazione).
- 2/12: ANTEPRIMA turisti (non pubblicata), capitolo nuovo "Dove dormono" (idea 8 ISTAT): alberghi e posti letto per categoria nel comune 2013-2025 (122_54_DF_DCSC_TUR_1, controllo con il file a 4 territori): 5 stelle 16 -> 33, 4 stelle 127 -> 169, 1-2 stelle 130 -> 127, tutti 442 -> 512; dei 70 alberghi in piu' 59 sono a 4-5 stelle, l'86% dei posti letto in piu' e' a 4-5 stelle. Programma turisti/scripts/11_alberghi_categorie.py -> docs/turisti/data/alberghi.json; bozza bozze-grafici/turisti-v2 ripartita da docs/turisti (la vecchia del 15/11 era superata).
- Scelte: linee con il 2013 = 100 (5 linee: 5, 4, 3, 1-2 stelle, residenze) e un menu alberghi/posti letto; settimo numero in alto (33) a tutta riga; calo dei posti letto 5 stelle nel 2025 (7.418 -> 6.759, camere -329, letti per camera fermi a 2,1) e salto dei posti letto a 1 stella (1.540 nel 2022 -> 3.821) non spiegabili coi file: nei limiti; altri esercizi 2025 (9.442 -> 29.973) esclusi, solo nei limiti.

- 2/12 sera: ANTEPRIMA scuole (non pubblicata), capitolo nuovo "Alunni con disabilita" (idea 4 ISTAT) dopo "Punteggi e stranieri in classe": medie provincia 49,1 -> 73,6 ogni 1.000 iscritti (2014/15 -> 2024/25), Lombardia 70,8, Italia 59,6; bottoni per infanzia/primaria/medie/superiori, un solo grafico. Dati da scuole/scripts/disabilita_istat.py -> docs/scuole/data/disabilita_istat.json. Bozza ripartita da docs/scuole/ (la vecchia del 1/12 era piu vecchia).
- Dubbi risolti con file locali: unita = per 1.000 iscritti (ricavata: FOR della stessa tavola e' per 100, ALL = media PUB/PRI pesata con gli iscritti, quota Italia 4 ordini 4,5% nel 2023/24); TIME_PERIOD N = a.s. (N-1)/N (iscritti ISTAT provincia = file MIM dell'anno che finisce in N, scarto <0,5%). Entrambi scritti nei limiti come ricavati. Avviso "certificazioni, non salute" in testa al capitolo.

## 2/12/2026 — Case ed energia: sole e teleriscaldamento dopo il 2018 (anteprima)
- Bozza bozze-grafici/case-energia-v2/ ripartita dalla pagina pubblicata; dati da case-energia/scripts/03_istat_energia.py (ISTAT URBANENV_8, _10, _7) in docs/case-energia/data/istat_energia.json + 2 CSV. Nuovo grafico "pannelli" in "E fuori casa": fotovoltaico da 23 a 71 MW (2018-2024, 52,1 kW ogni 1.000 ab.), circa 4.100 impianti; tolta la frase "il solare del Comune è fermo al 2018".
- Scelte: niente grafico in più; il grafico del teleriscaldamento esistente è allungato al 2024 con ISTAT (237.127 abitanti, 17,3%; metri cubi 2017-18 identici al Comune, 2022 mancante, riga "nessun dato"); colonnine ISTAT (_9) usate solo come controllo; gas (_7) non messo; confronto "poco più dell'1% dell'elettricità" con ore di sole 1.000-1.300 dichiarato nei limiti. Validatore 0 errori. Non pubblicata.
- 2/12 sera: pubblicati lavoro (laureati), comunita (origine genitori, partenze), economia (addetti, consulenza), cinque-per-mille (pagina nuova, anni 2019 e 2022-2025 scaricati a mano da Davide), senza-dimora (fuori da una casa). DA FARE a scarico ISTAT finito: verificare sulla nota ISTAT la definizione di "campi attrezzati" (senza-dimora) e l unita di misura della disabilita (scuole).


## 2/12/2026 — Incroci: capitolo «Milano e l’Italia» (anteprima)
- Bozza bozze-grafici/incroci-v2/ ripartita dalla pagina pubblicata (vecchia bozza salvata come index_2026-11-09.html); dati da incroci/scripts/italia_mortalita.py (ISTAT 41_287 INDINCIDENT_1 e _2, 41_983 INCIDMORFER_COM_1) in docs/incroci/data/italia_mortalita.json. Nuovo h2 tra «Anno per anno» e «Dove succedono»: linee 2001-2025 dei morti ogni 100 incidenti per Italia, Lombardia, provincia, comune; 2024 provincia uno ogni 142 (non 141: IDEE troncava, 100/0,70638=141,6), Italia uno ogni 57; 2025 190 contro 62, comune 359.
- Scelte: codice strada 9 = totale verificato nello script (sta tra 1, 2 e 3), i codici 1-3 non usati; comune ISTAT 2010-2024 identico ai microdati Regione della pagina (controllo); 21 contro 23 morti 2025 spiegati nei limiti solo con ciò che dicono i file (21 = Polizia Locale provvisorio, 23 = ISTAT non segnato provvisorio, entrambi a 30 giorni, ISTAT per luogo dell'incidente; ISTAT più alto in 23 anni su 25); velocità come ipotesi dichiarata. Validatore 0 errori. Non pubblicata.
- 2/12: ANTEPRIMA nascite (non pubblicata), capitolo nuovo "Sposati o no" dopo "Le mamme" (al posto dell'idea 12 sui papa', giudicata debole): nati da genitori non sposati in provincia di Milano 21,3% (2009) -> 42,2% (2025), 8.990 su 21.316; coppie italiane 22,5 -> 48,3, coppie straniere 29,8, miste 27,5; Lombardia 41,7, Italia 44,1. Programma nascite/scripts/06_genitori_sposati.py (NATI2_6 e NATI2_9, controlli con NATI2_1, _2, _8) -> docs/nascite/data/genitori_sposati.json; bozza bozze-grafici/nascite-v2 ripartita da docs. Validatore 0 errori, controllo.py senza problemi.
- Scelte: un grafico a 4 linee dal 2009 (prima: provincia con Monza fino al 2001 e calo inspiegato 2008-09, 26,8 -> 21,3, quasi tutto nelle coppie straniere); "fuori dal matrimonio" = tutti meno nati da genitori sposati tra loro (definizione ISTAT, comprende il 5,2% con un solo genitore sposato); salto 2020-21 segnalato con nota 1 e nei limiti; ottavo numero in alto (42%), su desktop largo due colonne; riserva di spazio, blocco statico e SEO non rigenerati (da fare alla pubblicazione).
- 2/12: ANTEPRIMA pagina nuova "Come stanno i milanesi" (bozze-grafici/come-stanno-v2/, dati in data/ da come-stanno/scripts/build_dati.py; nessuna voce in menu/temi): 3 capitoli. Su chi contare (BEST_PPC_3/4/5: senza parenti 14,6% Milano vs 11,5% Italia, 11,9% Lombardia, uguale nei 3 anni; amici 14,1 vs 15,0; vicini 28,5 vs 27,6), voto alla vita (BEST_PPC_2: 8-10 51,4 vs Lombardia 55,4 e Italia 53,8; voto 10 9,6 vs 13,1), famiglie di una persona (DCSS_FAMIGLIE_TV_1: 55,8% vs 38,8 e 38,2; 414.183 soli = 30,3% dei residenti).
- Scelte: codici risposta da CL_SI_NO (0 no, 1 si, 5 non risponde, 6 "non so" non contato, detto nei limiti); controllo con Bes dei territori 05REL011P/012P/013P e 08BSO001P, tutto uguale tranne voto 8-10 Italia (Bes 55,0 vs 53,8, dichiarato nei limiti); niente spesa sociale dei comuni (euro di anni diversi) ne' Bes gia' in benessere/; rimandi a censimenti/#famiglie, reati-citta/#percezione, anziani/.
- 2/12 sera, idee ISTAT completate (tutte pubblicate con ok di Davide): turisti (dove dormono), scuole (alunni con disabilita), case-energia (fotovoltaico, teleriscaldamento al 2024), incroci (Milano e l Italia), nascite ("Dentro e fuori dal matrimonio", scelto da Davide al posto dei papa piu grandi), pagina nuova come-stanno. Da aggiungere a come-stanno quando lo scarico li prende: anziani soli (DF_DCSS_POPHH_PHH_1_GC). Il validatore su GitHub a volte parte in ritardo sui push: controllato a mano.
- Aggiunta su richiesta di Davide: una frase sul gas consumato in città in "Come si scalda la casa" (circa 1.030 milioni di m³ nel 2016, 882 nel 2024, −14%, ISTAT URBANENV_7, tutti gli usi, dipende dagli inverni), più un limite dei dati; numeri dallo script 03_istat_energia.py (gas_milioni_m3, gas_var_pct, controllo in tep per km²). Bozza ripartita dalla pagina pubblicata alle 19:06.
- 4/12: ANTEPRIMA capitolo nuovo "Quanti autori si trovano" nella pagina reati (bozze-grafici/reati-v2/, ripartita da docs/reati/index.html; dati docs/reati/data/autori_noti.json da reati/scripts/autori_noti.py, tavole ISTAT DCCV_DELITTIPS 1/2/3/5/6): Milano 2025 autore noto 13,4% di 139.699 delitti (furti 4,0, borseggi 1,9), solo Roma peggio (11,9), Italia 20,4; pallini per tipo Milano vs Italia + tabella 7 citta.
- Scelte: un grafico per tipo (il tipo spiega la quota: stupefacenti 95,5, furti 4,0) e citta in tabella; AUTVITTPS non usato (province, 2024, nazionalita gia esclusa dalla pagina); nota che Milano e ultima tra le 7 per lesioni, minacce, percosse e truffe; limite "Il 2025 non c'e" riscritto (2025 solo per gli autori) e tolto "quadretti" dal metodo; contrabbando 2016 incoerente nella fonte, non usato.
- 4/12: ANTEPRIMA capitolo nuovo "Quanto vale un'ora di lavoro" in occupazione (bozze-grafici/occupazione-v2/, ripartita dalla pagina pubblicata del 24/11; idea 1 di IDEE_2.md): paga oraria lorda mediana dei dipendenti privati 2023, provincia di Milano 14,70 EUR nati in Italia vs 10,97 nati all'estero (-25,4%, Italia -10,9%, prima tra 10 province); con scelta tra mediana, 10% pagati meno (-11,1%) e 10% pagati di piu' (-48,3%). Dati da occupazione/scripts/03_paga_oraria.py (RACLI_10, controlli con RACLI_8, RACLI_9 e RACLI_2) in docs/occupazione/data/paga_oraria.json e .csv.
- Scelte: nessun file incrocia nascita con eta', titolo di studio o mestiere (con il sesso solo l'Italia: uomini -13,1%, donne -8,9%), quindi la composizione e' mostrata con i decili (distanza piccola in basso, grande in alto) e con l'eta' a Milano non incrociata; titolo di studio non usato (codici 11/13/7 non confermati); 4 limiti nuovi (solo privati, paga per ora, non e' per forza discriminazione, nati all'estero non stranieri) e "Che cosa manca" aggiornato; nessun numero in alto aggiunto; riserva di spazio, blocco statico e SEO non rigenerati (da fare alla pubblicazione).
- 4/12: ANTEPRIMA capitolo nuovo "Le case vendute davvero: l'indice ISTAT" in prezzi-case (bozze-grafici/prezzi-case-v2/, ripartita da docs/prezzi-case/index.html; idea 5 di IDEE_2.md; dati docs/prezzi-case/data/indice_istat_pagina.json e indice_istat_trimestri.csv da prezzi-case/scripts/15_indice_istat.py, IPAB_6/7 con controlli su IPAB_1 e FOI): provincia di Milano +72% dal 2015 al 2025 (Italia +16%), inflazione tolta +42% (Italia -4%), esistenti +76% e nuove +56%, quotazioni OMI 31 zone +47%.
- Scelte: un grafico a tre pannelli sullo stesso asse (Milano e Italia con la linea senza inflazione; esistenti e nuove; indice e quotazioni), 2015 = 100 dalle medie annue; capitolo dopo le compravendite; altre citta' assenti nei file (solo IT e ITC45), detto nel testo; inflazione = FOI nazionale della pagina, non quello di Milano; nei limiti il 2015 come anno piu' basso (crescita anche dal 2010: +34%).
- Correzione chiesta dal coordinatore: nel grafico a pallini dei delitti con autore noto i valori vanno sulla riga del nome, a destra (Milano in rosso grassetto, "Italia" in grigio piu piccolo) e i pallini usano tutta la larghezza: nessuna etichetta tocca piu i pallini; griglia solo nella fascia dei pallini.
- 4/12: ANTEPRIMA pagina nuova "La spesa sociale del Comune" (bozze-grafici/spesa-sociale-v2/, dati in data/ da spesa-sociale/scripts/build_dati.py; nessuna voce in menu/elenco/temi): 4 capitoli da IDEE_2 idea 2, ISTAT SPESESERSOC1_4 2023. Grandi citta' (Milano 225 EUR/ab, 5a su 7: Bologna 479, Firenze 300, Torino 297, Roma 271; Italia 160, Lombardia 172), serie 2015-2023 in euro di oggi (249 -> 230 EUR del 2025, -7,8%; in euro di allora +9,2%), per area (famiglie e minori 50%, nidi ~meta'; immigrati 13 EUR/ab vs Bologna 122; disabili 43 vs Italia 45), quota utenti 12,0% (piu' alta delle 7; 23,8 mln nidi + 17,8 mln anziani, quasi tutto rette residenziali).
- Scelte: prezzi con FOI di Milano (ITC45, indice generale, 2015=100, euro del 2025) e non il FOI nazionale di bilancio-comune (con quello -8,0%, detto nei limiti); serie da 2015 come bilancio-comune (2013-14 nei limiti e nel CSV); aree per abitante = EXPTPOP x quota dell'area (sommano al totale, diverso dagli indicatori ISTAT per popolazione di riferimento); controlli: totale = comune+utenti+SSN (EXPESTIM di Firenze gia' dentro), 7 aree = totale, servizi famiglie = area, nidi identici a SERVSOCEDU1_3 per tutte le citta', 224,9 EUR dal bilancio demografico; avviso prudente sulle rette anziani registrate solo a Milano; rimandi a bilancio-comune, anziani, poverta-educativa, senza-dimora, terzo-settore.
- 4/12: ANTEPRIMA capitolo nuovo "La provincia fino al 2025" in costruzioni (bozze-grafici/costruzioni-v2/, ripartita da docs/costruzioni/index.html del 24/11; idea 8 di IDEE_2.md): abitazioni nei nuovi edifici residenziali autorizzati, Citta' metropolitana di Milano 3.241 nel 2025, -48% dal 2022 (6.257), Italia -13%; con le medie 2023-25 su 2017-22 Milano -30%, Italia -2%; colonne 2010-2025 piu' 10 riquadri piccoli (Italia e 9 province). Dati da costruzioni/scripts/permessi_istat_2025.py (RESID_CONSTR_1, controlli con _6, _7 e con lo scarico ISTAT del 1/11) in docs/costruzioni/data/permessi_istat.json e permessi_istat_province.csv.
- Scelte: la pagina usava gia' i permessi ISTAT 2022-2024 nel capitolo dell'inchiesta (lasciato com'e'): il capitolo nuovo li allunga al 2010-2025 e aggiunge le province, senza ripetere; per Roma (-51% ma +3% con le medie) e Napoli/Torino (-30%/-29% con le medie, come Milano) il testo lo dice; confronto citta' (Comune, -2.858 tra 2022 e 2024) e provincia (ISTAT, -2.705) scritto come approssimato; inchiesta solo come vicinanza di date (la pagina ne parla gia'); 6 limiti nuovi (autorizzate non costruite con la durata prevista in Italia, SCIA nei dati ISTAT, ampliamenti esclusi, 2025, province piccole); nessun numero in alto aggiunto; riserva di spazio, blocco statico e SEO non rigenerati.
- 4/12: ANTEPRIMA capitolo nuovo "Sposi di due paesi" in matrimoni (bozze-grafici/matrimoni-v2/, ripartita da docs/matrimoni/index.html; idea 7 di IDEE_2.md; dati docs/matrimoni/data/sposi_stranieri.json e sposi_stranieri_2004_2024.csv da matrimoni/scripts/sposi_stranieri.py): linee 2004-2024 della quota di matrimoni con almeno uno sposo straniero, provincia di Milano 27,7% nel 2024 (1.905 su 6.889), Italia 16,9%, Firenze 25,9% e altre sei province in grigio; note su 2009-2011, sorpasso su Firenze nel 2019 (massimo 32,8%), tipi di coppia 2024, citta' 32,4% (Comune); unioni civili 2018-2024 con almeno un partner straniero 28,2% contro 20,0% in Italia.
- Scelte e correzioni: nel file SDMX ITC45 2004-2008 comprende Monza e Brianza (IDEE_2 dava 19,0% nel 2004 e 9.982 coppie italiane nel 2008 con i vecchi confini): tolto IT108, il risultato coincide voce per voce (504 valori) con la tavola MA3 etichettata; codici tipi di coppia confermati (1 lui it./lei str., 2 lui str./lei it., 3 entrambi str., 4 entrambi it.); unioni civili 10 misti, 11 due stranieri, 12 due italiani (confronto col Comune ds398); coppie italiane: da 8.097 (2007) a 4.984, -38%, non 'dimezzate'.
- 4/12: ANTEPRIMA pagina nuova "Interruzioni di gravidanza" (bozze-grafici/ivg-v2/, scheletro da docs/ambrogini, dati in data/ da ivg/scripts/build_ivg.py; nessuna voce in menu/elenco/temi): idee 3 e 6 di IDEE_2, 4 capitoli. Tasso calcolato (IVG residenti / donne 15-49): Milano 10,3 -> 6,2 per 1.000 dal 2010 al 2024 (-40%, calo piu' forte tra le 7 grandi citta'; Italia 5,7); 4.660 IVG in provincia, 24,8% da altre province; attesa oltre 14 giorni 32,7% (Lombardia 28,1, Italia 17,9; 2010 41,9 vs 38,2); farmacologico 52,1% (Italia 64,2, piu' bassa delle 7 citta'); eta': 15-19 anni -58%.
- Scelte: tono neutro (interruzione volontaria di gravidanza, metodo farmacologico/chirurgico, mai "aborto" o "pillola abortiva"), nessun cenno all'obiezione di coscienza (non nei dati), niente cittadinanza e stato civile (quote non tassi, rischio di letture sbagliate), eta' <15 e 50+ escluse; codici luogo dell'IVG (PBHOSP, PUBOPCC...) non usati perche' senza etichette; tasso con popolazione ricostruita 2010-2018 (scarto max 0,3 dal tasso ISTAT di Italia e Lombardia).
- 4/12: ANTEPRIMA capitolo nuovo "Ricoveri obbligatori in psichiatria" in ospedali (bozze-grafici/ospedali-v2/, ripartita da docs/ospedali/index.html; idea 9 di IDEE_2.md; dati docs/ospedali/data/tso_psichiatria.json e .csv da ospedali/scripts/09_tso_istat.py, OSPDISTPSICHRIC 1/2/3/5/6/8 e OSPDISTPSICHRES 2/7): nelle strutture della provincia ricoveri con TSO 557 -> 163 dal 2010 al 2021 (-71%; Italia -42%), ricoveri ordinari per disturbi psichici 12.301 -> 8.095 (-34%; Italia -33%), quota TSO 4,5 -> 2,0 su 100 (Italia 4,6 -> 3,9); 2019 gia' -50%.
- Scelte: provati sui totali (1) ricoveri, non persone (TSO/ricoveri ordinari x100 = percentuale ISTAT in 182 casi) e (2) luogo del ricovero, non residenza (residenti - fuga + attrazione = ricoveri in provincia); serie dal 2010 e non dal 2005 perche' fino al 2009 ITC45 comprende Monza e Brianza (ricoveri 19.521 -> 16.291 + 2.924 di IT108): il -77% dal 2005 dell'idea mescola due territori, detto nei limiti; un grafico a due pannelli sullo stesso asse (TSO; tutti i ricoveri), Milano e Italia, 2010=100; capitolo 6 in fondo alla pagina; definizione del TSO nel sottotitolo e in Parole usate; numeri delle altre sei province solo nella nota (Napoli calo piu' forte, Bologna in aumento).
- 4/12: ANTEPRIMA capitolo nuovo "Cosa cresce sui campi" in suolo (bozze-grafici/suolo-v2/, ripartita da docs/suolo/index.html del 1/12; idea 12 di IDEE_2.md), dopo "Milano e i comuni intorno": sei riquadri a linee 2010-2025 (indice 2010=100, stessa scala) per riso, mais da granella, mais da foraggio, prati permanenti, frumento, soia, provincia di Milano contro Lombardia e Italia; riso 12.828 ha nel 2025 = 5,5% dell'Italia, mais da granella -24% dal 2010 (Lombardia -43%, Italia -42%), mais da foraggio +37%, frumento -43%; legame col suolo: le sei colture perdono 9.702 ha dal 2012, il suolo consumato nella citta' metropolitana sale di 1.934 ha lordi (al massimo il 20% del calo). Dati da suolo/scripts/coltivazioni_istat.py (DCSP_COLTIVAZIONI_2, controllo con _1, confronto con l'indagine aziende SPA 2023) in docs/suolo/data/coltivazioni.json e coltivazioni_2010_2025.csv.
- Scelte e correzioni: serie da 2010 e non da 2006, perche' fino al 2009 ITC45 comprende quasi certamente Monza e Brianza (quota su Lombardia crolla nel 2010 per mais 9,1->7,6, frumento 10,9->7,5, prati 8,1->6,8, non per il riso; come nel file matrimoni): il "mais dimezzato dal 2006" di IDEE_2 (23.520 -> 11.345 nel 2026) non si usa, detto nei limiti; 2026 provvisorio solo nella nota; niente totale di tutte le colture (voci dei foraggi cambiano negli anni); capitolo in suolo e non in verde (nessuna pagina sull'agricoltura in temi.json); nessun numero in alto aggiunto; riserva di spazio, blocco statico e SEO non rigenerati.
- 4/12: ANTEPRIMA capitolo nuovo "Milano e le altre citta'" in metro (bozze-grafici/metro-v2/, ripartita da docs/metro/index.html del 24/11; idea 10 di IDEE_2.md; dati docs/metro/data/citta_tpl.json da metro/scripts/citta_tpl_istat.py): barre orizzontali dei passeggeri di tutti i mezzi pubblici nel 2024 fatto 100 il 2019 in 7 citta' (ISTAT URBANENV_13, LOCTP): Milano 79% (748 -> 588 mln), Torino 95%, Bologna 95%, Roma 88%, Napoli 70%, Firenze 116%, Genova 112%; per Milano seconda barra col conto ATM (Carte della Mobilita', 806,5 -> 675,0 mln = 84%; 86% nel 2025); note su 430 passeggeri per abitante (prima citta') e riquadro 'Due conti per Milano'; 4 limiti nuovi, voce in Parole usate, Come e' fatto, File e fonti.
- Scelte: unita' di LOCTP confermata senza metadati (LOCTP x 1e6 / TOTDEPC = residenti ISTAT di ogni citta' entro lo 0,4%; TOTDEPC 2013-18 come ds1547 del Comune entro l'1,2%): milioni di passeggeri l'anno, tutti i mezzi del comune, metro' non separato; ISTAT e' tra 85% e 89% di ATM dal 2017 ma 93% nel 2019 (e +32% contro +13% dal 2016 al 2019), quindi il 79% e' mostrato accanto all'84% di ATM e non da solo; Firenze (+38% 2023-24, 2023 stimato) e Genova (2022 triplicato) segnalate come salti; capitolo messo dopo 'La rete cresce, i passeggeri no'; nessun numero in alto aggiunto; riserva di spazio, blocco statico e SEO non rigenerati.
- 04/12/2026 auto (anteprima, storia wow 12): nuovo capitolo 'I taxi' in bozze-grafici/auto-v2 (ripartita da docs/auto), dati da auto/scripts/taxi.py -> docs/auto/data/taxi.json (ISTAT URBANENV_13: TAXILIC, LICHYB). Milano 4.853 licenze nel 2024 (4.855 nel 2012, sempre tra 4.852 e 4.855), 3,6 ogni 1.000 abitanti (la piu' alta delle sette citta'), 4.013 per auto ibride = 82,7%, Napoli 2,4%; collegati carburante delle auto private (ibride+elettriche 12% in provincia) e tariffe taxi di costo-vita (+25% 2012-2024 contro +22,5%).
- Scelte: pagina auto e non sharing (i taxi sono auto, il confronto per abitante e le ibride si legano ai capitoli gia' presenti; sharing parla di noleggi a minuti); LICHYB = licenze per auto ibride ricavato da controlli (mai sopra TAXILIC in 35 casi su 35, stessa popolazione implicita di TAXILIC10000, sigla HYB anche nei bus) e scritto nei limiti; titolo '2 in meno del 2012' invece di 'le stesse'; 'licenze ferme ovunque' scartato (Firenze +104, Bologna +82); nessun numero in alto aggiunto; riserva aggiunta a mano, SEO non rigenerata.

- 4/12: ANTEPRIMA capitolo nuovo "I mestieri piu' milanesi" in economia (bozze-grafici/economia-v2/, ripartita da docs/economia/index.html del 2/12; storia 4 di WOW.md; dati docs/economia/data/gruppi.json e addetti_gruppi_comune.csv da economia/scripts/05_gruppi_asia.py): barre dei 10 gruppi ATECO a 3 cifre dove il comune pesa di piu' sugli addetti italiani 2024, in testa la gestione dei fondi 66.3 (4.698 su 6.045 = 77,7%; 2012: 76,2%; fuori dal comune nella Citta' metropolitana solo 35), poi finanziarie 64.9 39,5%, musica 59.2 32,7%, editoria 58.1 31,8%, ricerche di mercato 31,4%, assicurazioni 30,3%, pubblicita' 28,1%, universita' private 24,2%, fiere 23,9%, consulenza 70.2 21,8%; nono numero in alto (77,7%), 3 limiti, 1 voce in Come e' fatto, File e fonti.
- Scelte: capitolo breve a parte e non seconda vista del grafico consulenza (un grafico per capitolo, titolo proprio); il comune nei file ISTAT arriva solo a 3 cifre (4-5 cifre solo Citta' metropolitana, dove borsa 66.11 = 4 sedi e gas 06.20 = 8 sedi: citati nei limiti, non usati); regola effetti di sede: almeno 500 addetti in Italia, esclusi i gruppi con salto della quota > 5 punti in un anno 2019-2024 o < 30 sedi nel comune (fuori marchi e brevetti 44,5%, ricerca personale, telefonia mobile, altra fornitura di personale, trasporto aereo, tv); nomi dei gruppi riassunti a mano (nessun elenco ATECO sul PC); riserva di spazio, blocco statico e SEO non rigenerati.
- 04/12/2026 speranza-vita, ANTEPRIMA capitolo nuovo "Arrivare a 90 anni" (storia wow 3): script speranza-vita/scripts/novanta.py -> docs/speranza-vita/data/novanta.json dalle tavole di mortalita' ISTAT 1974-2025 (controlli: 100.000 a 0 anni, singole eta' = classi, Bes 2012-2024 entro 0,15). Provincia di Milano 2025: 46,6 bambine e 31,3 bambini su 100 arriverebbero a 90 anni (Italia 42,0 e 27,8; Napoli 33,8 e 21,8); nel 1974 Lombardia 3,1 uomini su 100 contro 5,1 Italia, speranza di vita 68,1 contro 69,6. Solo bozza e anteprima, docs/speranza-vita/index.html non toccato.
- Scelte: un solo grafico a due pannelli (donne/uomini) con linee Lombardia-Italia e area colorata sotto/sopra, pallini delle 7 grandi province nel 2025 a fine linea; serie lunga sulla Lombardia e non sulla provincia (ITC45 include Monza fino al 2008-2009 e parte dal 1992); Milano e' seconda dopo Firenze (47,0) per le donne e terza per gli uomini, scritto nel testo; sorpasso misurato sui 90 anni (donne dal 1991, uomini dal 2009, escluso il 2020 Covid); titolo al condizionale ('arriverebbe'); nessun numero in alto aggiunto; riserva aggiunta a mano, SEO non rigenerata.


## 4/12/2026 - Confini della provincia (Monza) in Incroci e Nascite
- Incroci, «Milano e l'Italia»: negli indici ISTAT degli incidenti Monza e Brianza (IT108) c'e' solo dal 2010, quindi la provincia 2001-2009 include Monza. I conteggi per ricalcolare non sono nello scarico: nella bozza linea tratteggiata tra 2009 e 2010 («con Monza / senza Monza»), nota 5, tooltip, fonte, limiti e metodo; italia_mortalita.py controlla da che anno c'e' IT108 e salva nel JSON 'confini_attuali_dal' e gli indici di Monza 2010-2025 (2010: Monza 0,82, Milano 0,77; 2009 con Monza 0,79: nessun salto). Numeri del testo invariati.
- Nascite, «Dentro e fuori dal matrimonio»: dato pubblicato giusto. Monza c'e' a parte dal 2002 (Milano+Monza 2002 +2,1% sul 2001, Lombardia +1,8%), quindi il 2009 ha gia' i confini di oggi; il salto 2008-2009 (26,8 -> 21,3) c'e' solo nella provincia (resto della Lombardia 21,0 -> 21,8, nati 30.732 -> 30.390). Cambiato solo il limite dei dati nella bozza e aggiunti i controlli in 06_genitori_sposati.py (JSON identico). docs/<pagina>/index.html non toccati, niente git.

## 4/12/2026 - Scuole: anteprima del capitolo «I licei privati» (storia wow 6)
- Fatto: scuole/scripts/private_istat.py -> docs/scuole/data/private_istat.json (ISTAT 52_1045, iscritti per gestione, 7 tipi di scuola, 10 province + Lombardia + Italia, 2014/15-2024/25; licei/tecnici/professionali dal 2019/20). Controlli: PUB+PRI=ALL scarto 0, 52_1044 uguale, anno = a.s. (N-1)/N con il Ministero, private ISTAT = paritarie del Ministero entro il 2,5%. Bozza bozze-grafici/scuole-v2 (ripartita da docs/scuole), nuovo h2 dopo «Statali, comunali...»: lecca-lecca per provincia con cerchio vuoto per il primo anno e bottoni per tipo di scuola; titolo «Più di un liceale su sette delle scuole private d'Italia studia in provincia di Milano» (15,3%: «uno su sei» di WOW.md non era vero); 18,0% contro 5,6%.
- Scelte: scoperto che ISTAT conta le scuole civiche del Comune (Liceo linguistico e ITE Manzoni, 1.130 studenti) tra le pubbliche (PUB_NSTA) e il Ministero tra le paritarie: tolte per il confronto (paritarie del comune 17,8% Ministero -> 16,3% confrontabile; resto della provincia 5,0%; 81 studenti privati su 100 delle superiori della provincia sono in città). Il confronto col comune usa i dati del Comune e del Ministero gia' in pagina (riepilogo.json), senza duplicarli; per i licei del comune il dato non c'e'. docs/scuole/index.html non toccato, niente git.

## 4/12/2026 - Comunita: capitolo "Quanto pesa Milano per ogni comunita" (anteprima) e confini della provincia nelle partenze
- Fatto: bozza bozze-grafici/comunita-v2 ripartita da docs/comunita; nuovo capitolo dopo "Tutte le cittadinanze" con barre della quota della provincia sul totale italiano per 117 cittadinanze con almeno 1.000 residenti (El Salvador 49,9%, Egitto 41,0%, Corea del Sud 36,7%, Filippine 28,1%; linea al 9,1% di tutti gli stranieri), prime 15 + le cinque piu numerose in Italia, bottone per vederle tutte; acquisizioni 2025 in provincia 10,5% (20.631 su 196.955). Dati da comunita/scripts/istat_peso_italia.py -> docs/comunita/data/peso_italia.json.
- Scelte: nomi dei paesi scritti da noi dai codici ISO (X95 letto come Kosovo, nei limiti); nessun numero grande in alto (sarebbe il settimo riquadro). Partenze per l estero: la provincia ITC45 fino al 2009 comprende Monza e Brianza (Monza IT108 ha dati solo dal 2010; tutte le cancellazioni della provincia -29% 2008-2010 contro -3% in Lombardia): Monza prima del 2010 non c e nei file, quindi grafico dal 2010 (titolo: "piu di due volte quelli del 2010", non piu "quattro volte il 2002"). partenze_estero.json tiene tutti gli anni + confini_oggi_dal=2010 per non rompere la pagina pubblicata; lo script ora sceglie il file __4terr quando lo scarico ha aggiunto gemelli. docs/comunita/index.html non toccato, niente git.
- 2026-12-04, reati (bozza bozze-grafici/reati-v2, ripartita da docs/reati/index.html): pagina portata al 2025 e nuovo capitolo "Milano e le altre citta" (storie 1, 5, 7 di WOW.md). Programma reati/scripts/pagina_2025.py: unisce lo scarico ISTAT del 1/11 (tutte le province, 2006-2024) con quello del 2/12 (2006-2025, solo 10 province e 7 grandi comuni); controlla che i due coincidano negli anni comuni (33.361 valori, 0 diversi) e che ogni file rifatto per il 2006-2024 sia identico a quello pubblicato; scrive in docs/reati/data/ file NUOVI *_2025.json/csv e citta_2025.json (i vecchi restano per la pagina pubblicata). Numeri 2025: comune 10.229 denunce ogni 100.000 (Italia 3.999), con turisti e pendolari 7.766; 13 omicidi (6 nel 2024); rapine 3.119 a Milano contro 1.278 a Napoli, Milano sempre sopra dal 2017; borseggi 19.920 su 132.359 (15,0%); scippi Milano +37% dal 2006, Italia -39%.
- Scelte: classifica di tutte le province ferma al 2024 (lo scarico 2025 ha 10 province; detto nel testo e nei limiti, con il confronto 2025 tra le 10: Milano prima, con Monza sotto Firenze); grafico delle persone presenti nel 2025 su 7 comuni invece di 12; voce dei limiti "Il 2025 solo per gli autori" sostituita da "Il 2025 non per tutto"; il controllo col Sole 24 Ore ora torna (Istat 7.032, +0,6%). Capitolo nuovo: un grafico (linee rapine Milano-Napoli) + tabella e nota per borseggi e scippi; per abitante le rapine 2025 vedono Firenze prima e Milano seconda, e per gli scippi il comune di Napoli sta sopra Milano: scritto cosi, niente "Milano prima anche per abitante". Da fare alla pubblicazione: i vecchi JSON senza _2025 si possono togliere; anni coperti (2004/2025) in il-sito/data/conti.json. docs/reati/index.html non toccato, niente git.
- 2026-12-04, eta (bozza bozze-grafici/eta-v2, ripartita da docs/eta/index.html): nuovo capitolo «Milano e le altre città» dopo «Milano negli anni», che unisce la storia 11 di WOW.md e la scoperta 3 di CORRELAZIONI.md. Programma popolazione/scripts/eta_citta_istat.py (dove stanno gli altri programmi della pagina Età) -> docs/eta/data/citta_istat.json: ISTAT censimento DEMCITMIG_TV_1, comuni di Milano 015146, Torino, Genova, Bologna, Firenze, Roma, Napoli e Italia, 2001, 2011, 2018-2024. Controlli: classi = totale (72 casi), età singole 2021-2024 uguali (32), over 75 pubblicato da ISTAT uguale (72), POPRES1 Milano 1/1/2025 = 22,379% come il censimento, Italia uguale agli indicatori INDDEMOG1, italiani + stranieri = totale. Titolo: «Gli over 65 a Milano sono passati da 22,8 a 22,4 su 100, in Italia da 18,7 a 24,7. E Napoli ha raggiunto Milano» (Napoli 22,43); Milano sotto l'Italia dal 2019 (23,0 contro 23,2); over 75 10,3/8,4 -> 12,9/12,8; indice di vecchiaia 212 -> 194 contro 131 -> 208.
- Scelte: misura = over 65 su 100 residenti (la stessa del capitolo Hinterland, che si linka senza ripeterlo; over 75 e indice di vecchiaia solo nella nota). Fonte ISTAT anche per Milano, per confrontarla con le altre città nello stesso modo: nei limiti il confronto con l'anagrafe del Comune (22,1 nel 2001, 22,2 nel 2024: la storia regge), il censimento 2011 forse troppo alto per Milano e il calo di residenti 2020-2021. Asse degli anni accorciato nei salti 2001-2011-2018 con segno // e tratteggio. Nessun numero grande in alto (sarebbe il settimo riquadro); blocco "riserva" delle altezze non aggiornato (lo rifà lo strumento alla pubblicazione). docs/eta/index.html non toccato, niente git.
- 2026-12-04 — turisti (anteprima, non pubblicata): capitolo nuovo «Chi sceglie Milano in Italia» (storia wow 9), dopo «Da dove arrivano». Barre per le 37 origini con almeno 500.000 arrivi in Italia nel 2025 + italiani: quota della provincia di Milano (ITC45) sugli arrivi in Italia, con selettore arrivi/notti e linea della media (6,1% degli arrivi, 4,3% delle notti). Medio Oriente (voce ASI_W_OTH, Israele e Turchia a parte) 26,5% degli arrivi (278.670 su 1.052.047), 25,3% delle notti; poi Turchia 18,2, altra Asia 18,0, India 14,6 (19,6 delle notti), Cina 14,5; in fondo Germania 2,9 e Austria 2,0. Dati: turisti/scripts/12_quota_provincia.py -> docs/turisti/data/quota_provincia.json (controlli: origini = totale, mesi = anno anche in TUR_5, provincia <= Lombardia <= Italia, alberghi + altri = tutti, comune <= provincia). Riquadro in alto nuovo (26,5%).
- Scelte: titolo con «Israele escluso» e «arrivi», non «turisti»; mai «Golfo». Nome del gruppo dedotto (nessun elenco dei codici sul PC): confermato dal nome che il Comune dà alla stessa voce e dai numeri (comune 256.790 dentro la provincia, 92%). Cambio di conteggio 2025: la storia regge con il vecchio conteggio (2024: 25,8%) e con i soli alberghi (2025: 25,8%). Voce «altri paesi del mondo» quasi sparita in provincia dal 2020 (230.513 nel 2017 -> 200 nel 2025) ma non in Italia (170.117): anche contandola tutta come Medio Oriente la quota sarebbe 22,8%; scritto nei limiti. EUR_NEU contiene il Regno Unito solo dal 2025 (altro cambio dell'elenco). Limite «Solo il comune» riscritto in «Comune e provincia»; aggiunta la voce «Provincia di Milano» nelle parole. Blocchi statico e riserva non aggiornati (li rifanno gli strumenti alla pubblicazione). docs/turisti/index.html non toccato, niente git.
- 2026-12-04, occupazione (bozza bozze-grafici/occupazione-v2, ripartita da docs/occupazione/index.html): nuovo capitolo "Disoccupazione al 3%" (storia 8 di WOW.md) dopo "Milano e l'Italia". Programma occupazione/scripts/04_disoccupazione.py -> docs/occupazione/data/disoccupazione.json e disoccupazione_provincia.csv: provincia ITC45 15-74 al 2,99% nel 2025 (2024 4,64%, Italia 6,15%), occupazione 15-64 71,7 -> 72,8, inattivita 24,7 -> 24,9; controlli: i tre tassi tornano tra loro, disoccupati/(occupati+disoccupati) = tasso (scarto 0,02), il Comune di Milano da gli stessi tassi della provincia (scarto 0,05).
- Scelte: un grafico nuovo a tre pannelli (disoccupazione, occupazione, inattivita, provincia e Italia 2004-2025) invece di aggiornare i pallini 2004-2024, che sono della citta (dati del Comune fermi al 2024): li ho lasciati e la loro nota rimanda al 2025 della provincia; serie ISTAT precedente fino al 2017 e attuale dal 2018; 2004-2009 con Monza e Brianza (IT108 ha dati solo dal 2010) in grigio nel grafico e nei limiti; titolo "il valore piu basso dal 2004", non "da quando si misura"; Brescia (2,9%) e non solo Bergamo sta sotto Milano nel 2025 (WOW.md diceva solo Bergamo). Nessun numero nuovo in alto (sarebbe il settimo riquadro).
- 4/12 anteprima matrimoni (bozze-grafici/matrimoni-v2, ripartita da docs/matrimoni/index.html): nuovo capitolo "Comunione o separazione dei beni" (storia 10 di WOW.md) dopo "Sposi di due paesi". Programma matrimoni/scripts/comunione_beni.py -> docs/matrimoni/data/comunione_beni.json e comunione_beni_2004_2024.csv: provincia di Milano 39,9% (2004) -> 31,0% (2024), Italia 44,0% -> 25,2%, Milano sopra l'Italia dal 2008; Napoli 51,0% -> 17,3% (la piu bassa dal 2016), Bologna 38,7% -> 41,6% (la prima dal 2013).
- Scelte: il codice COMPS = comunione e' confermato dalla tavola MA1 di demo.istat.it gia' sul PC (matrimoni/pulito/istat_indicatori_nuzialita_2004_2024.csv, colonna «Regime di comunione dei beni - %»): 45 valori su 45 uguali al decimale nel 2010-2024, quindi la storia regge. In MATRDEMO_8 ITC45 comprende Monza fino al 2009 (non al 2008 come in MATRIMONICIT) e IT108 c'e' solo dal 2010: per il 2004-2009 tolta Monza con il suo totale (MATRIMONICIT) e la sua quota MA1; il 39,7% di WOW.md per il 2004 era ai vecchi confini, quello giusto e' 39,9%. Grafico a linee come "Sposi di due paesi" (Napoli grigio scuro, Bologna etichettata), nessun numero nuovo in alto.
- 2026-12-04, taxi (PAGINA NUOVA, anteprima bozze-grafici/taxi-v2, dati in bozze-grafici/taxi-v2/data/, nessuna voce in menu/elenco/temi): 4 capitoli. 1 «Le licenze» = il capitolo taxi mai pubblicato della pagina Auto (auto/scripts/taxi.py spostato in taxi/scripts/taxi.py, scrive ora nella cartella della bozza; docs/auto/data/taxi.json e il capitolo in bozze-grafici/auto-v2 lasciati dove sono, non toccati). 2 «Milano e l'Europa»: taxi ogni 1.000 abitanti 2024, Milano 3,6, Barcellona 3,1 (AMB, 36 comuni), Parigi piu di 2,9 (SDES, zona prefettura), Roma 2,8, Londra 1,6 + 10,1 auto a noleggio (DfT/ONS), Berlino 1,5 (LABO). 3 «Quando manca un taxi»: chiamate senza risposta per fascia (Comune/AMAT 2019: 14% del giorno, 42% weekend 0-5) + stime ART 2022 e AGCM 2023 nel testo + riquadro sulla misura contestata (Taxiblu 6-7%) + tabella del bando 2024 (450 licenze, 96.500/77.200/67.550/57.900 euro, valore stimato 160.000, compenso 8.048 per licenza). 4 «Quanto costa»: indice taxi 2005-2025 +56% contro +43% (serie della pagina costo-vita), Malpensa-Milano 95 -> 114 euro (MIMIT, controllato con la Regione), cliente misterioso regionale 2025.
- Scelte: programmi taxi/scripts/scarica.py (scarica una volta in taxi/raw, riparte), taxi.py, europa.py, domanda.py, tariffe.py, ognuno con fonte, metodo e controlli (TAXI0101 = TAXI0104; due comunicati 2019 uguali; 4.600/33.400 = 14%; contributi = pieno -20/30/40% come ART; AGCM 4.853 = ISTAT; MIMIT luglio 2024 = Regione 114; indice mensile = annuo 2015-2025; Berlino uomini+donne = totale). Scartati e scritti nei limiti: numero NCC di Milano (non pubblico, RENT non aperto, giornali discordi), licenze effettivamente assegnate dal bando (solo giornali: 336 a maggio 2025), Madrid (nessun dato 2024 ufficiale, area cambiata), PHV/VTC di Parigi, Barcellona e Berlino, posteggi taxi (nessun open data del Comune), dati SEA sui taxi negli aeroporti. Nessuna richiesta a ISTAT; Comune letto da web.archive.org. docs/<pagina> non toccati, niente git.
- 2026-12-04, bilancio-comune (anteprima bozze-grafici/bilancio-comune-v2, ripartita da docs/bilancio-comune/index.html): 2 capitoli nuovi sulle entrate dopo "Da dove arrivano i soldi". 1 "Ogni entrata, anno per anno" (menu con 20 voci: IMU, TARI, addizionale, soggiorno, recupero evasione, Stato, Regione, biglietti, multe, Area C, dividendi A2A/SEA, contributi per investire, PNRR, altri fondi UE, vendite, permessi di costruire, mutui; accertato 2015-2025, euro di oggi/di allora a testa). 2 "Milano e le altre grandi citta'" (incassi SIOPE per abitante, media 2023 e 2025, 7 citta', barre per origine + tabella Milano/media altre sei/posto). Numeri: Milano 2.847 euro a testa, prima su 7 (media altre 2.182); dallo Stato col fondo di solidarieta' 149 (ultima; Napoli 723); contributi per investire 212 (Bologna 625, Genova 494); PNRR 187 M nel 2025; vendite 260 M nel 2025 con San Siro (73 M in cassa = prima rata). Programma bilancio-comune/scripts/entrate_capitoli.py -> docs/bilancio-comune/data/entrate_voci_citta.json (17 KB, controlli ok).
- Scelte: confronto tra citta' sugli incassi SIOPE gia' scaricati per la pagina Tasse (BDAP open data in manutenzione il 4/12, dati.comune.milano.it ora risponde 403 ai programmi: nessun nuovo scarico); 2024 escluso (601 M incassati e non attribuiti a fine 2024 per Milano); fondo di solidarieta' con lo Stato; PNRR = capitoli che cominciano con "PNRR" (fondo complementare escluso); San Siro confermato da Il Post e Calcio e Finanza; index.html pubblico non toccato, riserva spazio e statico da rifare alla pubblicazione.
- 4/12 12:37: scarico ISTAT FINITO (piano completato): 3.013 file, 10,5 GB in istat_scarico_2026-12/raw. Update ogni 30 min fermati. Da fare: verifica sui metadati ISTAT dei codici dedotti (campi attrezzati, unita disabilita, LICHYB taxi, ASI_W_OTH Medio Oriente, unita passeggeri, codici qualifiche paga). Pubblicati il 4/12: occupazione (paga oraria), reati (autori noti, poi aggiornamento 2025 con rapine/borseggi/scippi), prezzi-case (indice ISTAT), spesa-sociale (pagina nuova), comunita (correzione partenze dal 2010 + peso per comunita), incroci e nascite (confini Monza), costruzioni, matrimoni (sposi di due paesi), ivg (pagina nuova), ospedali (TSO), suolo (campi), metro (citta), economia (mestieri), speranza-vita (90 anni), scuole (licei privati), taxi (pagina nuova Taxi e NCC), bilancio-comune (entrate).
- 2026-12-04, nascite (anteprima bozze-grafici/nascite-v2, ripartita da docs/nascite/index.html): capitolo nuovo «Il 2026 finora» dopo «Milano, anno per anno» + numero in alto. Colonne gennaio-agosto 2019-2026 dei nati nel comune (ISTAT, bilancio mensile POPORESBIL1): 5.995 nel 2026 (provvisorio), minimo della serie; -2,8% sul 2025 (6.169), -13,8% sul 2019 (6.958); provincia -2,0%, Italia -1,2%, Lombardia -0,5%; 5 mesi su 8 (gen, feb, apr, giu, ago) i piu bassi dal 2019; 2025 intero 9.297 = minimo ISTAT dal 2003; servono 3.302 nati set-dic per non scendere sotto il 2025 (set-dic 2025: 3.128); morti gen-ago 8.938. Programma nascite/scripts/07_nati_2026.py -> docs/nascite/data/nati_mensili_2019_2026.json (3,5 KB).
- Scelte: la pagina si fermava al 2024 (Comune) e non aveva 2025-2026, quindi l'aggiunta serve; usati i conti ISTAT dichiarandolo (il 2024 ISTAT 9.364 contro Comune 9.147, gia nei limiti), mai messi sulla stessa scala del Comune; confronto sempre sugli stessi mesi, niente stime dell'anno intero; controlli: M+F = totale, mesi = anno 2019-2025, cruscotto DASH uguale, scarico popolazione di novembre uguale 2019-2024, uguale a nati_istat_bilancio della pagina. Nessuna richiesta a ISTAT. Riserva spazio e statico da rifare alla pubblicazione; docs/nascite/index.html non toccato, niente git.
- 2026-12-04, case-energia (anteprima bozze-grafici/case-energia-v2, ripartita da docs/case-energia/index.html): idea 11 di IDEE_2, seconda vista nel grafico del teleriscaldamento (bottoni «Milano negli anni» / «Le grandi città»): serviti ogni 100 residenti nel 2024, Torino 42,9, Milano 17,3, Bologna 5,2, Genova 1,1, Roma 0,9, Firenze e Napoli 0; dal 2019 Torino +3,0 punti, Milano +2,5, Bologna da 6,7 a 5,2; m³ di edifici serviti per abitante Torino 80,0, Milano 28,6; a Bologna solo il 35% dei m³ serviti è di case. Programma case-energia/scripts/04_istat_tele_citta.py -> docs/case-energia/data/teleriscaldamento_citta.json e .csv (5 KB). Nuovo limite «Chi conta tra gli abitanti serviti» e riga nel metodo.
- Scelte: chi conta tra i serviti chiarito con 3 richieste di metadati a esploradati.istat.it (dataflow, DSD DCCV_URBANENV, codelist CL_ENV_ENERG_NOTE; copie in case-energia/raw/istat_metadati/): nota ISTAT «stime calcolate a partire dalla volumetria residenziale», cioè non persone contate (nei dati 130-148 m³ di casa per servito). Il totale torna: serviti / residenti medi dell'anno (media 1 gennaio-31 dicembre, bilancio demografico ISTAT; Milano dal censimento) ridà la quota ISTAT entro l'arrotondamento per tutte le 7 città e tutti gli anni. Confronto limitato alle 7 città dei file (manca Palermo); vista sostitutiva nello stesso grafico per tenere un grafico per capitolo. docs/case-energia/index.html non toccato, niente git; riserva spazio e statico da rifare alla pubblicazione.
2026-12-04 (correzioni dal referto metadati ISTAT, nelle bozze): taxi, metro, senza-dimora e scuole ripartiti da una copia di docs (stesso testo, bozza con i blocchi statico/riserva di docs); taxi: LICHYB = «licenze con veicoli elettrici/ibridi» (voce unica) in testo, titolo, tabella, assi, limiti e commenti di taxi/scripts/taxi.py, e in docs/temi.json (fuori dalla bozza, file unico); metro: tolto «come li stimano le aziende di trasporto» (i dati li comunicano i comuni a ISTAT) in glossario e limiti; senza-dimora: «campo attrezzato» riscritto sull'etichetta ufficiale (campi attrezzati, insediamenti tollerati e spontanei/informali = autorizzati e non autorizzati), tolti roulotte e case mobili; scuole: unità «iscritti disabili per 1000 iscritti» dichiarata ufficiale, resta ricavato solo l'anno scolastico, aggiunto il 98% di alunni certificati (ISTAT 2023/24), aggiornati script e docs/scuole/data/disabilita_istat.json (solo il testo di «unita»).
2026-12-04 (correzioni, seguito): turisti: AME_C_S_OTH = «America centro-meridionale» (etichetta corta «Altra America centro-merid.»), quota_provincia.json rigenerato (cambiano solo nome e nome_lungo), nei limiti il nome ASI_W_OTH è ufficiale con l'elenco dei paesi; nascite: nessuna modifica, la pagina usa solo il totale fuori dal matrimonio e le coppie entrambe coniugate (codici 2-2), il campo un_solo_sposato_o_con_altri compare solo per il 2025, quindi l'anomalia del 2010 di Milano non tocca nulla. Anteprime rigenerate, html-validate 0 errori, controllo.py pulito (restano solo canonical/og:url che puntano alla pagina vera, normale per le anteprime). Niente git.
- 4/12 pomeriggio: pubblicati anche occupazione (disoccupazione 3%), eta (citta), matrimoni (comunione dei beni), turisti (chi sceglie Milano), case-energia (teleriscaldamento citta), nascite (2026 finora), correzioni dai metadati ISTAT (taxi elettriche o ibride, metro, campi attrezzati, unita disabilita). Davide ha scelto le correlazioni Fable 1,2,5,6,7,9 (non la 10 sui matrimoni): agenti su cause-morte, occupazione (impiegati/operai), prezzi-case + arrivi-partenze, hinterland. 5 e 6-7 come capitoli, non pagina nuova.
- 2026-12-04, occupazione (anteprima bozze-grafici/occupazione-v2, ripartita da docs/occupazione/index.html): scoperta 2 di CORRELAZIONI, capitolo nuovo «Impiegati e operai» dopo «Quanto vale un’ora di lavoro». Paga oraria mediana 2023 (RACLI_15, provincia di lavoro): impiegati e dirigenti Milano 18,16 € (Italia 14,95, +21,5%), prima su 10 in tutti gli anni 2014-2023; operai 11,06 € (Italia 11,27, −1,9%), nona su 10 (ottava 2014-2022), sotto l’Italia 9 anni su 10 (2020 pari); distanza 7,10 € contro 3,68. Dati da occupazione/scripts/05_paga_qualifica.py → docs/occupazione/data/paga_qualifica.json e .csv (controlli: decili in ordine, media tra le qualifiche, totale uguale alla tavola per nascita, ASIA che somma).
- Scelte: capitolo a parte e non vista aggiunta al grafico per nascita (quello ha già il menu metà fila/pagati meno/pagati di più e un titolo sui nati all’estero; a 375 px i pallini degli operai stavano in 15 px); grafico a classifica in due colonne (linea rossa di Milano da prima a nona); «impiegati e dirigenti», quadri non nominati (detto nei limiti); quota operai 37% Milano / 55% Italia dal registro ASIA 2017 come contesto; aggiunti 3 limiti, una voce di metodo, «Qualifica» in Parole usate, file da scaricare e fonte in fondo.
- 4/12/2026, anteprima cause-morte, capitolo nuovo «Quando a Milano morivano i trentenni» (scoperta 1 di CORRELAZIONI.md): script cause-morte/scripts/04_trentenni.py dalle tavole di mortalità ISTAT (controllo con la tavola per singola età: scarto massimo 0,02 per mille su 276 valori), dati in docs/cause-morte/data/trentenni.json e morti_30_34_anni.csv; uomini 30-34 anni, provincia 11,8 per mille nel 1992 (Italia 7,5), 2,05 nel 2025 (Italia 2,63); medie 1992-96 / 2021-25 = 5,6 volte.
- Scelte: capitolo in fondo alla pagina (dopo «Strade, cadute, suicidi»), linee 1974-2025 con Lombardia come serie di controllo per Monza (nessun salto nel 2009-2010) e altre sei province in grigio; «il crollo è tutto 1996-1999» corretto in «la caduta più forte» (dopo il 1999 la linea continua a scendere); Aids ed eroina scritti solo come ipotesi, con ISS (Notiziario ISS 2008, morti per Aids 4.581 nel 1995 e 774 nel 1999) e OMS (terapie combinate dal 1996) citati in fondo; 4 limiti, 1 voce di metodo, 2 voci in Parole usate, file da scaricare.
- 2026-12-04, hinterland (anteprima bozze-grafici/hinterland-v2, ripartita da docs/hinterland/index.html): scoperta 9 di CORRELAZIONI, nuovo capitolo «Milano e le altre grandi città» dopo Casa: sette città, capoluogo contro resto della Città metropolitana, pallini collegati su tre misure 2024 (auto ogni 100 famiglie 68 contro 123, distacco 55, il più largo; famiglie di una persona 55,8 contro 35,5, il più largo in ogni anno 2018-2024; laureati 25-49 49,9 contro 31,7, seconda dopo Bologna). Dati da hinterland/scripts/grandi_citta.py → docs/hinterland/data/grandi_citta.json.
- Scelte: per Milano «intorno» = 132 comuni della Città metropolitana (senza Monza e Brianza) per confrontarla alla pari, con il valore a 187 comuni nella nota; auto da DF_DCSS_CARS_PARK_2 (DF_DCSS_CARS_2 ha valori vuoti); stranieri e affitto 2021 solo nella nota; distacco = differenza dei valori arrotondati come scritti; controlli: classi = totale, capoluogo + intorno = CM, secondo file (FAM_POP_TV_1, SETA_1, DEMCITMIG_TV_3) scarto 0. Blocchi statico/riserva e descrizione non aggiornati (li rifanno gli strumenti alla pubblicazione). docs/hinterland/index.html non toccato, niente git.
- 4/12: ANTEPRIMA scoperte Fable 5, 6, 7 (CORRELAZIONI.md), rifatte da capo e confermate. prezzi-case: capitolo nuovo «Quante ore di lavoro per la stessa casa» (#ore, dopo l'indice ISTAT; prezzi-case/scripts/16_ore_lavoro_casa.py -> docs/prezzi-case/data/ore_lavoro_casa.json/.csv): provincia di Milano 2015-2023 case +58%, paga oraria mediana RACLI da 12,43 a 13,37 € (+7,6%), ore per la stessa casa +47% (Italia +1,3%); dal 2014 +39%; paga con inflazione FOI Italia tolta −9%. arrivi-partenze: capitolo nuovo «Case care, paghe alte: chi resta fuori» (#case-paghe, dopo «Da dove arrivano»; popolazione/scripts/ap3_case_paghe_saldo.py -> docs/arrivi-partenze/data/case_paghe_saldo.json/.csv): saldo interno della PROVINCIA (la pagina aveva solo quello della città) contro indice case 2010-2025, r −0,90 sui livelli, −0,60 sulle variazioni annue (−0,48 senza il 2020); 10 province paga 2023 contro saldo 2023-2025, senza Milano r +0,99, Milano attesa +5,1 vera −1,2 (~20.000 persone l'anno).
  Scelte: grafico a punti delle variazioni annue dentro il grafico della scoperta 6 (un grafico per scoperta); "indice di legame" come nella pagina prezzi-case; inflazione FOI Italia (quella della pagina) invece di quella di Milano di CORRELAZIONI; periodo dal 2010 per i confini con Monza; numeri in alto, statico e riserva non toccati (strumenti alla pubblicazione); le due pagine si rimandano (#ore e #case-paghe). docs/*/index.html non toccati, niente git.
- 4/12 sera: pubblicati occupazione (impiegati e operai), cause-morte (trentenni anni Novanta, Aids/eroina come ipotesi). Davide ha approvato: pagina nuova fuori-sede, pagina nuova eta-palazzi (CENED+DBT+civici), auto lombarde dentro la pagina auto, consiglio con le delibere (voti nominali dai PDF su delibere.comune.milano.it dal 2021; scarico urgente in corso perche escono dopo 5 anni). Davide chiede anche le morti per overdose (DCSA) e i casi di Aids per regione da affiancare ai trentenni.
- 4/12/2026 Fuori sede (anteprima, pagina nuova): bozza in bozze-grafici/fuori-sede-v2/ (dati in data/, anteprima in docs/anteprima/fuori-sede/), script fuori-sede/scripts/01_scarica.py e 02_elabora.py; 5 capitoli (sorpasso estero/Sud, province del Sud, atenei, altre città con affitti OMI, posti letto DSU). Niente menu, elenco, temi.json; docs/universita non toccata.
- Scelte: otto atenei con corsi in provincia di Milano (Humanitas compresa); confronto 2022/23-2025/26 per evitare i salti Cattolica/San Raffaele; file 12 matricole copiato dallo scarico già fatto il 4/12 (nessuna nuova richiesta), unica richiesta nuova la nota PDF del DSU; 249 matricole di Perugia con sede 15 nel 2025/26 tolte; Genova fuori dal confronto (410 iscritti dal Sud); affitti come livello 2025, non come aumento (serie 2021 di Genova e 2022 di Bologna strane).
- 2026-12-04, cause-morte (anteprima bozze-grafici/cause-morte-v2, ripartita da docs/cause-morte/index.html appena pubblicato): verifica dell'ipotesi Aids/eroina dei trentenni. Secondo pannello nel capitolo «Quando a Milano morivano i trentenni» (anni allineati al primo): Lombardia, uomini 25-34, morti ogni 100.000 per tutte le cause e per Aids 1990-2023 da ISTAT Health for All (cause di morte per regione dal 1990): 1995 180,8 di cui Aids 84,6 (47 su 100), 1999 94,1 / 7,0; il 90% del calo 1995-99 sono morti per Aids in meno (Italia 88%). Note nuove su overdose (DCSA solo Italia per gli anni Novanta: 1.080 nel 1998, 1.002 nel 1999; 231 nel 2024, Lombardia 13) e su Milano dal 2003 (morti per Aids 180 -> 36). Programma cause-morte/scripts/05_aids_giovani.py -> docs/cause-morte/data/aids_giovani.json e aids_giovani_lombardia.csv; 6 limiti nuovi, 1 voce di metodo, fonti in fondo.
  Scelte: HFA letto direttamente dai file di dati (programma .exe non eseguito; copie in cause-morte/raw/fonti_esterne/); per la provincia negli anni Novanta le cause non esistono (HFA come CMORTE parte dal 2003), quindi resta ipotesi per Milano e si dice; DCSA per regione online solo dal 2005 (rapporti dal 2014), quindi overdose solo come contesto, mai sulla stessa linea di ISTAT; «dipendenza da droghe» ISTAT scartata come serie (nel 2007 si dimezza e raddoppiano gli avvelenamenti accidentali); controlli: HFA contro CMORTE entro 7,8%, tasso x popolazione = morti entro 6,9% (1990-2002). Pannello nello stesso capitolo come chiesto (eccezione a «un grafico per capitolo»). docs/cause-morte/index.html non toccato, niente git.
  Correzione (scelta di Davide): niente secondo pannello, un grafico solo con due bottoni nello stile .seg di case-energia, «I trentenni a Milano» / «Le cause in Lombardia»; cambiano insieme titolo, sottotitolo, legenda, tabella, fonte e descrizione del grafico; stessa altezza e stessa scala degli anni (linea del 1996 nello stesso punto); le note sotto restano uguali nelle due viste (rimandi «primo/secondo grafico» diventati nomi delle viste, anche nei limiti). Anteprima rigenerata, html-validate 0 errori, controllo.py pulito.
- 4/12 eta-palazzi (pagina nuova, anteprima): eta-palazzi/scripts/02_prepara.py ricostruisce l'epoca di 13.685 edifici DBT 2020 su 33.744 da 400.384 attestati CENED+2 -> civici ds634 -> edificio entro 20 m (fascia piu citata, a pari merito la piu vecchia); stima per sezione 2011 per altri 8.841 palazzi di abitazione, spenta all'inizio; dati in bozze-grafici/eta-palazzi-v2/data/ (9 file per municipio 227-330 KB, nessun file sopra 2 MB), bozza bozze-grafici/eta-palazzi-v2/index.html, anteprima docs/anteprima/eta-palazzi/. Niente menu, elenco, temi, git; docs/palazzi non toccato.
  Scelte: sagome multiparte ricostruite bene (la prova le trattava come buchi: perse 5 km2 su 2.829 edifici, da qui 13.685 invece di 14.414 e 78% invece di 72% della superficie residenziale); mappa su canvas scritta a mano (il sito non ne aveva, nessuna libreria); mura spagnole = confine Area C ripulito, medievali = vie della Cerchia da OSM, romane solo 8 resti ICCD come punti (nessun tracciato completo aperto); campo intero_edificio assente nel CSV, quindi nessun peso; passeggiate scelte dai dati (Magenta-S.Vittore, Bande Nere, Taliedo-Forlanini).
- 2026-12-04, auto (ANTEPRIMA, bozze-grafici/auto-v2 ripartita da docs/auto/index.html; la vecchia bozza col capitolo taxi salvata come index_prima_2026-12-04.html): 3 capitoli lombardi in fondo alla pagina. 5 «Milano e il resto della Lombardia» (4 riquadri 2012-2017 + ricerca del comune: lug 2017 eta media Milano 11,5 anni contro 10,7 hinterland e 10,9 resto, kW 77,5/70,9/71,7, gasolio 34,8/35,3/39,0%, ibride+elettriche 1,07/0,61/0,53%); 6 «I comuni dei record» (schede: piu potenti Livigno 86,5 kW, piu vecchie Sondalo 13,2 anni, ibride Curno 1,82% sopra l'1% dal 2015; 698 comuni con almeno 2.000 auto); 7 «due fonti, due tratti» (auto ogni 1.000 ab.: Regione 2012-2017, ACI 2019-2025, Milano 491->519, solo 4 comuni lombardi su 1.502 sotto Milano nel 2025). 2 numeri in alto aggiunti. Script auto/scripts/scarica_regione.sh, regione_aggrega.py, regione_build.py -> docs/auto/data/lombardia.json (321 KB).
- Scelte: l'edizione regionale «ottobre 2018» e' la stessa estrazione di luglio 2017 (6.477.923 auto, Milano 809.491, verificato via API): scarico fermato, ultima fotografia luglio 2017 (gen 2014 al posto del 2013); eta/potenza/carburante solo uso proprio (via il noleggio); flotte = Regione/ACI2019 >= 1,3 o >900 auto/1.000 ab. (San Donato, Vimercate, Orzinuovi, Bagnolo Cremasco, Montanaso, Barzago) fuori classifica; 15 comuni «incompleti» (fusioni, Regione < 0,85 di ACI) esclusi; eta media sulle auto con anno noto (manca per il 9,6% a Milano, 5,0% resto: scritto nei limiti); popolazione 2012-2019 da dati.lombardia.it we6w-kh92 (nessuna richiesta a ISTAT). Blocchi statico/riserva e SEO non rigenerati; docs/auto/index.html non toccato, niente git; resta in auto/raw/regione un file 2018 parziale (121 MB) da cancellare se Davide vuole.
- 4/12 notte: pubblicati fuori-sede (pagina nuova), eta-palazzi (pagina nuova), hinterland (grandi citta), auto (comuni lombardi; serie Regione si ferma a luglio 2017: "ottobre 2018" e un doppione), cause-morte (Aids in Lombardia, due viste con bottoni), prezzi-case + arrivi-partenze (ore di lavoro, case care paghe alte). STATO_PROGETTO.md aggiornato. In attesa: scarico delibere -> pagina Palazzo Marino.
- 5/12: pubblicata la ricerca nei contenuti del menu (strumenti/indice_ricerca.py -> docs/indice_ricerca.json, rigenerato da dopo_pubblicazione.py; menu.js con fallback per titolo, arrivo preciso sui capitoli, casella 16px su telefono). In IVG aggiunto "o aborto volontario" nelle Parole usate (ok di Davide). Limite lunghezza voci Parole usate nell indice portato a 80 caratteri. In corso: revisione completa del sito (Fable, _revisione/REVISIONE.md) e pagina aula (Palazzo Marino).
- 2026-12-04, aula (ANTEPRIMA pagina nuova «Chi c’è in aula a Palazzo Marino», bozze-grafici/aula-v2, scheletro da ambrogini; niente menu/elenco/temi): consiglio/scripts/aula_01_testi.py, aula_02_immagini.py (7 delibere 2023 scansionate), aula_03_voti.py (riprende con cache, registra i dubbi), aula_04_pagina.py. 1.178 votazioni in 543 delibere: 1.177 valide per le presenze, 1.155 con voti nome per nome (35.799 voti di consiglieri), 1 scartata; 5 capitoli: presenza al voto (mediana eletti con Sala 83%, opposizione 37%), voti diversi dal gruppo (258 su 29.574, 0,9%), voti finali (82% senza contrari, 19% unanimi; eletti con Sala divisi in 63 su 525; San Siro 7 contrari + 1 fuori dal voto), due mandati (presenze sedute 96,1% contro 90,6%), ricerca del consigliere.
  Scelte: maggioranza = eletti nelle liste di Sala 2021 (chi cambia gruppo resta lì; da far confermare a Davide); non partecipa = astenuto (Regolamento artt. 44 e 65); linea del gruppo = più della metà dei presenti, gruppi con almeno 3 presenti, Gruppo misto escluso; refusi del Comune corretti con regole automatiche (nomi in carica, numeri dichiarati) e annotati in consiglio/pulito/aula/dubbi.csv; quota delle votazioni coperte = 27% (1.075 su 4.021 fino a maggio 2026), non un terzo; titoli ufficiali pubblicati solo per le 8-12 delibere dell'elenco, con oggetto in parole semplici; docs/consiglio non toccato, niente git.
- 4/12/2026 · Numeri che si contraddicono (revisione punti 1, 2, 11): bozze -v2 rifatte da docs/ e anteprime di case-energia, palazzi, dati-importanti, storia-case, storia-centro, senza-dimora, come-stanno, fuori-sede, universita, acqua-del-sindaco, consumi, rifiuti, reati, milanese, altezze, fogne; corretta in docs/quartiere/data/schede.json (e in quartiere/scripts/pagina.py) la quota stranieri di Milano, 21,0 → 21,1 come in Le comunità.
  Scelte: classe F/G si apre con gli attestati dal 2016 (42,7%), il 67,6% resta come «prima del 2016»; misura unica dell'affitto fuori da Permettersi = reddito netto, 50 m² (Dati importanti 5 su 69, la storia delle case 9 su 73 e 39%); turisti confrontati col 2019 solo fino al 2024 (+27%); prezzo al metro 3.929 in euro di oggi e +27% dal 2014 come in Prezzi delle case; le due storie leggono questi numeri dai file delle pagine d'origine (data-k), il resto è ancora scritto a mano; riga «Dati fino a» sotto i numeri in alto delle pagine toccate. Niente git.
- 2026-12-06, prova pilota «Meno testo» (revisione punto 2) su occupazione, taxi, hinterland: bozze -v2 ripartite da docs, modifiche scritte come sostituzioni in bozze-grafici/meno-testo/modifiche_<pagina>.py e applicate da applica.py (rifà la bozza da docs); anteprime in docs/anteprima/<pagina>/. Parole visibili 3.170→2.176, 1.910→1.286, 2.702→2.306; note sotto i grafici al massimo 40 parole, titoli entro 18, sottotitoli entro 25; misure in meno-testo/MISURE.md, foto prima/dopo di due capitoli per pagina. docs/<pagina>/index.html non toccati, niente git.
  Scelte: i riquadri di numeri (.mini) di occupazione tolti, le cifre che non erano già in titolo o grafico spostate in «Di più su questo grafico» (details.piu, stile nuovo e sobrio come i details in fondo); limiti: 5 voci brevi visibili + tutte le voci intatte in «Tutti i limiti di questa pagina» (prima erano tutte chiuse, quindi le parole visibili dei limiti salgono); nessun numero nuovo, quelli tolti dal testo sono tutti scritti nei grafici; «quadretto» → «casella»; riserva di spazio di nt-gc e nt-costr tolta in hinterland (note diventate solo testo); blocchi statico e riserva da rifare alla pubblicazione; lo scorrimento laterale a 1000 px segnalato da controllo.py c'è anche sulle pagine pubblicate (striscia dei collegamenti del menu), non toccato.

- 8/12/2026: "Meno testo" pubblicato su occupazione, taxi, hinterland (titoli <=18 parole, sottotitoli <=25, note <=40 parole visibili, il resto in "Di più su questo grafico"); Davide: limiti già chiusi restano chiusi, estendere a gruppi (prima le 20 pagine più lunghe) con anteprima. Corretto menu.js: la riga "Sullo stesso tema" non andava a capo e faceva scorrere di lato tutte le pagine a 1000 px.
- 8/12/2026: "Meno testo" gruppo 1 pubblicato (20 pagine più lunghe, approvate da Davide); corrette sviste «degli bambini» (dopo-il-2019) e «gli 10 edifici» (scuole). Gruppo 2 (auto, cinque-per-mille, proverbi, cause-morte, universita, olimpiadi, bilancio-comune, appalti, anziani, caldo, costruzioni, oltre-il-reddito, tasse, aula, turisti, storia-case, palazzi, imprese, scala, eta) avviato in anteprima.
- 8/12/2026: "Meno testo" gruppo 2 pubblicato (20 pagine, ok di Davide); corretti titoli falsi (Scala: Bohème/Lago dei cigni; proverbi: Santa Bibiana 0,7/0,8; costruzioni trimestri) e varie sviste. Le case vuote (a passi) accorciata come le altre, scelta di Davide. Search Console: 266 dei 271 "letti non indicizzati" sono file di dati (normale); richiesta indicizzazione per cause-morte, dopo-il-2019, quartieri-che-cambiano. Gruppo 3 avviato.
- 8/12/2026: "Meno testo" gruppo 3 pubblicato (20 pagine, ok di Davide); Agosto 1943: le quattro notti restano visibili (eccezione scelta da Davide); corretti titoli Musei e Dati importanti (case senza residenti 2011/2023), sviste in acqua.json e divisa. Davide: basta così, le ~70 pagine corte restano come sono. Fable ha preparato 8 grafici "wow" in bozze-grafici/wow/ (anteprime docs/anteprima/wow-*), da mostrare.
- 8/12/2026: pubblicati gli 8 grafici rifatti da Fable (aria giorno limite, neve dell infanzia, pioggia 88 ore, skyline con nomi, proverbi a barre al posto dell anello, durata contratti, arrivi per età a barra unica, taxi 24 ore); ok di Davide a tutti. Bozze rifatte da fai_<pagina>.py sulle pagine pubblicate.
- 8/12/2026: revisione data viz di tutti i grafici (Opus, _revisione/REVISIONE_GRAFICI.md); pubblicati 4 prototipi (dopo-il-2019 a schede piccole, fogne barre al posto delle griglie, caldo barre dalla campagna, verde minuti in un colore). Davide: via il semaforo; regole da applicare a gruppi: mappe in un colore solo, rosso solo per Milano, assi onesti e max 4 linee (NON griglie/figurine per ora). Gemellaggi: fattibilità in _idee/gemellaggi/, Davide ok alla pagina con San Pietroburgo e Tel Aviv solo atti e voti.
- 8/12/2026, gemellaggi (ANTEPRIMA pagina nuova «Con chi è gemellata Milano», bozze-grafici/gemellaggi-v2, anteprima docs/anteprima/gemellaggi/; niente menu/elenco/temi): gemellaggi/scripts/01_copie_elenco.py (11 copie web.archive.org della vecchia pagina 2008-2013: Guadalajara entra tra feb e nov 2009, esce tra feb e lug 2013) e 02_dati_pagina.py (6 JSON con controlli); 5 capitoli: firme 1961-2015, elenco che cambia (+ date Chicago/Shanghai/Osaka), attività descritte dal Comune (6 città su 15), atti San Pietroburgo 2012 e Tel Aviv 2025-2026, 19 città solo su Wikidata.
  Scelte: solo atti e voti con fonte per ogni riga (decisione di Davide); voto Tel Aviv del 18/5/2026 (17-21) ricavato da Il Foglio e Il Giorno del 19/5; ordine del giorno del 20/10/2025 approvato senza numeri pubblicati; pagina nuova del Comune 2026 non leggibile (403); "Come citarci" come riquadro chiuso in fondo con link a il-sito/#citare. Poi, su richiesta di Davide, primo capitolo «La mappa»: mondo (Natural Earth 110m da turisti/lavoro_v2, semplificato) + Europa ingrandita (base di voli), cursore degli anni 1961-2026, forme per stato (nell’elenco / iniziative sospese 2012 / uscita), 18 città di Wikidata solo su richiesta; tolta la frase di Lenta.ru.
- 8/12/2026: regole sui grafici, primo giro pubblicato su 22 pagine (semaforo tolto, mappe in un blu, rosso solo Milano, assi onesti). Davide: nei trasporti linee e semaforo restano: Velocità lasciata com era, mappa dei minuti del Metrò com era. Secondo giro avviato (24 pagine). Pagina gemellaggi pronta in anteprima.
- 8/12/2026: secondo giro regole grafici pubblicato (20 pagine; partiti com erano: voto-reddito e amministratori esclusi). Davide: dove i colori sono categorie non meglio/peggio restano colori diversi: annullati concordato in prezzi-case (pagina com era), orario della Scala, epoche in Scuole (solo il rosso diventa verde). Pubblicata la pagina gemellaggi (Con chi è gemellata Milano, tema Politica) con la mappa per anni in cima.
- 2026-12-09 — Esplorazione delle tabelle ISTAT (due agenti, rapporti in `_idee/istat_esplorazione/vita|altri/PROPOSTE.md`). Reati per quartiere: non esistono dati aperti sotto il comune (confermato). Felicità di Milano città: già in come-stanno e reati-citta; il resto delle abitudini ISTAT esce solo per regione o tipo di comune. Davide sceglie tutte e 5 le pagine nuove (coppie, pensioni, grandi-aziende, laurea, felicita con "città contro paesini") e i 4 capitoli (Covid e speranza di vita in anno-covid, casa in costo-vita, over 65 in lavoro, link in come-stanno). Mandato in `bozze-grafici/istat-dicembre/MANDATO.md`, sei agenti in parallelo, ognuno con il suo server (8801-8806).
- 2026-12-09 — Davide: «Pubblica tutto», felicità con l'opzione A (due classifiche unite da linee). Pubblicate 5 pagine nuove (felicita, coppie, pensioni, grandi-aziende, laurea) con i titoli di lavoro e i capitoli in anno-covid (anni di vita persi), costo-vita (casa +48%), lavoro (over 65), più i link in come-stanno e speranza-vita. Laurea: usata la mediana (+71%), la media (+99%) resta nella nota. Rosa per le donne come nel resto del sito.
- 9/12/2026: ricerca di fonti libere nuove su Milano (6 agenti: portali, enti, mondo, storia-cultura, civica, borsa; mandato in _idee/fonti_nuove_2026-12/). Idea "aste dei tribunali" (da EUNUCO, ok di Davide): fase 1 dopo la ricerca fonti, solo conteggi e medie per zona, mai nomi o indirizzi.
- 9/12/2026: in coda (da EUNUCO, scelta di Davide) "Il sole su Piazza Affari": i giorni di sole muovono la Borsa di Milano? Ipotesi scritta prima, scoperta su metà anni e conferma sull'altra metà, va bene anche "non si vede niente"; studio di curiosità, mai consiglio di investimento. Da verificare: serie giornaliera libera dell'indice (chiesta all'agente borsa) e soleggiamento nel meteo.
- 9/12/2026: in coda (da EUNUCO, scelta di Davide) "Le multe e il bilancio": le multe crescono negli anni di conti stretti? Ipotesi scritta prima, contano autovelox nuovi, Area C e Covid, va bene "non si vede niente"; "non incassato" mai come evasione. Fase 1 dopo le aste.
- 9/12/2026: ricerca fonti chiusa: circa 65 fonti nuove da oltre 40 editori non usati, sintesi in _idee/fonti_nuove_2026-12/SINTESI.md. Sole su Piazza Affari: nessuna serie giornaliera libera, per ora non fattibile. Fase 1 aste e multe avviate.
- 9/12/2026: Davide sceglie dalle fonti nuove 4 pagine (tar, natura, bonifiche, data-center; bonifiche e data center separate per scelta mia) e 4 capitoli (grandi-aziende Borsa, universita tasse, caldo ombra, anno-covid cassa integrazione). Mandato in bozze-grafici/fonti-dicembre/MANDATO.md. iNaturalist: controllo anti-robot anche dal browser, non aggirato: la pagina natura usa solo l'API di GBIF (conteggi a faccette).
- 10/12/2026: fase 1 aste: in parte (PVP senza prezzo finale né storico; dato vero solo in BDAG riservata): Davide sceglie PAUSA. Fase 1 multe: euro 1998-2025, autovelox 2021-2025, niente numero né tipi: Davide sceglie CAPITOLO in bilancio-comune (agente avviato, anteprima fc-bilancio-comune). Bozze pronte: tar, natura (solo GBIF; termini gbif.org dietro anti-robot), bonifiche (stato e tipo da Regione CC0), data-center (cursore al 50%, simulazione), capitoli fc-anno-covid, fc-universita, fc-grandi-aziende (63 quotate su 195 a Milano, nessun nome di società), fc-caldo.
- 10/12/2026: pubblicate (ok di Davide, titoli di lavoro) tar, natura, bonifiche, data-center e i capitoli Borsa (grandi-aziende), tasse (universita), ombra (caldo), cassa integrazione (anno-covid); commit 4aee7d4, controllate online. Anteprima del capitolo multe in anteprima/fc-bilancio-comune, in attesa dell'ok.
- 10/12/2026: pubblicato il capitolo multe in bilancio-comune (ok di Davide); descrizione della pagina: "le multe dal 1998".

- 10/12/2026: giro di 6 agenti chiesto da Davide (solo proposte, nessuna modifica al sito). Fable alto: grafici wow e storie non dette. Opus alto: revisione del codice, idee da Dove vanno i nostri soldi, fonti da classifiche/ONG/enti internazionali, fonti da archivi e memoria. Regole e rapporti in _idee/giro_2026-12-10/.
- 10/12/2026: Davide decide di usare i prezzi e salari di Milano 1605-1860 (GPIH, UC Davis, da De Maddalena) anche senza licenza scritta: in pagina si cita la fonte e si scrive che la licenza non è dichiarata. Capitolo in bozza per costo-vita.
- 10/12/2026: decisioni di Davide dopo il giro dei 6 agenti: (1) correggere tutto (Incroci vie mancanti, anteprima home vecchia, controlli numeri home, tessera Temperature, ricerca singolare/plurale, Cinema spariti, frasi superate), prima/dopo per Incroci e Cinema spariti; (2) prototipi da fare in bozza: Il tuo quartiere, Peste e Covid, Che casa compri (Disegnalo tu NO); (3) fonti da trasformare: JRC centri urbani (Milano in Europa), Classifiche del mondo (solo citazioni), OpenHistoricalMap (cinema e tram con le date), ClinicalTrials.gov (capitolo Ospedali); (4) archivi offshore ICIJ: non si usano.
- 10/12/2026 sera: Davide approva la pubblicazione di: correzione Incroci (bozze-grafici/correzioni-1210/incroci), capitoli Peste e Covid e Che casa compri (anteprime fc-peste, fc-prezzi-case), Il tuo quartiere su tutto il sito (docs/tuo-quartiere.js, tuo-quartiere/fai_anteprime.py, 25 pagine + home + scheda in apertura di quartiere), pagina Milano tra le città d Europa con 44 città (bozze-grafici/europa-v2). Limite 5 ore raggiunto: si pubblica tutto insieme dopo che l agente correzioni home (che tocca dopo_pubblicazione.py e docs/index.html) ha finito, dopo le 20:50.
- 10/12/2026 notte: Davide approva anche: capitolo studi clinici in ospedali (dati scaricati dall API v2 di ClinicalTrials.gov nonostante robots.txt Disallow /api/: deciso da Davide), capitolo pane e lavoro 1605-oggi (con il grafico 2 da rifare più disegnato, niente barre arancio/blu/viola/marrone), correzione Cinema spariti + mappa OHM anno per anno con colori rosso/verde lasciati così, tolta la vecchia mappa per decenni, capitolo tram dal 1876 in metro.
- 10/12/2026 notte: Davide approva la pagina Milano nelle classifiche del mondo (slug classifiche, tema soldi), bozza in bozze-grafici/classifiche-v2. Regola nuova in memoria: grafici moderni e non banali, niente barre colorate piatte né disegnini clip-art amatoriali.

- 10/12/2026 notte: pubblicato il secondo blocco (commit 63e004a): Il tuo quartiere su tutto il sito (docs/tuo-quartiere.js, home, pagina quartiere e 25 pagine con dato per quartiere), Cinema spariti con la mappa anno per anno e il cursore (OpenHistoricalMap, tolta la mappa per decenni), capitolo tram dal 1876 in metro, capitolo pane e lavoro 1605-oggi in costo-vita (licenza dei dati 1605-1860 non dichiarata, scritto in pagina), pagina nuova classifiche (Milano nelle classifiche del mondo, tema Soldi e lavoro, anni 2007-2026 in conta_sito). Il testo senza JavaScript di Cinema spariti è allineato al numero in alto (134 sale nel 1960). controllo.py segnala per costo-vita una forma radiale in #ch-cs1: è un grafico che c'era già, non toccato. Per il pubblicatore: la porta 8796 rifiuta le connessioni sotto carico, si usa un server proprio su 8797 con coda lunga e un wrapper che cambia solo sito.LOCALE.
- 10/12/2026 notte: secondo giro pubblicato (63e004a + 0ce361e). Davide sceglie 13 capitoli dai prototipi (q01 derby, q02 vite cinema, q03 ogni anno una linea, q04 noi là, q06 fila per una via, q07 nove mesi, q08 affitto calendario, q09 citofono, q11 cella San Vittore, q12 parchi Sempione, q13 gara, q14 chiesa e Comune, q17 causa) A COLORI, e 3 grafici rifatti (r01 fin dove arrivi, r09 sismografo, r06 Milano a cerchi). In lavorazione con 5 agenti Sonnet (mandato _idee/giro_2026-12-10/MANDATO_CAPITOLI_WOW.md). Lanciato anche un Opus che rifà i grafici deboli delle pagine non ancora toccate (grafici-opus/). Da decidere: grafico radiale già presente in costo-vita #ch-cs1.
- 10/12/2026 notte: approvati capitoli carceri (cella San Vittore), tribunale (quando finisce la causa), matrimoni (chiesa e Comune), bozze in bozze-grafici/fonti-dicembre/capitoli/{carceri,tribunale,matrimoni}; si pubblicano col prossimo giro.
- 10/12/2026 notte: approvati bici-auto-mezzi (r01 fin dove arrivi + gara, tolto il vecchio Da dove a dove), milano-trema (sismografo, colori in blu), chilometri-duomo (Milano a cerchi).
- 10/12/2026 notte: approvati capitoli derby (minuto per minuto), temperature (ogni anno una linea), nascite (nove mesi dopo), censimenti (citofono), comunita (noi là loro qui), vie (la fila per una via). Bozze in bozze-grafici/fonti-dicembre/capitoli/<pagina>/.
- 10/12/2026 notte: approvati 5 grafici rifatti dall Opus (o02 quartieri-che-cambiano, o04 morti, o01 occupazione, o06 stazioni, o08 area-c con titolo ibridi sopra i diesel); in lavorazione con 2 agenti Sonnet. Regola nuova: ogni agente salva man mano (AVANZAMENTO.md), scritta nei mandati e in memoria.

- 10/12/2026 notte: pubblicato il terzo blocco: 15 pagine con i capitoli nuovi (carceri cella San Vittore, tribunale quando finisce la causa, matrimoni chiesa e Comune, bici-auto-mezzi fin dove arrivi + gara con il vecchio "Da dove a dove" tolto, milano-trema sismografo, chilometri-duomo Milano a cerchi, derby minuto per minuto, temperature ogni anno una linea, nascite nove mesi dopo, censimenti citofono, comunita noi là loro qui, vie la fila per una via, suolo parchi e Sempione, costo-vita affitto a calendario, cinema-spariti vite delle sale). Dati nuovi: temperature/ogni_anno_una_linea.json, vie/vie_attese.json e .csv, suolo/parco_sempione_forma.json. Il tuo quartiere (tuo-quartiere.js) e i capitoli di 63e004a restano in censimenti, comunita, suolo, costo-vita, cinema-spariti. controllo.py segnala forme radiali in carceri #ch-st1 (cella San Vittore, nuovo, da decidere) e in costo-vita #ch-cs1 (già nota); suolo e chilometri-duomo approvati. Temi.json non toccato.
- 10/12/2026 notte: terzo giro pubblicato (2e3d841). Approvati i 5 grafici Opus (quartieri-che-cambiano, morti con h2 «Anno per anno, settimana per settimana», area-c con colori del prototipo, occupazione, stazioni con correzione -18%→-19%).
- 10/12/2026 notte: quarto giro pubblicato: i 5 grafici rifatti dall'Opus. area-c (tipi di motore: due colonne da 100 unite da nastri, ibridi sopra i diesel), morti (anno per anno, settimana per settimana), quartieri-che-cambiano, occupazione, stazioni. Correzione in stazioni: il calo dei saliti è 18,51%, quindi «−19%» e non «−18%» (doppio arrotondamento di tot_var25: Math.round(-18,5) dà -18); tot_var25 ora a due decimali in riepilogo.json e in stazioni/scripts/01_pulisci_stazioni.py. In quartieri-che-cambiano tolto dal testo visibile il nome del file nil.geojson. Nessun dato nuovo, temi.json non toccato.
- 11/12/2026: quarto giro pubblicato (3944f60). Dal giro grafici-opus-2 Davide sceglie pollini (catena), rumore (scala dei decibel), speranza-vita (sciame), case-popolari (vuoti): in costruzione con 2 agenti Sonnet. Violenza politica e Olimpiadi «così non mi piacciono»: l Opus le rifà con idee diverse e propone altre pagine (grafici-opus-3).
- 11/12/2026: approvati pollini (catena, semaforo tolto anche da ambrosia e scegli il polline), rumore (scala dei decibel, tolto il vecchio grafico dei decibel), speranza-vita (sciame, tolta la mappa), case-popolari (vuoti in scala di blu). Si pubblicano appena finiti i ritocchi di pollini e rumore.
- 11/12/2026: quinto giro pubblicato: pollini (catena delle allergie, colori a blu, titolo e immagine di condivisione nuovi: 26 periodi), rumore (scala dei decibel, tolto il vecchio grafico dei decibel), speranza-vita (sciame di cerchi al posto di mappa e classifica), case-popolari (colonne dei vuoti per motivo al posto di cursore e linee; tuo-quartiere.js resta). Nessun dato nuovo, temi.json non toccato.
- 11/12/2026: quinto giro pubblicato (0b2df36). Da grafici-opus-3 Davide sceglie pensioni (14 settembre, niente rosso per lei), attesa-fermata (Milano si sveglia), olimpiadi (la corsa a finire), data-center (quante Milano di corrente); in costruzione con 2 agenti Sonnet. Scartati: calendario della violenza politica, più ricco più caldo.
- 11/12/2026: approvati olimpiadi (corsa a finire, primo numero 17%), data-center (quante Milano di corrente), pensioni (14 settembre, blu e rosa), attesa-fermata (Milano si sveglia, capitolo nuovo). Lanciato un Opus per rifare i grafici esistenti delle pagine non ancora toccate (grafici-opus-4), compreso il radiale di costo-vita.
- 11/12/2026: sesto giro pubblicato: olimpiadi (la corsa a finire, linee a gradini della quota di costo finita, al posto del termometro delle fasi), data-center (corrente in volte la corrente della città di Milano, dati ISTAT 2024 in data/milano_citta.json), pensioni (il 14 settembre, calendario in blu e rosa), attesa-fermata (capitolo nuovo «Milano si sveglia»: mappe dei quartieri alle 3, 5, 6 e 7 e curva dei passaggi; dati in data/risveglio_forme.json, programma in scripts/risveglio_forme.py). Ricerca, novità, mappa del sito, date, conti e immagini di condivisione rigenerati.
- 11/12/2026: sesto giro pubblicato (af986b3). Da grafici-opus-4 Davide sceglie tutti e 6: scala (sipario), costo-vita (forbice casa-cibo, sostituisce #ch-cs1), eta-palazzi (a strati), dopo-il-2019 (buca e risalita), pioggia (16 giorni, tenendo le 88 ore nel testo), bilancio-comune (scontrino, verificare voci minori). In costruzione con 3 agenti Sonnet.
- 11/12/2026: approvati e in pubblicazione scala, costo-vita (forbice, niente più radiale), eta-palazzi (boom a colori), dopo-il-2019 (blu/lilla), pioggia (16 giorni, 88 ore nel testo), bilancio-comune (scontrino, 3 voci non confrontabili per riclassificazione). Davide: «ottimi, mettici un po di colore».
- 11/12/2026: giro grafici-opus-5 (Opus alto, 11 prototipi j01-j11, rapporto _idee/giro_2026-12-10/grafici-opus-5/RAPPORTO.md) più 5 prototipi di grafici-opus-4 mai mostrati prima (i03, i07, i08, i10, i11; i12 storia-case tenuto fuori perché debole). Davide sceglie 15 su 16: benessere, palazzi, appalti, poverta-educativa, aula, hinterland, tasse, cause-morte, ambrogini, sharing, cinque-per-mille, storia-centro, scuole-domani, consumi, turisti (scartato solo infortuni). In costruzione con agenti Sonnet. Pronti in anteprima i ritocchi decisi: pollini (barre «parte dopo» arancio → lilla M5), rumore (giorno arancio → giallo M3, verde «migliora» → blu M4), eta (dati ISTAT 2024: Milano 22,38 è la più giovane, Napoli 22,43; titolo nuovo con confronto automatico); da mostrare a Davide con le anteprime.
- 11/12/2026: approvati da Davide («Pubblica tutto») e in pubblicazione 18 pagine: 15 grafici rifatti del quinto giro (benessere strisce delle 14 città, palazzi colonne a due piani, appalti asse unico con freccia senza il caso più pesante, poverta-educativa frecce del tempo pieno + mappe in blu, aula sciame con tocco sul consigliere, hinterland sei mappe in un blu, tasse in euro di oggi 2015=100 con titolo sul soggiorno, cause-morte curve uomini/donne città metropolitana, ambrogini colonne con media del decennio, sharing quattro piccoli grafici, cinque-per-mille istogramma con nomi degli enti fuori scala come prima, storia-centro profilo dal Duomo, scuole-domani linee sul picco con cursore, consumi frecce 2018-2024, turisti mese per mese 2019/2024/2025) e i ritocchi pollini, rumore, eta. Scelte del coordinatore: lasciati i colori di categoria che le pagine già usavano (arancio opposizione in aula, magenta soggiorno in tasse, colori dei mezzi in sharing, cursore rosso del sito in scuole-domani); nei numeri grandi in alto di pollini e rumore restano rosso e arancio come da linee guida. Bozze in bozze-grafici/fonti-dicembre/capitoli/<pagina>/, programmi fai_/fai2_ in capitoli/scripts/.
- 11/12/2026: ottavo giro pubblicato (618c7f6): 15 grafici rifatti del quinto giro Opus e ritocchi pollini, rumore, eta. Deploy e Validatore ok, controllo dal vivo a 375 px ok sulle 18 pagine. dopo_pubblicazione.py aveva riscritto zoom16 e condividi.png di pagine estranee: ripristinati prima del commit. STATO_PROGETTO aggiornato.

- 14/12/2026: «Il tuo quartiere» si sceglie anche su una mappa delle strade (chiesto da Davide: difficile scegliere se non si sa il nome). Bottone «Non sai il nome? Trovalo sulla mappa» in home, pagina quartiere e 25 pagine; tocco, nome, «Scegli». Leaflet e fondo OpenStreetMap si caricano solo aprendo la mappa. Codice in `docs/tuo-quartiere.js`, script `tuo-quartiere/aggiungi_mappa.py`, prove `controlla_mappa.py` e `controlla_mappa2.py`. Pubblicata con il suo ok.

- 16/12/2026: da ora ogni grafico segue la skill «dataviz» (metodo e controlli, non la sua tavolozza): regola aggiunta in REGOLE_COMUNI.md e passata agli agenti in corso (lobby e revisione). Davide: andava usata da mesi.

- 16/12/2026: temperature aggiornate da sole. Davide ha scelto GitHub il 2 e il 17 del mese con commit diretto del bot (come ANPR); se un controllo non torna il giro si ferma e arriva la mail di GitHub. File: temperature/scripts/aggiorna_mese.py, temperature/scarti_brera.json, .github/workflows/temperature_mensile.yml; di riserva temperature/Aggiorna_temperature.bat (solo locale). Il testo statico per Google della pagina, sitemap e ricerca si rifanno dal PC ogni tanto e a gennaio (il giro di gennaio si ferma apposta, codice 4). Bozza e prove in _idee/giro_2026-12-16/temperature/.
- 16/12/2026: pubblicata la pagina Milano a Bruxelles (registro trasparenza UE), approvata da Davide; testo statico temperature rifatto.

- 16/12/2026: tolta da il-sito la frase «con l’aiuto dell’intelligenza artificiale» (decisione di Davide dopo la revisione).

- 16/12/2026: sesto giro Opus (grafici fuori regola): 13 prototipi k01-k13 in _idee/giro_2026-12-16/grafici-opus-6/prototipi/, mandati a Davide. Davide: «per ora aspetta»; nessuna scelta fatta, nulla costruito. In sospeso anche: correzioni sicure della revisione (contrasto, rosso solo Milano, mappe in blu) «non ora»; bozza titoli/risposte per le ricerche di Search Console (non decisa). Search Console: chiesta indicizzazione di rumore, classifiche, bruxelles (16/12).

- 17/12/2026: corretti due testi segnalati nel controllo per il giornalista: reati (riquadro rapine: +42% è per abitante, in casi +38%; ora scritto «in rapporto agli abitanti») e sfratti («Nel 2013 erano» → «Nel 2014 erano», il numero era del 2014). Bozza mail al giornalista in _idee/giornalista_2026-12-17/.
17/12/2026: pubblicato nella pagina omicidi il capitolo Anno per anno (comune 2004-2025, variazione sull'anno prima, Italia) e il riquadro 2025 (13 contro 6), approvati da Davide.

- 18/12/2026: home su computer più compatta (chiesto da Davide: troppo grande). Con un quartiere scelto, sopra 1100 px il riquadro nero si allarga (testata 1fr 1fr) e i 4 numeri stanno su una riga; sopra 800 px padding e caratteri più piccoli. Testata 30% più bassa a 1700 px (523 -> 370 px); telefono identico. Solo docs/tuo-quartiere.js. Prove in _idee/giro_2026-12-16/home-compatta/.

- 18/12/2026: domani (19/12) il sito esce sul Corriere. Regola di Davide: «imperativo non rompere il sito». Fino a dopo l uscita solo correzioni di numeri verificate e piccole; i prototipi k01-k13 scelti si costruiscono in anteprima e si pubblicano dopo l articolo. Giro di controllo con 5 agenti in _idee/corriere_2026-12-18/.

- 18/12/2026: pubblicato il giro di controllo prima del Corriere (dati nuovi carceri, medici, reati, omicidi, senza dimora, classifiche; correzioni di testo su ~30 pagine; 12 dei 13 grafici nuovi: aria rimandato perché il suo script non tiene le correzioni del 18/12).

- 18/12/2026 sera: giro Corriere pubblicato (64d42b9). In sospeso per la prossima sessione: tre notizie nuove (abitanti, bus ATM, inflazione), grafico aria k13, minori. Dettagli in STATO_PROGETTO.md.

- 18/12/2026 sera: pubblicate le tre notizie (abitanti 2026 su hinterland, comunita, censimenti; sinistri bus ATM su metro; inflazione novembre su costo-vita) e il grafico aria k13 (commit 304cc01, deploy e Validatore ok, dal vivo ok). Home e temi: 19,7 -> 19,4 su 100 stranieri. Da fare dopo l'uscita: ricalcolare le altre pagine che usano 1.362.863 (elenco in STATO_PROGETTO.md).

- 18/12/2026 sera: pubblicati gli abitanti ufficiali ISTAT al 1/1/2026 (Milano 1.361.193, prima la stima 1.362.863) in sette pagine: auto, catasto, ospedali, bonifiche, data-center, telefoni-pubblici, nascite (commit bd589f7, deploy e Validatore ok, dal vivo ok a 375 e 1280 px). Ricalcolo con i programmi dei filoni rilanciati (catasto, ospedali, telefoni, auto/regione_build e pagina.py) e con programmi nuovi in _idee/corriere_2026-12-18/tre_notizie/sette/; variazioni sotto l'1%, nessuna classifica ribaltata (bonifiche: Milano 10° -> 11° per un decimale). Nelle fonti scritto «ISTAT, popolazione residente al 1° gennaio 2026 (17 dicembre 2026, CC BY 3.0 IT)».

- 19/12/2026: Davide sceglie le idee del giro 19/12 (_idee/idee_2026-12-19/): 1 Scala museo B+C capitolo scala; 2 ombre A+C capitolo altezze; 3 Madonnina pagina nuova 6A+6B; 4 seggio A+C capitolo elezioni; 5 mura pagina nuova A+B+C; 6 fiumi A+B+C capitolo fogne; 7 bus capitolo attesa-fermata solo se si chiarisce la differenza col Politecnico (16.778 vs 10.288 corse bus 2016). In costruzione in anteprima con 7 agenti (mandato MANDATO_COSTRUZIONE.md).
- 19/12/2026: pubblicate le 7 idee (Scala museo, fiumi sotto l'asfalto, ombre delle torri, seggio di via Gluck, bus tagliati; pagine nuove Madonnina e Le mura invisibili) e corretto in Altezze il refuso dei 118 m (13 gruppi sopra 100 m, 3 nuovi).
- 21/12/2026: pubblicati i dati ISTAT nuovi (Bes 2026, cause di morte 2024, fecondità 2025, censimento 2025, verde 2024, nuzialità 2025, disoccupazione Lombardia 3° trim. 2026) in 9 pagine.
21/12/2026: pubblicati il capitolo La città per chi cammina (Senza dimora), il capitolo Quanto si usano le piscine (Impianti sportivi) e la pagina nuova I dehors del Covid (con il canone 2025 e i tavoli all'aperto su OpenStreetMap come dato di oggi).
- 21/12/2026 sera: pubblicati dehors, «La città per chi cammina» e piscine (266c4fe), verificati dal vivo. Davide approva le bozze come consigliato: benzina A+C in costo-vita (distributori nominati), San Siro B+C nel derby (Milan rosso ok, eccezione voluta), sportelli A+B in negozi, screening A+C in ospedali (titolo colon), gemelli A+C in nascite: in costruzione in anteprima (_idee/fonti_2026-12-21/MANDATO_COSTRUZIONE_2.md). Search Console (3 mesi): neve-e-nebbia 934 comparse e temperature 904, le due pagine più viste; «da quanto non nevica a Milano» prima ricerca del sito, 0 clic. Davide approva tutte e sei le idee (_idee/meteo_2026-12-21/MANDATO.md): ultima nevicata, nevicata del 1985, risposte in alto su temperature, «Ieri a Brera» quotidiano, pagina nuova «Natale a Milano» prima del 25/12, correzione descrizione troncata e dati neve fermi al 25/08/2025.
- 21/12/2026: pagina «Natale a Milano» approvata da Davide: titolo «Natale a Milano», indirizzo /natale, tema clima, nell'elenco DOPO Temperature (mai prima). Si pubblica dopo i cinque capitoli (benzina a 40 litri, San Siro, sportelli, screening, gemelli) approvati lo stesso giorno.
- 21/12/2026: Temperature: Davide approva la pubblicazione di risposte in breve, riquadro dell'ultimo giorno e ultimi 20 inverni (rosso tolto, arancio per il caldo); NO all'aggiornamento quotidiano: il riquadro mostra l'ultimo giorno della serie, aggiornata col giro del 2 e del 17. temperature/scripts/ieri.py e proposta yml restano non attivi.
- 21/12/2026: pubblicati i cinque capitoli approvati da Davide: «Il pieno, pompa per pompa» in costo-vita (il pieno è di 40 litri, come il primo capitolo: differenza tra la pompa più economica e la più cara 14 € invece di 18; i dati ricalcolati da costo-vita/scripts/benzina_pieno_dati.py), «San Siro, lo stadio più pieno d'Italia» in derby (Milan rosso), «La banca sotto casa» in negozi, gli screening in ospedali e i gemelli in nascite. Pagina derby e pagina negozi citavano un programma dentro _idee: copiati in derby/scripts/stadio_spettatori.py e negozi/scripts/banche_sportelli.py. Solo commit locale, nessun push.
- 21/12/2026: pubblicati e verificati dal vivo i cinque capitoli (1828069): benzina pompa per pompa con pieno da 40 litri (14 €), San Siro, sportelli, screening (colon solo citato, licenza assente), gemelli. Neve e nebbia: Davide approva pubblicazione, fonte IEM (METAR) dal 25/08/2025 perché NOAA ISD è fermo, aggiornamento DUE VOLTE AL MESE nel giro del 2 e del 17 (no quotidiano); tolto «dal 2013 nessun giorno sotto zero» (ARPA dà 1/3/2018).
- 21/12/2026: pubblicati e controllati in locale (nessun push): Temperature (risposte in breve, «L'ultimo giorno misurato a Brera» che legge l'ultimo giorno della serie, ultimi 20 inverni, descrizione corretta; ieri.py e proposta giornaliera restano fuori), Neve e nebbia (dati portati al 21/12/2026 con i rapporti METAR dell'Iowa Environmental Mesonet perché NOAA è fermo al 24/08/2025; riquadro «L'ultima nevicata a Milano» e capitolo sulla nevicata del 1985; workflow temperature_mensile.yml ora aggiorna anche la neve il 2 e il 17) e la pagina nuova «Natale a Milano» (/natale/, tema clima, subito dopo Temperature nell'elenco; in conta_sito ANNI 1763-2025). Il conteggio degli anni di neve-e-nebbia in conta_sito.py resta 1952-2025: ora i dati arrivano al 2026, da decidere.
- 22/12/2026: online 0cd99b1 (Temperature, Neve e nebbia, Natale a Milano), verificato dal vivo. Search Console: /natale/ già indicizzata; chiesta reindicizzazione per neve-e-nebbia e temperature.
- 22/12/2026: rapporto fonti Fable (_idee/fonti_2026-12-22/RAPPORTO.md, 8 schede). Davide sceglie bozze per pagine nuove: vento, caldaie, Milano agricola «riso (con vino)», centri commerciali; approfondire la Chiesa di Milano (diocesi); nuovo giro di ricerca fuori (_idee/fonti_2026-12-22b). File ISPRA scaricato contro robots: «No, lascialo».
- 22/12/2026: scelte di Davide sulle bozze: vento = A+B+C con focus su C; caldaie = A+B con gasolio (quante, poi dove stanno); Milano agricola = mix A+B+C; centri commerciali = mix A+B+C (estratto OSM di ottobre tenuto); Chiesa = pagina intera in sei capitoli (bozze). Pagine in costruzione in anteprima.
- 22/12/2026: secondo giro fonti (_idee/fonti_2026-12-22b/RAPPORTO.md, 7 schede + 4 capitoli). Davide: «prova tutto e poi capiamo» → bozze di tutto (scioperi, merci, fiere; acqua, sole, condizionatore; eclissi, stelle, capitoli reati-europa, affitti-notti, colonnine).
- 22/12/2026: vento e caldaie approvate da Davide (/vento clima, /caldaie casa), in pubblicazione. Chiesa: titolo «Milano e la Chiesa», /chiesa; nuova bozza B+C con i preti in copertina (età media 64,1 e quanti erano prima). Agricola e centri commerciali costruiti: tolti cerchi ad area e treemap (vietati) prima di mostrarli.
- 22/12/2026: approvate da Davide anche Milano agricola (/milano-agricola, tema clima, con correzione della frase in Suolo) e centri commerciali (/centri-commerciali, tema soldi): da pubblicare dopo vento e caldaie. Chiesa: bozza D approvata, in costruzione come pagina /chiesa.
- 22/12/2026: pubblicate in locale «Il vento che non c'è» (/vento/, tema clima, in home dopo Aria) e «Come si scalda Milano» (/caldaie/, tema casa, dopo Quanto consumano le case): dopo_pubblicazione e controlli ok (controllo.py, numeri in home, html-validate, 375 e 1280 px). Programmi e note in vento/ e caldaie/ (il montaggio di caldaie sta in bozze-grafici/caldaie-v2/). Solo commit locale, nessun push.
- 22/12/2026: scelte di Davide sul secondo giro: scioperi = mix A+B+C; merci = mix A+B+C (mappa senza bolle); «Il cielo di Milano» = eclissi (A+B) + stelle; capitoli tutti e quattro (fiere in turisti, furti Europa in reati, notti in affitti-brevi, punti di ricarica in case-energia). In costruzione in anteprima (_idee/fonti_2026-12-22b/MANDATO_COSTRUZIONE.md).
- 22/12/2026: acqua sotto Milano = pagina (mix A+B+C); sole = pagina (A+B+C) + capitolo «Feste grigie» in natale; condizionatore = capitolo nella pagina caldaie. In costruzione in anteprima.
- 22/12/2026: «Milano e la Chiesa» approvata (/chiesa, tema persone), da pubblicare dopo agricola e centri.
- 22/12/2026: «Il cielo di Milano» approvata (/cielo, tema clima), in coda di pubblicazione.
- 22/12/2026: «Le merci di Milano» approvata (/merci, tema Muoversi), in coda. Davide chiede un motore delle costellazioni («a che ora a Milano e che giorno») per Il cielo di Milano: si pubblica il cielo com'è, il capitolo arriva dopo come aggiunta (bozza in bozze-grafici/cielo-v3/).
- 22/12/2026: «Il venerdì degli scioperi» approvata (/scioperi, tema Muoversi), in coda.
- 22/12/2026: pubblicate in locale «Milano agricola» (/milano-agricola/, tema clima, in home dopo Quanto suolo si consuma) e «La cintura dei centri commerciali» (/centri-commerciali/, tema soldi, dopo I negozi di Milano); in Suolo corretta la frase sulle risaie che «non si possono separare», con il rimando a Milano agricola. dopo_pubblicazione e controlli ok (controllo.py, numeri in home, html-validate, 375 e 1280 px). Programmi e note in milano-agricola/ e centri-commerciali/, montaggio in bozze-grafici/*-v2/. Solo commit locale, nessun push.
- 22/12/2026: online agricola e centri (ca9115a). Approvati da Davide: /acqua-sotto (clima), /sole (clima), capitolo «Feste grigie» in natale, capitolo clima (gradi giorno) in caldaie: in coda dopo il giro chiesa-cielo-merci-scioperi.
- 22/12/2026: approvati i quattro capitoli (fiere in turisti, furti Europa in reati con titolo prudente «Milano è quarta su 101 grandi province europee per furti denunciati», notti piattaforme in affitti-brevi, punti di ricarica in case-energia): in coda con acqua, sole, Feste grigie, clima nelle caldaie.
- 22/12/2026: motore delle costellazioni approvato per Il cielo di Milano (da bozze-grafici/cielo-v3), conteggio «in un cielo di città» fino alla grandezza 2 invece di «di solito» (scelta del coordinatore: l'Orsa Maggiore risultava a 0). In coda con l'ultimo giro.
- 22/12/2026: pubblicate in locale «Milano e la Chiesa» (/chiesa/, tema persone, in home dopo Coppie), «Il cielo di Milano» (/cielo/, tema clima, dopo Neve e nebbia), «Le merci di Milano» (/merci/, tema Muoversi, dopo Aeroporti) e «Il venerdì degli scioperi» (/scioperi/, nel menu «Scioperi dei mezzi», dopo L’attesa alla fermata). dopo_pubblicazione e controlli ok (controllo.py, numeri in home, html-validate, 375 e 1280 px). Nel conto di «Il sito» non entrano i dati non ancora pubblicati di altri lavori. Restano da aggiungere le fonti delle pagine nuove nella pagina Fonti e i rimandi da Matrimoni e Scuole alla Chiesa. Solo commit locale, nessun push.
- 22/12/2026: online chiesa, cielo, merci, scioperi (420c554 + 2676202: nelle merci il grafico a pallini da 100 veicoli diventa barre, regola di Davide). Avviato l'ultimo giro: acqua-sotto, sole, Feste grigie, clima nelle caldaie, costellazioni nel cielo, quattro capitoli.
- 22/12/2026: ultimo giro in locale: pubblicate «L’acqua sotto Milano» (/acqua-sotto/, tema clima, in home dopo Acqua del sindaco) e «Quanto sole prende Milano» (/sole/, tema clima, dopo Il vento); capitoli «Feste grigie» in Natale, clima nelle Caldaie, motore delle costellazioni nel Cielo (ora da cielo-v3), fiere in Turisti, Milano in Europa in Reati (titolo «Milano è quarta su 101 grandi province europee per furti denunciati»), notti delle piattaforme in Affitti brevi, punti di ricarica in Case ed energia. dopo_pubblicazione e controlli ok (controllo.py sulle 9 pagine, numeri in home, html-validate, 375 e 1280 px). Solo commit locale, nessun push.
- 22/12/2026: online l'ultimo giro (cb9a29a): acqua-sotto, sole, Feste grigie, clima nelle caldaie, costellazioni nel cielo, fiere, Milano in Europa, notti piattaforme, punti di ricarica. Verificato dal vivo. STATO_PROGETTO aggiornato.
- 22/12/2026: pagina Fonti rigenerata (ferma al 18/11): da 123 a 166 pagine, da 432 a 644 righe, da 64 a 130 editori. Il programma ora salta i riquadri «Come citarci», legge fonti e limiti anche nei riquadri che si aprono (senza questa correzione il rilancio avrebbe svuotato i limiti di molte pagine) e riconosce gli editori nuovi; tolte correzioni vecchie che nascondevano fonti nuove. Aggiunti i rimandi natale→sole, caldaie e fogne→acqua-sotto, matrimoni e scuole→chiesa e le costellazioni nella descrizione del cielo. dopo_pubblicazione e controlli ok (controllo.py, numeri in home, html-validate, 375 e 1280 px). Solo commit locale, nessun push.
