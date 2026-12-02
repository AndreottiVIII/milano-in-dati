"""Costruisce i dati della pagina "Dove va il 5 per mille" (enti con sede a Milano).

FONTE: Agenzia delle Entrate, elenco complessivo degli enti ammessi al 5 per mille, CSV per anno finanziario
(vedi cpm_leggi.py e anni.json per pagine e date di edizione). Abitanti delle 18 grandi citta' (solo per il
capitolo sul Comune): docs/terzo-settore/data/citta.csv del sito (ISTAT, residenti al 1/1/2025, CC BY 4.0),
gia' sul PC: nessuna richiesta a ISTAT.

USO:  python -I -X utf8 cinque-per-mille/scripts/build_pagina.py [cartella_di_uscita]
      senza argomenti scrive in bozze-grafici/cinque-per-mille-v2/data/ (alla pubblicazione: docs/cinque-per-mille/data/).

METODO (scelte scritte anche nella pagina, sezione "Limiti dei dati" e "Come e' fatto"):
- "Milano" = sede legale nel comune di Milano (Comune = MILANO e provincia = MI). Non dice dove firmano i milanesi.
- Righe "R": nel 2025 alcune caselle di categoria hanno R al posto di X, senza spiegazione nei file.
  Sono trattate A PARTE: restano nei totali (il file indica per loro un "importo totale erogabile"; tra loro
  c'e' anche Medici senza frontiere, 9,4 milioni), ma si contano separatamente (serie -> solo_r), sono segnate
  nella ricerca (flag R) e nel grafico degli euro per firma, e non entrano nelle classifiche "chi sale e chi scende".
- Beneficiari = enti con importo maggiore di zero. Importo = "Importo totale" (2025: "totale erogabile").
- Giganti = enti con almeno SOGLIA firme (scelte) in quell'anno; realta' cittadine = gli altri beneficiari.
  E' un criterio di dimensione: il file non dice dove abitano i firmatari.
- Euro per firma = "Importo delle scelte espresse" / "Numero scelte" (senza la quota delle firme generiche,
  che si divide in proporzione e gonfierebbe gli enti di ricerca). Solo enti con almeno MIN_FIRME firme.
- Enti gemelli (gemelli.csv): enti con codici fiscali diversi che vanno letti insieme nel confronto tra anni.
- Tutti gli anni presenti in raw/ e in anni.json entrano nella serie; i confronti usano il primo e l'ultimo.
- Si pubblicano solo somme e classifiche (licenza dei CSV non verificata): nessun CSV intero.
"""
import csv, json, os, re, statistics, sys
from collections import Counter, defaultdict

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, QUI)
from cpm_leggi import leggi, anni_config, anni_disponibili, e_milano  # noqa: E402

R = os.path.dirname(os.path.dirname(QUI))                       # milano-in-dati
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(R, 'bozze-grafici', 'cinque-per-mille-v2', 'data')
SOGLIA = 10000            # firme per essere "gigante"
MIN_FIRME = 100           # per gli euro a firma
CF_AIRC = '80051890152'
CF_COMUNE = '01199250158'

CFG = anni_config()
ANNI = anni_disponibili()
A0, A1 = ANNI[0], ANNI[-1]
print('anni:', ANNI)

with open(os.path.join(QUI, 'nomi_brevi.csv'), encoding='utf-8', newline='') as f:
    BREVI = {r['cf']: r['nome_breve'] for r in csv.DictReader(f, delimiter=';')}
with open(os.path.join(QUI, 'gemelli.csv'), encoding='utf-8', newline='') as f:
    GEM = list(csv.DictReader(f, delimiter=';'))
GRUPPO = {g['cf']: g['gruppo'] for g in GEM}

SUFF = re.compile(r"\s*[-,]?\s*\b(ONLUS|O\.N\.L\.U\.S\.|ETS|E\.T\.S\.?|ODV|O\.D\.V\.?|APS|A\.P\.S\.?|ENTE DEL TERZO SETTORE|"
                  r"ENTE FILANTROPICO|ORGANIZZAZIONE DI VOLONTARIATO)\b\.?", re.I)


def breve(cf, nome, mancanti=None):
    if cf in BREVI:
        return BREVI[cf]
    if mancanti is not None:
        mancanti.add((cf, nome))
    s = re.split(r'\s+-\s+|\s+IN BREVE\b|\s+IN FORMA ABBREVIATA\b', nome)[0]
    s = SUFF.sub('', s).strip(' -,')
    return s[:1] + s[1:].lower() if s else nome


def e0(x):
    return int(round(x))


# ------------------------------------------------------------------ lettura
DATI = {}
for a in ANNI:
    tutte = leggi(a)
    solo_r = [r for r in tutte if not r['cat_x'] and r['cat_r']]
    nulle = [r for r in tutte if not r['cat_x'] and not r['cat_r']]
    assert not nulle, (a, len(nulle))
    DATI[a] = dict(ok=tutte, solo_r=solo_r, mi={r['cf']: r for r in tutte if e_milano(r)},
                   mi_r={r['cf']: r for r in solo_r if e_milano(r)})
    print(a, 'righe', len(tutte), 'solo R', len(solo_r))

mancanti = set()

# ------------------------------------------------------------------ serie per anno
serie = []
for a in ANNI:
    d = DATI[a]
    ok, mi = d['ok'], list(d['mi'].values())
    pos = [r for r in mi if r['tot'] > 0]
    gig = [r for r in pos if r['scelte'] >= SOGLIA]
    cit = [r for r in pos if r['scelte'] < SOGLIA]
    nt, mt = sum(r['tot'] for r in ok), sum(r['tot'] for r in mi)
    ns, ms = sum(r['scelte'] for r in ok), sum(r['scelte'] for r in mi)
    airc = d['mi'].get(CF_AIRC)
    com = d['mi'].get(CF_COMUNE)
    serie.append(dict(
        anno=int(a), edizione=CFG[a]['edizione'],
        italia=dict(enti=len(ok), beneficiari=sum(1 for r in ok if r['tot'] > 0), euro=e0(nt), firme=ns,
                    euro_firma=round(sum(r['esp'] for r in ok) / ns, 2)),
        milano=dict(enti=len(mi), beneficiari=len(pos), senza_soldi=len(mi) - len(pos), euro=e0(mt), firme=ms,
                    quota_euro=round(100 * mt / nt, 2), quota_firme=round(100 * ms / ns, 2),
                    quota_generiche=round(100 * sum(r['gen'] for r in mi) / sum(r['gen'] for r in ok), 2),
                    euro_generiche=e0(sum(r['gen'] for r in mi)),
                    euro_firma=round(sum(r['esp'] for r in mi) / ms, 2)),
        giganti=dict(n=len(gig), euro=e0(sum(r['tot'] for r in gig))),
        cittadine=dict(n=len(cit), euro=e0(sum(r['tot'] for r in cit)),
                       mediana=e0(statistics.median([r['tot'] for r in cit])) if cit else None),
        airc=dict(euro=e0(airc['tot']), firme=airc['scelte'], quota=round(100 * airc['tot'] / mt, 2),
                  generiche=e0(airc['gen']), categorie=len(airc['cat_x']) + len(airc['cat_r'])) if airc else None,
        comune=dict(euro=e0(com['tot']), firme=com['scelte']) if com else None,
        solo_r=dict(caselle=sum(len(r['cat_r']) for r in ok), righe_con_r=sum(1 for r in ok if r['cat_r']),
                    italia_n=len(d['solo_r']), italia_euro=e0(sum(r['tot'] for r in d['solo_r'])),
                    milano_senza_r=e0(mt - sum(r['tot'] for r in d['mi_r'].values())),
                    quota_senza_r=round(100 * (mt - sum(r['tot'] for r in d['mi_r'].values()))
                                        / (nt - sum(r['tot'] for r in d['solo_r'])), 2),
                    msf=next((dict(nome=r['nome'], euro=e0(r['tot'])) for r in d['solo_r'] if r['cf'] == '97096120585'), None),
                    milano_n=len(d['mi_r']), milano_euro=e0(sum(r['tot'] for r in d['mi_r'].values())),
                    milano_con_soldi=sum(1 for r in d['mi_r'].values() if r['tot'] > 0)),
    ))
S0, S1 = serie[0], serie[-1]

# ------------------------------------------------------------------ 1. comuni di sede
def comuni_sede(a, n=10):
    c, cn, cr = Counter(), Counter(), Counter()
    for r in DATI[a]['ok']:
        k = r['com'] + '|' + r['pr']
        c[k] += r['tot']
        if not r['cat_x']:
            cr[k] += r['tot']
        cn[k] += 1 if r['tot'] > 0 else 0
    tot = sum(c.values())
    out = []
    for k, v in c.most_common(n):
        com, pr = k.split('|')
        out.append(dict(comune=com.title().replace("'", '’'), pr=pr, euro=e0(v), quota=round(100 * v / tot, 2),
                        beneficiari=cn[k], euro_r=e0(cr[k])))
    return out


sede = {a: comuni_sede(a) for a in ANNI}
for a in ANNI:
    mi = next(x for x in sede[a] if x['comune'] == 'Milano')
    airc = DATI[a]['mi'].get(CF_AIRC)
    mi['primo'] = dict(nome=breve(CF_AIRC, ''), euro=e0(airc['tot'])) if airc else None

quota_serie = []
for a in ANNI:
    mi = next(x for x in sede[a] if x['comune'] == 'Milano')
    ro = next((x for x in sede[a] if x['comune'] == 'Roma'), None)
    it = sum(r['tot'] for r in DATI[a]['ok'])
    quota_serie.append(dict(anno=int(a), italia=e0(it), milano=mi['euro'], milano_q=mi['quota'],
                            airc=mi['primo']['euro'] if mi['primo'] else None,
                            milano_senza_airc_q=round(100 * (mi['euro'] - (mi['primo']['euro'] if mi['primo'] else 0)) / it, 2),
                            roma=ro['euro'] if ro else None, roma_q=ro['quota'] if ro else None))

# ------------------------------------------------------------------ 2. giganti e realta' cittadine
def gruppi(a):
    pos = [r for r in DATI[a]['mi'].values() if r['tot'] > 0]
    tot, n = sum(r['tot'] for r in pos), len(pos)
    airc = [r for r in pos if r['cf'] == CF_AIRC]
    altri = [r for r in pos if r['scelte'] >= SOGLIA and r['cf'] != CF_AIRC]
    cit = [r for r in pos if r['scelte'] < SOGLIA]
    def g(k, L):
        e = sum(r['tot'] for r in L)
        return dict(k=k, n=len(L), euro=e0(e), q_euro=round(100 * e / tot, 2), q_enti=round(100 * len(L) / n, 2))
    lista = sorted([r for r in pos if r['scelte'] >= SOGLIA], key=lambda r: -r['tot'])
    return dict(fette=[g('airc', airc), g('giganti', altri), g('cittadine', cit)],
                giganti=[dict(nome=breve(r['cf'], r['nome'], mancanti), euro=e0(r['tot']), firme=r['scelte']) for r in lista])


grp = {a: gruppi(a) for a in ANNI}

# ------------------------------------------------------------------ 3. realta' cittadine
CLASSI = [0, 500, 1000, 2500, 5000, 10000, 25000, 50000, 100000]


def cittadine(a):
    cit = sorted([r for r in DATI[a]['mi'].values() if 0 < r['tot'] and r['scelte'] < SOGLIA], key=lambda r: -r['tot'])
    bins = []
    for i, da in enumerate(CLASSI):
        al = CLASSI[i + 1] if i + 1 < len(CLASSI) else None
        L = [r for r in cit if r['tot'] >= da and (al is None or r['tot'] < al)]
        bins.append(dict(da=da, al=al, n=len(L), euro=e0(sum(r['tot'] for r in L))))
    return dict(n=len(cit), euro=e0(sum(r['tot'] for r in cit)), mediana=e0(statistics.median([r['tot'] for r in cit])),
                classi=bins,
                primi=[dict(nome=breve(r['cf'], r['nome'], mancanti), euro=e0(r['tot']), firme=r['scelte'],
                            comune=r['cf'] == CF_COMUNE) for r in cit[:10]])


cit = {a: cittadine(a) for a in ANNI}

# ------------------------------------------------------------------ 4. euro per firma
def firma(a):
    L = [r for r in DATI[a]['mi'].values() if r['scelte'] >= MIN_FIRME]
    L.sort(key=lambda r: -r['esp'] / r['scelte'])
    pts = [[r['scelte'], round(r['esp'] / r['scelte'], 1), breve(r['cf'], r['nome'], mancanti if i < 8 and a == A1 else None)]
           + ([1] if r['cf'] in DATI[a]['mi_r'] else []) for i, r in enumerate(L)]
    sopra100 = sum(1 for r in L if r['esp'] / r['scelte'] >= 100)
    return dict(n=len(L), punti=pts, sopra_100=sopra100,
                mediana=round(statistics.median([r['esp'] / r['scelte'] for r in L]), 1))


fir = {a: firma(a) for a in ANNI}
# le due fondazioni sopra i 900 euro: anche con meno di MIN_FIRME firme negli anni prima
alte = {}
for cf in ('97627770155', '97834630150'):
    alte[cf] = dict(nome=BREVI[cf], anni=[dict(anno=int(a), firme=DATI[a]['mi'][cf]['scelte'], nome_file=DATI[a]['mi'][cf]['nome'],
                                               euro=e0(DATI[a]['mi'][cf]['tot']),
                                               euro_firma=round(DATI[a]['mi'][cf]['esp'] / DATI[a]['mi'][cf]['scelte'], 1))
                                          for a in ANNI if cf in DATI[a]['mi'] and DATI[a]['mi'][cf]['scelte']])

# ------------------------------------------------------------------ 5. chi sale e chi scende (primo -> ultimo anno)
def unita(a):
    """Enti di Milano per l'anno a, con i gemelli sommati in un solo gruppo."""
    u = {}
    for cf, r in DATI[a]['mi'].items():
        k = GRUPPO.get(cf, cf)
        x = u.setdefault(k, dict(euro=0.0, firme=0, parti=[], cf=cf))
        x['euro'] += r['tot']
        x['firme'] += r['scelte']
        x['parti'].append(dict(nome=breve(cf, r['nome']), euro=e0(r['tot'])))
    return u


U = {a: unita(a) for a in ANNI}
u0, u1 = U[A0], U[A1]
m0, m1 = DATI[A0]['mi'], DATI[A1]['mi']
cf0, cf1 = set(m0), set(m1)
usciti = cf0 - cf1
nuovi = cf1 - cf0
tutti1 = {r['cf']: r for r in DATI[A1]['ok']}
tutti0 = {r['cf']: r for r in DATI[A0]['ok']}
conta = dict(
    entrambi=len(cf0 & cf1), usciti=len(usciti), nuovi=len(nuovi),
    usciti_altrove=sum(1 for c in usciti if c in tutti1),
    nuovi_da_altrove=sum(1 for c in nuovi if c in tutti0),
    usciti_euro=e0(sum(m0[c]['tot'] for c in usciti)), nuovi_euro=e0(sum(m1[c]['tot'] for c in nuovi)),
)
cand = []
for k in set(u0) & set(u1):
    x0, x1 = u0[k], u1[k]
    if x0['euro'] <= 0 or x1['euro'] <= 0 or max(x0['euro'], x1['euro']) < 100000:
        continue
    if x1['cf'] in DATI[A1]['mi_r']:
        continue
    if k == GRUPPO.get(CF_AIRC) or k == CF_AIRC:
        continue
    nome = k if k in {g['gruppo'] for g in GEM} else breve(x1['cf'], tutti1[x1['cf']]['nome'], None)
    cand.append(dict(k=k, nome=nome, e0=e0(x0['euro']), e1=e0(x1['euro']), f0=x0['firme'], f1=x1['firme'],
                     serie=[e0(U[a][k]['euro']) if k in U[a] else None for a in ANNI],
                     x=round(x1['euro'] / x0['euro'], 3), gemelli=len(x1['parti']) > 1 or len(x0['parti']) > 1,
                     parti0=x0['parti'], parti1=x1['parti']))
cand.sort(key=lambda c: -c['x'])
su = [c for c in cand if not c['gemelli']][:6]
giu = [c for c in cand if not c['gemelli']][-6:]
gem_rows = [c for c in cand if c['gemelli']]
for c in su + giu:
    c['nome'] = breve(c['k'], tutti1[c['k']]['nome'], mancanti)
ga = u0.get(GRUPPO.get(CF_AIRC, CF_AIRC)), u1.get(GRUPPO.get(CF_AIRC, CF_AIRC))
CF_GA = {g['cf'] for g in GEM if g['gruppo'] == GRUPPO.get(CF_AIRC)} | {CF_AIRC}


def pezzi(a):
    pos = [r for r in DATI[a]['mi'].values() if r['tot'] > 0]
    ai = sum(r['tot'] for r in pos if r['cf'] in CF_GA)
    gi = sum(r['tot'] for r in pos if r['scelte'] >= SOGLIA and r['cf'] not in CF_GA)
    ci = sum(r['tot'] for r in pos if r['scelte'] < SOGLIA and r['cf'] not in CF_GA)
    return dict(airc=e0(ai), giganti=e0(gi), cittadine=e0(ci), totale=e0(ai + gi + ci))


PZ = {a: pezzi(a) for a in ANNI}
P0, P1 = PZ[A0], PZ[A1]
confronto = dict(
    da=int(A0), a=int(A1), conta=conta,
    tra_100mila=dict(n=len(cand), saliti=sum(1 for c in cand if c['x'] > 1), scesi=sum(1 for c in cand if c['x'] < 1)),
    su=su, giu=list(reversed(giu)), gemelli=gem_rows,
    airc=dict(nome=next(g['gruppo'] for g in GEM if g['cf'] == CF_AIRC), e0=e0(ga[0]['euro']), e1=e0(ga[1]['euro']),
              parti0=ga[0]['parti'], parti1=ga[1]['parti']),
    pezzi=PZ,
    crescita=dict(milano=S1['milano']['euro'] - S0['milano']['euro'],
                  airc=S1['airc']['euro'] - S0['airc']['euro'],
                  giganti0=S0['giganti']['euro'], giganti1=S1['giganti']['euro'],
                  cittadine0=S0['cittadine']['euro'], cittadine1=S1['cittadine']['euro']),
)

# ------------------------------------------------------------------ 6. il Comune
with open(os.path.join(R, 'docs', 'terzo-settore', 'data', 'citta.csv'), encoding='utf-8', newline='') as f:
    ABIT = {r['citta'].upper(): int(r['abitanti_2025']) for r in csv.DictReader(f)}


def comuni_benef(a):
    L = [r for r in DATI[a]['ok'] if 'cmn' in r['cat_x']]
    L.sort(key=lambda r: -r['tot'])
    return L


comune = dict(anni=[], citta=[])
for a in ANNI:
    L = comuni_benef(a)
    pos = next(i for i, r in enumerate(L) if r['cf'] == CF_COMUNE) + 1
    r = DATI[a]['mi'][CF_COMUNE]
    ro = next(x for x in L if x['com'] == 'ROMA' and x['pr'] == 'RM')
    comune['anni'].append(dict(anno=int(a), euro=e0(r['tot']), firme=r['scelte'], posto=pos, comuni=len(L),
                               roma_euro=e0(ro['tot']), roma_firme=ro['scelte'],
                               primo=L[0]['com'].title(), primo_euro=e0(L[0]['tot']),
                               euro_firma=round(r['esp'] / r['scelte'], 1)))
L1 = {r['com']: r for r in comuni_benef(A1)}
L0 = {r['com']: r for r in comuni_benef(A0)}
for c, ab in ABIT.items():
    r1 = L1.get(c)
    r0 = L0.get(c)
    assert r1, c
    comune['citta'].append(dict(citta=c.title(), abitanti=ab, euro=e0(r1['tot']), firme=r1['scelte'],
                                per_1000=round(1000 * r1['scelte'] / ab, 2), euro_firma=round(r1['esp'] / r1['scelte'], 1),
                                euro0=e0(r0['tot']) if r0 else None, firme0=r0['scelte'] if r0 else None))
comune['citta'].sort(key=lambda x: -x['per_1000'])

# ------------------------------------------------------------------ 7. cerca (tutti gli enti di Milano, ogni anno)
cfs = set()
for a in ANNI:
    cfs |= set(DATI[a]['mi'])
righe = []
for cf in cfs:
    eur, fir_, nome = [], [], None
    for a in ANNI:
        r = DATI[a]['mi'].get(cf)
        eur.append(e0(r['tot']) if r else None)
        fir_.append(r['scelte'] if r else None)
        if r:
            nome = r['nome']
    flag = ''
    if cf in DATI[A1]['mi_r']:
        flag += 'R'
    if cf in m1 and m1[cf]['scelte'] >= SOGLIA:
        flag += 'G'
    if cf in GRUPPO:
        flag += 'T'
    righe.append([cf, nome, eur, fir_, flag])
righe.sort(key=lambda x: -(x[2][-1] or 0))
cerca = dict(anni=[int(a) for a in ANNI], righe=righe,
             gemelli={g['cf']: g['gruppo'] for g in GEM})

# ------------------------------------------------------------------ riepilogo e scrittura
riep = dict(
    fonte='Agenzia delle Entrate, 5 per mille, elenco complessivo degli enti ammessi in una o più categorie di beneficiari (CSV)',
    anni=[int(a) for a in ANNI], primo=int(A0), ultimo=int(A1),
    edizioni={a: CFG[a]['edizione'] for a in ANNI}, pagine={a: CFG[a]['pagina'] for a in ANNI},
    file={a: CFG[a].get('file') for a in ANNI},
    soglia_gigante=SOGLIA, min_firme=MIN_FIRME, serie=serie,
    fondazioni_alte=list(alte.values()),
)
grafici = dict(sede=sede, quota_serie=quota_serie, gruppi=grp, cittadine=cit, firma={A1: fir[A1]}, firma_stat={a: dict(n=fir[a]['n'], sopra_100=fir[a]['sopra_100'], mediana=fir[a]['mediana']) for a in ANNI},
               confronto=confronto, comune=comune)

os.makedirs(OUT, exist_ok=True)
for nome, obj, ind in (('riepilogo.json', riep, 1), ('grafici.json', grafici, None), ('cerca.json', cerca, None)):
    p = os.path.join(OUT, nome)
    with open(p, 'w', encoding='utf-8', newline='') as f:
        json.dump(obj, f, ensure_ascii=False, indent=ind, separators=(',', ':') if ind is None else (',', ': '))
    kb = os.path.getsize(p) / 1024
    print('%-15s %7.1f KB' % (nome, kb))
    assert kb < 2000, nome
if mancanti:
    print('NOMI BREVI MANCANTI (si usa un nome automatico):')
    for cf, n in sorted(mancanti):
        print('  %s;%s' % (cf, n))
