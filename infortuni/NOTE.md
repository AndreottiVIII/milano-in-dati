# Infortuni sul lavoro (filone "infortuni")

Pagina: `docs/infortuni/` (bozza in `bozze-grafici/infortuni-v2/index.html`, anteprima `docs/anteprima/infortuni/`). Titolo: "Chi si fa male al lavoro". Creato il 1/12/2026. Tema da decidere alla pubblicazione (soldi o sicurezza).

## Domanda
Quanti infortuni sul lavoro vengono denunciati in provincia di Milano, in quali settori, a chi capitano (età, sesso, luogo di nascita, in itinere) e quanti finiscono con una morte. 2010-2025.

## Fonte
INAIL, Open data, "Infortuni sul lavoro" (https://dati.inail.it/portale/it/dataset/infortuni-sul-lavoro.html), file della Lombardia, una riga per denuncia. Licenza CC BY 4.0 (citare INAIL). Scaricati il 1/12/2026, indirizzi e impronte in `raw/fonti.csv`; gli zip stanno in `_esplorazione/dati_nuovi/inail_infortuni_2026/` (non copiati: pesano 65 MB e `raw/` non va su GitHub).
- storico 2015 (anni 2010-2014, rilevazione 31/10/2015), storico 2020 (2015-2019, 31/10/2020), storico 2021 (2020, 31/10/2021), semestrale (2021-2025, 30/04/2026), mensile (solo confronto 2025 e 2026, 30/09/2025 e 30/09/2026).
- Tabelle di decodifica INAIL (settori ATECO, decisioni sui decessi, esiti) in `_esplorazione/.../tipologiche/`.
- Non usato nella pagina, solo citato come limite: Comune di Milano, "Inail: infortuni sul lavoro denunciati dalle aziende" (ds518, CC BY, per sede legale dell'azienda; 2024: 18.695 contro 36.697 per luogo).

## Cosa misura
Denunce di infortunio avvenute nella provincia di Milano (campo "LuogoAccadimento" = 015, senza Monza e Brianza che è 108), per anno dell'infortunio. Il campo non è definito nella scheda INAIL (controllate la pagina del dataset e la pagina "strumenti"); si legge come provincia dove è avvenuto: nel file della Lombardia ci sono solo province lombarde, coerente con questa lettura, ma non è una prova. Il comune non c'è.

## Metodo (programmi in `scripts/`)
1. `01_pulisci_infortuni.py` legge gli zip, tiene le righe con luogo 015 e, per ogni anno, usa il file più recente che lo copre. Non esce nessuna riga di persona: scrive solo conteggi in `pulito/` (`cubo_milano.csv`: anno x genere x fascia d'età x luogo di nascita x in itinere x gestione x settore x esito x decesso; `mesi_giorni_milano.csv`; `controlli_milano.json`).
2. `02_prepara_pagina.py` produce `docs/infortuni/data/` (riepilogo.json e 4 csv, tutti molto sotto i 2 MB) e controlla che le somme tornino.
Per rilanciare: `python -I -X utf8 infortuni\scripts\01_pulisci_infortuni.py` poi `...02_prepara_pagina.py` (il primo impiega circa un minuto).

Definizioni: riconosciuta = esito "P"; franchigia "F" (fino a 3 giorni); negativa "N"; in istruttoria "I". Decesso denunciato = data di morte presente; decesso riconosciuto = decisione 015/016 (sul lavoro) o 017/018 (in itinere). Lavoratori = gestione I (industria e servizi) + A (agricoltura); "per conto dello Stato" (S) = studenti assicurati e alcune categorie pubbliche, senza settore. Età in fasce di 5 anni; "fino a 19" = 0-19.

## Controlli fatti (1/12/2026)
- Nessun caso ripetuto nei file (stesso IdentificativoCaso).
- Lavoratori + Stato = totale delle denunce in ogni anno; somma dei settori 2025 = 37.078; esiti P+F+N+I = totale.
- Numeri della raccolta (`_idee/raccolta_2026-12-01/lavoro_imprese_energia.md`) rifatti e uguali: 37.078 denunce nel 2025 (46.512 nel 2010), 53 denunce con decesso, 23 riconosciute (15 sul lavoro, 8 in itinere), nati all'estero 17,9% -> 28,1%, in itinere 19,9% -> 24,9%, 5.690 "per conto dello Stato". Il 55+ del raccolto (7,7% -> 18,5%) è sul totale scuola compresa; nella pagina il numero in alto è sui soli lavoratori (7,9% -> 20,2%) e il totale è nei metodi.
- Mensile: 28.427 denunce nei primi nove mesi 2026 (visto a fine settembre 2026) contro 26.596 nei primi nove mesi 2025 (visto a fine settembre 2025): +6,9%, stesso grado di assestamento.

## Limiti da ricordare
- Denuncia non è infortunio riconosciuto. Gli anni recenti hanno più casi "in istruttoria" (2.140 nel 2025, 187 nel 2010) perché visti prima: i riconosciuti del 2025 possono salire.
- Solo assicurati INAIL; niente lavoro nero.
- Settori: le serie prima del 2021 fanno salti (per esempio P/O/M, e "settore non indicato" 8.545 nel 2019 contro 3.651 nel 2021 nella gestione industria e servizi) perché i file storici classificano diversamente: la pagina confronta i settori solo dal 2021. 28% delle denunce 2025 senza settore (5.690 Stato + 4.879 non indicato).
- Covid: 2020 e 2022 hanno denunce da contagio (la sanità passa da 3.061 nel 2025 a 13.111 nel 2022 e a 8.326 nel 2020); nel file non c'è una colonna Covid: è dedotto da settori e mesi.
- Nato all'estero non è cittadinanza; non ci sono i denominatori (occupati per settore o per età in provincia): niente tassi, la pagina lo dice.
- Dati anonimi (c'è un codice dell'infortunato nel file originale, mai letto né pubblicato). Non ricostruire casi singoli.
