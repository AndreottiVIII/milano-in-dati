"""Milano dopo il 2019: accostamenti con 2019 = 100.
FONTE: solo file gia' pubblicati in docs/<pagina>/data/ (nessun dato nuovo, nessuna ricerca online).
METODO: per ogni indicatore si legge la serie annuale dalla pagina da cui viene, si divide ogni anno per il 2019
        e si confronta l'ultimo anno disponibile con il 2019. Non si calcola nessun legame tra le serie:
        sono accostamenti (cose successe negli stessi anni), non cause.
USCITE: docs/dopo-il-2019/data/ (file della pagina) e dopo-il-2019/pulito/ (tabella lunga per anno).
RIPARTENZA: veloce, rifa' tutto da zero a ogni lancio.
Lancio: python -I -X utf8 dopo-il-2019/scripts/01_costruisci.py
"""
import csv as _csv
import datetime
import json
import os
import sys

import pandas as pd

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # .../milano-in-dati/dopo-il-2019
ROOT = os.path.dirname(BASE)                                          # .../milano-in-dati
DOCS = os.path.join(ROOT, 'docs')
OUT = os.path.join(DOCS, 'dopo-il-2019', 'data')
PUL = os.path.join(BASE, 'pulito')
for d in (OUT, PUL):
    os.makedirs(d, exist_ok=True)

BASE_ANNO = 2019
DAL = 2015            # le serie si tengono dal 2015 (contesto per il campo "scegli un indicatore")


# ---------------------------------------------------------------- lettura dei file delle pagine
def leggi(pagina, file, **kw):
    p = os.path.join(DOCS, pagina, 'data', file)
    with open(p, encoding='utf-8-sig') as f:
        t = f.readline()
    sep = ';' if t.count(';') > t.count(',') else ','
    return pd.read_csv(p, sep=sep, encoding='utf-8-sig', **kw)


def leggi_json(pagina, file):
    with open(os.path.join(DOCS, pagina, 'data', file), encoding='utf-8-sig') as f:
        return json.load(f)


def serie(s):
    """Serie pandas -> dict anno -> valore, solo dal DAL, senza vuoti."""
    s = pd.Series(s).dropna().astype(float)
    s.index = s.index.astype(int)
    s = s[~s.index.duplicated()].sort_index()
    return {int(a): float(v) for a, v in s.items() if a >= DAL}


def da_colonna(pagina, file, colonna, anno='anno', filtro=None, scala=1.0):
    d = leggi(pagina, file)
    if filtro:
        d = d.query(filtro)
    return serie(d.set_index(anno)[colonna] * scala)


# ---------------------------------------------------------------- le serie
def s_metro_passeggeri():
    return da_colonna('metro', 'rete_km_passeggeri.csv', 'passeggeri_mln')


def s_metro_km():
    return da_colonna('metro', 'rete_km_passeggeri.csv', 'km')


def s_treni():
    return da_colonna('stazioni', 'treni_e_metro_indice.csv', 'treni_saliti_24_stazioni_nov_feriale')


def s_area_c():
    A = leggi_json('area-c', 'tabelle.json')['anno']
    return serie({r['anno']: r['lavorativi_sett_nov'] for r in A})


def s_auto():
    return da_colonna('auto', 'serie_milano_comune.csv', 'autovetture')


def s_aeroporti():
    d = leggi('aeroporti', 'annuale_tre_aeroporti.csv').pivot_table(index='anno', columns='aeroporto', values='passeggeri')
    return serie(d.dropna().sum(axis=1) / 1e6)


def s_sharing():
    return da_colonna('sharing', 'noleggi_giorno.csv', 'totale')


def s_bikemi():
    return da_colonna('bici', 'bikemi_serie.csv', 'noleggi_giorno_sb')


def s_incidenti():
    return da_colonna('incroci', 'serie_annuale.csv', 'incidenti')


def s_biglietti():
    d = leggi('bilancio-comune', 'voci_concrete.csv')
    d = d[d.voce == 'Trasporto pubblico locale - proventi da tariffe'].set_index('anno')
    return serie(d.importo_euro_2025 / 1e6)


def _prezzi():
    d = leggi('prezzi-case', 'serie_citta.csv')
    d = d[d.tipologia == 'Abitazioni civili'].copy()
    d['anno'] = d.semestre.str[:4].astype(int)
    n = d.groupby('anno').size()
    g = d.groupby('anno').mean(numeric_only=True)
    return g[n == 2]            # solo anni con i due semestri


def s_prezzi():
    return serie(_prezzi().prezzo_mediano_euro2025_m2)


def s_affitti():
    return serie(_prezzi().affitto_mediano_euro2025_m2_mese)


def s_compravendite():
    d = leggi('prezzi-case', 'compravendite_milano.csv')
    n = d.groupby('anno').size()
    g = d.groupby('anno').ntn_capoluogo.sum()
    return serie(g[n == 4])


def s_turisti():
    d = leggi('turisti', 'serie_totale.csv')
    d = d[d.serie == 'nuova'].set_index('anno')
    return serie(d.presenze_totale / 1e6)


def s_notti_extra():
    return serie(leggi('affitti-brevi', 'notti_alberghi_extra.csv').set_index('anno').presenze_extra_alberghiere / 1e6)


def s_notti_alberghi():
    return serie(leggi('affitti-brevi', 'notti_alberghi_extra.csv').set_index('anno').presenze_alberghi / 1e6)


def s_aler():
    return da_colonna('case-popolari', 'aler_vuoti_serie_2018_2025.csv', 'vuoti_totali_armonizzati')


def s_residenti():
    return da_colonna('eta', 'citta_eta_centenari.csv', 'residenti')


def s_nati():
    return da_colonna('nascite', 'citta_anno.csv', 'nati_residenti')


def s_morti():
    return da_colonna('morti', 'milano_composizione_per_anno.csv', 'morti')


def s_centenari():
    d = leggi('eta', 'citta_eta_centenari.csv').set_index('anno')
    return serie(d.centenari_donne + d.centenari_uomini)


def s_universitari():
    d = leggi('universita', 'iscritti_milano_italia.csv')
    d['anno'] = d.anno_accademico.str[:4].astype(int)
    return serie(d.set_index('anno').milano)


def s_infanzia():
    return da_colonna('scuole', 'serie_per_ordine.csv', 'iscritti_infanzia', anno='anno_scolastico_inizio')


def s_arrivi():
    d = leggi('arrivi-partenze', 'saldi_anno.csv').set_index('a')
    return serie(d.isc_i + d.isc_e)


def s_partenze():
    d = leggi('arrivi-partenze', 'saldi_anno.csv').set_index('a')
    return serie(d.canc_i + d.canc_e)


def s_droga(nome):
    def f():
        d = leggi('fogne', 'droghe_milano_2011_2025.csv')
        return serie(d[d.sostanza == nome].set_index('anno').media_settimana)
    return f


def s_occupati():
    return da_colonna('occupazione', 'occupati_milano.csv', 'occupati_totale')


def s_infortuni():
    return da_colonna('infortuni', 'denunce_per_anno.csv', 'denunce')


def s_imprese():
    return da_colonna('imprese', 'milano_annuale.csv', 'attive')


def s_negozi():
    d = leggi('negozi', 'serie_2003_2025.csv')
    return serie(d[d.tipo == 'vicinato'].set_index('anno').strutture)


def s_reddito():
    d = leggi('redditi', 'serie_citta.csv')
    d = d[d.unita == 'Milano'].set_index('anno_imposta')
    return serie(d.media_euro2025)


# ---------------------------------------------------------------- l'elenco degli indicatori
T_MUOV, T_CASA, T_PERS, T_LAV = 'muoversi', 'casa', 'persone', 'lavoro'

TEMI = [
    {'id': T_MUOV, 'nome': 'Muoversi', 'colore': '#FFD500', 'scuro': '#8a7300'},
    {'id': T_CASA, 'nome': 'Casa e turisti', 'colore': '#F58220', 'scuro': '#b85a00'},
    {'id': T_PERS, 'nome': 'Persone', 'colore': '#00A651', 'scuro': '#00703a'},
    {'id': T_LAV, 'nome': 'Lavoro e soldi', 'colore': '#00A19A', 'scuro': '#006f6a'},
]

F_AMAT = ('AMAT (Agenzia Mobilità Ambiente e Territorio, Comune di Milano), Report della Mobilità 2024 '
          '(passeggeri 2016-2024); 2025 da una fonte secondaria che cita il Report AMAT 2025, non ancora verificato')

IND = [
    # ---------------- muoversi
    dict(id='metro_passeggeri', nome='Passeggeri del metrò', breve='Metrò, passeggeri', tema=T_MUOV, pagina='metro',
         pagina_titolo='Il metrò di Milano', serie=s_metro_passeggeri, unita='milioni di passeggeri in un anno', dec=1,
         fonte=F_AMAT, incerti=[2025],
         nota='Il 2025 non è verificato: viene da una fonte secondaria. La rete è cresciuta con la M4 (aperta dal 2022).'),
    dict(id='metro_km', nome='Rete del metrò', breve='Metrò, km di rete', tema=T_MUOV, pagina='metro',
         pagina_titolo='Il metrò di Milano', serie=s_metro_km, unita='chilometri di rete', dec=1,
         fonte='ATM, Carte della Mobilità 2017-2026 (nessuna licenza dichiarata: numeri citati con la fonte)',
         nota='I chilometri crescono con le nuove tratte della M4 e della M5.'),
    dict(id='treni_saliti', nome='Saliti nelle stazioni dei treni', breve='Treni, saliti', tema=T_MUOV, pagina='stazioni',
         pagina_titolo='I treni e le stazioni di Milano', serie=s_treni, unita='saliti in un giorno feriale di novembre', dec=0,
         fonte='Regione Lombardia, dati Trenord, giorno feriale medio di novembre nelle 24 stazioni di Milano (CC0)',
         nota='Un giorno feriale di novembre, non un anno intero. Il novembre 2020 aveva ancora le restrizioni.'),
    dict(id='area_c', nome='Ingressi in Area C', breve='Area C, ingressi', tema=T_MUOV, pagina='area-c',
         pagina_titolo='Area C: quanti veicoli entrano nel centro', serie=s_area_c,
         unita='veicoli in un giorno feriale (media settembre-novembre)', dec=0,
         fonte='Comune di Milano, dati aperti, gestore AMAT (CC BY)',
         nota='I dati arrivano fino a novembre 2024: per questo il confronto è con il 2024.'),
    dict(id='auto', nome='Auto dei milanesi', breve='Auto dei milanesi', tema=T_MUOV, pagina='auto',
         pagina_titolo='Le auto dei milanesi', serie=s_auto, unita='auto intestate a residenti', dec=0,
         fonte='Comune di Milano, parco veicolare (CC BY); dal 2019 ACI, Autoritratto, open data (CC BY 4.0)',
         nota='Sono le auto intestate a chi risiede a Milano, non quelle che circolano in città.'),
    dict(id='aeroporti', nome='Passeggeri degli aeroporti', breve='Aeroporti', tema=T_MUOV, pagina='aeroporti',
         pagina_titolo='Gli aeroporti di Milano', serie=s_aeroporti, unita='milioni di passeggeri (Linate, Malpensa e Orio al Serio)', dec=1,
         fonte='Eurostat, tabella avia_paoa, passeggeri per aeroporto (CC BY 4.0)',
         nota='Linate, Malpensa e Orio al Serio insieme.'),
    dict(id='sharing', nome='Noleggi in condivisione', breve='Mezzi in condivisione', tema=T_MUOV, pagina='sharing',
         pagina_titolo='Monopattini, scooter e auto in condivisione', serie=s_sharing,
         unita='noleggi al giorno (bici, scooter, auto, monopattini)', dec=0,
         fonte='Comune di Milano, portale dei dati aperti: servizi di sharing 2011-2025 (CC BY 4.0)',
         nota='Dal 2020 nel totale ci sono anche i monopattini, che prima non c\'erano.'),
    dict(id='bikemi', nome='Noleggi BikeMi', breve='BikeMi, noleggi', tema=T_MUOV, pagina='bici',
         pagina_titolo='BikeMi e le bici in città', serie=s_bikemi, unita='noleggi al giorno delle bici a stazione', dec=0,
         fonte='Comune di Milano, portale dei dati aperti: servizi di bike sharing (CC BY)'),
    dict(id='incidenti', nome='Incidenti stradali con feriti', breve='Incidenti con feriti', tema=T_MUOV, pagina='incroci',
         pagina_titolo='Incroci e incidenti', serie=s_incidenti, unita='incidenti con feriti in un anno', dec=0,
         fonte='ISTAT, incidenti stradali con lesioni a persone, versione per comune di Regione Lombardia / PoliS-Lombardia (CC BY 4.0)',
         meno_meglio=True, nota='Solo gli incidenti con feriti. Il confronto è con il 2024, l\'ultimo anno disponibile.'),
    dict(id='biglietti', nome='Incassi da biglietti e abbonamenti', breve='Incassi biglietti', tema=T_MUOV,
         pagina='bilancio-comune', pagina_titolo='Bilancio del Comune', serie=s_biglietti,
         unita='milioni di euro 2025 (proventi da tariffe del trasporto pubblico locale)', dec=0,
         fonte='Comune di Milano, bilancio consuntivo (CC BY 4.0); euro 2025 con l\'indice dei prezzi FOI di ISTAT (CC BY 4.0)',
         nota='Sono gli incassi del Comune, a prezzi di oggi: non contano le tariffe, solo quanto entra.'),
    # ---------------- casa e turisti
    dict(id='prezzo_case', nome='Prezzo delle case', breve='Prezzo delle case', tema=T_CASA, pagina='prezzi-case',
         pagina_titolo='Quanto costano le case a Milano?', serie=s_prezzi, unita='euro 2025 al metro quadro (valore mediano delle zone)', dec=0,
         fonte='Agenzia delle Entrate, OMI, quotazioni immobiliari (CC BY 4.0), media dei due semestri; euro 2025 con l\'indice FOI di ISTAT (CC BY 4.0)',
         nota='È la stima ufficiale per zona, non il prezzo a cui si chiude ogni vendita.'),
    dict(id='affitto', nome='Affitto di una casa', breve='Affitti', tema=T_CASA, pagina='prezzi-case',
         pagina_titolo='Quanto costano le case a Milano?', serie=s_affitti, unita='euro 2025 al metro quadro al mese (valore mediano delle zone)', dec=2,
         fonte='Agenzia delle Entrate, OMI, quotazioni immobiliari (CC BY 4.0), media dei due semestri; euro 2025 con l\'indice FOI di ISTAT (CC BY 4.0)',
         nota='Stima ufficiale per zona, in euro di oggi.'),
    dict(id='compravendite', nome='Compravendite di case', breve='Compravendite', tema=T_CASA, pagina='prezzi-case',
         pagina_titolo='Quanto costano le case a Milano?', serie=s_compravendite, unita='compravendite di abitazioni in un anno', dec=0,
         fonte='Agenzia delle Entrate, Osservatorio del Mercato Immobiliare, volumi di compravendita nel comune',
         incerti=[2025], nota='Il 2025 è provvisorio.'),
    dict(id='turisti', nome='Notti dei turisti', breve='Turisti, notti', tema=T_CASA, pagina='turisti',
         pagina_titolo='I turisti di Milano', serie=s_turisti, unita='milioni di notti nelle strutture ricettive', dec=1,
         fonte='Comune di Milano, dati ISTAT / Regione Lombardia – PoliS-Lombardia (CC BY)',
         ultimo=2024, metodo=[2025],
         nota='Da gennaio 2025 il conteggio comprende anche gli affitti brevi privati: il 2025 non si confronta con gli anni prima. Per questo il confronto è con il 2024.'),
    dict(id='notti_extra', nome='Notti fuori dagli alberghi', breve='Notti fuori albergo', tema=T_CASA, pagina='affitti-brevi',
         pagina_titolo='Gli affitti brevi a Milano', serie=s_notti_extra, unita='milioni di notti fuori dagli alberghi', dec=1,
         fonte='PoliS-Lombardia / ISTAT, flussi turistici nei comuni lombardi (dati.lombardia.it, solo numeri aggregati)',
         ultimo=2024, metodo=[2025],
         nota='Da gennaio 2025 comprendono anche gli affitti brevi privati: il 2025 non si confronta. Il confronto è con il 2024.'),
    dict(id='notti_alberghi', nome='Notti negli alberghi', breve='Notti in albergo', tema=T_CASA, pagina='affitti-brevi',
         pagina_titolo='Gli affitti brevi a Milano', serie=s_notti_alberghi, unita='milioni di notti negli alberghi', dec=1,
         fonte='PoliS-Lombardia / ISTAT, flussi turistici nei comuni lombardi (dati.lombardia.it, solo numeri aggregati)',
         ultimo=2024, metodo=[2025],
         nota='Confronto con il 2024, come per le altre notti dei turisti.'),
    dict(id='aler_vuoti', nome='Case popolari ALER vuote', breve='Case ALER vuote', tema=T_CASA, pagina='case-popolari',
         pagina_titolo='Case popolari vuote a Milano', serie=s_aler, unita='alloggi ALER a canone sociale vuoti', dec=0,
         fonte='ALER Milano, amministrazione trasparente, Prospetto n.5 sui canoni (documenti ufficiali: nessuna licenza dichiarata, numeri citati)',
         meno_meglio=True,
         nota='Vale per tutto il territorio ALER Milano, non solo la città. Dal 2022 ALER scrive i vuoti in caselle diverse: qui sono contati tutti, come nella pagina.'),
    # ---------------- persone
    dict(id='residenti', nome='Residenti', breve='Residenti', tema=T_PERS, pagina='eta',
         pagina_titolo='Età e centenari', serie=s_residenti, unita='residenti al 31 dicembre', dec=0,
         fonte='Comune di Milano, anagrafe: residenti per cittadinanza, età e quartiere (CC BY)'),
    dict(id='nati', nome='Nati da madri residenti', breve='Nati', tema=T_PERS, pagina='nascite',
         pagina_titolo='Nascite e mamme', serie=s_nati, unita='nati in un anno', dec=0,
         fonte='Comune di Milano, nascite dei residenti (CC BY)'),
    dict(id='morti', nome='Morti', breve='Morti', tema=T_PERS, pagina='morti',
         pagina_titolo='Morti giorno per giorno, a Milano', serie=s_morti, unita='morti in un anno', dec=0,
         fonte='ISTAT, decessi comunali giornalieri provvisori (CC BY 4.0), totali per anno elaborati da Milano in dati',
         incerti=[2025], nota='I dati di ISTAT sono provvisori: il 2025 può ancora cambiare. Il 2020 è l\'anno del Covid.'),
    dict(id='centenari', nome='Centenari', breve='Centenari', tema=T_PERS, pagina='eta',
         pagina_titolo='Età e centenari', serie=s_centenari, unita='residenti con 100 anni e più', dec=0,
         fonte='Comune di Milano, anagrafe (CC BY)'),
    dict(id='universitari', nome='Iscritti alle università di Milano', breve='Universitari', tema=T_PERS, pagina='universita',
         pagina_titolo='Una città di studenti', serie=s_universitari, unita='iscritti negli atenei di Milano (anno di inizio)', dec=0,
         fonte='MUR, Ufficio di statistica, Anagrafe nazionale degli studenti, e Comune di Milano (Italian Open Data License 2.0)',
         incerti_tutto=True,
         nota='Tra il 2020/21 e il 2021/22 alcuni atenei cambiano il modo di contare: la crescita viene soprattutto da quel salto.'),
    dict(id='infanzia', nome='Bambini alla scuola dell\'infanzia', breve='Scuola infanzia', tema=T_PERS, pagina='scuole',
         pagina_titolo='Le scuole di Milano', serie=s_infanzia, unita='iscritti all\'infanzia (anno scolastico di inizio)', dec=0,
         fonte='Comune di Milano, ANASCO – Anagrafe Scolastica (CC BY)'),
    dict(id='arrivi', nome='Chi arriva a vivere a Milano', breve='Arrivi in anagrafe', tema=T_PERS, pagina='arrivi-partenze',
         pagina_titolo='Chi arriva e chi lascia Milano', serie=s_arrivi, unita='iscrizioni in anagrafe da altri comuni e dall\'estero', dec=0,
         fonte='ISTAT, bilancio demografico del comune di Milano (CC BY 4.0)',
         nota='Sono cambi di residenza registrati, non persone arrivate davvero in quell\'anno.'),
    dict(id='partenze', nome='Chi lascia Milano', breve='Partenze in anagrafe', tema=T_PERS, pagina='arrivi-partenze',
         pagina_titolo='Chi arriva e chi lascia Milano', serie=s_partenze, unita='cancellazioni dall\'anagrafe per altri comuni e per l\'estero', dec=0,
         fonte='ISTAT, bilancio demografico del comune di Milano (CC BY 4.0)',
         nota='Sono cambi di residenza registrati, non persone partite davvero in quell\'anno.'),
    dict(id='cocaina', nome='Cocaina nelle acque di scarico', breve='Cocaina (scarichi)', tema=T_PERS, pagina='fogne',
         pagina_titolo='Acqua e fogne', serie=s_droga('Cocaina'), unita='mg al giorno ogni 1.000 abitanti (media di una settimana)', dec=0,
         fonte='EUDA e rete SCORE (per Milano Istituto Mario Negri), depuratore di Nosedo, edizione 2026, riuso citando la fonte',
         incerti_tutto=True,
         nota='Una sola settimana di misure ogni anno: il valore del 2019 è basso rispetto al 2018 e al 2020, e questo gonfia la variazione.'),
    dict(id='cannabis', nome='Cannabis nelle acque di scarico', breve='Cannabis (scarichi)', tema=T_PERS, pagina='fogne',
         pagina_titolo='Acqua e fogne', serie=s_droga('Cannabis'), unita='mg al giorno ogni 1.000 abitanti (media di una settimana)', dec=0,
         fonte='EUDA e rete SCORE (per Milano Istituto Mario Negri), depuratore di Nosedo, edizione 2026, riuso citando la fonte',
         incerti_tutto=True,
         nota='Una sola settimana di misure ogni anno: i valori saltano da un anno all\'altro.'),
    # ---------------- lavoro e soldi
    dict(id='occupati', nome='Occupati che abitano a Milano', breve='Occupati', tema=T_LAV, pagina='occupazione',
         pagina_titolo='Il lavoro che c\'è', serie=s_occupati, unita='occupati residenti', dec=0,
         fonte='Comune di Milano, dati aperti sul lavoro, da indagine ISTAT sulle forze di lavoro (CC BY)',
         nota='È una stima da indagine: un campione di famiglie, non un conteggio. Arriva fino al 2024.'),
    dict(id='infortuni', nome='Infortuni sul lavoro denunciati', breve='Infortuni sul lavoro', tema=T_LAV, pagina='infortuni',
         pagina_titolo='Chi si fa male al lavoro', serie=s_infortuni, unita='denunce di infortunio in un anno (provincia di Milano)', dec=0,
         fonte='INAIL, infortuni sul lavoro, open data (CC BY 4.0), provincia di Milano senza Monza e Brianza',
         meno_meglio=True,
         nota='Dal 2020 al 2022 tra le denunce ci sono i contagi da Covid presi al lavoro. Sono denunce, non tassi.'),
    dict(id='imprese', nome='Imprese attive', breve='Imprese attive', tema=T_LAV, pagina='imprese',
         pagina_titolo='Imprese che nascono e muoiono', serie=s_imprese, unita='imprese attive (provincia di Milano)', dec=0,
         fonte='Movimprese – InfoCamere, per conto di Unioncamere, provincia di Milano senza Monza e Brianza'),
    dict(id='negozi', nome='Negozi di vicinato', breve='Negozi di vicinato', tema=T_LAV, pagina='negozi',
         pagina_titolo='I negozi di Milano', serie=s_negozi, unita='esercizi di vicinato in sede fissa', dec=0,
         fonte='Comune di Milano, commercio al dettaglio 2003-2025 (CC BY)'),
    dict(id='reddito', nome='Reddito medio dichiarato', breve='Reddito medio', tema=T_LAV, pagina='redditi',
         pagina_titolo='I redditi dei milanesi', serie=s_reddito, unita='euro 2025 per contribuente (anno d\'imposta)', dec=0,
         fonte='MEF, Dipartimento delle Finanze, redditi IRPEF per comune (CC BY 3.0); euro 2025 con l\'indice FOI di ISTAT (CC BY 4.0)',
         nota='È la media di chi presenta la dichiarazione dei redditi: dice poco su chi guadagna molto o poco. Arriva fino al 2024 (anno d\'imposta).'),
]



ENTE = {
    'metro_passeggeri': 'AMAT', 'metro_km': 'ATM', 'treni_saliti': 'Regione Lombardia, dati Trenord', 'area_c': 'Comune di Milano, AMAT',
    'auto': 'Comune di Milano, ACI', 'aeroporti': 'Eurostat', 'sharing': 'Comune di Milano', 'bikemi': 'Comune di Milano',
    'incidenti': 'ISTAT, Regione Lombardia', 'biglietti': 'Comune di Milano, ISTAT', 'prezzo_case': 'Agenzia delle Entrate, OMI',
    'affitto': 'Agenzia delle Entrate, OMI', 'compravendite': 'Agenzia delle Entrate, OMI', 'turisti': 'Comune di Milano, ISTAT, PoliS-Lombardia',
    'notti_extra': 'PoliS-Lombardia, ISTAT', 'notti_alberghi': 'PoliS-Lombardia, ISTAT', 'aler_vuoti': 'ALER Milano',
    'residenti': 'Comune di Milano', 'nati': 'Comune di Milano', 'morti': 'ISTAT', 'centenari': 'Comune di Milano',
    'universitari': 'MUR, Comune di Milano', 'infanzia': 'Comune di Milano', 'arrivi': 'ISTAT', 'partenze': 'ISTAT',
    'cocaina': 'EUDA, rete SCORE, Istituto Mario Negri', 'cannabis': 'EUDA, rete SCORE, Istituto Mario Negri',
    'occupati': 'Comune di Milano, ISTAT', 'infortuni': 'INAIL', 'imprese': 'InfoCamere, Unioncamere', 'negozi': 'Comune di Milano',
    'reddito': 'MEF, Dipartimento delle Finanze',
}

# ---------------------------------------------------------------- calcoli
def calcola():
    out = []
    for spec in IND:
        s = spec['serie']()
        if BASE_ANNO not in s:
            raise SystemExit('manca il 2019 in ' + spec['id'])
        anni = sorted(s)
        ultimo = spec.get('ultimo', anni[-1])
        v19, vu = s[BASE_ANNO], s[ultimo]
        idx = {a: s[a] / v19 * 100 for a in anni if a >= BASE_ANNO}
        r = dict(
            id=spec['id'], nome=spec['nome'], breve=spec['breve'], tema=spec['tema'], ente=ENTE[spec['id']],
            pagina=spec['pagina'], pagina_titolo=spec['pagina_titolo'], fonte=spec['fonte'],
            unita=spec['unita'], dec=spec['dec'], nota=spec.get('nota', ''),
            ultimo=ultimo, ultimo_disponibile=anni[-1],
            v2019=v19, vultimo=vu, var=round((vu / v19 - 1) * 100, 1),
            incerti=spec.get('incerti', []), metodo=spec.get('metodo', []),
            incerto=bool(spec.get('incerti_tutto', False)) or (ultimo in spec.get('incerti', [])) or (ultimo in spec.get('metodo', [])),
            meno_meglio=bool(spec.get('meno_meglio', False)),
            serie={str(a): round(v, 4) for a, v in s.items()},
            indice={str(a): round(v, 2) for a, v in idx.items()},
        )
        out.append(r)
    return out


def lavoro_da_casa():
    d = leggi('occupazione', 'lavoro_da_casa.csv')
    d = d[d.genere == 'totale']
    righe = []
    for _, r in d.iterrows():
        tot = r.occupati
        righe.append(dict(anno=int(r.anno), citta=r.citta, occupati=int(tot), mai=int(r.mai),
                          meno_meta=int(r.meno_della_meta_del_tempo), meta_o_piu=int(r.meta_del_tempo_o_piu),
                          pct_ogni_tanto=round((tot - r.mai) / tot * 100, 1), pct_meta_o_piu=round(r.meta_del_tempo_o_piu / tot * 100, 1)))
    return righe


def main():
    ind = calcola()
    por = {r['id']: r for r in ind}

    # ---- controlli contro i numeri gia' scritti nelle pagine / nel rapporto di esplorazione (tolleranza piccola)
    controlli = {
        'metro_passeggeri': (-8.4, 0.1), 'metro_km': (15.0, 0.1), 'area_c': (-16.0, 0.1), 'auto': (2.3, 0.1),
        'turisti': (27.4, 0.1), 'aeroporti': (20.8, 0.1), 'sharing': (15.8, 0.1), 'treni_saliti': (-18.5, 0.1),
        'biglietti': (-21.9, 0.1),
    }
    for k, (att, tol) in controlli.items():
        if abs(por[k]['var'] - att) > tol:
            raise SystemExit('controllo non passato: %s %.2f invece di %.1f' % (k, por[k]['var'], att))

    lc = lavoro_da_casa()
    mi24 = [r for r in lc if r['citta'] == 'Milano' and r['anno'] == 2024][0]
    if abs(mi24['pct_ogni_tanto'] - 39.0) > 0.1:
        raise SystemExit('lavoro da casa Milano 2024: %.1f' % mi24['pct_ogni_tanto'])

    # ---- classifica ordinata
    classifica = sorted(ind, key=lambda r: -r['var'])

    # ---- i quattro che salgono di piu' e i quattro che scendono di piu' (senza i dati incerti), per il "prima e dopo"
    sicuri = [r for r in classifica if not r['incerto']]
    su = [r['id'] for r in sicuri if r['var'] > 0][:4]
    giu = [r['id'] for r in sorted(sicuri, key=lambda r: r['var']) if r['var'] < 0][:4]

    n_su = sum(1 for r in ind if r['var'] > 0.5)
    n_giu = sum(1 for r in ind if r['var'] < -0.5)
    anno_max = max(r['ultimo'] for r in ind)

    riepilogo = {
        'meta': {
            'generato': datetime.date.today().isoformat(),
            'base': BASE_ANNO,
            'anni': list(range(DAL, anno_max + 1)),
            'n_indicatori': len(ind),
            'n_su': n_su, 'n_giu': n_giu, 'n_fermi': len(ind) - n_su - n_giu,
            'n_incerti': sum(1 for r in ind if r['incerto']),
        },
        'temi': TEMI,
        'numeri': {
            'turisti': {'var': por['turisti']['var'], 'v2019': por['turisti']['v2019'], 'vultimo': por['turisti']['vultimo'], 'anno': por['turisti']['ultimo'],
                        'v2025': por['turisti']['serie']['2025']},
            'aeroporti': {'var': por['aeroporti']['var'], 'v2019': por['aeroporti']['v2019'], 'vultimo': por['aeroporti']['vultimo'], 'anno': por['aeroporti']['ultimo']},
            'metro': {'var': por['metro_passeggeri']['var'], 'v2019': por['metro_passeggeri']['v2019'], 'vultimo': por['metro_passeggeri']['vultimo'],
                      'anno': por['metro_passeggeri']['ultimo'], 'km_var': por['metro_km']['var'], 'km2019': por['metro_km']['v2019'], 'kmultimo': por['metro_km']['vultimo']},
            'area_c': {'var': por['area_c']['var'], 'v2019': por['area_c']['v2019'], 'vultimo': por['area_c']['vultimo'], 'anno': por['area_c']['ultimo'],
                       'auto_var': por['auto']['var'], 'auto2019': por['auto']['v2019'], 'autoultimo': por['auto']['vultimo'], 'auto_anno': por['auto']['ultimo']},
            'affitti': {'var': por['affitto']['var'], 'v2019': por['affitto']['v2019'], 'vultimo': por['affitto']['vultimo'], 'anno': por['affitto']['ultimo'],
                        'prezzo_var': por['prezzo_case']['var']},
            'lavoro_da_casa': {'pct': mi24['pct_ogni_tanto'], 'occupati': mi24['occupati'], 'ogni_tanto': mi24['occupati'] - mi24['mai'],
                               'pct_meta_o_piu': mi24['pct_meta_o_piu'], 'anno': 2024},
        },
        'prima_dopo': {'su': su, 'giu': giu},
        'lavoro_da_casa': lc,
        'controlli': {k: {'atteso': a, 'trovato': round(por[k]['var'], 2)} for k, (a, _) in controlli.items()},
    }

    # ---- scrittura
    def scrivi_json(path, obj):
        with open(path, 'w', encoding='utf-8') as f:
            json.dump(obj, f, ensure_ascii=False, separators=(',', ':'))

    scrivi_json(os.path.join(OUT, 'indicatori.json'), {'meta': riepilogo['meta'], 'temi': TEMI, 'indicatori': ind})
    scrivi_json(os.path.join(OUT, 'riepilogo.json'), riepilogo)

    # tabella larga: indice 2019 = 100 per anno
    anni = list(range(BASE_ANNO, anno_max + 1))
    with open(os.path.join(OUT, 'indici_2019_100.csv'), 'w', encoding='utf-8-sig', newline='') as f:
        w = _csv.writer(f, delimiter=';')
        w.writerow(['anno'] + [r['id'] for r in ind])
        for a in anni:
            w.writerow([a] + [('%.1f' % r['indice'][str(a)]) if str(a) in r['indice'] else '' for r in ind])

    # classifica: una riga per indicatore
    with open(os.path.join(OUT, 'classifica_ultimo_anno.csv'), 'w', encoding='utf-8-sig', newline='') as f:
        w = _csv.writer(f, delimiter=';')
        w.writerow(['indicatore', 'tema', 'pagina', 'anno_ultimo', 'valore_2019', 'valore_ultimo', 'variazione_pct', 'unita', 'dato_incerto', 'fonte'])
        for r in classifica:
            w.writerow([r['nome'], r['tema'], r['pagina'], r['ultimo'], '%.4g' % r['v2019'], '%.4g' % r['vultimo'], '%.1f' % r['var'],
                        r['unita'], 'si' if r['incerto'] else 'no', r['fonte']])

    with open(os.path.join(OUT, 'lavoro_da_casa_grandi_citta.csv'), 'w', encoding='utf-8-sig', newline='') as f:
        w = _csv.writer(f, delimiter=';')
        w.writerow(['anno', 'citta', 'occupati', 'mai', 'meno_della_meta_del_tempo', 'meta_del_tempo_o_piu', 'pct_da_casa_almeno_ogni_tanto', 'pct_meta_del_tempo_o_piu'])
        for r in lc:
            w.writerow([r['anno'], r['citta'], r['occupati'], r['mai'], r['meno_meta'], r['meta_o_piu'], r['pct_ogni_tanto'], r['pct_meta_o_piu']])

    # pulito/: tabella lunga (indicatore, anno, valore, indice)
    with open(os.path.join(PUL, 'serie_lunga.csv'), 'w', encoding='utf-8-sig', newline='') as f:
        w = _csv.writer(f, delimiter=';')
        w.writerow(['indicatore', 'tema', 'pagina', 'anno', 'valore', 'indice_2019_100', 'dato_incerto'])
        for r in ind:
            for a, v in r['serie'].items():
                inc = int(a) in r['incerti'] or int(a) in r['metodo'] or r['incerto'] and int(a) == r['ultimo']
                w.writerow([r['id'], r['tema'], r['pagina'], a, v, r['indice'].get(a, ''), 'si' if inc else 'no'])

    # ---- riepilogo a video
    print('indicatori: %d | su: %d | giu: %d | fermi: %d | incerti: %d' % (len(ind), n_su, n_giu, riepilogo['meta']['n_fermi'], riepilogo['meta']['n_incerti']))
    for r in classifica:
        print('%-18s %-9s %s->%s  %10.4g -> %10.4g  %+6.1f%%  %s' % (r['id'], r['tema'], BASE_ANNO, r['ultimo'], r['v2019'], r['vultimo'], r['var'],
                                                                   'INCERTO' if r['incerto'] else ''))
    print('prima/dopo: su', su, 'giu', giu)
    for f in sorted(os.listdir(OUT)):
        p = os.path.join(OUT, f)
        print('%-40s %8d byte' % (f, os.path.getsize(p)))
        assert os.path.getsize(p) < 2 * 1024 * 1024


if __name__ == '__main__':
    sys.exit(main())
