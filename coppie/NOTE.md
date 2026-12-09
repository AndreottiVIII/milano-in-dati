# Le coppie di Milano: note (9/12/2026)

Pagina nuova `coppie`, bozza in `bozze-grafici/coppie-v2/`, anteprima in `docs/anteprima/coppie/` (noindex). Non pubblicata, nessun commit.

## Fonti (ISTAT, censimento permanente della popolazione 2021, CC BY 4.0, API SDMX)
| Tabella ISTAT | Cosa | Dove |
|---|---|---|
| DF_DCSS_FAMILY_NUCLEI_2_GC | coppie per tipo (stesso sesso / sesso diverso), stato coniugale, presenza di figli; 7 grandi comuni, provincia di Milano (ITC45), Italia | `_idee/istat_esplorazione/altri/raw/DF_DCSS_FAMILY_NUCLEI_2_GC__9terr.csv` (scaricata il 9/12 dall'agente della ricerca) |
| DF_DCSS_FAMILY_NUCLEI_3_GC | coppie per classe di eta' del partner 1 e del partner 2 e presenza di figli, stesse 9 aree | `coppie/raw/` (scaricata il 9/12) |
| DF_DCSS_FAMILY_NUCLEI_1_GC | nuclei per tipo e numero di figli (coppie con figli solo minorenni / solo maggiorenni / misti) | `coppie/raw/` (scaricata il 9/12) |
| DF_DCSS_HCUE_COM_5_COM | nuclei familiari per tipo, TUTTI i comuni d'Italia (4,4 MB), filtrati sui 188 comuni della mappa | `coppie/raw/` (scaricata il 9/12) |

Altri anni: le tabelle sulle coppie esistono solo per il 2021 (nessun'altra annata nello scarico ne' nel catalogo). Per Milano da sola, nello scarico `istat_scarico_2026-12` ci sono solo le tabelle HCUE_COM (stesse del comune, 4 territori): niente di piu' della tabella 5 gia' usata. Le tabelle COPPIE1 e COPPIECOND (lavoro delle coppie, indagine Multiscopo) sono solo Italia/Lombardia, non Milano: scartate.

## Metodo (programmi in `coppie/scripts/`)
- `c01_scarica.py`: scarica le tabelle mancanti, UNA richiesta ogni 91 secondi, User-Agent "milanoindati-ricerca/1.0", salva in `coppie/raw/` e scrive `_registro.csv`. Con 188 codici comune nell'indirizzo ISTAT risponde 400: si chiedono tutti i comuni con il carattere jolly e si filtra in locale.
- `c02_dati.py`: costruisce i JSON della pagina in `bozze-grafici/coppie-v2/data/` (`citta.json`, `eta.json`, `figli.json`, `comuni.json`). Controlli nel programma: sposate + non sposate = coppie; con figli + senza = coppie; minorenni + maggiorenni + misti = coppie con figli; stesso sesso + sesso diverso = coppie; la tabella a doppia entrata per eta' somma al totale (tutte e con figli). Tutti tornano.
- `c03_controlla.py`: controllo a 375 e 1000 px (errori, scorrimento laterale, testo sotto 12 px, etichette sovrapposte, numeri grandi cliccabili) e screenshot in `bozze-grafici/coppie-v2/screenshot/`.
- Comandi: `python -I -X utf8 coppie/scripts/c02_dati.py`, poi `python -I -X utf8 bozze-grafici/anteprima.py coppie`, poi (server su 8801 con `python -I -m http.server 8801 --directory docs`) `python -I -X utf8 coppie/scripts/c03_controlla.py`.

## Definizioni e scelte
- "Non sposate" = voce ISTAT UNMAR_NSSCIV (non sposati e senza unione civile); "sposate" = MAR_SSCIV (sposati o in unione civile).
- "Figli in casa" = PRESENCE_CHILDREN=1: figli di qualsiasi eta' che vivono con la coppia. Solo minorenni / solo maggiorenni / misti da NUCLEI_1.
- Eta' dei partner: nella tabella a doppia entrata la matrice non e' simmetrica (probabilmente "partner 1" e' il piu' giovane o una scelta del registro); non si usa l'ordine. Si usa solo: fascia piu' alta tra i due ("partner piu' grande") e, nel grafico "scegli la tua eta'", ogni coppia conta due volte (una per partner).
- Linee per eta': fasce 25-34 ... 65-74 e "75 e piu'" (75-84 + 85+ unite); "meno di 25" escluso (101 coppie a Milano).
- Mappa: 188 comuni (citta' metropolitana + Monza e Brianza, gli stessi di `docs/hinterland/data/comuni.geojson`); cinque classi di numerosita' simile (quintili arrotondati a mezzo punto, Milano esclusa dal calcolo) in un solo blu. Milano in rosso.
- Colori: rosso solo Milano; Italia nero; altre citta' grigio; categorie dei figli in colori metro (blu, viola, verde) + grigio per "senza figli"; niente semaforo.

## Numeri verificati (ricalcolati dalle tabelle)
Milano: 234.182 coppie; 25.913 non sposate (11,07%; Italia 8,67%); 56,6% con figli (Italia 59,7%); 711 dello stesso sesso = 30,4 ogni 10.000 (Italia 7,8; Roma 9,7); Milano ha l'1,86% delle coppie italiane, il 2,37% delle non sposate, il 7,26% di quelle dello stesso sesso; 30,9% con solo figli minorenni (Italia 27,2%); partner piu' grande 25-34 anni: 46% con figli (Italia 58%, Napoli 75%); 130 comuni su 187 hanno piu' coppie non sposate di Milano.

## Da sapere
- Truccazzano: 15 coppie non sposate su 1.112 (1,35%), valore anomalo rispetto ai vicini; lasciato, segnalato nei limiti.
- Il comune di San Colombano al Lambro e' una vera isola della provincia a sud-est (etichettata sulla mappa).
- La pagina non ha ancora i blocchi per la ricerca e per chi non ha JavaScript (statico, riserva spazio, seo): si aggiungono con gli strumenti del sito alla pubblicazione, insieme alla voce in `docs/temi.json`.
