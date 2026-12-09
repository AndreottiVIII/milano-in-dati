"""Costruisce i file di dati della pagina «Quanto prendono i pensionati» dai CSV ISTAT in raw/.
Fonte: ISTAT-INPS, Casellario dei pensionati, tabella 46_812_DF_DCAR_PENSIONATI2_2 (licenza CC BY 4.0).
Uso: python -I -X utf8 costruisci.py <cartella_pensioni> <cartella_dati_uscita> <indici_annui.csv del sito (costo-vita)>"""
import sys, os, csv, json
base, out, idx = sys.argv[1:4]
raw = os.path.join(base, 'raw')
os.makedirs(out, exist_ok=True)
nomi = json.load(open(os.path.join(raw, 'nomi_aree.json'), encoding='utf-8'))

CL = [('E_UN249_99', 'fino a 250'), ('E250-499_99', '250-500'), ('E500-749_99', '500-750'), ('E750-999_99', '750-1.000'),
      ('E1000-1249_99', '1.000-1.250'), ('E1250-1499_99', '1.250-1.500'), ('E1500-1749_99', '1.500-1.750'), ('E1750-1999_99', '1.750-2.000'),
      ('E2000-2249_99', '2.000-2.250'), ('E2250-2499_99', '2.250-2.500'), ('E2500-2999_99', '2.500-3.000'), ('E_GE3000', '3.000 e più')]
A12 = [('ITC45', 'Milano'), ('ITE43', 'Roma'), ('ITC11', 'Torino'), ('ITF33', 'Napoli'), ('ITD55', 'Bologna'), ('ITE14', 'Firenze'),
       ('ITC33', 'Genova'), ('ITD35', 'Venezia'), ('ITF42', 'Bari'), ('ITG12', 'Palermo'), ('ITC4', 'Lombardia'), ('IT', 'Italia')]

# ---- 1. dodici aree, per sesso, tutte le classi, 2015-2022
d = {}
for r in csv.DictReader(open(os.path.join(raw, 'pens_sesso_12aree.csv'), encoding='utf-8')):
    d[(r['REF_AREA'], r['DATA_TYPE'], r['MONTHLY_AMOUNT_CLASS'], r['SEX'], r['TIME_PERIOD'])] = float(r['OBS_VALUE'])
anni = [str(a) for a in range(2015, 2023)]
dati = {}
for a, nome in A12:
    dati[a] = {}
    for s in '129':
        dati[a][s] = {}
        for y in anni:
            n = d[(a, 'P_RSNU', 'TOTAL', s, y)]
            cl = [d[(a, 'P_RSNU', c, s, y)] for c, _ in CL]
            assert abs(sum(cl) - n) < 2, (a, s, y, sum(cl), n)   # le classi sommano al totale
            dati[a][s][y] = {'n': int(n), 'm': round(d[(a, 'AMEP_RS', 'TOTAL', s, y)]), 'cl': [int(x) for x in cl]}
json.dump({'anni': [int(y) for y in anni], 'classi': [{'c': c, 't': t} for c, t in CL],
           'aree': [{'id': a, 'nome': n} for a, n in A12], 'd': dati},
          open(os.path.join(out, 'sesso.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))

# ---- 2. tutte le province
p = {}
for r in csv.DictReader(open(os.path.join(raw, 'pens_tutte_aree.csv'), encoding='utf-8')):
    k = r['REF_AREA']
    if len(k) != 5 or k == 'ITTOT':
        continue
    p[(k, r['DATA_TYPE'], r['MONTHLY_AMOUNT_CLASS'], r['TIME_PERIOD'])] = float(r['OBS_VALUE'])
low = ['E_UN249_99', 'E250-499_99', 'E500-749_99', 'E750-999_99']
prov = []
for k in sorted({k[0] for k in p}):
    if (k, 'P_RSNU', 'TOTAL', '2022') not in p:
        continue
    o = {'id': k, 'nome': nomi[k].replace(' / Vallée d\'Aoste', '').replace('Bolzano / Bozen', 'Bolzano')}
    for y in ('2015', '2022'):
        if (k, 'P_RSNU', 'TOTAL', y) not in p:
            continue
        n = p[(k, 'P_RSNU', 'TOTAL', y)]
        o[y] = {'n': int(n), 'm': round(p[(k, 'AMEP_RS', 'TOTAL', y)]),
                'hi': round(p[(k, 'P_RSNU', 'E_GE3000', y)] / n * 100, 2),
                'lo': round(sum(p[(k, 'P_RSNU', c, y)] for c in low) / n * 100, 2)}
    prov.append(o)
json.dump({'prov': prov}, open(os.path.join(out, 'province_dati.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))

# ---- 3. prezzi (indice generale NIC, Italia, 2005=100: stessi numeri della pagina Quanto costa vivere a Milano)
ind = {}
for r in csv.DictReader(open(idx, encoding='utf-8'), delimiter=';'):
    ind[int(r['anno'])] = {'it': float(r['generale_italia']), 'mi': float(r['generale_milano'])}
json.dump({'nic': {str(a): ind[a] for a in range(2015, 2023)}}, open(os.path.join(out, 'prezzi.json'), 'w', encoding='utf-8'), separators=(',', ':'))

# ---- 4. tipi di pensione
t = {}
for r in csv.DictReader(open(os.path.join(raw, 'pens_tipo_sesso.csv'), encoding='utf-8')):
    if r['MONTHLY_AMOUNT_CLASS'] != 'TOTAL' or r['TIME_PERIOD'] != '2022':
        continue
    t[(r['REF_AREA'], r['PENSION_TYPE'], r['SEX'], r['DATA_TYPE'])] = float(r['OBS_VALUE'])
TIPI = [('OLSEN1', 'Vecchiaia e anzianità'), ('SURV', 'Superstiti (reversibilità)'), ('CIVDIS', 'Invalidità civile'),
        ('DISAB1', 'Invalidità previdenziale'), ('COMP', 'Indennitarie'), ('NOCONT', 'Pensioni sociali')]
tipi = {}
for a, nome in (('ITC45', 'Milano'), ('ITE43', 'Roma'), ('IT', 'Italia')):
    tipi[a] = {'nome': nome, 'tutti': {s: {'n': int(t[(a, 'ALL', s, 'P_RSNU')]), 'm': round(t[(a, 'ALL', s, 'AMEP_RS')])} for s in '129'}, 'tipi': []}
    for c, n in TIPI:
        tipi[a]['tipi'].append({'c': c, 't': n, **{s: {'n': int(t[(a, c, s, 'P_RSNU')]), 'm': round(t[(a, c, s, 'AMEP_RS')])} for s in '129'}})
json.dump({'tipi': tipi}, open(os.path.join(out, 'tipi.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print('ok', len(prov), 'province')
