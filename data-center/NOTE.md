# I data center attorno a Milano (bozza del 9/12/2026)

Pagina nuova, solo bozza: `bozze-grafici/data-center-v2/index.html`, anteprima in `docs/anteprima/data-center/`. Non esiste `docs/data-center/`. Nessun commit, nessuna pubblicazione.

## Fonte e licenza

- **Politecnico di Milano**, progetto ProdAction (CRAFT e DAStU). Franchina A., Mattioli C., Morello E., "Data Centers in Milan metropolitan City", Zenodo, versione 1.0, pubblicata il 25/5/2026. DOI 10.5281/zenodo.20377445. Pagina: https://zenodo.org/records/20377445
- **Licenza: Creative Commons Attribution 4.0 International (CC BY 4.0)**, confermata il 9/12/2026 sulla pagina del record su zenodo.org (campo "Rights / License"), non solo su dati.gov.it. Copyright indicato: Franchina, Mattioli, Morello, progetto ProdAction, 2026.
- File: `DC_Milan_.xlsx`, 20.339 byte, md5 85632ddbf0e3fa75e9917b4864c94e54, scaricato il 9/12/2026 da `https://zenodo.org/records/20377445/files/DC_Milan_.xlsx?download=1` (in `raw/`). Il record dice "status updated at May 2026".
- Articolo collegato (non letto: il sito della rivista non ha risposto): Contesti 2 (2025), pp. 168-191, DOI 10.36253/contest-16787.
- robots.txt di Zenodo letto prima dello scarico: pausa di 10 secondi tra le richieste (rispettata), `/api` vietato salvo `/api/records/*/files`. **Una sola richiesta** ai metadati è andata per errore su `/api/records/20377445` (percorso vietato dal robots.txt per i programmi); non è stata ripetuta e i metadati letti sono stati poi riconfermati sulla pagina HTML del record. Il file vero è stato scaricato dal percorso permesso.
- **Terna** (corrente della provincia di Milano, 2025: 16.121,7 GWh): già nel sito, pagina `docs/consumi/`, Download center di Terna, licenza non indicata, solo somma annua con citazione. Non è stato scaricato niente di nuovo.
- **Richieste di collegamento ai data center**: Terna, Lightbox, "Data center e futuro: la sfida energetica che accende l'Italia", 8/8/2025, dati al 30/6/2025: oltre 300 iniziative, oltre 50 GW, in tutta Italia. https://lightbox.terna.it/it/insight/data-center-rete-trasmissione . Citate solo come frase (con il limite che sono richieste e non impianti). La dashboard di Terna sulle connessioni (Econnextion) parla di impianti da fonti rinnovabili e non ha licenza né dati scaricabili sui data center: non usata.
- **ISTAT**: residenti al 1/1/2026 e confini dei comuni, già nel sito (`docs/hinterland/data/comuni.csv`, `comuni.geojson`), CC BY 4.0.

## Cosa c'è nell'elenco

67 righe (una per sito), 31 comuni. Stato: 33 attivi, 10 in costruzione, 23 in progetto (le "proposte" sono unite ai progetti), 1 senza stato (MIX Data Center, via Caldera 21, Milano). Fasce di potenza: 0-26 (26 siti), 27-41 (10), 42-99 (6), 100-179 (3), 180-300 (3), "n.a." (19). Milano 18 siti (16 in funzione, 1 progetto, 1 senza stato), Settimo Milanese 13.

## Metodo

- `scripts/prepara.py <radice>` legge `raw/DC_Milan_.xlsx` e i file già nel sito e scrive `bozze-grafici/data-center-v2/data/siti.json`, `comuni_mappa.json` (confini dei 133 comuni della città metropolitana, proiezione piana, con abitanti) e `contesto.json` (Terna 2025). Controlla che i numeri tornino con la scheda della ricerca (67 siti, 33/10/23, Milano 18, Settimo 13); si può rilanciare in ogni momento.
- Somme di potenza: per i siti con fascia, "minimo" = somma dei limiti bassi, "massimo" = somma dei limiti alti. In funzione 69-634 MW (21 siti con fascia su 33), in costruzione 177-408 MW (10 su 10), in progetto 1.116-2.075 MW (17 su 23), tutti 1.362-3.117 MW (48 su 67).
- Energia: MW per 8.760 ore (per la frazione scelta con il cursore), diviso 1.000 = GWh. Confronto con i 16.122 GWh della provincia: 74%-169% a piena potenza. È un tetto, non un consumo.
- Mappa: pallini sparsi attorno al centro del comune (nessuna coordinata nell'elenco), allontanati con un piccolo calcolo che li tiene vicini al comune.
- `scripts/schermate.py <radice> <porta>` controlla 375 e 1000 px (errori, scorrimento laterale, testi sotto 12 px, etichette sovrapposte, numeri cliccabili) e scatta le schermate in `bozze-grafici/data-center-v2/screenshot/`. `scripts/prova_interazioni.py` prova cursore, menu dei comuni e tocco.

## Limiti (anche nella pagina)

Elenco di ricerca, non registro ufficiale. Un sito è una riga: può essere più edifici (es. "ML10 - ML11", "DC11-DC12-D14-DC15"). Fascia di potenza nominale, mancante per 19 siti. Potenza non è energia. Nessuna coordinata. Terna conta la provincia intera e già comprende i data center in funzione.

## Dubbi aperti

- Cosa misura esattamente "MW (range)" (potenza elettrica per l'IT o per tutto l'impianto) non è scritto nel record; l'articolo di Contesti non è stato raggiungibile. La pagina dice "potenza nominale" come da record.
- Il cursore parte da 50% (esempio, non un dato): la pagina dice che nessun dato pubblico indica quanta potenza usino davvero e che il 100% è un tetto teorico. Il sesto numero grande è +1.293 MW (minimo dei siti in costruzione e in progetto con fascia).
