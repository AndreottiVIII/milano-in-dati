"""Lavoro, passo 5: quanti residenti hanno una laurea (censimento permanente ISTAT, 2018-2024).
Uso: python -I -X utf8 lavoro/scripts/05_laureati.py            (dalla radice del repo, o con il percorso del repo come argomento)

FONTE
  ISTAT, censimento permanente della popolazione, tavole "Popolazione residente di 9 anni e piu' per grado di
  istruzione ed eta' - comuni" (DF_DCSS_ISTR_LAV_PEN_2_TV_1) e "... per grado di istruzione e cittadinanza - comuni"
  (DF_DCSS_ISTR_LAV_PEN_2_TV_2), licenza CC BY 4.0. File CSV scaricati il 2 dicembre 2026 dal servizio SDMX
  dell'ISTAT in istat_scarico_2026-12/raw/ (qui si leggono soltanto, nessuna richiesta in rete).
  Territori: 015146 = comune di Milano, ITC45 = Citta' metropolitana (provincia) di Milano, ITC4 = Lombardia, IT = Italia.

METODO
  Laureati = voce BL (laurea di primo livello) + voce ML_RDD (laurea magistrale o a ciclo unico, vecchio ordinamento,
  dottorato). Quota = laureati / residenti della stessa eta' (voce ALL) x 100. Eta' principale: 25-49 anni.
  Per sesso: M e F; il totale e' T.

CONTROLLI (il programma si ferma se uno non torna; ammessa una differenza di arrotondamento fino a 2 persone
o a 1 per milione,
perche' le cifre ISTAT sono stime arrotondate: i casi sono elencati nel file, voce "scarti_di_arrotondamento")
  1. Per ogni territorio, anno, sesso ed eta': la somma delle voci di titolo di studio (BL, LSE, ML_RDD, NED, PSE,
     USE_IF) e' uguale al totale ALL.
  2. Uomini + donne = totale, per i residenti e per i laureati.
  3. Eta' 9 anni e piu': ML + RDD = ML_RDD; NED = IL + LBNA (nessun titolo = analfabeti + alfabeti senza titolo).
  4. Secondo file (TV_2, per cittadinanza): per ogni territorio, anno e sesso, i residenti di 9 anni e piu' e i
     laureati (BL + ML_RDD) sono uguali a quelli di TV_1; italiani + stranieri = totale.

Output: docs/lavoro/data/laureati.json (file nuovo: non sostituisce nessun file della pagina).
"""
import json, os, sys
import pandas as pd

ROOT = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
RAW = os.path.join(ROOT, 'istat_scarico_2026-12', 'raw')
OUT = os.path.join(ROOT, 'docs', 'lavoro', 'data', 'laureati.json')
TERR = [('015146', 'Milano'), ('ITC45', 'Città metropolitana'), ('ITC4', 'Lombardia'), ('IT', 'Italia')]
ANNI = [str(a) for a in range(2018, 2025)]
ETA = {'Y25-49': '25-49', 'Y50-64': '50-64', 'Y_GE65': '65+', 'Y_GE9': '9+'}
VOCI = ['BL', 'LSE', 'ML_RDD', 'NED', 'PSE', 'USE_IF']


def leggi(nome):
    p = os.path.join(RAW, nome + '__4terr_015146.csv')
    d = pd.read_csv(p, dtype=str, usecols=['REF_AREA', 'GENDER', 'AGE_NOCLASS', 'CITIZENSHIP', 'EDU_ATTAIN', 'TIME_PERIOD', 'OBS_VALUE'])
    d['OBS_VALUE'] = pd.to_numeric(d['OBS_VALUE'], errors='raise')
    assert not d.duplicated(['REF_AREA', 'GENDER', 'AGE_NOCLASS', 'CITIZENSHIP', 'EDU_ATTAIN', 'TIME_PERIOD']).any(), nome
    return d


t1 = leggi('DF_DCSS_ISTR_LAV_PEN_2_TV_1')
t2 = leggi('DF_DCSS_ISTR_LAV_PEN_2_TV_2')
assert set(t1.CITIZENSHIP) == {'TOTAL'}
V = t1.set_index(['REF_AREA', 'GENDER', 'AGE_NOCLASS', 'EDU_ATTAIN', 'TIME_PERIOD']).OBS_VALUE


def v(terr, sesso, eta, voce, anno):
    return int(V[(terr, sesso, eta, voce, anno)])


def laureati(terr, sesso, eta, anno):
    return v(terr, sesso, eta, 'BL', anno) + v(terr, sesso, eta, 'ML_RDD', anno)


# ---------- controlli ----------
scarti = []  # differenze di arrotondamento (le cifre ISTAT sono stime arrotondate): fino a 2 persone o 1 per milione


def uguale(a, b, chiave):
    d = abs(a - b)
    assert d <= max(2, b / 1e6), (chiave, a, b)
    if d:
        scarti.append(list(chiave) + [d])
    return 1


n1 = n2 = n3 = n4 = 0
for terr, _ in TERR:
    for anno in ANNI:
        for eta in ETA:
            for s in 'TMF':
                n1 += uguale(sum(v(terr, s, eta, x, anno) for x in VOCI), v(terr, s, eta, 'ALL', anno), ('voci=ALL', terr, anno, ETA[eta], s))
            n2 += uguale(v(terr, 'M', eta, 'ALL', anno) + v(terr, 'F', eta, 'ALL', anno), v(terr, 'T', eta, 'ALL', anno), ('M+F=T residenti', terr, anno, ETA[eta]))
            n2 += uguale(laureati(terr, 'M', eta, anno) + laureati(terr, 'F', eta, anno), laureati(terr, 'T', eta, anno), ('M+F=T laureati', terr, anno, ETA[eta]))
        for s in 'TMF':
            n3 += uguale(v(terr, s, 'Y_GE9', 'ML', anno) + v(terr, s, 'Y_GE9', 'RDD', anno), v(terr, s, 'Y_GE9', 'ML_RDD', anno), ('ML+RDD', terr, anno, s))
            n3 += uguale(v(terr, s, 'Y_GE9', 'IL', anno) + v(terr, s, 'Y_GE9', 'LBNA', anno), v(terr, s, 'Y_GE9', 'NED', anno), ('IL+LBNA', terr, anno, s))
W = t2.set_index(['REF_AREA', 'GENDER', 'AGE_NOCLASS', 'CITIZENSHIP', 'EDU_ATTAIN', 'TIME_PERIOD']).OBS_VALUE
for terr, _ in TERR:
    for anno in ANNI:
        for s in 'TMF':
            for voce in ['ALL', 'BL', 'ML_RDD']:
                tot = int(W[(terr, s, 'Y_GE9', 'TOTAL', voce, anno)])
                n4 += uguale(tot, v(terr, s, 'Y_GE9', voce, anno), ('TV_2=TV_1', terr, anno, s, voce))
                n4 += uguale(int(W[(terr, s, 'Y_GE9', 'ITL', voce, anno)]) + int(W[(terr, s, 'Y_GE9', 'FRGAPO', voce, anno)]), tot, ('TV_2 ita+str', terr, anno, s, voce))

# ---------- dati ----------
out = {
    'nota': 'Residenti per titolo di studio, censimento permanente ISTAT. laureati = laurea di primo livello + magistrale, '
            'ciclo unico, vecchio ordinamento e dottorato. Ogni lista segue "anni". Quote calcolate dalla pagina: laureati / residenti x 100.',
    'anni': [int(a) for a in ANNI],
    'territori': [{'cod': c, 'nome': n} for c, n in TERR],
    'eta_25_49': {},
    'per_eta': {},
}
for terr, _ in TERR:
    out['eta_25_49'][terr] = {s: {'residenti': [v(terr, s, 'Y25-49', 'ALL', a) for a in ANNI],
                                  'laureati': [laureati(terr, s, 'Y25-49', a) for a in ANNI]} for s in 'TMF'}
    out['per_eta'][terr] = {ETA[e]: {'residenti': [v(terr, 'T', e, 'ALL', a) for a in ANNI],
                                     'laureati': [laureati(terr, 'T', e, a) for a in ANNI]} for e in ['Y50-64', 'Y_GE65']}
out['controlli'] = {
    'somma_voci_uguale_totale': n1,
    'scarti_di_arrotondamento': scarti,
    'uomini_piu_donne_uguale_totale': n2,
    'sottovoci_eta_9_e_piu': n3,
    'secondo_file_TV_2_uguale': n4,
    'esito': 'tutti i controlli tornano',
}
out['fonte'] = 'ISTAT, censimento permanente, DF_DCSS_ISTR_LAV_PEN_2_TV_1 e TV_2 (CC BY 4.0), scaricati il 2 dicembre 2026'
out['generato_da'] = 'lavoro/scripts/05_laureati.py'
with open(OUT, 'w', encoding='utf-8', newline='') as f:
    f.write(json.dumps(out, ensure_ascii=False, separators=(',', ':')))

# riepilogo a video
for terr, nome in TERR:
    e = out['eta_25_49'][terr]
    q = lambda s, i: e[s]['laureati'][i] / e[s]['residenti'][i] * 100
    print(f"{nome:20s} 25-49: 2018 {q('T', 0):.1f}%  2024 {q('T', -1):.1f}%  (donne {q('F', -1):.1f}%, uomini {q('M', -1):.1f}%)")
print('scarti di arrotondamento:', scarti)
print('controlli:', n1, n2, n3, n4, '->', os.path.relpath(OUT, ROOT), os.path.getsize(OUT), 'byte')
