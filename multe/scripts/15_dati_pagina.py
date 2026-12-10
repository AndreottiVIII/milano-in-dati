"""Costruisce i file per il capitolo «Le multe» della pagina bilancio-comune, in docs/bilancio-comune/data/ (SOLO nomi nuovi):
  multe_serie.json   tutti i numeri del capitolo (milioni di euro, 3 decimali)
  multe_serie.csv    tabella annuale 1998-2025 (euro)
  multe_mesi.csv     incassi mese per mese 2019-2025 (euro, solo codice della strada)
Legge: serie_prova.csv (accertato 2015-2025 dal bilancio del Comune e relazioni sui proventi), pulito/ministero_1998_2015.csv,
pulito/siope_milano_annuo.csv e raw/siope_milano/*.csv (incassi). Non scarica nulla. Uso: python -I -X utf8 15_dati_pagina.py"""
import csv, os, json, glob, re, collections
QUI = os.path.dirname(os.path.abspath(__file__)); B = os.path.dirname(QUI); R = os.path.dirname(B)
OUT = os.path.join(R, 'docs', 'bilancio-comune', 'data')
M = lambda x: None if x is None else round(x / 1e6, 3)
# 1. Ministero 1998-2015
mi = {}
for r in csv.DictReader(open(os.path.join(B, 'pulito', 'ministero_1998_2015.csv'), encoding='utf-8'), delimiter=';'):
    mi[int(r['anno'])] = dict(acc=float(r['accertato']), comp=float(r['incassato_competenza']), res=float(r['incassato_residui']))
# 2. Comune 2015-2025 (accertato) e relazioni
com, rel_tot, rel_vel = {}, {}, {}
for r in csv.DictReader(open(os.path.join(B, 'serie_prova.csv'), encoding='utf-8-sig'), delimiter=';'):
    a = int(r['anno']); v = float(r['euro'])
    if r['misura'] == 'accertato_cds_totale_corrente_piu_precedenti': com[a] = v
    if r['misura'] == 'proventi_relazione_art142_totale': rel_tot[a] = v
    if r['misura'] == 'proventi_relazione_art142_di_cui_velocita': rel_vel[a] = v
# 3. SIOPE mensile
mens = collections.defaultdict(int); tutte = collections.defaultdict(int); cds = collections.defaultdict(int); altre = collections.defaultdict(int)
for fn in sorted(glob.glob(os.path.join(B, 'raw', 'siope_milano', 'ENTRATE_*_milano.csv'))):
    for r in csv.DictReader(open(fn, encoding='utf-8')):
        a, m, c, v = int(r['anno']), int(r['mese']), r['codice'], int(r['importo'])
        if c == '3132' or re.fullmatch(r'3\.02\.0[1-4]\.01\.001', c): tutte[a] += v   # tutte le sanzioni (fino al 2018)
        if re.fullmatch(r'3\.02\.0[1-4]\.01\.004', c):
            cds[a] += v; mens[(a, m)] += v                                          # solo codice della strada (dal 2019)
        if a >= 2019 and re.fullmatch(r'3\.02\.0[1-4]\.01\.(002|003|999)', c): altre[a] += v
tutte = {a: v / 100 for a, v in tutte.items()}; cds = {a: v / 100 for a, v in cds.items()}; altre = {a: v / 100 for a, v in altre.items()}
anni = list(range(1998, 2026))
acc, accf, inc, incf, comp, res, rap = [], [], [], [], [], [], []
for a in anni:
    # dovuto
    if a in mi and a <= 2014: x, f = mi[a]['acc'], 'ministero'
    elif a in com: x, f = com[a], 'comune'
    elif a in mi: x, f = mi[a]['acc'], 'ministero'
    else: x, f = None, None
    acc.append(x); accf.append(f)
    # incassato
    if a in mi: x, f = mi[a]['comp'] + mi[a]['res'], 'ministero'; comp.append(mi[a]['comp']); res.append(mi[a]['res'])
    else:
        comp.append(None); res.append(None)
        if a in (2016, 2017, 2018): x, f = tutte[a], 'siope_tutte_le_sanzioni'
        elif a >= 2019: x, f = cds[a], 'siope_codice_della_strada'
        else: x, f = None, None
    inc.append(x); incf.append(f)
    # rapporto incassato/dovuto, solo dove le misure sono omogenee: 2004-2015 (Ministero) e 2019-2025 (SIOPE solo codice della strada)
    rap.append(round(100 * x / acc[-1], 1) if x and acc[-1] and f in ('ministero', 'siope_codice_della_strada') and a >= 2004 else None)
siope_chk = {a: round(tutte[a] / 1e6, 3) for a in range(2010, 2019) if a in tutte}
D = dict(
  meta=dict(unita='milioni di euro', scarico='2026-12-10',
    nota_incassato='incassato = soldi entrati in cassa nell\'anno (Ministero: competenza + residui; SIOPE: somma dei 12 mesi, importi in centesimi nel file originale)',
    controllo_centesimi='SIOPE 2024 codice 3.02.02.01.004: somma dei 12 mesi = 204.576.769,50 euro = relazione sui proventi 2024 del Comune, al centesimo'),
  anni=anni, dovuto=[M(x) for x in acc], dovuto_fonte=accf, incassato=[M(x) for x in inc], incassato_fonte=incf,
  inc_competenza=[M(x) for x in comp], inc_residui=[M(x) for x in res], rapporto_pct=rap,
  siope_tutte_le_sanzioni=siope_chk, siope_altre_sanzioni_dal_2019={a: round(altre[a] / 1e6, 3) for a in altre},
  autovelox=dict(anni=sorted(rel_vel), velocita=[M(rel_vel[a]) for a in sorted(rel_vel)], totale=[M(rel_tot[a]) for a in sorted(rel_tot)],
                 quota_pct=[round(100 * rel_vel[a] / rel_tot[a], 1) for a in sorted(rel_vel)]),
  mesi={str(a): [round(mens[(a, m)] / 1e8, 3) for m in range(1, 13)] for a in range(2019, 2026)})
json.dump(D, open(os.path.join(OUT, 'multe_serie.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
with open(os.path.join(OUT, 'multe_serie.csv'), 'w', encoding='utf-8', newline='\n') as f:
    w = csv.writer(f, delimiter=';')
    w.writerow(['anno', 'dovuto_euro', 'fonte_dovuto', 'incassato_euro', 'fonte_incassato', 'incassato_in_competenza_euro', 'incassato_su_residui_euro', 'incassato_su_dovuto_percento', 'di_cui_autovelox_euro'])
    for i, a in enumerate(anni):
        w.writerow([a, '' if acc[i] is None else '%.2f' % acc[i], accf[i] or '', '' if inc[i] is None else '%.2f' % inc[i], incf[i] or '',
                    '' if comp[i] is None else '%.2f' % comp[i], '' if res[i] is None else '%.2f' % res[i], '' if rap[i] is None else rap[i], '%.2f' % rel_vel[a] if a in rel_vel else ''])
with open(os.path.join(OUT, 'multe_mesi.csv'), 'w', encoding='utf-8', newline='\n') as f:
    w = csv.writer(f, delimiter=';'); w.writerow(['anno', 'mese', 'incassato_euro'])
    for a in range(2019, 2026):
        for m in range(1, 13): w.writerow([a, m, '%.2f' % (mens[(a, m)] / 100)])
for i, a in enumerate(anni): print(a, acc[i] and round(acc[i]/1e6, 1), accf[i], inc[i] and round(inc[i]/1e6, 1), incf[i], rap[i])
print(D['autovelox']); print(siope_chk, D['siope_altre_sanzioni_dal_2019'])
