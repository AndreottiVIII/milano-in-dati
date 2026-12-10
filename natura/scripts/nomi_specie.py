"""Nomi italiani delle specie piu' osservate, chiesti a GBIF (species/<chiave>/vernacularNames), una specie alla volta con cache.
Legge raw/tabella.pkl (da aggrega.py), scrive raw/nomi_it.json {speciesKey: nome italiano o null}."""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _gbif import *
import pandas as pd
N = int(sys.argv[1]) if len(sys.argv) > 1 else 400
df = pd.read_pickle(os.path.join(R, 'raw', 'tabella.pkl'))
sp = df.dropna(subset=['speciesKey'])
tot = sp.groupby('speciesKey').size().sort_values(ascending=False)
chiavi = list(tot.head(N).index)
for g, d in sp.groupby('gruppo'):          # le prime 8 di ogni gruppo
    chiavi += list(d.groupby('speciesKey').size().sort_values(ascending=False).head(8).index)
griis = json.load(open(os.path.join(R, 'raw', 'griis_italia.json'), encoding='utf-8'))
al = set(int(x['nub']) for x in griis if x['nub'])                      # le prime 40 specie introdotte
chiavi += [k for k in tot.index if int(k) in al][:40]
top = pd.Series(1, index=pd.Index(list(dict.fromkeys(chiavi))))
fp = os.path.join(R, 'raw', 'nomi_it.json')
nomi = json.load(open(fp, encoding='utf-8')) if os.path.exists(fp) else {}
for k in top.index:
    k = str(int(k))
    if k in nomi: continue
    it = []
    for off in range(0, 1000, 200):
        d = get('species/%s/vernacularNames' % k, {'limit': 200, 'offset': off})
        it += [x for x in d.get('results', []) if x.get('language') == 'ita']
        if d.get('endOfRecords', True) or it: break
    nomi[k] = it[0]['vernacularName'] if it else None
    if it and len(set(x['vernacularName'] for x in it)) > 1:
        nomi[k + '_alt'] = sorted(set(x['vernacularName'] for x in it))
    json.dump(nomi, open(fp, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
print(sum(1 for k in top.index if nomi.get(str(int(k)))), 'con nome italiano su', len(top))
