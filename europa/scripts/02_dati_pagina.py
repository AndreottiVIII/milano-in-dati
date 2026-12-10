"""Passo 2. Dalla tabella larga (passo 1) prepara i file della pagina «Milano tra le città d'Europa».
Fonte: JRC, Commissione europea, GHS Urban Centre Database 2025 (R2024A, V1.2), CC BY 4.0.

Scelte (scritte anche in NOTE.md):
- Europa = i centri urbani del file JRC «Europe» con il baricentro a ovest degli Urali (longitudine <= 60 gradi est):
  il file JRC mette in Europa tutta la Russia, fino a Novosibirsk e Chabarovsk. Restano 1.100 centri su 1.165.
- Grandi città = centri urbani con almeno un milione di abitanti nel 2025 (GC_POP_TOT_2025): 44.
- CO2 di ogni anno = somma dei settori EDGAR (agricoltura, energia, industria, case, trasporti, rifiuti, trasporti
  internazionali): cosi' si hanno 11 anni invece degli 8 del totale; controllo: uguale al totale JRC dove c'e'.
- CO2 per abitante = CO2 / abitanti dello stesso anno (GH_POP_TOT); per il 2024 gli abitanti sono interpolati
  tra 2020 e 2025.

Scrive in bozze-grafici/europa-v2/data/: europa.json (tutte le città, per i grafici e per «scegli una città»)
e europa_grandi.csv (le 44 grandi città, tutti i numeri usati, in tabella).
Uso: python -I -X utf8 02_dati_pagina.py   (rifà sempre: dura pochi secondi)"""
import os, sys, csv, json, sqlite3, math
import pyproj

QUI = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(QUI)
R = os.path.dirname(BASE)
LARGO = os.path.join(BASE, 'pulito', 'ucdb_europa_largo.csv')
GPKG = os.path.join(BASE, 'raw', 'x', 'GHS_UCDB_REGION_EUROPE_R2024A.gpkg')
OUT = os.path.join(R, 'bozze-grafici', 'europa-v2', 'data')
os.makedirs(OUT, exist_ok=True)

PAESI = {'Russia': 'Russia', 'United Kingdom': 'Regno Unito', 'Germany': 'Germania', 'Italy': 'Italia', 'Spain': 'Spagna',
         'Ukraine': 'Ucraina', 'France': 'Francia', 'Poland': 'Polonia', 'Netherlands': 'Paesi Bassi', 'Romania': 'Romania',
         'Switzerland': 'Svizzera', 'Sweden': 'Svezia', 'Belgium': 'Belgio', 'Belarus': 'Bielorussia', 'Hungary': 'Ungheria',
         'Serbia': 'Serbia', 'Czechia': 'Cechia', 'Portugal': 'Portogallo', 'Norway': 'Norvegia', 'Austria': 'Austria',
         'Greece': 'Grecia', 'Slovakia': 'Slovacchia', 'North Macedonia': 'Macedonia del Nord', 'Finland': 'Finlandia',
         'Albania': 'Albania', 'Kosovo': 'Kosovo', 'Bulgaria': 'Bulgaria', 'Ireland': 'Irlanda', 'Denmark': 'Danimarca',
         'Croatia': 'Croazia', 'Bosnia and Herzegovina': 'Bosnia ed Erzegovina', 'Moldova': 'Moldavia', 'Lithuania': 'Lituania',
         'Slovenia': 'Slovenia', 'Montenegro': 'Montenegro', 'Estonia': 'Estonia', 'Latvia': 'Lettonia', 'Iceland': 'Islanda',
         'Jersey': 'Jersey', 'Luxembourg': 'Lussemburgo', 'Malta': 'Malta'}
# nomi italiani delle città più note (le altre restano come nel file JRC)
NOMI = {'Milan': 'Milano', 'Moscow': 'Mosca', 'London': 'Londra', 'Paris': 'Parigi', 'Saint Petersburg': 'San Pietroburgo',
        'Barcelona': 'Barcellona', 'Berlin': 'Berlino', 'Athens': 'Atene', 'Naples': 'Napoli', 'Kyiv': 'Kiev', 'Rome': 'Roma',
        'Rotterdam [The Hague]': "Rotterdam-L'Aia", 'Warsaw': 'Varsavia', 'Lisbon': 'Lisbona', 'Bucharest': 'Bucarest',
        'Munich': 'Monaco di Baviera', 'Hamburg': 'Amburgo', 'Stockholm': 'Stoccolma', 'Brussels': 'Bruxelles', 'Kharkiv': 'Charkiv',
        'Copenhagen': 'Copenaghen', 'Turin': 'Torino', 'Prague': 'Praga', 'Belgrade': 'Belgrado', 'Lyon': 'Lione',
        'Nizhny Novgorod': 'Nižnij Novgorod', 'Cologne': 'Colonia', 'Kazan': 'Kazan’', 'Dublin': 'Dublino', 'Rostov-on-Don': 'Rostov sul Don',
        'Florence': 'Firenze', 'Genoa': 'Genova', 'Padua': 'Padova', 'Syracuse': 'Siracusa', "Reggio nell'Emilia": 'Reggio Emilia',
        'Bolzano - Bozen': 'Bolzano', 'Odesa': 'Odessa', 'Dusseldorf': 'Düsseldorf', 'Frankfurt': 'Francoforte', 'Marseille': 'Marsiglia',
        'Thessaloniki': 'Salonicco', 'Antwerp': 'Anversa', 'Krakow': 'Cracovia', 'Seville': 'Siviglia', 'Zurich': 'Zurigo',
        'Hanover': 'Hannover', 'Nuremberg': 'Norimberga', 'Zagreb': 'Zagabria', 'Saragozza': 'Saragozza', 'Zaragoza': 'Saragozza',
        'Lviv': 'Leopoli', 'Gothenburg': 'Göteborg', 'Lodz': 'Łódź', 'Dresden': 'Dresda', 'Poznan': 'Poznań', 'Edinburgh': 'Edimburgo',
        'Málaga': 'Malaga', 'Geneva': 'Ginevra', 'Lausanne': 'Losanna', 'Ljubljana': 'Lubiana', 'Nice': 'Nizza', 'Strasbourg': 'Strasburgo',
        'Toulouse': 'Tolosa', 'Valletta': 'La Valletta', 'Vilnius': 'Vilnius', 'Chișinău': 'Chișinău', 'Basel': 'Basilea',
        'Bern': 'Berna', 'Luxembourg': 'Lussemburgo', 'Munster': 'Münster', 'Cork': 'Cork', 'Bruges': 'Bruges', 'Ghent': 'Gand',
        'Liege': 'Liegi', 'Aachen': 'Aquisgrana', 'Mainz': 'Magonza', 'Trier': 'Treviri', 'Regensburg': 'Ratisbona',
        'Augsburg': 'Augusta', 'Salzburg': 'Salisburgo', 'Innsbruck': 'Innsbruck', 'Graz': 'Graz', 'Split': 'Spalato',
        'Rijeka': 'Fiume', 'Koper': 'Capodistria', 'Pula': 'Pola', 'Zadar': 'Zara', 'Nicosia': 'Nicosia'}

ANNI = {'t': [1970, 1980, 1990, 2000, 2010], 'g': [1970, 1980, 1990, 2000, 2010, 2020], 'pm': [2000, 2005, 2010, 2015, 2020],
        'co2': [1975, 1980, 1985, 1990, 1995, 2000, 2005, 2010, 2015, 2020, 2024], 'v': list(range(1985, 2026, 5)),
        'ab': list(range(1975, 2026, 5))}
SETTORI = ['AGR', 'ENE', 'IND', 'RES', 'TRA', 'WAS', 'INT']


def num(x):
    try:
        v = float(x)
        return None if math.isnan(v) else v
    except (TypeError, ValueError):
        return None


def rnd(v, d):
    if v is None: return None
    return int(round(v)) if d == 0 else round(v, d)


# --- baricentri (in Mollweide nel file JRC) -> gradi
con = sqlite3.connect(GPKG)
tr = pyproj.Transformer.from_crs('ESRI:54009', 'EPSG:4326', always_xy=True)
LON = {}
for uid, x, y in con.execute('select ID_UC_G0, GC_UCC_LON_2025, GC_UCC_LAT_2025 from UC_centroids'):
    lo, la = tr.transform(x, y)
    LON[str(int(uid))] = (lo, la)

righe = list(csv.DictReader(open(LARGO, encoding='utf-8')))
print(len(righe), 'centri urbani nel file JRC Europa')
citta, scartate, controlli = [], [], []
for r in righe:
    uid = str(int(float(r['ID_UC_G0'])))
    lo, la = LON[uid]
    en = r['GC_UCN_MAI_2025']
    if lo > 60:
        scartate.append(en); continue
    pop = num(r['GC_POP_TOT_2025'])
    ab = {y: num(r['GH_POP_TOT_%d' % y]) for y in range(1975, 2031, 5)}
    # CO2: somma dei settori
    co2, co2pc = [], []
    for y in ANNI['co2']:
        vals = [num(r.get('EM_CO2_%s_%d' % (s, y))) for s in SETTORI]
        tot = None if all(v is None for v in vals) else sum(v or 0 for v in vals)
        jt = num(r.get('EM_CO2_TOT_%d' % y))
        if tot is not None and jt is not None and jt > 1000:
            controlli.append(abs(tot - jt) / jt)
        p = ab[y] if y in ab else (ab[2020] + (ab[2025] - ab[2020]) * (y - 2020) / 5 if ab[2020] and ab[2025] else None)
        co2.append(tot)
        co2pc.append(tot / p if tot is not None and p else None)
    s = {
        't': [rnd(num(r['CL_B01_CUR_%d' % y]), 2) for y in ANNI['t']],
        'g': [rnd(num(r['CL_UTC_T32_%d' % y]), 0) for y in ANNI['g']],
        'pm': [rnd(num(r['EM_PM2_CON_%d' % y]), 0) for y in ANNI['pm']],
        'co2': [rnd(v, 2) for v in co2pc],
        'v': [rnd(num(r['GR_AVG_GRN_%d' % y]), 3) for y in ANNI['v']],
        'ab': [rnd(ab[y], 0) for y in ANNI['ab']],
        'bu': [rnd((num(r['GH_BUS_TOT_%d' % y]) or 0) / 1e6, 1) for y in ANNI['ab']],
    }
    c = {'id': uid, 'n': NOMI.get(en, en), 'en': en, 'p': PAESI.get(r['GC_CNT_GAD_2025'], r['GC_CNT_GAD_2025']),
         'pop': rnd(pop, 0), 'km2': rnd(num(r['GC_UCA_KM2_2025']), 0), 's': s}
    if pop and pop >= 1e6:
        c['g'] = 1
        c['co2t'] = [rnd(v / 1e6 if v is not None else None, 3) for v in co2]
    if en == 'Milan':
        c['nomi'] = r['GC_UCN_LIS_2025']
        c['settori'] = {k: [rnd((num(r['EM_CO2_%s_%d' % (k, y)]) or 0) / 1e6, 3) for y in ANNI['co2']] for k in SETTORI}
    citta.append(c)

print('restano', len(citta), 'a ovest degli Urali; scartate', len(scartate))
print('controllo CO2 somma settori contro totale JRC: scarto massimo %.4f%%' % (100 * max(controlli)))
assert max(controlli) < 0.01
# nomi doppi: aggiungo il paese nel menu (lo fa la pagina); qui controllo solo che gli id siano unici
assert len({c['id'] for c in citta}) == len(citta)
grandi = [c for c in citta if c.get('g')]
print(len(grandi), 'grandi città (oltre un milione di abitanti nel 2025)')
mi = [c for c in citta if c['en'] == 'Milan'][0]
print('Milano:', mi['pop'], 'abitanti,', mi['km2'], 'km2;', mi['nomi'])

meta = {'fonte': 'JRC, Commissione europea, GHS Urban Centre Database 2025 (R2024A, versione 1.2, 15/05/2026)',
        'licenza': 'CC BY 4.0', 'scaricato': '2026-12-10', 'centri_jrc': len(righe), 'centri': len(citta),
        'scartati_urali': len(scartate), 'grandi': len(grandi)}
json.dump({'meta': meta, 'anni': ANNI, 'citta': citta}, open(os.path.join(OUT, 'europa.json'), 'w', encoding='utf-8'),
          ensure_ascii=False, separators=(',', ':'))

MIS = [('t', 'temperatura media del decennio, °C'), ('g', 'giorni l’anno di caldo pesante (UTCI oltre 32 °C), media del decennio'),
       ('pm', 'polveri sottili PM2,5, µg/m³, media pesata sugli abitanti'), ('co2', 'CO2 per abitante, tonnellate'),
       ('v', 'indice di verde (NDVI) nelle zone costruite, da 0 a 1'), ('ab', 'abitanti'), ('bu', 'superficie costruita, km²')]
with open(os.path.join(OUT, 'europa_grandi.csv'), 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f, delimiter=';')
    w.writerow(['città', 'paese', 'misura', 'anno', 'valore'])
    for c in sorted(grandi, key=lambda c: -c['pop']):
        for k, lab in MIS:
            for y, v in zip(ANNI[k if k != 'bu' else 'ab'], c['s'][k]):
                if v is not None:
                    w.writerow([c['n'], c['p'], lab, y, str(v).replace('.', ',')])
        for y, v in zip(ANNI['co2'], c['co2t']):
            if v is not None:
                w.writerow([c['n'], c['p'], 'CO2 totale, milioni di tonnellate', y, str(v).replace('.', ',')])
for fn in ('europa.json', 'europa_grandi.csv'):
    print(fn, os.path.getsize(os.path.join(OUT, fn)) // 1024, 'KB')
