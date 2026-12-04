"""Quanto costa il taxi: indice dei prezzi della voce taxi a Milano dal 2005 e corsa a tariffa fissa Malpensa-Milano dal 2021.

Fonte e metodo
- Indici dei prezzi al consumo di Milano (Comune di Milano su dati ISTAT, CC BY), medie annue con 2005 = 100, dal file della pagina
  «Quanto costa vivere a Milano»: docs/costo-vita/data/voci_annue_2005_100_v3.json (voce "taxi" e indice generale). Non si ricalcola
  niente: si riusa la serie gia' pubblicata. Fino al 2010 la voce si chiama "Taxi", dal 2011 "Trasporto passeggeri su taxi".
- Corsa in taxi per l'aeroporto: Osservatorio prezzi del Ministero delle imprese (MIMIT), prezzo medio mensile a Milano, gia' scaricato
  per la pagina costo-vita (costo-vita/pulito/prezzi_medi_milano_mimit.csv, gennaio 2021 - settembre 2026).
  Secondo file: la pagina della Regione Lombardia (taxi/raw/regione_tariffe_aeroporti.html) dice che dal 1 luglio 2024 la tariffa
  predeterminata Malpensa - Milano (qualunque via) e' 114 euro: il MIMIT deve dare 114 da luglio 2024. Quindi la corsa del MIMIT e'
  quella a prezzo fisso Malpensa - Milano.
- Delibera regionale n. 6828/2026 (taxi/raw/regione_dgr_6828_2026_tariffe_taxi.pdf): adeguamento 2026 negativo (tariffe confermate)
  e indagine "cliente misterioso" della Regione dell'autunno 2025.
Uso: python -I -X utf8 taxi/scripts/tariffe.py   (dalla radice del repo)
"""
import csv, html as H, json, os, re
from pypdf import PdfReader

R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
RAW = os.path.join(R, 'taxi', 'raw')
OUT = os.path.join(R, 'bozze-grafici', 'taxi-v2', 'data', 'tariffe.json')

cv = json.load(open(os.path.join(R, 'docs', 'costo-vita', 'data', 'voci_annue_2005_100_v3.json'), encoding='utf-8'))
anni = cv['anni']
tx = [v for v in cv['voci'] if v['id'] == 'taxi'][0]['serie']
gen = cv['generale']
assert len(tx) == len(gen) == len(anni) and tx[0] == 100 and gen[0] == 100
serie = [{'a': a, 'taxi': t, 'gen': g} for a, t, g in zip(anni, tx, gen)]
# secondo file (generale): il CSV della pagina costo-vita con gli indici annui 2005 = 100
with open(os.path.join(R, 'docs', 'costo-vita', 'data', 'indici_annui_2005_100.csv'), encoding='utf-8', newline='') as fh:
    g2 = {int(r['anno']): float(r['generale_milano']) for r in csv.DictReader(fh, delimiter=';')}
assert all(abs(g2[a] - g) < 0.05 for a, g in zip(anni, gen)), 'indice generale diverso tra JSON e CSV'
# secondo file (taxi): indici mensili base 2015 = 100 (costo-vita/pulito): la media 2025 divisa per la media 2015 deve dare
# lo stesso rapporto della serie annua 2005 = 100
mm = {}
with open(os.path.join(R, 'costo-vita', 'pulito', 'nic_milano_voci_base2015.csv'), encoding='utf-8', newline='') as fh:
    for r in csv.DictReader(fh, delimiter=';'):
        if r['voce'] == 'taxi':
            mm.setdefault(int(r['periodo'][:4]), []).append(float(r['indice_base2015_100']))
rap_mensile = (sum(mm[2025]) / len(mm[2025])) / (sum(mm[2015]) / len(mm[2015]))
rap_annuo = tx[anni.index(2025)] / tx[anni.index(2015)]
assert abs(rap_mensile / rap_annuo - 1) < 0.01, (rap_mensile, rap_annuo)

# anno in cui il taxi supera di piu' i prezzi in generale
diff = [(s['taxi'] - s['gen'], s['a']) for s in serie]

# ---------- corsa Malpensa - Milano (MIMIT) ----------
mesi = []
with open(os.path.join(R, 'costo-vita', 'pulito', 'prezzi_medi_milano_mimit.csv'), encoding='utf-8', newline='') as fh:
    for r in csv.DictReader(fh, delimiter=';'):
        if r['prodotto'].startswith('Taxi - Corsa Per L'):
            assert r['prezzo_min_eur'] == r['prezzo_max_eur'] == r['prezzo_medio_eur'], 'prezzo non fisso: %s' % r
            mesi.append({'m': '%s-%02d' % (r['anno'], int(r['mese'])), 'eur': float(r['prezzo_medio_eur'])})
mesi.sort(key=lambda x: x['m'])
cambi = [mesi[0]] + [x for i, x in enumerate(mesi) if i and x['eur'] != mesi[i - 1]['eur']]
# inflazione nello stesso periodo: la tabella "da gennaio 2021 a settembre 2026" della pagina costo-vita
with open(os.path.join(R, 'docs', 'costo-vita', 'data', 'prezzi_gen2021_set2026.csv'), encoding='utf-8', newline='') as fh:
    pg = [r for r in csv.DictReader(fh, delimiter=';') if r['prodotto'].startswith('Taxi per l')][0]
assert float(pg['prezzo_medio_primo_mese_eur']) == mesi[0]['eur'] and float(pg['prezzo_medio_set_2026_eur']) == mesi[-1]['eur']
infl = {'da': pg['primo_mese'], 'var_pct': float(pg['variazione_pct']), 'inflazione_pct': float(pg['inflazione_generale_stesso_periodo_pct']),
        'come_inflazione_eur': float(pg['prezzo_se_fosse_salito_come_l_inflazione_eur'])}
reg = open(os.path.join(RAW, 'regione_tariffe_aeroporti.html'), encoding='utf-8', errors='replace').read()
reg = ' '.join(H.unescape(re.sub(r'<[^>]+>', ' ', reg)).split())
m = re.search(r'dal 1° luglio (\d{4}) le seguenti tariffe predeterminate: - Aeroporto Malpensa / Milano \(qualunque via della città\) o viceversa: (\d+) euro', reg)
assert m, 'frase della Regione non trovata'
anno_reg, eur_reg = int(m.group(1)), float(m.group(2))
assert [x['eur'] for x in mesi if x['m'] == '%d-07' % anno_reg] == [eur_reg], 'MIMIT e Regione non tornano'

# ---------- delibera 2026 ----------
d = ' '.join(' '.join(p.extract_text() or '' for p in PdfReader(os.path.join(RAW, 'regione_dgr_6828_2026_tariffe_taxi.pdf')).pages).split())
def pct(pat):
    mm = re.search(pat, d)
    assert mm, pat
    return float(mm.group(1).replace(',', '.'))
mc = {'pagamento_elettronico': pct(r'dispositivi elettronici \d+%\*\* (\d+,\d)%'),
      'percorso_corretto': pct(r'applicazione del per- ?corso \d+%\*\* (\d+,\d)%'),
      'tariffa_corretta': pct(r'appli- ?cata correttamente la tariffa \d+%\*\* (\d+,\d)%'),
      'auto_ecologiche': pct(r'.ecologiche. \d+%\* (\d+,\d)%')}
adeg = re.search(r'adeguamento 2025 \+\d+,\d+% Adeguamento 2026 (-\s?\d+,\d+)%', d)
assert adeg, 'adeguamento 2026 non trovato (o non negativo)'
out = {'generato_da': 'taxi/scripts/tariffe.py', 'fonte_indici': cv['fonte'], 'serie': serie,
       'max_scarto': {'punti': round(max(diff)[0], 1), 'anno': max(diff)[1]},
       'malpensa': {'mesi': mesi, 'cambi': cambi, 'regione_dal': '%d-07' % anno_reg, 'regione_eur': eur_reg, 'inflazione': infl},
       'cliente_misterioso_2025': mc, 'adeguamento_2026_pct': float(adeg.group(1).replace(' ', '').replace(',', '.')),
       'controlli': {'taxi_mensile_vs_annuo_2015_2025': [round(rap_mensile, 4), round(rap_annuo, 4)]}}
with open(OUT, 'w', encoding='utf-8', newline='') as fh:
    json.dump(out, fh, ensure_ascii=False, separators=(',', ':'))
print('taxi 2005-2025: %.1f -> %.1f | generale %.1f -> %.1f' % (tx[0], tx[-1], gen[0], gen[-1]))
print('cambi Malpensa:', cambi)
print('cliente misterioso:', mc, '| adeguamento 2026:', adeg.group(1), '| controllo taxi 2015-2025:', round(rap_mensile, 4), round(rap_annuo, 4))
print('scritto', OUT, os.path.getsize(OUT), 'byte')
