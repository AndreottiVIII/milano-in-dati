# -*- coding: utf-8 -*-
"""Dati del capitolo «Il calendario delle fiere» (pagina turisti).
Fonte: Regione Lombardia, «Calendario fiere internazionali, nazionali e regionali» (dati.lombardia.it, dataset evp6-cunn, CC0),
scaricato il 22/12/2026 in turisti/raw/lombardia_fiere_evp6-cunn.csv. Notti per mese: docs/turisti/data/dati.json (solo lettura).
Metodo: righe con localita RHO (Fiera Milano) o MILANO; righe identiche (stesso nome, località e date) contate una volta;
scartate le righe con date rovesciate o più lunghe di 31 giorni. Scrive docs/turisti/data/fiere.json e due CSV.
Uso: python -I -X utf8 turisti/scripts/dati_fiere.py   (ripartibile: riscrive sempre gli stessi file)"""
import csv, io, os, json, datetime, collections, statistics
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DATA = os.path.join(R, 'docs', 'turisti', 'data')
righe = list(csv.DictReader(io.open(os.path.join(R, 'turisti', 'raw', 'lombardia_fiere_evp6-cunn.csv'), encoding='utf-8')))
TUR = json.load(io.open(os.path.join(DATA, 'dati.json'), encoding='utf-8'))['mensile_tot']
d = lambda s: datetime.date.fromisoformat(s[:10])
viste, uniche = set(), []
for r in righe:
    k = (r['manifestazione'].strip().upper(), r['localita'], r['data_inizio'][:10], r['data_fine'][:10])
    if k not in viste:
        viste.add(k); uniche.append(r)
print('righe', len(righe), '| senza doppioni identici', len(uniche), '| di cui a Rho o Milano', sum(r['localita'] in ('RHO', 'MILANO') for r in uniche))
F = []
for r in uniche:
    if r['localita'] not in ('RHO', 'MILANO') or not r['data_inizio'] or not r['data_fine']:
        continue
    a, b = d(r['data_inizio']), d(r['data_fine'])
    if b < a or (b - a).days > 30:
        print('scartata', r['manifestazione'], a, b); continue
    F.append((a, b, r['localita'], r['manifestazione'].strip()))
anni = list(range(2016, 2028))
per = {y: [0, 0, set()] for y in anni}
aperte = collections.defaultdict(lambda: [0, 0])
for a, b, loc, n in F:
    i = 0 if loc == 'RHO' else 1
    if a.year in per: per[a.year][i] += 1
    x = a
    while x <= b:
        aperte[x][i] += 1
        if x.year in per: per[x.year][2].add(x)
        x += datetime.timedelta(1)
serie = [[y, per[y][0], per[y][1], len(per[y][2])] for y in anni]
# nomi corti delle fiere del 2025, per il riquadro al tocco
NOMI = [('PTE PROMOTION', 'PTE PromotionTrade'), ('MILANO HOME', 'Milano Home'), ('QUICK', 'Quick & More'), ('SALONE DELLA CULTURA', 'Salone della cultura'),
    ('MILANO UNICA - SHIRT', 'Milano Unica Shirt Avenue'), ('IDEABIELLA', 'IdeaBiella Milano Unica'), ('MILANO UNICA - MODA', 'Milano Unica Moda In'),
    ('MIDO', 'Mido (ottica)'), ('BIT ', 'BIT (turismo)'), ('EXPERIENCE LAB', 'Experience Lab'), ('MYPLANT', 'Myplant & Garden'), ('ESXENCE', 'Esxence (profumi)'),
    ('MILANO FASHION', 'Milano Fashion&Jewels'), ('THE ONE', 'The One Milano'), ('MIPEL', 'Mipel (pelletteria)'), ('RACQUET', 'Racquet Trend Expo'),
    ('FIERA DEI GRANDI CAMMINI', 'Fiera dei grandi cammini'), ("FA LA COSA", "Fa' la cosa giusta!"), ('MIA FAIR', 'MIA Fair (fotografia)'), ('MIART', 'miart'),
    ('SPOSAITALIA', 'Sì Sposaitalia'), ('SUPERSTUDIO DESIGN', 'Superstudio Design'), ('EUROLUCE', 'Euroluce'), ('SALONE INTERNAZIONALE DEL MOBILE', 'Salone del Mobile'),
    ('WORKPLACE', 'Workplace3.0'), ('COMPLEMENTO', 'Salone del complemento d’arredo'), ('TOYS', 'Toys & Baby'), ('TUTTO FOOD', 'Tuttofood'), ('LAMIERA', 'Lamiera'),
    ('MADE IN STEEL', 'Made in Steel'), ('PACKAGING PREMIERE', 'Packaging Première'), ('PHARMINTECH', 'Pharmintech'), ('IPACK', 'Ipack-Ima'), ('GREENPLAST', 'Greenplast'),
    ('PRINT4ALL', 'Print4All'), ('ISSA', 'Issa Pulire'), ('INTRALOGISTICA', 'Intralogistica Italia'), ("ARTIGIANO IN FIERA", 'L’Artigiano in fiera'),
    ('MICAM', 'Micam (scarpe)'), ('VITRUM', 'Vitrum'), ('INTERNATIONAL BUSINESS', 'International Business Expo'), ('TANNING', 'Tanning-Tech'), ('FILO ', 'Filo'),
    ('LINEAPELLE', 'Lineapelle'), ('SIMAC', 'Simac'), ('BRICODAY', 'Bricoday'), ('VISCOM', 'Viscom'), ('FRANCHISING', 'Salone Franchising'), ('HOST MILANO', 'Host'),
    ('GOLOSARIA', 'Golosaria'), ('EICMA', 'EICMA (moto e bici)'), ('SMAU', 'Smau'), ('MADEEXPO', 'MADE expo'), ('SBE', 'Smart Building Expo'),
    ('GEE', 'Global Elevator Exhibition'), ('SICUREZZA', 'Sicurezza'), ('GAMES WEEK', 'Milan Games Week & Cartoomics')]
def corto(n):
    u = n.upper() + ' '
    for k, v in NOMI:
        if k in u: return v
    s = n.split(' - ')[0].strip()
    return s if len(s) <= 40 else s[:38].rstrip() + '…'
g0 = datetime.date(2025, 1, 1)
f25 = sorted([(a - g0).days, (b - g0).days, 0 if loc == 'RHO' else 1, corto(n)] for a, b, loc, n in F if a.year == 2025)
ANNI_M = [2016, 2017, 2018, 2019, 2022, 2023, 2024, 2025]
gf = collections.Counter()
for g, v in aperte.items():
    if g.year in ANNI_M: gf[(g.year, g.month)] += sum(v)
mesi = [[m, round(statistics.mean(gf[(y, m)] for y in ANNI_M), 1), round(statistics.mean(TUR[str(y)][m - 1] for y in ANNI_M))] for m in range(1, 13)]
r12 = statistics.correlation([x[1] for x in mesi], [x[2] for x in mesi])
dx = [gf[(y, m)] - mesi[m - 1][1] for y in ANNI_M for m in range(1, 13)]
dy = [TUR[str(y)][m - 1] / mesi[m - 1][2] - 1 for y in ANNI_M for m in range(1, 13)]
rs = statistics.correlation(dx, dy)
out = {'serie': serie, 'fiere2025': f25, 'mesi': mesi, 'anni_mesi': ANNI_M, 'r_mesi': round(r12, 2), 'r_scarti': round(rs, 2)}
io.open(os.path.join(DATA, 'fiere.json'), 'w', encoding='utf-8', newline='\n').write(json.dumps(out, ensure_ascii=False, separators=(',', ':')))
io.open(os.path.join(DATA, 'fiere_per_anno.csv'), 'w', encoding='utf-8', newline='\n').write(
    'anno,fiere_a_rho,fiere_in_citta,giorni_con_una_fiera\n' + ''.join('%d,%d,%d,%d\n' % tuple(x) for x in serie))
io.open(os.path.join(DATA, 'fiere_per_mese.csv'), 'w', encoding='utf-8', newline='\n').write(
    'mese,giornate_di_fiera_medie,notti_dei_turisti_medie\n' + ''.join('%d,%s,%d\n' % tuple(x) for x in mesi))
g25 = {x for a, b, _, _ in f25 for x in range(a, b + 1) if x < 365}
print('serie', serie); print('mesi', mesi); print('r 12 mesi %.2f | r scarti %.2f' % (r12, rs))
print('2025: fiere', len(f25), '| giorni con fiera', len(g25), '| agosto', sum(1 for x in g25 if (g0 + datetime.timedelta(x)).month == 8))
print('nomi non riconosciuti:', sorted({n for *_, n in f25 if n not in [v for _, v in NOMI]}))
