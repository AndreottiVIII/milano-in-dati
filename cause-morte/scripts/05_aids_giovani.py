"""Aggiunta al capitolo «Quando a Milano morivano i trentenni»: quanto pesava l'Aids tra i giovani uomini lombardi.
Uso: python -I -X utf8 cause-morte/scripts/05_aids_giovani.py   (dalla radice del repo)
Scrive docs/cause-morte/data/aids_giovani.json e docs/cause-morte/data/aids_giovani_lombardia.csv.

Fonte principale: ISTAT, «Health for All - Italia» (HFA), versione di giugno 2026, scaricata il 4 dicembre 2026 da
  https://www.istat.it/it/archivio/14562 (file HFA_giugno.zip, copia in cause-morte/raw/fonti_esterne/hfa/).
  Sono i dati dell'indagine ISTAT sulle cause di morte (causa iniziale, residenza del defunto). Il programma HFA è solo
  per Windows e non viene eseguito: qui si leggono direttamente i suoi file di dati (cartella HFA/Data):
    <area>.ind   = numero di indicatori (2 byte) + codici degli indicatori (2 byte ciascuno), nell'ordine dei dati;
    <area>.par   = nomi dei territori (64 caratteri ciascuno, dal byte 7);
    <area>.<anno> = numeri a virgola mobile da 4 byte, prima per indicatore poi per territorio; -1e8 = dato mancante.
  Area 10000 = regioni e Italia (cause di morte per regione dal 1990); area 10300 = province lombarde (cause dal 2003).
  Indicatori usati (codici e nomi dalla «Lista indicatori» di giugno 2026, copia in raw/fonti_esterne/hfa_lista/):
    0283 / 0284 tasso di mortalità uomini 25-34 / 35-44 anni, tutte le cause, per 10.000;
    1074 / 1075 tasso di mortalità per Aids uomini 25-34 / 35-44 anni, per 10.000;
    1066 / 1068 decessi per Aids uomini / uomini 25-44 anni;  0014 / 0015 popolazione uomini 25-34 / 35-44.
  Aids = ICD-9 279.1 fino al 2002, ICD-10 B20-B24 dal 2003 (scheda dell'indicatore nell'aiuto HFA).
Secondo file di controllo: ISTAT, «Mortalità per territorio di residenza» (CMORTE1_RES_1, già in cause-morte/raw/),
  causa 1_2 (Aids), uomini, Lombardia e Italia 2003-2023.
Contesto (non nel grafico): ISS, Centro operativo AIDS, Notiziario ISS 2008 21(5) suppl. 1, tabella 4: casi di Aids
  dall'inizio dell'epidemia per provincia di residenza (copia in raw/fonti_esterne/iss_coa_2008.pdf).
Overdose: numeri scritti a mano dai rapporti DCSA (vedi n['dcsa_*']), solo come contesto nel testo.
Misura nel grafico: morti ogni 100.000 uomini di 25-34 anni in un anno (tasso ISTAT per 10.000 moltiplicato per 10).
Controlli (si ferma se non tornano):
  1. i nomi dei territori nei file .par sono quelli attesi (Lombardia, Italia, Milano);
  2. tasso x popolazione / 10.000 ridà i decessi per Aids degli uomini 25-44 entro il 10%, negli anni 1990-2002 con
     almeno 100 morti (dopo i morti sono pochi e il censimento 2011 cambia le popolazioni): la popolazione dell'indicatore 0014-0015 non è proprio quella usata da ISTAT per i tassi (anche per tutte le
     età 1061 x 0010 resta sotto 1066 fino al 7%); i tassi per Aids e per tutte le cause hanno però lo stesso
     denominatore, quindi la quota dell'Aids non ne risente. Lo scarto massimo va nel JSON;
  3. i decessi per Aids degli uomini nel file HFA e nella tavola CMORTE coincidono per Lombardia e Italia 2003-2023
     entro il 10% (HFA è una versione rivista: lo scarto massimo trovato viene scritto nel JSON);
  4. i morti per Aids non superano mai i morti per tutte le cause; nessun anno mancante 1990-2023.
"""
import csv, json, os, struct, sys

R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
HFA = os.path.join(R, 'cause-morte', 'raw', 'fonti_esterne', 'hfa', 'HFA', 'Data')
CM = os.path.join(R, 'cause-morte', 'raw')
OUT = os.path.join(R, 'docs', 'cause-morte', 'data')
ANNI = list(range(1990, 2024))


def codici(area):
    b = open(os.path.join(HFA, area + '.ind'), 'rb').read()
    n = struct.unpack('<H', b[:2])[0]
    return list(struct.unpack('<%dH' % n, b[2:2 + 2 * n]))


def territori(area):
    b = open(os.path.join(HFA, area + '.par'), 'rb').read()
    out, i = [], 7
    while i + 64 <= len(b):
        s = b[i:i + 64].split(b'\0')[0].decode('latin-1').strip()
        if not s or not s[0].isalpha():
            break
        out.append(s)
        i += 64
    return out


_cache = {}
def valore(area, codice, unita, anno):
    if area not in _cache:
        _cache[area] = codici(area)
    ids = _cache[area]
    b = open(os.path.join(HFA, '%s.%d' % (area, anno)), 'rb').read()
    nu = len(b) // 4 // len(ids)
    assert nu * len(ids) * 4 == len(b), (area, anno)
    k = ids.index(codice)
    v = struct.unpack('<f', b[(k * nu + unita) * 4:(k * nu + unita) * 4 + 4])[0]
    return None if v < -1e7 else v


# ---------- controllo 1: territori ----------
t0, t3 = territori('10000'), territori('10300')
LOM, ITA, MI = t0.index('Lombardia'), t0.index('Italia'), t3.index('Milano')
assert (LOM, ITA, MI) == (2, 20, 3), (LOM, ITA, MI, t0, t3)

def serie(area, unita, codice, anni=ANNI):
    return {a: valore(area, codice, unita, a) for a in anni}

lom = {c: serie('10000', LOM, c) for c in (283, 284, 1074, 1075, 1066, 1068, 14, 15)}
ita = {c: serie('10000', ITA, c) for c in (283, 284, 1074, 1075, 1066, 1067, 1068, 14, 15)}
mi = {c: serie('10300', MI, c, range(2003, 2024)) for c in (1066, 1068)}

# ---------- controllo 4: completezza e ordine ----------
for nome, d in (('Lombardia', lom), ('Italia', ita)):
    for c, s in d.items():
        miss = [a for a, v in s.items() if v is None]
        assert not miss, (nome, c, miss)
    for a in ANNI:
        assert d[1074][a] <= d[283][a] and d[1075][a] <= d[284][a], (nome, a)

# ---------- controllo 2: tasso x popolazione = decessi ----------
scarto2 = 0
for nome, d in (('Lombardia', lom), ('Italia', ita)):
    for a in range(1990, 2003):   # gli anni del racconto; dopo i morti sono pochi e la popolazione cambia col censimento 2011
        if d[1068][a] < 100:      # con pochi morti il tasso a due decimali non basta a ricostruirli
            continue
        stima = d[1074][a] * d[14][a] / 1e4 + d[1075][a] * d[15][a] / 1e4
        scarto2 = max(scarto2, abs(stima - d[1068][a]) / d[1068][a])
        assert abs(stima - d[1068][a]) <= 0.10 * d[1068][a], (nome, a, stima, d[1068][a])

# ---------- controllo 3: HFA contro CMORTE (Aids, uomini) ----------
def cmorte(terr):
    out = {}
    with open(os.path.join(CM, 'istat_RES_1_%s.csv' % terr), encoding='utf-8', newline='') as f:
        for r in csv.DictReader(f):
            if r['DATA_TYPE'] == 'DEATH' and r['UNDERLY_DEATH_EUSL'] in ('1_2', '5_3', '17_1_4') and r['AGE'] == 'TOTAL':
                c = r['UNDERLY_DEATH_EUSL']
                out[(r['SEX'], int(r['TIME_PERIOD'])) if c == '1_2' else (c, r['SEX'], int(r['TIME_PERIOD']))] = int(float(r['OBS_VALUE']))
    return out
cm = {'ITC4': cmorte('ITC4'), 'IT': cmorte('IT'), 'ITC45': cmorte('ITC45')}
scarto3 = {}
for terr, d in (('ITC4', lom), ('IT', ita)):
    m = 0
    for a in range(2003, 2024):
        h, c = d[1066][a], cm[terr][('1', a)]
        m = max(m, abs(h - c) / c)
    scarto3[terr] = round(100 * m, 1)
    assert m <= 0.10, (terr, m)

# ---------- numeri per il testo ----------
x10 = lambda v: round(v * 10, 1)        # per 10.000 -> per 100.000
tot, aids = lom[283], lom[1074]
quota = {a: aids[a] / tot[a] for a in ANNI}
picco = max(ANNI, key=lambda a: aids[a])
calo_tot = tot[1995] - tot[1999]
calo_aids = aids[1995] - aids[1999]
n = {
    'lo_tot_1995': x10(tot[1995]), 'lo_aids_1995': x10(aids[1995]),
    'lo_tot_1999': x10(tot[1999]), 'lo_aids_1999': x10(aids[1999]),
    'lo_tot_1990': x10(tot[1990]), 'lo_aids_1990': x10(aids[1990]),
    'lo_tot_2023': x10(tot[2023]), 'lo_aids_2023': x10(aids[2023]),
    'lo_quota_1995': round(100 * quota[1995]), 'lo_quota_1999': round(100 * quota[1999]),
    'lo_quota_max': round(100 * max(quota.values())), 'lo_quota_max_anno': max(ANNI, key=lambda a: quota[a]),
    'lo_aids_picco_anno': picco, 'lo_aids_picco': x10(aids[picco]),
    'lo_calo_tot_95_99': round(calo_tot * 10, 1), 'lo_calo_aids_95_99': round(calo_aids * 10, 1),
    'lo_quota_calo_95_99': round(100 * calo_aids / calo_tot),
    'lo_altre_1995': x10(tot[1995] - aids[1995]), 'lo_altre_1999': x10(tot[1999] - aids[1999]),
    'lo_quota35_1996': round(100 * lom[1075][1996] / lom[284][1996]),
    'lo_morti_aids_m2544_1995': int(lom[1068][1995]), 'lo_morti_aids_m2544_1999': int(lom[1068][1999]),
    'it_tot_1995': x10(ita[283][1995]), 'it_aids_1995': x10(ita[1074][1995]),
    'it_quota_1995': round(100 * ita[1074][1995] / ita[283][1995]),
    'it_quota_calo_95_99': round(100 * (ita[1074][1995] - ita[1074][1999]) / (ita[283][1995] - ita[283][1999])),
    'it_morti_aids_1995': int(ita[1066][1995] + ita[1067][1995]),
    # provincia di Milano, cause di morte dal 2003 (fino al 2009 con Monza e Brianza), tavola CMORTE
    'mi_aids_2003': cm['ITC45'][('9', 2003)], 'mi_aids_2023': cm['ITC45'][('9', 2023)],
    'mi_aids_m2544_2003': int(mi[1068][2003]), 'mi_aids_m2544_2023': int(mi[1068][2023]),
    # ISS: casi di Aids dall'inizio dell'epidemia al 31/12/2007 per residenza (tabella 4) e per regione (tabella 3)
    'iss_casi_mi_2007': 8901, 'iss_casi_lo_2007': 17660,
    # Overdose (solo contesto, criteri diversi da ISTAT): Direzione centrale per i servizi antidroga, morti rilevati dalle
    # forze di polizia. 1998 e 1999: Relazione al Parlamento 1999 (Dipartimento affari sociali), cap. 2; 2023-2024:
    # DCSA, Relazione annuale 2025, pp. 200-201 (copie in cause-morte/raw/fonti_esterne/dcsa/).
    # ISTAT CMORTE, Italia, uomini e donne: «dipendenza da droghe» (5_3) e «avvelenamenti accidentali» (17_1_4) nel 2006
    # e nel 2007: la prima si dimezza e i secondi raddoppiano (cambio di classificazione), quindi niente serie lunga.
    'it_drog_2006': cm['IT'][('5_3', '9', 2006)], 'it_drog_2007': cm['IT'][('5_3', '9', 2007)],
    'it_avv_2006': cm['IT'][('17_1_4', '9', 2006)], 'it_avv_2007': cm['IT'][('17_1_4', '9', 2007)],
    'dcsa_it_1998': 1080, 'dcsa_it_1999': 1002, 'dcsa_it_2024': 231, 'dcsa_lo_2023': 21, 'dcsa_lo_2024': 13,
}
out = {
    'fonte': 'ISTAT, Health for All - Italia (giugno 2026), indagine sulle cause di morte; controllo con CMORTE1_RES_1',
    'nota': 'Uomini di 25-34 anni, Lombardia e Italia: morti in un anno ogni 100.000, per tutte le cause e per Aids '
            '(ICD-9 279.1 fino al 2002, ICD-10 B20-B24 dal 2003). Residenza del defunto.',
    'anni': ANNI,
    'lombardia': {'tutte': [x10(tot[a]) for a in ANNI], 'aids': [x10(aids[a]) for a in ANNI]},
    'italia': {'tutte': [x10(ita[283][a]) for a in ANNI], 'aids': [x10(ita[1074][a]) for a in ANNI]},
    'n': n,
    'controlli': {'scarto_tasso_popolazione_morti_pct': round(100 * scarto2, 1), 'scarto_hfa_cmorte_pct': scarto3},
}
os.makedirs(OUT, exist_ok=True)
with open(os.path.join(OUT, 'aids_giovani.json'), 'w', encoding='utf-8', newline='') as f:
    json.dump(out, f, ensure_ascii=False, separators=(',', ':'))
with open(os.path.join(OUT, 'aids_giovani_lombardia.csv'), 'w', encoding='utf-8', newline='') as f:
    w = csv.writer(f, delimiter=';', lineterminator='\n')
    w.writerow(['anno', 'lombardia_tutte_le_cause', 'lombardia_aids', 'italia_tutte_le_cause', 'italia_aids'])
    for i, a in enumerate(ANNI):
        w.writerow([a, out['lombardia']['tutte'][i], out['lombardia']['aids'][i],
                    out['italia']['tutte'][i], out['italia']['aids'][i]])
print(json.dumps(n, ensure_ascii=False, indent=1))
print('controlli', out['controlli'])
