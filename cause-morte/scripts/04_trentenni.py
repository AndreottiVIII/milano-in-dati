"""Capitolo «Quando a Milano morivano i trentenni» della pagina «Di cosa si muore a Milano».
Uso: python -I -X utf8 cause-morte/scripts/04_trentenni.py   (dalla radice del repo)
Scrive docs/cause-morte/data/trentenni.json e docs/cause-morte/data/morti_30_34_anni.csv.

Fonte: ISTAT, Tavole di mortalità, scaricate il 2 dicembre 2026 (CC BY 4.0), lette in locale da istat_scarico_2026-12/raw/:
  - 26_295_DF_DCIS_MORTALITA1_1 (tavole per classi di cinque anni): file __4terr_015146 (Italia, Lombardia, provincia di
    Milano) e __12terr_058091 (Torino, Genova, Bologna, Firenze, Roma, Napoli);
  - 26_295_DF_DCIS_MORTALITA1_2 (tavole per singola età), file __4terr_015146: serve solo da controllo.
Misura: PROBDEATH della classe 30-34 = su 1.000 persone vive al 30° compleanno, quante muoiono prima del 35°
  (probabilità di morte della tavola, «5q30»). Non dipende da quanti trentenni ci sono: confronta anni e luoghi.
Territori: provincia di Milano (ITC45) dal 1992; Lombardia (ITC4) e Italia dal 1974. Fino al 2008-2009 la «provincia di
  Milano» delle tavole ISTAT comprende anche Monza e Brianza: per questo la Lombardia (confini sempre uguali) è la serie
  di controllo, e si guarda se la serie di Milano fa un salto quando Monza esce.
Controlli (si ferma se non tornano):
  1. sopravviventi a 0 anni = 100.000 in tutte le tavole (unità della tavola);
  2. la probabilità 30-34 ricostruita dalla tavola per singola età (morti della tavola tra 30 e 34 anni / sopravviventi
     a 30) coincide con quella della tavola per classi (scarto massimo 0,02 per mille);
  3. probabilità tra 0 e 1.000, nessun anno mancante.
Le cause di morte NON sono in queste tavole: le cause per provincia partono dal 2003 (vedi 03_costruisci.py).
"""
import csv, json, os, sys

R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
RAW = os.path.join(R, 'istat_scarico_2026-12', 'raw')
OUT = os.path.join(R, 'docs', 'cause-morte', 'data')
F1 = ['26_295_DF_DCIS_MORTALITA1_1__4terr_015146.csv', '26_295_DF_DCIS_MORTALITA1_1__12terr_058091.csv']
F2 = '26_295_DF_DCIS_MORTALITA1_2__4terr_015146.csv'
PROV = {'ITC45': 'Milano', 'ITC11': 'Torino', 'ITC33': 'Genova', 'ITD55': 'Bologna', 'ITE14': 'Firenze',
        'ITE43': 'Roma', 'ITF33': 'Napoli', 'ITC4': 'Lombardia', 'IT': 'Italia'}
CLASSI = ['Y25-29', 'Y30-34', 'Y35-39']


def righe(fn):
    with open(os.path.join(RAW, fn), encoding='utf-8', newline='') as f:
        for r in csv.DictReader(f):
            yield r


# ---------- tavole per classi: probabilità di morte ----------
q = {}   # (area, sesso, classe, anno) -> per mille
for fn in F1:
    for r in righe(fn):
        if r['DATA_TYPE'] == 'PROBDEATH' and r['AGE'] in CLASSI and r['SEX'] in ('1', '2') and r['REF_AREA'] in PROV:
            k = (r['REF_AREA'], r['SEX'], r['AGE'], int(r['TIME_PERIOD']))
            v = float(r['OBS_VALUE'])
            if k in q and abs(q[k] - v) > 1e-9:
                sys.exit('valori diversi per %s nei due file' % (k,))
            q[k] = v

def serie(area, sesso='1', classe='Y30-34'):
    return {a: q[(area, sesso, classe, a)] for a in range(1974, 2026) if (area, sesso, classe, a) in q}

# controllo 3
for (area, s, c, a), v in q.items():
    assert 0 < v < 1000, (area, s, c, a, v)
for area in PROV:
    an = sorted(serie(area))
    assert an == list(range(an[0], 2026)), (area, an[:3])
    assert an[0] == (1992 if area not in ('ITC4', 'IT') else 1974), (area, an[0])

# ---------- controllo 1 e 2: tavola per singola età ----------
sv, dt = {}, {}
for r in righe(F2):
    if r['SEX'] not in ('1', '2') or r['REF_AREA'] not in ('ITC45', 'ITC4', 'IT'):
        continue
    age = r['AGE'].replace('Y', '').replace('_GE', '')
    if not age.isdigit():
        continue
    k = (r['REF_AREA'], r['SEX'], int(r['TIME_PERIOD']), int(age))
    if r['DATA_TYPE'] == 'SURVIVORS':
        sv[k] = float(r['OBS_VALUE'])
    elif r['DATA_TYPE'] == 'DEATHS':
        dt[k] = float(r['OBS_VALUE'])
z = [v for (a, s, an, e), v in sv.items() if e == 0]
assert z and all(abs(v - 100000) < 0.5 for v in z), 'sopravviventi a 0 anni diversi da 100.000'
scarti = []
for (a, s, an, e), v in sv.items():
    if e == 30 and (a, s, 'Y30-34', an) in q:
        ric = sum(dt[(a, s, an, x)] for x in range(30, 35)) / v * 1000
        scarti.append(abs(ric - q[(a, s, 'Y30-34', an)]))
assert len(scarti) > 200 and max(scarti) < 0.02, ('controllo singole età', len(scarti), max(scarti))
print('controllo singole età: %d valori, scarto massimo %.4f per mille' % (len(scarti), max(scarti)))

# ---------- numeri ----------
def media(d, a0, a1):
    v = [d[a] for a in range(a0, a1 + 1)]
    return sum(v) / len(v)

mi, lo, it = serie('ITC45'), serie('ITC4'), serie('IT')
miF, loF, itF = serie('ITC45', '2'), serie('ITC4', '2'), serie('IT', '2')

def sempre_sotto(a, b):
    """Primo anno da cui la serie a resta sempre sotto la b fino al 2025."""
    for y in sorted(a):
        if all(a[x] < b[x] for x in range(y, 2026)):
            return y

def cum(area, anno):
    """Probabilità di morire tra 25 e 39 anni, uomini, per mille."""
    p = 1.0
    for c in CLASSI:
        p *= 1 - q[(area, '1', c, anno)] / 1000
    return (1 - p) * 1000

picco_lo = max(lo, key=lambda a: lo[a])
picco_mi = max(mi, key=lambda a: mi[a])
# salto quando Monza esce dalla provincia: rapporto Milano/Lombardia prima e dopo il 2009
rap = {a: mi[a] / lo[a] for a in mi}
salto = {'rapporto_2005_2008': round(media(rap, 2005, 2008), 3), 'rapporto_2010_2013': round(media(rap, 2010, 2013), 3),
         # quanto si muove il rapporto da un anno all'altro, in media, nel 2000-2025 (per capire se 0,98 -> 0,91 è un salto)
         'sbalzo_annuo_medio': round(sum(abs(rap[a] - rap[a - 1]) for a in range(2001, 2026)) / 25, 3)}
# levigatezza: variazione media da un anno all'altro, in %
def var_media(d, a0, a1):
    v = [abs(d[a] / d[a - 1] - 1) * 100 for a in range(a0 + 1, a1 + 1)]
    return round(sum(v) / len(v), 1)

N = {
    'mi_1992': mi[1992], 'it_1992': it[1992], 'lo_1992': lo[1992],
    'mi_2025': mi[2025], 'it_2025': it[2025], 'lo_2025': lo[2025],
    'mi_picco_anno': picco_mi, 'mi_picco': mi[picco_mi],
    'lo_1974': lo[1974], 'lo_1987': lo[1987], 'lo_picco_anno': picco_lo, 'lo_picco': lo[picco_lo],
    'lo_1996': lo[1996], 'lo_1999': lo[1999], 'lo_2000': lo[2000],
    'mi_1996': mi[1996], 'mi_1999': mi[1999], 'it_1996': it[1996], 'it_1999': it[1999],
    'mi_m9296': round(media(mi, 1992, 1996), 2), 'it_m9296': round(media(it, 1992, 1996), 2), 'lo_m9296': round(media(lo, 1992, 1996), 2),
    'mi_m2125': round(media(mi, 2021, 2025), 2), 'it_m2125': round(media(it, 2021, 2025), 2), 'lo_m2125': round(media(lo, 2021, 2025), 2),
    'mi_sotto_it_dal': sempre_sotto(mi, it),
    'miF_m9296': round(media(miF, 1992, 1996), 2), 'itF_m9296': round(media(itF, 1992, 1996), 2),
    'miF_m2125': round(media(miF, 2021, 2025), 2), 'itF_m2125': round(media(itF, 2021, 2025), 2),
    'miF_1992': miF[1992], 'miF_2025': miF[2025],
    'cum_mi_1992': round(cum('ITC45', 1992), 1), 'cum_mi_2025': round(cum('ITC45', 2025), 1),
    'cum_it_1992': round(cum('IT', 1992), 1), 'cum_it_2025': round(cum('IT', 2025), 1),
    'monza': salto,
    'var_annua_mi_1992_1996': var_media(mi, 1992, 1996), 'var_annua_lo_1992_1996': var_media(lo, 1992, 1996),
}
# media 1992-96 delle altre province rispetto all'Italia
N['prov_m9296_su_it'] = {PROV[a]: round(media(serie(a), 1992, 1996) / N['it_m9296'], 2) for a in PROV if a not in ('IT', 'ITC4')}

for k, v in N.items():
    print(k, v)

# ---------- fonte esterna, solo per l'ipotesi (NON viene dalle tavole ISTAT) ----------
# ISS, Centro operativo AIDS: B. Suligoi, S. Boros, L. Camoni, D. Lepore, A. Santoro, «Aggiornamento dei casi di AIDS e delle
# nuove diagnosi di infezione da HIV in Italia al 31 dicembre 2007», Notiziario dell'Istituto Superiore di Sanità
# 2008;21(5 Suppl. 1):3-23, https://www.epicentro.iss.it/aids/pdf/coa-2008.pdf (consultato il 4 dicembre 2026).
# Tabella 1: morti per AIDS in Italia per anno di decesso (notifica non obbligatoria: probabilmente sottostimati).
# Tabella 3: casi per regione di residenza; Tabella 7: casi adulti per modalità di trasmissione.
# Nel riassunto: incidenza in crescita fino al 1995, poi in calo dal 1996 al 2001 insieme all'arrivo delle terapie
# antiretrovirali combinate (HAART).
ISS = {
    'morti_aids_italia': {'1990': 1947, '1991': 2620, '1992': 3279, '1993': 3670, '1994': 4335, '1995': 4581,
                          '1996': 4201, '1997': 2147, '1998': 1069, '1999': 774, '2000': 683},
    'casi_prima_1996_italia': 33176, 'casi_prima_1996_lombardia': 10350,
    'quota_droghe_iniettive_prima_1996': 64.9,
}
m = ISS['morti_aids_italia']
assert max(m, key=m.get) == '1995'
ISS['calo_1995_1999'] = round((1 - m['1999'] / m['1995']) * 100)
ISS['quota_lombardia_prima_1996'] = round(ISS['casi_prima_1996_lombardia'] / ISS['casi_prima_1996_italia'] * 100, 1)
print('ISS', ISS)

# ---------- file ----------
anni = list(range(1974, 2026))
out = {
    'fonte': 'ISTAT, Tavole di mortalità (26_295_DF_DCIS_MORTALITA1_1 e _2), CC BY 4.0, scaricate il 2 dicembre 2026',
    'nota': 'Uomini: su 1.000 vivi al 30° compleanno, quanti muoiono prima del 35° (probabilità di morte della tavola). '
            'Provincia di Milano dal 1992, fino al 2008-2009 con Monza e Brianza; Lombardia e Italia dal 1974.',
    'anni': anni,
    'serie': {PROV[a]: [round(serie(a).get(y), 2) if y in serie(a) else None for y in anni] for a in PROV},
    'donne': {PROV[a]: [round(serie(a, '2').get(y), 2) if y in serie(a, '2') else None for y in anni] for a in ('ITC45', 'ITC4', 'IT')},
    'n': N,
    'iss': ISS,
}
os.makedirs(OUT, exist_ok=True)
with open(os.path.join(OUT, 'trentenni.json'), 'w', encoding='utf-8', newline='') as f:
    json.dump(out, f, ensure_ascii=False, separators=(',', ':'))
with open(os.path.join(OUT, 'morti_30_34_anni.csv'), 'w', encoding='utf-8', newline='') as f:
    w = csv.writer(f, delimiter=';', lineterminator='\r\n')
    nomi = [PROV[a] for a in PROV]
    w.writerow(['anno'] + ['uomini_' + n.lower().replace(' ', '_') for n in nomi] + ['donne_milano', 'donne_lombardia', 'donne_italia'])
    for i, y in enumerate(anni):
        riga = [y] + [out['serie'][n][i] for n in nomi] + [out['donne'][n][i] for n in ('Milano', 'Lombardia', 'Italia')]
        w.writerow(['' if v is None else v for v in riga])
print('scritti trentenni.json e morti_30_34_anni.csv')
