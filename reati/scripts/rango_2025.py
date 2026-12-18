"""Classifica di tutte le province per denunce ogni 100.000 abitanti, estesa al 2025.
Uso: python -I -X utf8 reati/scripts/rango_2025.py [tassi.csv] [conteggi.csv]
Scrive docs/reati/data/rango_province_tutte_2025.json (stessa forma di rango_province_tutte.json, anni 2006-2025).
Il file senza suffisso resta com'e' (convenzione del filone: i file _2025 sono quelli nuovi).

FONTE (ISTAT, "Delitti denunciati dalle forze di polizia all'autorita' giudiziaria", CC BY 4.0), scarico del 18/12/2026:
- tassi.csv (default reati/raw/istat/df9_TOT_tutte_aree_2024_2025.csv): tasso totale per 100.000, tutte le aree, 2024-2025
  https://esploradati.istat.it/SDMXWS/rest/data/73_67_DF_DCCV_DELITTIPS_9/A..CRIMET.TOT..?startPeriod=2024
- conteggi.csv (default reati/raw/istat/df1_TOT_milano_monza_2024_2025.csv): numero di denunce, totale, Italia, Milano,
  Monza e Brianza, Lodi, 2024-2025
  https://esploradati.istat.it/SDMXWS/rest/data/73_67_DF_DCCV_DELITTIPS_1/A.ITC45+IT108+ITC49+IT.CRIMEN.TOT..?startPeriod=2022
  (formato application/vnd.sdmx.data+csv). Copia dello scarico: _idee/corriere_2026-12-18/fonti/raw/istat/
  (tasso_tutte_aree_2024_2025.csv e tot_area.csv) nella cartella principale.

METODO (lo stesso di build.py, analisi.py e pagina_v2_dati.py)
- province: codici di 5 caratteri ITC/ITD/ITE/ITF/ITG piu' IT108, IT109, IT110 (106 nel 2024 e nel 2025);
- posto = ordine decrescente del tasso pubblicato dall'ISTAT;
- Milano con Monza: denunce e abitanti delle due province sommati (abitanti = denunce / tasso x 100.000);
  il posto si calcola togliendo Milano e Monza dall'elenco e mettendo al loro posto la somma.

CONTROLLI (il programma si ferma se uno fallisce)
1. 2024: il tasso di ogni provincia nel file nuovo e' uguale a quello di rango_province_tutte.json, e il posto ricalcolato
   e' lo stesso (106 province); il posto di Milano con Monza nel 2024 torna 3.
2. 2025: le 10 province gia' nella pagina (riepilogo_2025.json) hanno lo stesso tasso.
3. Milano+Monza 2024 e 2025 uguale a serie_totale_2025.json (6.276,2 e 6.327,8).
"""
import csv, json, os, sys

QUI = os.path.dirname(os.path.abspath(__file__))
R = os.path.dirname(QUI)
M = os.path.dirname(R)
D = os.path.join(M, 'docs', 'reati', 'data')
F_TASSI = sys.argv[1] if len(sys.argv) > 1 else os.path.join(R, 'raw', 'istat', 'df9_TOT_tutte_aree_2024_2025.csv')
F_CONT = sys.argv[2] if len(sys.argv) > 2 else os.path.join(R, 'raw', 'istat', 'df1_TOT_milano_monza_2024_2025.csv')
NUOVO = 2025


def check(nome, ok, info=''):
    print(('OK     ' if ok else 'ERRORE ') + nome, info)
    if not ok:
        raise SystemExit(1)


def leggi(path, data_type):
    out = {}
    for r in csv.DictReader(open(path, encoding='utf-8-sig')):
        if r['DATA_TYPE'] != data_type or r['TYPE_CRIME'] != 'TOT' or r['Y_KNOWN_OFFENDER_IDEN'] != '9' \
                or r['REFERENCE_PERIOD_CRIME'] != 'YRDUR' or r['OBS_VALUE'] == '':
            continue
        out[(r['REF_AREA'], int(r['TIME_PERIOD']))] = float(r['OBS_VALUE'])
    return out


def is_prov(a):
    return (len(a) == 5 and a[:2] == 'IT' and a[2] in 'CDEFG') or a in ('IT108', 'IT109', 'IT110')


rate = leggi(F_TASSI, 'CRIMET')
cnt = leggi(F_CONT, 'CRIMEN')
old = json.load(open(os.path.join(D, 'rango_province_tutte.json'), encoding='utf-8'))
check('file vecchio fino al 2024', old['anni'][-1] == NUOVO - 1, old['anni'][-1])

# nome -> codice dalla tabella pubblicata delle province (stessa fonte dei nomi del file vecchio)
nome2cod = {}
for r in csv.DictReader(open(os.path.join(D, 'province_totale_anno.csv'), encoding='utf-8')):
    if int(r['anno']) == NUOVO - 1:
        nome2cod[r['provincia']] = r['codice_istat']
check('106 province con codice nel 2024', len(nome2cod) == 106 and all(p['n'] in nome2cod for p in old['province'] if p['r'][-1]))


def classifica(y):
    lst = sorted(((v, a) for (a, yy), v in rate.items() if yy == y and is_prov(a)), reverse=True)
    return lst, {a: i + 1 for i, (_, a) in enumerate(lst)}


def con_monza(y, lst):
    pop = lambda a: cnt[(a, y)] / rate[(a, y)] * 100000
    comb = (cnt[('ITC45', y)] + cnt[('IT108', y)]) / (pop('ITC45') + pop('IT108')) * 100000
    l2 = sorted([(v, a) for v, a in lst if a not in ('ITC45', 'IT108')] + [(comb, 'COMB')], reverse=True)
    return round(comb, 1), [a for _, a in l2].index('COMB') + 1, l2


# controllo 1: 2024
l24, pos24 = classifica(NUOVO - 1)
diff = [(p['n'], p['t'][-1], rate.get((nome2cod[p['n']], NUOVO - 1))) for p in old['province']
        if p['t'][-1] is not None and abs(p['t'][-1] - rate.get((nome2cod[p['n']], NUOVO - 1), -1)) > 1e-9]
check('1a. tassi 2024 uguali al file pubblicato', not diff and len(l24) == 106, f'{len(l24)} province, {len(diff)} diverse {diff[:3]}')
diffr = [p['n'] for p in old['province'] if p['r'][-1] is not None and p['r'][-1] != pos24[nome2cod[p['n']]]]
check('1b. posti 2024 uguali al file pubblicato', not diffr, diffr[:5])
mm24, rk24, _ = con_monza(NUOVO - 1, l24)
check('1c. Milano con Monza 2024: 3º', rk24 == old['milano_con_monza'][str(NUOVO - 1)] == 3, (mm24, rk24))

# 2025
l25, pos25 = classifica(NUOVO)
check('stesse 106 province nel 2025', len(l25) == 106 and set(pos25) == set(pos24), len(l25))
riep = json.load(open(os.path.join(D, 'riepilogo_2025.json'), encoding='utf-8'))
cod2nome = {c: n for n, c in nome2cod.items()}
diff = [(x['nome'], x['tasso']) for x in riep['province_ultimo_anno']
        if round(rate[(nome2cod[x['nome']], NUOVO)], 1) != x['tasso']]
check('2. le 10 province 2025 della pagina hanno lo stesso tasso', not diff and len(riep['province_ultimo_anno']) == 10, diff)
mm25, rk25, l2 = con_monza(NUOVO, l25)
serie = json.load(open(os.path.join(D, 'serie_totale_2025.json'), encoding='utf-8'))
check('3. Milano+Monza 2024 e 2025 uguale a serie_totale_2025.json',
      serie['anni'][-1] == NUOVO and [mm24, mm25] == serie['tasso']['milano_monza'][-2:], (mm24, mm25, serie['tasso']['milano_monza'][-2:]))

res = {'anni': old['anni'] + [NUOVO],
       'n_province': {**old['n_province'], str(NUOVO): len(l25)},
       'milano_con_monza': {**old['milano_con_monza'], str(NUOVO): rk25},
       'milano_con_monza_tasso': {str(NUOVO - 1): mm24, str(NUOVO): mm25},
       'scaricato_ultimo_anno': '2026-12-18',
       'province': []}
for p in old['province']:
    c = nome2cod.get(p['n'])
    v = rate.get((c, NUOVO)) if c else None
    res['province'].append({'n': p['n'], 'r': p['r'] + [pos25.get(c)], 't': p['t'] + [v]})
check('tutte le province del 2025 nel file', sum(1 for p in res['province'] if p['r'][-1]) == 106)
with open(os.path.join(D, 'rango_province_tutte_2025.json'), 'w', encoding='utf-8', newline='') as f:
    json.dump(res, f, ensure_ascii=False, separators=(',', ':'))

print('\n== 2025, prime 6:', [(cod2nome[a], v, i + 1) for i, (v, a) in enumerate(l25[:6])])
print('Milano', pos25['ITC45'], rate[('ITC45', NUOVO)], '| Milano con Monza', mm25, 'posto', rk25,
      '| prime 3 con Monza:', [(cod2nome.get(a, 'Milano+Monza'), round(v, 1)) for v, a in l2[:3]])
print('Milano con Monza per anno:', res['milano_con_monza'])
print('scritto rango_province_tutte_2025.json,', len(res['province']), 'province')
