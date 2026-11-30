"""La peste del 1630 a Milano, giorno per giorno: pulisce i dati dei Registri dei morti e scrive i file della pagina.

Uso:  python -I -X utf8 peste/scripts/prepara_peste.py
Legge:  peste/raw/TableS1.csv   (morti per giorno, causa, parrocchia)
        peste/raw/TableS2.csv   (coordinate delle parrocchie; le colonne Latitude e Longitude sono scambiate)
        docs/alberi/data/nil.geojson (quartieri di oggi, per sapere in che quartiere cade ogni parrocchia)
        docs/morti/data/annuale.csv  (morti a Milano oggi, per il confronto)
Scrive: peste/pulito/*.csv e docs/peste/data/*  (nessun file sopra 2 MB)
Controlli: se un conto non torna col dato noto (8.152 morti, 5.261 di peste) il programma si ferma.
Si può rilanciare quante volte si vuole: riscrive sempre tutto.
"""
import csv, json, os, datetime, collections, statistics

R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
RAW = os.path.join(R, 'peste', 'raw')
PUL = os.path.join(R, 'peste', 'pulito')
OUT = os.path.join(R, 'docs', 'peste', 'data')
os.makedirs(PUL, exist_ok=True)
os.makedirs(OUT, exist_ok=True)

D0 = datetime.date(1630, 1, 1)
NGIORNI = 365
PROCESSIONE = datetime.date(1630, 6, 11)
BUCO_DA, BUCO_A = datetime.date(1630, 8, 4), datetime.date(1630, 8, 31)  # il registro manca dal 4 al 30 agosto (articolo); il 31 agosto non ha righe


def giorno(d):
    return (d - D0).days


# ---------------------------------------------------------------- lettura
righe = []
with open(os.path.join(RAW, 'TableS1.csv'), encoding='utf-8', newline='') as f:
    for r in csv.DictReader(f):
        d = datetime.date.fromisoformat(r['Date'])
        n = int(r['count'])
        assert r['Death_cause'] in ('Plague', 'Not_plague'), r
        assert n > 0 and d.year == 1630
        righe.append((d, r['Death_cause'] == 'Plague', r['Parish'].strip(), n))

tot_peste = sum(n for d, p, par, n in righe if p)
tot_altre = sum(n for d, p, par, n in righe if not p)
assert tot_peste == 5261 and tot_peste + tot_altre == 8152, (tot_peste, tot_altre)
chiavi = collections.Counter((d, p, par) for d, p, par, n in righe)
assert max(chiavi.values()) == 1, 'righe doppie'

# coordinate: nel file "Latitude" c'è la longitudine (9,18) e "Longitude" la latitudine (45,46): le scambio
coord = {}
with open(os.path.join(RAW, 'TableS2.csv'), encoding='utf-8', newline='') as f:
    for r in csv.DictReader(f):
        a, b = r['Latitude'], r['Longitude']
        if a == 'NA' or b == 'NA':
            continue
        lon, lat = float(a), float(b)
        assert 9.0 < lon < 9.4 and 45.3 < lat < 45.6, r
        coord[r['Parish'].strip()] = (lat, lon)

# ---------------------------------------------------------------- giorni
peste_g = collections.Counter()
altre_g = collections.Counter()
par_g = collections.defaultdict(lambda: collections.defaultdict(int))  # giorno -> parrocchia -> morti di peste
for d, p, par, n in righe:
    i = giorno(d)
    if p:
        peste_g[i] += n
        par_g[i][par] += n
    else:
        altre_g[i] += n

giorni = []
for i in range(NGIORNI):
    d = D0 + datetime.timedelta(i)
    buco = BUCO_DA <= d <= BUCO_A
    presenti = [(par, n) for par, n in par_g[i].items() if par != 'NA']
    presenti.sort(key=lambda x: (-x[1], x[0]))
    giorni.append(dict(
        data=d.isoformat(), peste=peste_g[i], altre=altre_g[i], totale=peste_g[i] + altre_g[i],
        registro=0 if buco else 1,
        parrocchie_peste=len([1 for par in par_g[i] if par != 'NA']),
        prima_parrocchia=presenti[0][0] if presenti else '',
        prima_morti=presenti[0][1] if presenti else 0))
with open(os.path.join(PUL, 'giorni.csv'), 'w', encoding='utf-8', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(giorni[0].keys()), delimiter=';')
    w.writeheader()
    w.writerows(giorni)
with open(os.path.join(OUT, 'giorni.csv'), 'w', encoding='utf-8', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(giorni[0].keys()), delimiter=';')
    w.writeheader()
    w.writerows(giorni)

senza_righe_fuori_buco = [g['data'] for g in giorni if g['registro'] == 1 and g['totale'] == 0]
nel_buco_con_dati = [g['data'] for g in giorni if g['registro'] == 0 and g['totale'] > 0]
assert not nel_buco_con_dati

# ---------------------------------------------------------------- settimane e parrocchie
NSET = (NGIORNI + 6) // 7  # 53 settimane da 7 giorni a partire dal 1 gennaio
par_set = collections.defaultdict(lambda: [0] * NSET)
par_altre = collections.Counter()
par_prima = {}
for d, p, par, n in sorted(righe):
    if par == 'NA':
        continue
    i = giorno(d)
    if p:
        par_set[par][i // 7] += n
        par_prima.setdefault(par, d)
    else:
        par_altre[par] += n
peste_NA = sum(n for d, p, par, n in righe if p and par == 'NA')
altre_NA = sum(n for d, p, par, n in righe if (not p) and par == 'NA')

# quartiere di oggi in cui cade ogni parrocchia (punto nel poligono)
nil = json.load(open(os.path.join(R, 'docs', 'alberi', 'data', 'nil.geojson'), encoding='utf-8'))


def in_anello(x, y, anello):
    dentro = False
    j = len(anello) - 1
    for i in range(len(anello)):
        xi, yi = anello[i]
        xj, yj = anello[j]
        if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / (yj - yi) + xi:
            dentro = not dentro
        j = i
    return dentro


def in_geom(x, y, g):
    poli = [g['coordinates']] if g['type'] == 'Polygon' else g['coordinates']
    for p in poli:
        if in_anello(x, y, p[0]) and not any(in_anello(x, y, h) for h in p[1:]):
            return True
    return False


def quartiere(lat, lon):
    for f in nil['features']:
        if in_geom(lon, lat, f['geometry']):
            return f['properties']['n']
    return ''


parr = []
for nome in sorted(par_set, key=lambda k: (-sum(par_set[k]), k)):
    s = par_set[nome]
    c = coord.get(nome)
    parr.append(dict(
        nome=nome, peste=sum(s), altre=par_altre.get(nome, 0),
        prima=par_prima[nome].isoformat(),
        picco_settimana=s.index(max(s)),
        lat=round(c[0], 6) if c else None, lon=round(c[1], 6) if c else None,
        quartiere=quartiere(*c) if c else '',
        sett=s))
# parrocchie con soli morti di altre cause (non hanno mai avuto peste)
solo_altre = sorted(set(par_altre) - set(par_set))

# riquadro della mappa (lon min, lon max, lat min, lat max): è lo stesso della pagina e contiene tutto Area C; le parrocchie fuori dal riquadro non si vedono sulla mappa
BOX = (9.1625, 9.2095, 45.4500, 45.4830)
CENTRO = (45.4642, 9.1900)  # Duomo
def dist_km(a, b):
    import math
    kx = 111.32 * math.cos(math.radians(45.46))
    return math.hypot((a[0] - b[0]) * 110.57, (a[1] - b[1]) * kx)
for p in parr:
    p['km_duomo'] = round(dist_km((p['lat'], p['lon']), CENTRO), 2) if p['lat'] else None
    p['in_mappa'] = bool(p['lat']) and BOX[0] <= p['lon'] <= BOX[1] and BOX[2] <= p['lat'] <= BOX[3]
mappate = [p for p in parr if p['in_mappa']]
fuori = [p for p in parr if p['lat'] and not p['in_mappa']]
senza_coord = [p for p in parr if not p['lat']]

with open(os.path.join(PUL, 'parrocchie.csv'), 'w', encoding='utf-8', newline='') as f:
    w = csv.writer(f, delimiter=';')
    w.writerow(['parrocchia', 'morti_peste', 'morti_altre_cause', 'primo_morto_peste', 'settimana_picco', 'latitudine', 'longitudine', 'quartiere_di_oggi', 'nella_mappa'])
    for p in parr:
        w.writerow([p['nome'], p['peste'], p['altre'], p['prima'], p['picco_settimana'] + 1, p['lat'] if p['lat'] else '', p['lon'] if p['lon'] else '', p['quartiere'], int(p['in_mappa'])])
with open(os.path.join(OUT, 'parrocchie.csv'), 'w', encoding='utf-8', newline='') as f:
    w = csv.writer(f, delimiter=';')
    w.writerow(['parrocchia', 'morti_peste', 'morti_altre_cause', 'primo_morto_peste', 'settimana_picco', 'latitudine', 'longitudine', 'quartiere_di_oggi'])
    for p in parr:
        w.writerow([p['nome'], p['peste'], p['altre'], p['prima'], p['picco_settimana'] + 1, p['lat'] if p['lat'] else '', p['lon'] if p['lon'] else '', p['quartiere']])
with open(os.path.join(OUT, 'parrocchie_settimane.csv'), 'w', encoding='utf-8', newline='') as f:
    w = csv.writer(f, delimiter=';')
    w.writerow(['parrocchia', 'settimana', 'dal_giorno', 'morti_peste'])
    for p in parr:
        for k, n in enumerate(p['sett']):
            if n:
                w.writerow([p['nome'], k + 1, (D0 + datetime.timedelta(7 * k)).isoformat(), n])

# ---------------------------------------------------------------- numeri
tot_giorni = [g['totale'] for g in giorni]
imax = max(range(NGIORNI), key=lambda i: tot_giorni[i])
mese = collections.defaultdict(lambda: [0, 0, 0])  # peste, altre, giorni con registro
for g in giorni:
    m = int(g['data'][5:7])
    mese[m][0] += g['peste']
    mese[m][1] += g['altre']
    mese[m][2] += g['registro']
giu_lug = mese[6][0] + mese[7][0]
prima_proc = sum(g['peste'] for g in giorni if datetime.date.fromisoformat(g['data']) < PROCESSIONE)
par_prima_proc = len([p for p in parr if datetime.date.fromisoformat(p['prima']) < PROCESSIONE])
# prima settimana con morti di peste per parrocchia: ordinata
primo_giorno_peste = min(datetime.date.fromisoformat(g['data']) for g in giorni if g['peste'] > 0 and g['data'] >= '1630-03-24')

# confronto con oggi: morti al giorno a Milano (ISTAT), anni interi senza Covid
ann = []
with open(os.path.join(R, 'docs', 'morti', 'data', 'annuale.csv'), encoding='utf-8', newline='') as f:
    for r in csv.DictReader(f):
        if r['scope'] == 'Milano' and int(r['giorni']) >= 365 and int(r['anno']) not in (2020, 2021):
            ann.append((int(r['anno']), float(r['morti']) / int(r['giorni'])))
oggi_giorno = statistics.mean(v for a, v in ann)

# periodo di inverno "normale" 1630: gennaio-febbraio
gf = [g for g in giorni if g['data'] < '1630-03-01']
media_gf = sum(g['totale'] for g in gf) / len(gf)

riep = dict(
    fonte=dict(
        nome='Registri dei morti (Mortuorum Libri) di Milano, 1630, Archivio di Stato di Milano; dati digitalizzati da Galli e altri',
        articolo='Galli M., Nodari R., Perini M., Luconi E., Fois L., Vaglienti F., Bandi C., Biganzoli E., Comandatore F. (2023), A spatiotemporal reconstruction of the 1630 plague epidemic in Milan, iScience 26, 106704',
        doi='https://doi.org/10.1016/j.isci.2023.106704',
        dati='https://github.com/RiccardoND/Milan-plague-epidemic-paper-1630',
        licenza_dati='Apache-2.0', licenza_articolo='CC BY 4.0'),
    totali=dict(morti=tot_peste + tot_altre, peste=tot_peste, altre=tot_altre,
                quota_peste=round(100 * tot_peste / (tot_peste + tot_altre), 1),
                peste_senza_parrocchia=peste_NA, altre_senza_parrocchia=altre_NA,
                righe=len(righe), parrocchie_totali=len(set(r[2] for r in righe) - {'NA'}),
                parrocchie_con_peste=len(parr), parrocchie_solo_altre=len(solo_altre)),
    picco=dict(data=giorni[imax]['data'], totale=giorni[imax]['totale'], peste=giorni[imax]['peste'], altre=giorni[imax]['altre'],
               parrocchie=giorni[imax]['parrocchie_peste']),
    primo_morto_peste_marzo=primo_giorno_peste.isoformat(),
    giugno_luglio=dict(peste=giu_lug, quota=round(100 * giu_lug / tot_peste, 1)),
    prima_processione=dict(peste=prima_proc, quota=round(100 * prima_proc / tot_peste, 1),
                           parrocchie=par_prima_proc, parrocchie_su=len(parr), quota_parrocchie=round(100 * par_prima_proc / len(parr), 1)),
    parrocchia_piu_colpita=dict(nome=parr[0]['nome'], peste=parr[0]['peste']),
    oggi=dict(morti_al_giorno=round(oggi_giorno, 1), anni=[a for a, v in ann], fonte='docs/morti/data/annuale.csv (ISTAT, CC BY 4.0), anni interi senza 2020 e 2021'),
    gennaio_febbraio_1630=dict(morti_al_giorno=round(media_gf, 1)),
    registro=dict(buco_da=BUCO_DA.isoformat(), buco_a='1630-08-30', giorni_senza_registro=(BUCO_A - BUCO_DA).days + 1,
                  altri_giorni_senza_righe=senza_righe_fuori_buco),
    mappa=dict(riquadro=BOX, parrocchie_in_mappa=len(mappate), fuori_quadro=[(p['nome'], p['km_duomo'], p['peste']) for p in fuori],
               senza_coordinate=[(p['nome'], p['peste']) for p in senza_coord],
               peste_in_mappa=sum(p['peste'] for p in mappate),
               quota_peste_in_mappa=round(100 * sum(p['peste'] for p in mappate) / tot_peste, 1),
               peste_con_coordinate=sum(p['peste'] for p in parr if p['lat'])),
    mese={str(m): dict(peste=v[0], altre=v[1], giorni_con_registro=v[2]) for m, v in sorted(mese.items())},
    settimane=dict(n=NSET, peste=[sum(p['sett'][k] for p in parr) + 0 for k in range(NSET)]),
)
# le settimane contano anche i morti senza parrocchia
sett_tot_peste = [0] * NSET
sett_tot_altre = [0] * NSET
for g in giorni:
    k = giorno(datetime.date.fromisoformat(g['data'])) // 7
    sett_tot_peste[k] += g['peste']
    sett_tot_altre[k] += g['altre']
riep['settimane'] = dict(n=NSET, peste=sett_tot_peste, altre=sett_tot_altre,
                         registro_mancante=[k for k in range(NSET) if any(g['registro'] == 0 for g in giorni[7 * k:7 * k + 7])])

# json della mappa e delle parrocchie (per la pagina)
pag = dict(parrocchie=[dict(n=p['nome'], p=p['peste'], a=p['altre'], f=p['prima'], pk=p['picco_settimana'],
                            la=p['lat'], lo=p['lon'], q=p['quartiere'], m=int(p['in_mappa']), s=p['sett']) for p in parr],
           centro=dict(lat=CENTRO[0], lon=CENTRO[1]))
with open(os.path.join(OUT, 'riepilogo.json'), 'w', encoding='utf-8') as f:
    json.dump(riep, f, ensure_ascii=False, indent=1)
with open(os.path.join(OUT, 'parrocchie.json'), 'w', encoding='utf-8') as f:
    json.dump(pag, f, ensure_ascii=False, separators=(',', ':'))

for nome in os.listdir(OUT):
    kb = os.path.getsize(os.path.join(OUT, nome)) / 1024
    assert kb < 2000, nome
    print('%-28s %7.1f KB' % (nome, kb))
print(json.dumps({k: riep[k] for k in ('totali', 'picco', 'giugno_luglio', 'prima_processione', 'parrocchia_piu_colpita', 'oggi', 'gennaio_febbraio_1630', 'registro', 'mappa')}, ensure_ascii=False, indent=1))
