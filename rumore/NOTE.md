# Il rumore di Milano (pagina `rumore`)

Filone aperto il 30/11/2026. Bozza: `bozze-grafici/rumore-v2/index.html`; dati della pagina: `docs/rumore/data/`.
Programmi (da lanciare in ordine, con `python -I -X utf8`): `scripts/01_scarica.py` (riprende da dove si e' fermato), `scripts/02_prepara.py`.
Anteprima: `python -I -X utf8 bozze-grafici/anteprima.py rumore`.

## Fonti (tutte verificate il 30/11/2026)

1. **Regione Lombardia, Piano d'azione 2024 dell'agglomerato Milano-Monza** (IV fase, anno di riferimento 2021, decreto n. 18502 del 27/11/2024).
   Pagina ufficiale: https://www.regione.lombardia.it/ambiente-e-territorio/rumore-ed-elettromagnetismo/piano-d-azione-ex-d-lgs-194-2005-e-direttiva-2002-49-ce-del-macroagglomerato-milano-monza
   PDF in `_esplorazione/dati_nuovi/rumore_agglomerato_milano_monza/piano_azione_00045.pdf` (copiato in `raw/regione/`).
   Licenza: nessuna scritta, documento pubblico, da citare. Tabelle 10-15 (pagine 24-25): abitanti per fascia di 5 dB, Lden e Lnight, per strade, strade principali, industria, ferrovie, aeroporto, tutte le sorgenti. Estratte dal testo con pypdf; ogni tabella somma a 2.312.197 abitanti (controllo nel programma).
2. **EEA**, figura "Estimated percentage of inhabitants within urban areas exposed to unhealthy road traffic noise levels, based on END thresholds, in 2022" (3/10/2025): il "Map-package.zip" contiene `FIG2-287892-TERM005-v2-Data.xlsx`, foglio "Map Data": 437 agglomerati con persone per fascia di Lden (solo rumore stradale, 55-59 ... >=75). Riuso: "EEA standard re-use policy" (libero, citando la fonte). Il dato di Milan-Monza e' uguale al totale strade del Piano (1.003.311 sopra 55 dB): controllo nel programma.
   Pagina: https://www.eea.europa.eu/en/analysis/indicators/exposure-of-europe-population-to-noise/estimated-percentage-of-inhabitants-within
3. **Comune di Milano, Classificazione acustica** approvata con D.C.C. n. 29 del 14/04/2025, CC BY 4.0. Servizio ArcGIS `gisportal.comune.milano.it/server/rest/services/D_Verde_ambiente/Classificazione_Acustica_2025_Tavola/MapServer/5` (8.828 poligoni, classi I-VI, copre il 100% della citta'). Incrociato con i 88 NIL (`docs/alberi/data/nil.geojson`) in EPSG:32632.
4. **Comune di Milano, ds1678** "Valori rilevati per i principali inquinanti acustici" (CC BY, da Milano Statistica): controlli e superamenti per sorgente, 2012-2024 (manca il 2023).
5. **OMS**: tabella "Safe listening" (6/3/2026) per la scala dei decibel; soglie "Environmental noise guidelines for the European Region" (2018): strade 53 dB Lden e 45 dB Lnight.
6. Limiti di legge per classe (DPCM 14/11/1997): scritti a mano nella pagina (I 50/40, II 55/45, III 60/50, IV 65/55, V 70/60, VI 70/70). Non verificati su un testo scaricato in questa sessione.

## Cosa NON c'e' e perche'
- **EEA, dati per agglomerato su Datahub/discodata e archivio sdi.eea.europa.eu**: il 30/11 `sdi.eea.europa.eu` non risponde (timeout di connessione, provato due volte), `discodata.eea.europa.eu` risponde 502 (provato tre volte). Non aggirato. Per il confronto tra citta' si e' usato il file della figura EEA (solo strade, Lden >= 55), che e' sul sito normale www.eea.europa.eu. Manca quindi il confronto per tutte le sorgenti e per la notte. Da riprovare piu' avanti per Lnight e altre sorgenti.
- **2017 per fascia**: il Piano riporta del 2017 solo le due percentuali (55% Lden>55, 46% Lnight>50). Le persone per fascia del 2017 non sono in nessun file trovato. Il grafico 2017-2021 e' quindi solo su quelle due quote. Se si trovasse il Piano d'azione 2018 (III fase) o i dati EEA 2017 dell'agglomerato, si potrebbe fare il confronto per fascia.
- **Linate/SEA**: il bollettino `indici_acustici_linate_M_marzo2026.pdf` (gennaio-marzo 2026, 6 postazioni a Segrate, San Donato, San Giuliano; nessuna dentro Milano) e' leggibile, ma la licenza non e' scritta: citato nei limiti, non riprodotto.
- **Mappa del rumore per quartiere**: il Comune non pubblica la mappa acustica strategica come dato aperto (resta l'Azione 5 di `_idee/DATI_NUOVI_2026-11-30.md`). Al suo posto la classificazione acustica 2025, che e' un limite di legge per zona, non una misura: detto chiaramente nella pagina.

## Controlli fatti e errori trovati
- Le percentuali del Piano (47,6% e 38,4%) coincidono con quelle calcolate dalle tabelle.
- **Errore nel testo del Piano** (pagina 26): "soglie raccomandate a livello internazionale, 65 dB di Lden e 55 dB di Lnight: 17% e 10,6%". Dalle tabelle Lden >= 65 e' il 17,0% (giusto), ma Lnight >= 55 e' il 23,0%; il 10,6% e' Lnight >= 60. La pagina usa i numeri calcolati.
- Il Piano dice (par. 1.3 e 6.6) che per il *piano d'azione* si e' usato il traffico senza restrizioni Covid, ma le tabelle del cap. 7 (qui usate) vengono dalla mappatura 2021, quindi con il traffico ridotto; il Piano stesso (pag. 26) cita tra i fattori "la riduzione dei flussi di traffico che si e' registrata nell'anno 2021". Il calo 2017-2021 e' quindi in parte effetto Covid, e la pagina lo dice.
- ds1678: nel 2022 la riga "Attivita' produttive, controlli" vale 65 (era 0-7 negli anni prima e 4 nel 2024), probabilmente un errore di inserimento; non e' usata (la pagina mostra solo le attivita' di servizio). Dal 2022 le categorie di sorgente sono cambiate.
- Nel file EEA 8 agglomerati non hanno dati sul rumore stradale e sono stati saltati; 4 grandi (Budapest, Barcellona, Sofia, Lille) sono "gap-filled" (stimati) dall'EEA e Milano non lo e'. Per le righe con fonte "RN3" (senza "update_241118") si e' scritto "dato meno recente": e' un'interpretazione della sigla, non scritta nei metadati.
- Edifici sensibili (non in pagina): sopra 55 dB di Lden ci sono 2.902 scuole su 9.230 (31%) e 821 edifici ospedalieri su 3.336 (25%) (Piano, tabella 17). Possibile numero per un aggiornamento.

## Da fare alla pubblicazione (lo fa il coordinatore)
- tema "clima" in `docs/temi.json`, voce nel menu (`docs/menu.js`) e in `docs/elenco/`; numero di punta e descrizione breve per l'elenco.
- Immagine `condividi.png`, blocchi SEO/condividi/statico/riserva dei programmi in `strumenti/`.
- Nel footer c'e' gia' il link ai programmi del repository.
