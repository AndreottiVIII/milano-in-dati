"""Pulisce i 5 file INPS (Osservatorio lavoratori domestici, provincia di Milano, per classe di età, 2016-2025),
scaricati a mano da Davide il 1/12/2026 (il sito INPS blocca i programmi), e scrive file NUOVI in docs/anziani/data/:
domestici_eta.csv e domestici_eta.json. Controlla che le classi sommino al totale, badanti+colf = totale, stranieri+italiani = totale.
Uso: python -I -X utf8 anziani/scripts/anz_07_eta.py"""
import csv, io, json, os, re, sys
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
RAW = os.path.join(R, 'anziani', 'raw', 'inps', 'eta_2026-12-01')
OUT = os.path.join(R, 'docs', 'anziani', 'data')
GRUPPI = [('totale', 'totale_per_eta.csv'), ('stranieri', 'stranieri_per_eta.csv'), ('italiani', 'italiani_per_eta.csv'),
          ('badanti', 'badanti_per_eta.csv'), ('colf', 'colf_per_eta.csv')]
CLASSI = ['Fino a 19', '20-24', '25-29', '30-34', '35-39', '40-44', '45-49', '50-54', '55-59', '60-64', '65 e oltre']
ANNI = list(range(2016, 2026))

def num(s):
    s = s.strip().replace('.', '')
    return int(s)

def leggi(nome):
    t = open(os.path.join(RAW, nome), encoding='utf-8').read()
    t = t[t.index('"";"Anno"'):]                      # salta intestazione e HTML
    righe = list(csv.reader(io.StringIO(t), delimiter=';'))
    anni = [int(x) for x in righe[0][2:]]
    assert anni == ANNI, (nome, anni)
    d = {}
    for r in righe[2:]:
        if len(r) < 12 or not r[0].strip(): continue
        et = re.sub(r'\s+', '', r[0]).replace('ed', ' e ') if r[0].startswith('65') else re.sub(r'\s+', '', r[0])
        et = {'Finoa19': 'Fino a 19', '65 e oltre': '65 e oltre', '65eoltre': '65 e oltre'}.get(et, et)
        d[et] = [num(x) for x in r[2:12]]
    return d

dati = {g: leggi(f) for g, f in GRUPPI}
for g, d in dati.items():
    tot = d.pop('Totale')
    assert list(d) == CLASSI, (g, list(d))
    for i, a in enumerate(ANNI):
        s = sum(d[c][i] for c in CLASSI)
        assert s == tot[i], (g, a, s, tot[i])
    d['Totale'] = tot
T = dati['totale']['Totale']
for i, a in enumerate(ANNI):
    # i totali dei gruppi devono combaciare con il totale
    for c in CLASSI + ['Totale']:
        assert dati['badanti'][c][i] + dati['colf'][c][i] == dati['totale'][c][i], ('bad+colf', c, a)
        assert dati['stranieri'][c][i] + dati['italiani'][c][i] == dati['totale'][c][i], ('str+ita', c, a)
print('controlli ok: classi = totale; badanti+colf = totale; stranieri+italiani = totale')

# confronto con i file già sul sito (domestici.json, da altre tavole INPS)
dj = json.load(open(os.path.join(OUT, 'domestici.json'), encoding='utf-8'))['province']['Milano']
for i, a in enumerate(ANNI):
    assert dj['bad_f'][i] + dj['bad_m'][i] == dati['badanti']['Totale'][i]
    assert dj['colf_f'][i] + dj['colf_m'][i] == dati['colf']['Totale'][i]
    assert dj['str'][i] == dati['stranieri']['Totale'][i] and dj['ita'][i] == dati['italiani']['Totale'][i]
print('coerenti con domestici.json già in pagina')

with open(os.path.join(OUT, 'domestici_eta.csv'), 'w', encoding='utf-8', newline='') as f:
    w = csv.writer(f, delimiter=';')
    w.writerow(['gruppo', 'classe_eta'] + ANNI)
    for g, _ in GRUPPI:
        for c in CLASSI + ['Totale']:
            w.writerow([g, c] + dati[g][c])
json.dump({'anni': ANNI, 'classi': CLASSI, 'gruppi': dati}, open(os.path.join(OUT, 'domestici_eta.json'), 'w', encoding='utf-8'),
          ensure_ascii=False, separators=(',', ':'))

# numeri di controllo
def somma(g, cl, i): return sum(dati[g][c][i] for c in cl)
o60 = CLASSI[9:]
print('totale 2016/2021/2025', T[0], T[5], T[9], 'massimo', max(T), ANNI[T.index(max(T))])
b, c = dati['badanti']['Totale'], dati['colf']['Totale']
print('badanti', b[0], b[9], round(100 * (b[9] / b[0] - 1), 1), '% colf', c[0], c[9], round(100 * (c[9] / c[0] - 1), 1), '%')
s = dati['stranieri']['Totale']; print('stranieri 2025', s[9], round(100 * s[9] / T[9], 1), '% (2016:', round(100 * s[0] / T[0], 1), ')')
for i in (0, 9):
    print(ANNI[i], '60+', somma('totale', o60, i), round(100 * somma('totale', o60, i) / T[i], 1), '%  65+', dati['totale']['65 e oltre'][i],
          ' 55+', round(100 * somma('totale', CLASSI[8:], i) / T[i], 1), ' under 40', somma('totale', CLASSI[:5], i), round(100 * somma('totale', CLASSI[:5], i) / T[i], 1))
for g in ('stranieri', 'italiani', 'badanti', 'colf'):
    print(g, '60+ 2016 %', round(100 * somma(g, o60, 0) / dati[g]['Totale'][0], 1), '2025 %', round(100 * somma(g, o60, 9) / dati[g]['Totale'][9], 1),
          'under40 2016', round(100 * somma(g, CLASSI[:5], 0) / dati[g]['Totale'][0], 1), '2025', round(100 * somma(g, CLASSI[:5], 9) / dati[g]['Totale'][9], 1))
print('2019->2020 stranieri under 35:', somma('stranieri', CLASSI[:4], 3), '->', somma('stranieri', CLASSI[:4], 4), ' italiani', somma('italiani', CLASSI[:4], 3), '->', somma('italiani', CLASSI[:4], 4))
