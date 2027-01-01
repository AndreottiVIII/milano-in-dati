# Milano 1881, via per via: note di metodo

Pagina `/milano-1881/`, tema Cultura e memoria. Fonte: Gaetano Savallo, *Nuova guida della città di Milano e sobborghi pel 1881*, copia della University of Illinois Urbana-Champaign su [Internet Archive](https://archive.org/details/nuovaguidadellac00sava).

## Che cosa contiene
13.498 voci in 443 vie: via, numero di allora, mestiere stampato, nome. Una voce è una riga della guida, non una persona.

## Come si rifà
1. `python -X utf8 milano-1881/scripts/prepara.py` legge `milano-1881/pulito/` (resta sul PC) e scrive `docs/milano-1881/data/`. Usa `vie.py` (che cosa è oggi ogni via), `mappa.py` (linee semplificate) e `donne.py` (regola della stima).
2. `python -X utf8 milano-1881/scripts/controlla.py`, con il server su `docs/` alla porta 8796: prova la pagina a 375 e 1280 px e riconta i numeri dalle voci.

`mestieri.py` ha le regole che portano i titoli stampati ai 210 mestieri e ai 14 gruppi.

## Lettura della guida
- Lettura fatta da programmi: due letture separate delle stesse immagini, 13.540 voci. Le 111 righe diverse, anche solo per uno spazio, sono state decise sull'immagine ingrandita. Terzo confronto con il testo automatico di Internet Archive.
- Tolte 42 voci stampate due volte (stessa via, nome, numero e mestiere).
- Campione di 500 voci ricontrollate: 0 errori, quindi l'errore vero sta tra 0 e 0,7% (al 95%). Anche il controllo è fatto da programmi: un errore visto da tutti allo stesso modo può sfuggire.
- Non sicuri: il numero di D'Italia Giacomo in via Montebello (33 o 83). In via Oche una voce è stampata senza mestiere: i mestieri sono 210 senza contarla.

## Mestieri
- 3.509 titoli stampati ridotti a 210 mestieri. I titoli doppi vanno al primo nome; 38 titoli sono dubbi.
- «Pittore» può essere un artista o un decoratore. Ingegneri e architetti stanno insieme, perché il titolo cambia da una pagina all'altra.

## Le vie di oggi
- Ogni via è cercata tra quelle di oggi per nome e per posizione: oltre 500 metri dal centro del suo gruppo nella guida si guarda la piantina.
- «Sparita» solo se una fonte lo scrive; senza fonte è «non certa». Dei 55 cambi di nome, 41 hanno una fonte sola, e spesso il nome nuovo vale per un tratto.
- Omonime (stesso nome, altra strada): Gozzadini, Luigi Sacco, Giuseppe Mazzini, San Giovanni in Conca, Morivione, Rossellini.
- Linee di oggi: molte vie nel 1881 erano più corte. 368 vie con la linea, 67 con un punto, 8 fuori dalla mappa.

## Scelte della pagina
- Vie dei mestieri: almeno 9 voci dello stesso mestiere, un quarto della via e 10 volte la quota in città. Fuori piazza Mercanti (47 voci su 60 sono recapiti d'affari nel Salone).
- Donne: nome femminile dopo il cognome, «vedova» o «Sorelle». Stima, non verificata voce per voce.
- Botteghe storiche: 32 nate entro il 1881 confrontate con la guida; 6 hanno stesso nome e stesso ramo, o stesso indirizzo.

## Fonti e licenze
Strade © OpenStreetMap contributors (ODbL). Civici ds634, mappe storiche ds2914 e botteghe storiche: Comune di Milano, CC BY. Botteghe storiche: Regione Lombardia, CC0. Cambi di nome: Comune di Milano, guida di Milano del 1906 (Internet Archive), Lombardia Beni Culturali, Wikipedia, MilanoFree e blog di storia milanese, citati via per via in `vie.csv`. Spiegazioni dei mestieri: vocabolario Treccani.
