# Milano in dati: stato del progetto (aggiornato al 4 dicembre 2026, sera)

## Azioni per Davide
- Nessuna azione manuale. Decisioni in attesa: anteprima della pagina "Chi c'è in aula a Palazzo Marino" quando sarà pronta.

## Fatto dal 2 al 4 dicembre (tutto online, controlli verdi)
- Scarico ISTAT finito il 4/12 12:37: 3.013 tabelle, 10,5 GB in istat_scarico_2026-12/raw (CATALOGO.md, registro). Codici dedotti verificati sui metadati ISTAT (analisi/VERIFICA_METADATI.md).
- Pagine nuove: 5 per mille (cinque-per-mille), Come stanno i milanesi (come-stanno), Spesa sociale (spesa-sociale), Interruzioni di gravidanza (ivg), Taxi e NCC (taxi), Fuori sede (fuori-sede), L'eta di ogni palazzo (eta-palazzi).
- Capitoli nuovi in: lavoro, comunita (anche correzione partenze dal 2010), economia (addetti, consulenza, mestieri), senza-dimora, turisti (5 stelle, chi sceglie Milano), scuole (disabilita, licei privati), case-energia (fotovoltaico, teleriscaldamento, gas, citta), incroci, nascite (non sposati, 2026), occupazione (paga oraria, disoccupazione, impiegati e operai), reati (autori noti, aggiornata al 2025, rapine/borseggi/scippi), prezzi-case (indice ISTAT), costruzioni, matrimoni (sposi stranieri, comunione), ospedali (TSO), suolo (campi), metro (citta), speranza-vita (90 anni), eta (citta), bilancio-comune (entrate), cause-morte (trentenni + Aids, due viste), hinterland (grandi citta), auto (comuni lombardi).
- Regola nuova: nei file ISTAT la "provincia di Milano" fino al 2009 comprende Monza e Brianza (corretti comunita, incroci, nascite).

## In corso
- Scarico delibere del Consiglio (delibere.comune.milano.it, dal 15/11/2021, escono dopo 5 anni) -> poi pagina "Chi c'e in aula a Palazzo Marino" (voti nominali dai PDF + presenze open data). Fattibilita in _idee/consiglio_presenze_fattibilita.md.
- Pubblicati anche prezzi-case "ore di lavoro per la casa" e arrivi-partenze "case care, paghe alte" (4/12 sera).

# Milano in dati: stato del progetto (16 novembre 2026)

Sito: https://milanoindati.it/ (dal 15/11/2026; i vecchi indirizzi github.io e davidecaniatti.com/milano-in-dati rimandano qui). Ctrl+F5 se una pagina sembra vecchia.

Il lavoro lo fa Claude; Davide guarda e decide. Qui ci sono solo le decisioni aperte, non i compiti.

## Decisioni aperte per Davide

- Nessuna decisione aperta. Da fare a mano (solo Davide): sull'altro PC di casa svuotare la memoria DNS (`ipconfig /flushdns` e chrome://net-internals/#dns, "Clear host cache"): ricorda ancora "dominio inesistente".

## Fatto il 15/11 sera

- Dominio milanoindati.it (GoDaddy, rinnovo automatico 16/11/2027 con PayPal), https obbligatorio, Search Console (proprietà di dominio, TXT su GoDaddy da NON cancellare, sitemap inviata).
- Google Analytics G-T3DC886QPS (proprietà "Milano in dati" nell'account di Davide), parte solo dopo "Accetto" nell'avviso cookie (menu.js); spiegazione in il-sito/#visite.
- Come citarci: CC BY-NC 4.0, riquadro in fondo a ogni pagina (menu.js) e il-sito/#citare con l'email di Davide per gli usi commerciali.
- Pagine senza salti al caricamento: strumenti/riserva_spazio.py (dentro dopo_pubblicazione.py) riserva lo spazio di grafici e menu e nasconde subito il testo statico. CLS da 0,2-1,3 a circa 0.
- Pagine pesanti: immagini di Milano raccontata ridotte e caricate scorrendo; connessione anticipata alle mappe. Città dei 15 minuti lasciata così (rifarla costa più di quanto rende).


## Filone per filone

| # | Filone | Stato |
|---|---|---|
| 1 | Temperature | Online, con il 2026 e il giorno scelto. Nota su Brera 2008-2016 (+0,65 °C) |
| 2 | Donne nelle vie | Online, 6,6% con le decisioni di Davide |
| 3 | Beni culturali | Online |
| 4 | Elezioni | Online: dal 1946, per sezione dal 1979, per quartiere dal 2016, Senato 1983-94 |
| 5 | Aria | Online |
| 6 | Area C | Online, con il legame con l'aria |
| 7 | Bici, auto o mezzi | Online, tarata su 120 tragitti Google, con gli incidenti |
| 8 | La Scala | Online, con il focus sulle prime (76 su 76 dal 1951). Dal 5/11 serata per serata dal 1943 dalle locandine: ricerca per data, classifiche, direttori, interpreti, prezzi |
| 9 | Città dei 15 minuti | Online, con 10 servizi extra |
| 10 | Violenza politica | Online, 84 eventi |
| 11 | Milano raccontata (film e libri) | Online |
| 12 | Prezzi delle case | Online: case, negozi, uffici e capannoni 2006-2026 (OMI, consultazione pubblica; 2004-2005 senza valori) |
| 13 | Neve e nebbia | Online |
| 14 | Cinema spariti | Online |
| 15 | Derby | Online |
| 16 | Nomi delle fermate | Online |
| 17 | Bilancio del Comune | Online: spese ed entrate 2015-2025 |
| 18 | Acqua del sindaco | Online, con i PFAS |
| 19 | Censimenti | Online |
| 20 | Appalti pubblici | Online (Focus Milano dalla chat Appalti) |
| 21 | Servizi e prezzi delle case | Online |
| 22 | Alberi | Online |
| 23 | Affitti brevi | Online |
| 24 | Nomi dei bambini | In pausa: Milano non pubblica i nomi |
| 25 | Cani | Online: aree cani (nessun dato aperto sui cani) |
| 26 | Morti giorno per giorno | Online |
| 27 | Matrimoni e separazioni | Online |
| 28 | Biblioteche | Online |
| 29 | Redditi dal 2000 | Online |
| 30 | Scuole | Online |
| 31 | Pioggia e caldo | Online, due pagine |
| 32 | Costo della vita | Online |
| 33 | Il metrò | Online |
| 34 | Cosa si mangia | Online |
| 35 | Turisti | Online |
| 36 | Pietre d'inciampo | Online |
| 37 | Luoghi più cercati | Online |
| 38 | Scuole di domani | Online |
| 39 | Quartieri che cambiano | Online, 9 segnali |
| 40 | Pollini | Online (stazioni intorno a Milano) |
| 41 | Case popolari vuote | Online (da PDF ufficiali) |
| 42 | Beni confiscati | Online |
| 43 | Voto e reddito | Online |
| 44 | Antenne | Online |
| 45 | Dove si costruisce | Online |
| 46 | Popolazione (3 pagine) | Online |
| 47 | Benessere ISTAT | Online |
| 48 | Statue e monumenti | Online |
| 49 | Incroci e incidenti | Online |
| 50 | Chi governa Milano | Online |
| 51 | Botteghe storiche | Online |
| 52 | Suolo consumato | Online |
| 53 | Pendolari | Online |
| 54 | Reati denunciati | Online |
| 55 | Il tuo quartiere | Online |
| 56 | Chi può permettersi dove | Online |
| 57 | Viaggio lungo una linea | Online |
| 58 | Quanto si vive | Online (stima da modello) |
| 59 | Case vuote | Online |
| 60 | Soldi per i quartieri popolari | Online |
| 61 | Il mio quartiere ideale | Online |
| 62 | Quanto è divisa Milano | Online |
| 63 | Sfratti | Online |
| 64 | Lavoro per quartiere | Online |
| 65 | Rigenerazione | Online (dal PGT, Atlante non riusabile) |
| 66 | Rifiuti | Online |
| 67 | Povertà educativa | Online |
| 68 | Parcheggi | Online (totale dalla stampa, con avviso) |
| 69 | Lapidi e targhe | Online, 519 targhe con Pietre della Memoria (ANMIG) |
| 70 | Età dei palazzi | Online |
| 71 | Reati e sicurezza in città | Online |
| 72 | Nascite e mamme | Online |
| 73 | Tribunale | Online |
| 74 | Auto | Online |
| 75 | Carceri | Online |
| 76 | Musei | Online |
| 77 | Aeroporti | Online |
| 78 | BikeMi e bici | Online |
| 79 | Medici e farmacie | Online |
| 80 | Consiglio comunale | Online |
| 81 | Parchi e verde | Online (stima per quartiere) |
| 82 | Impianti sportivi | Online |
| 83 | Violenza contro le donne | Online |
| 84 | Terzo settore | Online |
| 85 | Imprese | Online |
| 86 | Fonti e metodo | Online |
| 87 | Incroci tra tutti i dati | Studio finito e ricontrollato, nessuna pagina: decide Davide |
| 88 | Oltre il reddito | Online |
| 89 | Hinterland | Online |
| 90 | Telefoni pubblici | Online |
| 91 | Tasse | Online |
| 92 | Il respiro di Milano | Online |
| 93 | Quanta corrente, quanta acqua | Online |
| — | In pausa | Nomi dei bambini (Milano non pubblica i nomi) |
| — | Home | Online: tessere per tema (bozza 21), con ricerca |

Dettagli, fonti e trappole dei dati di ogni filone: `JOURNAL.md`.

## Il milanese (/milanese/)
- Online dal 17/11: nomi dei paesi (finali -ate/-ago/-engo/-ano, ISTAT 2026, origini da Olivieri e altri) e parole del lombardo per lingua d'origine (Wiktionary + Wikizionario, CC BY-SA). Nell'hinterland resta il pezzo breve con il link.
- Da fare: secondo giro con il Vocabolario milanese-italiano del Cherubini (archive.org, pubblico dominio); Ticino e Adda sulla mappa sono ancora linee a mano; i significati tradotti dall'inglese andrebbero riletti da chi parla milanese.

## Aggiornamento 10-11/12/2026 (giro grafici «wow»)

### Pubblicato
Otto giri di pubblicazione: d845393, 63e004a, 2e3d841, 3944f60, 0b2df36, af986b3, d5ff32a, 618c7f6.
- **Correzioni:**
  - Incroci: vie mancanti per un errore nella chiave del frozenset;
  - home: anteprima dei link condivisi, controlli dei numeri, ricerca per singolare e plurale;
  - Temperature al 9/12;
  - derby e nascite;
  - Cinema spariti;
  - zoom sull'iPhone.
- **Pagine nuove:** europa (Milano tra le città d'Europa, JRC), classifiche, Il tuo quartiere su tutto il sito (`docs/tuo-quartiere.js`).
- **Capitoli e grafici rifatti:**
  - peste, prezzi-case, ospedali (studi clinici), costo-vita (pane 1605, affitto sul calendario, forbice casa-cibo);
  - cinema-spariti (mappa OHM, durata delle sale), metro (tram dal 1876), carceri, tribunale, matrimoni;
  - bici-auto-mezzi, milano-trema, chilometri-duomo, derby, temperature, nascite, censimenti, comunita, vie, suolo;
  - area-c, morti, quartieri-che-cambiano, occupazione, stazioni, pollini, rumore, speranza-vita, case-popolari;
  - olimpiadi, data-center, pensioni, attesa-fermata, scala, eta-palazzi, dopo-il-2019, pioggia, bilancio-comune.
  - ottavo giro (11/12, 618c7f6): benessere, palazzi, appalti, poverta-educativa, aula, hinterland, tasse, cause-morte, ambrogini, sharing, cinque-per-mille, storia-centro, scuole-domani, consumi, turisti; ritocchi pollini, rumore, eta (titolo Milano-Napoli).

### Dove stanno i materiali
- Mandati e rapporti degli agenti: `_idee/giro_2026-12-10/`.
- Regole comuni: `REGOLE_COMUNI.md`, `MANDATO_LAVORI.md`, `MANDATO_CAPITOLI_WOW.md`.
- Bozze e programmi dei capitoli: `bozze-grafici/fonti-dicembre/capitoli/`, con il metodo patch `fai_*.py` sulla pagina pubblicata.

### Regole nuove di Davide (anche in memoria)
- Grafici moderni e non banali, a colori, con il colore usato per far risaltare la storia.
- Niente barre multicolori senza idea, niente clip-art amatoriale.
- Gli agenti salvano man mano (`AVANZAMENTO.md`).

### Aperto, nessuna urgenza
- Pagine con prototipi non scelti (non rifare senza un'idea diversa): eta, musei, imprese, beni-culturali, medici-farmacie, parcheggi, verde, consiglio, violenza-politica, rifiuti, arrivi-partenze, alberi, laurea, caldo, storia-case (i12 mai mostrato, debole), infortuni (j10 scartato 11/12), pietre-inciampo, biblioteche.
- Guardate e lasciate stare dall'Opus del quinto giro: cani (zampette di tre numeri), negozi (dati solo per 15 vie).
- Altre griglie da 100 quadretti ancora in storia-centro: apertura «Quartiere Duomo: 100 case» e passo 7 (botteghe).
- Temperature: aggiornamento mensile ancora a mano.
- Prototipi non scelti, conservati nelle cartelle `grafici-*`.
- Fonti nuove ancora da usare: `_idee/giro_2026-12-10/fonti-mondo` e `fonti-archivi`.
- Licenze aperte: SIAE, ISGlobal, REACHOUT/Ookla (condivisione allo stesso modo).

## Aggiornamento 18/12/2026 sera (uscita sul Corriere il 19/12)

### Azioni per Davide
- Nessuna. Da decidere più avanti: in case-energia gli altri grafici usano ancora la scala A-G verde-rosso (il nuovo è blu/arancio).

### Pubblicato oggi (commit 64d42b9, verificato dal vivo su 18 pagine)
- Dati nuovi: carceri (30/11 e schede 17/12), medici-farmacie (elenchi 17/12), reati e omicidi (ISTAT 2025), senza-dimora (conteggio ISTAT 26/1/2026), classifiche (Sole 24 Ore 2026: 5ª).
- Correzioni A/B dei riquadri su ~30 pagine (rapporti in _idee/corriere_2026-12-18/riquadri1, riquadri2, mail, notizie, fonti).
- 12 dei 13 grafici k01-k13 (grafici-opus-6). Home compatta su computer; scelta del quartiere su mappa.

### Pubblicato dopo (commit 304cc01, verificato dal vivo su 6 pagine e home a 375 e 1280 px)
- Tre notizie nuove: abitanti 2026 (hinterland, comunita, censimenti: Milano 1.361.193, −4.505, stranieri 19,4 su 100, grafico nuovo sulle grandi città), sinistri dei bus ATM (metro: numero in alto e capitolo nuovo), inflazione di novembre +4,9% (costo-vita: capitolo nuovo, prezzi in euro a ottobre 2026).
- Grafico aria k13 («volte il limite di legge»), con le correzioni del 18/12.
- Home, temi, fonti, novità, ricerca e immagini di condivisione (home, il-sito, hinterland, costo-vita) aggiornati.

### Pubblicato dopo (commit bd589f7, verificato dal vivo su 7 pagine e home a 375 e 1280 px)
- Abitanti ufficiali ISTAT al 1/1/2026 (Milano 1.361.193, prima la stima 1.362.863; CC BY 3.0 IT) in sette pagine: auto, catasto, ospedali (grandi macchine), bonifiche, data-center, telefoni-pubblici, nascite. Tassi per abitante ricalcolati; tutte le variazioni sotto l'1%; nessuna classifica ribaltata (solo bonifiche: Milano dal 10° all'11° posto per un decimale, pari merito con Vimodrone). Programmi e rapporto in _idee/corriere_2026-12-18/tre_notizie/sette/ (RAPPORTO.md, originali/ con i file di prima).
- Correzione di testo: ospedali scriveva «abitanti al 1° gennaio 2025» ma i dati erano già al 1/1/2026.

### Da fare dopo l'uscita
1. FATTO (commit bd589f7, 18/12/2026): le pagine con 1.362.863 sono state ricalcolate con 1.361.193 (vedi «Pubblicato dopo (bd589f7)»). Restano con la stima, per scelta, solo i vecchi file hinterland (gruppi.json, pagina_comuni.json, comuni.csv, comuni.json, riepilogo.json: nessuna pagina li legge più).
2. Costo-vita: i grafici casa-cibo sulle otto aree restano a dicembre 2025 (indice per provincia, cambia base nel 2026); costo-vita/NOTE.md e STATO.md dicono ancora «settembre 2026».
3. Minori: script del quiz con testi vecchi (corretto solo mazzo.json); etichette che escono dal bordo a 375 px in olimpiadi e prezzi-case (già prima); il-tuo-giorno non si aggiorna col bot (rilanciare il-tuo-giorno/scripts/11_temperature_dalla_serie.py).
4. Novità in home: hinterland e aria non compaiono (nessun capitolo nuovo: il grafico è dentro un capitolo che c'era già).

## Aggiornamento 21-22/12/2026 (fonti nuove, 12 pagine nuove)
Online e verificate dal vivo (commit 266c4fe, 1828069, 0cd99b1, 224ca21, ca9115a, 420c554, 2676202, cb9a29a):
- Pagine nuove: dehors, natale, vento, caldaie, milano-agricola, centri-commerciali, chiesa, cielo (con motore delle costellazioni), merci, scioperi, acqua-sotto, sole.
- Capitoli nuovi: cammina (senza-dimora), piscine (sport), benzina pieno 40 l (costo-vita), San Siro (derby), sportelli (negozi), screening colon (ospedali), gemelli (nascite), risposte e ultimo giorno a Brera e inverni (temperature), ultima nevicata e 1985 (neve-e-nebbia), Feste grigie (natale), clima/gradi giorno (caldaie), fiere (turisti), Milano in Europa (reati), notti piattaforme (affitti-brevi), punti di ricarica (case-energia). Frase su risaie corretta in suolo.
- Bot: temperature_mensile.yml aggiorna anche l'ultima nevicata (2 e 17 del mese). Nessun aggiornamento quotidiano (scelta di Davide).
- Search Console: neve-e-nebbia e temperature le più viste; chiesta reindicizzazione il 22/12.

Da fare (non ancora deciso):
- Fatto il 22/12, solo in locale (da mandare online): pagina Fonti rigenerata (166 pagine, 130 editori), rimandi natale→sole, caldaie e fogne→acqua-sotto, matrimoni e scuole→chiesa, costellazioni nella descrizione del cielo.
- Pagina Fonti: rilanciare fonti/scripts/stato.py per controllare i link nuovi (ora risultano non controllati).
- Natale: rifare i numeri dopo il 25/12 (passi in natale/NOTE.md).
- Spazio: _idee/fonti_2026-12-22/raw/ngram (2,9 GB) cancellabile solo su ordine di Davide.
- Errore vecchio di controllo.py su /milanese/ (grafico radiale in #ch-nord).
