# Ambrogini d'oro 1946-2026: tabella dei premiati (note di metodo)

Ultimo aggiornamento: 1/12/2026. Cartella di lavoro: `milano-in-dati/ambrogini/`.
Cosa c'e': `dati/premiati.csv` (tabella finale, una riga per premiato), `dati/sindaci.csv`, `dati/copertura.csv`,
`dati/da_rivedere.csv`, `dati/motivazioni_locali.csv` (**solo locale, non va nel sito**). `raw/` = file scaricati e intermedi (**non vanno nel sito**).

## Perimetro: cosa conta come "premiato"
- Tutte le civiche benemerenze del Comune dal 1946 al 2026, non solo la medaglia d'oro in senso stretto. Categorie: `grande_medaglia`, `medaglia_oro`, `medaglia_memoria` (medaglia d'oro alla memoria), `attestato`, `altro`.
- `altro` = medaglie d'argento (755 righe, 1946-1998, non piu' assegnate dopo il 1998), una medaglia di bronzo e due attestati straordinari del CLN (1946). Chi vuole solo l'"Ambrogino" in senso stretto filtra `medaglia_oro`, `medaglia_memoria`, `grande_medaglia`.
- `alla_memoria` vale 1 per ogni premio alla memoria, anche per grande medaglia e attestato (cosi' 386 righe in tutto, di cui 304 medaglie d'oro alla memoria).
- Non incluse: le benemerenze prima del 1946 (l'elenco storico va dal 1925; sono nel file in `raw/`, ma non fanno parte dell'Ambrogino istituito il 7/12/1946) e i Maestri del Lavoro (premio a parte).
- Una riga per voce dell'elenco: i gruppi (es. "Aldo, Giovanni e Giacomo") e le coppie sono una riga con `sesso = coppia_gruppo`; gli enti e i collettivi anonimi sono `tipo = ente`.

## Fonti (con data di scarico: tutte il 1/12/2026)
1. **Elenco storico ufficiale del Comune**, "Benemerenze civiche - elenco aggiornato all'anno 2011" (PDF, 115 pagine, nome / tipo di premio / anno). Originale: http://www.comune.milano.it/dseserver/ambrogini/attach/elenco%20CIVICHE%20BENEMERENZE_storiche.pdf, letto dalla copia https://web.archive.org/web/20160304030347/http://www.comune.milano.it/dseserver/ambrogini/attach/elenco%20CIVICHE%20BENEMERENZE_storiche.pdf (il link e' nella bibliografia della voce di Wikipedia). Base di **1946-2006** (e conferma 2007-2011). **Questa e' la scoperta che cambia il perimetro**: lo studio di fattibilita' diceva "1950-1966 vuoto"; invece l'elenco ufficiale ha 36-140 premiati per ogni anno.
2. **Pagine ufficiali del Comune** `.../benemerenzeciviche/ambroginiANNO` (2007-2023) e `.../ambroginiANNO` (2024, 2025), lette da web.archive.org (copie di dicembre 2025 - gennaio 2026, elenco in `raw/wayback_log.csv`): nome, categoria e motivazione. Base di **2007-2025**.
3. **2026**: comunicati ripresi dai giornali, 13/11/2026: Affaritaliani (https://www.affaritaliani.it/milano/ambrogini-doro-2026-tutti-i-43-premiati-albertini-antonacci-versace-esclusi-fiano-e-san-siro.html), con controllo su Quindicinews (https://quindicinews.it/2026/11/13/ambrogini-doro-2026-a-milano-ecco-tutti-i-premiati-scelti-dalla-commissione-comunale/), PrimaDiTuttoMilano (https://primadituttomilano.it/attualita/ambrogini-2026-scelti-i-43-premiati-da-gabriele-albertini-a-biagio-antonacci/) e milanobiz.it (https://www.milanobiz.it/ambrogini-oro-2026-milano-premiati/) per i ruoli. Il "ventesimo attestato" mancante in Affaritaliani non mancava: li' \"Commissariati di Polizia Garibaldi-Venezia e Lorenteggio\" erano una riga, nelle altre due testate sono due attestati. Totale 43 = 1 + 15 + 7 + 20, come dichiarato. L'elenco ufficiale del Comune per il 2026 non e' ancora in archivio.
4. **Wikipedia it "Ambrogino d'oro"** (CC BY-SA 4.0, https://it.wikipedia.org/wiki/Ambrogino_d%27oro, wikitext scaricato in `_idee/ambrogini_raw/`): usata come **confronto** e per 34 voci presenti solo li' (vedi sotto, `fonte_elenco = wikipedia`). Anche "Sindaci di Milano" (https://it.wikipedia.org/wiki/Sindaci_di_Milano, scaricata in `raw/`) per `sindaci.csv`.
5. Wikidata e dati aperti del Comune: non usati (vedi studio di fattibilita').

## Metodo (programmi in `scripts/`, da eseguire con `python -I -X utf8`, nell'ordine)
- `01_parse_elenco_storico.py`: legge il PDF con le coordinate delle parole (pdftotext sfasava le colonne) e ricostruisce nome / tipo / anno: 5.211 righe (1925-2011).
- `02_scarica_archivio_comune.py`: scarica le pagine da web.archive.org, una richiesta ogni 6 secondi, User-Agent con nome del programma, salta le pagine gia' salvate, riprova con attese crescenti su 429/5xx (mai servito un 429). Non si e' mai toccato comune.milano.it. Nota: l'ultima copia di `www.comune.milano.it` in archivio e' la pagina di blocco "403" del Comune stesso; si sono usate le copie di `www2.comune.milano.it` (stesse pagine) di dicembre 2025 / gennaio 2026. L'archivio web non ha un robots.txt (404).
- `03_sindaci.py`: sindaco in carica il 7 dicembre di ogni anno.
- `04_parse_pagine_comune.py`: estrae da ogni pagina categoria, nome e motivazione.
- `05_costruisci_base.py`: unisce le fonti, normalizza i nomi ("COGNOME Nome" dell'elenco storico -> "Nome Cognome", titoli tolti e annotati), toglie i doppioni, abbina 2007-2011 pagine/elenco. `ambrlib.py`, `anagrafica.py`, `overrides.py`: regole e correzioni a mano.
- `07_prepara_batch.py` + lettura delle motivazioni: per 2007-2026 (987 righe) tipo, sesso, ambito, imprenditore, religioso sono stati classificati **leggendo ogni motivazione** (5 lotti letti da agenti Sonnet, uno per fascia di anni; risultati in `raw/classificazione/out_N.json`), poi controllati a campione e contro le regole sul nome (vedi controlli).
- `06_unisci_classificazione.py`: produce le tabelle finali. `08_confronto_wikipedia.py`: confronto con Wikipedia. `09_copertura.py`: `copertura.csv`.
- Per **1946-2006** l'elenco ha solo nome / premio / anno: `sesso` dal nome proprio (elenco di nomi italiani e stranieri scritto a mano + titoli come Suor, ved., Prof.ssa), `tipo` da parole-chiave (Associazione, S.p.A., Ospedale...) con correzioni a mano, `religioso` solo se c'e' il titolo (Don, Padre, Suor, Mons., Card., Fratel). `ambito` solo se lo dicono il titolo (Mons./Don -> religione, On./Sen. -> politica, Gen./Col. -> sicurezza, Maestro -> cultura) o il nome dell'ente; `imprenditore` resta **vuoto**.

## Colonne di `premiati.csv`
`id`, `anno`, `categoria`, `nome` (forma normale "Nome Cognome"; titoli tolti), `tipo` (persona | ente), `sesso` (F | M | coppia_gruppo | incerto; vuoto per gli enti), `ambito` (12 voci + altro, vuoto se non determinabile), `imprenditore` (1/0; per un ente 1 = e' un'impresa privata; vuoto = non determinabile), `religioso` (1 = sacerdote, suora, frate, rabbino, imam... persona; gli enti religiosi sono sempre 0), `alla_memoria`, `fonte_elenco` (archivio_comune | wikipedia | giornale), `fonte_url`, `ha_motivazione` (1 = esiste una motivazione, tenuta in `motivazioni_locali.csv`), `classificazione` (motivazione | nome | conoscenza | incerta = da cosa si e' dedotto ambito/sesso), `note`, `nome_fonte` (come scritto nella fonte).
Le motivazioni (testi del Comune senza licenza) **non** sono nella tabella; il campo `note` contiene al piu' pochissime parole di sintesi (non copie).

## Controlli fatti
**Conteggi per anno** (tabella finale / pagine ufficiali / elenco storico / Wikipedia; tutti gli anni in `raw/confronto_conteggi.csv`):

| Anno | Tabella finale | Pagine ufficiali del Comune | Elenco storico ufficiale (righe) | Wikipedia |
|---|---|---|---|---|
| 2007 | 55 | 55 | 55 | 28 |
| 2008 | 72 | 72 | 71 | 75 |
| 2009 | 76 | 78 | 84 | 37 |
| 2010 | 74 | 74 | 72 | 73 |
| 2011 | 59 | 57 | 59 | 59 |
| 2012 | 63 | 63 | - | 63 |
| 2013 | 52 | 52 | - | 52 |
| 2014 | 62 | 62 | - | 60 |
| 2015 | 37 | 37 | - | 37 |
| 2016 | 37 | 36 | - | 37 |
| 2017 | 37 | 37 | - | 37 |
| 2018 | 37 | 37 | - | 37 |
| 2019 | 42 | 41 | - | 42 |
| 2020 | 39 | 39 | - | 39 |
| 2021 | 40 | 41 | - | 40 |
| 2022 | 40 | 40 | - | 40 |
| 2023 | 41 | 41 | - | 41 |
| 2024 | 41 | 41 | - | 41 |
| 2025 | 42 | 42 | - | 40 |
| 2026 | 42 | - | - | 0 |

- 2007: pagina ufficiale ed elenco storico coincidono (55). 2008: 72 / 71. 2009: pagina 78 e elenco 84, ma 6 righe dell'elenco sono la stessa realta' scritta due volte (es. Dolce e Gabbana); in tabella 76 perche' due voci doppie stanno gia' nella pagina. 2010: 74 / 72. 2011: pagina 57 + 2 voci presenti solo nell'elenco (Cancro Primo Aiuto, Premiata Forneria Marconi) = 59 = elenco.
- 2015-2018 la regola (max 15 medaglie + 20 attestati + alla memoria) da' 35 + memorie: 37 per 2015, 2017, 2018. **2016**: la pagina ufficiale in archivio ha 36 voci, Wikipedia 37 (manca Giorgio Cosmacini, medaglia d'oro): aggiunto da Wikipedia, segnato.
- **2019**: pagina 41, Wikipedia 42 (manca l'Associazione Ciclochard): aggiunta da Wikipedia. **2021**: la pagina ha una riga segnaposto "Inserire il nome / Descrizione" (scartata): 40 premiati.
- **2024: 41 = 41 dichiarati; 2025: 42 = 42 dichiarati** (Wikipedia 2025 ha 40: nell'elenco di Wikipedia tre attestati sono fusi in una riga); **2026: 43 = 43 dichiarati**.
- **Doppioni**: 31 righe scartate nell'elenco storico (stessa persona scritta due volte, ad esempio con cognome da nubile e da sposata, o ente scritto con due nomi; `raw/doppioni_scartati.csv`) + 9 doppioni tra elenco storico e pagina 2007-2011. Possibile che restino pochi doppioni con scritture molto diverse: non rilevabili senza altra fonte.
- **Nomi scritti in modo diverso tra fonti**: 286 voci di Wikipedia combaciano con la tabella con scrittura diversa (es. Mario Vincenzo Donadio / Mario Donadio, Annalori Ambrosoli Gorla / Anna Lorenza Gorla, Vince / Vincenzo Tempera, Camillo Pelegatta / Pellegatta). In tabella vale la scrittura della fonte ufficiale (`nome_fonte` la conserva). Le pagine ufficiali hanno residui di impaginazione ("Inserire il nome" a pezzi dentro i nomi, es. "Marioe" per Mario): ripuliti con regole e 13 correzioni a mano (`overrides.py`).
- **Wikipedia contro la tabella**: delle 1.078 voci di Wikipedia, 25 non trovate dopo l'abbinamento; 34 voci non nell'elenco ufficiale ma citate su Wikipedia sono state **aggiunte** con `fonte_elenco = wikipedia` (es. 1969-1990: Aramu, Bartolucci, Formenti... per alcune la stessa Wikipedia segnala che "non risultano dall'elenco del comune"; sono in `da_rivedere.csv` con livello `fonte_debole`).
- **Sesso**: per le 487 persone 2008-2026 con sesso M/F il confronto fra la lettura della motivazione e la regola sul nome ha dato 5 differenze, tutte a favore della motivazione (es. Cloti, Jo, Xian Zhang, Cini Boeri sono donne). Nell'elenco storico 5 nomi restano `incerto`.
- **Controllo a campione** di 28 classificazioni 2007-2025 a caso contro il testo della motivazione: nessun errore evidente; le scelte di ambito per persone con piu' ruoli (medico premiato per volontariato, imprenditore-mecenate...) sono dichiarate in `note`.

## Casi incerti (`dati/da_rivedere.csv`, 150 righe)
Colonna `livello`: `incerto` (17: 5 sessi dell'elenco storico + 12 ambiti 2026 senza motivazione ne' ruolo nelle testate), `ambito_ambiguo` (99: ambito scelto tra due opzioni, con la scelta in nota), `fonte_debole` (34: voci solo su Wikipedia).
In piu', **non elencati uno per uno**: 3.059 persone/enti del 1946-2006 hanno `ambito` vuoto (e `classificazione = incerta`) perche' l'elenco storico non ha motivazioni: non e' un'incertezza risolvibile senza altre fonti. Idem `imprenditore` vuoto per tutte le righe prima del 2007.

## Limiti dei dati
- Fino al 2006 l'elenco ufficiale ha solo nome, premio e anno: niente motivazione, quindi niente ambito per la grande maggioranza dei premiati e niente "imprenditore". L'analisi per ambito, per imprenditori e religiosi e' valida dal 2007 in poi; per religiosi prima del 2007 si vedono solo quelli con titolo nel nome.
- L'elenco storico e' "aggiornato al 2011" e non e' firmato come completo: 1949, 1951, 1965 e 1992-1996 hanno molte meno voci degli anni vicini (segnati `parziale` in `copertura.csv`, insieme a 2016 e 2019). Non e' possibile dire se sono lacune dell'elenco o anni con meno premi.
- Il numero di premiati cambia per regole, non per merito: fino al 1998 si davano anche medaglie d'argento; tra 2008 e 2014 gli attestati erano fino a 40, dal 2015 20. I confronti fra anni vanno fatti per categoria.
- 2007-2011: l'elenco storico scrive alcune voci due volte; alcune pagine ufficiali elencano due volte lo stesso nome (CFMT, Masè 2009): tolti.
- Il `sesso` prima del 2007 e' dedotto dal solo nome proprio (errore stimato di pochi punti; 5 nomi incerti, qualche nome straniero). Nei decenni lontani la quota di donne e' molto bassa (6% nel 1946-55) e questo e' un dato reale, non un errore di classificazione, ma con margine di errore piu' ampio del 2007+.
- `persona`/`ente` prima del 2007 da parole-chiave: probabili pochi errori sui nomi insoliti (corretti a mano quelli visti).
- Alcune voci sono gruppi o duo (Gino e Michele, Elio e le Storie Tese, "Piccoli martiri di Gorla e loro genitori"): contano come una riga, non come persone singole.
- Premi rifiutati o poi ritirati (Dario Fo 1997, De Niro 2004, Elio e le Storie Tese 2008 poi accettato nel 2018): se l'elenco ufficiale li riporta sono in tabella.
- 2026: ruoli noti solo per alcuni premiati; 12 voci hanno ambito incerto (vedi `da_rivedere.csv`). Quando il Comune pubblichera' l'elenco ufficiale con le motivazioni conviene rifare il passo 2026.
- Il `nome_fonte` dell'elenco storico ha qualche carattere sbagliato dal PDF (es. "Ugge'" per Uggè).
- **Licenze**: Wikipedia CC BY-SA (citare e rilasciare uguale se si ripubblica la parte derivata); elenco e pagine del Comune: nessuna licenza trovata, usati come fatti (nome, premio, anno), motivazioni non ripubblicate; le motivazioni restano in `dati/motivazioni_locali.csv` e `raw/`. Nessun dato personale oltre al premio pubblico (nome, anno, premio, ambito).
