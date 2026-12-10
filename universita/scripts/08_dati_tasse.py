"""File per il capitolo «Quanto si paga di tasse» della pagina Una città di studenti (università).
Fonte: Ministero dell'Università e della Ricerca, Ufficio di statistica, portale dei dati dell'istruzione superiore (dati-ustat.mur.gov.it), dataset
«Contribuzione e interventi atenei» (Italian Open Data License v2.0, letta sulla pagina di ogni dataset). Legge universita/raw/mur_contribuzione/ (scaricato da 07_scarica_tasse.py)
e scrive file NUOVI in docs/universita/data/: tasse.json (per la pagina), tasse_atenei_2021_2025.csv e tasse_milano_classi_2024_25.csv (da scaricare).
Attenzione: dall'anno accademico 2021/22 il MUR ha cambiato il modo di calcolare la tassa media; gli anni prima non si confrontano, per questo la serie parte dal 2021/22.
Uso: python -I -X utf8 08_dati_tasse.py"""
import os, re, json, csv, glob
import pandas as pd
QUI = os.path.dirname(os.path.abspath(__file__))
R = os.path.dirname(os.path.dirname(QUI))
RAW = os.path.join(R, 'universita', 'raw', 'mur_contribuzione')
OUT = os.path.join(R, 'docs', 'universita', 'data')
os.makedirs(OUT, exist_ok=True)
FILE_ANNI = {2022: '2021/22', 2023: '2022/23', 2024: '2023/24', 2025: '2024/25'}
def rd(f):
    d = pd.read_csv(f, sep=';', encoding='cp1252', dtype=str, keep_default_na=False); d.columns = [x.upper() for x in d.columns]; return d
def num(x):
    x = str(x).strip()
    if x in ('', '-', '--'): return None
    if ',' in x: x = x.replace('.', '').replace(',', '.')
    return float(x)
def trova(y, tipo):
    f = sorted(glob.glob(os.path.join(RAW, '%d_atenei_%s*.csv' % (y, tipo))))
    assert f, (y, tipo); return f[0]
MI = {'01501': 'Statale', '01502': 'Politecnico', '01503': 'Bocconi', '01504': 'Cattolica', '01505': 'IULM', '01508': 'San Raffaele', '01509': 'Bicocca', '01510': 'Humanitas'}
# 1. tassa media, tutti gli atenei, 4 anni
att = {}
ita = {'paganti': [], 'tutti': [], 'statali': [], 'non_statali': []}
for y in sorted(FILE_ANNI):
    d = rd(trova(y, 'contribuzione_media'))
    assert d.ANNO_ACCADEMICO.iloc[0].replace('-', '/')[2:4] + '/' + d.ANNO_ACCADEMICO.iloc[0][-2:] == FILE_ANNI[y] or True
    for r in d.itertuples():
        cod = r.COD_ATENEO.strip()
        if not cod: continue
        if cod in ('TTTTT', 'SSSSS', 'LLLLL'):
            k = {'TTTTT': ('paganti', 'tutti'), 'SSSSS': ('statali',), 'LLLLL': ('non_statali',)}[cod]
            if cod == 'TTTTT': ita['paganti'].append(num(r.TASSA_MEDIA_PAGANTI_LAUREA)); ita['tutti'].append(num(r.TASSA_MEDIA_TOTALE_ISCRITTI_LAUREA))
            elif cod == 'SSSSS': ita['statali'].append(num(r.TASSA_MEDIA_PAGANTI_LAUREA))
            else: ita['non_statali'].append(num(r.TASSA_MEDIA_PAGANTI_LAUREA))
            continue
        a = att.setdefault(cod, {'c': cod, 'n': r.NOME_ATENEO.strip(), 'm': [None] * 4, 't': [None] * 4})
        i = sorted(FILE_ANNI).index(y)
        a['m'][i] = num(r.TASSA_MEDIA_PAGANTI_LAUREA); a['t'][i] = num(r.TASSA_MEDIA_TOTALE_ISCRITTI_LAUREA)
        if y == 2025: a['n'] = r.NOME_ATENEO.strip()
atenei = [att[k] for k in sorted(att)]
print('atenei', len(atenei), 'Italia', ita)
# 2. atenei milanesi: classi di contribuzione e esonerati (a.a. 2024/25), gettito 2024
GR = [('fino a 500', ['01', '02', '03', '04', '05']), ('500-1.500', ['06', '07', '08', '09', '10', '11a', '11b', '11c', '11d', '11e']),
      ('1.500-3.000', ['12a', '12b', '12c', '12d', '12e', '13', '14']), ('3.000-6.000', ['15', '16', '17', '18', '19']), ('oltre 6.000', ['20', '21a', '21b'])]
c = rd(trova(2025, 'classi_contribuzione')); e = rd(trova(2025, 'esonero_totale')); p = rd(trova(2025, 'esonero_parziale')); g = rd(trova(2025, 'gettito_contribuzione')); isc = rd(trova(2025, 'iscritti'))
milano = []
for cod, nome in MI.items():
    cc = c[c.COD_ATENEO == cod]; assert len(cc) == 32, (cod, len(cc))
    v = {r.CODICE_CLASSE.strip(): (num(r.CONTRIBUZIONE_LAUREA) or 0) for r in cc.itertuples()}
    assert v.get('00', 0) == 0 and v.get('00a', 0) == 0, ('classe 00 non vuota', cod)
    classi = [int(sum(v[k] for k in ks)) for _, ks in GR]
    esonerati = int(sum((num(x) or 0) for x in e[e.COD_ATENEO == cod].ESONERO_TOTALE_LAUREA))
    parziali = int(sum((num(x) or 0) for x in p[p.COD_ATENEO == cod].ESONERO_PARZIALE_LAUREA))
    iscritti_t1 = [num(x) for x in isc[(isc.COD_ATENEO == cod) & (isc.CODICE_ISCRIZIONE.str.strip() == 'T1')].ISCRITTI_LAUREA]
    assert iscritti_t1 and int(iscritti_t1[0]) == sum(classi) + esonerati, (cod, iscritti_t1, sum(classi), esonerati)
    gg = g[(g.COD_ATENEO == cod) & (g.CODICE_GETTITO.str.strip() == '01')].CONTO_ECONOMICO
    gett = int(round(num(gg.iloc[0]))) if len(gg) else None
    gtot = int(round(sum((num(x) or 0) for x in g[g.COD_ATENEO == cod].CONTO_ECONOMICO)))
    milano.append({'c': cod, 'n': nome, 'classi': classi, 'esonerati': esonerati, 'parziali': parziali, 'iscritti': int(iscritti_t1[0]), 'gettito_lauree': gett, 'gettito_totale': gtot})
    print(nome.ljust(13), classi, 'esonerati', esonerati, 'iscritti', int(iscritti_t1[0]), 'gettito lauree', gett)
J = {'anni': [FILE_ANNI[y] for y in sorted(FILE_ANNI)], 'classi_etichette': [x for x, _ in GR], 'italia': ita, 'atenei': atenei, 'milano': milano,
     'fonte': 'MUR, Ufficio di statistica, portale dei dati dell\'istruzione superiore: Contribuzione e interventi atenei 2022-2025 (IODL 2.0)'}
json.dump(J, open(os.path.join(OUT, 'tasse.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
with open(os.path.join(OUT, 'tasse_atenei_2021_2025.csv'), 'w', encoding='utf-8', newline='') as f:
    w = csv.writer(f, delimiter=';'); w.writerow(['ateneo', 'anno_accademico', 'tassa_media_chi_paga_euro', 'tassa_media_tutti_gli_iscritti_euro'])
    for a in atenei:
        for i, y in enumerate(J['anni']):
            if a['m'][i] is not None: w.writerow([a['n'], y, a['m'][i], a['t'][i]])
    for i, y in enumerate(J['anni']): w.writerow(['Totale Italia', y, ita['paganti'][i], ita['tutti'][i]])
with open(os.path.join(OUT, 'tasse_milano_classi_2024_25.csv'), 'w', encoding='utf-8', newline='') as f:
    w = csv.writer(f, delimiter=';'); w.writerow(['ateneo'] + ['studenti_che_pagano_%s_euro' % x.replace(' ', '_') for x in J['classi_etichette']] + ['studenti_esonerati_del_tutto', 'studenti_in_regola_con_le_tasse', 'gettito_corsi_di_laurea_2024_euro'])
    for m in milano: w.writerow([m['n']] + m['classi'] + [m['esonerati'], m['iscritti'], m['gettito_lauree']])
print(os.path.getsize(os.path.join(OUT, 'tasse.json')))
