"""
overrides.py - correzioni a mano (nome pulito, tipo persona/ente) decise guardando i risultati.
Chiavi: (anno, nome ripulito della pagina) -> nome corretto ; nome in MAIUSCOLO -> 'persona'/'ente'.
"""
# nomi sulle pagine con residui del modello di impaginazione (es. "Marioe" per "Mario")
NOME_FIX = {
    (2011, "Stefano Colli Lanzime"): "Stefano Colli Lanzi",
    (2015, "Associazione Alfabeti Onluse"): "Associazione Alfabeti Onlus",
    (2016, "Linea d’Ombra – Trasmissione televisiva di Telenovae"): "Linea d’Ombra – Trasmissione televisiva di Telenova",
    (2016, "Unità Reati Predatori della Polizia Locale di Milanoe"): "Unità Reati Predatori della Polizia Locale di Milano",
    (2016, "Lavezzi Marioe"): "Lavezzi Mario",
    (2018, "Claudio Sadlerl"): "Claudio Sadler",
    (2012, "Associazione AUSER 18 BAGGIO Onlu"): "Associazione AUSER 18 BAGGIO Onlus",
    (2014, "IAZIENDA VERGANI SRL"): "AZIENDA VERGANI SRL",
    (2010, "ALDO, GIOVANNI E GIACOMO"): "Aldo, Giovanni e Giacomo",
    (2016, "Pagliano Maurizio Maria"): "Maurizio Maria Pagliano",
    (2016, "Veronese Zucchi Livia"): "Livia Veronese Zucchi",
    (2016, "Hutter Paolo Jontof e Oddi Paolo"): "Paolo Jontof Hutter e Paolo Oddi",
}
PDF_NOME_FIX = {
    "ALD, GIOVANNI e GIACOMO": "Aldo, Giovanni e Giacomo",
    "ASS. MEUROTHON Onlus": "ASS. NEUROTHON Onlus",
}
TIPO_OVERRIDE = {
    "ANGELO VESCOVI": "persona",
    "AL DELMI FAWZI": "persona",
    "MOGOL": "persona",
    "ALD, GIOVANNI e GIACOMO": "persona",
    "ALDO, GIOVANNI E GIACOMO": "persona",
    "MILLY": "persona",
    "KLOS MIECZYSLAW": "persona",
    "LEVI PISETZKY": "persona",
    "INCISA DELLA ROCCHETTA": "persona",
    "BRENNI GALIMBERTI": "persona",
}

# abbinamenti PDF <-> pagina decisi a mano (anno, nome nel PDF) -> nome nella pagina (campo 'nome' gia' ripulito)
MATCH_FORCE = {
    (2007, "ASS. MEUROTHON Onlus"): "Associazione Neurothon",
    (2007, "SCUOLE DELLA COMUNITA' EBRAICA DI MILANO"): "Scuole ebraiche milanesi",
    (2007, "FOOTBALL CLUB INTERNAZIONALE"): "Internazionale F.c.",
    (2009, "IL BERSAGLIERE Associazione Sportiva di Pesca Dilettantistica e di Volontariato"): "Il Bersagliere A.S.D.V.",
    (2010, "ASS. \"LA CITTA' DEL SOLE - AMICI DELPARCO TROTTER\" Onlus"): "Associazione “La Città del SoleAmici del Parco Trotter” Onlus",
    (2010, "ASS. PAPA' SEPARATI LOMBARDIA Onlus"): "Associazione PapàSeparatiLombardia Onlus",
    (2010, "JANKOVIC dott. Momcilo"): "Momcilo Jancovic",
}

TIPO_OVERRIDE.update({
    "TORRIANI & C. S.P.A.": "ente", "BUSTO ARSIZIO (CITTÀ)": "ente", "E.S.P.A.M. (ENTE SC.PROF.ACC.MASCHILE)": "ente",
    "EL SALVADANE' (SOC.BENEFICA)": "ente", "PFEIFFER FOUNDATION DI NEW YORK": "ente", "VITTORE GIANNI (MAGLIFICIO)": "ente",
    "L.E.D.H.A. (LEGA PER LA DIFESA DIRITTI DEGLI HANDICAPPATI)": "ente", "KRIZIA (MARIUCCIA MANDELLI)": "ente",
    "TURATI LOMBARDI & C.": "ente", "MANI TESE '76": "ente", "CURTI FONDERIA (ART.BRONZO)": "ente",
    "SPERLING & KUPFER EDITORI": "ente", "F.I.P.S. - SEZ. MILANESE": "ente",
    "ORARIO CONTINUATO (PROGRAMMA TELEVISIVO DI TELELOMBARDIA)": "ente", "M.A.F. - FONDERIA D'ARTE": "ente",
    "MILANO 19": "ente", "CARDIOCHIRURGIA \"A. DE GASPERIS\" DELL'OSPEDALE": "ente",
})
# sesso deciso a mano per nomi non deducibili (conoscenza generale: segnalato in nota)
SESSO_OVERRIDE = {
    "MILLY": "F", "LEVI PISETZKY": "F", "KLOS MIECZYSLAW": "M", "STEINER ALBE": "M", "PASCHINI REDENTORE": "M",
    "GINO & MICHELE - MICHELE MOZZATI E GINO VIGNALI": "coppia_gruppo",
}

PDF_NOME_FIX.update({
    "MARINO Padre dei Frati Cappuccini": "MARINO Padre",
    "PAVAROTTI alla Famiglia": "FAMIGLIA PAVAROTTI",
    "VALERIO -Sig.a Lucia": "VALERIO Sig.a Lucia",
})
TIPO_OVERRIDE.update({
    "FAMIGLIA PAVAROTTI": "ente", "PICCOLO COTTOLENGO DON ORIONE": "ente", "CELIM MILANO": "ente",
    "AMMINISTRAZIONE DELLE II.PP.A.B. EX E.C.A.": "ente",
    "APPARATO DIGERENTE E FEGATO DELL'ISTITUTO NAZ.LE TUMORI DI MILANO": "ente",
})

# Voci presenti SOLO su Wikipedia (non nell'elenco ufficiale del Comune ne' nelle pagine): aggiunte con fonte "wikipedia".
# (anno, categoria, nome, tipo, sesso, ambito, imprenditore, religioso, nota)
WP_AGGIUNTE = [
    (1946, "altro", "C.L.N. Cittadino", "ente", "", "politica_istituzioni", 0, 0, "attestato straordinario conferito dal CLN"),
    (1946, "altro", "Dipendenti Comunali", "ente", "", "politica_istituzioni", 0, 0, "attestato straordinario conferito dal CLN"),
    (1948, "medaglia_oro", "Fortunato Beati", "persona", "M", "", "", 0, ""),
    (1948, "medaglia_oro", "Giulio Garbelli", "persona", "M", "", "", 0, "in Wikipedia compare sia nel 1947 sia nel 1948"),
    (1948, "medaglia_oro", "Luigi Pescalli", "persona", "M", "", "", 0, ""),
    (1949, "medaglia_oro", "Gian Luigi Dones", "persona", "M", "", "", 0, ""),
    (1969, "medaglia_oro", "Francesco Aramu", "persona", "M", "arte_design_moda", "", 0, "pittore (Wikipedia); Wikipedia segnala che non risulta dall'elenco del Comune"),
    (1970, "medaglia_oro", "Luisa Bartolucci", "persona", "F", "scuola_educazione", "", 0, "docente (Wikipedia); Wikipedia segnala che non risulta dall'elenco del Comune"),
    (1972, "medaglia_oro", "Emilio Formenti", "persona", "M", "arte_design_moda", "", 0, "pittore (Wikipedia); non risulta dall'elenco del Comune secondo Wikipedia"),
    (1972, "medaglia_oro", "Vittorio Zironi", "persona", "M", "impresa_lavoro", "", 0, "artigiano (Wikipedia); non risulta dall'elenco del Comune secondo Wikipedia"),
    (1972, "medaglia_memoria", "Luigi Bosatelli", "persona", "M", "altro", "", 0, "partigiano morto nella battaglia di Fabbrico (Wikipedia)"),
    (1973, "attestato", "Luigi Quaglia", "persona", "M", "arte_design_moda", "", 0, "artista orafo (Wikipedia)"),
    (1974, "medaglia_oro", "Ghitta Hussar", "persona", "F", "arte_design_moda", "", 0, "pittrice, critica d'arte e giornalista (Wikipedia)"),
    (1975, "medaglia_oro", "Giovanni Carmelo Sciuto", "persona", "M", "arte_design_moda", "", 0, "pittore, in arte Montevago (Wikipedia)"),
    (1979, "medaglia_oro", "Carlo Tedeschi", "persona", "M", "arte_design_moda", "", 0, "artista per la pace (Wikipedia)"),
    (1979, "medaglia_oro", "Rosario Lucchetta", "persona", "M", "impresa_lavoro", "", 0, "banchiere (Wikipedia)"),
    (1979, "medaglia_oro", "Unione Nazionale Accademia Scuola Acconciatori Signora", "ente", "", "impresa_lavoro", "", 0, ""),
    (1980, "medaglia_oro", "Domenico Ursillo", "persona", "M", "arte_design_moda", "", 0, "pittore paesaggista (Wikipedia)"),
    (1980, "medaglia_oro", "Luisa La Porta", "persona", "F", "impresa_lavoro", 1, 0, "imprenditrice (Wikipedia)"),
    (1983, "medaglia_oro", "Alberto Cavallari", "persona", "M", "informazione_giornalismo", 0, 0, "giornalista (conoscenza generale)"),
    (1983, "medaglia_oro", "Gaetano Scarafia", "persona", "M", "sicurezza_soccorso", 0, 0, "generale, capo di stato maggiore della I Regione Aerea (Wikipedia)"),
    (1983, "medaglia_oro", "Camillo Gabriele Fedele", "persona", "M", "sicurezza_soccorso", 0, 0, "Polizia Penitenziaria (Wikipedia)"),
    (1984, "medaglia_oro", "Eugenio Mantegani", "persona", "M", "", "", 0, ""),
    (1985, "medaglia_oro", "A.C. Garibaldina 1932", "ente", "", "sport", 0, 0, "societa' calcistica milanese (Wikipedia)"),
    (1985, "medaglia_oro", "Alfredo Gianbattista Sozzi", "persona", "M", "", "", 0, ""),
    (1985, "medaglia_oro", "Emilio Giuseppe Dossena", "persona", "M", "", "", 0, ""),
    (1988, "medaglia_oro", "Amos Pirovano", "persona", "M", "", "", 0, ""),
    (1988, "medaglia_oro", "Angelo Mandelli", "persona", "M", "", "", 0, ""),
    (1988, "medaglia_oro", "Massimo Polistina", "persona", "M", "", "", 0, ""),
    (1990, "medaglia_oro", "Coro Croz Corona", "ente", "", "cultura_spettacolo", 0, 0, ""),
    (2003, "medaglia_oro", "Giuseppe Colombo", "persona", "M", "religione", 0, 1, "monsignore, teologo (Wikipedia)"),
    (2005, "attestato", "Javier Zanetti", "persona", "M", "sport", 0, 0, "calciatore (conoscenza generale)"),
    (2016, "medaglia_oro", "Giorgio Cosmacini", "persona", "M", "scienza_universita", 0, 0, "storico della medicina (conoscenza generale); l'elenco ufficiale 2016 trovato ha un nome in meno"),
    (2019, "attestato", "Associazione Ciclochard", "ente", "", "volontariato_sociale", 0, 0, ""),
]
