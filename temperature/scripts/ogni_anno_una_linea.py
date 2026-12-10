"""Dati del capitolo «Ogni anno, una linea» della pagina Le temperature di Milano.
Legge docs/temperature/data/giorni/<decennio>.json (r[i] = giorno da+i: [tmin, tmax, tmean, fonte]; tmean = (minima + massima) / 2)
e scrive docs/temperature/data/ogni_anno_una_linea.json (circa 80 KB):
  anni, s        una riga per anno: 73 medie di cinque giorni consecutivi, in decimi di grado (null se il blocco ha meno di 3 giorni con dato)
  rec, rec_anno  per ognuno dei 365 giorni del calendario (senza il 29 febbraio): la media del giorno piu alta di tutti gli anni, in decimi, e l'anno
  rec_2o, rec_2o_anno  la seconda media piu alta di quel giorno e il suo anno (serve a dire quale record e' stato battuto)
  v26            la media del giorno nell'anno in corso (null dove manca)
  m9120          la media dello stesso giorno nel 1991-2020
  conta          anno -> quanti record di caldo del giorno (media) tiene ancora in piedi; vale solo se e' il primo, a pari merito non vale
  n_record_corrente, record_corrente, giorni_corrente, ultimo_giorno
  n_record_massima_corrente  quanti record di caldo del giorno ha battuto l'anno in corso contando le MASSIME (non le medie), come fa la sezione «I record» della pagina
Un record e' battuto solo se la media del giorno e' STRETTAMENTE piu alta di quella di ogni altro anno.
Rilanciabile: riscrive tutto. Uso: python -I -X utf8 ogni_anno_una_linea.py <cartella milano-in-dati>"""
import sys, os, json, glob, datetime, collections

P = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
G = os.path.join(P, 'docs', 'temperature', 'data', 'giorni')
meta = json.load(open(os.path.join(P, 'docs', 'temperature', 'data', 'meta.json'), encoding='utf-8'))
AC = meta['anno_corrente']

g = {}
gx = {}
for f in sorted(glob.glob(os.path.join(G, '[0-9]*.json'))):
    j = json.load(open(f, encoding='utf-8'))
    d0 = datetime.date.fromisoformat(j['da'])
    for i, r in enumerate(j['r']):
        if r is not None and r[2] is not None:
            g[d0 + datetime.timedelta(days=i)] = r[2]
        if r is not None and r[1] is not None:
            gx[d0 + datetime.timedelta(days=i)] = r[1]


def doy(d):
    """Giorno dell'anno da 0 a 364, senza il 29 febbraio."""
    n = d.timetuple().tm_yday - 1
    if d.year % 4 == 0 and (d.year % 100 != 0 or d.year % 400 == 0) and n >= 59:
        n -= 1
    return n


blocchi = collections.defaultdict(lambda: [[] for _ in range(73)])
per = collections.defaultdict(list)
for d, t in g.items():
    if d.month == 2 and d.day == 29:
        continue
    k = doy(d)
    blocchi[d.year][k // 5].append(t)
    per[k].append((t, d.year))

anni = sorted(blocchi)
s = [[round(sum(b) / len(b) * 10) if len(b) >= 3 else None for b in blocchi[y]] for y in anni]
rec, rec_anno, rec_2o, rec_2o_anno, v26, m9120 = [], [], [], [], [], []
conta = collections.Counter()
rec_corr = []
v26map = {}
for d, t in g.items():
    if d.year == AC and not (d.month == 2 and d.day == 29):
        v26map[doy(d)] = t
for k in range(365):
    v = sorted(per[k], reverse=True)
    rec.append(round(v[0][0] * 10)); rec_anno.append(v[0][1]); rec_2o.append(round(v[1][0] * 10)); rec_2o_anno.append(v[1][1])
    if len(v) < 2 or v[0][0] > v[1][0]:
        conta[v[0][1]] += 1
        if v[0][1] == AC:
            rec_corr.append(k)
    v26.append(round(v26map[k] * 10) if k in v26map else None)
    ref = [t for t, y in v if 1991 <= y <= 2020]
    m9120.append(round(sum(ref) / len(ref) * 10) if ref else None)

perx = collections.defaultdict(list)
for d, t in gx.items():
    if not (d.month == 2 and d.day == 29):
        perx[doy(d)].append((t, d.year))
n_max = 0
for k in range(365):
    v = sorted(perx[k], reverse=True)
    if v and v[0][1] == AC and (len(v) < 2 or v[0][0] > v[1][0]):
        n_max += 1

out = {
    'fonte': 'Brera, media del giorno = (minima + massima) / 2, da data/giorni/*.json',
    'ultimo_giorno': meta['ultimo_giorno'], 'anno_corrente': AC,
    'anni': anni, 's': s,
    'rec': rec, 'rec_anno': rec_anno, 'rec_2o': rec_2o, 'rec_2o_anno': rec_2o_anno, 'v26': v26, 'm9120': m9120,
    'conta': {str(y): n for y, n in sorted(conta.items())},
    'n_record_corrente': len(rec_corr), 'record_corrente': rec_corr,
    'giorni_corrente': len(v26map), 'n_record_massima_corrente': n_max,
}
dest = os.path.join(P, 'docs', 'temperature', 'data', 'ogni_anno_una_linea.json')
with open(dest, 'w', encoding='utf-8', newline='\n') as f:
    json.dump(out, f, separators=(',', ':'), ensure_ascii=False)
print(dest, os.path.getsize(dest) // 1024, 'KB')
print('anni', len(anni), 'giorni con dato nel', AC, len(v26map), 'ultimo giorno', meta['ultimo_giorno'])
print('record battuti nel', AC, len(rec_corr), '(sulle massime:', n_max, ')', '| primi:', conta.most_common(5))
