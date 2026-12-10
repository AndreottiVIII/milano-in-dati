# Studi clinici (capitolo «Gli studi clinici» della pagina Ospedali)

Bozza del 10/12/2026, non pubblicata. Anteprima: `docs/anteprima/fc-ospedali/`.

## Fonte e licenza
- ClinicalTrials.gov, National Library of Medicine (National Institutes of Health, Stati Uniti). Interfaccia ufficiale per i programmi, API v2 (`https://clinicaltrials.gov/api/v2/studies`), senza chiave.
- Uso libero citando la fonte (mandato di Davide). La pagina attuale delle condizioni d'uso non si legge con un programma: da rileggere a mano (https://clinicaltrials.gov/about-site/terms-conditions). In pagina si cita la fonte con la data di scarico.
- robots.txt: ha `Disallow: /api/` con `Crawl-delay: 1`, ma l'API v2 è l'interfaccia per i programmi offerta dal sito e indicata nel mandato; l'ho usata come richiesto, con una richiesta ogni 1,5 secondi e un User-Agent che dice cosa sono (`milano-in-dati/1.0`). 27 pagine da 1.000 studi + 11 pagine di sole sigle.

## Passi (si rifanno dalla radice del progetto, con `python -I -X utf8`)
1. `studi-clinici/scripts/01_scarica.py`: tutti gli studi con almeno un centro in Italia (ricerca `query.locn=Italy`, 26.641 studi) in `raw/italia/pag_NNN.json.gz`, più l'elenco della ricerca «Milan, Italy» (10.413 studi) in `raw/milan_query_nct.txt`. Riprende da dove si è fermato.
2. `studi-clinici/scripts/03_dati.py` (usa `norma.py`): scrive in `docs/ospedali/data/` `studi_clinici.json` e le tabelle `studi_clinici_anni_citta.csv`, `_strutture_milano.csv`, `_gruppi.csv`, `_chi_paga.csv`, `_milano.csv`. Il numero 02 è lasciato libero: era il confronto europeo, scartato (vedi sotto).
3. Capitolo: `bozze-grafici/fonti-dicembre/capitoli/scripts/fai_ospedali.py` (testi in `cap_ospedali.html`, grafici in `cap_ospedali.js`), poi `titoli_ospedali.py`, `misura_ospedali.py`, di nuovo `fai_ospedali.py`. Controlli: `controlla_ospedali.py`, `prova_ospedali.py`, `foto_ospedali.py` (server sulla porta 8828; foto in `bozze-grafici/fonti-dicembre/capitoli/ospedali/screenshot/`).

## Scelte
- **Milano = il comune di Milano.** Si guarda il campo «città» di ogni centro, normalizzato (`norma.py`): «Milan», «Milano», «Milano (MI)», «Via Olgettina, 48/60, Milano» sono Milano; «Rozzano (Milano)», «San Donato Milanese», «Monza MI» e gli altri comuni vicini no. Risultato: 10.115 studi, contro i 10.413 della ricerca testuale «Milan, Italy» (302 studi con centri solo fuori comune, quasi tutti Rozzano e San Donato; 4 studi nostri non sono nella ricerca).
- **Roma.** La ricerca «Rome, Italy» (4.255 nel RAPPORTO) è troppo bassa: nell'archivio la città è scritta sia «Rome» sia «Roma». Unendo le grafie Roma ha 8.917 studi (Milano 10.115). Stesso trattamento per Napoli (Naples), Torino (Turin), Firenze (Florence), Genova (Genoa), Padova, Venezia.
- **Confronto europeo scartato.** Il filtro geografico dell'API (`filter.geo=distance(...)`) usa coordinate sbagliate per molti centri (i centri «Roma» a 362 km da Roma, i «Milan» a 404 km da Milano); la ricerca per nome dà numeri incoerenti (Roma 9.207, Rome 4.493; Torino 3.104, Turin 899; Monaco 6.064/5.630). Prove dell'8-10/12/2026 fatte con conteggi sull'API; non c'è un modo affidabile di unire i nomi delle città europee senza scaricare l'Europa intera.
- **Uno studio conta una volta per città** (e una volta per struttura), anche con più centri. Anno = anno di inizio; grafici 2000-2025.
- **Strutture** (`norma.py`, `STRUTTURE`): 28 gruppi di nomi riconosciuti con schemi sul nome senza accenti (per il San Raffaele: «raffaele», «rafaelle», «olgettina», «vita-salute»; per lo IEO: «istituto europeo», «instituto europeo», «oncologico europeo», «IEO»...). I nomi generici («Investigational site», numeri, solo «Milano») sono «anonimi»: 2.475 studi (24%) hanno solo quelli. Altri 557 hanno solo strutture non unite (nomi di medici, piccoli centri). Pubblica/privata è una scelta nostra (come nel resto della pagina): pubbliche Policlinico, Istituto dei Tumori, Niguarda, Sacco, Besta, San Paolo-San Carlo, Fatebenefratelli, Buzzi, Pini-CTO, università statali; private San Raffaele, IEO, Monzino, Auxologico, Galeazzi-Sant'Ambrogio, Humanitas, Don Gnocchi, Maugeri, NeMO, MultiMedica ecc. Humanitas (Rozzano) e il Policlinico San Donato sono fuori dal comune: tolti dal grafico, spiegati nel testo.
- **Malattie**: i gruppi sono gli «ancestors» dei termini MeSH assegnati dall'archivio (`ConditionAncestorTerm`); i rami «browse» dell'API non vengono restituiti. 22.300 studi italiani su 26.639 hanno almeno un termine; 1.489 studi con Milano no. Le malattie rare non sono un gruppo.
- **Chi paga**: classe del «lead sponsor» (`INDUSTRY` = azienda; tutto il resto = ospedali, università e altri enti). Non distingue pubblico e privato.

## Numeri chiave (10/12/2026)
- 26.639 studi con un centro in Italia; 10.115 a Milano (38%), 8.917 a Roma, 4.242 a Napoli, 3.990 a Bologna.
- Studi iniziati nel 2024: 712 a Milano su 1.965 italiani (36%); il RAPPORTO diceva 723 (37%) con la ricerca testuale.
- Dal 2005 Milano è in 38 studi italiani su 100, Roma in 34, nessun'altra città sopra 20.
- Tumori: Milano in 51 studi su 100; fase 3: 58; disturbi mentali: 31; media 38.
- Aziende come promotori: 55% degli studi con Milano nel 2020-2025, 20% di quelli senza (50% nel 2000-2004).

## File pubblicati (tutti sotto 2 MB)
`docs/ospedali/data/studi_clinici.json` (9 KB), `studi_clinici_milano.csv` (836 KB, un studio per riga), le altre quattro tabelle (pochi KB). `raw/` non si pubblica (circa 30 MB).
