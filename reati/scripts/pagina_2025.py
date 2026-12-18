"""Dati della pagina 'Reati denunciati' aggiornati al 2025, piu' il capitolo 'Milano e le altre citta'' (rapine, borseggi, scippi).
Uso: python -I -X utf8 reati/scripts/pagina_2025.py
Scrive in docs/reati/data/ file NUOVI con il suffisso _2025 (i file senza suffisso servono alla pagina gia' pubblicata e non si toccano).

FONTE
- ISTAT, "Delitti denunciati dalle forze di polizia all'autorita' giudiziaria" (DCCV_DELITTIPS), CC BY 4.0:
  * scarico del 1/11/2026 in reati/raw/istat/: 2006-2024, tutte le province (_9), 12 grandi comuni (_8), conteggi (_1);
  * scarico del 2/12/2026 in istat_scarico_2026-12/raw/73_67_DF_DCCV_DELITTIPS_{1,8,9}__*.csv: 2006-2025, ma solo
    Italia, Lombardia, provincia e comune di Milano, Monza e Brianza, Torino, Genova, Bergamo, Brescia, Bologna, Firenze, Roma,
    Napoli (province) e i comuni di Torino, Genova, Bologna, Firenze, Roma, Napoli.
  Negli anni comuni ai due scarichi i valori devono essere identici (controllo 1): dove ci sono tutti e due vale il nuovo.
- Comune di Milano ds564 (2004-2023), gia' pulito da build.py in reati/pulito/milano_comune_ds564.csv.
- Turisti del comune: turisti/pulito/riepilogo_italiani_stranieri.csv (Comune di Milano). Pendolari: censimento 2011 (Comune di Milano ds395, ds345).

METODO (lo stesso di build.py, analisi.py, pagina.py, pagina_v2_dati.py)
- tasso = denunce / popolazione implicita x 100.000, con popolazione implicita = denunce totali / tasso totale pubblicato x 100.000.
- Milano + Monza: somma di denunce e popolazione delle due province dal 2011 (fino al 2010 la provincia di Milano comprendeva Monza).
- Le voci non si sommano tra livelli diversi: le quote sono sempre una voce sul suo totale (borseggi su borseggi d'Italia, ecc.).

CONTROLLI (il programma si ferma se uno fallisce)
1. i due scarichi coincidono negli anni comuni;
2. per il 2006-2024 ogni file nuovo coincide con il file gia' pubblicato (serie_totale.json, tipi_comune.json, ...): stesso metodo, stessi numeri;
3. rapine in strada <= rapine; borseggi + scippi <= furti; il tasso pubblicato per rapine, borseggi e scippi torna con numero / popolazione;
4. il tasso provinciale (secondo file, DELITTIPS_9) da' lo stesso ordine Milano-Napoli del tasso comunale.

LIMITI
- Per il 2025 non c'e' la classifica di tutte le province (lo scarico ha 10 province): rango_province_tutte.json resta al 2024.
- Per il 2025 i grandi comuni sono 7 su 12 (mancano Venezia, Verona, Bari, Catania, Palermo).
"""
import csv, json, glob, os, collections

QUI = os.path.dirname(os.path.abspath(__file__))
R = os.path.dirname(QUI)
M = os.path.dirname(R)
OLD = os.path.join(R, 'raw', 'istat')
NEW = os.path.join(M, 'istat_scarico_2026-12', 'raw')
PUL = os.path.join(R, 'pulito')
OUT = os.path.join(M, 'docs', 'reati', 'data')
ULT = 2025
YEARS = list(range(2006, ULT + 1))
VECCHI = list(range(2006, 2025))


def rd(p):
    return list(csv.DictReader(open(p, encoding='utf-8-sig')))


def dump(name, obj):
    with open(os.path.join(OUT, name), 'w', encoding='utf-8', newline='') as f:
        json.dump(obj, f, ensure_ascii=False, separators=(',', ':'))


def wcsv(name, rows):
    with open(os.path.join(OUT, name), 'w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, list(rows[0].keys())); w.writeheader(); w.writerows(rows)


def check(nome, ok, info=''):
    print(('OK     ' if ok else 'ERRORE ') + nome, info)
    if not ok:
        raise SystemExit(1)


def vecchio(name):
    return json.load(open(os.path.join(OUT, name), encoding='utf-8'))


cl = json.load(open(os.path.join(R, 'raw', 'probe', 'codelists.json'), encoding='utf8'))
AREA, TIPO = cl['CL_ITTER107'], cl['CL_REATI_PS']


def tipo_label(c):
    return TIPO[c][0].upper() + TIPO[c][1:]


# ---------------------------------------------------------------- 1. lettura e fusione dei due scarichi
cnt, rate = {}, {}
sovrapposti, diversi = 0, []


def carica(path, nuovo):
    global sovrapposti
    for r in rd(path):
        if r['Y_KNOWN_OFFENDER_IDEN'] != '9' or r['REFERENCE_PERIOD_CRIME'] != 'YRDUR' or r['OBS_VALUE'] == '':
            continue
        D = cnt if r['DATA_TYPE'] == 'CRIMEN' else rate if r['DATA_TYPE'] == 'CRIMET' else None
        if D is None:
            continue
        k = (r['REF_AREA'], int(r['TIME_PERIOD']), r['TYPE_CRIME']); v = float(r['OBS_VALUE'])
        if nuovo and k in D:
            sovrapposti += 1
            if abs(D[k] - v) > 1e-9:
                diversi.append((k, D[k], v))
        D[k] = v


for fn in ['df1_CRIMEN_7aree_tutti_tipi.csv', 'df1_CRIMEN_6comuni_tutti_tipi.csv', 'df1_CRIMEN_tutte_aree_TOT.csv',
           'df8_grandi_comuni_CRIMET.csv', 'df9_CRIMET_tutte_aree.csv']:
    carica(os.path.join(OLD, fn), False)
nuovi = sorted(glob.glob(os.path.join(NEW, '73_67_DF_DCCV_DELITTIPS_[189]__*.csv')))
for f in nuovi:
    carica(f, True)
check('1. scarichi del 1/11 e del 2/12 identici negli anni comuni', not diversi and sovrapposti > 30000, f'{sovrapposti} valori confrontati, {len(diversi)} diversi')

pop = {}
for (a, y, t), n in cnt.items():
    if t == 'TOT' and rate.get((a, y, 'TOT')):
        pop[(a, y)] = n / rate[(a, y, 'TOT')] * 100000


def comb(y, t='TOT'):
    """Milano + Monza e Brianza, confini fino al 2010 (solo totale)."""
    if y <= 2010:
        return cnt.get(('ITC45', y, t)), pop.get(('ITC45', y))
    a, b = cnt.get(('ITC45', y, t)), cnt.get(('IT108', y, t))
    pa, pb = pop.get(('ITC45', y)), pop.get(('IT108', y))
    return (a + b if a is not None and b is not None else None), (pa + pb if pa and pb else None)


def n_(c, y, t='TOT'):
    if c == 'ITC45+IT108':
        return comb(y, t)[0]
    v = cnt.get((c, y, t)); return None if v is None else int(v)


def r2(c, y, t='TOT'):
    """tasso calcolato con 2 decimali, come la colonna per_100mila di build.py"""
    if c == 'ITC45+IT108':
        n, p = comb(y, t)
    else:
        n, p = cnt.get((c, y, t)), pop.get((c, y))
    return float(f'{n / p * 100000:.2f}') if (n is not None and p) else None


def r1(x):
    return None if x is None else round(x, 1)


def pc(a, b):
    return None if (a is None or b is None or a == 0) else round((b / a - 1) * 100, 1)


for c in ['IT', 'ITC45', 'IT108', '015146', '063049', '058091', '001272', '037006', '048017', '010025', 'ITE43', 'ITF33', 'ITC11', 'ITD55', 'ITE14']:
    check(f'dato 2025 presente per {c}', (c, ULT) in pop, round(pop.get((c, ULT), 0)))

# ---------------------------------------------------------------- 2. tabella lunga (file scaricabile) + controllo con quella pubblicata
GRUPPO = {
    'TOT': 'totale',
    'THEFT': 'furti', 'PICKTHEF': 'furti', 'BAGTHEF': 'furti', 'BURGTHEF': 'furti', 'SHOPTHEF': 'furti', 'VEHITHEF': 'furti',
    'CARTHEF': 'furti', 'MOPETHEF': 'furti', 'MOTORTHEF': 'furti', 'TRUCKTHEF': 'furti', 'ARTTHEF': 'furti',
    'ROBBER': 'rapine', 'HOUSEROB': 'rapine', 'BANKROB': 'rapine', 'POSTROB': 'rapine', 'SHOPROB': 'rapine', 'STREETROB': 'rapine',
    'INTENHOM': 'contro la persona', 'ATTEMPHOM': 'contro la persona', 'CULPINJU': 'contro la persona', 'BLOWS': 'contro la persona',
    'MENACE': 'contro la persona', 'OFFENCE': 'contro la persona', 'KIDNAPP': 'contro la persona',
    'RAPE': 'sessuali', 'RAPEUN18': 'sessuali', 'CORRUPUN18': 'sessuali', 'PROSTI': 'sessuali', 'PORNO': 'sessuali',
    'SWINCYB': 'frodi e informatici', 'CYBERCRIM': 'frodi e informatici', 'DRUG': 'stupefacenti'}
PROV7 = {'IT': 'Italia', 'ITC45': 'Milano (provincia)', 'IT108': 'Monza e della Brianza (provincia)', 'ITE43': 'Roma (provincia)',
         'ITC11': 'Torino (provincia)', 'ITF33': 'Napoli (provincia)', 'ITD55': 'Bologna (provincia)', 'ITE14': 'Firenze (provincia)'}
COM6 = {'015146': 'Milano (comune)', '058091': 'Roma (comune)', '001272': 'Torino (comune)', '063049': 'Napoli (comune)',
        '037006': 'Bologna (comune)', '048017': 'Firenze (comune)'}
COLS = ['anno', 'codice_istat', 'territorio', 'livello', 'tipo_codice', 'tipo_delitto', 'gruppo', 'denunce', 'per_100mila',
        'per_100mila_pubblicato_istat', 'popolazione_istat_implicita']
lunga = []


def riga(code, name, liv, y, t):
    n = cnt.get((code, y, t)); p = pop.get((code, y)); pr = rate.get((code, y, t))
    return {'anno': y, 'codice_istat': code, 'territorio': name, 'livello': liv, 'tipo_codice': t, 'tipo_delitto': tipo_label(t),
            'gruppo': GRUPPO.get(t, 'altro'), 'denunce': int(n) if n is not None else '',
            'per_100mila': f'{n / p * 100000:.2f}' if (n is not None and p) else '', 'per_100mila_pubblicato_istat': pr if pr is not None else '',
            'popolazione_istat_implicita': int(round(p)) if p else ''}


for code, name in PROV7.items():
    if code == 'IT108':
        continue
    for (a, y, t) in sorted(k for k in cnt if k[0] == code and k[2] in TIPO):
        lunga.append(riga(code, name, 'Italia' if code == 'IT' else 'provincia', y, t))
for code, name in COM6.items():
    for (a, y, t) in sorted(k for k in cnt if k[0] == code and k[2] in TIPO):
        lunga.append(riga(code, name, 'comune', y, t))
for y in YEARS:
    if ('IT108', y, 'TOT') in cnt:
        lunga.append(riga('IT108', PROV7['IT108'], 'provincia', y, 'TOT'))
for y in YEARS:
    n, p = comb(y)
    lunga.append({'anno': y, 'codice_istat': 'ITC45+IT108', 'territorio': 'Milano + Monza e Brianza (confini fino al 2010)',
                  'livello': 'provincia (ricostruita)', 'tipo_codice': 'TOT', 'tipo_delitto': tipo_label('TOT'), 'gruppo': 'totale',
                  'denunce': int(n), 'per_100mila': f'{n / p * 100000:.2f}', 'per_100mila_pubblicato_istat': '', 'popolazione_istat_implicita': int(round(p))})
# controllo 2a: le righe 2006-2024 coincidono con la tabella pulita del 1/11 (stesso file scaricabile di oggi)
vk = {(r['anno'], r['codice_istat'], r['tipo_codice']): r for r in rd(os.path.join(PUL, 'delitti_tipo_territorio_anno.csv'))}
bad = 0; conf = 0
for r in lunga:
    k = (str(r['anno']), r['codice_istat'], r['tipo_codice'])
    if r['anno'] <= 2024:
        o = vk.get(k)
        conf += 1
        if o is None or any(str(r[c]) != o[c] for c in ['denunce', 'per_100mila', 'popolazione_istat_implicita']):
            bad += 1
check('2a. tabella lunga 2006-2024 uguale a quella pubblicata', bad == 0 and conf == len(vk), f'{conf} righe confrontate su {len(vk)}, {bad} diverse')
lunga.sort(key=lambda r: (r['anno'], r['codice_istat'], r['tipo_codice']))
wcsv('delitti_tipo_territorio_anno_2025.csv', lunga)

# ---------------------------------------------------------------- 3. serie del tasso totale
KEYS = [('milano_monza', 'ITC45+IT108'), ('milano_prov', 'ITC45'), ('milano_comune', '015146'), ('roma', 'ITE43'), ('torino', 'ITC11'),
        ('napoli', 'ITF33'), ('bologna', 'ITD55'), ('firenze', 'ITE14'), ('italia', 'IT')]
serie = {'anni': YEARS, 'tasso': {k: [r1(r2(c, y)) for y in YEARS] for k, c in KEYS}, 'denunce': {k: [n_(c, y) for y in YEARS] for k, c in KEYS}}
o = vecchio('serie_totale.json')
check('2b. serie_totale 2006-2024 uguale', all(serie['tasso'][k][:19] == o['tasso'][k] and serie['denunce'][k][:19] == o['denunce'][k] for k, _ in KEYS))
dump('serie_totale_2025.json', serie)

# ---------------------------------------------------------------- 4. denunce assolute nel comune, 2004-2025
ds564 = rd(os.path.join(PUL, 'milano_comune_ds564.csv'))
ds = {int(r['anno']): {'n': int(r['denunce_comune']), 'res': int(r['residenti_comune_31dic']) if r['residenti_comune_31dic'] else None}
      for r in ds564 if r['tipo_codice'] == 'TOT'}
for y in (2024, ULT):
    ds[y] = {'n': n_('015146', y), 'res': None}
anni_c = sorted(ds)
picco = max(anni_c, key=lambda y: ds[y]['n']); minimo = min(anni_c, key=lambda y: ds[y]['n'])
den = {'anni': anni_c, 'denunce': [ds[y]['n'] for y in anni_c], 'residenti_anagrafe': [ds[y]['res'] for y in anni_c],
       'picco': {'anno': picco, 'n': ds[picco]['n']}, 'minimo': {'anno': minimo, 'n': ds[minimo]['n']},
       'var_ultimo_su_2004_pc': round((ds[ULT]['n'] / ds[2004]['n'] - 1) * 100, 1), 'var_ultimo_su_picco_pc': round((ds[ULT]['n'] / ds[picco]['n'] - 1) * 100, 1)}
o = vecchio('denunce_comune.json')
check('2c. denunce del comune 2004-2024 uguali', den['denunce'][:21] == o['denunce'] and den['residenti_anagrafe'][:21] == o['residenti_anagrafe'])
dump('denunce_comune_2025.json', den)

# ---------------------------------------------------------------- 5. tipi per il comune di Milano
KEYT = ['THEFT', 'PICKTHEF', 'BAGTHEF', 'BURGTHEF', 'VEHITHEF', 'SHOPTHEF', 'CARTHEF', 'MOTORTHEF', 'MOPETHEF', 'ROBBER', 'STREETROB',
        'INTENHOM', 'ATTEMPHOM', 'CULPINJU', 'BLOWS', 'MENACE', 'RAPE', 'RAPEUN18', 'SWINCYB', 'CYBERCRIM', 'DRUG', 'DAMAGE', 'EXTORT', 'ARSON',
        'COUNTER', 'RECEIV', 'MONEYLAU', 'OTHCRIM']
tipi = []
for t in KEYT:
    row = {'codice': t, 'nome': tipo_label(t), 'gruppo': GRUPPO.get(t, 'altro')}
    for y in (2006, 2019, 2020, 2024, ULT):
        row[f'den_{y}'] = n_('015146', y, t); row[f'tasso_{y}'] = r1(r2('015146', y, t))
        row[f'it_tasso_{y}'] = r1(r2('IT', y, t)); row[f'prov_tasso_{y}'] = r1(r2('ITC45', y, t))
    for a, b in [(2006, ULT), (2019, ULT), (2019, 2020), (2024, ULT)]:
        row[f'var_{a}_{b}'] = pc(r2('015146', a, t), r2('015146', b, t))
        row[f'it_var_{a}_{b}'] = pc(r2('IT', a, t), r2('IT', b, t))
    row[f'quota_{ULT}'] = round(n_('015146', ULT, t) / n_('015146', ULT) * 100, 1) if n_('015146', ULT, t) else None
    tipi.append(row)
o = {r['codice']: r for r in vecchio('tipi_comune.json')}
bad = []
for row in tipi:
    v = o[row['codice']]
    for y in (2006, 2019, 2020, 2024):
        for k in ('den', 'tasso', 'it_tasso', 'prov_tasso'):
            if row[f'{k}_{y}'] != v[f'{k}_{y}']:
                bad.append((row['codice'], k, y))
    for a, b in [(2006, 2024), (2019, 2024), (2019, 2020)]:
        if pc(r2('015146', a, row['codice']), r2('015146', b, row['codice'])) != v[f'var_{a}_{b}']:
            bad.append((row['codice'], 'var', a, b))
check('2d. tipi_comune 2006-2024 uguali', not bad, bad[:5])
dump('tipi_comune_2025.json', tipi)
wcsv('variazioni_2025.csv', [{'tipo_codice': r['codice'], 'tipo_delitto': r['nome'], 'denunce_2006': r['den_2006'], 'denunce_2019': r['den_2019'],
                               'denunce_2024': r['den_2024'], f'denunce_{ULT}': r[f'den_{ULT}'], f'per100k_{ULT}': r[f'tasso_{ULT}'],
                               f'var_per100k_2006_{ULT}_%': r[f'var_2006_{ULT}'], f'var_per100k_2019_{ULT}_%': r[f'var_2019_{ULT}'],
                               f'italia_var_per100k_2019_{ULT}_%': r[f'it_var_2019_{ULT}']} for r in tipi])

# ---------------------------------------------------------------- 6. le 100 denunce (come pagina_v2_dati.py)
GRUPPI = [('furti', 'Furti', ['THEFT']), ('danni', 'Danneggiamenti', ['DAMAGE']), ('truffe', 'Truffe e delitti informatici', ['SWINCYB', 'CYBERCRIM']),
          ('persona', 'Rapine e violenze alle persone', ['ROBBER', 'INTENHOM', 'ATTEMPHOM', 'CULPINJU', 'BLOWS', 'MENACE', 'RAPE', 'RAPEUN18']),
          ('droga', 'Stupefacenti', ['DRUG'])]
cento = {'anni': YEARS, 'gruppi': [{'id': g[0], 'nome': g[1]} for g in GRUPPI] + [{'id': 'altri', 'nome': 'Tutto il resto'}]}
for k, c in [('milano', '015146'), ('italia', 'IT')]:
    ser = {'totale': [n_(c, a) for a in YEARS]}; usati = [0] * len(YEARS)
    for gid, _, cod in GRUPPI:
        v = [sum(n_(c, a, x) for x in cod) for a in YEARS]; ser[gid] = v; usati = [p + q for p, q in zip(usati, v)]
    ser['altri'] = [n_(c, a) - u for a, u in zip(YEARS, usati)]
    check(f'cento denunce {k}: il resto e\' sempre positivo', all(x > 0 for x in ser['altri']))
    cento[k] = ser
o = vecchio('cento_denunce.json')
check('2e. cento_denunce 2006-2024 uguali', all(cento[k][g][:19] == o[k][g] for k in ('milano', 'italia') for g in o[k]))
dump('cento_denunce_2025.json', cento)

# ---------------------------------------------------------------- 7. differenza con l'Italia per tipo (come analisi.py, sezione 9)
NAMEDIV = {'015146': 'Milano comune', 'ITC45': 'Milano prov.', 'ITE43': 'Roma prov.'}
TOPS = ['THEFT', 'DAMAGE', 'SWINCYB', 'CYBERCRIM', 'ROBBER', 'DRUG', 'CULPINJU', 'BLOWS', 'MENACE', 'RAPE', 'INTENHOM', 'ATTEMPHOM', 'EXTORT', 'RECEIV', 'OTHCRIM']
div, divcsv = {}, []
for y in (2019, 2024, ULT):
    for c, nm in NAMEDIV.items():
        gap = r2(c, y) - r2('IT', y); used = 0; gr = []
        for t in TOPS:
            d = r2(c, y, t) - r2('IT', y, t); used += d
            gr.append({'nome': tipo_label(t), 'diff': round(d, 1), 'quota': round(d / gap * 100, 1)})
        gr.append({'nome': 'Tutti gli altri tipi', 'diff': round(gap - used, 1), 'quota': round((gap - used) / gap * 100, 1)})
        gr.sort(key=lambda g: -g['diff'])
        div.setdefault(str(y), {})[nm] = {'divario': round(gap, 1), 'gruppi': gr}
        divcsv += [{'anno': y, 'territorio': nm, 'tipo_delitto': g['nome'], 'diff_per100k_vs_italia': g['diff'], 'quota_del_divario_%': g['quota'],
                    'divario_totale': round(gap, 1)} for g in gr]
o = vecchio('divario.json')
check('2f. divario 2019 e 2024 uguale', all(div[a] == o[a] for a in ('2019', '2024')))
dump('divario_2025.json', div)
wcsv('divario_2025.csv', divcsv)

# ---------------------------------------------------------------- 8. grandi comuni (tasso pubblicato)
gc = {}
for y in YEARS:
    s = sorted([(a, v) for (a, yy, t), v in rate.items() if yy == y and t == 'TOT' and len(a) == 6 and a.isdigit()], key=lambda kv: -kv[1])
    gc[str(y)] = [{'nome': AREA[a], 'tasso': round(v, 1), 'rango': i + 1} for i, (a, v) in enumerate(s)]
o = vecchio('grandi_comuni.json')
check('2g. grandi comuni 2006-2024 uguali', all(gc[str(y)] == o['per_anno'][str(y)] for y in VECCHI))
check('grandi comuni 2025: 7 comuni', len(gc[str(ULT)]) == 7, [x['nome'] for x in gc[str(ULT)]])
dump('grandi_comuni_2025.json', {'anni': YEARS, 'per_anno': gc, 'n_comuni': {y: len(gc[str(y)]) for y in YEARS}})

# ---------------------------------------------------------------- 9. persone presenti (come analisi.py, sezione 6)
tur = {int(r['anno']): float(r['pres_tot']) for r in rd(os.path.join(M, 'turisti', 'pulito', 'riepilogo_italiani_stranieri.csv'))}


def readsc(p, enc, delim, col):
    rows = list(csv.reader(open(p, encoding=enc), delimiter=delim))
    return sum(float(r[col].replace(',', '.')) for r in rows[1:])


inflow = readsc(os.path.join(R, 'raw', 'comune_ds395', 'x', '395_14_Pendolarismo_perMI_caratteristiche.csv'), 'latin-1', ';', 8)
outflow = readsc(os.path.join(R, 'raw', 'comune_ds345', 'ds345.csv'), 'utf-8-sig', ';', 7)
righe = []
for y in YEARS:
    nn = n_('015146', y); p_ = int(round(pop[('015146', y)])); ta = tur[y] / 365 if y in tur else None
    righe.append({'anno': y, 'denunce': nn, 'residenti': p_, 'turisti_giorno': round(ta) if ta is not None else None, 'solo_residenti': round(nn / p_ * 1e5, 1),
                  'con_turisti': round(nn / (p_ + ta) * 1e5, 1) if ta is not None else None,
                  'con_turisti_e_saldo': round(nn / (p_ + ta + (inflow - outflow)) * 1e5, 1) if ta is not None else None,
                  'con_turisti_e_entrata': round(nn / (p_ + ta + inflow) * 1e5, 1) if ta is not None else None})
o = vecchio('presenti_milano.json')
check('2h. presenti 2006-2024 uguali', righe[:19] == o['righe'] and round(inflow) == o['pendolari_2011']['entrata'] and round(outflow) == o['pendolari_2011']['uscita'])
check('turisti del 2025 presenti', righe[-1]['turisti_giorno'] is not None, righe[-1])
pres = {'pendolari_2011': o['pendolari_2011'], 'righe': righe}
dump('presenti_milano_2025.json', pres)
wcsv('presenti_milano_2025.csv', righe)

# ---------------------------------------------------------------- 10. omicidi
hom = {'anni': list(range(2004, ULT + 1)), 'comune': {}, 'italia': {}}
for r in ds564:
    if r['tipo_codice'] == 'INTENHOM':
        hom['comune'][int(r['anno'])] = int(r['denunce_comune'])
for y in (2024, ULT):
    hom['comune'][y] = n_('015146', y, 'INTENHOM')
for y in YEARS:
    hom['italia'][y] = n_('IT', y, 'INTENHOM')
hom.update({'tasso_comune': r1(r2('015146', ULT, 'INTENHOM')), 'tasso_italia': r1(r2('IT', ULT, 'INTENHOM')), 'tasso_prov': r1(r2('ITC45', ULT, 'INTENHOM')),
            'rapporto_comune_italia': round(r2('015146', ULT, 'INTENHOM') / r2('IT', ULT, 'INTENHOM'), 2),
            'rapporto_comune_italia_prima': round(r2('015146', ULT - 1, 'INTENHOM') / r2('IT', ULT - 1, 'INTENHOM'), 2),
            # tassi con 2 decimali (18/12/2026): la nota della pagina li scrive cosi', perche' arrotondare a 1 decimale
            # il valore gia' arrotondato a 2 sbaglia (0,9519 -> 0,95 -> 0,9 invece di 1,0)
            'tasso2': {'comune': {y: r2('015146', y, 'INTENHOM') for y in (ULT - 1, ULT)},
                       'italia': {y: r2('IT', y, 'INTENHOM') for y in (ULT - 1, ULT)}}})
o = vecchio('omicidi.json')
check('2i. omicidi 2004-2024 uguali', hom['rapporto_comune_italia_prima'] == o['rapporto_comune_italia_2024'] and all(hom['comune'][y] == o['comune'][str(y)] for y in range(2004, 2025)) and all(hom['italia'][y] == o['italia'][str(y)] for y in VECCHI))
mx = max(hom['comune'].values())
hom['massimo'] = {'n': mx, 'anni': [y for y in hom['anni'] if hom['comune'][y] == mx]}
dump('omicidi_2025.json', hom)

# ---------------------------------------------------------------- 11. numeri della scheda e confronto 2025 tra le province presenti
PROV25 = sorted([a for (a, y) in pop if y == ULT and a in AREA and ((len(a) == 5 and a[2] in 'CDEFG') or a == 'IT108')])
prov25 = sorted([{'nome': AREA[a], 'tasso': round(rate[(a, ULT, 'TOT')], 1)} for a in PROV25], key=lambda x: -x['tasso'])
riep = {
    'scaricato': '2026-12-02', 'ultimo_anno': ULT,
    'popolazione_comune_su_provincia': round(pop[('015146', ULT)] / pop[('ITC45', ULT)] * 100, 1),
    'denunce_comune_su_provincia': round(n_('015146', ULT) / n_('ITC45', ULT) * 100, 1),
    'monza_salto': {'pop_2010': int(round(pop[('ITC45', 2010)])), 'pop_2011': int(round(pop[('ITC45', 2011)])), 'monza_pop_2011': int(round(pop[('IT108', 2011)])),
                    'tasso_2010': r1(r2('ITC45', 2010)), 'tasso_2011': r1(r2('ITC45', 2011)), 'monza_2011': r1(r2('ITC45+IT108', 2011)),
                    'monza_2024': r1(r2('ITC45+IT108', 2024)), 'monza_ultimo': r1(r2('ITC45+IT108', ULT))},
    'borseggi_comune': n_('015146', ULT, 'PICKTHEF'), 'borseggi_al_giorno': round(n_('015146', ULT, 'PICKTHEF') / 365),
    'quota_furti': round(n_('015146', ULT, 'THEFT') / n_('015146', ULT) * 100, 1),
    'province_ultimo_anno': prov25, 'n_province_ultimo_anno': len(prov25),
    'sole24ore_2025': {'milano_oltre': 7000, 'var_pc': 0.6, 'firenze': 6374,
                       'fonte': 'LaPresse 12/10/2026, dati del Dipartimento di Pubblica sicurezza forniti in esclusiva al Sole 24 Ore',
                       'istat_milano': r1(rate[('ITC45', ULT, 'TOT')]), 'istat_var_pc': pc(rate[('ITC45', 2024, 'TOT')], rate[('ITC45', ULT, 'TOT')]),
                       'istat_firenze': r1(rate[('ITE14', ULT, 'TOT')])},
}
o = vecchio('riepilogo.json')
check('2l. Monza 2010-2011 e 2024 uguali', all(riep['monza_salto'][k] == o['monza_salto'][k] for k in o['monza_salto']) and r1(r2('ITC45+IT108', 2024)) == o['monza_salto']['monza_2024'])
check('province 2025: 10, Milano compresa', len(prov25) == 10 and any(x['nome'] == 'Milano' for x in prov25), [x['nome'] for x in prov25])
dump('riepilogo_2025.json', riep)

# ---------------------------------------------------------------- 12. capitolo nuovo: Milano e le altre citta' (WOW.md storie 1, 5, 7)
CIT = {'015146': 'Milano', '063049': 'Napoli', '058091': 'Roma', '001272': 'Torino', '037006': 'Bologna', '048017': 'Firenze', '010025': 'Genova'}
# controllo 3a: rapine in strada <= rapine; borseggi + scippi <= furti, in ogni territorio e anno
aree = {a for (a, y, t) in cnt}
check('3a. rapine in strada <= rapine', all(cnt[(a, y, 'STREETROB')] <= cnt[(a, y, 'ROBBER')] for a in aree for y in YEARS if (a, y, 'STREETROB') in cnt and (a, y, 'ROBBER') in cnt))
check('3a. borseggi + scippi <= furti', all(cnt[(a, y, 'PICKTHEF')] + cnt[(a, y, 'BAGTHEF')] <= cnt[(a, y, 'THEFT')] for a in aree for y in YEARS
                                             if all((a, y, t) in cnt for t in ('PICKTHEF', 'BAGTHEF', 'THEFT'))))
# controllo 3b: il tasso pubblicato torna con numero / popolazione implicita (scarto < 0,5%, i tassi sono arrotondati a un decimale)
sc = []
for a in list(CIT) + ['IT']:
    for t in ('ROBBER', 'PICKTHEF', 'BAGTHEF', 'STREETROB'):
        n, rr = cnt[(a, ULT, t)], rate[(a, ULT, t)]
        sc.append(abs(n / pop[(a, ULT)] * 1e5 / rr - 1))
check('3b. tassi 2025 pubblicati = numero / popolazione', max(sc) < 0.005, f'scarto massimo {max(sc) * 100:.3f}%')


def ser(a, t):
    return [n_(a, y, t) for y in YEARS]


rap_m, rap_n = ser('015146', 'ROBBER'), ser('063049', 'ROBBER')
sopra = [y for y, m, n in zip(YEARS, rap_m, rap_n) if m > n]
sorp = next(y for y in YEARS if all(rap_m[YEARS.index(z)] > rap_n[YEARS.index(z)] for z in YEARS if z >= y))
sc_m, sc_n, sc_r = ser('015146', 'BAGTHEF'), ser('063049', 'BAGTHEF'), ser('058091', 'BAGTHEF')
sorp_sc = next(y for y in YEARS if all(sc_m[YEARS.index(z)] > max(sc_n[YEARS.index(z)], sc_r[YEARS.index(z)]) for z in YEARS if z >= y))
tassi = {}
for a, nm in list(CIT.items()) + [('IT', 'Italia')]:
    tassi[nm] = {t: round(rate[(a, ULT, t)], 1) for t in ('ROBBER', 'PICKTHEF', 'BAGTHEF')}
# controllo 4: secondo file (tasso delle province, DELITTIPS_9): stesso ordine Milano-Napoli per le rapine.
# Per gli scippi l'ordine NON e' lo stesso (comune: Napoli sopra Milano; provincia: Milano sopra Napoli): nella pagina gli scippi
# si confrontano solo in numero e come andamento, mai "per abitante".
t = 'ROBBER'
check('4. ordine Milano-Napoli rapine 2025 uguale tra comuni e province',
      (rate[('015146', ULT, t)] > rate[('063049', ULT, t)]) == (rate[('ITC45', ULT, t)] > rate[('ITF33', ULT, t)]),
      f"comuni {rate[('015146', ULT, t)]} / {rate[('063049', ULT, t)]}; province {rate[('ITC45', ULT, t)]} / {rate[('ITF33', ULT, t)]}")
t = 'BAGTHEF'
print(f"NOTA   scippi ogni 100.000, 2025: comuni Milano {rate[('015146', ULT, t)]} / Napoli {rate[('063049', ULT, t)]}; "
      f"province Milano {rate[('ITC45', ULT, t)]} / Napoli {rate[('ITF33', ULT, t)]}: ordine diverso, non usare il confronto per abitante")
quota = lambda t: [round(m / i * 100, 1) for m, i in zip(ser('015146', t), ser('IT', t))]
citta = {
    'anni': YEARS,
    'rapine': {'Milano': rap_m, 'Napoli': rap_n, 'Roma': ser('058091', 'ROBBER'), 'Italia': ser('IT', 'ROBBER')},
    'rapine_strada': {'Milano': ser('015146', 'STREETROB'), 'Napoli': ser('063049', 'STREETROB')},
    'rapine_sorpasso': sorp, 'rapine_anni_milano_sopra': sopra,
    'borseggi': {'Milano': ser('015146', 'PICKTHEF'), 'Italia': ser('IT', 'PICKTHEF'), 'quota_milano': quota('PICKTHEF')},
    'scippi': {'Milano': sc_m, 'Napoli': sc_n, 'Roma': sc_r, 'Italia': ser('IT', 'BAGTHEF'), 'quota_milano': quota('BAGTHEF')},
    'scippi_sorpasso_napoli_roma': sorp_sc,
    'rapine_quota_milano': quota('ROBBER'),
    'furti_milano': ser('015146', 'THEFT'),
    'tassi_ultimo_anno': tassi,
    'tassi_province_ultimo_anno': {nm: {t: round(rate[(a, ULT, t)], 1) for t in ('ROBBER', 'PICKTHEF', 'BAGTHEF')}
                                   for a, nm in [('ITC45', 'Milano'), ('ITF33', 'Napoli'), ('ITE43', 'Roma'), ('IT', 'Italia')]},
    'popolazione_comune_su_italia': round(pop[('015146', ULT)] / pop[('IT', ULT)] * 100, 1),
}
dump('citta_2025.json', citta)

# ---------------------------------------------------------------- stampa dei numeri usati nei testi
print('\n== numeri 2025')
print('tasso totale: comune', serie['tasso']['milano_comune'][-1], 'Italia', serie['tasso']['italia'][-1], 'provincia', serie['tasso']['milano_prov'][-1],
      'Milano+Monza', serie['tasso']['milano_monza'][-1])
print('denunce comune', den['denunce'][-3:], 'picco', den['picco'], 'var su 2004', den['var_ultimo_su_2004_pc'], 'su picco', den['var_ultimo_su_picco_pc'])
print('variazione tasso comune 2006-2025', pc(r2('015146', 2006), r2('015146', ULT)), 'Italia', pc(r2('IT', 2006), r2('IT', ULT)))
print('presenti 2025', righe[-1], 'calo', round((righe[-1]['con_turisti_e_saldo'] / righe[-1]['solo_residenti'] - 1) * 100, 1))
print('grandi comuni 2025', gc[str(ULT)])
print('divario comune 2025', div[str(ULT)]['Milano comune']['divario'], [(g['nome'], g['quota']) for g in div[str(ULT)]['Milano comune']['gruppi'][:4]])
print('cento 2025 Milano', {g: cento['milano'][g][-1] for g in cento['milano']}, 'Italia', {g: cento['italia'][g][-1] for g in cento['italia']})
print('omicidi comune', {y: hom['comune'][y] for y in (2004, 2024, ULT)}, 'Italia', hom['italia'][ULT], 'tassi', hom['tasso_comune'], hom['tasso_italia'], hom['rapporto_comune_italia'], hom['massimo'])
print('riepilogo', {k: v for k, v in riep.items() if k not in ('province_ultimo_anno',)})
print('province 2025', prov25)
print('\n== tipi, comune, 2019 -> 2025 (denunce, var tasso), 2006 -> 2025')
for r in sorted(tipi, key=lambda r: -(r[f'var_2019_{ULT}'] or -999)):
    print(f"{r['codice']:10s} {r['nome'][:40]:40s} {r['den_2019']!s:>7} -> {r[f'den_{ULT}']!s:>7}  dal 2019 {r[f'var_2019_{ULT}']}%  dal 2006 {r[f'var_2006_{ULT}']}%  dal 2024 {r[f'var_2024_{ULT}']}%  Italia dal 2019 {r[f'it_var_2019_{ULT}']}%")
print('\n== capitolo citta')
for k in ('rapine', 'rapine_strada'):
    for c, v in citta[k].items():
        print(k, c, dict(zip(YEARS, v)))
print('sorpasso rapine', sorp, 'anni Milano sopra', sopra)
for k in ('borseggi', 'scippi'):
    for c, v in citta[k].items():
        print(k, c, dict(zip(YEARS, v)))
print('quota rapine Milano', dict(zip(YEARS, citta['rapine_quota_milano'])))
print('scippi: Milano sopra Napoli e Roma dal', sorp_sc)
print('tassi 2025', tassi)
print('tassi province 2025', citta['tassi_province_ultimo_anno'])
print('popolazione comune su Italia', citta['popolazione_comune_su_italia'])
print('furti Milano 2025', citta['furti_milano'][-1])
print('\nscritti:', sorted(f for f in os.listdir(OUT) if '_2025' in f))
for f in sorted(os.listdir(OUT)):
    if '_2025' in f:
        print(f'  {f}: {os.path.getsize(os.path.join(OUT, f)) // 1024} KB')
