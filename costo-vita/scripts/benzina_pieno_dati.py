"""Dati del capitolo «Il pieno, pompa per pompa» della pagina Quanto costa vivere (costo-vita), 21/12/2026.
Fonte: Ministero delle Imprese e del Made in Italy, Osservaprezzi carburanti (file «prezzo alle 8» e anagrafica degli impianti,
archivio trimestrale dal 2015), licenza IODL 2.0: si puo' ripubblicare citando la fonte.
Input (gia' elaborati dai programmi in _idee/fonti_2026-12-21/bozze/soldi-sport/script/: carburanti_oggi.py, carburanti_storico.py,
carburanti_serie.py; i grezzi stanno in raw/ e non si pubblicano):
  data/benzina_oggi.json      impianti del Comune di Milano il 20/12/2026, con prezzi comunicati da non piu' di 30 giorni
  data/benzina_storico.json   per ogni mese 2015-01 .. 2026-09: media dei valori giornalieri (n pompe, min, p10, mediana, p90, max, pompe >= +20 cent, >= +10 cent)
  docs/elezioni/data/municipi.geojson   confini dei 9 Municipi (Comune di Milano, CC BY)
Uscita, tre file NUOVI in docs/costo-vita/data/ (ognuno ben sotto 2 MB):
  benzina_pieno.json                      i dati letti dalla pagina
  benzina_pompe_2026-12-20.csv            una riga per distributore (bandiera, indirizzo, prezzi)
  benzina_forbice_mensile_2015_2026.csv   una riga per mese
Non si pubblica il nome del gestore (ragione sociale): solo bandiera e indirizzo, come chiesto da Davide.
Uso: python -I -X utf8 benzina_pieno_dati.py   (riparte da capo in un secondo: legge file piccoli)"""
import os, json, csv, math, statistics as st

QUI = os.path.dirname(os.path.abspath(__file__))
R = os.path.dirname(os.path.dirname(QUI))
SRC = os.path.join(R, '_idee', 'fonti_2026-12-21', 'bozze', 'soldi-sport', 'data')
OUT = os.path.join(R, 'docs', 'costo-vita', 'data')
DUOMO = (45.4642, 9.1900)
LITRI = 40  # pieno da 40 litri, come il primo capitolo della pagina (deciso da Davide il 21/12/2026)

oggi = json.load(open(os.path.join(SRC, 'benzina_oggi.json'), encoding='utf-8'))
sto = json.load(open(os.path.join(SRC, 'benzina_storico.json'), encoding='utf-8'))
geo = json.load(open(os.path.join(R, 'docs', 'elezioni', 'data', 'municipi.geojson'), encoding='utf-8'))


def km(lat, lon):
    return math.hypot((lat - DUOMO[0]) * 111.2, (lon - DUOMO[1]) * 111.2 * math.cos(math.radians(45.46)))


def via(s):  # indirizzo corto: niente CAP, niente «ang.» né numeri dopo la virgola
    s = ' '.join(s.split())
    if s[-5:].isdigit():
        s = s[:-5].strip()
    s = s.split(',')[0].strip()
    if s.lower().startswith('autostrada a50'):
        return 'Tangenziale Ovest (A50)'
    return s


imp = oggi['impianti']
pompe = []
for x in sorted(imp, key=lambda x: (x.get('bs') or 9, x['ind'])):
    pompe.append({'b': x['band'], 'v': via(x['ind']), 'i': ' '.join(x['ind'].split()), 'lat': x['lat'], 'lon': x['lon'],
                  'bs': x.get('bs'), 'bv': x.get('bv'), 'gs': x.get('gs'), 'gv': x.get('gv')})
con = [p for p in pompe if p['bs']]
med = st.median(p['bs'] for p in con)
assert len(imp) == 217 and len(con) == 210 and med == 1.869 == oggi['stat']['bs']['mediana']
assert con[0]['bs'] == 1.769 and con[-1]['bs'] == 2.129 and round(LITRI * (con[-1]['bs'] - con[0]['bs']), 1) == 14.4
cen = [p['bs'] for p in con if km(p['lat'], p['lon']) < 2]
lon_ = [p['bs'] for p in con if 6 <= km(p['lat'], p['lon']) < 8]
anello = {'centro_n': len(cen), 'centro_mediana': round(st.median(cen), 3), 'lontano_n': len(lon_), 'lontano_mediana': round(st.median(lon_), 3)}
assert anello == {'centro_n': 16, 'centro_mediana': 1.928, 'lontano_n': 50, 'lontano_mediana': 1.849}, anello
serv = round(st.median(p['bv'] - p['bs'] for p in pompe if p['bv'] and p['bs']), 3)
assert serv == 0.21 == oggi['stat']['servito_in_piu']
gas = st.median(p['gs'] for p in pompe if p['gs'])
assert gas == 2.129
sotto18 = sum(p['bs'] < 1.80 for p in con); sopra2 = sum(p['bs'] >= 2.0 for p in con)
assert (sotto18, sopra2) == (6, 5)

# serie mensile (benzina self)
mens = []
for r in sto['mensile']:
    if 'bs' in r:
        b = r['bs']
        mens.append([r['m'], round(b[0], 1), round(b[1], 3), round(b[2], 3), round(b[3], 3), round(b[4], 3), round(b[5], 3), round(b[6], 1), round(b[7], 1)])
assert len(mens) == 141 and mens[0][0] == '2015-01' and mens[-1][0] == '2026-09'
def anno(y):
    L = [m for m in mens if m[0].startswith(y)]
    assert len(L) == 12
    return {'max_med': 100 * st.mean(m[6] - m[4] for m in L), 'fascia': 100 * st.mean(m[5] - m[3] for m in L),
            'oltre20': st.mean(m[7] for m in L), 'pompe': st.mean(m[1] for m in L), 'med': st.mean(m[4] for m in L)}
a15, a25 = anno('2015'), anno('2025')
assert (round(a15['max_med']), round(a25['max_med']), round(a15['fascia']), round(a25['fascia'])) == (22, 76, 18, 15)
assert (round(a15['oggi'] if 'oggi' in a15 else a15['oltre20']), round(a25['oltre20'])) == (2, 8)
assert (round(a15['pompe']), round(a25['pompe'])) == (172, 210)
pk = max(mens, key=lambda m: m[4]); assert pk[0] == '2026-09' and pk[4] == 2.108
# controllo con la media mensile di Milano gia' usata dalla pagina (carburanti_milano_mensile.csv)
sito = {r['mese']: float(r['benzina_self_eur_litro']) for r in csv.DictReader(open(os.path.join(OUT, 'carburanti_milano_mensile.csv'), encoding='utf-8'), delimiter=';')}
dif = [abs(m[4] - sito[m[0]]) for m in mens if m[0] in sito]
print('controllo con la serie gia nel sito: mesi', len(dif), 'scarto medio', round(100 * st.mean(dif), 2), 'cent, massimo', round(100 * max(dif), 1), 'cent')

# confini dei Municipi, coordinate a 4 decimali (circa 8 metri)
def tonda(c):
    return [tonda(x) for x in c] if isinstance(c[0], list) else [round(c[0], 4), round(c[1], 4)]
mun = [{'g': f['geometry']['type'], 'c': tonda(f['geometry']['coordinates'])} for f in geo['features']]
assert len(mun) == 9

dati = {'litri': LITRI, 'giorno': oggi['giorno'], 'mediana': med, 'n': len(con), 'n_impianti': len(imp), 'duomo': list(DUOMO), 'anello': anello,
        'servito_in_piu': serv, 'gasolio_mediana': gas,
        'pompe': [[p['b'], p['v'], p['lat'], p['lon'], p['bs'], p['bv'], p['gs'], p['gv']] for p in con],
        'mensile': mens, 'municipi': mun,
        'campi_pompe': ['bandiera', 'via', 'lat', 'lon', 'benzina_self', 'benzina_servito', 'gasolio_self', 'gasolio_servito'],
        'campi_mensile': ['mese', 'pompe', 'minimo', 'p10', 'mediana', 'p90', 'massimo', 'pompe_oltre_20c', 'pompe_oltre_10c']}
json.dump(dati, open(os.path.join(OUT, 'benzina_pieno.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))

def n3(v):
    return '' if v is None else '%.3f' % v
with open(os.path.join(OUT, 'benzina_pompe_2026-12-20.csv'), 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f, delimiter=';'); w.writerow(['bandiera', 'indirizzo', 'latitudine', 'longitudine', 'benzina_self_eur_litro', 'benzina_servito_eur_litro', 'gasolio_self_eur_litro', 'gasolio_servito_eur_litro'])
    for p in pompe:
        w.writerow([p['b'], p['i'], p['lat'], p['lon'], n3(p['bs']), n3(p['bv']), n3(p['gs']), n3(p['gv'])])
with open(os.path.join(OUT, 'benzina_forbice_mensile_2015_2026.csv'), 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f, delimiter=';'); w.writerow(['mese', 'pompe_con_prezzo_media_del_mese', 'minimo_eur_litro', 'decimo_percentile', 'mediana_prezzo_comune', 'novantesimo_percentile', 'massimo_eur_litro', 'pompe_oltre_20_cent_sopra_la_mediana', 'pompe_oltre_10_cent_sopra_la_mediana'])
    for m in mens:
        w.writerow([m[0]] + ['%.3f' % v if i in (2, 3, 4, 5, 6) else ('%.1f' % v) for i, v in enumerate(m[1:], 1)])
for f in ('benzina_pieno.json', 'benzina_pompe_2026-12-20.csv', 'benzina_forbice_mensile_2015_2026.csv'):
    print(f, round(os.path.getsize(os.path.join(OUT, f)) / 1024, 1), 'KB')
print('anello', anello, 'servito', serv, '2015', {k: round(v, 1) for k, v in a15.items()}, '2025', {k: round(v, 1) for k, v in a25.items()})
