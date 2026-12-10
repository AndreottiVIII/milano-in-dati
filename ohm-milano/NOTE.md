# OpenHistoricalMap: Milano «con le date» (10/12/2026)

## Fonte e licenza
- **OpenHistoricalMap** (https://www.openhistoricalmap.org), mappa del mondo nel tempo fatta da volontari. Licenza CC0 (pagina copyright salvata in `raw/ohm_copyright_2026-12-10.html`). Si cita comunque «OpenHistoricalMap e i suoi contributori».
- **Solo per il controllo**: binari del tram di oggi da OpenStreetMap (ODbL), `raw/osm_tram_oggi.json`. Non si pubblica.

## Scarico (una volta sola)
- `scripts/01_scarica.py`: UNA interrogazione all'Overpass ufficiale di OHM sul rettangolo del comune, solo cinema, teatri, binari di tram e metrò, stazioni e linee, con la geometria (939 KB, 1.150 oggetti). È il metodo più leggero: l'estratto planetario pesa vari GB. Se il file c'è, non riscarica.
- `scripts/05_scarica_osm_tram_oggi.py`: una richiesta all'Overpass di OSM (binari del tram di oggi).
- Interrogazione salvata in `raw/query.overpassql`.

## Qualità (verificato)
### Cinema (`scripts/03_qualita_cinema.py`, `04_luoghi.py`, risultati in `qualita_cinema.json` e `sale_confronto.json`)
- OHM ha 207 punti, ma **un punto per ogni nome** della sala (Abruzzi, poi Atlas): sono circa 120 sale. 202 punti su 207 vengono da un solo sito di appassionati (giusepperausa.it).
- Date: 128 aperture su 207 hanno solo l'anno, 41 anche il mese, 38 il giorno; 29 aperture e 12 chiusure sono intervalli («1935..1939»).
- Rispetto alle 199 sale della pagina: 120 sono anche su OHM; OHM aggiunge solo 6 sale nuove. Sulle sale abbinate le aperture coincidono entro 3 anni in 98 casi su 112, le chiusure in 103 su 107.
- Il valore vero di OHM sono le **posizioni**: sulle 68 sale con posizione esatta in entrambe le fonti la distanza tipica è 12 m; OHM corregge 75 posizioni approssimate (7 erano a più di 500 m, il Metropol era fuori Milano) e ne dà 5 che mancavano.
- Da sola OHM conta poco (84 sale nel 1950 contro 110 della stampa; 14 oggi contro 28). **Decisione**: la mappa usa l'elenco della pagina + OHM (posizioni, nomi, 6 sale, 8 anni d'apertura). Regge così.
### Tram (`scripts/06_tram.py`, `07_diagnosi_tram.py`, risultati in `qualita_tram.json`)
- 552 tratti di binario, 529 dentro il comune; 342 citano una fonte (200 il libro di Paolo Zanin «Primi tram a Milano», 2007). 14 senza data d'inizio (2,2 km, esclusi), 91 con date approssimate.
- Problema trovato: 45 tratti (29,6 km di binari) non hanno data di chiusura ma oggi non esistono (nessun binario OSM entro 15 m). Si trattano come «tolti in un anno non noto»: fascia chiara nel grafico, tratteggio sulla mappa.
- Rete di oggi: OHM copre l'86% dei binari OSM; 93% dei binari OHM «in servizio» sono su OSM. Rete misurata allo stesso modo: OHM 119 km, OSM 107 km.

## Metodo dei numeri
- Cinema attivo nell'anno Y se un suo periodo ha apertura ≤ Y ≤ chiusura (stessa regola della pagina). Abbinamento: nome in comune e anni che si toccano (±3), entro 400 m se la posizione della pagina è esatta; punti OHM nello stesso posto (35 m) uniti alla stessa sala. Posizioni fuori dal comune tolte (1: Colombo). Elenco degli abbinamenti da controllare a mano: `cinema_abbinamenti.csv`.
- Tram in servizio nell'anno Y se apertura ≤ Y < chiusura. Binari tagliati sul confine del comune. «Rete» = binari presi ogni 10 m, un punto conta se nessun binario già contato passa entro 12 m (un binario doppio conta una volta).

## File pubblici nuovi (nomi nuovi, nessun file sovrascritto)
- `docs/cinema-spariti/data/ohm_cinema_anni.json` (39 KB) da `scripts/08_cinema.py`
- `docs/metro/data/ohm_tram_anni.json` (18 KB) e `ohm_tram_tratti.json` (20 KB) da `scripts/06_tram.py`

## Capitoli (metodo patch, pagine pubblicate non toccate)
- `bozze-grafici/fonti-dicembre/capitoli/scripts/`: `fai_cinema-spariti.py`, `cap_cinema-spariti.html/.js`, `fai_metro.py`, `cap_metro.html/.js`, `titoli_ohm.py`, `controlla_ohm.py`, `foto_ohm.py` (porta 8827).
- Ordine per rifare tutto: 01, 05, 06, 08 → `fai_cinema-spariti.py`, `fai_metro.py` → (server su 8827) `titoli_ohm.py` → di nuovo i due `fai_` → `controlla_ohm.py`, `foto_ohm.py`.
- Tram nella pagina **metro** e non in viaggio-linea: viaggio-linea confronta i quartieri lungo le linee di oggi; metro ha già la mappa che cresce dal 1964 e i km per anno, così si vede il tram che si accorcia mentre arriva il metrò.

## Versione finale (10/12, dopo l'ok di Davide)
- Cinema spariti: `fai_cinema-spariti.py` parte dalla bozza corretta `bozze-grafici/correzioni-1210/cinema-spariti/index.html` (grafico d'apertura rifatto da un altro agente), toglie la mappa per decenni (HTML, funzioni `opts/attivo/mappa`, ascoltatore dei punti) e mette la mappa con il cursore al suo posto nel capitolo «Dove erano, anno per anno» (id `dove`, invariato). Numeri in alto ed elenco senza JavaScript che puntavano a `#t-mappa` ora puntano a `#t-oa`. Limiti su anni e posizioni aggiornati.
- Metro: `fai_metro.py` rilanciato sulla pagina attuale (con la correzione del campo a 16px).
- Colori confermati da Davide: rosso e verde come nella pagina.
