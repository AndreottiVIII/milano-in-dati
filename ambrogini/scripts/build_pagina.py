"""Costruisce i dati della pagina "Tutti gli Ambrogini" a partire dalle tabelle in ambrogini/dati/.
Uso: python -I -X utf8 ambrogini/scripts/build_pagina.py
Scrive bozze-grafici/ambrogini-v2/data/ (JSON compatti + tabella pubblica in CSV) e stampa i numeri chiave.
Ogni numero scritto nella pagina viene da qui. NON usa dati/motivazioni_locali.csv (testi del Comune senza licenza).
Metodo: persona = tipo 'persona'; la quota di donne si calcola sulle persone con sesso M o F (esclusi
gruppi, coppie e 5 nomi incerti). Prima del 2007 il sesso e' dedotto dal nome; dal 2007 dalla motivazione."""
import csv, json, os, collections, statistics

RAD = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DATI = os.path.join(RAD, 'ambrogini', 'dati')
OUT = os.path.join(RAD, 'bozze-grafici', 'ambrogini-v2', 'data')
os.makedirs(OUT, exist_ok=True)

def leggi(nome):
    with open(os.path.join(DATI, nome), encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f))

R = leggi('premiati.csv')
for r in R:
    r['anno'] = int(r['anno'])
SIND = {int(r['anno']): r for r in leggi('sindaci.csv')}
COP = {int(r['anno']): r['giudizio'] for r in leggi('copertura.csv')}
ANNI = list(range(1946, 2027))
PARZ = sorted(a for a in ANNI if COP[a] == 'parziale')

CATS = ['grande_medaglia', 'medaglia_oro', 'medaglia_memoria', 'attestato', 'altro']
CAT_NOME = {'grande_medaglia': 'Grande medaglia d’oro', 'medaglia_oro': 'Medaglia d’oro',
            'medaglia_memoria': 'Medaglia d’oro alla memoria', 'attestato': 'Attestato di benemerenza',
            'altro': 'Argento e altre benemerenze'}
AMB_NOME = {'volontariato_sociale': 'Volontariato e sociale', 'cultura_spettacolo': 'Cultura e spettacolo',
            'impresa_lavoro': 'Impresa e lavoro', 'sanita_medicina': 'Sanità e medicina', 'sport': 'Sport',
            'sicurezza_soccorso': 'Sicurezza e soccorso', 'informazione_giornalismo': 'Informazione e giornalismo',
            'scienza_universita': 'Scienza e università', 'scuola_educazione': 'Scuola e educazione',
            'arte_design_moda': 'Arte, design e moda', 'religione': 'Religione',
            'politica_istituzioni': 'Politica e istituzioni', 'altro': 'Altro o non chiaro'}

def pct(a, b):
    return round(100 * a / b, 1) if b else None

def stat(rows):
    """conteggi di un gruppo di righe"""
    p = [r for r in rows if r['tipo'] == 'persona']
    mf = [r for r in p if r['sesso'] in ('M', 'F')]
    f = sum(r['sesso'] == 'F' for r in mf)
    e = sum(r['tipo'] == 'ente' for r in rows)
    mem = sum(r['alla_memoria'] == '1' for r in rows)
    return dict(tot=len(rows), persone=len(p), mf=len(mf), F=f, M=len(mf) - f, enti=e, mem=mem,
                pF=pct(f, len(mf)), pE=pct(e, len(rows)), pM=pct(mem, len(rows)))

per_anno = collections.defaultdict(list)
for r in R:
    per_anno[r['anno']].append(r)

# ---------------- per anno ----------------
anni = []
for a in ANNI:
    rows = per_anno[a]
    c = collections.Counter(r['categoria'] for r in rows)
    s = stat(rows)
    anni.append(dict(a=a, cat=[c[k] for k in CATS], tot=len(rows), parz=int(a in PARZ),
                     sind=SIND[a]['sindaco'], pF=s['pF'], pE=s['pE'], pM=s['pM'], mf=s['mf'], F=s['F'], enti=s['enti'], mem=s['mem']))
json.dump(dict(cats=CATS, nomi=[CAT_NOME[k] for k in CATS], parziali=PARZ, anni=anni),
          open(os.path.join(OUT, 'anni.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))

# ---------------- quinquenni ----------------
quin = []
# gruppi di 5 anni con il confine esatto al 2007 (da li' il sesso viene dalla motivazione); il primo e' di 6 anni
EDGES = [(1946, 1951)] + [(a, a + 4) for a in range(1952, 2007, 5)] + [(a, a + 4) for a in range(2007, 2022, 5)] + [(2022, 2026)]
for a0, a1 in EDGES:
    rows = [r for r in R if a0 <= r['anno'] <= a1]
    s = stat(rows); s.update(da=a0, a=a1)
    quin.append(s)
json.dump(dict(quin=quin), open(os.path.join(OUT, 'persone.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))

# ---------------- ambiti 2007-2026 ----------------
def ambiti(a0, a1):
    rows = [r for r in R if a0 <= r['anno'] <= a1]
    c = collections.Counter(r['ambito'] or 'altro' for r in rows)
    return len(rows), c
n1, c1 = ambiti(2007, 2016)
n2, c2 = ambiti(2017, 2026)
n3, c3 = ambiti(2007, 2026)
amb = []
for k in AMB_NOME:
    amb.append(dict(k=k, n=AMB_NOME[k], c1=c1[k], c2=c2[k], c3=c3[k], p1=pct(c1[k], n1), p2=pct(c2[k], n2), p3=pct(c3[k], n3)))
amb.sort(key=lambda x: (x['k'] == 'altro', -x['p2']))
json.dump(dict(n1=n1, n2=n2, n3=n3, amb=amb), open(os.path.join(OUT, 'ambiti.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))

# ---------------- sindaci ----------------
gruppi = []
for a in ANNI:
    nome = SIND[a]['sindaco']
    if not gruppi or gruppi[-1]['nome'] != nome:
        gruppi.append(dict(nome=nome, anni=[]))
    gruppi[-1]['anni'].append(a)
sind = []
for g in gruppi:
    rows = [r for r in R if r['anno'] in g['anni']]
    compl = [a for a in g['anni'] if a not in PARZ]
    s = stat(rows)
    medio = round(sum(len(per_anno[a]) for a in compl) / len(compl), 1) if compl else None
    sind.append(dict(nome=g['nome'], da=g['anni'][0], a=g['anni'][-1], n_anni=len(g['anni']), n_compl=len(compl),
                     parz=int(len(compl) < len(g['anni'])), per_anno=medio, tot=s['tot'], pF=s['pF'], pE=s['pE'], mf=s['mf'], enti=s['enti'],
                     pM=s['pM']))
json.dump(dict(sind=sind), open(os.path.join(OUT, 'sindaci.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))

# ---------------- 2026 e confronto con la storia ----------------
y26 = [r for r in R if r['anno'] == 2026]
s26 = stat(y26)
base = [stat(per_anno[a]) for a in range(2008, 2026)]
def serie_conf(chiave):
    v = [b[chiave] for b in base]
    return dict(min=min(v), max=max(v), media=round(statistics.mean(v), 1), v26=s26[chiave])
# media complessiva 2008-2025 (non media delle medie)
tot0825 = stat([r for r in R if 2008 <= r['anno'] <= 2025])
conf = dict(
    donne=dict(serie_conf('pF'), media=tot0825['pF'], n26=s26['mf'], f26=s26['F']),
    enti=dict(serie_conf('pE'), media=tot0825['pE'], n26=s26['tot'], e26=s26['enti']),
    memoria=dict(serie_conf('pM'), media=tot0825['pM'], n26=s26['tot'], m26=s26['mem']),
    totale=dict(min=min(b['tot'] for b in base), max=max(b['tot'] for b in base), media=round(tot0825['tot'] / 18, 1), v26=s26['tot']))
# 2026 per categoria
elenco = []
for k in CATS:
    voci = [r for r in y26 if r['categoria'] == k]
    voci.sort(key=lambda r: r['nome'].lower())
    if voci:
        elenco.append(dict(k=k, n=CAT_NOME[k], voci=[dict(nome=r['nome'], t=('E' if r['tipo'] == 'ente' else r['sesso'] or '?'), m=int(r['alla_memoria'] == '1')) for r in voci]))
json.dump(dict(conf=conf, elenco=elenco, stat=s26), open(os.path.join(OUT, 'y2026.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))

# ---------------- cerca un nome ----------------
CI = {k: i for i, k in enumerate(CATS)}
cerca = []
for r in sorted(R, key=lambda r: (-r['anno'], CI[r['categoria']], r['nome'].lower())):
    t = 'E' if r['tipo'] == 'ente' else {'F': 'F', 'M': 'M', 'coppia_gruppo': 'G'}.get(r['sesso'], '?')
    cerca.append([r['anno'], CI[r['categoria']], r['nome'], t, int(r['alla_memoria'] == '1')])
json.dump(dict(cats=[CAT_NOME[k] for k in CATS], righe=cerca), open(os.path.join(OUT, 'cerca.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))

# ---------------- tabella pubblica (solo colonne pubbliche) ----------------
FONTE = {'archivio_comune': 'Comune di Milano (elenco storico o pagine ufficiali)', 'wikipedia': 'Wikipedia (CC BY-SA 4.0)', 'giornale': 'giornali (2026)'}
SESSO = {'F': 'F', 'M': 'M', 'coppia_gruppo': 'gruppo', 'incerto': 'incerto', '': ''}
with open(os.path.join(OUT, 'ambrogini_premiati.csv'), 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.writer(f, delimiter=';')
    w.writerow(['anno', 'categoria', 'nome', 'tipo', 'sesso', 'ambito', 'alla_memoria', 'fonte'])
    for r in sorted(R, key=lambda r: (r['anno'], CI[r['categoria']], r['nome'].lower())):
        w.writerow([r['anno'], CAT_NOME[r['categoria']], r['nome'], r['tipo'], SESSO[r['sesso']], AMB_NOME.get(r['ambito'], ''), r['alla_memoria'], FONTE[r['fonte_elenco']]])

# ---------------- numeri chiave ----------------
p0855 = stat([r for r in R if 1946 <= r['anno'] <= 1955])
p0826 = stat([r for r in R if 2008 <= r['anno'] <= 2026])
e0726 = stat([r for r in R if 2007 <= r['anno'] <= 2026])
tutti = stat(R)
argento = sum(r['categoria'] == 'altro' for r in R)
sole_wp = sum(r['fonte_elenco'] == 'wikipedia' for r in R)
giorn = sum(r['fonte_elenco'] == 'giornale' for r in R)
riep = dict(
    totale=len(R), anno_min=1946, anno_max=2026, anni=len(ANNI), parziali=PARZ,
    persone=tutti['persone'], enti=tutti['enti'], mem=tutti['mem'], mem_oro=sum(r['categoria'] == 'medaglia_memoria' for r in R),
    pM_tot=tutti['pM'], argento=argento, sole_wikipedia=sole_wp, da_giornali=giorn,
    donne_1946_55=dict(p=p0855['pF'], F=p0855['F'], mf=p0855['mf']),
    donne_2008_26=dict(p=p0826['pF'], F=p0826['F'], mf=p0826['mf']),
    enti_1946_55=dict(p=p0855['pE'], n=p0855['enti'], tot=p0855['tot']),
    enti_2007_26=dict(p=e0726['pE'], n=e0726['enti'], tot=e0726['tot']),
    volontariato_2007_26=dict(p=[a for a in amb if a['k'] == 'volontariato_sociale'][0]['p3'], n=[a for a in amb if a['k'] == 'volontariato_sociale'][0]['c3'], tot=n3),
    y2026=s26, conf=conf,
    n_sindaci=len(gruppi), anno_picco=max(anni, key=lambda x: x['tot'])['a'], picco=max(anni, key=lambda x: x['tot'])['tot'],
    ultimo_argento=max(r['anno'] for r in R if r['categoria'] == 'altro' and r['anno'] > 1946 and 'argento' in (r['note'] or '')),
    imprese_2007_26=sum(r['tipo'] == 'ente' and r['imprenditore'] == '1' for r in R if r['anno'] >= 2007),
    enti_2007_26_n=sum(r['tipo'] == 'ente' for r in R if r['anno'] >= 2007),
    ambiti_ok_dal=2007)
json.dump(riep, open(os.path.join(OUT, 'riepilogo.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

print('Premiati', len(R), '| persone', tutti['persone'], '| enti', tutti['enti'], '| alla memoria', tutti['mem'], '(oro alla memoria', riep['mem_oro'], ')')
print('Donne tra le persone 1946-55: %s%% (%d su %d); 2008-2026: %s%% (%d su %d)' % (p0855['pF'], p0855['F'], p0855['mf'], p0826['pF'], p0826['F'], p0826['mf']))
print('Enti 1946-55: %s%% (%d/%d); 2007-2026: %s%% (%d/%d)' % (p0855['pE'], p0855['enti'], p0855['tot'], e0726['pE'], e0726['enti'], e0726['tot']))
print('Volontariato 2007-2026:', riep['volontariato_2007_26'])
print('2026:', s26)
print('Confronto 2026 / 2008-2025:', json.dumps(conf, ensure_ascii=False))
print('Picco', riep['anno_picco'], riep['picco'], '| sindaci (gruppi):', len(gruppi), '| imprese tra gli enti 2007+:', riep['imprese_2007_26'], 'su', riep['enti_2007_26_n'])
print('Argento (altro):', argento, '| ultimo anno con argento:', riep['ultimo_argento'])
for q in quin:
    print('  %d-%d tot %d  donne %s%% (%d/%d)  enti %s%%  memoria %s%%' % (q['da'], q['a'], q['tot'], q['pF'], q['F'], q['mf'], q['pE'], q['pM']))
for s in sind:
    print('  %-20s %d-%d  anni %d (completi %d)  per anno %s  tot %d  donne %s%%  enti %s%%' % (s['nome'], s['da'], s['a'], s['n_anni'], s['n_compl'], s['per_anno'], s['tot'], s['pF'], s['pE']))
for a in amb:
    print('  %-30s %s%% -> %s%%  (%d, %d)' % (a['n'], a['p1'], a['p2'], a['c1'], a['c2']))
