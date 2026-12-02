# Le comunità - note del filone

Pagina: docs/comunita/. Programmi in comunita/scripts/, dati grezzi in comunita/raw/.

## Capitolo "I permessi di soggiorno" (anteprima 1/12/2026, non ancora pubblicato)
- Programma: `scripts/permessi_soggiorno.py` (`python -I -X utf8 comunita/scripts/permessi_soggiorno.py`). Legge `raw/istat_permessi/permessi_rilasciati.csv`, copia del file ISTAT scaricato il 30/11/2026 da IstatData (dataflow 29_348_DF_DCIS_PERMSOGG1_12, tipo INFLNONEU, territorio ITC45). Scrive in docs/comunita/data/: `permessi_milano.json`, `permessi_milano_motivo_sesso.csv`, `permessi_milano_eta_2025.csv`. Controlli dentro il programma: motivi = totale, uomini + donne = totale, fasce d'età = totale 2025.
- Numeri verificati: 48.148 nuovi permessi nel 2025 (30.935 nel 2024, +55,6%; 24.507 nel 2019, +96%); 2020 = 14.222 (-42% sul 2019). Motivi 2025: famiglia 19.409, asilo e protezione 13.371, studio 7.569, lavoro 5.170, altro 2.629. Donne 22.718, uomini 25.430. Fino a 17 anni: 12.003 (25%); sotto i 30: 28.988 (60%).
- La copia ha SOLO: Milano, nuovi permessi dell'anno (flusso), sesso, motivo, fasce d'età (solo 2025). MANCANO: permessi validi al 1 gennaio, paese di cittadinanza, altre province (Roma, Napoli, Torino), popolazione per il "per abitante". Da scaricare a mano da un'altra rete (IstatData, stesso dataflow con gli altri territori e con le cittadinanze; il file `cittadinanze.csv` della copia è vuoto: "NoRecordsFound"). `c_all.csv` è sulle acquisizioni di cittadinanza in Italia (2024-2025): non usato.
- Dubbi aperti: licenza CC BY 4.0 data per la politica generale di ISTAT, non ricontrollata sul set (sito irraggiungibile); definizione ISTAT di "nuovo permesso" (rinnovi, cambi di motivo) non verificata; ITC45 = Milano, non è scritto se con Monza e Brianza; nota ISTAT sulle voci "asilo e protezione" e "altro" non presente nella copia; il picco 2022 dell'asilo coincide con l'arrivo dei profughi ucraini (ipotesi, scritta come tale nella pagina).

## Capitoli "Oltre la cittadinanza" e partenze per l'estero (anteprima 2/12/2026, non ancora pubblicati)
- Programma: `scripts/istat_origini_partenze.py` (`python -I -X utf8 comunita/scripts/istat_origini_partenze.py`). Legge in sola lettura `istat_scarico_2026-12/raw/` (DF_DCSS_MIGR_BACKG_PAR_TV_1..7_COM, DF_DCSS_POPRES_SERIES_TV_1, 28_185_DF_DCIS_MIGRAZIONI_5/6/7). Scrive `docs/comunita/data/genitori_estero.json` e `partenze_estero.json`. Controlli dentro il programma (si ferma se uno non torna).
- Le stime del censimento 2021 del comune hanno decimali: i controlli usano una tolleranza di meno di una persona e i numeri si arrotondano solo alla fine.
- Per la provincia (ITC45) le partenze non hanno un secondo file: i file _5 e _6 hanno solo l'Italia e ne confermano il totale.
