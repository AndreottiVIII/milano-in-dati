"""Aula 04 - dati della pagina "Chi c'e' in aula a Palazzo Marino" (anteprima, pagina nuova).

FONTE
  - consiglio/pulito/aula/ (aula_03_voti.py): votazioni e voti nome per nome dalle 543 delibere di Consiglio
    su delibere.comune.milano.it (15/11/2021 - 29/10/2026);
  - consiglio/pulito/consiglieri.csv (open data ds743 e ds1643, CC BY): presenze alle sedute per consigliere,
    mandati 2016-2021 e 2021-2026 (fino a maggio 2026);
  - consiglio/raw/registro_delibere.csv: numero, data, titolo e id della scheda di ogni delibera.

METODO
  - Votazioni usate: per le presenze tutte quelle che passano i controlli di aula_03 (ok = 1), comprese le elezioni a
    scrutinio segreto; per i voti solo quelle con i voti nome per nome completi (ok_voti = 1, non segrete).
  - Presente al voto = nella lista "Risultano presenti in Aula" di quella votazione (anche chi poi non vota).
    Quota = presenze / votazioni tenute mentre era in carica (stato incerto escluso).
  - Schieramento: "eletti con Sala" = consiglieri eletti (o subentrati) in una lista della coalizione di Sala nel 2021
    (primo gruppo in ds1643 con "SALA" nel nome: PD, Europa Verde, Beppe Sala Sindaco, Riformisti, Milano in Salute;
    Bossi Moratti dalla delibera di surroga, lista PD). Gli altri: "opposizione". Definizione nostra: i dati del Comune
    non dicono chi e' maggioranza. Chi cambia gruppo resta nello schieramento di elezione (Fedrighini e Pacente sono
    nel Gruppo misto dal 2023 e dal 2025).
  - Posizione: favorevole, contrario, astenuto. Chi e' presente e non partecipa al voto conta come astenuto, come
    dice il Regolamento del Consiglio (artt. 44 e 65).
  - Voto diverso dal gruppo: in una votazione, la linea del gruppo e' la posizione di piu' della meta' dei suoi
    presenti; serve un gruppo con almeno 3 presenti; Gruppo misto e sindaco esclusi. Quota = voti diversi dalla linea /
    votazioni in cui il consigliere era presente e il suo gruppo aveva una linea.
  - Delibere che dividono gli eletti con Sala: voto finale; la linea degli eletti con Sala e' la posizione piu' comune
    tra i loro presenti; si contano quelli presenti con una posizione diversa.
  - Gruppo del consigliere nel mese del voto da ds1643; dopo maggio 2026 l'ultimo gruppo noto.

CONTROLLI
  - per ogni votazione con voti: favorevoli + contrari + astenuti + non partecipanti = presenti con un voto
    (gia' controllato in aula_03, qui ripetuto);
  - presenti + assenti + incerti = consiglieri in carica in ogni votazione (47-48 piu' eventuali subentri del giorno);
  - quota di presenza ai voti contro quota di "votazioni effettuate" negli open data: devono andare insieme
    (si scrive la correlazione);
  - nessun file sopra 2 MB.

USCITE: bozze-grafici/aula-v2/data/aula.json, voti_per_votazione.csv, consiglieri_aula.csv
Uso: python -I -X utf8 aula_04_pagina.py <cartella consiglio> <cartella bozza aula-v2>
"""
import csv, json, sys, re, pathlib, collections, statistics, math

C = pathlib.Path(sys.argv[1])
OUTD = pathlib.Path(sys.argv[2]) / 'data'
OUTD.mkdir(parents=True, exist_ok=True)

V = {r['id']: r for r in csv.DictReader(open(C / 'pulito' / 'aula' / 'votazioni.csv', encoding='utf-8'))}
X = list(csv.DictReader(open(C / 'pulito' / 'aula' / 'voti.csv', encoding='utf-8')))
CA = {r['consigliere']: r for r in csv.DictReader(open(C / 'pulito' / 'aula' / 'consiglieri_aula.csv', encoding='utf-8'))}
REG = {r['file'].replace('.pdf', ''): r for r in csv.DictReader(open(C / 'raw' / 'registro_delibere.csv', encoding='utf-8'))}
OD = [r for r in csv.DictReader(open(C / 'pulito' / 'consiglieri.csv', encoding='utf-8'))]

GR = {'PARTITO DEMOCRATICO BEPPE SALA': 'PD', "GIORGIA MELONI FRATELLI D'ITALIA": "Fratelli d'Italia",
      'LEGA SALVINI PREMIER': 'Lega', 'BEPPE SALA SINDACO': 'Lista Sala', 'FORZA ITALIA BERLUSCONI': 'Forza Italia',
      'I RIFORMISTI LAVORIAMO PER MILANO CON SALA': 'Riformisti', 'EUROPA VERDE SALA SINDACO': 'Europa Verde',
      'LUCA BERNARDO SINDACO': 'Lista Bernardo', 'LUCA BERNARDO': 'Lista Bernardo', 'GRUPPO MISTO': 'Gruppo misto',
      'LACIVICA Milano': 'LaCivica', 'NOI MODERATI - MILANO POPOLARE MAURIZIO LUPI': 'Noi Moderati',
      'MILANO IN SALUTE BEPPE SALA SINDACO': 'Milano in Salute', 'MILANO POPOLARE': 'Milano Popolare',
      'SINDACO': 'Sindaco'}


def schier(n):
    if n == 'Sala Giuseppe':
        return 'S'
    g = CA[n]['gruppo_elezione']
    return 'M' if ('SALA' in g and 'BERNARDO' not in g) else 'O'


def nome_vis(n):
    """'De Chirico Alessandro' -> 'Alessandro De Chirico' (cognome come in aula_03)."""
    cg = CA[n]['cognome'] if n in CA else n.split()[0]
    return (n[len(cg):].strip() + ' ' + cg).strip()


POS = {'F': 'F', 'C': 'C', 'A': 'A', 'N': 'A'}
ok_pres = {k for k, v in V.items() if v['ok'] == '1'}
ok_voti = {k for k, v in V.items() if v['ok'] == '1' and v['ok_voti'] == '1' and v['tipo'] != 'elezione'}
byv = collections.defaultdict(list)
for x in X:
    byv[x['votazione']].append(x)

# ------------------------------------------------------------- controlli
err = []
for vid in ok_voti:
    v = V[vid]
    cnt = collections.Counter(x['voto'] for x in byv[vid] if x['voto'])
    pres_con_voto = sum(1 for x in byv[vid] if x['stato'] == 'P' and x['voto'])
    if sum(cnt.values()) != pres_con_voto:
        err.append((vid, 'voti != presenti con voto'))
    tot_dich = int(v['es_favorevoli']) + int(v['es_contrari']) + int(v['es_astenuti']) + int(v['es_np'])
    if int(v['n_incerti']) == 0 and sum(cnt.values()) != tot_dich:
        # tollerato solo se aula_03 ha corretto un totale scritto male (es. favorevoli 13 invece di 23)
        if not (cnt.get('C', 0) == int(v['es_contrari'])):
            err.append((vid, 'F+C+A+N != dichiarati'))
for vid in ok_pres:
    n = len([x for x in byv[vid] if x['consigliere'] != 'Sala Giuseppe'])
    if not 46 <= n <= 49:
        err.append((vid, 'consiglieri in carica %d' % n))
print('controlli: errori', len(err), err[:10])
assert not err, err

# ------------------------------------------------------------- consiglieri
nomi = sorted(CA)
od21 = {r['consigliere']: r for r in OD if r['mandato'] == '2021-2026'}
stat = {}
for n in nomi:
    stat[n] = dict(nv=0, p=0, F=0, C=0, A=0, N=0, linea=0, diverso=0, diversi=[])
for vid in ok_pres:
    for x in byv[vid]:
        n = x['consigliere']
        if n == 'Sala Giuseppe' or x['stato'] == '?':
            continue
        s = stat[n]
        s['nv'] += 1
        if x['stato'] == 'P':
            s['p'] += 1
for vid in ok_voti:
    for x in byv[vid]:
        if x['consigliere'] != 'Sala Giuseppe' and x['voto']:
            stat[x['consigliere']][x['voto']] += 1

# linea dei gruppi e voti diversi
div_vot = collections.Counter()
for vid in ok_voti:
    gr = collections.defaultdict(list)
    for x in byv[vid]:
        if x['voto'] and x['gruppo'] not in ('SINDACO', 'GRUPPO MISTO'):
            gr[GR[x['gruppo']]].append(x)
    for g, xs in gr.items():
        if len(xs) < 3:
            continue
        c = collections.Counter(POS[x['voto']] for x in xs)
        pos, k = c.most_common(1)[0]
        if k * 2 <= len(xs):
            continue
        for x in xs:
            s = stat[x['consigliere']]
            s['linea'] += 1
            if POS[x['voto']] != pos:
                s['diverso'] += 1
                s['diversi'].append(vid)
                div_vot[vid] += 1

# gruppi nel tempo (mesi da ds1643, accorciati)
def gruppi_seq(n):
    seq = []
    for pezzo in CA[n]['gruppi'].split(' | '):
        per, g = pezzo.split(': ', 1)
        seq.append([per, GR.get(g, g)])
    out = []
    for per, g in seq:
        if not out or out[-1][1] != g:
            out.append([per, g])
    return out


cons = []
for n in nomi:
    s = stat[n]
    o = od21.get(n)
    cons.append(dict(
        id=re.sub(r'[^a-z]', '', n.lower())[:14], n=nome_vis(n), cg=CA[n]['cognome'], sc=schier(n),
        g=gruppi_seq(n), dal=CA[n]['prima_delibera'], al=CA[n]['ultima_delibera'],
        nv=s['nv'], p=s['p'], pp=round(100 * s['p'] / s['nv'], 1) if s['nv'] else None,
        F=s['F'], C=s['C'], A=s['A'], N=s['N'], li=s['linea'], dv=s['diverso'],
        dp=round(100 * s['diverso'] / s['linea'], 1) if s['linea'] else None,
        od=float(o['pct_presenze']) if o else None, odv=float(o['pct_votazioni']) if o else None))

# correlazione con gli open data (votazioni effettuate)
pairs = [(c['pp'], c['odv']) for c in cons if c['pp'] is not None and c['odv'] is not None and c['nv'] >= 200]
mx = statistics.mean(a for a, _ in pairs); my = statistics.mean(b for _, b in pairs)
r_od = sum((a - mx) * (b - my) for a, b in pairs) / math.sqrt(sum((a - mx) ** 2 for a, _ in pairs) *
                                                              sum((b - my) ** 2 for _, b in pairs))
print('correlazione presenza ai voti / votazioni effettuate open data: r = %.2f su %d' % (r_od, len(pairs)))

# ------------------------------------------------------------- voti finali e spaccature
def categoria(t):
    t = t.lower()
    if 'debit' in t and 'fuori bilancio' in t:
        return 'Debiti fuori bilancio'
    if re.search(r'surroga|convalida|elezione|nomina|commissione elettorale|ufficio di presidenza|garant', t):
        return 'Consiglio e nomine'
    if re.search(r'bilancio|rendiconto|variazion|d\.?u\.?p|tariff|\bimu\b|\btari\b|addizional|imposta|canone|tribut', t):
        return 'Bilancio e tasse'
    if re.search(r'regolamento|statuto', t):
        return 'Regolamenti'
    if re.search(r'pgt|variante|piano attuativo|urbanistic|programma integrato|l\.r\.? ?(n\. )?12|stadio|immobil|'
                 r'aree|area|edific|permesso di costruire|opere|riqualificazione|piano', t):
        return 'Urbanistica e immobili'
    if re.search(r's\.p\.a|societ|partecipat|fondazion|azienda|consorzio', t):
        return 'Società e enti'
    return 'Altro'


def titolo_corto(t, n=120):
    t = re.sub(r'\s+', ' ', t).strip().rstrip('.')
    t = re.sub(r'\s*Immediatamente eseguibile$', '', t)
    if t.isupper():
        t = t.capitalize()
    if len(t) <= n:
        return t
    return t[:n].rsplit(' ', 1)[0].rstrip(',;:') + '…'


finali = []
for vid in sorted(ok_voti):
    v = V[vid]
    if v['tipo'] != 'finale':
        continue
    xs = [x for x in byv[vid] if x['voto']]
    m = [x for x in xs if schier(x['consigliere']) == 'M']
    cm = collections.Counter(POS[x['voto']] for x in m)
    linea = cm.most_common(1)[0][0] if cm else 'F'
    fuori = [x for x in m if POS[x['voto']] != linea]
    o = [x for x in xs if schier(x['consigliere']) == 'O']
    reg = REG[v['file']]
    F = int(v['es_favorevoli']); Cn = int(v['es_contrari']); A = int(v['es_astenuti']) + int(v['es_np'])
    cnt = collections.Counter(POS[x['voto']] for x in xs)
    finali.append(dict(id=vid, d=v['data'], del_=v['delibera'], doc=reg['id'], cat=categoria(reg['titolo']),
                       F=cnt.get('F', 0), C=cnt.get('C', 0), A=cnt.get('A', 0),
                       un=int(cnt.get('C', 0) == 0 and cnt.get('A', 0) == 0),
                       lm=linea, mf=[[CA[x['consigliere']]['cognome'], POS[x['voto']]] for x in fuori],
                       of=sum(1 for x in o if x['voto'] == 'F'), nom=int(v['nominale']),
                       titolo=reg['titolo']))
finali.sort(key=lambda f: (f['d'], f['id']))
# piu' delibere possono avere due voti finali (voto per parti): si tiene l'ultimo per delibera come "finale"
per_del = {}
for f in finali:
    per_del[f['del_']] = f
fin1 = sorted(per_del.values(), key=lambda f: (f['d'], f['id']))
for f in fin1:
    f['del'] = f.pop('del_')
spacc = sorted([f for f in fin1 if len(f['mf']) >= 2], key=lambda f: (-len(f['mf']), f['d']))
top_ids = {f['id'] for f in spacc[:12]}
# oggetto in parole semplici per le delibere dell'elenco (scritto leggendo il titolo ufficiale, che resta accanto)
TC = {'71/2025': 'San Siro: la vendita dello stadio Meazza e delle aree intorno a Milan e Inter',
      '51/2026': 'Le pistole a impulsi elettrici (taser) nel regolamento della Polizia locale',
      '54/2023': 'La nuova strada Enna-Chiodi, che cambia il piano urbanistico',
      '76/2023': 'SEA autorizzata a creare una società per i vertiporti della mobilità aerea urbana',
      '108/2021': 'Le regole per gli edifici abbandonati e degradati',
      '4/2023': 'Variante al Piano delle regole per le zone a rischio di esondazione del Seveso',
      '101/2024': 'La revisione annuale delle società partecipate dal Comune',
      '45/2025': 'Lo statuto del nuovo ente Parco Agricolo Sud Milano',
      '28/2023': 'L’aggiornamento degli oneri di urbanizzazione',
      '44/2025': 'Le modifiche al regolamento della Commissione per il paesaggio'}
for f in fin1:
    t = f.pop('titolo')
    if f['id'] in top_ids:
        f['t'] = titolo_corto(t)
        f['tc'] = TC.get(f['del'], f['t'])

an = collections.defaultdict(lambda: dict(n=0, un=0, nc=0, spacc=0))
for f in fin1:
    a = an[f['d'][:4]]
    a['n'] += 1; a['un'] += f['un']; a['nc'] += int(f['C'] == 0); a['spacc'] += int(len(f['mf']) > 0)

# come ha votato ognuno nelle delibere che dividono di piu' (per la ricerca)
scelte = [f['id'] for f in spacc[:8]]
voto_scelte = {}
for vid in scelte:
    for x in byv[vid]:
        if x['consigliere'] == 'Sala Giuseppe':
            continue
        voto_scelte.setdefault(x['consigliere'], {})[vid] = (POS.get(x['voto'], '') if x['stato'] == 'P' else
                                                              ('assente' if x['stato'] == 'A' else ''))
for c, n in zip(cons, nomi):
    c['vs'] = [voto_scelte.get(n, {}).get(vid, '') for vid in scelte]

# ------------------------------------------------------------- due mandati (open data, presenze alle sedute)
mand = {}
for m in ('2016-2021', '2021-2026'):
    rr = [r for r in OD if r['mandato'] == m and r['sindaco'] != '1']
    pts = [dict(n=r['consigliere'], p=float(r['pct_presenze']), s=int(r['sedute'])) for r in rr]
    pieni = [p['p'] for p in pts if p['s'] >= 100]
    mand[m] = dict(pts=sorted(pts, key=lambda p: p['p']), mediana=round(statistics.median(pieni), 1),
                   sotto80=sum(1 for x in pieni if x < 80), sopra95=sum(1 for x in pieni if x >= 95),
                   n=len(pieni), npers=len(pts))

# ------------------------------------------------------------- riepilogo
vv = [V[k] for k in ok_pres]
sedute = sorted({v['data'] for v in vv})
n_voti_nome = sum(1 for vid in ok_voti for x in byv[vid] if x['voto'] and x['consigliere'] != 'Sala Giuseppe')
dub = list(csv.DictReader(open(C / 'pulito' / 'aula' / 'dubbi.csv', encoding='utf-8')))
ctr = json.load(open(C / 'pulito' / 'aula' / 'controlli.json', encoding='utf-8'))
pm = [c['pp'] for c in cons if c['sc'] == 'M' and c['nv'] >= 200]
po = [c['pp'] for c in cons if c['sc'] == 'O' and c['nv'] >= 200]
dpv = [c for c in cons if c['dp'] is not None and c['li'] >= 100]
pres_medi = statistics.mean(int(v['es_presenti']) for v in vv if v['es_presenti'])
rp = dict(
    delibere=len(REG), delibere_con_voti=len({V[k]['file'] for k in ok_pres}),
    votazioni=len(V), votazioni_presenze=len(ok_pres), votazioni_voti=len(ok_voti),
    voti_nome=n_voti_nome, righe_presenza=sum(1 for k in ok_pres for x in byv[k]),
    sedute=len(sedute), dal=sedute[0], al=sedute[-1],
    scartate=len(V) - len(ok_pres), senza_voti=len(ok_pres) - len(ok_voti) - sum(1 for k in ok_pres if V[k]['tipo'] == 'elezione'),
    elezioni=sum(1 for k in ok_pres if V[k]['tipo'] == 'elezione'),
    correzioni=sum(1 for d in dub if d['tipo'] in ('refuso corretto', 'nota di lettura', 'nome con asterisco escluso')),
    refusi_nomi=sum(1 for d in dub if d['tipo'] == 'refuso corretto'),
    con_incerti=sum(1 for k in ok_pres if V[k]['n_incerti'] not in ('', '0')),
    pres_media_magg=round(statistics.median(pm), 1), pres_media_opp=round(statistics.median(po), 1),
    pres_media_tutti=round(statistics.median(pm + po), 1),
    presenti_medi=round(pres_medi, 1),
    r_od=round(r_od, 2), n_od=len(pairs),
    finali=len(fin1), finali_unanimi=sum(f['un'] for f in fin1), finali_senza_contrari=sum(1 for f in fin1 if f['C'] == 0),
    finali_spacc=sum(1 for f in fin1 if len(f['mf']) > 0), finali_spacc2=len(spacc),
    finali_magg_contro=sum(1 for f in fin1 if any(p == 'C' for _, p in f['mf'])),
    finali_opp_fav=sum(1 for f in fin1 if f['of'] > 0),
    diss_mediana=round(statistics.median(c['dp'] for c in dpv), 1), diss_n=len(dpv),
    diss_tot=sum(c['dv'] for c in cons), linea_tot=sum(c['li'] for c in cons),
    votazioni_con_diversi=len(div_vot),
    anni=dict(sorted(an.items())), scelte=scelte,
    # confronto con il totale delle votazioni degli open data (ds1643: 4.021 votazioni da ottobre 2021 a maggio 2026)
    vot_fino_mag26=sum(1 for v in V.values() if v['data'] <= '2026-05-31'), od_votazioni=4021,
    subentri=sum(1 for c in cons if c['dal'] > '2021-12-31'),
    cons_pieni=sum(1 for c in cons if c['nv'] >= 200),
    diss_zero=sum(1 for c in dpv if c['dv'] == 0))
out = dict(rp=rp, cons=cons, finali=fin1, spacc=[f['id'] for f in spacc[:12]], mand=mand,
           fonte='delibere.comune.milano.it (delibere di Consiglio 15/11/2021-29/10/2026) e dati.comune.milano.it '
                 '(ds743, ds1643, CC BY), scaricati il 2-4 dicembre 2026')
js = json.dumps(out, ensure_ascii=False, separators=(',', ':'))
(OUTD / 'aula.json').write_text(js, encoding='utf-8', newline='')

# file da scaricare: una riga per votazione, una colonna per consigliere (P=presente con voto F/C/A/N, A=assente)
cols = nomi + ['Sala Giuseppe']
with open(OUTD / 'voti_per_votazione.csv', 'w', encoding='utf-8', newline='') as f:
    w = csv.writer(f, delimiter=';')
    w.writerow(['votazione', 'data', 'delibera', 'scheda', 'tipo', 'favorevoli', 'contrari', 'astenuti',
                'non_partecipanti', 'voti_per_nome'] + cols)
    for vid in sorted(ok_pres, key=lambda k: (V[k]['data'], k)):
        v = V[vid]
        d = {x['consigliere']: x for x in byv[vid]}
        cel = []
        for n in cols:
            x = d.get(n)
            if not x:
                cel.append('')
            elif x['stato'] == 'A':
                cel.append('assente')
            elif x['stato'] == '?':
                cel.append('incerto')
            else:
                cel.append({'F': 'favorevole', 'C': 'contrario', 'A': 'astenuto', 'N': 'non partecipa'}.get(
                    x['voto'], 'presente'))
        w.writerow([vid, v['data'], v['delibera'], 'https://delibere.comune.milano.it/documents/' + REG[v['file']]['id'],
                    v['tipo'], v['es_favorevoli'], v['es_contrari'], v['es_astenuti'], v['es_np'],
                    'si' if vid in ok_voti else 'no'] + cel)
with open(OUTD / 'consiglieri_aula.csv', 'w', encoding='utf-8', newline='') as f:
    w = csv.writer(f, delimiter=';')
    w.writerow(['consigliere', 'eletto_con', 'gruppi', 'votazioni_in_carica', 'presente', 'quota_presente',
                'favorevole', 'contrario', 'astenuto', 'non_partecipa', 'votazioni_con_linea_del_gruppo',
                'voti_diversi_dal_gruppo', 'quota_diversi'])
    for c in cons:
        w.writerow([c['n'], 'coalizione Sala' if c['sc'] == 'M' else 'opposizione',
                    ' | '.join('%s dal %s' % (g, p) for p, g in c['g']), c['nv'], c['p'], c['pp'], c['F'], c['C'],
                    c['A'], c['N'], c['li'], c['dv'], c['dp']])
for p in OUTD.iterdir():
    kb = p.stat().st_size / 1024
    print('%-28s %7.1f KB' % (p.name, kb))
    assert kb < 2048, p
print(json.dumps(rp, ensure_ascii=False, indent=1))
