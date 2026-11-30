# Vigili del fuoco: "Un anno di pompieri" (filone "vigili-fuoco")

Pagina: `docs/vigili-fuoco/` (bozza in `bozze-grafici/vigili-fuoco-v2/index.html`, anteprima `docs/anteprima/vigili-fuoco/`). Tema previsto: "servizi" (o "sicurezza"). Creato il 30/11/2026.

## Domanda
Che cosa fanno i Vigili del fuoco nella provincia di Milano: interventi per tipo e per mese, 2019-2024, e il confronto con le altre grandi province per abitante.

## Fonte
Corpo nazionale dei Vigili del fuoco, portale open data https://opendata.vigilfuoco.it/ (CKAN). **Licenza CC BY 4.0** (letta sulla pagina di ogni scheda: "Attribuzione 4.0 Internazionale"). robots.txt: `Crawl-Delay: 10`, `/api/` vietata; il programma legge solo le pagine delle schede e scarica i file, una richiesta ogni 10,5 secondi, con User-Agent `milano-in-dati/1.0`. Le condizioni d'uso dichiarano i dati "liberamente accessibili, utilizzabili e distribuibili". Schede aggiornate dal Corpo l'8/11/2026; scaricate il 30/11/2026 (`raw/`, 103 zip, 22 MB, non va su GitHub).
- Dettaglio: comando provinciale (Milano = **tutta la provincia**, non solo la città), mese, tipo. Niente comune, niente giorno, niente coordinate: quindi niente mappa dei quartieri.
- 13 schede usate (una per tipo, un file zip per anno 2019-2026): incendi ed esplosioni; porte e finestre; ascensori bloccati; alberi pericolanti; salvataggio animali; acqua; fuga di gas; incidenti stradali; falso allarme; bonifica da insetti; statica; soccorsi e salvataggi (voce "Soccorso a persone"); e la scheda generale "Interventi di soccorso tecnico urgente distribuiti per categorie di macrofamiglia" (totale).
- Residenti: ISTAT, popolazione residente per età e sesso al 1° gennaio, per provincia (https://demo.istat.it/app/?i=POS), file POSAS 2019-2026, CC BY 4.0. Il servizio SDMX di ISTAT (esploradati) non rispondeva (timeout), si è usato demo.istat.it.
- Pioggia mensile di Milano: somma dei giorni di `docs/pioggia/data/anni/AAAA.json` (letti dal programma, non copiati).

## Metodo (`scripts/01_pulisci.py`)
Lancio: `python -I -X utf8 vigili-fuoco/scripts/00_scarica.py` (scarica, riprende), `02_scarica_popolazione.py`, poi `01_pulisci.py` (rifà tutto da raw/). Scrive `pulito/` e, in `docs/vigili-fuoco/data/`: `riepilogo.json` (tutti i numeri della pagina), `interventi_milano_mensili.csv` (con colonna `dati_completi`), `interventi_per_anno_2019_2024.csv` (con variazione 2024 su 2019 e primi 5 mesi 2025 su 2024), `province_per_abitante_2024.csv`. Il più grande è 41 KB.
1. Tiene `COMANDO PROVINCIALE = MILANO`. Serie mensili per tipo; per le province, somma 2024 per comando.
2. **Anno di riferimento: 2024.** Mese tipico = mediana dei tre anni 2022-2024 per ogni mese (la media era trascinata da un solo mese eccezionale: alberi pericolanti, luglio 2023 = 1.126 interventi); indice = mese tipico / media dei dodici mesi x 100.
3. Per abitante: interventi 2024 / media dei residenti al 1/1/2024 e 1/1/2025 x 10.000. Dieci province: Roma, Milano, Napoli, Torino, Palermo, Bari, Catania, Bologna, Firenze, Genova; Italia = somma di tutti i comandi / tutti i residenti.
4. Pioggia: mm del mese e giorni sopra 30 mm, accostati agli interventi per alberi e per acqua (solo come accostamento).

## IL PROBLEMA DEI DATI 2025-2026 (verificato)
- **Dal 2025 le schede perdono interventi, in tutta Italia e in tutti i tipi.** Ascensori bloccati, Italia: agosto 2024 = 3.037, agosto 2025 = 575 (e 2026 simile). Porte da aprire, Italia: 16.604 contro 537. Totale macrofamiglie, Italia: 117.713 (ago 2024) contro 17.723 (ago 2025). Milano: stessa forma (ascensori 225 contro 19). Il calo è uguale in tutta Italia: non è un calo del lavoro, è un buco nei dati; il Corpo non lo spiega. Il portale è stato creato il 10/6/2025 (campo "Creato" delle schede): ipotesi, non verificata, che i file dal 2025 vengano da un sistema di registrazione nuovo, incompleto nei primi mesi.
- Il primo mese sotto il 60% del mese dell'anno prima (Italia) cambia con la scheda: porte/alberi/animali/statica/acqua/insetti da giugno 2025, falsi allarmi da luglio, incendi/ascensori/stradali/gas/soccorsi da agosto. Per semplicità la pagina considera regolari solo i mesi gennaio-maggio 2025 (`meta.ultimo_mese_ok_2025`).
- Gennaio-maggio 2025 contro gennaio-maggio 2024 (Milano): totale 15.337 contro 14.630 (+4,8%): nei mesi regolari non c'è un calo.
- **Per questo "un anno" è il 2024** (ultimo con dodici mesi regolari). Il 2025 compare solo come primi cinque mesi (nota sotto il grafico anno per anno) e come quadretti a righe grigie nella tabella mesi x anni.

### I due problemi segnalati dall'esplorazione, risolti
1. **Ascensori bloccati che crollano da settembre 2025** = parte del buco di cui sopra (la scheda dedicata cala già da giugno 2025: 94 a giugno, 19 ad agosto 2025). Non si usa il 2025: 2024 = 2.523 (uno ogni 3,5 ore).
2. **Due file sugli animali con totali diversi.** Erano il file del 2024 (651 interventi a Milano) e quello del 2025 (322): il 2025 è incompleto. In più, il numero 1.430 ascensori e 453 "salvataggio animali" del 2025 viene dalla scheda dei soccorsi (voce di dettaglio), mentre la scheda dedicata dà 1.180 e 322: sono due copie incomplete aggiornate in momenti diversi (la scheda dei soccorsi arriva a luglio, quella dedicata a maggio). **Fino al 2024 la voce della scheda dei soccorsi e la scheda dedicata coincidono esattamente** (controllato per ascensori, animali, insetti, soccorso a persone, 2019-2024, `schede_coincidono_2019_2024` nel riepilogo). Si usa sempre la scheda dedicata al tipo.
- I numeri dell'esplorazione per il 2025 (1.430 ascensori, 2.108 porte, 584 alberi, 322 animali, 5.077 incendi) NON vanno usati: sono parziali. Equivalenti 2024: 2.523, 4.584, 1.027, 651, 6.982.

## Risultati verificati (2024, provincia di Milano)
- Totale 40.095 (110 al giorno, uno ogni 13 minuti; 47.055 nel 2019, -15%). Soccorso a persone 7.548; incendi 6.982; porte e finestre 4.584; acqua 3.555; ascensori 2.523; gas 2.071; crolli e dissesti 1.902; insetti 1.756; stradali 1.425; alberi 1.027; animali 651; falsi allarmi 274. I dodici tipi sommano l'85,5% del totale (88-90% negli altri anni): nessun doppio conteggio evidente.
- Stagioni (mediana 2022-2024): sei tipi con picco giugno-agosto (porte, ascensori, acqua, insetti, alberi, animali); gli incendi a Milano non hanno stagione (da 84 a 116, mese medio = 100), in Italia luglio = 175; fughe di gas e incidenti stradali a dicembre.
- Anno per anno 2019-2024: cresce solo ascensori (+6%); falsi allarmi -37%, incendi -32%, animali -32%.
- Per 10.000 abitanti (2024): Milano 124 interventi, la più bassa tra le dieci (Roma 139, Napoli 131, Torino 162, Genova 227, Italia 163); Milano è terza per soccorso a persone (23,3; Genova 37,3, Torino 26,9) e ultima per incendi (21,5; Italia 38,0). Ascensori: Milano 7,8, Roma 8,1, Napoli 2,6, Genova 10,7.
- Pioggia: i mesi con più alberi pericolanti non sono i più piovosi (luglio 2023: 1.126 interventi, 126 mm, nessun giorno sopra 30 mm: grandine e vento, non misurati). Acqua: mediana 327 nei mesi con un giorno sopra 30 mm, 282 negli altri.

## Limiti da tenere
- Provincia, non città (3,2 milioni di residenti contro 1,4). Solo il mese. Un intervento è un'uscita.
- Il tipo è quello scelto dal comando all'apertura; ogni comando ha le sue abitudini (confronto tra province da leggere con prudenza). La scheda per tipo "alberi pericolanti" ecc. non contiene i dettagli per luogo.
- Pioggia (sensori in città) e interventi (provincia): accostamento, mai causa.

## Per la pubblicazione (da fare del coordinatore)
Tema "servizi" (o "sicurezza"); numero di punta in home: **40.095 interventi in un anno, 110 al giorno** (oppure 2.523 ascensori bloccati, per i post); descrizione breve: "Che cosa fanno i Vigili del fuoco in provincia di Milano: incendi, ascensori bloccati, porte da aprire, alberi pericolanti. 2019-2024." Aggiungere a `menu.js`, elenco, `temi.json`, `conta_sito` (anni 2019-2024), una riga nel JOURNAL.
