# Chi fa ricorso al TAR di Milano - note di lavoro (9/12/2026)

Pagina nuova (bozza): `bozze-grafici/tar-v2/index.html`, anteprima `docs/anteprima/tar/`. Dati della pagina in `bozze-grafici/tar-v2/data/` (`tar.json`, `ricorsi_mese_materia.csv`).

## Fonte
Giustizia amministrativa, portale dei dati aperti **openGA**: https://openga.giustizia-amministrativa.it/ (organizzazione "TAR Lombardia - Milano", 14 dataset). Usati:
- `tar-lombardia-milano-ricorsi-pervenuti-per-classificazione` (CSV 2017-2024, 2025, 2026): ricorsi per mese e classificazione (materia -> sottomateria). Ultimo mese: novembre 2026.
- `tar-lombardia-milano-ricorsi-pervenuti-in-materia-d-appalto` (CSV 2017-2024, 2025, 2026): una riga per ricorso e lotto, con ente appaltante, importo, luogo (dati incrociati con ANAC).
- `tar-lombardia-milano-ricorsi-pendenti-per-periodo` (CSV): pendenti a fine mese; mancano tutti i mesi del 2024.
- Per il confronto: `tar-<sede>-ricorsi-pervenuti-per-classificazione` di ogni altra sede TAR (26 sedi), stesso formato.
- Relazione del presidente del TAR Lombardia - Milano per l'inaugurazione dell'anno giudiziario 2026 (PDF, copia in `raw/documenti/`): https://www.giustizia-amministrativa.it/documents/20142/54884/Tar+Milano_Relazione+inaugurazione+anno+giudiziario+2026+Presidente+Marco+Buricelli.pdf/11cf8abb-65e7-7e97-0ec5-019ae6f85c38?t=1773662179295 . Pagine PDF 13-16 (testo: 5.278 ricorsi, carta docente) e 75 (tabella "Incidenza dei ricorsi in materia di carta docente", dati al 3/3/2026): carta docente 392 (2024), 2.364 (2025), 438 (2026 fino al 3/3); al netto: 3.062 (2024), 2.914 (2025). Pendenti al 31/12/2024: 5.760 (pag. 13, ripetuto a pag. 78).

- Competenza territoriale (per la frase "giudica per otto province"): Carta dei servizi del TAR Lombardia - Brescia, giustizia-amministrativa.it: Brescia = province di Brescia, Bergamo, Cremona, Mantova; Milano = Milano, Como, Lecco, Lodi, Monza e Brianza, Pavia, Sondrio, Varese. (Brescia e' formalmente sezione staccata del TAR Lombardia, ma nel portale openGA e' una sede a parte e cosi' e' contata nel confronto.)

## Licenza (letta il 9/12/2026)
- **Pagina del dataset su openGA**: campo "Licenza" = "Nessuna licenza indicata".
- **Metadati DCAT-AP_IT dello stesso dataset sul portale** (`/dataset/<id>.jsonld`, salvato in `raw/dataset_classif.jsonld`): ogni distribuzione ha `dct:license = https://creativecommons.org/licenses/by/4.0/`. Anche il catalogo dati.gov.it riporta CC BY 4.0.
- **Condizioni generali di utilizzo del sito giustizia-amministrativa.it** (https://www.giustizia-amministrativa.it/web/guest/condizioni-di-utilizzo, copia in `raw/condizioni.html`): uso dei contenuti ammesso per finalita' di studio e cultura, "non commerciali", garantendo l'integrita' degli elementi riprodotti e indicando la fonte.
- Conclusione: i metadati del portale dicono CC BY 4.0; per prudenza la pagina e' non commerciale e cita fonte e licenza. Il dubbio (pagina HTML senza licenza) e' scritto nei Limiti dei dati. Da confermare da Davide prima di pubblicare.
- robots.txt di openGA: `Disallow: /api/` (quindi API CKAN NON usata), `Crawl-Delay: 10` (rispettato: 10,5 s tra richieste). robots.txt di www.giustizia-amministrativa.it: risponde pagina "non trovata", nessun divieto. Nessun 403, nessun anti-robot incontrato. Nessuna registrazione.
- Confini dei comuni: `docs/hinterland/data/comuni.geojson` (ISTAT), gia' sul sito.

## Metodo
- `scripts/scarica.py <cartella tar>`: scarica le pagine dei dataset e i CSV in `raw/` (riprende da dove si e' fermato; registro in `raw/download_log.csv` con data, byte, sha256, Last-Modified). 
- `scripts/prepara.py <cartella tar> <uscita>`: legge i CSV e scrive `tar.json` e `ricorsi_mese_materia.csv`.
- `scripts/controlla.py <porta> <cartella schermate>`: controlli a 375 e 1000 px e schermate (Playwright, Edge).
- Materie: prima parte della classificazione ("STRANIERI -> PERMESSO DI SOGGIORNO" = STRANIERI); tutti gli "APPALTI ..." sommati in "Appalti pubblici"; "COMMERCIO, ARTIGIANATO" e "COMMERCIO E ARTIGIANATO" sommati.
- Appalti: il file ha 2.445 righe ma 1.852 numeri di ricorso (un ricorso ha una riga per lotto). Si conta un ricorso una volta. Ente: nome normalizzato (ARIA compare con due scritture, ecc.): 1.118 ricorsi su 1.852 hanno l'ente. Importo: il piu' alto tra le gare del ricorso (1.117 ricorsi). Luogo: comune ISTAT del luogo dell'appalto.
- Le "2.081 righe" delle schede di ricerca erano righe, non ricorsi (2017-2024): il numero vero di ricorsi nel file 2018-2026 e' 1.852. Il file appalti non ha il 2017 e nei primi anni copre meno ricorsi della classificazione per materia (2018: 219 contro 343 "appalti").

## Cose trovate
- 2025: 5.278 ricorsi (+53% sul 2024: 3.454). Insegnanti: 601 (2024), 2.453 (2025), 1.521 (2026 fino a novembre). Senza insegnanti 2025 = 2.825 e 2024 = 2.853.
- Causa del salto (fonte ufficiale): ricorsi di ottemperanza sulla carta del docente (500 euro l'anno) per insegnanti a tempo determinato che hanno vinto davanti al giudice del lavoro (Corte di giustizia UE e Cassazione) e a cui il Ministero non ha pagato. Cfr. relazione del presidente, pag. 13-16 PDF.
- Settembre 2022: 1.018 ricorsi in un mese, 857 classificati "Autorita' di regolazione per energia, reti e ambiente". Causa non verificata: non scritta nella pagina.
- Il 2022 cambia l'elenco delle materie (spariscono "Esecuzione del giudicato", "Autorizzazioni e concessioni", "Comune e provincia"...).
- Notizia ufficiale (solo titolo): "Decr. Pres. n. 18 del 2026 - Trasferimento ricorsi in materia di carta del docente" del 14/9/2026 (https://www.giustizia-amministrativa.it/web/guest/-/152174-921): non usata nella pagina perche' non ne ho letto il testo.

## Da rifare i dati
`python -I -X utf8 tar/scripts/scarica.py tar` (circa 20 minuti per il rispetto del Crawl-Delay), poi `python -I -X utf8 tar/scripts/prepara.py tar bozze-grafici/tar-v2/data`, poi `python -I -X utf8 bozze-grafici/anteprima.py tar`.
