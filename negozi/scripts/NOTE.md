# I negozi di Milano: note (10 novembre 2026)

Programma: `python -I -X utf8 negozi/scripts/build.py <percorso di milano-in-dati>`. Legge `negozi/raw/` (copie dei dati scaricati in `_esplorazione/aree/negozi/`) e scrive `docs/negozi/data/`. Bozza: `bozze-grafici/negozi-v2/index.html`.

## Fonti (tutte Comune di Milano, dati.comune.milano.it, CC BY)
- ds512 commercio al dettaglio 2003-2025 (numero e superficie per tipo).
- ds49 esercizi di vicinato in sede fissa (28.131 righe, con quartiere, settore, via).
- ds202 aperture e cessazioni di attività, solo 2018.
- ds2471 mercati comunali coperti (26), ds291 mercati settimanali scoperti (85 attivi).
- Confini dei quartieri: copia di `docs/ospedali/data/nil_quartieri.geojson`, alleggerita (id, nome, abitanti dall'anagrafe al 31/12/2025, CC BY).
- User-Agent usato per ogni scarico: "milano-in-dati/1.0", nessun login.

## Passi
1. Serie 2003-2025: strutture per tipo. La superficie di vendita dei negozi di vicinato 2003-2011 è la stessa cifra copiata (1.261.052): messa vuota.
2. Settori: testo del settore in minuscolo, raggruppato in non alimentare, alimentare, misto, tabacchi, farmacie, carburanti, non indicato.
3. Quartieri: conteggio per ID_NIL (245 negozi senza quartiere), negozi ogni 1.000 abitanti.
4. 2018: avvii e cessazioni per tipo (EV vendita: "Iniziale vendita" 1.521 e "Cessazione vendita" 838). Esclusi affido di reparto/poltrona, cessazioni per affitto o trasformazione dei bar, occupazioni di suolo delle edicole.
5. Mercati: scoperti con status "attivo"; giorno = colonne LUNEDI..DOMENICA.

## Limiti
Vedi la sezione «Limiti dei dati» della pagina: superficie 2003-2011 sbagliata, medie strutture 2022-2023 vuote, aperture solo 2018, fotografia senza data di apertura, settore a testo libero, vicinato fino a 250 mq.

## Licenze da segnalare
Nessun problema sui dati usati (tutti CC BY). Non usati: flussi turistici di Regione Lombardia (licenza non dichiarata).

## Mercati: banchi, quartieri senza mercato, agricoltori (1 dicembre 2026, anteprima)
Programma: `python -I -X utf8 negozi/scripts/mercati.py <percorso di milano-in-dati>`. Legge `negozi/raw/` (ds291 scoperti, ds2471 coperti, ds2629 agricoltori: file di maggio 2024, CC BY 4.0) e `citta-15-minuti/out/civici_tempi.csv` (tempi a piedi). Scrive FILE NUOVI in `docs/negozi/data/`: `mercati_banchi.csv`, `mercati_quartieri.csv`, `mercati_agricoltori.csv`, `mercati_nuovi.json` (i file di prima non sono toccati). Bozza: `bozze-grafici/negozi-v2/index.html`.
- **Banchi**: POSTEGGI_A = alimentari, POSTEGGI_B = non alimentari. Confermato dalle determinazioni del Comune (Gratosoglio Sud 37+39+3 battitori, Canaletto 99 alimentari e 7 battitori) e dal totale di inizio 2024 (DD 222/2024: 8.600 posteggi in 94 mercati, 3.558 alimentari e 5.042 non alimentari; qui 3.636 e 5.010, 94 giornate di mercato). Un numero per mercato (giorno standard); in 6 mercati la nota dà il numero di un altro giorno.
- **Errore trovato nella pagina già online**: il suggerimento della mappa dei mercati diceva «posteggi» ma mostrava solo i banchi alimentari (il vecchio mercati.csv mette POSTEGGI_A nella colonna box). Nella bozza il suggerimento usa i banchi totali; mercati.csv non è stato modificato.
- **Abitanti**: 31/12/2025 dal `nil.geojson` della pagina (1.399.079). Il rapporto di ricerca aveva 244.830 abitanti senza mercato perché usava `docs/alberi/data/nil.geojson` (1.407.044, anno precedente): con i residenti della pagina sono 243.354 (17,4%).
- **Senza mercato** = nessun mercato scoperto, coperto aperto o degli agricoltori nel quartiere (punto in poligono, uguale al quartiere scritto nei file): 36 su 88. Con il solo mercato scoperto: 38 quartieri, 278.962 abitanti.
- **A piedi**: stesso metodo di citta-15-minuti (rete pedonale OSM, 4,5 km/h, indirizzi residenziali in vigore, residenti del quartiere in parti uguali sugli indirizzi); `min_mercati` conta mercati scoperti, coperti aperti e agricoltori. Città: 92,2% dei residenti a 15 minuti (come nella pagina 15 minuti), 68,1% a 10. Nei 36 quartieri senza mercato: 80,7% a 15 minuti, 42,5% a 10; 46.870 residenti a più di 15 minuti. «Mai raggiunto» (oltre 43 minuti) è contato come lontano.
- Limiti: file del 2024, banchi assegnati e non presenti, mercato = punto, 2 coperti «aperti» con lavori in corso e 0 box, Parco Sempione senza residenti.
