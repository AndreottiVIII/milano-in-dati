# Una città di studenti: note

Pagina nuova (bozza in bozze-grafici/universita-v2/, dati in docs/universita/data/). Non pubblicata, non nel menu.

## Fonti e licenze
- MUR, Ufficio di statistica, dati-ustat.mur.gov.it, dataset "Iscritti" (dati ANS, ago-ott 2026), IODL 2.0. File usati (in dati_grezzi/): 01 iscritti per anno, 02 per ateneo (dal 2000/01), 10 internazionali per ateneo (diploma estero, dal 2010/11), 14a residenza x sede corso x gruppo (dal 2010/11, senza telematiche, occorrenze <5 escluse), 18 ateneo x gruppo disciplinare, 14c (scaricato, non usato), 00 info (definizioni). robots.txt MUR: Crawl-Delay 10 s e /api/ vietato: scaricato solo /download/ con pausa 11 s (una sola chiamata iniziale all'API per leggere i nomi dei file, poi mai più).
- Comune di Milano, DS752 "Iscritti nelle università milanesi" 2017/18-2024/25, IODL 2.0 (la scheda CKAN dice "other-at" ma il testo cita IODL 2.0). Usato per i corsi 2024/25 e come controllo dei totali. robots.txt del portale restituisce una pagina di manutenzione, senza regole.
- ISTAT, limiti amministrativi 2021 generalizzati (regioni), CC BY 4.0, già in pendolari/raw.
- Residenti Milano 2024: docs/eta/data/eta.json (Comune, CC BY).

## Passi (universita/scripts/)
01_scarica.py, 02_elabora.py (scrive docs/universita/data/), 03_mappa.py (regioni semplificate). Python con -I -X utf8.

## Limiti e difetti trovati
- Serie MUR: scalino 2009/10-2010/11 (da indagine ad ANS), 2009/10 mancante per ateneo; in MUR 01 il 2000/01 e il 2001/02 hanno lo stesso valore (non usato: serie da file 02).
- Salti: Cattolica 2017→2018 -2.8k e 2020→2021 +6.8k, San Raffaele 2020→2021 raddoppia. Comune 2018/19 incompleto (Cattolica 27.7k): per le serie solo MUR.
- Nel CSV del Comune accenti e apostrofi sono U+FFFD; ricostruiti (davanti a lettera = apostrofo, altrimenti à). Nomi corso con maiuscole diverse sommati ignorando le maiuscole.
- Telematiche: 323k iscritti nel 2024, quasi tutte a Roma/Napoli: escluse dai confronti con l'Italia e tra città.
- 14a: 184.341 iscritti con corso in provincia di Milano (codice sede 215); Comune dice 186.099 con corso nel comune di Milano: definizioni diverse.
- Humanitas (Rozzano) fuori dai sette (2.193). Residenze universitarie e affitti studenti: nessun dato aperto trovato.

## Capitoli aggiunti il 1/12/2026: Erasmus, ricerca, fondi europei
Tre capitoli nuovi nella stessa pagina (anteprima in bozze-grafici/universita-v2/, dati nuovi in docs/universita/data/, i file di dati già pubblicati non sono stati toccati). Python con -I -X utf8.

### Erasmus (04_erasmus.py)
- Fonte: Digital Geography Lab, Università di Helsinki, «Mobility of Erasmus+ students in Europe: geolocated individual and aggregate mobility flows from 2014 to 2023», v1.1 (4/8/2025), Zenodo 16737523 (DOI 10.5281/zenodo.16737523), CC BY 4.0; parte dai dati grezzi della Commissione europea e aggiunge il comune. File usato: Erasmus_2014-2023_individual.parquet (53 MB) in universita/raw/erasmus/ (copiato da _esplorazione/dati_nuovi/erasmus_flussi/; lo script lo riscarica da Zenodo se manca).
- Metodo: solo Higher Education e Participant Profile = Learner; somma di Actual Participants; Milano = comune LAU IT_015146 (campi orig_LAU e dest_LAU). «Partiti» = studenti di una sede di Milano che vanno all'estero, «arrivati» = studenti stranieri in una sede di Milano. Anno = anno di inizio della mobilità. Confronto con Roma, Bologna, Torino, Napoli, Padova, Firenze con gli stessi conti sui loro codici LAU.
- Atenei: i nomi sono scritti in tanti modi (POLIMI, UMIL, UB, UNIMIB, UCSC, UNISR, apostrofi rotti): riuniti con parole chiave in ateneo(); «Accademie» = Brera, NABA, IED, Accademia della Moda, conservatorio, Scuole civiche, scuole per interpreti. Restano «Altro» (aziende e studi dei tirocini, 522 arrivi senza nome) e «Errore» (254 arrivi di atenei di Napoli che il file attribuisce a Milano).
- Numeri verificati: 33.084 arrivati e 40.623 partiti (Italia 219.780 e 307.488: Milano 15,1% e 13,2%); Spagna, Francia e Germania 54,0% degli arrivati (52,8% dei partiti); 2019→2023 arrivati +25,7%, partiti +8,3%; Politecnico 11.105/11.012, Statale 4.918/10.243.
- Limiti: sono mobilità, non persone; solo borsisti Erasmus+ (nel 2023 4.788 arrivati, 5.272 partiti); sedi fuori dal comune (Humanitas a Rozzano) non contate; tirocini 8% delle partenze; il file individuale da 1,1 GB non serve (il parquet ha gli stessi dati).

### Ricerca (06_ricerca.py)
- Fonte: OpenAlex (openalex.org), CC0. Solo conteggi letti il 1/12/2026 con piccole interrogazioni (group_by, una al secondo, senza chiave né email). Le risposte originali (campo _url = richiesta esatta) sono in universita/raw/openalex/ (copiate da _esplorazione/dati_nuovi/openalex_atenei/raw); i programmi che hanno fatto le interrogazioni sono in _esplorazione/dati_nuovi_scripts/openalex_*.py (qui non rilanciati: lo script 06 legge solo le risposte già salvate).
- Metodo: «enti di Milano» = 70 enti che OpenAlex colloca a Milano (atenei, ospedali di ricerca, INFN, CNR, Human Technopole; esclusi imprese ed enti di governo), elenco in raw/openalex/insiemi_enti.json. Lavori con almeno un autore di uno di quegli enti, SEMPRE senza il tipo «dataset»; Italia = lavori con almeno un autore con affiliazione italiana; quota sul totale dei lavori dell'anno (anche quelli senza materia). Ultimo anno chiuso 2025 (2026 parziale, non mostrato). Materie = 26 «campi» di OpenAlex (primary_topic.field), nomi tradotti.
- Il salto dei dataset: nel 2025 gli enti milanesi hanno 5.224 «dataset», 4.889 dall'archivio di un'unica sede di pubblicazione dell'Università Statale (registrato in blocco); nel 2019 5.476. Con i dataset il 2025 sembra +24% sul 2024 (46.088 contro 37.081), senza +11% (40.864 contro 36.896).
- Numeri verificati: 40.864 lavori nel 2025 (16.331 nel 2010, ×2,5; Italia ×2,2); quota 17,1% (2010), 18,2% (2019), 19,4% (2025); medicina 40,5% contro 27,5% in Italia (38,3% a Milano nel 2015); atenei 2010→2025: Statale 5.523→13.177, Politecnico 2.892→8.259, Cattolica 1.829→5.737, Bicocca 2.011→5.457, San Raffaele 684→3.032, Bocconi 552→1.318, IULM 31→167.
- Limiti: affiliazioni e materie assegnate da un programma automatico (errori); la copertura di OpenAlex cresce nel tempo; contati tutti i tipi di lavoro; nessuna misura di qualità; nessun controllo con Scopus o Web of Science (non liberi); 70 enti scelti da OpenAlex, alcuni fuori dal comune.

### Fondi europei (05_cordis.py)
- Fonte: CORDIS, Commissione europea (cordis.europa.eu/data/, i file indicati dal catalogo dei dati aperti dell'UE, CC BY 4.0). Archivi interi in CSV del Settimo programma quadro (agg. 23/12/2024, ultimo), di Horizon 2020 e di Horizon Europe (agg. 5/11/2026; Horizon Europe è in corso), scaricati il 1/12/2026 con User-Agent «milano-in-dati/1.0», un file per programma (zip tolti dopo l'estrazione, restano organization.csv e project.csv in universita/raw/cordis/). Nota: il robots.txt di cordis.europa.eu vieta /data/ ai programmi che esplorano il sito; i tre zip sono stati presi con un solo link diretto ciascuno, quello ufficiale del catalogo dati.
- Metodo: file «organization» (una riga = un ente in un progetto), somma di ecContribution = contributo UE assegnato. Tolti i ruoli thirdParty e associatedPartner (in Horizon Europe la somma senza terze parti coincide con ecMaxContribution dei progetti: 65.459 contro 65.462 milioni; con le terze parti si conterebbe due volte). «Ente di Milano» = paese IT e campo città uguale a Milano/Milan, tolta la sigla della provincia (Rozzano, Segrate, San Donato, Bresso ecc. sono fuori). Roma, Torino, Bologna, Padova, Napoli con la stessa regola. Anno = inizio del progetto (project.csv ha virgolette rotte nei testi: letti solo i primi campi con un'espressione regolare, tutti i record letti).
- Enti riuniti per nome (Politecnico, Statale, Bicocca, Bocconi, Cattolica, Vita-Salute, ospedale e fondazione San Raffaele, Mario Negri, IFOM, IEO ecc.); l'ospedale San Raffaele e lo IEO sono società nei dati ma messi tra i centri di ricerca.
- Numeri verificati (milioni di euro, enti con città Milano): Settimo programma quadro 484,2 (13,6% dell'Italia: 3.548,1); Horizon 2020 719,0 (12,7%: 5.650,6); Horizon Europe 806,6 (15,2%: 5.290,5), in tutto 2.009,7 (13,9%). Primo il Politecnico con 488,5 (88 + 189 + 212), poi Statale 219,0, Bocconi 135,1, Bicocca 91,6, San Raffaele (ospedale e fondazione) 89,2, Cattolica 74,9. Milano seconda dopo Roma (3.507,4), davanti a Torino 769,3, Bologna 555,8, Padova 416,5, Napoli 337,6. Università 52% degli importi, imprese 24%. I numeri della fase di raccolta (704 e 771) erano per provincia (NUTS3) e non verificati: sostituiti.
- Limiti: assegnato non speso; euro del momento; Horizon Europe incompleto; sedi legali (CNR 767 milioni e ENEA 325 contano tutti a Roma); città metropolitana fuori dal comune circa 178 milioni (Rozzano 28); enti con più codici riuniti solo per i principali.


---
## Capitolo «Quanto si paga di tasse» (9 dicembre 2026)

Bozza: `bozze-grafici/fonti-dicembre/capitoli/universita/index.html`, anteprima `docs/anteprima/fc-universita/`.

### Fonte e licenza
- MUR, Ufficio di statistica, portale dei dati dell'istruzione superiore, dataset «Contribuzione e interventi atenei» 2022-2025 (https://dati-ustat.mur.gov.it/dataset/2025-contribuzione-e-interventi-atenei e gli analoghi 2017-2024). Licenza letta nel campo «Licenza» della pagina di ogni dataset: Italian Open Data License v2.0. robots.txt: pausa di 10 secondi (rispettata).
- `scripts/07_scarica_tasse.py` scarica, riprendendo da dove si è fermato, contribuzione media, gettito, iscritti, classi ed esoneri 2017-2025 in `raw/mur_contribuzione/`.

### Metodo
- `scripts/08_dati_tasse.py` -> `docs/universita/data/tasse.json`, `tasse_atenei_2021_2025.csv`, `tasse_milano_classi_2024_25.csv`.
- Tassa media (TASSA_MEDIA_PAGANTI_LAUREA): media per chi paga, esclusi gli esonerati del tutto; «tutti gli iscritti» li conta con zero. Il tracciato record del MUR segnala un cambio di metodo dall'a.a. 2021/22: la serie parte da lì (2021/22-2024/25).
- Classi: le 32 classi del MUR riunite in 5 fasce (fino a 500, 500-1.500, 1.500-3.000, 3.000-6.000, oltre 6.000). Controllo: per ogni ateneo milanese somma delle classi + esonerati totali = iscritti in regola con le tasse (T1).
- Sette atenei di Milano come nella pagina; Humanitas (Rozzano) solo nel grafico a punti.
- Dati di tutto l'ateneo (anche sedi fuori Milano): la Cattolica incassa 270 milioni dai corsi di laurea perché conta tutti i campus.
