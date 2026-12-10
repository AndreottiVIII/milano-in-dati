"""Prepara i dati della pagina "Chi fa ricorso al TAR di Milano".
Legge i CSV scaricati in ../raw/csv/ (Giustizia amministrativa, openGA) e scrive ../dati/tar.json
Uso: python -I -X utf8 prepara.py <cartella_tar> <cartella_uscita>
Ogni passo e' ripetibile: si puo' rilanciare in qualsiasi momento (rilegge tutto, e' veloce)."""
import csv, collections, glob, json, os, re, sys, datetime
R = os.path.abspath(sys.argv[1]); OUT = os.path.abspath(sys.argv[2])
CSVD = os.path.join(R, 'raw', 'csv')
os.makedirs(OUT, exist_ok=True)

def leggi(pattern):
    righe = []
    for f in sorted(glob.glob(os.path.join(CSVD, pattern))):
        righe += list(csv.DictReader(open(f, encoding='utf-8-sig')))
    return righe

def macro(c):
    m = c.split(' -> ')[0].strip()
    if m.startswith('APPALTI'): return 'APPALTI PUBBLICI'
    if m in ('COMMERCIO, ARTIGIANATO', 'COMMERCIO E ARTIGIANATO'): return 'COMMERCIO E ARTIGIANATO'
    return m

ANNI = list(range(2017, 2027))
# ---------- ricorsi per mese e materia ----------
cl = leggi('milano_pervenuti-per-classificazione__*.csv')
mesi = collections.Counter(); ins_mesi = collections.Counter()
mat = collections.defaultdict(collections.Counter)
ins_sub = collections.Counter()
for r in cl:
    m = r['ANNO_DEPOSITO']; n = int(r['NUMERO_RICORSI_PERVENUTI'])
    mm = '%s-%s' % (m[:4], m[4:6]); mesi[mm] += n
    k = macro(r['CLASSIFICAZIONE_RICORSO'])
    mat[k][int(m[:4])] += n
    if k == 'INSEGNANTI': ins_mesi[mm] += n; ins_sub[(m[:4], r['CLASSIFICAZIONE_RICORSO'].split(' -> ')[1])] += n
ultimo = max(mesi)
anni = {}
for a in ANNI:
    tot = sum(v for k, v in mesi.items() if k.startswith(str(a)))
    ins = sum(v for k, v in ins_mesi.items() if k.startswith(str(a)))
    anni[str(a)] = {'tot': tot, 'ins': ins, 'mesi': sum(1 for k in mesi if k.startswith(str(a)))}
materie = []
for k, c in sorted(mat.items(), key=lambda kv: -sum(kv[1].values())):
    materie.append({'k': k, 'anni': [c.get(a, 0) for a in ANNI], 'tot': sum(c.values())})
# ---------- pendenti ----------
pen = {}
for r in leggi('milano_pendenti-per-periodo__*.csv'):
    m = r['ANNO_MESE_RIFERIMENTO']; pen['%s-%s' % (m[:4], m[4:6])] = int(r['NUMERO_RICORSI_PENDENTI'])
# ---------- appalti: un ricorso puo' avere piu' righe (lotti): si conta il numero di ricorso ----------
ap = leggi('milano_pervenuti-in-materia-d-appalto__*.csv')
per = collections.defaultdict(list)
for r in ap: per[r['NUMERO_RICORSO']].append(r)

def chiave(nome):
    return re.sub(r'[^A-Z0-9]', '', nome.upper())
CANON = [  # (parte della chiave, nome da mostrare, categoria)
    ('INNOVAZIONEEGLIACQUISTI', 'ARIA, la centrale acquisti della Regione', 'Regione'),
    ('ALER', 'ALER Milano (case popolari)', 'Case popolari'),
    ('COMUNEDIMILANO', 'Comune di Milano', 'Comuni'),
    ('NIGUARDA', 'Ospedale Niguarda', 'Sanità'),
    ('SETTELAGHI', 'ASST dei Sette Laghi (Varese)', 'Sanità'),
    ('VALTELLINA', 'ASST Valtellina e Alto Lario', 'Sanità'),
    ('TRASPORTIMILANESI', 'ATM', 'Trasporti'),
    ('POLITECNICODIMILANO', 'Politecnico di Milano', 'Università'),
    ('AMMINISTRAZIONEPENITENZIARIA', 'Amministrazione penitenziaria', 'Stato'),
    ('MMSPA', 'MM (acqua e case)', 'Comuni'),
    ('MILANORISTORAZIONE', 'Milano Ristorazione', 'Comuni'),
    ('TRENORD', 'Trenord', 'Trasporti'),
    ('FERROVIENORD', 'FerrovieNord', 'Trasporti'),
    ('FATEBENEFRATELLISACCO', 'ASST Fatebenefratelli Sacco', 'Sanità'),
    ('ANASSPA', 'Anas', 'Trasporti'),
    ('RHODENSE', 'ASST Rhodense', 'Sanità'),
    ('COMUNEDIMONZA', 'Comune di Monza', 'Comuni'),
    ('POLICLINICO', 'Policlinico di Milano', 'Sanità'),
    ('UNIVERSITADEGLISTUDIDIMILANO', 'Università Statale', 'Università'),
    ('VALLEOLONA', 'ASST Valle Olona', 'Sanità'),
    ('MILANOSERRAVALLE', 'Milano Serravalle', 'Trasporti'),
    ('ESERCIZIAEROPORTUALI', 'SEA (aeroporti)', 'Trasporti'),
]
def canon(nome):
    k = chiave(nome)
    for p, n, c in CANON:
        if p in k: return n, c
    cat = 'Altri'
    if k.startswith('ASST') or 'AZIENDASOCIO' in k or 'OSPEDAL' in k or 'IRCCS' in k or k.startswith('ATS') or 'AZIENDASANITARIA' in k: cat = 'Sanità'
    elif k.startswith('COMUNEDI') or 'COMUNEDI' in k: cat = 'Comuni'
    elif 'UNIVERSIT' in k or 'POLITECNIC' in k: cat = 'Università'
    elif 'PROVINCIA' in k or 'REGIONE' in k or 'CITTAMETROPOLITANA' in k: cat = 'Regione'
    elif 'MINISTERO' in k or 'AGENZIA' in k or 'INPS' in k or 'PREFETTURA' in k: cat = 'Stato'
    return nome.title(), cat

enti = collections.Counter(); enti_cat = {}
cat_n = collections.Counter(); n_con_ente = 0
anni_file = collections.Counter(); importi = []; tipo = collections.Counter(); luogo = collections.Counter(); prov = collections.Counter()
for num, v in per.items():
    anni_file[v[0]['DATA_DEPOSITO_RICORSO'][:4]] += 1
    nomi = {canon(x['DENOMINAZIONE_AMMINISTRAZIONE_APPALTANTE']) for x in v if x['DENOMINAZIONE_AMMINISTRAZIONE_APPALTANTE']}
    if nomi: n_con_ente += 1
    for n, c in nomi:
        enti[n] += 1; enti_cat[n] = c; cat_n[c] += 1
    # importo: il piu' grande tra le gare del ricorso (lotti ripetuti non si sommano)
    imps = [float(x['IMPORTO_COMPLESSIVO_GARA']) for x in v if x['IMPORTO_COMPLESSIVO_GARA']]
    if imps: importi.append(max(imps))
    t = {x['CLASSIFICAZIONE_RICORSO'].split(' -> ')[1] if ' -> ' in x['CLASSIFICAZIONE_RICORSO'] else 'ALTRO' for x in v}
    # un ricorso conta una volta nel tipo; se ha piu' tipi prende il primo in ordine alfabetico (raro)
    tipo[sorted(t)[0]] += 1
    lu = {x['LUOGO_ISTAT'] for x in v if x['LUOGO_ISTAT']}
    for l in lu: luogo[l] += 1
    for p in {x['PROVINCIA'] for x in v if x['PROVINCIA']}: prov[p] += 1
classi = [('meno di 100.000 €', 0, 1e5), ('da 100.000 a 1 milione', 1e5, 1e6), ('da 1 a 10 milioni', 1e6, 1e7), ('da 10 a 100 milioni', 1e7, 1e8), ('oltre 100 milioni', 1e8, 1e18)]
imp_cl = [{'n': n, 'v': sum(1 for x in importi if a <= x < b)} for n, a, b in classi]
appalti = {
    'ricorsi_file': len(per), 'righe_file': len(ap), 'con_ente': n_con_ente, 'con_importo': len(importi),
    'anni_file': {k: anni_file[k] for k in sorted(anni_file)},
    'anni_classif': {str(a): sum(c[a] for k, c in mat.items() if k == 'APPALTI PUBBLICI') if False else mat['APPALTI PUBBLICI'].get(a, 0) for a in ANNI},
    'enti': [{'n': n, 'v': v, 'c': enti_cat[n]} for n, v in enti.most_common(40)],
    'cat': [{'c': c, 'v': v} for c, v in cat_n.most_common()],
    'importi': imp_cl, 'mediana': sorted(importi)[len(importi) // 2] if importi else None,
    'tipo': dict(tipo.most_common()), 'luogo': dict(luogo), 'province': dict(prov.most_common()),
    'importo_max': max(importi) if importi else None,
}

# ---------- nomi leggibili delle materie ----------
NOMI = {
 'STRANIERI': 'Stranieri (permessi e visti)', 'INSEGNANTI': 'Insegnanti', 'EDILIZIA': 'Edilizia', 'APPALTI PUBBLICI': 'Appalti pubblici',
 'AUTORITÀ AMM.VE INDIPENDENTI ED AUT. EQUIPARATE': 'Autorità dell’energia, reti e ambiente', 'SANITÀ PUBBLICA': 'Sanità',
 'ESECUZIONE DEL GIUDICATO': 'Esecuzione di sentenze', 'ACCESSO AI DOCUMENTI': 'Accesso ai documenti', 'URBANISTICA': 'Urbanistica',
 'SILENZIO DELLA PUBBLICA AMMINISTRAZIONE': 'Silenzio dell’amministrazione', 'PUBBLICO IMPIEGO': 'Pubblico impiego',
 'ISTRUZIONE PUBBLICA': 'Scuola (istruzione pubblica)', 'SICUREZZA PUBBLICA': 'Sicurezza pubblica', 'ARMI': 'Armi', 'AMBIENTE': 'Ambiente',
 'AVVOCATI LIBERO FORO': 'Avvocati (esami e albo)', 'EDILIZIA ECONOMICA E POPOLARE (O RESIDENZIALE PUBBLICA)': 'Case popolari',
 'UNIVERSITÀ': 'Università', 'AUTORIZZAZIONI E CONCESSIONI': 'Autorizzazioni e concessioni', 'DEMANIO E PATRIMONIO': 'Demanio e patrimonio',
 'SERVIZI PUBBLICI': 'Servizi pubblici', 'COMMERCIO E ARTIGIANATO': 'Commercio e artigianato', 'POLIZIA DI STATO': 'Polizia di Stato',
 'CARABINIERI': 'Carabinieri', 'COMUNE E PROVINCIA': 'Comuni e province', 'MILITARI': 'Militari', 'CONCORSI': 'Concorsi',
 'INFORMATIVA ANTIMAFIA': 'Informative antimafia', 'NON ASSEGNATA': 'Non classificati', 'PROFESSIONI E MESTIERI': 'Professioni e mestieri',
 'GUARDIA DI FINANZA': 'Guardia di Finanza', 'POLIZIA PENITENZIARIA': 'Polizia penitenziaria', 'INQUINAMENTO': 'Inquinamento', 'INDUSTRIA': 'Industria',
 'PATENTE DI GUIDA': 'Patente di guida',
}
for m in materie:
    m['n'] = NOMI.get(m['k'], m['k'].capitalize())
    pos = [a for a, v in zip(ANNI, m['anni']) if v > 0]
    m['da'] = pos[0] if pos else None; m['a'] = pos[-1] if pos else None
# quota di "Autorità indipendenti" che e' ARERA (per dire "soprattutto energia")
tot_aut = sum(int(r['NUMERO_RICORSI_PERVENUTI']) for r in cl if macro(r['CLASSIFICAZIONE_RICORSO']).startswith('AUTORITÀ'))
tot_arera = sum(int(r['NUMERO_RICORSI_PERVENUTI']) for r in cl if macro(r['CLASSIFICAZIONE_RICORSO']).startswith('AUTORITÀ') and 'ENERGIA' in r['CLASSIFICAZIONE_RICORSO'])
arera_sett22 = sum(int(r['NUMERO_RICORSI_PERVENUTI']) for r in cl if r['ANNO_DEPOSITO'] == '202209' and 'ENERGIA' in r['CLASSIFICAZIONE_RICORSO'])
print('autorita', tot_aut, tot_arera, 'sett 2022 energia', arera_sett22)

# ---------- confronto con gli altri TAR ----------
SEDI = {'tar-abruzzo-l-aquila': "L’Aquila", 'tar-abruzzo-pescara': 'Pescara', 'tar-basilicata': 'Potenza', 'tar-calabria-catanzaro': 'Catanzaro',
 'tar-calabria-reggio-calabria': 'Reggio Calabria', 'tar-campania-napoli': 'Napoli', 'tar-campania-salerno': 'Salerno', 'tar-emilia-romagna-bologna': 'Bologna',
 'tar-emilia-romagna-parma': 'Parma', 'tar-friuli-venezia-giulia': 'Trieste', 'tar-lazio-latina': 'Latina', 'tar-lazio-roma': 'Roma', 'tar-liguria': 'Genova',
 'tar-lombardia-brescia': 'Brescia', 'tar-marche': 'Ancona', 'tar-molise': 'Campobasso', 'tar-piemonte': 'Torino', 'tar-puglia-bari': 'Bari',
 'tar-puglia-lecce': 'Lecce', 'tar-sardegna': 'Cagliari', 'tar-sicilia-catania': 'Catania', 'tar-sicilia-palermo': 'Palermo', 'tar-toscana': 'Firenze',
 'tar-umbria': 'Perugia', 'tar-valle-d-aosta': 'Aosta', 'tar-veneto': 'Venezia'}
conf = {}
for f in sorted(glob.glob(os.path.join(CSVD, 'tar-*__*.csv'))):
    slug = os.path.basename(f).split('__')[0]
    c = conf.setdefault(slug, {'tot': collections.Counter(), 'ins': collections.Counter(), 'mesi': set()})
    for r in csv.DictReader(open(f, encoding='utf-8-sig')):
        a = int(r['ANNO_DEPOSITO'][:4]); n = int(r['NUMERO_RICORSI_PERVENUTI'])
        c['tot'][a] += n; c['mesi'].add(r['ANNO_DEPOSITO'])
        if macro(r['CLASSIFICAZIONE_RICORSO']) == 'INSEGNANTI': c['ins'][a] += n
confronto = [{'slug': 'tar-lombardia-milano', 'n': 'Milano', 'tot': [anni[str(a)]['tot'] for a in ANNI], 'ins': [anni[str(a)]['ins'] for a in ANNI], 'ultimo': ultimo}]
for slug, c in sorted(conf.items()):
    confronto.append({'slug': slug, 'n': SEDI.get(slug, slug), 'tot': [c['tot'].get(a, 0) for a in ANNI], 'ins': [c['ins'].get(a, 0) for a in ANNI], 'ultimo': max(c['mesi'])})
print('confronto: %d sedi' % len(confronto))

RELAZIONE = {
    'url': 'https://www.giustizia-amministrativa.it/documents/20142/54884/Tar+Milano_Relazione+inaugurazione+anno+giudiziario+2026+Presidente+Marco+Buricelli.pdf/11cf8abb-65e7-7e97-0ec5-019ae6f85c38?t=1773662179295',
    'pagine': '13-16 e 75 del file', 'cd2024': 392, 'cd2025': 2364, 'cd2026': 438, 'netto2024': 3062, 'netto2025': 2914, 'pend2024': 5760,
    'nota': 'Numeri letti a mano dalla relazione del presidente (tabella a pag. 75 e testo a pag. 13-16); dati rilevati al 3/3/2026.'}
appalti['n_enti'] = len(enti)
out = {
    'scarico': datetime.date.today().isoformat(), 'ultimo_mese': ultimo,
    'mesi': dict(sorted(mesi.items())), 'ins_mesi': dict(sorted(ins_mesi.items())), 'anni': anni,
    'materie': materie, 'ins_sub': {'%s|%s' % k: v for k, v in sorted(ins_sub.items())},
    'arera_sett22': arera_sett22,
    'relazione': RELAZIONE,
    'pendenti': dict(sorted(pen.items())), 'appalti': appalti, 'confronto': confronto,
}
# tabella per chi vuole scaricarla: mese, materia, ricorsi (punto e virgola)
mm_mat = collections.Counter()
for r in cl:
    m = r['ANNO_DEPOSITO']; mm_mat[('%s-%s' % (m[:4], m[4:6]), macro(r['CLASSIFICAZIONE_RICORSO']))] += int(r['NUMERO_RICORSI_PERVENUTI'])
with open(os.path.join(OUT, 'ricorsi_mese_materia.csv'), 'w', encoding='utf-8', newline='') as f:
    w = csv.writer(f, delimiter=';'); w.writerow(['mese', 'materia', 'ricorsi'])
    for (m, k), n in sorted(mm_mat.items()): w.writerow([m, NOMI.get(k, k.capitalize()), n])
json.dump(out, open(os.path.join(OUT, 'tar.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print('ultimo mese', ultimo, 'tot', {a: anni[a]['tot'] for a in anni})
print('appalti: ricorsi', len(per), 'righe', len(ap), 'con ente', n_con_ente, 'con importo', len(importi))
print(enti.most_common(20)); print(cat_n); print(imp_cl); print(prov.most_common(8))
print([ (m['k'],m['tot']) for m in materie[:35]])
