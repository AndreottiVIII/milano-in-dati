"""Taxi ogni 1.000 abitanti: Milano e Roma (ISTAT) a confronto con Londra, Parigi, Barcellona e Berlino, anno 2024.

Fonte e metodo (file in taxi/raw/, scaricati il 4 dicembre 2026 da taxi/scripts/scarica.py)
- Milano e Roma: licenze 2024 e residenti ISTAT al 1/1/2025, dal file della pagina (bozze-grafici/taxi-v2/data/taxi.json,
  scritto da taxi/scripts/taxi.py). Area: il comune.
- Londra: Department for Transport, tabella TAXI0104 (foglio del 1 aprile 2024): taxi (black cab) e auto a noleggio con
  conducente (private hire vehicles, PHV) autorizzati da Transport for London. Residenti: ONS, stima a meta' 2024 (tabella MYE4
  del file mid-2025). Area: la Greater London (33 distretti). Secondo file: la serie TAXI0101 deve dare gli stessi numeri.
- Parigi: SDES, rapporto 2026 dell'Osservatorio nazionale taxi e VTC, anno 2024: "plus de 29 taxis pour 10 000 habitants" nei
  comuni della prefettura di polizia di Parigi (Parigi e parte dei tre dipartimenti vicini). Il rapporto da' solo la soglia:
  usiamo 2,9 ogni 1.000 come valore minimo. Controllo: nelle tabelle XLSX l'Ile-de-France ha 22.400 taxi e 18 ogni 10.000.
- Barcellona: AMB, Informe de la mobilitat 2024: licenze del taxi metropolitano 2024 (36 comuni dell'area metropolitana).
  Residenti: AMB, La Metropoli en 100 indicadors 2025, censimento annuale al 1/1/2024.
- Berlino: LABO (Land Berlin), pagina sul periodo di osservazione: "5.400 Taxen im Dezember 2024". Residenti al 31/12/2024:
  Amt fuer Statistik Berlin-Brandenburg, rapporto A I 7 - m 12/24 (riga Dicembre, colonna di fine mese).
Licenze ogni 1.000 abitanti = licenze (o veicoli) / residenti * 1.000.
Non c'e' un dato pubblico affidabile sul noleggio con conducente (NCC) a Milano: per questo le auto a noleggio ci sono solo per Londra.
Uso: python -I -X utf8 taxi/scripts/europa.py   (dalla radice del repo, dopo taxi.py)
"""
import json, os, re, zipfile, xml.etree.ElementTree as ET
import openpyxl
from pypdf import PdfReader

R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
RAW = os.path.join(R, 'taxi', 'raw')
OUT = os.path.join(R, 'bozze-grafici', 'taxi-v2', 'data', 'europa.json')


def raw(n):
    return os.path.join(RAW, n)


def pdf_testo(n):
    return '\n'.join(p.extract_text() or '' for p in PdfReader(raw(n)).pages)


def num(s):
    return int(re.sub(r'[^\d]', '', s))


# ---------- lettore minimo di fogli ODS (solo libreria standard) ----------
NS = {'t': 'urn:oasis:names:tc:opendocument:xmlns:table:1.0', 'x': 'urn:oasis:names:tc:opendocument:xmlns:text:1.0',
      'o': 'urn:oasis:names:tc:opendocument:xmlns:office:1.0'}


def ods(n):
    root = ET.fromstring(zipfile.ZipFile(raw(n)).read('content.xml'))
    fogli = {}
    for t in root.iter('{%s}table' % NS['t']):
        righe = []
        for r in t.iter('{%s}table-row' % NS['t']):
            celle = []
            for c in r:
                k = min(int(c.get('{%s}number-columns-repeated' % NS['t'], '1')), 40)
                v = c.get('{%s}value' % NS['o'])
                if v is None:
                    v = ' '.join(''.join(p.itertext()) for p in c.iter('{%s}p' % NS['x']))
                celle += [v] * k
            righe.append(celle)
        fogli[t.get('{%s}name' % NS['t'])] = righe
    return fogli


# ---------- Milano e Roma (ISTAT) ----------
tx = json.load(open(os.path.join(R, 'bozze-grafici', 'taxi-v2', 'data', 'taxi.json'), encoding='utf-8'))
ci = {c['nome']: c for c in tx['citta']}
citta = []
for nome in ('Milano', 'Roma'):
    c = ci[nome]
    citta.append({'nome': nome, 'taxi': c['lic2024'], 'residenti': c['residenti'], 'per1000': round(c['lic2024'] / c['residenti'] * 1000, 2),
                  'area': 'il comune', 'quando': '2024', 'fonte': 'ISTAT'})

# ---------- Londra ----------
f = ods('dft_taxi0104.ods')
riga = [r for r in f['TAXI0104_2024'] if r and r[0] == 'E12000007'][0]
intest = [r for r in f['TAXI0104_2024'] if r and r[0] == 'ONS code'][0]
col = {h.split(' [')[0]: i for i, h in enumerate(intest)}
lon_taxi, lon_phv = int(riga[col['Total taxis']]), int(riga[col['Total PHVs']])
lon_acc = int(riga[col['Wheelchair accessible taxis']])
riga26 = [r for r in f['TAXI0104_2026'] if r and r[0] == 'E12000007'][0]
lon26 = {'taxi': int(riga26[col['Total taxis']]), 'phv': int(riga26[col['Total PHVs']])}
# secondo file: serie storica TAXI0101 (migliaia)
s1 = ods('dft_taxi0101.ods')['TAXI0101a']
r24 = [r for r in s1 if r and r[0] == '2024'][0]
assert abs(float(r24[1]) * 1000 - lon_taxi) < 1 and abs(float(r24[5]) * 1000 - lon_phv) < 1, 'TAXI0101 e TAXI0104 non tornano'
wb = openpyxl.load_workbook(raw('ons_mye25tablesew.xlsx'), read_only=True, data_only=True)
m4 = list(wb['MYE4'].iter_rows(values_only=True))
h4 = [r for r in m4 if r and r[0] == 'Code'][0]
lon_pop = [r for r in m4 if r and r[0] == 'E12000007'][0][h4.index('Mid-2024')]
assert 8_500_000 < lon_pop < 9_500_000
citta.append({'nome': 'Londra', 'taxi': lon_taxi, 'phv': lon_phv, 'residenti': lon_pop,
              'per1000': round(lon_taxi / lon_pop * 1000, 2), 'phv_per1000': round(lon_phv / lon_pop * 1000, 2),
              'taxi_accessibili': lon_acc, 'area': 'la Greater London', 'quando': '1 aprile 2024', 'fonte': 'Department for Transport; ONS',
              'nel_2026': lon26})

# ---------- Parigi ----------
t = pdf_testo('sdes_taxi_vtc_rapport_2026.pdf')
m = re.search(r'plus\s+de\s+(\d+)\s+taxis\s+pour\s+10\s*000\s+habitants', t)
assert m, 'soglia di Parigi non trovata'
par10k = int(m.group(1))
wb2 = openpyxl.load_workbook(raw('sdes_taxi_vtc_rapport_2026_donnees.xlsx'), read_only=True, data_only=True)
t5 = [ws for ws in wb2.worksheets if ws.title.strip() == 'Tableau 5'][0]
idf = [r for r in t5.iter_rows(values_only=True) if r and any(str(c).startswith('le-de-France', 1) for c in r if c)][0]
idf = [c for c in idf if c is not None]
assert idf[1] == 22400 and idf[2] == 18, idf
citta.append({'nome': 'Parigi', 'taxi': None, 'per1000': par10k / 10, 'almeno': True,
              'area': 'i comuni della prefettura di polizia di Parigi', 'quando': '2024', 'fonte': 'SDES',
              'idf_taxi': idf[1], 'idf_per10000': idf[2]})

# ---------- Barcellona ----------
t = pdf_testo('amb_informe_mobilitat_2024.pdf')
m = re.search(r'Llic\S*ncies\s+([\d.]+)\s+([\d.]+)\s+([\d.]+)', t)
assert m, 'licenze di Barcellona non trovate'
bcn_lic = num(m.group(3))  # colonne 2019, 2023, 2024
m2 = re.search(r'H\S*brids\s+([\d.]+)\s+([\d,]+)%\s+([\d.]+)\s+([\d,]+)%', t)
bcn_ibr = float(m2.group(4).replace(',', '.')) if m2 else None
t2 = pdf_testo('amb_metropoli_100_indicadors_2025.pdf')
m = re.search(r"a l.AMB residien un total de\s+([\d.]+)\s+persones", re.sub(r'\s+', ' ', t2))
assert m, 'residenti AMB non trovati'
bcn_pop = num(m.group(1))
assert 3_000_000 < bcn_pop < 3_800_000 and 9_000 < bcn_lic < 12_000
citta.append({'nome': 'Barcellona', 'taxi': bcn_lic, 'residenti': bcn_pop, 'per1000': round(bcn_lic / bcn_pop * 1000, 2),
              'quota_ibride': bcn_ibr, 'area': 'i 36 comuni dell’area metropolitana', 'quando': '2024', 'fonte': 'AMB'})

# ---------- Berlino ----------
h = open(raw('berlin_labo_beobachtungszeitraum.html'), encoding='utf-8', errors='replace').read()
m = re.search(r'Von\s+([\d.]+)\s+Taxen\s+im\s+Dezember\s+2024\s+auf\s+über\s+([\d.]+)\s+Taxen\s+Ende\s+Januar\s+2026', h)
assert m, 'taxi di Berlino non trovati'
ber_taxi, ber_26 = num(m.group(1)), num(m.group(2))
t = pdf_testo('berlin_statistik_A01-07-00_2024m12.pdf')
righe = [l for l in t.split('\n') if l.strip().startswith('Dezember.')]
assert len(righe) >= 3, 'righe Dezember non trovate'
# righe 1-3 della tabella 1: insieme, uomini, donne. L'ultimo numero = popolazione a fine mese (migliaia separate da spazi)
fine = [num(re.findall(r'\d{1,3}(?: \d{3}){1,2}', r)[-1]) for r in righe[:3]]
ber_pop = fine[0]
assert fine[1] + fine[2] == ber_pop, 'uomini + donne non tornano: %s' % fine
assert 3_500_000 < ber_pop < 4_000_000, ber_pop
citta.append({'nome': 'Berlino', 'taxi': ber_taxi, 'residenti': ber_pop, 'per1000': round(ber_taxi / ber_pop * 1000, 2),
              'area': 'il Land di Berlino', 'quando': 'dicembre 2024', 'fonte': 'LABO; Amt für Statistik Berlin-Brandenburg',
              'taxi_gennaio_2026': ber_26})

citta.sort(key=lambda c: -c['per1000'])
out = {'generato_da': 'taxi/scripts/europa.py', 'scaricato': '2026-12-04', 'citta': citta,
       'note': 'Le aree non sono uguali: per Parigi e Barcellona le licenze valgono su piu comuni, per Milano e Roma sul comune.'}
with open(OUT, 'w', encoding='utf-8', newline='') as fh:
    json.dump(out, fh, ensure_ascii=False, separators=(',', ':'))
for c in citta:
    print('%-10s taxi %6s  residenti %9s  %.2f ogni 1.000%s%s' % (c['nome'], c.get('taxi'), c.get('residenti'), c['per1000'],
          ' (almeno)' if c.get('almeno') else '', '  + PHV %.2f' % c['phv_per1000'] if 'phv_per1000' in c else ''))
print('Londra accessibili', lon_acc, 'su', lon_taxi, '| 2026', lon26, '| Barcellona ibride %', bcn_ibr, '| Berlino gen 2026', ber_26)
print('scritto', OUT, os.path.getsize(OUT), 'byte')
