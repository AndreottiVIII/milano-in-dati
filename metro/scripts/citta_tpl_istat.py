"""Passeggeri dei mezzi pubblici: Milano e le altre grandi citta', 2024 rispetto al 2019, per la pagina "Il metro' di Milano".
Uso: python -I -X utf8 citta_tpl_istat.py <cartella progetto milano-in-dati>

FONTE (file locali, scaricati da ISTAT il 2 dicembre 2026, licenza CC BY 4.0; nessuna richiesta online):
  istat_scarico_2026-12/raw/609_1_DF_DCCV_URBANENV_13__mi.csv            Dati ambientali nelle citta', Mobilita' urbana -
  istat_scarico_2026-12/raw/609_1_DF_DCCV_URBANENV_13__6terr_058091.csv  trasporto pubblico locale (Milano; Torino, Genova,
                                                                          Bologna, Firenze, Roma, Napoli)
  istat_scarico_2026-12/raw/DF_DCSS_POPRES_SERIES_TV_1__4terr_015146.csv  popolazione media residente (solo controllo)
  istat_scarico_2026-12/raw/DF_DCSS_POPRES_SERIES_TV_1__15terr_058091.csv (solo controllo, altre citta')
  metro/pulito/atm_carta_mobilita_numeri.csv   passeggeri della rete ATM (metro' e superficie), Carte della Mobilita' ATM
  metro/raw/comune_ds1547/ds1547_passeggeri_annui_per_abitante.csv   Comune di Milano, ISTAT Mobilita' urbana tav. 2.1
                                                (edizione vecchia, 2013-2018: solo controllo)

METODO
  LOCTP = passeggeri annui del trasporto pubblico locale del comune. L'unita' non e' scritta nei file (UNIT_MEAS vuoto):
  la ricaviamo cosi'. TOTDEPC, nello stesso file, sono i passeggeri annui per abitante (Milano 2013-2018 quasi identici
  a quelli della tavola ISTAT ripubblicata dal Comune, ds1547). LOCTP x 1.000.000 / TOTDEPC da' la popolazione:
  se torna con i residenti ISTAT di ogni citta' (entro il 2%), LOCTP e' in milioni di passeggeri in un anno.
  Il dato e' un totale di tutti i mezzi pubblici del comune: il file ha i posti-km separati per autobus, tram, filobus,
  metro', funicolari e battelli, ma i passeggeri solo in totale.
  Rapporto 2024/2019 per ogni citta' (ognuna rispetto a se stessa).
  Controllo con ATM: rapporto ISTAT/ATM anno per anno (perimetri diversi: ATM comprende le linee fuori dal comune).
  Mai sommate voci di livelli diversi; nessuna somma tra citta'.
Scrive docs/metro/data/citta_tpl.json."""
import sys, os, json, csv

R = sys.argv[1]
RAW = os.path.join(R, 'istat_scarico_2026-12', 'raw')
OUT = os.path.join(R, 'docs', 'metro', 'data', 'citta_tpl.json')
NOMI = {'015146': 'Milano', '001272': 'Torino', '010025': 'Genova', '037006': 'Bologna',
        '048017': 'Firenze', '058091': 'Roma', '063049': 'Napoli'}
DF = '609_1_DF_DCCV_URBANENV_13'


def leggi_tpl():
    d, st = {}, {}
    for suf in ('__mi', '__6terr_058091'):
        with open(os.path.join(RAW, DF + suf + '.csv'), encoding='utf-8', newline='') as f:
            for r in csv.DictReader(f):
                if r['REF_AREA'] not in NOMI or r['OBS_VALUE'] == '':
                    continue
                if r['DATA_TYPE'] not in ('LOCTP', 'TOTDEPC'):
                    continue
                k = (r['REF_AREA'], r['DATA_TYPE'], int(r['TIME_PERIOD']))
                d[k] = float(r['OBS_VALUE'])
                st[k] = r['OBS_STATUS']
    return d, st


def leggi_pop():
    p = {}
    for nome in ('DF_DCSS_POPRES_SERIES_TV_1__4terr_015146.csv', 'DF_DCSS_POPRES_SERIES_TV_1__15terr_058091.csv'):
        with open(os.path.join(RAW, nome), encoding='utf-8', newline='') as f:
            for r in csv.DictReader(f):
                if r['REF_AREA'] in NOMI and r['INDICATOR'] == 'RESPOP_AV' and r['OBS_VALUE']:
                    p[(r['REF_AREA'], int(r['TIME_PERIOD']))] = float(r['OBS_VALUE'])
    return p


d, st = leggi_tpl()
pop = leggi_pop()

# --- controllo 1: unita' (LOCTP / TOTDEPC = abitanti) ---
for cod, nome in NOMI.items():
    for y in (2019, 2024):
        impl = d[(cod, 'LOCTP', y)] * 1e6 / d[(cod, 'TOTDEPC', y)]
        vero = pop.get((cod, y))
        assert vero, (nome, y)
        scarto = impl / vero - 1
        assert abs(scarto) < 0.02, (nome, y, impl, vero)
        print('unita\' ok  %-8s %d  abitanti ricavati %9.0f  residenti ISTAT %9.0f  (%+.1f%%)' % (nome, y, impl, vero, scarto * 100))

# --- controllo 2: per abitante Milano contro la tavola ISTAT vecchia ripubblicata dal Comune (ds1547) ---
ds = os.path.join(R, 'metro', 'raw', 'comune_ds1547', 'ds1547_passeggeri_annui_per_abitante.csv')
with open(ds, encoding='utf-8-sig', newline='') as f:
    for r in csv.reader(f, delimiter=';'):
        if r and r[0].isdigit():
            y, v = int(r[0]), float(r[1])
            nuovo = d[('015146', 'TOTDEPC', y)]
            assert abs(nuovo / v - 1) < 0.02, (y, v, nuovo)
            print('per abitante %d: ds1547 %.1f, file di oggi %.1f' % (y, v, nuovo))

# --- ATM (Carte della Mobilita') ---
atm = {}
with open(os.path.join(R, 'metro', 'pulito', 'atm_carta_mobilita_numeri.csv'), encoding='utf-8', newline='') as f:
    for r in csv.DictReader(f):
        atm[int(r['anno_dati'])] = int(r['passeggeri_rete_atm_metro_e_superficie']) / 1e6
rapp = {y: round(d[('015146', 'LOCTP', y)] / atm[y] * 100, 1) for y in sorted(atm) if ('015146', 'LOCTP', y) in d}
print('ISTAT su ATM (%):', rapp)

# --- citta', 2024 su 2019 ---
citta = []
for cod, nome in NOMI.items():
    a, b = d[(cod, 'LOCTP', 2019)], d[(cod, 'LOCTP', 2024)]
    serie = {str(y): d[(cod, 'LOCTP', y)] for y in range(2013, 2025) if (cod, 'LOCTP', y) in d}
    stime = [y for y in range(2013, 2025) if st.get((cod, 'LOCTP', y)) == 'e']
    citta.append({'nome': nome, 'cod': cod, 'p2019': round(a, 1), 'p2024': round(b, 1),
                  'pct': round(b / a * 100, 1),
                  'ab2019': d[(cod, 'TOTDEPC', 2019)], 'ab2024': d[(cod, 'TOTDEPC', 2024)],
                  'serie': serie, 'stime': stime})
citta.sort(key=lambda c: -c['pct'])
for c in citta:
    print('%-8s 2019 %7.1f  2024 %7.1f  = %5.1f%%  (per abitante %.1f -> %.1f) stime %s' % (
        c['nome'], c['p2019'], c['p2024'], c['pct'], c['ab2019'], c['ab2024'], c['stime']))

mi = {y: d[('015146', 'LOCTP', y)] for y in range(2000, 2025)}
out = {
    'nota': ("ISTAT, Dati ambientali nelle citta', Mobilita' urbana - trasporto pubblico locale (609_1_DF_DCCV_URBANENV_13), "
             "codice LOCTP: milioni di passeggeri in un anno, tutti i mezzi pubblici del comune; TOTDEPC: per abitante. "
             "Scarico del 2 dicembre 2026, CC BY 4.0. ATM: Carte della Mobilita', passeggeri della rete (metro' e superficie). "
             "Programma: metro/scripts/citta_tpl_istat.py"),
    'citta': citta,
    'milano_serie': mi,
    'atm': {str(y): round(v, 1) for y, v in atm.items()},
    'atm_pct2024': round(atm[2024] / atm[2019] * 100, 1),
    'atm_pct2025': round(atm[2025] / atm[2019] * 100, 1),
    'istat_su_atm': {str(k): v for k, v in rapp.items()},
    'crescita_2016_2019': {'istat': round((mi[2019] / mi[2016] - 1) * 100, 1),
                           'atm': round((atm[2019] / atm[2016] - 1) * 100, 1)},
}
with open(OUT, 'w', encoding='utf-8', newline='') as f:
    json.dump(out, f, ensure_ascii=False, separators=(',', ':'))
print('scritto', OUT, os.path.getsize(OUT), 'byte')
