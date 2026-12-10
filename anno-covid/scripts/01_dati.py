"""Cassa integrazione (CIG) 2020 della provincia di Milano e dell'Italia, per il capitolo «La cassa integrazione» della pagina L'anno del Covid.
Fonte: INPS, open data (opendata.inps.it), CC BY 4.0. Legge anno-covid/raw/ (CSV scaricati da scarica.py), scrive file NUOVI in docs/anno-covid/data/.
Uso: python -I -X utf8 01_dati.py   (si può rilanciare quante volte si vuole)"""
import os, json, csv
import pandas as pd
QUI = os.path.dirname(os.path.abspath(__file__))
R = os.path.dirname(os.path.dirname(QUI))
RAW = os.path.join(R, 'anno-covid', 'raw')
OUT = os.path.join(R, 'docs', 'anno-covid', 'data')
os.makedirs(OUT, exist_ok=True)

GRUPPI = [  # (etichetta, classi INPS)
    ('Meccaniche', ['Meccaniche']),
    ('Commercio al minuto', ['Commercio al minuto']),
    ('Commercio all’ingrosso', ['Commercio all\'ingrosso']),
    ('Professionisti, scuole, vigilanza', ['Attivita\' varie (Professionisti, artisti, scuole e istituti privati di istruzione, istituti di vigilanza, case di cura private']),
    ('Trasporti e comunicazioni', ['Trasporti e comunicazioni']),
    ('Chimica, gomma e plastica', ['Chimica, petrolchimica, gomma e materie plastiche']),
    ('Edilizia', ['Industria edile', 'Installazione impianti per l\'edilizia', 'Artigianato edile']),
    ('Alberghi e ristoranti', ['Alberghi, pubblici esercizi e attivita\' similari']),
]
m = pd.read_csv(os.path.join(RAW, 'ID-5642.csv'))
col = 'Totale ore autorizzate'
mi = m[m.Provincia == 'Milano'].copy()
mi['mese'] = mi['mese'].astype(int)
MESI = list(range(1, 9))
def serie(d):
    s = d.groupby('mese')[col].sum()
    return [int(round(s.get(k, 0))) for k in MESI]
tot = serie(mi)
tipo = {t: serie(mi[mi['Tipo di intervento'] == t]) for t in ['Ordinaria', 'Deroga', 'Straordinaria']}
usate = set()
gruppi = []
for nome, classi in GRUPPI:
    d = mi[mi['Classe di attività economica'].isin(classi)]
    usate |= set(classi)
    gruppi.append({'n': nome, 'm': serie(d)})
altri = mi[~mi['Classe di attività economica'].isin(usate)]
gruppi.append({'n': 'Tutti gli altri settori', 'm': serie(altri)})
for g in gruppi: g['t'] = sum(g['m'])
assert [sum(g['m'][i] for g in gruppi) for i in range(8)] == tot
ramo = {r: serie(mi[mi['ramo'] == r]) for r in ['Industria', 'Commercio', 'Edilizia', 'Artigianato', 'Settori vari']}
# Italia 2020 (stesso file) e quota di Milano
it = m.groupby(m['mese'].astype(int))[col].sum()
it20 = [int(round(it[k])) for k in MESI]
prov = m.groupby('Provincia')[col].sum().sort_values(ascending=False)
ordine = [{'p': p, 'ore': int(round(v))} for p, v in prov.head(8).items()]
# Italia 2019-2021 mensile (file nazionale)
n = pd.read_csv(os.path.join(RAW, 'ID-5720.csv'))
nz = {}
for a in (2019, 2020, 2021):
    s = n[n.Anno == a].groupby(n['Mese'].astype(int))[col].sum()
    nz[str(a)] = [int(round(s[k])) for k in sorted(s.index)]
assert nz['2020'][:8] == it20, 'il file nazionale e il file per provincia non coincidono'
J = {'mesi': MESI, 'milano': {'tot': tot, 'tipo': tipo, 'gruppi': gruppi, 'ramo': ramo,
     'operai': int(mi['ope'].sum()), 'impiegati': int(mi['imp'].sum())},
     'italia2020gen_ago': it20, 'province': ordine, 'italia': nz,
     'fonte': 'INPS, open data: CIG mensile per regione e provincia 2020; CIG ore autorizzate mensili 2019-2021 (CC BY 4.0)'}
json.dump(J, open(os.path.join(OUT, 'cig_2020_milano_italia.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
# csv scaricabile: provincia di Milano, per mese, tipo e classe di attività (punto e virgola)
rows = mi.groupby(['mese', 'Tipo di intervento', 'Classe di attività economica'])[col].sum().reset_index()
with open(os.path.join(OUT, 'cig_2020_milano_per_mese_tipo_settore.csv'), 'w', encoding='utf-8', newline='') as f:
    w = csv.writer(f, delimiter=';'); w.writerow(['mese_2020', 'tipo_di_cassa', 'classe_di_attivita', 'ore_autorizzate'])
    for r in rows.itertuples(index=False): w.writerow([r[0], r[1], r[2], int(round(r[3]))])
print('Milano gen-ago', sum(tot), 'Italia', sum(it20), 'quota %.1f%%' % (sum(tot) / sum(it20) * 100))
print('aprile', tot[3], 'gennaio', tot[0], 'rapporto %.1f' % (tot[3] / tot[0]))
print('quota aprile %.1f%%' % (tot[3] / it20[3] * 100))
for g in gruppi: print(g['n'][:35].ljust(36), [round(x / 1e6, 1) for x in g['m']], round(g['t'] / 1e6, 1))
print('operai', J['milano']['operai'], 'impiegati', J['milano']['impiegati'])
print('italia 2019 aprile', nz['2019'][3], '2020', nz['2020'][3], 'rapp %.1f' % (nz['2020'][3] / nz['2019'][3]))
print(os.path.getsize(os.path.join(OUT, 'cig_2020_milano_italia.json')), os.path.getsize(os.path.join(OUT, 'cig_2020_milano_per_mese_tipo_settore.csv')))
