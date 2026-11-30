# -*- coding: utf-8 -*-
"""
affluenza_terzi.py - Affluenza alla Camera 2018 e 2022 per terzi di quartieri ordinati per reddito (pagina "Voto e reddito").

FONTE:  docs/elezioni/data/nil/camera_2018-03-04.json e camera_2022-09-25.json (elettori "e" e votanti "vt" per quartiere, Comune di Milano, CC BY)
        docs/speranza-vita/data/nil.csv (reddito medio 2024 per CAP, assegnato al quartiere: MEF, CC BY 3.0)
        docs/anziani/data/quartieri.csv (residenti 2025: tengo i quartieri con almeno 5.000 residenti)
METODO: i 64 quartieri con almeno 5.000 residenti messi in fila per reddito e divisi in tre gruppi (a parita' di reddito,
        l'ordine e' quello del codice del quartiere); in ogni gruppo si SOMMANO elettori e votanti (non si fa la media
        delle percentuali), cosi' i quartieri piccoli pesano meno. Affluenza = votanti / elettori.
USCITA: docs/voto-reddito/data/affluenza_terzi.json e affluenza_terzi_quartieri.csv (separatore ; virgola decimale)
RIPARTENZA: veloce, riscrive tutto.
Lancio: python -I -X utf8 affluenza_terzi.py
"""
import os, json
import numpy as np, pandas as pd

QUI = os.path.dirname(os.path.abspath(__file__))
R = os.path.abspath(os.path.join(QUI, '..', '..'))
DATA = os.path.join(R, 'docs', 'voto-reddito', 'data')
EL = os.path.join(R, 'docs', 'elezioni', 'data', 'nil')

nil = pd.read_csv(os.path.join(R, 'docs', 'speranza-vita', 'data', 'nil.csv'), sep=';', decimal=',', encoding='utf-8-sig')
an = pd.read_csv(os.path.join(R, 'docs', 'anziani', 'data', 'quartieri.csv'), sep=';', encoding='utf-8-sig')
d = nil[['id_nil', 'nil', 'reddito_medio_2024_euro_per_CAP']].merge(an[['nil', 'quartiere', 'residenti_2025']], left_on='id_nil', right_on='nil')
d = d[d.residenti_2025 >= 5000].dropna(subset=['reddito_medio_2024_euro_per_CAP']).sort_values('id_nil').set_index('id_nil')
d = d.rename(columns={'reddito_medio_2024_euro_per_CAP': 'reddito'})

def el(nome):
    p = json.load(open(os.path.join(EL, nome + '.json'), encoding='utf-8'))['p']
    return pd.DataFrame({int(k): (v['e'], v['vt']) for k, v in p.items()}, index=['e', 'vt']).T

E18, E22 = el('camera_2018-03-04'), el('camera_2022-09-25')
d['e18'], d['vt18'] = E18.e.reindex(d.index), E18.vt.reindex(d.index)
d['e22'], d['vt22'] = E22.e.reindex(d.index), E22.vt.reindex(d.index)
d = d.dropna(subset=['e18', 'e22'])
print('quartieri:', len(d), '| elettori 2018:', int(d.e18.sum()), '| 2022:', int(d.e22.sum()))

d['terzo'] = pd.qcut(d.reddito.rank(method='first'), 3, labels=[1, 2, 3]).astype(int)   # 1 = meno ricco
out = []
for t, nome in [(1, 'meno ricco'), (2, 'medio'), (3, 'più ricco')]:
    g = d[d.terzo == t]
    a18, a22 = g.vt18.sum() / g.e18.sum() * 100, g.vt22.sum() / g.e22.sum() * 100
    out.append({'terzo': t, 'nome': nome, 'quartieri': int(len(g)), 'reddito_min': float(g.reddito.min()), 'reddito_max': float(g.reddito.max()),
                'elettori_2018': int(g.e18.sum()), 'votanti_2018': int(g.vt18.sum()), 'elettori_2022': int(g.e22.sum()), 'votanti_2022': int(g.vt22.sum()),
                'affluenza_2018': round(a18, 4), 'affluenza_2022': round(a22, 4), 'variazione': round(a22 - a18, 4)})
    print(f'{nome:11s} n={len(g)}  {a18:.1f}% -> {a22:.1f}%  ({a22 - a18:+.1f})')
S = {'terzi': out, 'quartieri': int(len(d)), 'soglia_residenti': 5000,
     'divario_2018': round(out[2]['affluenza_2018'] - out[0]['affluenza_2018'], 4), 'divario_2022': round(out[2]['affluenza_2022'] - out[0]['affluenza_2022'], 4),
     'origine': 'voto-reddito/scripts/affluenza_terzi.py: elezioni/data/nil/camera_*.json (elettori e votanti per quartiere) + reddito medio per CAP (MEF) assegnato ai quartieri'}
print('divario', S['divario_2018'], '->', S['divario_2022'])
# stesse cose per le altre coppie di elezioni (per la nota sotto il grafico)
S['altre'] = {}
for chiave, (n1, n2, nome) in {'comunali': ('comunali_sindaco_2016-06-05', 'comunali_sindaco_2021-10-03', 'Comunali 2016 e 2021'),
                               'europee': ('europee_2019-05-26', 'europee_2024-06-08', 'Europee 2019 e 2024')}.items():
    A1, A2 = el(n1), el(n2); r = []
    for t in (1, 2, 3):
        idx = d.index[d.terzo == t]
        a1 = A1.loc[idx].vt.sum() / A1.loc[idx].e.sum() * 100; a2 = A2.loc[idx].vt.sum() / A2.loc[idx].e.sum() * 100
        r.append({'terzo': t, 'prima': round(a1, 4), 'dopo': round(a2, 4), 'variazione': round(a2 - a1, 4)})
    S['altre'][chiave] = {'nome': nome, 'terzi': r}
    print(nome, [(x['prima'], x['dopo'], x['variazione']) for x in r])
json.dump(S, open(os.path.join(DATA, 'affluenza_terzi.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
o = d[['quartiere', 'reddito', 'terzo', 'e18', 'vt18', 'e22', 'vt22']].copy().reset_index()
o['affluenza_2018'] = (o.vt18 / o.e18 * 100).round(2); o['affluenza_2022'] = (o.vt22 / o.e22 * 100).round(2)
o.columns = ['id_quartiere', 'quartiere', 'reddito_medio_2024_per_CAP', 'terzo_reddito_1meno_3piu', 'elettori_2018', 'votanti_2018', 'elettori_2022', 'votanti_2022', 'affluenza_2018', 'affluenza_2022']
for c in ['elettori_2018', 'votanti_2018', 'elettori_2022', 'votanti_2022']:
    o[c] = o[c].astype(int)
o['reddito_medio_2024_per_CAP'] = o['reddito_medio_2024_per_CAP'].round(0).astype(int)
o.sort_values('reddito_medio_2024_per_CAP').to_csv(os.path.join(DATA, 'affluenza_terzi_quartieri.csv'), sep=';', decimal=',', index=False, encoding='utf-8')
print('scritti i file in', DATA)
