"""Delitti denunciati con autore noto: Milano, le altre grandi città e l'Italia (capitolo "Quanti autori si trovano").

Fonte: Istat, Delitti denunciati dalle forze di polizia all'autorità giudiziaria (dataflow 73_67 DCCV_DELITTIPS),
CSV SDMX scaricati il 2 dicembre 2026 in istat_scarico_2026-12/raw/ (solo lettura, nessuna richiesta online):
  tavola 2  "Tipo, identità dell'autore, commessi durante l'anno - grandi comuni":
            Y_KNOWN_OFFENDER_IDEN 9 = tutti i delitti denunciati, 1 = di cui con autore noto  -> NUMERI USATI
  tavola 1  "Tipo di reato" (solo il totale, 9)                         -> controllo dei totali, e totale Italia
  tavola 3  "Con autore noto, tipo e periodo del commesso delitto",
            periodo YRDUR = delitti commessi durante l'anno             -> controllo dei «noti», e «noti» Italia
  tavola 5  "Delitti di cui si è scoperto l'autore - grandi comuni" (già in percentuale) -> controllo delle quote
  tavola 6  stessa cosa per l'Italia                                    -> controllo della quota Italia
Metodo: quota = delitti con autore noto / delitti denunciati x 100, per tipo, città e anno, commessi nell'anno.
Ogni tipo è preso così com'è: nessuna somma di voci (i sottotipi dei furti non sommano al totale dei furti).
Uscita: docs/reati/data/autori_noti.json
Uso: python -I -X utf8 reati/scripts/autori_noti.py
"""
import json, os, sys
import pandas as pd

R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
RAW = os.path.join(R, 'istat_scarico_2026-12', 'raw')
OUT = os.path.join(R, 'docs', 'reati', 'data', 'autori_noti.json')
ANNO = '2025'
CITTA = {'015146': 'Milano', '058091': 'Roma', '001272': 'Torino', '063049': 'Napoli',
         '010025': 'Genova', '037006': 'Bologna', '048017': 'Firenze'}
# tipi mostrati nel grafico: almeno 300 denunce a Milano nel 2025
TIPI = [('TOT', 'Tutti i delitti'), ('DRUG', 'Stupefacenti'), ('RECEIV', 'Ricettazione'),
        ('RAPE', 'Violenze sessuali'), ('SHOPTHEF', 'Furti nei negozi'), ('CULPINJU', 'Lesioni dolose'),
        ('ROBBER', 'Rapine'), ('MENACE', 'Minacce'), ('BLOWS', 'Percosse'),
        ('SWINCYB', 'Truffe e frodi online'), ('THEFT', 'Furti, tutti'), ('BURGTHEF', 'Furti in casa'),
        ('DAMAGE', 'Danneggiamenti'), ('PICKTHEF', 'Borseggi'), ('CARTHEF', "Furti d'auto")]


def leggi(nome):
    d = pd.read_csv(os.path.join(RAW, nome), dtype=str,
                    usecols=['REF_AREA', 'TYPE_CRIME', 'Y_KNOWN_OFFENDER_IDEN', 'REFERENCE_PERIOD_CRIME', 'TIME_PERIOD', 'OBS_VALUE'])
    d['v'] = pd.to_numeric(d.OBS_VALUE, errors='coerce')
    return d


def due(t):
    return pd.concat([leggi('73_67_DF_DCCV_DELITTIPS_%s__4terr_015146.csv' % t),
                      leggi('73_67_DF_DCCV_DELITTIPS_%s__15terr_058091.csv' % t)])


t1, t2, t3, t5 = due(1), due(2), due(3), due(5)
t6 = leggi('73_67_DF_DCCV_DELITTIPS_6__4terr_015146.csv')
t3 = t3[t3.REFERENCE_PERIOD_CRIME == 'YRDUR']
CTRL = []

# --- controllo 1: totale (tavola 2, 9) = tavola 1, e noti (tavola 2, 1) = tavola 3 YRDUR, per le 7 città, tutti i tipi e anni
k = ['REF_AREA', 'TYPE_CRIME', 'TIME_PERIOD']
tot2 = t2[t2.Y_KNOWN_OFFENDER_IDEN == '9'].set_index(k).v
not2 = t2[t2.Y_KNOWN_OFFENDER_IDEN == '1'].set_index(k).v
for nome, a, b in [('totali tavola 2 = tavola 1', tot2, t1[t1.REF_AREA.isin(CITTA)].set_index(k).v),
                   ('autore noto tavola 2 = tavola 3 (commessi nell\'anno)', not2, t3[t3.REF_AREA.isin(CITTA)].set_index(k).v)]:
    j = pd.concat([a, b], axis=1, keys=['a', 'b']).dropna()
    nd = int((j.a != j.b).sum())
    CTRL.append('%s: %d righe confrontate, %d differenze' % (nome, len(j), nd))
    assert len(j) > 1000 and nd == 0, nome
j = pd.concat([tot2, not2], axis=1, keys=['tot', 'noti']).dropna()
sopra = j[j.noti > j.tot]
# note: nei file ci sono 2 righe incoerenti (contrabbando 2016, Genova e Napoli): tipo non usato qui
assert set(sopra.index.get_level_values('TYPE_CRIME')) <= {'SMUGGL'}, sopra
CTRL.append('autore noto sopra il totale: %d righe su %d, solo contrabbando 2016 (non usato)' % (len(sopra), len(j)))

q2 = (not2 / tot2 * 100)
# --- controllo 2: quota calcolata = tavola 5 (percentuale pubblicata), entro l'arrotondamento
p5 = t5.set_index(k).v
j = pd.concat([q2, p5], axis=1, keys=['calc', 'pub']).dropna()
scarto = float((j.calc - j.pub).abs().max())
CTRL.append('quota calcolata vs tavola 5 (7 città, %d righe): scarto massimo %.3f punti' % (len(j), scarto))
assert scarto < 0.051


def riga_citta(cod):
    if cod == 'IT':
        tot = t1[(t1.REF_AREA == 'IT') & (t1.TIME_PERIOD == ANNO)].set_index('TYPE_CRIME').v
        noti = t3[(t3.REF_AREA == 'IT') & (t3.TIME_PERIOD == ANNO)].set_index('TYPE_CRIME').v
    else:
        tot = tot2.xs((cod, ANNO), level=['REF_AREA', 'TIME_PERIOD'])
        noti = not2.xs((cod, ANNO), level=['REF_AREA', 'TIME_PERIOD'])
    return tot, noti


citta = []
for cod in list(CITTA) + ['IT']:
    tot, noti = riga_citta(cod)
    r = {'nome': CITTA.get(cod, 'Italia'), 'codice': cod}
    for chiave, tipo in [('tutti', 'TOT'), ('furti', 'THEFT'), ('borseggi', 'PICKTHEF')]:
        r[chiave] = {'delitti': int(tot[tipo]), 'noti': int(noti[tipo]), 'quota': round(noti[tipo] / tot[tipo] * 100, 1)}
    citta.append(r)
citta.sort(key=lambda r: (r['codice'] == 'IT', -r['tutti']['quota']))

# --- controllo 3: quota Italia calcolata (tavola 1 + tavola 3) = tavola 6
tot_it, noti_it = riga_citta('IT')
p6 = t6[(t6.REF_AREA == 'IT') & (t6.TIME_PERIOD == ANNO)].set_index('TYPE_CRIME').v
j = pd.concat([noti_it / tot_it * 100, p6], axis=1, keys=['calc', 'pub']).dropna()
scarto = float((j.calc - j.pub).abs().max())
CTRL.append('quota Italia %s calcolata vs tavola 6 (%d tipi): scarto massimo %.3f punti' % (ANNO, len(j), scarto))
assert scarto < 0.051

tot_mi, noti_mi = riga_citta('015146')
tipi = []
for cod, nome in TIPI:
    assert tot_mi[cod] >= 300, cod
    tipi.append({'codice': cod, 'nome': nome,
                 'delitti': int(tot_mi[cod]), 'noti': int(noti_mi[cod]), 'quota': round(noti_mi[cod] / tot_mi[cod] * 100, 1),
                 'it_delitti': int(tot_it[cod]), 'it_noti': int(noti_it[cod]), 'it_quota': round(noti_it[cod] / tot_it[cod] * 100, 1)})

# in quante delle 7 città la quota è più alta che a Milano, per tipo (per la nota sotto il grafico)
peggio = {}
for cod, _ in TIPI:
    v = {c: q2[(c, cod, ANNO)] for c in CITTA}
    peggio[cod] = sorted(CITTA[c] for c in CITTA if c != '015146' and v[c] < v['015146'])

serie = {a: round(q2[('015146', 'TOT', a)], 1) for a in sorted(set(t2.TIME_PERIOD)) if ('015146', 'TOT', a) in q2.index and a >= '2010'}
prima = leggi('73_67_DF_DCCV_DELITTIPS_3__4terr_015146.csv')
prima = prima[(prima.REF_AREA == 'IT') & (prima.TYPE_CRIME == 'TOT') & (prima.TIME_PERIOD == ANNO)].set_index('REFERENCE_PERIOD_CRIME').v
assert int(prima['YRBEF']) + int(prima['YRDUR']) == int(prima['YRBEFDUR'])
CTRL.append('Italia %s: autori scoperti per delitti di anni prima %d + dell\'anno %d = %d (tavola 3)' % (
    ANNO, prima['YRBEF'], prima['YRDUR'], prima['YRBEFDUR']))

out = {'anno': int(ANNO),
       'fonte': "Istat, delitti denunciati dalle forze di polizia all'autorità giudiziaria (DCCV_DELITTIPS), tavole 1, 2, 3, 5, 6; scaricato il 2 dicembre 2026",
       'metodo': "quota = delitti commessi nell'anno con autore noto / delitti denunciati commessi nell'anno x 100",
       'citta': citta, 'tipi': tipi, 'citta_con_quota_piu_bassa_di_milano': peggio,
       'serie_milano': serie,
       'italia_noti_anni_prima': int(prima['YRBEF']),
       'controlli': CTRL}
with open(OUT, 'w', encoding='utf-8', newline='') as f:
    json.dump(out, f, ensure_ascii=False, separators=(',', ':'))
print('\n'.join(CTRL))
for r in citta:
    print(r['nome'], r['tutti'], r['furti']['quota'], r['borseggi']['quota'])
for t in tipi:
    print(t['nome'], t['quota'], t['it_quota'], peggio[t['codice']])
print('serie', serie)
print('scritto', OUT, os.path.getsize(OUT), 'byte')
