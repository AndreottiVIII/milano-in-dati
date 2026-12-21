"""Costruisce i file della pagina «Di cosa si muore a Milano» a partire dai CSV ISTAT scaricati in raw/.
Uso: python -I -X utf8 scripts/03_costruisci.py
Scrive in ../docs/cause-morte/data/: riepilogo.json (tutti i numeri della pagina) e alcuni CSV scaricabili.
Territori: Milano = città metropolitana (codice ISTAT ITC45), Lombardia (ITC4), Italia (IT), per residenza del defunto.
Anni: 2010-2024 (il 2024 aggiunto il 21/12/2026 con 06_aggiungi_2024.py). Prima del 2010 la «provincia di Milano» dei dati ISTAT comprende Monza e Brianza (3,8 milioni di abitanti
contro 3,0): le due serie non si confrontano e il 2003-2009 non è usato."""
import csv, json, os, sys

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(BASE, 'raw')
OUT = os.path.join(os.path.dirname(BASE), 'docs', 'cause-morte', 'data')
os.makedirs(OUT, exist_ok=True)
ANNO_ETA = 2024   # anno dei morti per eta' (demo.istat.it)
ANNI = list(range(2010, 2025))
AREE = {'mi': 'ITC45', 'lo': 'ITC4', 'it': 'IT'}
SESSI = {'1': 'M', '2': 'F', '9': 'T'}

# gruppi mostrati nella pagina: id -> (nome, nome corto, codici ISTAT sommati)
GRUPPI = [
    ('tum', 'Tumori', 'Tumori', ['2']),
    ('cir', 'Cuore e vasi sanguigni', 'Cuore e vasi', ['7']),
    ('res', 'Malattie dell’apparato respiratorio', 'Respiratorio', ['8']),
    ('dem', 'Demenza e Alzheimer', 'Demenza', ['5_1', '6_2']),
    ('nerv', 'Altre malattie del sistema nervoso', 'Parkinson e altre', ['6', '-6_2']),
    ('dia', 'Diabete', 'Diabete', ['4_1']),
    ('dig', 'Malattie dell’apparato digerente', 'Digerente', ['9']),
    ('ext', 'Cause esterne (incidenti, cadute, suicidi…)', 'Cause esterne', ['17']),
    ('cov', 'Covid-19', 'Covid-19', ['20']),
    ('inf', 'Altre malattie infettive', 'Infezioni', ['1']),
    ('mal', 'Cause non ben precisate', 'Non precisate', ['16']),
    # voci di dettaglio
    ('polm', 'Tumore del polmone', 'Polmone', ['2_1_8']),
    ('colon', 'Tumore del colon e del retto', 'Colon-retto', ['2_1_4']),
    ('seno', 'Tumore del seno', 'Seno', ['2_1_10']),
    ('prost', 'Tumore della prostata', 'Prostata', ['2_1_14']),
    ('panc', 'Tumore del pancreas', 'Pancreas', ['2_1_6']),
    ('isch', 'Malattie ischemiche del cuore (infarto compreso)', 'Infarto e simili', ['7_1']),
    ('cereb', 'Malattie cerebrovascolari (ictus)', 'Ictus', ['7_3']),
    ('stra', 'Incidenti stradali', 'Strade', ['17_1_1']),
    ('cad', 'Cadute accidentali', 'Cadute', ['17_1_2']),
    ('suic', 'Suicidio e autolesione', 'Suicidi', ['17_2']),
    ('omi', 'Omicidio e aggressione', 'Aggressioni', ['17_3']),
    ('tot', 'Tutte le cause', 'Tutte', ['99']),
]


def leggi(area, tavola):
    fn = os.path.join(RAW, 'istat_RES_%d_%s.csv' % (tavola, area))
    if not os.path.exists(fn):
        return []
    return list(csv.DictReader(open(fn, encoding='utf-8')))


def indice(righe, tipo):
    """(codice causa, sesso, anno) -> valore, per un tipo di dato (DEATH, MRATE, STMRATE)"""
    d = {}
    for r in righe:
        if r['DATA_TYPE'] == tipo and r['AGE'] == 'TOTAL' and r['OBS_VALUE'] != '':
            d[(r['UNDERLY_DEATH_EUSL'], SESSI[r['SEX']] if r['SEX'] in SESSI else '?', int(r['TIME_PERIOD']))] = float(r['OBS_VALUE'])
    return d


def somma(d, codici, sesso, anno):
    t = 0.0
    for c in codici:
        segno = -1 if c.startswith('-') else 1
        v = d.get((c.lstrip('-'), sesso, anno))
        if v is None:
            return None
        t += segno * v
    return t


def serie(d, codici, sesso, nd=2):
    out = []
    for a in ANNI:
        v = somma(d, codici, sesso, a)
        out.append(None if v is None else round(v, nd))
    return out


def eta_anno():
    """Morti dell'ultimo anno (ANNO_ETA) per classe di età e sesso (ISTAT, demo.istat.it, decessi da anagrafe, provincia di Milano)."""
    fn = os.path.join(RAW, 'demo_decessi_tassi_Milano.csv')
    righe = list(csv.reader(open(fn, encoding='utf-8')))[2:]
    classi = ['0-4', '5-9', '10-14', '15-19', '20-24', '25-29', '30-34', '35-39', '40-44', '45-49', '50-54', '55-59',
              '60-64', '65-69', '70-74', '75-79', '80-84', '85-89', '90-94', '95 e più']
    d = {'M': {}, 'F': {}}
    for r in righe:
        if len(r) < 7 or r[2] != str(ANNO_ETA):
            continue
        sx = {'Maschi': 'M', 'Femmine': 'F'}.get(r[3])
        if sx and r[4] in classi:
            d[sx][r[4]] = int(r[5])
    E = {'anno': ANNO_ETA, 'classi': [c.replace(' e più', '+') for c in classi], 'M': [d['M'][c] for c in classi], 'F': [d['F'][c] for c in classi]}
    E['totale'] = sum(E['M']) + sum(E['F'])

    def mediana(v):
        tot, cum = sum(v), 0
        for i, x in enumerate(v):
            if cum + x >= tot / 2:
                larg = 5 if i < len(v) - 1 else 10
                return i * 5 + (tot / 2 - cum) / x * larg
            cum += x
    tt = [a + b for a, b in zip(E['M'], E['F'])]
    E['mediana'] = {'M': round(mediana(E['M']), 1), 'F': round(mediana(E['F']), 1), 'T': round(mediana(tt), 1)}
    return E


def scrivi_csv(R):
    nomi = {g['id']: g['nome'] for g in R['gruppi']}
    fn = os.path.join(OUT, 'morti_per_causa_milano.csv')
    with open(fn, 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f, delimiter=';')
        w.writerow(['gruppo', 'anno', 'sesso', 'morti', 'morti_ogni_100000_grezzo', 'tasso_standardizzato_ogni_100000'])
        for gid in nomi:
            for s in 'TMF':
                for i, a in enumerate(R['anni']):
                    st = R['mi']['st'].get(gid, {}).get(s, [None] * len(R['anni']))[i]
                    w.writerow([nomi[gid], a, {'T': 'tutti', 'M': 'uomini', 'F': 'donne'}[s], R['mi']['dec'][gid][s][i],
                                R['mi']['mr'][gid][s][i], '' if st is None else st])
    fn2 = os.path.join(OUT, 'tassi_standardizzati_territori.csv')
    with open(fn2, 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f, delimiter=';')
        w.writerow(['territorio', 'gruppo', 'anno', 'sesso', 'tasso_standardizzato_ogni_100000'])
        for k, tn in (('mi', 'Milano'), ('lo', 'Lombardia'), ('it', 'Italia')):
            for gid, v in R[k]['st'].items():
                for s in 'TMF':
                    for i, a in enumerate(R['anni']):
                        if v[s][i] is not None:
                            w.writerow([tn, nomi[gid], a, {'T': 'tutti', 'M': 'uomini', 'F': 'donne'}[s], v[s][i]])
    fn3 = os.path.join(OUT, 'morti_per_eta_%d.csv' % ANNO_ETA)
    with open(fn3, 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f, delimiter=';')
        w.writerow(['classe_eta', 'uomini', 'donne'])
        for c, m, d in zip(R['eta']['classi'], R['eta']['M'], R['eta']['F']):
            w.writerow([c, m, d])
    R['file'] = [['morti_per_causa_milano.csv', 'Morti per causa a Milano, anno per anno, con i tassi'],
                 ['tassi_standardizzati_territori.csv', 'Tassi a parità di età: Milano, Lombardia, Italia'],
                 ['morti_per_eta_%d.csv' % ANNO_ETA, 'Morti del %d per età e sesso' % ANNO_ETA]]


def main():
    R = {'meta': {}, 'gruppi': [{'id': g[0], 'nome': g[1], 'corto': g[2]} for g in GRUPPI], 'anni': ANNI}
    dati = {}
    for k, area in AREE.items():
        r1, r8 = leggi(area, 1), leggi(area, 8)
        if not r1:
            print('manca RES_1', area)
            continue
        dec = indice(r1, 'DEATH')
        mr = indice(r1, 'MRATE')
        st = indice(r1 + r8, 'STMRATE')
        dati[k] = (dec, mr, st)
        R[k] = {'dec': {}, 'mr': {}, 'st': {}}
        for gid, nome, corto, cod in GRUPPI:
            R[k]['dec'][gid] = {s: serie(dec, cod, s, 0) for s in 'TMF'}
            # quozienti grezzi ISTAT: per 10.000 abitanti -> per 100.000
            R[k]['mr'][gid] = {s: [None if v is None else round(v * 10, 1) for v in serie(mr, cod, s, 3)] for s in 'TMF'}
            # tassi standardizzati: ISTAT per 10.000 abitanti -> per 100.000
            sd = {s: [None if v is None else round(v * 10, 1) for v in serie(st, cod, s, 3)] for s in 'TMF'}
            if any(v is not None for s in 'TMF' for v in sd[s]):
                R[k]['st'][gid] = sd
        print(k, 'gruppi con tasso standardizzato:', len(R[k]['st']))
    R['eta'] = eta_anno()
    scrivi_csv(R)
    json.dump(R, open(os.path.join(OUT, 'riepilogo.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    print('scritto riepilogo.json', os.path.getsize(os.path.join(OUT, 'riepilogo.json')))


if __name__ == '__main__':
    main()
