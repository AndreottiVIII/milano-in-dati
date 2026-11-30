r"""Affitti dei contratti NUOVI registrati: Agenzia delle Entrate, OMI, Rapporto immobiliare residenziale, capitolo "Le locazioni".
Fonte: tabelle "Dati nelle principali città" dei Rapporti 2022-2026 (dati 2021-2025), PDF in prezzi-case\raw\omi_rapporti\.
Metodo: ogni tabella è letta dal PDF con le coordinate delle celle (PyMuPDF find_tables), poi CONTROLLATA:
  - canone annuo complessivo / superficie complessiva = canone annuo medio per m2 (scarto ammesso 0,6% più l'arrotondamento a 0,1 milioni);
  - canone annuo complessivo / abitazioni locate = canone per abitazione (stesso ordine di grandezza della superficie media x canone al m2).
Se un controllo fallisce il programma si ferma. Le pagine (del PDF e stampata sul foglio) sono scritte nel risultato.
Entrate: PDF dei Rapporti; docs\permettersi\data\dati.json (stima OMI di Milano 2024); _esplorazione\dati_nuovi\istat_censimento_abitazioni\hudw_all.csv (ISTAT).
Uscite (NUOVE, non toccano i file già online) in docs\prezzi-case\data\:
  locazioni_registrate.csv   tutte le righe lette (anno dei dati, segmento, città, numeri, pagina)
  locazioni_pagina.json      solo quello che serve al capitolo della pagina
Uso: python -I -X utf8 12_locazioni_registrate.py <cartella milano-in-dati>
"""
import sys, os, re, csv, json
import pymupdf

R = sys.argv[1]
PDFD = os.path.join(R, 'prezzi-case', 'raw', 'omi_rapporti')
OUT = os.path.join(R, 'docs', 'prezzi-case', 'data')

# edizione -> (anno dei dati, file, pagine del PDF per segmento)
ED = {
    2022: (2021, 'RI2022_Residenziale_20220519.pdf', {'ORD_L': 76, 'AGE_S': 78, 'AGE_C': 80}),
    2023: (2022, 'RI2023_Residenziale_20230518.pdf', {'ORD_L': 75, 'AGE_S': 77, 'AGE_C': 78}),
    2024: (2023, 'RI2024_Residenziale_20240521.pdf', {'ORD_L': 77, 'AGE_S': 78, 'AGE_C': 79}),
    2025: (2024, 'ri2025_residenziale20250520_mirror_informazionefiscale.pdf',
           {'ORD_T': 79, 'ORD_L': 81, 'AGE_S': 82, 'AGE_C': 83}),
    2026: (2025, 'RI2026_Residenziale_20260521_mirror_bologna.pdf',
           {'ORD_L': 79, 'ORD_T': 82, 'AGE_L': 84, 'AGE_T': 86}),
}
TITOLO = {  # parole che devono comparire nel titolo della tabella
    'ORD_L': 'Mercato ordinario lungo periodo - Dati nelle principali città',
    'ORD_T': 'Mercato ordinario transitorio - Dati nelle principali città',
    'AGE_S': 'Mercato agevolato per studenti - Dati nelle principali città',
    'AGE_C': 'Mercato agevolato a canone concordato - Dati nelle principali città',
    'AGE_L': 'Mercato agevolato di lungo periodo- Dati nelle principali città',
    'AGE_T': 'Mercato agevolato transitorio- Dati nelle principali città',
}
CITTA = ['ROMA', 'MILANO', 'NAPOLI', 'TORINO', 'PALERMO', 'GENOVA', 'BOLOGNA', 'FIRENZE', 'TOTALE']


def num(s):
    s = s.strip().replace('.', '').replace(',', '.').replace('%', '')
    return float(s)


def tab_pagina(doc, pdfpag):
    """righe CITTA -> [abitazioni, iml, sup_compl, sup_media, canone_compl, canone_medio]"""
    p = doc[pdfpag - 1]
    righe = {}
    for t in p.find_tables().tables:
        for r in t.extract():
            r = [c for c in r if c not in (None, '')]
            if r and r[0] in CITTA and len(r) == 7:
                righe[r[0]] = [num(c) for c in r[1:]]
    if len(righe) != 9:
        raise SystemExit('pagina %d: trovate %d righe invece di 9: %s' % (pdfpag, len(righe), sorted(righe)))
    return righe


def titolo_ok(doc, pdfpag, segm):
    t = re.sub(r'\s+', ' ', doc[pdfpag - 1].get_text())
    return TITOLO[segm].replace('  ', ' ') in t


def pag_stampata(doc, pdfpag):
    """numero stampato sul foglio: di norma pagina del PDF - 2; lo verifico cercandolo nel testo"""
    t = doc[pdfpag - 1].get_text()
    for cand in (pdfpag - 2, pdfpag - 1, pdfpag):
        if re.search(r'(^|\n)\s*%d\s*(\n|$)' % cand, t):
            return cand
    return None


righe_out = []
for ed, (anno, fn, segs) in ED.items():
    doc = pymupdf.open(os.path.join(PDFD, fn))
    for segm, pg in segs.items():
        if not titolo_ok(doc, pg, segm):
            raise SystemExit('titolo non trovato: edizione %d, %s, pagina %d' % (ed, segm, pg))
        tb = tab_pagina(doc, pg)
        ps = pag_stampata(doc, pg)
        for c, v in tb.items():
            ab, iml, sup, supm, can, mq = v
            # controlli di coerenza interna
            if abs(can * 1e6 / sup / mq - 1) > 0.006 + 0.05 / can:  # il canone complessivo è scritto con un decimale in milioni
                raise SystemExit('controllo canone/superficie fallito: %d %s %s: %s' % (ed, segm, c, v))
            if abs(sup / ab / supm - 1) > 0.006:
                raise SystemExit('controllo superficie media fallito: %d %s %s: %s' % (ed, segm, c, v))
            righe_out.append({'anno_dati': anno, 'edizione_rapporto': ed, 'segmento': segm, 'citta': c,
                              'abitazioni_locate': int(ab), 'iml_pct': iml, 'superficie_complessiva_m2': int(sup),
                              'superficie_media_m2': supm, 'canone_annuo_complessivo_milioni_eur': can,
                              'canone_annuo_medio_eur_m2': mq, 'canone_mensile_eur_m2': round(mq / 12, 2),
                              'pagina_pdf': pg, 'pagina_stampata': ps, 'file_pdf': fn})
print('righe lette e controllate:', len(righe_out))

os.makedirs(OUT, exist_ok=True)
cols = list(righe_out[0].keys())
with open(os.path.join(OUT, 'locazioni_registrate.csv'), 'w', encoding='utf-8', newline='') as f:
    w = csv.DictWriter(f, fieldnames=cols)
    w.writeheader()
    w.writerows(righe_out)


def get(anno, segm, citta):
    for r in righe_out:
        if r['anno_dati'] == anno and r['segmento'] == segm and r['citta'] == citta:
            return r
    return None


# ---- 2025, tutte le città, contratto libero lungo ----
grandi = [c for c in CITTA if c != 'TOTALE']
ord_l_2025 = [get(2025, 'ORD_L', c) for c in grandi]
tot_2025 = get(2025, 'ORD_L', 'TOTALE')
# ---- Milano 2025, i quattro tipi ----
nomi = {'ORD_L': 'Libero, lungo periodo (3 anni o più)', 'ORD_T': 'Libero, transitorio (meno di 3 anni)',
        'AGE_L': 'Concordato, lungo periodo', 'AGE_T': 'Concordato, transitorio (anche studenti)'}
mi_tipi = []
for s in ['ORD_L', 'ORD_T', 'AGE_L', 'AGE_T']:
    r = get(2025, s, 'MILANO')
    mi_tipi.append({'segmento': s, 'nome': nomi[s], 'abitazioni': r['abitazioni_locate'], 'canone_m2_anno': r['canone_annuo_medio_eur_m2'],
                    'superficie_media': r['superficie_media_m2'], 'iml': r['iml_pct'],
                    'canone_milioni': r['canone_annuo_complessivo_milioni_eur'], 'pagina_pdf': r['pagina_pdf'],
                    'pagina_stampata': r['pagina_stampata']})
tot_ab = sum(t['abitazioni'] for t in mi_tipi)
tot_can = sum(t['canone_milioni'] for t in mi_tipi)
tot_sup = sum(get(2025, t['segmento'], 'MILANO')['superficie_complessiva_m2'] for t in mi_tipi)
mi_tutti = {'abitazioni': tot_ab, 'canone_m2_anno': round(tot_can * 1e6 / tot_sup, 1)}

# ---- serie del contratto libero lungo, anni 2021-2025, otto città ----
serie = {}
for c in grandi:
    serie[c] = [{'anno': a, 'canone_m2_anno': get(a, 'ORD_L', c)['canone_annuo_medio_eur_m2'],
                 'abitazioni': get(a, 'ORD_L', c)['abitazioni_locate']} for a in (2021, 2022, 2023, 2024, 2025)]
serie_tot = [{'anno': a, 'canone_m2_anno': get(a, 'ORD_L', 'TOTALE')['canone_annuo_medio_eur_m2']} for a in (2021, 2022, 2023, 2024, 2025)]
# concordato a Milano (ex AGE_C) 2021-2024 e AGE_L 2025: NON si uniscono (cambio di metodo nell'edizione 2026)
conc = [{'anno': a, 'segmento': 'AGE_C', 'canone_m2_anno': get(a, 'AGE_C', 'MILANO')['canone_annuo_medio_eur_m2'],
         'abitazioni': get(a, 'AGE_C', 'MILANO')['abitazioni_locate']} for a in (2021, 2022, 2023, 2024)]
conc.append({'anno': 2025, 'segmento': 'AGE_L', 'canone_m2_anno': get(2025, 'AGE_L', 'MILANO')['canone_annuo_medio_eur_m2'],
             'abitazioni': get(2025, 'AGE_L', 'MILANO')['abitazioni_locate']})
trans = [{'anno': 2024, 'segmento': 'ORD_T', 'canone_m2_anno': get(2024, 'ORD_T', 'MILANO')['canone_annuo_medio_eur_m2']},
         {'anno': 2025, 'segmento': 'ORD_T', 'canone_m2_anno': get(2025, 'ORD_T', 'MILANO')['canone_annuo_medio_eur_m2']}]

# ---- stima OMI di Milano, stesso anno 2024 (pagina Permettersi) ----
dp = json.load(open(os.path.join(R, 'docs', 'permettersi', 'data', 'dati.json'), encoding='utf-8'))
omi24 = [x for x in dp['citta'] if x['anno'] == 2024][0]['affitto_mq_media_civici']
omi_serie = {str(x['anno']): x['affitto_mq_media_civici'] for x in dp['citta'] if 2021 <= x['anno'] <= 2024}
# annunci: cifre GIÀ pubblicate da terzi e già citate nella pagina Permettersi; non verificate da noi (siti non consultabili con programmi)
annunci = [{'fonte': 'Immobiliare.it Insights', 'periodo': 'fine 2024', 'eur_m2_mese': 22.4},
           {'fonte': 'Idealista', 'periodo': 'terzo trimestre 2024', 'eur_m2_mese': 23.0}]
c24 = get(2024, 'ORD_L', 'MILANO')['canone_mensile_eur_m2']
c25 = get(2025, 'ORD_L', 'MILANO')['canone_mensile_eur_m2']

# ---- ISTAT: famiglie in affitto, Milano (codice 015146), censimento permanente 2021 ----
ist = {}
with open(os.path.join(R, '_esplorazione', 'dati_nuovi', 'istat_censimento_abitazioni', 'hudw_all.csv'), encoding='utf-8', newline='') as f:
    for r in csv.DictReader(f):
        if r['REF_AREA'] == '015146' and r['INDICATOR'] == 'NPHH_AV':
            ist[r['TENURE_STATUS_HOU']] = float(r['OBS_VALUE'])
fam = {'totale': round(ist['ALL']), 'affitto': round(ist['RENT']), 'proprieta': round(ist['OWN']), 'altro': round(ist['OTH_OR']),
       'quota_affitto': round(ist['RENT'] / ist['ALL'], 4), 'anno': 2021}
assert abs(ist['RENT'] + ist['OWN'] + ist['OTH_OR'] - ist['ALL']) < 1.5

# ---- inflazione ISTAT FOI senza tabacchi, media annua, 2025 = 100 (stesso file della pagina) ----
foi = {}
with open(os.path.join(R, 'prezzi-case', 'pulito', 'foi_annuale.csv'), encoding='utf-8', newline='') as f:
    for r in csv.DictReader(f):
        if 2021 <= int(r['anno']) <= 2025:
            foi[int(r['anno'])] = float(r['indice_raccordato_2025_100'])
mi = get(2025, 'ORD_L', 'MILANO')
pj = {
    'foi_2025_100': foi,
    'meta': {'fonte': 'Agenzia delle Entrate, Osservatorio del Mercato Immobiliare, Rapporto immobiliare residenziale 2022-2026 (dati 2021-2025), capitolo Le locazioni',
             'pagine_2025': {'ORD_L': [79, 77], 'ORD_T': [82, 80], 'AGE_L': [84, 82], 'AGE_T': [86, 84]},
             'nota_pagine': 'prima numero di pagina del PDF, poi quello stampato sul foglio',
             'licenza': 'Il Rapporto dice: le informazioni si possono usare, anche elaborandole, citando la fonte. La licenza CC BY 4.0 vale per le banche dati OMI, non è scritta nel Rapporto.'},
    'ord_l_2025': [{'citta': r['citta'], 'abitazioni': r['abitazioni_locate'], 'canone_m2_anno': r['canone_annuo_medio_eur_m2'],
                    'superficie_media': r['superficie_media_m2'], 'iml': r['iml_pct']} for r in ord_l_2025],
    'ord_l_2025_totale8': {'abitazioni': tot_2025['abitazioni_locate'], 'canone_m2_anno': tot_2025['canone_annuo_medio_eur_m2']},
    'milano_tipi_2025': mi_tipi,
    'milano_tutti_2025': mi_tutti,
    'milano_ord_l_2025': {'abitazioni': mi['abitazioni_locate'], 'iml': mi['iml_pct'], 'canone_m2_anno': mi['canone_annuo_medio_eur_m2'],
                          'canone_m2_mese': mi['canone_mensile_eur_m2'], 'superficie_media': mi['superficie_media_m2'],
                          'canone_per_casa_mese': round(mi['canone_annuo_complessivo_milioni_eur'] * 1e6 / mi['abitazioni_locate'] / 12)},
    'serie_ord_l': serie, 'serie_ord_l_totale8': serie_tot,
    'milano_concordato_serie': conc, 'milano_transitorio_ordinario': trans,
    'omi_stima_civici_eur_m2_mese': omi_serie,
    'tre_misure_2024': {'omi_stima_eur_m2_mese': omi24, 'contratti_ord_l_eur_m2_mese': c24, 'annunci': annunci,
                        'contratti_ord_l_2025_eur_m2_mese': c25},
    'famiglie_milano': fam,
}
json.dump(pj, open(os.path.join(OUT, 'locazioni_pagina.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print('ok', os.path.getsize(os.path.join(OUT, 'locazioni_pagina.json')), 'byte;',
      os.path.getsize(os.path.join(OUT, 'locazioni_registrate.csv')), 'byte')
print('Milano libero lungo 2025:', mi['canone_annuo_medio_eur_m2'], '€/m2 anno =', mi['canone_mensile_eur_m2'], '€/m2 mese; stima OMI 2024', omi24, '; contratti 2024', c24)
print('pagine stampate:', {(r['edizione_rapporto'], r['segmento']): r['pagina_stampata'] for r in righe_out if r['citta'] == 'MILANO'})
print('famiglie:', fam)
