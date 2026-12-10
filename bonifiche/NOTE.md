# Bonifiche: "La terra da pulire" (bozza del 9/12/2026)

Pagina nuova, titolo di lavoro. Bozza: `bozze-grafici/bonifiche-v2/index.html`, dati in `bozze-grafici/bonifiche-v2/data/`, anteprima `docs/anteprima/bonifiche/` (noindex). Non esiste `docs/bonifiche/`.

## Fonti e licenze (lette il 9/12/2026 nella scheda di ogni elenco, sul portale dei dati aperti di Regione Lombardia, dove pubblicano anche la Città metropolitana e la Regione)
- Città metropolitana di Milano, "CITTA METROPOLITANA MILANO - Bonifiche ambientali", scheda rqwe-fk9d, https://www.dati.lombardia.it/d/rqwe-fk9d. Licenza CC0 1.0 (campo `license` della scheda: Creative Commons 1.0 Universal, Public Domain Dedication; attribuzione "Città Metropolitana di Milano", http://www.cittametropolitana.mi.it). Ultima modifica dei dati 3/1/2025, aggiornamento dichiarato "settimanale". 2.442 pratiche, di cui 1.280 a Milano; solo codice pratica, nome, indirizzo, comune, coordinate. NON c'è lo stato. La scheda c6at-33q9 (solo Milano) ha le stesse 1.280 righe.
- Regione Lombardia, "Elenco dei siti contaminati sul territorio lombardo - Anno 2024" (npku-858g), CC0, dati al 31/12/2023: 1.077 siti (bonifica in corso o conclusa in attesa di certificazione, quest'ultima solo nella colonna note).
- Regione Lombardia, "Elenco dei siti bonificati sul territorio lombardo - 2024" (macq-ggfu), CC0, dati al 31/12/2023: 3.067 siti con certificato.
- Regione Lombardia, elenchi dei siti contaminati (v4w9-qceq) e bonificati (arzy-wy4n) "del comune di Milano": licenza CC BY 4.0, dati al 31/8/2019 (data ultima modifica nella scheda), 189 + 658 siti. Usati solo per il confronto 2019-2023.
- Il sito della Città metropolitana (cittametropolitana.mi.it) non ha una pagina open data raggiungibile dalla home: la licenza resta quella della scheda sul portale regionale, che è dell'editore stesso (campo attribution). Le pagine HTML dei dataset non si leggono senza JavaScript: la licenza è stata letta dalla scheda in formato dati (`/api/views/<id>.json`).
- robots.txt di dati.lombardia.it: Crawl-delay 1. Scaricato con pause di 1,5 secondi, CSV `https://www.dati.lombardia.it/resource/<id>.csv`, nessuna registrazione.

## Cosa NON c'è (cercato)
- Nessuna data di apertura o di chiusura delle pratiche, nessuna serie storica: solo due fotografie di Milano (2019 e 2023). La seconda ha 438 siti in più; non si sa perché.
- Nessun inquinante.
- I due elenchi non si incrociano riga per riga: codice pratica della Città metropolitana (ISTAT del comune + progressivo, es. 151469795) diverso dal codice AGISCO della Regione (MI146.0113); i nomi cambiano. Prova fatta: 55 coincidenze di numero su 1.280, nessuna sensata.
- Torna comunque: Regione 1.285 siti a Milano (31/12/2023) contro 1.280 pratiche della Città metropolitana (3/1/2025); provincia di Milano 2.321 contro 2.442.

## Metodo
Programmi in `bonifiche/scripts/`:
1. `01_scarica.py`: scarica i 6 CSV e le schede in `bonifiche/raw/` (riprende da dove si era fermato).
2. `02_prepara.py`: aggrega. Punti della Città metropolitana (Milano) dentro i 88 NIL (confini `docs/caldo/data/nil.geojson`); punti a meno di 200 m da un confine vanno al quartiere più vicino; 1 pratica su 1.280 resta fuori. Distributori: nome della pratica con "P.V.", "punto vendita", "area di servizio", "distributore" o una compagnia petrolifera (controllo a campione sui nomi): 200 a Milano; il tipo "impianti di stoccaggio o adduzione carburanti" dell'elenco regionale ne conta 102 (il tipo è in bianco per molti siti). Stato e tipo dalla Regione (16 tipi ridotti a 7). Comuni: nome dell'elenco regionale abbinato ai confini ISTAT del sito (Vermezzo = Vermezzo con Zelo); abitanti = stima 2026 di `docs/hinterland/data/comuni.csv`.
3. `03_controlla.py`: prove a 375 e 1000 px e schermate (`bozze-grafici/bonifiche-v2/screenshot/`).

Per rifare i dati: `python -I -X utf8 bonifiche/scripts/01_scarica.py` e poi `02_prepara.py` (dalla radice del progetto); poi `python -I -X utf8 bozze-grafici/anteprima.py bonifiche`.

Riservatezza: nei file pubblici nessun nome di sito, nessun indirizzo, nessun punto singolo, solo conteggi per quartiere e per comune. I file in `raw/` NON vanno pubblicati.

## Per la pubblicazione
- Copiare la bozza in `docs/bonifiche/index.html` e i dati in `docs/bonifiche/data/` (tutti sotto 100 KB).
- Aggiungere la pagina al menu, allo schedario dei temi e al link da `docs/suolo/`.
