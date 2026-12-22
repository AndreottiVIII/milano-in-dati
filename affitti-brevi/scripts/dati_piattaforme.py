# -*- coding: utf-8 -*-
"""Dati del capitolo «Le notti delle piattaforme» (pagina affitti-brevi).
Fonti Eurostat (CC BY 4.0), file interi scaricati il 22/12/2026 in affitti-brevi/raw/: tour_ce_oan3 (notti degli ospiti negli alloggi brevi
prenotati su Airbnb, Booking, Expedia, Tripadvisor, per provincia NUTS 3; «guest nights»: persone per notti), demo_r_pjanaggr3 (abitanti),
geo_labels.tsv (nomi). Scrive docs/affitti-brevi/data/piattaforme.json e piattaforme_citta.csv.
Uso: python -I -X utf8 affitti-brevi/scripts/dati_piattaforme.py   (ripartibile)"""
import gzip, io, os, re, json
BASE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
R = os.path.join(BASE, 'affitti-brevi', 'raw'); DATA = os.path.join(BASE, 'docs', 'affitti-brevi', 'data')
def leggi(t):
    with gzip.open(os.path.join(R, t + '.tsv.gz'), 'rt', encoding='utf-8') as f:
        h = f.readline().rstrip('\n').split('\t'); dims = h[0].split('\\')[0].split(','); anni = [a.strip() for a in h[1:]]
        for l in f:
            p = l.rstrip('\n').split('\t'); k = dict(zip(dims, p[0].split(','))); v = {}
            for a, x in zip(anni, p[1:]):
                m = re.match(r'\s*(-?[\d.]+)', x)
                if m: v[a] = float(m.group(1))
            yield k, v
nt = {}
for k, v in leggi('tour_ce_oan3'):
    nt.setdefault(k['c_resid'], {})[k['geo']] = v
tot = nt['TOTAL']
pop = {k['geo']: v for k, v in leggi('demo_r_pjanaggr3') if k.get('sex') == 'T' and k.get('age') == 'TOTAL'}
def abit(g):
    for a in ('2025', '2024', '2023'):
        if a in pop.get(g, {}): return pop[g][a]
lab = dict(l.rstrip('\n').split('\t')[:2] for l in io.open(os.path.join(R, 'geo_labels.tsv'), encoding='utf-8') if '\t' in l)
prov = lambda g: len(g) == 5 and g[:2].isalpha() and not g.endswith('ZZZ') and 'Z' not in g[3:]
anni = [str(a) for a in range(2018, 2026)]
M = 'ITC4C'
serie = [[int(a), int(nt['DOM'][M][a]), int(nt['FOR'][M][a]), int(tot[M][a])] for a in anni]
pos, quante, pos_it = {}, {}, {}
for a in anni:
    cl = sorted(((v[a], g) for g, v in tot.items() if prov(g) and a in v), reverse=True)
    pos[a] = [g for _, g in cl].index(M) + 1; quante[a] = len(cl); pos_it[a] = [g for _, g in cl if g.startswith('IT')].index(M) + 1
    if a == '2025':
        NOMI = {'ES617': 'Malaga', 'ITI43': 'Roma', 'ES521': 'Alicante', 'FR101': 'Parigi', 'ES511': 'Barcellona', M: 'Milano'}
        prime = [[NOMI.get(g, lab.get(g, g)), int(n)] for n, g in cl[:15]]
CITTA = [(M, 'Milano'), ('ITI43', 'Roma'), ('ITI14', 'Firenze'), ('ITH35', 'Venezia'), ('ITF33', 'Napoli'), ('FR101', 'Parigi'), ('ES511', 'Barcellona'),
         ('ES300', 'Madrid'), ('AT130', 'Vienna'), ('DE300', 'Berlino'), ('CZ010', 'Praga'), ('HU110', 'Budapest'), ('BE100', 'Bruxelles'),
         ('DK011', 'Copenaghen'), ('IE061', 'Dublino'), ('EL303', 'Atene')]
citta = [[n, int(tot[g]['2019']), int(tot[g]['2025']), int(abit(g))] for g, n in CITTA]
# le province con almeno un milione di abitanti che crescono piu di Milano: servono per non dire «piu di tutte»
cresc = lambda g: tot[g]['2025'] / tot[g]['2019'] - 1
grandi = [(cresc(g), g) for g, v in tot.items() if prov(g) and v.get('2019') and '2025' in v and (abit(g) or 0) >= 1e6]
piu = sorted([(c, g) for c, g in grandi if c > cresc(M)], reverse=True)
altre = {n: round(100 * cresc(g)) for g, n in (('ITF47', 'Bari'), ('ITC46', 'Bergamo'))}
out = {'serie': serie, 'pos': pos, 'quante': quante, 'pos_italia': pos_it, 'prime2025': prime, 'citta': citta, 'crescono_di_piu': [len(piu), len(grandi)], 'altre': altre}
os.makedirs(DATA, exist_ok=True)
io.open(os.path.join(DATA, 'piattaforme.json'), 'w', encoding='utf-8', newline='\n').write(json.dumps(out, ensure_ascii=False, separators=(',', ':')))
io.open(os.path.join(DATA, 'piattaforme_citta.csv'), 'w', encoding='utf-8', newline='\n').write(
    'provincia,notti_2019,notti_2025,abitanti\n' + ''.join('%s,%d,%d,%d\n' % tuple(x) for x in citta)
    + '\nanno_milano,notti_ospiti_italiani,notti_ospiti_estero,notti_totali\n' + ''.join('%d,%d,%d,%d\n' % tuple(x) for x in serie))
print('serie', serie); print('pos', pos, pos_it, quante['2025']); print('prime', prime[:4]); print('grandi che crescono di più', len(piu), 'su', len(grandi), altre)
for n, a, b, p in citta: print('  %s +%d%% | %.2f per abitante' % (n, round(100 * (b / a - 1)), b / p))
