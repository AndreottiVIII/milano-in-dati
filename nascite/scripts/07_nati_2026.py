"""Nati nel comune di Milano mese per mese, 2019-2026 (gennaio-agosto 2026 provvisorio), con il confronto
gennaio-agosto di ogni anno.

Fonte: ISTAT, IstatData, bilancio demografico mensile dei comuni (POPORESBIL1), file scaricato il 2 dicembre 2026
in istat_scarico_2026-12/raw/ (licenza CC BY 4.0):
  - 22_315_DF_DCIS_POPORESBIL1_24__4terr_015146.csv  comune di Milano (015146), Città metropolitana (ITC45),
    Lombardia (ITC4), Italia (IT); righe mensili (FREQ=M) e annuali (FREQ=A).
Controlli con file diversi:
  - 22_315_DF_DASH_DCIS_POPORESBIL1_24__4terr_015146.csv: stessa tavola dal cruscotto ISTAT, deve dare gli stessi nati.
  - popolazione/pulito/istat_bilancio_milano_2019_2024_mensile.csv e ..._annuale.csv: scarico ISTAT di novembre 2026
    per la pagina popolazione (riga «Totale»), deve dare gli stessi nati per mese e per anno 2019-2024.
  - docs/nascite/data/riepilogo.json, voce nati_istat_bilancio: gli annuali ISTAT già scritti nella pagina.

Metodo.
  - Nati = DATA_TYPE LBIRTH (nati vivi), SEX 9 (totale). Controllo: maschi (1) + femmine (2) = totale ogni mese.
  - I mesi di un anno sommati danno il dato annuale ISTAT (righe FREQ=A) per ogni anno completo 2019-2025.
  - «Gennaio-agosto» = somma dei mesi 1-8: l'ultimo mese del 2026 nel file è agosto.
  - OBS_STATUS «p» = provvisorio: 2025 e 2026 sono provvisori (lo script lo scrive nel JSON).
  - Morti (DEATH) e residenti a fine mese (POPEND) servono solo per una frase di contesto.
  - Non si sommano mai voci di livelli diversi: solo totali (SEX 9) per ogni territorio, mesi dello stesso anno.

Scrive docs/nascite/data/nati_mensili_2019_2026.json.
Uso (dalla cartella del progetto): python -I -X utf8 nascite/scripts/07_nati_2026.py
"""
import csv, json, os

P = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
RAW = os.path.join(P, 'istat_scarico_2026-12', 'raw')
OUT = os.path.join(P, 'docs', 'nascite', 'data', 'nati_mensili_2019_2026.json')
F1 = '22_315_DF_DCIS_POPORESBIL1_24__4terr_015146.csv'
F2 = '22_315_DF_DASH_DCIS_POPORESBIL1_24__4terr_015146.csv'
TER = {'015146': 'comune', 'ITC45': 'provincia', 'ITC4': 'lombardia', 'IT': 'italia'}
ANNI = list(range(2019, 2027))
MESI_CONFRONTO = 8  # gennaio-agosto


def leggi(nome):
    d, st = {}, {}
    with open(os.path.join(RAW, nome), encoding='utf-8') as f:
        for r in csv.DictReader(f):
            k = (r['REF_AREA'], r['DATA_TYPE'], r['SEX'], r['FREQ'], r['TIME_PERIOD'])
            assert k not in d, k
            d[k] = int(round(float(r['OBS_VALUE'])))
            st[k] = r['OBS_STATUS']
    return d, st


D, ST = leggi(F1)
D2, _ = leggi(F2)


def mese(ter, tipo, a, m, sex='9', d=D):
    return d.get((ter, tipo, sex, 'M', '%d-%02d' % (a, m)))


def anno(ter, tipo, a, sex='9'):
    return D.get((ter, tipo, sex, 'A', str(a)))


# --- controlli
for (ter, tipo, sex, fr, t), v in D.items():
    if tipo == 'LBIRTH':
        assert D2[(ter, tipo, sex, fr, t)] == v, ('cruscotto diverso', ter, t)
        if sex == '9':
            assert D[(ter, tipo, '1', fr, t)] + D[(ter, tipo, '2', fr, t)] == v, ('M+F', ter, t)

out = {'fonte': 'ISTAT, bilancio demografico mensile dei comuni (POPORESBIL1), scaricato il 2 dicembre 2026',
       'anni': ANNI, 'ultimo_mese_2026': None, 'provvisori': [], 'territori': {}}
for ter, nome in TER.items():
    nati, tot, gen_ago = {}, {}, {}
    for a in ANNI:
        v = [mese(ter, 'LBIRTH', a, m) for m in range(1, 13)]
        nati[a] = v
        if all(x is not None for x in v):
            ann = anno(ter, 'LBIRTH', a)
            assert ann is not None and sum(v) == ann, ('somma mesi != anno', ter, a, sum(v), ann)
            tot[a] = ann
        assert all(x is not None for x in v[:MESI_CONFRONTO]), (ter, a)
        gen_ago[a] = sum(v[:MESI_CONFRONTO])
    out['territori'][nome] = {'nati': {str(a): nati[a] for a in ANNI}, 'totale_anno': {str(a): tot[a] for a in tot},
                              'gen_ago': {str(a): gen_ago[a] for a in ANNI}}

ult = max(m for m in range(1, 13) if mese('015146', 'LBIRTH', 2026, m) is not None)
assert ult == MESI_CONFRONTO, ult
out['ultimo_mese_2026'] = ult
out['provvisori'] = sorted({int(k[4][:4]) for k, s in ST.items() if s == 'p' and k[0] == '015146' and k[1] == 'LBIRTH'})
assert out['provvisori'] == [2025, 2026], out['provvisori']

# --- secondo file: scarico di novembre per la pagina popolazione (2019-2024)
pm = os.path.join(P, 'popolazione', 'pulito', 'istat_bilancio_milano_2019_2024_mensile.csv')
pa = os.path.join(P, 'popolazione', 'pulito', 'istat_bilancio_milano_2019_2024_annuale.csv')
chk = {}
with open(pm, encoding='utf-8') as f:
    for r in csv.DictReader(f):
        if r['Sesso'] != 'Totale' or int(r['Mese']) > 12:  # il mese 13 è l'aggiustamento statistico, senza nati
            continue
        k = (int(r['Anno']), int(r['Mese']))
        assert k not in chk, k
        chk[k] = int(float(r['Nati vivi']))
assert len(chk) == 72, len(chk)
for (a, m), v in chk.items():
    assert mese('015146', 'LBIRTH', a, m) == v, ('popolazione mensile diverso', a, m, v)
with open(pa, encoding='utf-8') as f:
    for r in csv.DictReader(f):
        a = int(r['Anno'])
        assert anno('015146', 'LBIRTH', a) == int(float(r['Nati vivi'])), ('popolazione annuale diverso', a)
rj = json.load(open(os.path.join(P, 'docs', 'nascite', 'data', 'riepilogo.json'), encoding='utf-8'))
for a, v in zip(rj['anni'], rj['citta']['nati_istat_bilancio']):
    if a >= 2019:
        assert anno('015146', 'LBIRTH', a) == v, ('riepilogo pagina diverso', a)

# --- contesto del comune, gennaio-agosto 2026
c = out['territori']['comune']
out['contesto_comune_2026'] = {
    'morti_gen_ago': sum(mese('015146', 'DEATH', 2026, m) for m in range(1, 9)),
    'morti_gen_ago_2025': sum(mese('015146', 'DEATH', 2025, m) for m in range(1, 9)),
    'residenti_fine_agosto': mese('015146', 'POPEND', 2026, 8),
    'residenti_fine_2025': mese('015146', 'POPEND', 2025, 12),
}
# controllo: popolazione di fine mese = inizio mese successivo
assert mese('015146', 'POPEND', 2026, 7) == mese('015146', 'BEG_P', 2026, 8)

json.dump(out, open(OUT, 'w', encoding='utf-8', newline=''), ensure_ascii=False, separators=(',', ':'))

# --- riepilogo a video
ga = c['gen_ago']
print('Comune, nati gennaio-agosto:', ga)
print('Totale anno:', c['totale_anno'])
print('2026 vs 2025: %+.1f%%' % ((ga['2026'] / ga['2025'] - 1) * 100), ' vs 2019: %+.1f%%' % ((ga['2026'] / ga['2019'] - 1) * 100))
for t in ('provincia', 'lombardia', 'italia'):
    g = out['territori'][t]['gen_ago']
    print(t, g['2025'], g['2026'], '%+.1f%%' % ((g['2026'] / g['2025'] - 1) * 100), 'min?', min(g, key=g.get))
n = c['nati']
print('mesi 2026 sotto 2025:', sum(1 for m in range(8) if n['2026'][m] < n['2025'][m]))
for m in range(8):
    col = [n[str(a)][m] for a in ANNI]
    print('mese', m + 1, col, 'min' if col[-1] == min(col) else '')
print('set-dic 2025:', sum(n['2025'][8:]), ' servono per pareggiare 2025:', c['totale_anno']['2025'] - ga['2026'])
print(out['contesto_comune_2026'])
print('scritto', OUT, os.path.getsize(OUT), 'byte')
