# Le multe e il bilancio: FASE 1 (fattibilità)

Ricerca del 9 dicembre 2026. Solo fattibilità: nessuna analisi del legame tra multe e conti del Comune, nessuna pagina, nessun download in blocco. File di prova in `raw/` (circa 3,3 MB in tutto), programmi in `scripts/`, tabellina di prova in `serie_prova.csv`.

## Riassunto (5 righe)

1. **Cosa c'è**: gli euro delle multe del Codice della strada a Milano, anno per anno, dal 1998 al 2025: quanto il Comune ha messo a bilancio (accertato) e quanto è entrato in cassa (incassato). Per tipo c'è solo la quota degli autovelox, 2021-2025. Non c'è il numero di multe, né sosta, semafori, Area B/C, ZTL separati.
2. **Quanto pesa**: poco per Ministero dell'Interno (una pagina da 45 KB per anno, 18 anni) e per le relazioni sui proventi (5 PDF da 60-300 KB); tanto per SIOPE (16 file annuali da 19-39 MB, circa 500 MB in tutto, da cui servono poche righe di Milano per anno).
3. **Licenza**: Comune di Milano CC BY 4.0 (letta nel catalogo); SIOPE CC BY 4.0 (la scrive il portale nazionale dati.gov.it, ma non la pagina siope.it); Ministero dell'Interno: nessuna licenza scritta (da citare con la fonte).
4. **Completezza**: accertato 1998-2025 senza buchi (2014 solo dal Ministero), ma con due rotture di metodo (2012 e 2015); incassato 1998-2015 (Ministero), 2010-2025 (SIOPE) e 2021-2025 (relazioni); 2016-2018 il dato SIOPE non separa le multe stradali dalle altre sanzioni.
5. **Cosa manca**: numero di verbali, tipo di multa (tranne autovelox), incassi e accertato "per anno di violazione", chi paga (milanesi o no), dettaglio per via o quartiere.

**Giudizio: IN PARTE.** Si può fare un confronto tra anni sugli euro (circa 25 punti, uno per anno), perché i numeri esistono, sono ufficiali e si controllano tra loro. Non si può fare nulla sul "per cosa si multa" (sosta, velocità, ZTL) né sul numero di multe, salvo una richiesta di accesso agli atti al Comune. Con 25 punti e tante cose che spostano le multe da sole (punto 5), il risultato più probabile resta "non si vede niente", e va benissimo così.

---

## 1. Cosa esiste, misura per misura

| Misura | Anni | Dettaglio | Fonte | Peso |
|---|---|---|---|---|
| **Accertato** (multe messe a bilancio, dovute al Comune), voce "Polizia municipale - risorse finalizzate codice della strada" | 1998-2015 (18 anni; 1996 "dati assenti") | una riga per anno, con anche l'incassato (competenza e residui) | Ministero dell'Interno, certificato al conto consuntivo, quadro 2 | 1 pagina web da ~45 KB per anno |
| Accertato | 2015-2025 (11 anni; 2014 manca) | capitolo di bilancio: "anno corrente" e "esercizi precedenti" separati | Comune di Milano, bilancio su dati.comune.milano.it | già in `bilancio-comune/` |
| Previsione e "cassa prevista" (quanto il Comune pensa di incassare davvero) | 2017-2026 | un numero per anno, stesso capitolo | stesso bilancio (stanziamento di competenza e di cassa) | già in `bilancio-comune/pulito/bilancio_capitoli.csv` |
| **Incassato** in cassa (competenza + residui) | 1998-2015 | come sopra | Ministero dell'Interno, stesso certificato | come sopra |
| Incassato | 2010-2025 | per mese, per codice del piano dei conti | SIOPE (Ragioneria dello Stato e Banca d'Italia), file "ENTRATE" annuali | 16 file da 19-39 MB |
| Incassato (totale e solo velocità) | 2021-2025 | totale multe stradali + quota autovelox + dove vanno i soldi (art. 208) | Relazione sui proventi (art. 142 c. 12-quater), pubblicata dal Ministero dell'Interno | 5 PDF, 60-300 KB |
| Multe non riscosse (importo e numero) | 2019, 2020, 2021, primo semestre 2022 | totale | Polizia Locale, risposta a un'interrogazione consiliare, riportata dal Giorno | solo articolo |
| Numero di multe | solo 2023 (circa 3,9 milioni) e un totale 2019-1° sem. 2022 (3,7 milioni) | quote per tipo nel 2023 | dichiarazioni dell'assessore in commissione (bilancio di previsione 2025), riportate dai giornali | solo articoli |

### Accertato e incassato in cassa: non sono la stessa cosa
Nel 2025 il Comune ha messo a bilancio 294,5 milioni (260,8 dell'anno + 33,6 di anni prima) e ne ha incassati in cassa 178,5 (relazione). Non vanno confusi: "accertato" è quanto è dovuto, "incassato" è quanto è entrato. Cifre come 145,1 milioni (49,3% di 294,47) nel rendiconto 2025 sono un terzo numero: l'incassato in competenza, cioè solo le multe dell'anno pagate nell'anno (le ho trovate solo in un articolo; il rendiconto non l'ho letto, vedi punto 7). "Non incassato" non si scrive mai come evasione: molte multe sono contestate, annullate, notificate tardi, pagate dopo o ancora in corso.

## 2. Le fonti, una per una

### A. Ministero dell'Interno, "Certificati consuntivi" (accertato e incassato 1998-2015)
- Pagina web per ente e anno, senza accesso riservato: `finanzalocale.interno.gov.it/apps/floc.php/certificati/index/codice_ente/1030491450/cod/4/anno/ANNO/md/0/cod_modello/CCOU/tipo_modello/U/cod_quadro/02` (codice di Milano 1030491450). Il quadro 02 è "Entrate": nel titolo III c'è la riga "Polizia municipale - risorse finalizzate codice della strada" con tre colonne (accertamenti, riscossioni in competenza, riscossioni in residui).
- Provati: 1998, 2003, 2008, 2010-2015 (tutti con la riga). 2016 e 2018: pagina vuota o "dati assenti": i certificati finiscono con il 2015.
- Formato: HTML (tabella). Licenza: nessuna scritta nelle pagine né nelle note legali (letto). Il sito risponde 200; il robots.txt di finanzalocale.interno.gov.it rimanda (301) alla home del dipartimento: nessun divieto leggibile.
- Controllo che la saldatura con il Comune regge: per il 2015 il Ministero scrive 392.742.549,63 euro; nei dati del Comune "anno corrente" 355.412.096,73 + "esercizi precedenti" 37.330.452,90 = 392.742.549,63. Uguali al centesimo.
- File di prova: `raw/ministero_certificati/` (11 pagine, tutte lette da `scripts/leggi_quadro2.py`).

### B. Ministero dell'Interno, relazioni sui proventi (incassato 2021-2025, autovelox)
- Pagina: `finanzalocale.interno.gov.it/apps/floc.php/in/cod/38`, si cerca per ente (modulo, nessun accesso riservato). Per Milano: 5 relazioni (proventi 2021, 2022, 2023, 2024, 2025), una per anno. Il Ministero le pubblica per legge dal 1° luglio 2022 (circolare DAIT n. 11 del 5/2/2026, letta). Prima del 2021 non ci sono.
- Contenuto (Quadro 1): totale proventi, di cui violazioni dei limiti di velocità (art. 142 c. 12-bis); poi dove vanno i soldi (art. 208: segnaletica, controlli, strade) e i singoli interventi con costo e stato di avanzamento.
- Valori letti (euro): 2021 totale 102.685.048,52 (velocità 12.978.657,57); 2022 151.554.801,71 (12.979.151,34); 2023 147.008.717,23 (8.584.419,85); 2024 204.576.769,50 (10.654.851,53); 2025 178.460.615,73 (6.948.883,50). Le cifre coincidono con gli incassi SIOPE del Comune (2024: 204.576.770; 2025: 178.594.259 in SIOPE, 0,13 milioni di differenza non spiegata). Quindi sono incassi in cassa, non accertato.
- Formato: PDF con testo. Licenza: nessuna scritta (sono atti pubblicati per obbligo di legge).
- File: `raw/relazioni_ministero/` (5 PDF + testi), `raw/circ_dait_003_2025.pdf`.
- Il Comune di Milano le pubblica anche sul proprio sito (pagina "Proventi delle sanzioni..."), ma comune.milano.it risponde 403 ai programmi e non l'ho toccato: non serve, il Ministero ha le stesse.

### C. SIOPE (incassi in cassa, 2010-2025)
- File annuali: `https://www.siope.it/documenti/siope2/open/last/SIOPE_ENTRATE.ANNO.zip`, più `SIOPE_ANAGRAFICHE.zip` (860 KB, elenchi di enti e codici). Esistono 2010-2025 e 2026 (parziale); 2009 e prima: non esistono (404). Dimensioni (byte, lette con richiesta HEAD): 2010 21,6 M; 2011 19,0 M; 2012 21,2 M; 2013 20,6 M; 2014 20,6 M; 2015 20,3 M; 2016 31,1 M; 2017 37,6 M; 2018 37,9 M; 2019 38,7 M; 2020 38,6 M; 2021 38,3 M; 2022 38,9 M; 2023 37,2 M; 2024 38,4 M; 2025 38,7 M. Totale 2010-2025: circa 499 MB. Nessun robots.txt (risponde 404, nessun divieto).
- Formato (letto dai primi 40 KB di tre anni, 2012, 2018, 2024, con richieste parziali, senza scaricare i file interi): un solo CSV dentro lo zip, 5 colonne senza intestazione: codice ente, anno, mese, codice gestionale, importo. Il Comune di Milano è l'ente `800000013` (codice fiscale 01199250158). Gli importi sembrano in centesimi di euro (dedotto da Padova, Trento, Vicenza nello stesso file: milioni al mese se fossero euro, impossibile): **da confermare in fase 2** confrontando il totale 2024 di Milano con 204.576.770 euro.
- **Il codice cambia nel tempo, ed è il limite principale:**
  - fino al 2016: codice `3132` "Sanzioni amministrative, ammende, oblazioni" (tutte le sanzioni, non solo stradali);
  - 2017-2018: `3.02.02.01.001` "multe, ammende, sanzioni e oblazioni a carico delle famiglie" (e simili per imprese e amministrazioni pubbliche): anche qui tutte le sanzioni;
  - dal 2019: `3.02.02.01.004` "violazioni delle norme del codice della strada a carico delle famiglie" (e `.004` per imprese e PA): finalmente solo il codice della strada.
  Nei dati del Comune le altre sanzioni (regolamenti comunali, edilizia) valgono alcuni milioni l'anno (la sola voce "leggi e regolamenti comunali" 5-9), contro 100-300 delle multe stradali: la differenza è piccola ma c'è e va detta.
- Licenza: "CC-BY 4.0" (scritta nella scheda SIOPE del portale nazionale dati aperti, Cruscotto Italia; sul sito siope.it la licenza non è scritta nella home). Citazione consigliata: "SIOPE, Ragioneria Generale dello Stato e Banca d'Italia".
- I file di prova sono solo i primi 40 KB (`raw/siope_peek_2012|2018|2024`) più le tabelle dei codici (`raw/codici_siope_entrate_sanzioni_comuni.csv`, `raw/ente_siope_milano.csv`).
- Controllo indipendente: un progetto pubblico su GitHub (CosimoFire/multe-comuni, senza licenza scritta, usato solo per confronto, mai da ripubblicare) estrae il codice `3.02.02.01.004` e per Milano ottiene 204.576.770 euro nel 2024 e 178.594.259 nel 2025. Il 2024 è identico alla relazione del Ministero. Copia in `raw/cosimofire_comuni.csv`.

### D. Comune di Milano, dati aperti (accertato 2015-2025 e previsioni)
- Già scaricati dal filone "Dove vanno i soldi del Comune" (CC BY 4.0). Il capitolo delle multe ha tre nomi tra 2015 e oggi; il 2015-2016 comprende anche le sanzioni ai regolamenti comunali (limite già scritto nella pagina). Dentro il dato ci sono anche i "recuperi di anni prima".
- Sul portale non c'è nessun dataset di multe: ricerca fatta il 9/12 con 6 parole ("siope entrate", "sanzioni", "multe", "verbali", "polizia locale", "incassi"): zero dataset sulle multe (restano solo varchi Area B, comandi decentrati, incidenti). Sul portale c'è solo SIOPE delle uscite, non delle entrate. Nota: il robots.txt di dati.comune.milano.it risponde con una pagina "Accesso non consentito", ma l'interfaccia del catalogo (API) funziona e l'ho usata per 6 interrogazioni con pausa di 6 secondi, come i filoni precedenti.
- Nel bilancio c'è anche la previsione di cassa: il Comune prevede di incassare in cassa 120-140 milioni l'anno dal 2017 al 2026 (nel 2024: previsti 140, incassati 204,6).
- Il capitolo "Sanzioni low emission zone" (Area B) compare solo come previsione (1,3-2,5 milioni, 2018-2021), mai a consuntivo: le multe Area B sono nel capitolo generale.
- L'incasso dei biglietti di Area C ("proventi da ZTL Area C") è un altro capitolo e non è una multa: fatto da non confondere con le sanzioni per chi entra senza pagare.

### E. Altre fonti guardate
- **BDAP / OpenBDAP** (Ragioneria dello Stato): rendiconti dei Comuni dal 2016 con accertamenti e riscossioni per voce del piano dei conti (anche in competenza e residui); sarebbe il modo per avere accertato e incassato di Milano per tutto 2016-2025 con lo stesso metodo. Il catalogo dati era "in manutenzione straordinaria" il 9/12/2026: **non verificato**. Per 2013-2015 l'estratto già scaricato dal filone bilancio ha per il 2013 "Polizia municipale - risorse finalizzate codice della strada": accertato 408,2, riscosso in competenza 90,1, in residui 39,9 milioni (uguale al certificato).
- **Rendiconto del Comune** (PDF "Delibera rendiconto 2024" su www2.comune.milano.it): ha le tabelle delle sanzioni con accertato, riscosso e fondo crediti dubbi. Non l'ho scaricato: www2.comune.milano.it ha il robots.txt che risponde 403, quindi non insisto (ho fatto una sola richiesta di intestazione, 200, nessun file scaricato). Si può prendere a mano dal browser.
- **OpenBilanci / Openpolis**: licenza CC BY-NC-SA, scomoda; non serve (già deciso nel filone bilancio).
- **Corte dei conti**: ho aperto la relazione 2026 della sezione Lombardia: è generale, nessun numero su Milano; non utile. Gli articoli citano la Corte per un recupero del 3-4% delle multe più vecchie (2016-2020): non letto alla fonte.
- **Open data di Regione Lombardia**: da una ricerca precedente (1/12) i verbali ci sono solo per altri comuni, non per Milano.
- **Polizia Locale di Milano**: il bilancio annuale di attività (festa del corpo) ha interventi, sinistri, arresti; i numeri sulle multe non ci sono nelle fonti che ho potuto leggere.
- **Giornali**: Facile.it su dati SIOPE (2024: Milano prima in Italia con 204,5 milioni), Codacons (2025: 169,7 milioni, definizione diversa, non riconciliato), Il Giornale 16/11/2024 (numeri 2023 dall'assessore). Servono come contesto, mai come dato: le definizioni cambiano da articolo ad articolo.
- MilanoToday risponde 403 alla lettura automatica: non l'ho aggirato; le sue notizie le ho prese solo dai riassunti di ricerca (non lette).

## 3. Tabellina di prova (milioni di euro; fonte nella colonna `fonte` di `serie_prova.csv`)

| Anno | Accertato (Ministero, voce polizia municipale) | Accertato (Comune, anno corrente + anni prima) | Incassato in competenza (Ministero) | Incassato su residui (Ministero) | Incassato totale (relazione/SIOPE) | di cui autovelox |
|---|---|---|---|---|---|---|
| 1998 | 38,4 | | 38,4 | 0,0 | | |
| 2003 | 84,8 | | 83,9 | 0,0 | | |
| 2008 | 149,8 | | 108,1 | 21,8 | | |
| 2010 | 131,6 | | 102,4 | 34,5 | | |
| 2011 | 121,1 | | 107,1 | 29,3 | | |
| 2012 | **431,8** | | 117,0 | 15,5 | | |
| 2013 | 408,2 | | 90,1 | 39,9 | | |
| 2014 | 347,8 | | 109,2 | 29,0 | | |
| 2015 | 392,7 | 392,7 | 143,3 | 46,8 | | |
| 2016 | | 291,1 | | | | |
| 2017 | | 281,0 | | | | |
| 2018 | | 263,9 | | | | |
| 2019 | | 245,9 | | | | |
| 2020 | | 149,3 | | | | |
| 2021 | | 139,9 | | | 102,7 | 13,0 |
| 2022 | | 217,8 | | | 151,6 | 13,0 |
| 2023 | | 260,8 | | | 147,0 | 8,6 |
| 2024 | | 348,3 | | | 204,6 | 10,7 |
| 2025 | | 294,5 | | | 178,5 | 6,9 |

Controlli che quadrano: 2015 (Ministero = Comune al centesimo); 2024 (relazione = SIOPE = 204.576.770); 2025 accertato 294,47 = cifra citata dalla stampa dal rendiconto; 2024 accertato 348,3 = cifra che compare nella delibera del rendiconto 2024 (vista solo nel riassunto di una ricerca).
Numeri non riconciliati: Il Giornale dà "incassi" 2018 285, 2019 271, 2020 132,1, 2021 149, 2022 210, 2023 244 milioni dal bilancio di previsione 2025 del Comune: sono vicini all'accertato, non agli incassi. Affaritaliani dà 2017 160,2 e 2020 86,7 (incassi, senza fonte). 2020: 86,7 e 102,7 (2021) sono coerenti con la relazione.

## 4. Per tipo di multa: cosa si sa davvero

- **Autovelox (art. 142 c. 12-bis), euro incassati**: 2021 13,0; 2022 13,0; 2023 8,6; 2024 10,7; 2025 6,9 (relazioni). Prima del 2021 no. Quota sul totale incassato: 12,6%, 8,6%, 5,8%, 5,2%, 3,9%.
- **Tutto il resto insieme** (sosta, semafori, Area B/C, ZTL, telefono, ecc.): non si separa in nessuna fonte aperta.
- **Dichiarazioni, non dati**: nel 2023 circa 3,9 milioni di multe; Area B, Area C e sosta sul verde il 50% (quasi 2 milioni, +72% rispetto al 2022); strisce gialle e blu 17%; posti disabili e corsie bus 11%; autovelox e semafori rossi 7%; controlli della Polizia stradale 4% (176.499); targhe milanesi 46%, di fuori 54%; due terzi da telecamere fisse (Granelli, commissione, 15/11/2024, via Il Giornale 16/11/2024 e Il Giorno).
- **Non riscosse (Polizia Locale, interrogazione)**: 2019 148,6 milioni e 1.511.758 multe; 2020 75,2 milioni e 709.014; 2021 91,9 milioni e 887.655; primo semestre 2022 63,6 milioni e 691.167. Circa la metà delle multe non è pagata entro 60 giorni (uffici comunali, via Il Giorno).
- **Per avere il numero di verbali per articolo del codice, per anno e per tipo** l'unica strada è una richiesta di accesso agli atti (accesso civico generalizzato) al Comune. Non preparo nessun testo se non lo chiedi.

## 5. Fatti che spostano le multe da soli (con data)

Verificato = fonte guardata io; stampa = giornali o siti, non fonte ufficiale; da verificare = noto ma non controllato in questa fase.

| Data | Fatto | Verifica |
|---|---|---|
| 2008-2011 | Ecopass (tariffa antesignana di Area C) | da verificare |
| 16/1/2012 | Parte Area C (ticket 5 euro, lunedì-venerdì 7.30-19.30) | stampa (già nel filone area-c) |
| 2012 | Nel certificato del Ministero l'accertato delle multe passa da 121,1 (2011) a 431,8 milioni (2012), mentre l'incassato resta piatto (136,4 nel 2011, 132,4 nel 2012). Sembra un cambio di come si mette a bilancio, non 3,5 volte più multe | verificato nei numeri, causa da verificare |
| 2015 | Contabilità armonizzata: gli accertamenti si fanno per competenza potenziata e si accantona il fondo crediti dubbia esigibilità (già scritto nelle note del filone bilancio); nel 2015-2016 il capitolo del Comune comprende anche i regolamenti comunali | verificato (note del progetto) |
| 17/2/2017 | Ibride, metano e GPL pagano Area C (riguarda il ticket, non le multe) | stampa |
| 25/2/2019 | Parte Area B (zona a traffico limitato per i veicoli più inquinanti), con divieti a fasi (secondo le guide: ottobre 2020, a regime ottobre 2022, ottobre 2024, ottobre 2025) | stampa; le fasi esatte da verificare |
| 9/3-3/5/2020 | Lockdown nazionale | stampa |
| 11-12/3/2020 - 15/6/2020 e 5/11/2020 - 24/2/2021 | Area C sospesa (e sosta a pagamento sospesa in parallelo secondo la stampa); poi orario ridotto 10-19.30 fino al 9/6/2021 | stampa (filone area-c, `eventi.csv`) |
| marzo-maggio 2020 | Sospensione dei termini di notifica e ricorso dei verbali (circolare del Ministero dell'Interno 13/3/2020 n. 2090, DL 18/2020); sconto del 30% esteso a 30 giorni per le violazioni del periodo. Le fonti danno date diverse (da fine febbraio a metà maggio) | stampa e circolare citata, date da verificare su Normattiva |
| 2022-2023 | Area B/Area C/sosta sul verde: +756.608 sanzioni nel 2023 sul 2022 (+72%) | stampa (dichiarazione dell'assessore) |
| 30/10/2023 | Ticket Area C da 5 a 7,50 euro | stampa |
| 1/1/2024 | Previsti due nuovi autovelox (viale Fermi, viale Famagosta) e un piano per 16 nuovi, 31 in tutto entro gennaio 2025, con 10 milioni di incassi in più previsti | stampa (dicembre 2023), da verificare se fatto |
| 2024 | La Corte di Cassazione stabilisce che "approvazione" e "omologazione" di un autovelox non sono la stessa cosa: ondata di ricorsi | stampa |
| 1/10/2024 | Area B: sanzione automatica ai varchi per i veicoli non a norma (camion e autobus, angolo cieco) | stampa (Altroconsumo) |
| 14/12/2024 | Riforma del Codice della strada (più sanzioni per cellulare e altro) | da verificare |
| 12/7/2026 | Dieci dei 17 autovelox fissi di Milano spenti dopo il decreto del Ministero dei Trasporti (prototipi autorizzati prima del 2017), riaccensione prevista entro fine 2026 | stampa (Affaritaliani 13/7/2026, altri) ma tocca solo il 2026, ancora senza dati |
| 2019-2025 | Crediti da multe stralciati dal bilancio: "oltre 793 milioni" (ricostruzione di un giornale, non verificata); regole nazionali di stralcio e rottamazione delle cartelle (legge 197/2022) | stampa, da verificare. Non so come il Comune riscuota le multe stradali: una determina dell'ufficio procedure coattive dice che quell'ufficio esclude le entrate del Codice della strada |
| gennaio 2024 | Denuncia di verbali di Area B/C notificati fuori termine (possibili milioni persi) | stampa, non letta |

## 6. Cosa manca

1. Numero di verbali per anno (solo 2023 e un blocco 2019-2022, da dichiarazioni).
2. Tipo di multa (sosta, semaforo rosso, ZTL, Area B, Area C, telefono): nessuna fonte aperta; solo la quota autovelox 2021-2025.
3. Incassato e accertato "per anno di violazione": le multe pagate in un anno possono essere di anni prima (il Ministero separa competenza e residui fino al 2015; poi serve BDAP o il rendiconto).
4. Incassato delle sole multe stradali 2016-2018 (SIOPE comprende altre sanzioni) e incassato "in competenza" 2016-2025 (rendiconto o BDAP).
5. Dettaglio per via, quartiere o tipo di conducente (milanesi o di fuori).
6. Il 2026 (le serie finiscono al 2025; SIOPE 2026 è parziale).
7. Il lato "conti del Comune che stringono" non è stato cercato in questa fase (non richiesto).

## 7. Trappole già viste (da portare in fase 2)

1. **Tre misure, tre numeri diversi**: accertato (dovuto), incassato in cassa (competenza + residui), incassato in competenza. Nel 2025: 294,5 / 178,5 / 145,1 milioni. Vanno scelte e dette.
2. **Il salto 2011-2012 del Ministero** (accertato × 3,5 con l'incassato piatto): finché non è spiegato, l'accertato prima e dopo il 2012 non si confronta.
3. **2015-2016**: il capitolo del Comune comprende i regolamenti comunali; e dal 2015 la contabilità cambia.
4. **I nomi dei capitoli cambiano** (tre nomi per le multe, due per i recuperi di anni prima): la somma per nome è una stima, già segnata nella pagina bilancio.
5. **SIOPE cambia codice nel 2017 e nel 2019** (vedi punto 2C).
6. **Importi SIOPE in centesimi**: se letti come euro sono sbagliati di cento volte.
7. **2025**: SIOPE 178,59 e relazione 178,46: differenza 0,13 milioni non spiegata.
8. **Giornali**: usano misure diverse con lo stesso nome ("incassi"); non mettere cifre di giornale nelle serie.
9. **Autovelox e non solo**: i fatti del punto 5 spostano le multe senza che i conti del Comune c'entrino. Con 25 punti annuali non si separano.

## 8. Piano per la fase 2 (se Davide dice sì)

Tutto con programmi, senza passi manuali, salvo l'ultimo:
1. `scripts/` nuovo: leggere in streaming i 16 file SIOPE (2010-2025, circa 500 MB di traffico, senza salvarli), tenere solo le righe di Milano (`800000013`) con codici `3132`, `3.02.0x.01.001`, `3.02.0x.01.004`; scrivere una tabella mensile da pochi KB. Confermare i centesimi con il 204.576.770 del 2024. Una richiesta ogni 5 secondi, un anno alla volta.
2. Scaricare le 9 pagine mancanti del Ministero (certificati 1999-2002, 2004-2007, 2009: con quelle già prese sono i 18 anni 1998-2015) e preparare la tabella accertato/incassato 1998-2015.
3. Rifare `serie_prova.csv` come tabella pulita, con una colonna "misura" e una "anno di violazione sì/no".
4. Riprovare OpenBDAP (era in manutenzione) per riscossioni in competenza e residui 2016-2025.
5. Passo per Davide, solo se serve il rendiconto: aprire il PDF "Delibera rendiconto" (2022, 2023, 2024, 2025) dal sito del Comune e lasciarlo in `multe/raw/`. Le tabelle sulle sanzioni sono dentro.

## 9. File di questa fase

- `scripts/peek_zip.py`: legge l'elenco e l'inizio di uno zip remoto senza scaricarlo.
- `scripts/leggi_html.py`, `scripts/leggi_quadro2.py`: lettura delle pagine del Ministero.
- `scripts/serie_prova.py`: costruisce `serie_prova.csv` (70 righe, ogni numero con la sua fonte).
- `raw/`: ministero_certificati (11 pagine), relazioni_ministero (5 PDF e testi), finanzalocale_in_cod38.html e fl38_milano.html (le due pagine di ricerca), circ_dait_003_2025.pdf, SIOPE_ANAGRAFICHE.zip, codici e ente SIOPE (due piccoli CSV), tre anteprime SIOPE da 40 KB, cosimofire_comuni.csv (solo confronto).
- Regole rispettate: nessun accesso a comune.milano.it; nessuna registrazione; niente file sopra i 20 MB in tutto (circa 3,3 MB); pause di 6 secondi tra richieste in sequenza allo stesso sito.

---

# FASE 2 (10 dicembre 2026): dati completi e capitolo per bilancio-comune

## Cosa è stato fatto
- **SIOPE 2010-2025**: letti in streaming i 16 file annuali (circa 500 MB di traffico, niente salvato), tenute solo le righe di Milano (ente 800000013) con i codici delle sanzioni: `raw/siope_milano/ENTRATE_<anno>_milano.csv` (pochi KB). Programma: `scripts/10_siope_milano.py` (riprende da dove si ferma, pausa 6 s). **Unità confermata: centesimi.** 2024, codice 3.02.02.01.004, somma dei 12 mesi = 20.457.676.950 centesimi = 204.576.769,50 euro = relazione sui proventi 2024, al centesimo. Anche 2021-2023 coincidono con le relazioni; 2025: SIOPE 178.594.259 contro 178.460.616 (0,13 milioni, non spiegati). I mesi sono movimenti mensili (non cumulati): la somma dei mesi dà l'anno.
- **Ministero dell'Interno**: scaricate le pagine mancanti 1999-2002, 2004-2007, 2009 (e 1997: "dati assenti"): ora 1998-2015 completi. `scripts/11_ministero_certificati.py`, `scripts/12_serie_ministero.py` → `pulito/ministero_1998_2015.csv`.
- **OpenBDAP**: riprovato (`scripts/14_openbdap.py`, risposte in `raw/bdap/`). Il portale risponde, ma il catalogo dati è ancora "temporaneamente non disponibile per manutenzione straordinaria" (avviso sulla home, 10/12/2026) e il vecchio catalogo bdap-opendata rimanda al nuovo portale senza dati. Non usato.
- comune.milano.it e www2.comune.milano.it: mai toccati.
- `scripts/13_serie_siope.py` → `pulito/siope_milano_annuo.csv`; `scripts/15_dati_pagina.py` → `docs/bilancio-comune/data/multe_serie.json`, `multe_serie.csv`, `multe_mesi.csv` (nomi nuovi, nessun file esistente toccato).

## Scoperte nuove
1. **Terza rottura, 2004**: fino al 2003 il Ministero riporta per il capitolo delle multe lo stesso importo come accertato e come incassato (es. 2001: 57.634.263 contro 57.633.943); dal 2004 si staccano (2004: 135,9 contro 114,9 in competenza). Anche residui quasi sempre zero fino al 2003. Causa non verificata.
2. **2012**: accertato 121,1 → 431,8 milioni, tutto il titolo III passa da 1.008 a 1.663 milioni (totale entrate extratributarie), incassato in cassa piatto. Causa ancora non trovata (le note del certificato non ne parlano). Area C parte nello stesso anno (AMAT: 16/1/2012) ma il biglietto non è una multa: non si dice che c'entri.
3. **SIOPE 3132 contro Ministero 2010-2015** (tutte le sanzioni contro solo codice della strada): 2010 138,9/137,0; 2011 137,2/136,4; 2012 164,6/132,4 (marzo 2012 ha 43,2 milioni in un mese); 2013 132,3/130,0; 2014 140,5/138,2; 2015 200,4/190,0. Differenza 2012 (+32) e 2015 (+10) non spiegata.
4. **2017-2018**: SIOPE codice .001 comprende tutte le sanzioni (non solo stradali); nel 2019, primo anno con la divisione, le altre sanzioni valgono 11,7 milioni su 178,5. Nel capitolo quei tre anni (2016-2018) sono cerchi vuoti e non entrano nel rapporto.
5. Rapporto incassato/dovuto (cassa totale su accertato): 2004-2011 tra 85% e 121%; 2012-2014 31-40%; 2015 48%; 2019-2025 tra 56% (2023) e 75% (2020). Si confrontano solo gli anni dello stesso gruppo.
6. Autovelox (relazioni): quota 12,6 / 8,6 / 5,8 / 5,2 / 3,9% nel 2021-2025.
7. Covid: SIOPE mensile, giugno 2020 = 1,9 milioni contro 8,3 di giugno 2019; anno 2020 112,1 contro 166,8 (-33%).

## Fatti con data: cosa è verificato su fonte ufficiale
- Area C 16/1/2012 (delibera n. 2526 del 4/11/2011): scheda AMAT, https://www.amat-mi.it/it/progetti/area-c/ (letta).
- Contabilità armonizzata dal 2015: D.Lgs. 118/2011 art. 80 (Titolo I dall'esercizio 2015), Normattiva (letto).
- Area B 25/2/2019: scheda AMAT, https://www.amat-mi.it/it/progetti/area-b/ (letta; non indica fasi né sanzioni automatiche dal 1/10/2024).
- Covid: DL 18/2020 art. 103 commi 1 e 1-bis (sospensione dal 23/2 al 15/4/2020 dei termini, tra cui notificazione dei verbali e pagamento in misura ridotta), prorogata al 15/5/2020 dal DL 23/2020 art. 37: Normattiva (letto). Il lockdown (DPCM 9/3/2020) non è stato verificato in Gazzetta: non segnato.
- Riforma del codice della strada: legge 177/2024, in vigore dal 14/12/2024 (Normattiva). Detta nei limiti, non sull'asse.
- NON verificati su fonte ufficiale, quindi non segnati: sanzioni automatiche Area B dal 1/10/2024 (solo stampa; la delibera regionale 2634/2024 sulle limitazioni dal 1/10/2024 esiste ma le fonti trovate si contraddicono sull'effetto), sentenze della Cassazione sugli autovelox, spegnimento autovelox 2026, stralcio dei crediti.

## Licenze lette
- Comune di Milano (bilancio): CC BY 4.0 (catalogo).
- Ministero dell'Interno: la pagina finanza locale non ha licenza propria; le note legali del sito del Ministero (https://www.interno.gov.it/it/note-legali) indicano CC BY 4.0 per i contenuti testuali e documentali, con citazione della fonte. Citiamo la fonte.
- SIOPE: sul sito siope.it nessuna licenza scritta; CC BY nel catalogo BDAP dei dati SIOPE e CC-BY 4.0 su Cruscotto Italia (dati.gov.it). Citiamo la fonte.

## Capitolo (bozza)
Script: `bozze-grafici/fonti-dicembre/capitoli/scripts/fai_multe.py` (testi `cap_multe.html`, grafici `cap_multe.js`; controlli `controlla_mu.py`, `statico_mu.py`, `prova_mu.py`, `prima_dopo_mu.py`, porta 8816). Bozza `bozze-grafici/fonti-dicembre/capitoli/bilancio-comune/index.html`, anteprima `docs/anteprima/fc-bilancio-comune/`, schermate in `.../capitoli/bilancio-comune/screenshot/`.
