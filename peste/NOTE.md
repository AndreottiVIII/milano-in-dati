# La peste del 1630, giorno per giorno

Pagina: `docs/peste/` (bozza in `bozze-grafici/peste-v2/index.html`, anteprima con `python -I -X utf8 bozze-grafici/anteprima.py peste`).
Programma: `peste/scripts/prepara_peste.py` (rilanciabile, riscrive tutto; si ferma se i totali non tornano).

## Fonte
- Registri dei morti (Mortuorum Libri) di Milano, 1630, Archivio di Stato di Milano, digitalizzati da Galli e altri (Università di Milano).
- Articolo: Galli M., Nodari R., Perini M., Luconi E., Fois L., Vaglienti F., Bandi C., Biganzoli E., Comandatore F. (2023), «A spatiotemporal reconstruction of the 1630 plague epidemic in Milan», iScience 26, 106704, https://doi.org/10.1016/j.isci.2023.106704 (CC BY 4.0).
- Dati: https://github.com/RiccardoND/Milan-plague-epidemic-paper-1630 (Apache-2.0), scaricati il 30/11/2026 in `raw/` (copia di `_esplorazione/dati_nuovi/registri_morti/`). `raw/articolo.txt` è il testo dell'articolo estratto dal PDF open access (air.unimi.it), solo per consultazione.
- Tre file: TableS1.csv (data, causa, parrocchia, morti: 4.362 righe), TableS2.csv (coordinate di 102 parrocchie), TableS3.tab (distanze dal centro: non usato).
- Quartieri di oggi: `docs/alberi/data/nil.geojson` (Comune di Milano, CC BY). Area C: `docs/area-c/data/confine.json` (Comune di Milano, CC BY). Morti di oggi: `docs/morti/data/annuale.csv` (ISTAT, CC BY 4.0).

## Metodo
1. Lettura di TableS1: totali 8.152 morti, 5.261 di peste, 2.891 di altre cause (uguali all'articolo); nessuna riga doppia.
2. Coordinate: nel file «Latitude» contiene la longitudine e «Longitude» la latitudine. Scambiate. 15 parrocchie con peste non hanno coordinate (come nell'articolo: 79 su 94 posizionate).
3. 365 giorni dal 1/1 al 31/12. Il registro manca dal 4 al 30 agosto (articolo); il 31 agosto non ha righe: trattato come mancante anche lui (28 giorni, 4-31 agosto). Altri 15 giorni fuori da agosto non hanno righe: «nessun morto scritto» (probabili pagine perse, ipotesi nostra).
4. Settimane: 53 blocchi di 7 giorni dal 1 gennaio. Per parrocchia: primo giorno con morti di peste, settimana con più morti.
5. «Parrocchia NA» (333 morti di peste, 93 di altre cause): sono nei totali, non nelle mappe.
6. Quartiere di oggi: punto nel poligono (ray casting) dei NIL.
7. Riquadro della mappa: lon 9,1625-9,2095, lat 45,45-45,483 (contiene tutta Area C). 75 parrocchie dentro, 4 con posizione ma fuori (S. Pietro in Sala 93 morti, Calvairate 18, Ronchetto 11, Barona 9).
8. Oggi: media morti/giorno a Milano negli anni interi 2014-2019 e 2022-2025 (39,0).

## Numeri verificati
- 20 giugno 1630: 176 morti (172 peste + 4 altre), 41 parrocchie colpite.
- 5.261 peste su 8.152 (64,5%).
- Giugno + luglio: 4.204 morti di peste (79,9% del totale di peste).
- Prima dell'11 giugno: 876 morti di peste (16,7%); entro l'11 giugno compreso, 63 parrocchie su 94 con un morto di peste (come nell'articolo; con «prima» stretto sarebbero 62).
- S. Stefano in Brolo: 592 (la più colpita), poi S. Babila 407.
- Settimana peggiore: 16-22 luglio, 625 morti di peste.

## Limiti
- Solo morti a casa o per strada: mancano Lazzaretto, ospedali, conventi.
- Causa «peste» = giudizio del medico di allora. A giugno le altre cause calano (448 a maggio, 151 a giugno): non spiegato.
- Parrocchie = punti della chiesa; confini di allora ignoti.
- Popolazione di Milano nel 1630: circa 130.000 (Hays 2005; Kohn 2007, riportati da Wikipedia «Italian plague of 1629-1631»), stime diverse: nella pagina non si usa per calcoli.
- Fatti storici usati (dall'articolo): primi casi registrati in città nell'ottobre 1629, calma d'inverno, ritorno in marzo 1630; processione di San Carlo l'11 giugno 1630, a cui partecipò gran parte della città; i cronisti Ripamonti e Tadino scrissero che dopo la peste si accese di più (correlazione, non causa).
- Area C = cerchia dei Bastioni, «all'incirca le mura spagnole» (formula prudente).

## Per la pubblicazione
- Aggiungere la pagina a `docs/temi.json` (tema suggerito: cultura) e a `docs/menu.js` se serve; far girare `strumenti/dopo_pubblicazione.py` (statico, riserva spazio, seo, condividi).
- La pagina legge anche `../alberi/data/nil.geojson` e `../area-c/data/confine.json`.
- html-validate non è stato lanciato (qui non c'è Node).
