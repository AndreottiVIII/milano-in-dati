"""Dati della pagina «Quanto sole prende Milano» (e del capitolo «Feste grigie» di Natale).
Fonte: ARPA Lombardia, radiazione globale, su dati.lombardia.it (CC0): «Radiazione Globale fino al 2020» (63ns-e4tv)
e «Radiazione Globale dal 2021» (cxym-eps2). Sensori di Milano: 6458 via Juvara (dal 1999), 2008 Lambrate (dal 2003),
19374 Brera (dal 2016).
Parte da sole/raw/giorni.tsv: un rigo per sensore e giorno (media dei W/m2 e numero di misure), fatto dai file grezzi
con _idee/fonti_2026-12-22b/script/conta_sole.py.
Metodo: note in sole/NOTE.md. Uso: python -I -X utf8 sole/scripts/fai_dati.py   (rifà tutto, non scarica nulla)
Scrive bozze-grafici/sole-v2/data/sole.json e bozze-grafici/natale-v2/data/cielo.json."""
import csv, io, os, json, math, datetime, statistics, collections, shutil

QUI = os.path.dirname(os.path.abspath(__file__))
R = os.path.dirname(os.path.dirname(QUI))
TSV = os.path.join(R, 'sole', 'raw', 'giorni.tsv')
if not os.path.exists(TSV):
    shutil.copy(os.path.join(R, '_idee', 'fonti_2026-12-22b', 'raw', 'lombardia_radiazione', 'giorni.tsv'), TSV)
OUT = os.path.join(R, 'bozze-grafici', 'sole-v2', 'data', 'sole.json')
OUT_N = os.path.join(R, 'bozze-grafici', 'natale-v2', 'data', 'cielo.json')
NOMI = {'6458': 'via Juvara', '2008': 'Lambrate', '19374': 'Brera'}
# giorno escluso: tutti i sensori quasi a zero, misura sospetta (deciso il 22/12/2026)
ESCLUSI = {datetime.date(2020, 12, 4)}
PRIMO, ULTIMO = 1999, 2025          # anni interi
LAT = math.radians(45.47)


def h0(d):
    """Energia del giorno senza atmosfera a 45,47 N, kWh/m2 (FAO-56, radiazione extraterrestre)."""
    n = d.timetuple().tm_yday
    dr = 1 + 0.033 * math.cos(2 * math.pi * n / 365)
    de = 0.409 * math.sin(2 * math.pi * n / 365 - 1.39)
    ws = math.acos(-math.tan(LAT) * math.tan(de))
    return (24 * 60 / math.pi) * 0.0820 * dr * (ws * math.sin(LAT) * math.sin(de) + math.cos(LAT) * math.cos(de) * math.sin(ws)) / 3.6


rows = list(csv.DictReader(io.open(TSV, encoding='utf-8'), delimiter='\t'))
att = collections.defaultdict(list)
for r in rows:
    att[(r['sensore'], r['giorno'][:4])].append(int(r['n_totali']))
att = {k: statistics.median(v) for k, v in att.items()}
per = collections.defaultdict(dict)        # giorno -> sensore -> (quota, kWh)
for r in rows:
    if int(r['n_valide']) < 0.9 * max(att[(r['sensore'], r['giorno'][:4])], 24):
        continue
    d = datetime.date.fromisoformat(r['giorno'])
    if d in ESCLUSI:
        continue
    kwh = float(r['media_wm2']) * 24 / 1000
    per[d][r['sensore']] = (kwh / h0(d), kwh)
# valore di mezzo dei sensori; la quota è salvata in centesimi per difetto, così le soglie 60 e 20 danno lo stesso conto ovunque
giorno = {}
for d, s in per.items():
    k = statistics.median(v[0] for v in s.values())
    giorno[d] = (int(k * 100 + 1e-9), statistics.median(v[1] for v in s.values()), len(s))
d0, d1 = min(giorno), max(giorno)


def sereno(q): return q >= 60
def grigio(q): return q < 20


cal, sensi = {}, {}
for a in range(d0.year, d1.year + 1):
    v, n = [], []
    d = datetime.date(a, 1, 1)
    while d.year == a and d <= d1:
        v.append(giorno[d][0] if d in giorno else -1)
        n.append(str(giorno[d][2] if d in giorno else 0))
        d += datetime.timedelta(1)
    cal[a], sensi[a] = v, ''.join(n)

interi = [a for a in range(PRIMO, ULTIMO + 1) if sum(x >= 0 for x in cal[a]) >= 330]
assert len(interi) == ULTIMO - PRIMO + 1, interi

anni = []
for a in interi:
    v = [x for x in cal[a] if x >= 0]
    f = 365 / len(v)
    anni.append({'a': a, 'n': len(v), 's': round(sum(map(sereno, v)) * f), 'g': round(sum(map(grigio, v)) * f),
                 'kwh': round(statistics.mean(giorno[d][1] for d in giorno if d.year == a) * 365)})

mesi = []
GG = [31, 28.25, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
for m in range(1, 13):
    v = [(q, e) for d, (q, e, _) in giorno.items() if d.month == m and d.year <= ULTIMO]
    n = len(v)
    teorico = [h0(datetime.date(2023, 1, 1) + datetime.timedelta(i)) for i in range(365)
               if (datetime.date(2023, 1, 1) + datetime.timedelta(i)).month == m]
    mesi.append({'n': n, 's': round(100 * sum(sereno(q) for q, e in v) / n, 1), 'g': round(100 * sum(grigio(q) for q, e in v) / n, 1),
                 'kwh': round(statistics.mean(e for q, e in v), 2), 'h0': round(statistics.mean(teorico), 2)})

sens = {}
for s, nome in NOMI.items():
    out = []
    for a in range(PRIMO, ULTIMO + 1):
        v = [per[d][s][0] for d in per if d.year == a and s in per[d]]
        if len(v) >= 330:
            f = 365 / len(v)
            out.append([a, round(sum(x >= 0.6 for x in v) * f), round(sum(x < 0.2 for x in v) * f)])
    sens[nome] = out


def fila(cond):
    best, ini, cur, prima = (0, None, None), None, 0, None
    for d in sorted(giorno):
        if d.year > ULTIMO:
            break
        if cond(giorno[d][0]):
            if cur and (d - prima).days == 1:
                cur += 1
            else:
                cur, ini = 1, d
            if cur > best[0]:
                best = (cur, ini, d)
        else:
            cur = 0
        prima = d
    return {'n': best[0], 'da': best[1].isoformat(), 'a': best[2].isoformat()}


FESTE = [('Vigilia di Natale', 12, 24), ('Natale', 12, 25), ('Santo Stefano', 12, 26), ('Capodanno', 1, 1),
         ('Sant’Ambrogio', 12, 7), ('25 aprile', 4, 25), ('Ferragosto', 8, 15)]
feste = []
for nome, m, g in FESTE:
    v = [giorno[datetime.date(a, m, g)][0] for a in range(PRIMO, ULTIMO + 1) if datetime.date(a, m, g) in giorno]
    feste.append({'nome': nome, 'm': m, 'g': g, 'n': len(v), 'grigi': sum(map(grigio, v)), 'sereni': sum(map(sereno, v))})

tutti = [q for d, (q, e, _) in giorno.items() if PRIMO <= d.year <= ULTIMO]
num = {'sereni': round(statistics.mean(x['s'] for x in anni)), 'grigi': round(statistics.mean(x['g'] for x in anni)),
       'kwh_anno': round(sum(m['kwh'] * GG[i] for i, m in enumerate(mesi))), 'giorni_misurati': len(tutti),
       'giorni_periodo': (datetime.date(ULTIMO, 12, 31) - datetime.date(PRIMO, 1, 1)).days + 1,
       'fila_grigi': fila(grigio), 'fila_sereni': fila(sereno)}
J = {'da': d0.isoformat(), 'a': d1.isoformat(), 'primo': PRIMO, 'ultimo': ULTIMO,
     'esclusi': [d.isoformat() for d in sorted(ESCLUSI)], 'soglie': {'sereno': 60, 'grigio': 20},
     'num': num, 'mesi': mesi, 'anni': anni, 'sensori': sens, 'feste': feste, 'calendario': cal, 'n_sensori': sensi}
os.makedirs(os.path.dirname(OUT), exist_ok=True)
json.dump(J, io.open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))

# ---- capitolo «Feste grigie»: dalla vigilia al 1° gennaio, anno per anno (quota in centesimi, -1 se manca) ----
sett = []
for a in range(PRIMO, ULTIMO + 1):
    v = []
    for i in range(9):
        d = datetime.date(a, 12, 24) + datetime.timedelta(i)
        v.append(giorno[d][0] if d in giorno else -1)
    sett.append([a, v])
json.dump({'soglie': J['soglie'], 'anni': sett}, io.open(OUT_N, 'w', encoding='utf-8'), separators=(',', ':'))

for f in (OUT, OUT_N):
    print(f, os.path.getsize(f), 'byte')
print(json.dumps(num, ensure_ascii=False))
for i, m in enumerate(mesi):
    print(i + 1, m, 'a terra %d%%' % round(100 * m['kwh'] / m['h0']))
print('anni', [(x['a'], x['s'], x['g']) for x in anni])
for k, v in sens.items():
    print(k, 'massimo', max(v, key=lambda x: x[1]), 'ordine', sorted(v, key=lambda x: -x[1])[:3], v)
for f in feste:
    print(f)
w = [q for _, v in sett for q in v if q >= 0]
print('settimana', len(w), 'grigi %.1f%%' % (100 * sum(map(grigio, w)) / len(w)), 'sereni %.1f%%' % (100 * sum(map(sereno, w)) / len(w)),
      'per data', [sum(1 for _, v in sett if v[i] >= 0 and grigio(v[i])) for i in range(9)],
      'misurati per data', [sum(1 for _, v in sett if v[i] >= 0) for i in range(9)])
print('max quota', max(tutti), 'da', d0, 'a', d1)
