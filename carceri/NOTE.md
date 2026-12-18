# Le carceri di Milano - note (fase 1 + pagina)

Scaricato il 2 novembre 2026. Pagina: `docs/carceri/index.html` (scritta a mano, legge `docs/carceri/data/riepilogo.json`). Programmi in `scripts/`, si lanciano con `python -I -X utf8 scripts/<nome>.py <percorso assoluto di carceri> [<percorso assoluto di milano-in-dati>]`.

## 1. Fonti (tutte giustizia.it, Ministero della giustizia)
- **Capienze e presenze per istituto**, serie mensile "Detenuti italiani e stranieri presenti e capienze per istituto": 94 pagine HTML (gen 2019 - set 2026; il 31/12/2021 ha due pagine uguali). Colonne: regione, (sigla provincia fino a set 2025), istituto, tipo, capienza regolamentare, presenti, di cui donne, di cui stranieri. Nessun CSV: la tabella e' nella pagina (`raw/mensili/`). Elenco: `statistiche?selectedNode=0_2_7&all=true`.
- **"Detenuti presenti - aggiornamento al ..."**: 93 pagine mensili, tabelle per regione: capienza e presenti, e **posizione giuridica** (in attesa di primo giudizio, condannati non definitivi, definitivi...), anche per stranieri. Solo per regione, mai per istituto.
- **Serie storiche nazionali** (`raw/serie/`): posizione giuridica 2008-2025; eventi critici 1992-2025 (suicidi e decessi per cause naturali, solo totale nazionale); presenti italiani/stranieri 1991-2026; stranieri per area 2007-2025.
- **Schede degli istituti** (`dettaglio_scheda.page?s=...`, `raw/schede/`): San Vittore maschile MII158895, San Vittore femminile MII178501, Bollate MII172344, Opera MII179237. Posti regolamentari, non disponibili, detenuti (1/11/2026), personale (30/9/2026: polizia penitenziaria, amministrativi, educatori, effettivi/previsti), stanze. Solo situazione di oggi.
- **IPM (minorenni)**: PDF semestrali/annuali 2020-2025 del Dipartimento per la giustizia minorile e di comunita' (`raw/ipm/`), testo in `raw/ipm_txt/` (pdftotext). Per Milano: ingressi, uscite, presenti a fine periodo, presenza media giornaliera. Nessuna capienza.
- Non usati: Antigone, Garante nazionale (nessun numero ripreso).

## 2. Termini d'uso
`note_legali` (agg. 2/12/2025): uso e riproduzione consentiti per finalita' non commerciali, con indicazione della fonte e garantendo l'integrita' degli elementi riprodotti; vietato ledere immagine/onore delle persone citate. Nessuna licenza aperta (CC BY) dichiarata. robots.txt: `Disallow:` vuoto. Scaricato con User-Agent dichiarato, 1,5 s tra richieste, ritentativi su 504 (il server dà 504 a tratti). Nessun login, nessun aggiramento.

## 3. Numeri principali (30/9/2026 salvo diversa data)
- Italia: 66.063 presenti / 51.319 posti = 128,7 ogni 100 (119 a gen 2019). 131 istituti su 172 (>=50 posti, no ICAM/IP) sopra 100; mediana 132.
- San Vittore: 1.219 / 748 = 163 (122 a gen 2019, massimo della serie); scheda 1/11: posti 702+46 (femminile) = 748, **218 non disponibili**, detenuti 1.113+100 = 1.213 -> 229 ogni 100 posti disponibili. Polizia 569/858 in organico.
- Bollate: 1.612 / 1.267 = 127 (101 a gen 2019, picco 130 a gen 2026). Donne 136 -> 202.
- Opera: 1.359 / 918 = 148 (146 a gen 2019). Stranieri 25,6% -> 34,4%.
- Lombardia: 153,5 ogni 100 (137 nel 2019). Senza condanna definitiva 24,8% (31,2% nel 2019); Italia 24,3% (32,6%).
- IPM Milano, presenza media giornaliera: 33,4 (2020) -> 71,8 (2025); Italia 587,7 (2025).
- Suicidi Italia 2025: 74 (11,8 ogni 10.000 presenti in media).
- Dic 2025: San Vittore 1.199 -> 914, Bollate 1.472 -> 1.650 in un mese (il dato non dice perche').

## 4. Controlli e difetti trovati (dettagli in `pulito/controlli.txt`)
1. Per la Lombardia la somma degli istituti = riga regionale in tutti i 93 mesi e per tutte e 5 le misure (istituti, posti, presenti, donne, stranieri). Per il Lazio 9 differenze in 8 mesi (un istituto in piu'/in meno e qualche posto); non toccano Milano.
2. San Vittore: capienza in tabella (748) = scheda maschile 702 + femminile 46 (assert in `pagina.py`). Il nome cambia ("FRANCESCO DI CATALDO" / "F. DI CATALDO"): riconosciuto da parola chiave.
3. Da ottobre 2025 la tabella perde la colonna sigla provincia e i nomi finiscono con " -".
4. Caselle vuote (donne, presenti di istituti chiusi) = 0.
5. Refusi: "febbreio" nella data; aprile 2022, tabella regionale, Abruzzo "in attesa" = "\" -> ricavato dal totale (181).
6. Totale Italia della tabella per posizione giuridica = somma degli istituti in tutti i 93 mesi.
7. PDF IPM: celle dei semestri vuote/spostate (parser automatico inaffidabile): si usa solo la presenza media annuale, riga letta a mano e verificata dal programma sulla pagina indicata (`analisi.py`).

## 5. Cosa non c'e'
- Posizione giuridica, eta', reati per istituto: non pubblicati (solo regione/Italia).
- Morti/suicidi per istituto: nessun dato ufficiale aperto trovato (solo totale nazionale).
- Capienza dell'IPM Beccaria: non nei PDF.
- Personale: solo oggi, solo 4 schede (servirebbero 189 schede per il confronto nazionale; i codici scheda non sono elencati in modo semplice).
- Garante nazionale/Antigone: non cercati a fondo (nessun numero ripreso).

## Capitolo «Tre posti, cinque detenuti» (10/12/2026)
- Cosa: pianta in scala di una stanza da tre posti (19 m²) con i detenuti dell'istituto riportati a tre posti, scelta tra San Vittore, Bollate e Opera, con la spunta «solo i posti usabili». Nessun dato nuovo: usa `docs/carceri/data/riepilogo.json` (numeri.sch, dalle schede degli istituti del Ministero della giustizia, 1/11/2026).
- Programma: `bozze-grafici/fonti-dicembre/capitoli/scripts/fai2_carceri.py` (+ `cap2_carceri.html`, `cap2_carceri.js`), bozza in `bozze-grafici/fonti-dicembre/capitoli/carceri/`, anteprima `docs/anteprima/fc-carceri/`.
- Regola dei posti, verificata il 10/12/2026:
  - decreto del Ministero della sanità 5 luglio 1975, art. 2 (G.U. n. 190 del 18 luglio 1975), letto in una trascrizione: stanze da letto di almeno 9 m² per una persona e 14 m² per due. Il decreto NON scrive «5 m² per ogni detenuto in più» né il caso di tre persone;
  - la regola «9 m² per il primo detenuto e 5 per ciascuno dei successivi, calcolata in base al D.M. 5 luglio 1975» è scritta nell'interrogazione Camera 4-06085 (Giachetti, 7/10/2025);
  - il Ministero della giustizia, nella risposta all'interrogazione 4-07915 (n. 660 del 14/5/2026, PDF su giustizia.it), scrive che la capienza è calcolata sui posti regolamentari disponibili «secondo parametri normativi rigorosi dettati dal decreto del Ministero della Sanità 5 luglio 1975»;
  - quindi 19 m² per tre = 9 + 5 + 5 è un nostro conto, dichiarato in pagina.
- Spazio a testa: Torreggiani (Corte europea, 8/1/2013) riguardava detenuti in tre in 9 m² (3 m² a testa); la Cassazione a sezioni unite (6551/2021) dice che dai 3 m² si tolgono i mobili fissi. Nel capitolo lo spazio a testa è lordo (letti compresi) e lo dice.
- Con la spunta «solo posti usabili» San Vittore sale a 6,9 detenuti ogni 3 posti (2,8 m² a testa): è la stessa base con cui il Ministero scrive l'indice di affollamento (posti disponibili).

## Aggiornamento del 18/12/2026 (tabelle al 30/11/2026, schede al 17/12/2026)
- Aggiunti in `raw/mensili/`: 31/10/2026 (SST1527243), 30/11/2026 (SST1532433) e le pagine regionali SST1527188, SST1532430. Schede dei 4 codici riscaricate il 18/12 (dati al 17/12, personale al 30/11; le vecchie sono in `raw/schede/*_20261102.html`). Minorenni: `raw/ipm_2026/` (PDF primo semestre 2026 e «Analisi statistica» al 30/11/2026), testo in `raw/ipm_txt/`.
- Pipeline invariata: `estrai.py`, `analisi.py`, `pagina.py` (date fisse `SCARICATO_IL`, schede 17/12, personale 30/11). `analisi.py` ora legge anche l'IPM 2026 (a parte dalla serie annuale, con controllo sul PDF: pagina 23 del semestre con pymupdf, Tabella 20 pagina 22 del 30/11) e scrive `pulito/ipm_milano_2026.csv` -> `docs/carceri/data/ipm_milano_2026.csv`.
- Numeri al 30/11/2026: San Vittore 1.177 / 748 = 157; Bollate 1.625 / 1.267 = 128; Opera 1.292 / 918 = 141; Lombardia 151,1; Italia 66.063 / 51.289 = 128,8; 132 su 173 sopra 100; classifica San Vittore 39°, Opera 64°, Bollate 93°; senza condanna definitiva Lombardia 24,4%, Italia 24,0%; stranieri San Vittore 62,4%, Bollate 40,2%, Opera 36,1%.
- Schede 17/12: San Vittore 1.109 + 96 = 1.205 detenuti, 219 posti non disponibili, 228 ogni 100 posti usabili, polizia 596/858; Bollate 1.622; Opera 1.296 (13 non disponibili, 143).
- Beccaria: grafico annuale invariato (2025 = 71,8); aggiunto solo nella nota: 2026 da gennaio al 30/11, media 62,8 (provvisoria, periodo piu' corto), presenti al 30/11 = 61. Primo semestre 2026: 65,3, presenti 63 (solo nel CSV).
- La pagina non fissa piu' il cursore dei mesi a 92: l'ultimo mese e' calcolato dai dati. Il testo statico per Google (blocco `<!--statico-->`) e `condividi.png` sono stati rigenerati con `strumenti/statico.py` e `strumenti/anteprime_link.py` (solo carceri). Non rilanciati: `seo.py` (dateModified), `dopo_pubblicazione.py`.
