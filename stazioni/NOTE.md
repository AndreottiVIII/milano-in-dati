# Stazioni dei treni di Milano (filone "stazioni")

Pagina: `docs/stazioni/` (bozza in `bozze-grafici/stazioni-v2/index.html`, anteprima `docs/anteprima/stazioni/`). Tema previsto: "muoversi". Creato il 30/11/2026.

## Domanda
Chi è tornato a prendere il treno dopo il Covid e chi no: saliti per stazione nelle stazioni ferroviarie del comune di Milano, 2015-2025.

## Fonte (tutte CC0 salvo le coordinate)
Regione Lombardia, dati misurati da Trenord, portale dati.lombardia.it. Scaricate il 30/11/2026 (copie in `raw/`, prese da `_esplorazione/dati_nuovi/freq_stazioni_sfr` e `freq_linee_sfr`).
- `m2u2-frtq` "Flussi Stazioni Ferroviarie", 2015-2023, ultimo aggiornamento 30/10/2024. https://www.dati.lombardia.it/d/m2u2-frtq
- `ut63-s688` "Frequentazione delle stazioni del servizio ferroviario regionale", 2024-2025, aggiornata 2/2/2026. https://www.dati.lombardia.it/d/ut63-s688
- `dpns-ehdj` "Dati di frequentazione delle linee del servizio ferroviario regionale", 2024-2025, aggiornata 2/2/2026. https://www.dati.lombardia.it/d/dpns-ehdj
- Coordinate: `3z4k-mxz9` "Orario Ferroviario Regionale GTFS" (Trenord), CC BY 4.0 (fermate nel comune di Milano in `raw/gtfs_trenord_fermate_milano.csv`). Porta Genova non è nell'orario Trenord: si usa la fermata M2 omonima (ATM/AMAT, GTFS, CC BY) presa da `raw/riepilogo_metro_copia.json` (copia di `docs/metro/data/riepilogo.json`).
- Passeggeri del metrò (confronto): `docs/metro/data/riepilogo.json` (AMAT Report della Mobilità 2024 per il 2016-2024; 2025 da fonte secondaria non verificata). Pendolari 2021 (490.000): `docs/pendolari/data/riepilogo.json`.
- Quartieri sulla mappa: `docs/antenne/data/nil.geojson` (letto dalla pagina, non copiato).

## Cosa misura
`saliti24h` = persone che salgono su un treno nella stazione nelle 24 ore, in un "giorno medio" del periodo di rilevazione (feriale = media lunedì-venerdì; sabato; festivo). La scheda dice che i discesi sono "statisticamente pari ai saliti". Arrotondati a 10. Il metodo di conteggio non è scritto nelle schede. Ogni salita è un conto: chi cambia treno in stazione si conta due volte, chi passa senza salire (passante) non si conta. `saliti7_9`/`discesi7_9` = solo fascia 7-9.
- 2015-2022: solo novembre (feriale). 2023: novembre e luglio (feriale). 2024-2025: maggio, luglio, novembre; feriale, sabato, festivo.
- La pagina usa SEMPRE novembre feriale, per confrontare anni uguali.

## Metodo (`scripts/01_pulisci_stazioni.py`)
1. Legge i due file Lombardia, tiene `comune` = Milano (25 stazioni, 685 righe). Nomi unificati con un dizionario (8 stazioni hanno nomi diversi nelle due schede: Cadorna, Bovisa, Bruzzano, Domodossola, Porta Venezia, Porta Garibaldi Passante, Porta Vittoria, San Cristoforo). Tipo giorno ("Fer", "FER", "Feriale") e mese dalla colonna `campagna`. Controlla che non ci siano duplicati (stazione, anno, mese, tipo giorno).
2. Totali e confronti 2019-2025 su 24 stazioni (Tibaldi Bocconi compare solo dal 2024 e resta fuori). Variazione = saliti 2025 / saliti 2019 - 1.
3. Gruppi di linee dalla `linea_fisica` della scheda: Passante (8), Ferrovie Nord (6, "Milano Nord ..."), Altre linee (10).
4. Mappa: Porta Garibaldi superficie + Passante = un cerchio (stazioni a pochi metri); nei grafici restano separate.
5. Treni vs metrò: indice 2019 = 100, 2016-2025. Linee S1-S13 (senza S10): viaggiatori feriali di novembre 2024 e 2025.
6. Scrive `pulito/stazioni_milano_pulito.csv` e, in `docs/stazioni/data/`: `riepilogo.json` (tutti i numeri della pagina), `stazioni_novembre_feriale_2015_2025.csv`, `stazioni_2019_2025.csv`, `treni_e_metro_indice.csv`, `linee_s_2024_2025.csv` (separatore `;`, punto decimale). Nessun file sopra 2 MB (il più grande è 21 KB).
Lancio: `python -I -X utf8 stazioni/scripts/01_pulisci_stazioni.py` (rifà tutto da zero).

## Risultati verificati
- Cadorna novembre feriale: 48.360 (2019), 10.500 (2020), 35.190 (2025): -27,2%. Coincide con la pagina Metro.
- Somma 24 stazioni: 339.250 (2019), 75.100 (2020), 214.110 (2021), 269.710 (2022), 261.760 (2023), 276.940 (2024), 276.440 (2025): -18,5% sul 2019; dal 2024 piatto.
- Metrò (passeggeri anno, indice 2019 = 100): 91,6 nel 2025; treni 81,5.
- Solo 4 stazioni su 24 sopra il 2019: Affori +8,5%, Forlanini +12,6%, Quarto Oggiaro +30,5%, San Cristoforo +80%. Tutte a più di 3 km dal Duomo.
- Gruppi: Passante -21,4%, Ferrovie Nord -21,1%, Altre linee -15,0%.
- Treni che fermano al giorno nelle 24 stazioni: 6.802 (2019), 7.321 (2025): il servizio non è calato.
- S8 (Lecco-Porta Garibaldi) +21,7% (42.400 → 51.600), la linea che cresce di più tra le S con oltre 10.000 viaggiatori nel 2024. S12 da 21 a 60 corse: cambio di servizio, non confrontabile.
- Prova: legame tra "scesi per salito al mattino 2019" e ripresa 2025/2019: Pearson -0,10, Spearman -0,21 (n = 24): debole. Non regge la tesi "le stazioni da ufficio non sono tornate".

## Limiti da tenere presenti
- Il mese conta: novembre ha +4,7% (2024) e +6,9% (2025) di saliti rispetto a maggio sulle stesse stazioni. Centrale: 36.110 a maggio 2025 contro 29.800 a novembre 2025 (maggio 2025 sarebbe sopra il novembre 2019). Le differenze di pochi punti tra stazioni sono rumore.
- Nov 2020 = periodo con restrizioni; il metrò 2020 è la media di un anno: i 2020 dei due indici non si confrontano. Il Covid ha la pagina `anno-covid`.
- Metrò 2025 non verificato; la rete è cresciuta (M4, 21 stazioni).
- Linee: solo 2024-2025, viaggiatori dell'intera linea (anche fuori Milano): nessun confronto con il 2019.
- Coordinate della scheda: nelle colonne point_x/point_y mancano cifre (Certosa 0.91..., Rogoredo 4.54..., Bovisa, Romolo, Porta Romana) e Tibaldi Bocconi è a 0; la colonna location è giusta tranne Romolo (a 700 m). Usate quelle dell'orario Trenord.
- Stazioni fuori comune (Rho, Sesto, San Donato...) non ci sono.

## Per la pubblicazione
- Copiare `bozze-grafici/stazioni-v2/index.html` in `docs/stazioni/index.html`.
- Aggiungere la sezione in `docs/menu.js` (SEZIONI) e in `docs/index.html`; in `docs/temi.json` tema "muoversi", numero di punta: -27% a Cadorna (o -18% sul totale).
- Poi i giri soliti: statico, seo/condividi, riserva spazio, html-validate, Lighthouse, riga nel JOURNAL.
- Per l'anteprima online servono nel commit anche `docs/stazioni/data/` e `docs/anteprima/stazioni/`.
