# Di cosa si muore a Milano (cause di morte ISTAT, 2010-2023)

Filone nuovo del 30/11/2026. Pagina: `docs/cause-morte/` (bozza in `bozze-grafici/cause-morte-v2/`, anteprima con `python -I -X utf8 bozze-grafici/anteprima.py cause-morte`).

## Fonte
- ISTAT, indagine sui decessi e sulle cause di morte, «Mortalità per territorio di residenza» (esploradati.istat.it, tema Salute e sanità, Cause di morte). Flusso SDMX `IT1:39_494_DF_DCIS_CMORTE1_RES(1.0)`, tavole `..._RES_1` («Causa - prov.»), scaricate il 30/11/2026. Licenza CC BY 4.0 (note legali ISTAT).
- Territori: Milano = città metropolitana (codice ISTAT ITC45), Lombardia (ITC4), Italia (IT). Residenza del defunto. Causa iniziale, lista europea abbreviata (ICD-10).
- Età alla morte: ISTAT, demo.istat.it, «Decessi e tassi specifici di mortalità per classi di età» (anagrafe, provincia di Milano), `Decessi-Tassi-Provincia_Milano.csv`. È una fonte diversa (anagrafe, non schede di morte): 32.797 morti nel 2023 contro 32.509 delle schede. Usata solo per il grafico per età e per l'età mediana.
- Controllo della popolazione standard: il rapporto ISTAT «Cause di morte, anno 2023» dice che i tassi standardizzati usano la popolazione standard europea di Eurostat (revisione 2013), classi di 5 anni (0, 1-4, …, 95+); Italia 2023: 82,6 ogni 10.000, uguale al nostro file (82,57).
- Numero di aiuto: Telefono Amico Italia 02 2327 2327, «tutti i giorni 24 ore su 24», verificato sul sito telefonoamico.it il 30/11/2026; in pericolo immediato 112 o 118.

## Metodo
- `scripts/01_scarica.py` (RES_1, RES_2, RES_8) e `scripts/02_scarica_popolazione.py` (popolazione per età): scaricano in `raw/`. **Di fatto sono serviti solo i file RES_1 di ITC45, ITC4, IT**: RES_2 (causa per età) e RES_8 non sono arrivati, vedi limiti. I file di popolazione scaricati (`istat_POP_*`, `istat_RIC_ITC45`) non sono usati.
- `scripts/03_costruisci.py`: legge RES_1 e scrive `docs/cause-morte/data/riepilogo.json` e tre CSV. Tassi ISTAT per 10.000 moltiplicati per 10 (per 100.000). Gruppi di cause sommando codici ISTAT: demenza = 5_1 + 6_2; altre malattie del sistema nervoso = 6 − 6_2; «altre cause» calcolate nella pagina come totale meno i gruppi in elenco.
- Tasso standardizzato per età = come lo dà ISTAT (metodo diretto, standard europea 2013). Tasso grezzo = morti / popolazione media (MRATE di ISTAT). La pagina mostra il confronto: Milano 2010 → 2023, a parità di età −15% (879 → 745 ogni 100.000), grezzo +8% (932 → 1.004).

## Cose trovate (da sapere)
1. **Rottura nel 2010.** La serie ITC45 passa da 3,81 milioni di abitanti (2009) a 3,01 (2010): fino al 2009 la «provincia di Milano» dei dati comprende Monza e Brianza. Morti 2009: 34.833; 2010: 28.018. Per questo la pagina parte dal 2010 e 2003-2009 non è usato.
2. **Per Milano ISTAT dà il tasso standardizzato solo per tutte le cause insieme.** Per Lombardia e Italia c'è per ogni causa e sesso. Quindi i grafici su cambiamento per causa, uomini/donne e confronto con l'Italia usano la **Lombardia** (dichiarato nella pagina). Per Milano restano i numeri: morti per causa, covid, cause esterne, grafico per età, tasso totale.
3. **Prova di una stima per Milano per causa (non usata).** Tasso grezzo di Milano × (standardizzato/grezzo della Lombardia): sul totale sbaglia dello 0,9% nel 2023 ma del 3,9-4,3% nel 2010-2012 (uomini fino a +6%). Troppo per un confronto 2010-2023: non pubblicata.
4. **Cause non ben precisate** (codice 16): 337 morti nel 2010, 806 nel 2019, 1.553 nel 2023. Salgono anche «altre malattie del cuore» e «cause sconosciute». Indebolisce i confronti tra cause vicine (demenza, cuore, ischemiche).
5. **Covid 2020** a Milano: 7.659 morti con causa Covid su 41.763 (31.445 nel 2019): +10.318, di cui 2.659 in altre cause. Nel 2023 il Covid è 798.
6. **Popolazione del censimento 2011**: gli abitanti usati da ISTAT saltano (3,03 → 3,13 milioni tra 2011 e 2013): i tassi 2011-2013 hanno piccoli scarti.
7. Suicidi a Milano: 192 (2010), 195 (2019), 211 (2023); 141 uomini e 70 donne nel 2023. Strade: 170 → 115. Cadute: 136 → 279 (anche per l'invecchiamento).

## Rapporto con le altre pagine
`morti/` (giorno per giorno), `anno-covid/` (eccesso di morti), `speranza-vita/`, `anziani/`: la pagina rimanda a `morti/` e `anno-covid/` e non ripete l'eccesso di mortalità.

## Da fare se ISTAT torna raggiungibile
Il 30/11, dopo molte richieste ravvicinate, `esploradati.istat.it` ha smesso di rispondere a questo PC (la connessione non si apre più; probabile blocco per numero di richieste, non confermato da ISTAT). Ripetere con **al massimo 1 richiesta ogni 30 secondi** e provare: (a) RES_8 per ITC45 con DATA_TYPE=STMRATE, tutte le cause; (b) RES_2 con cause e classi di età per ITC4 (si saprebbe se esistono): con la causa per età della Lombardia e la popolazione per età di Milano si potrebbe calcolare un tasso standardizzato per causa anche per Milano (standardizzazione indiretta). Se (a) c'è, basta rilanciare `03_costruisci.py` e la pagina usa Milano al posto della Lombardia da sola (`X0='mi'`).

## Aids e overdose per i trentenni (4/12/2026, anteprima)
- ISTAT «Health for All - Italia» (giugno 2026, https://www.istat.it/it/archivio/14562): cause di morte per REGIONE dal 1990, per provincia solo dal 2003. Il programma è solo .exe: `scripts/05_aids_giovani.py` legge i file di dati (`HFA/Data/<area>.ind` codici, `.par` territori, `.<anno>` float32 per indicatore × territorio, -1e8 = mancante; area 10000 = regioni, 10300 = province lombarde). Copie in `raw/fonti_esterne/` (non nel repo).
- Lombardia, uomini 25-34: 1995 180,8 morti ogni 100.000, di cui Aids 84,6 (47%); 1999 94,1 / 7,0: il 90% del calo sono morti per Aids in meno (Italia 88%).
- Overdose DCSA: per regione online solo dal 2005 (rapporti dal 2014); anni Novanta solo totale Italia (1.080 nel 1998, 1.002 nel 1999, Relazione al Parlamento 1999). ISTAT «dipendenza da droghe» (5_3) inutilizzabile come serie: nel 2007 si dimezza e raddoppiano gli avvelenamenti accidentali (17_1_4).
- HFA e CMORTE differiscono fino al 7,8% sui morti per Aids degli uomini 2003-2023 (HFA rivista).

## Aggiornamento del 21/12/2026: anno 2024
- `scripts/06_aggiungi_2024.py` aggiunge il 2024 alle tavole RES_1 (richiesta con `startPeriod=2023` per ITC45, ITC4 e IT, scaricate il 21/12/2026) e controlla il 2023: 0 valori diversi su 515 (Milano), 780 (Lombardia), 801 (Italia) righe. `03_costruisci.py` ora va dal 2010 al 2024 e prende i morti per eta' del 2024 (`demo_decessi_tassi_Milano.csv` arriva al 2024; file `morti_per_eta_2024.csv` al posto di `..._2023.csv`).
- Milano 2024: 31.729 morti (2023: 32.509); tumori 9.159 (28,9%), cuore e vasi 8.764 (27,6%); tasso a parita' di eta' 710 ogni 100.000 (2010: 879, -19%); strade 93, Covid 336; eta' mediana alla morte 82,6 (uomini) e 87,2 (donne).
- La parte sui trentenni e sull'Aids (Health for All, 1990-2023) non e' toccata.
