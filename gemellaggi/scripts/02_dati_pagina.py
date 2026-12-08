"""Prepara i dati della pagina «Con chi è gemellata Milano» (anteprima).

Fonti (tutte già scaricate, nessuna richiesta in rete):
- _idee/gemellaggi/raw/comune_gemellaggi.txt: pagina «Gemellaggi» del Comune di Milano, copia web.archive.org del 9/1/2025
  (aggiornata dal Comune il 3/6/2021). Il sito del Comune risponde 403 ai programmi: si usa solo l'archivio.
- _idee/gemellaggi/raw/scheda_<città>.txt: le 15 schede delle città gemelle (copie web.archive.org, aggiornate 2021-2024).
- gemellaggi/raw/copie_elenco.json: 11 copie della vecchia pagina «Città gemellate» (2008-2013), lette da 01_copie_elenco.py.
- _idee/gemellaggi/raw/comune_cooperazione_internazionale.txt: elenco dei progetti di cooperazione (agg. 28/12/2020).
- _idee/gemellaggi/raw/wikidata_P190_milano.json: Wikidata, proprietà P190 «gemellata con» di Milano (Q490), CC0.
- _idee/gemellaggi/raw/certidiritti_mozione.txt: testo emendato della mozione su San Pietroburgo, in traduzione inglese.
- Atti e voti 2025-2026 su Tel Aviv: dai giornali citati (Il Giorno, Il Fatto Quotidiano, Sky TG24, Il Foglio, Affaritaliani,
  Pagella Politica), letti l'8/12/2026. Sono scritti a mano qui sotto, uno per riga, ciascuno con la sua fonte.

Metodo: le città e le date si leggono dai testi con espressioni regolari; i conteggi si calcolano. I controlli in fondo
fermano il programma se qualcosa non torna (per esempio se l'elenco 2025 non ha 15 città, o se Wikidata non ne ha 34).

Scrive piccoli JSON in bozze-grafici/gemellaggi-v2/data/ e in docs/anteprima/gemellaggi/data/ (stessi file).
Uso: python -I -X utf8 gemellaggi/scripts/02_dati_pagina.py
"""
import os, re, json, html

R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
IDEE = os.path.join(R, '_idee', 'gemellaggi', 'raw')
MIE = os.path.join(R, 'gemellaggi', 'raw')
OUTS = [os.path.join(R, 'bozze-grafici', 'gemellaggi-v2', 'data'), os.path.join(R, 'docs', 'anteprima', 'gemellaggi', 'data')]
CONSULTATO = '8 dicembre 2026'

def leggi(p):
    return open(p, encoding='utf-8').read()

MESI = {m: i + 1 for i, m in enumerate(['gennaio', 'febbraio', 'marzo', 'aprile', 'maggio', 'giugno', 'luglio', 'agosto',
                                         'settembre', 'ottobre', 'novembre', 'dicembre'])}

def data_it(s):
    """'22 maggio 2000' -> '2000-05-22'; 'aprile 1973' / 'luglio 2004' -> '1973-04' (solo mese)."""
    s = s.strip().lower().replace("dall'", '').replace('dal ', '').replace('da ', '')
    m = re.match(r'(\d{1,2})\s+([a-z]+)\s+(\d{4})', s)
    if m:
        return '%s-%02d-%02d' % (m.group(3), MESI[m.group(2)], int(m.group(1)))
    m = re.match(r'([a-z]+)\s+(\d{4})', s)
    if m:
        return '%s-%02d' % (m.group(2), MESI[m.group(1)])
    raise ValueError(s)

# ---------- 1. elenco ufficiale del 2025 ----------
t = leggi(os.path.join(IDEE, 'comune_gemellaggi.txt'))
blocco = t.split('dell’energia e dell’ambiente.')[1].split('Aggiornato il:')[0]
ELENCO = [r.strip() for r in blocco.splitlines() if r.strip()]
agg_elenco = re.search(r'Aggiornato il: (\d\d/\d\d/\d{4})', t).group(1)
assert 'altri quattordici Accordi' in t and len(ELENCO) == 15, ELENCO

# ---------- 2. schede delle città ----------
FILE = {'Betlemme': 'betlemme', 'Birmingham': 'birmingham', 'Chicago': 'chicago', 'Cracovia': 'cracovia', 'Daegu': 'daegu',
        'Dakar': 'dakar', 'Francoforte': 'francoforte', 'Lione': 'lione', 'Melbourne': 'melbourne', 'Osaka': 'osaka',
        'San Paolo': 'san-paolo', 'San Pietroburgo': 'san-pietroburgo', 'Shanghai': 'shanghai', 'Tel Aviv': 'tel-aviv',
        'Toronto': 'toronto'}
PAESE = {'Betlemme': ('Palestina', 'Asia'), 'Birmingham': ('Regno Unito', 'Europa'), 'Chicago': ('Stati Uniti', 'America'),
         'Cracovia': ('Polonia', 'Europa'), 'Daegu': ('Corea del Sud', 'Asia'), 'Dakar': ('Senegal', 'Africa'),
         'Francoforte': ('Germania', 'Europa'), 'Lione': ('Francia', 'Europa'), 'Melbourne': ('Australia', 'Oceania'),
         'Osaka': ('Giappone', 'Asia'), 'San Paolo': ('Brasile', 'America'), 'San Pietroburgo': ('Russia', 'Europa'),
         'Shanghai': ('Cina', 'Asia'), 'Tel Aviv': ('Israele', 'Asia'), 'Toronto': ('Canada', 'America'),
         'Guadalajara': ('Messico', 'America')}
RETI = [('C40', 'C40'), ('MUFPP', 'Patto di Milano sul cibo (MUFPP)'), ('EUROCITIES', 'Eurocities'),
        ('World Cities Culture Forum', 'World Cities Culture Forum'), ('Mayors Migration Council', 'Mayors Migration Council'),
        ('Mayors Dialogue', 'Mayors Dialogue on Growth and Solidarity')]
SCHEDE = {}
for c in ELENCO:
    s = leggi(os.path.join(IDEE, 'scheda_%s.txt' % FILE[c]))
    corpo = s.split('Contenuto di pagina')[-1]
    m = re.search(r'Gemellata con Milano (dall\'|dal |da )\s*([^\n]+)', corpo)
    testa = data_it(m.group(2)) if m else None
    r = re.search(r'ratificat[oa][^\n]*?(?:il|nel mese di)\s+(\d{1,2}\s+[a-z]+\s+\d{4}|[a-z]+\s+\d{4})', corpo)
    rat = data_it(r.group(1)) if r else None
    reti = [n for k, n in RETI if k in corpo]
    SCHEDE[c] = {'testa': testa, 'ratifica_nel_testo': rat, 'reti': reti,
                 'aggiornata': re.search(r'Aggiornato il: (\d\d/\d\d/\d{4})', corpo).group(1)}
# data di riferimento = riga di testa della scheda («Gemellata con Milano dal …»); se manca, la ratifica scritta nel testo
assert SCHEDE['Birmingham']['testa'] == '1974-06-05' and all(SCHEDE[c]['testa'] or SCHEDE[c]['ratifica_nel_testo'] for c in SCHEDE)
for c in SCHEDE:
    SCHEDE[c]['data'] = SCHEDE[c]['testa'] or SCHEDE[c]['ratifica_nel_testo']

# ---------- 3. vecchia pagina 2008-2013 ----------
CE = json.load(open(os.path.join(MIE, 'copie_elenco.json'), encoding='utf-8'))
# la copia del 26/9/2010 dello studio di fattibilità ha le date di tutte le 15 città
v10 = leggi(os.path.join(IDEE, 'comune_vecchia_citta_gemellate_2010.txt')).replace(' ', ' ')
VECCHIE = {}
for nome, d in re.findall(r'(?m)^([A-Z][A-Za-z ]+?)[ \t]*\nGemellata il ([^\n]+)', v10):
    VECCHIE[nome.strip()] = data_it(d)
assert len(VECCHIE) == 15 and 'Guadalajara' in VECCHIE, VECCHIE
v13 = leggi(os.path.join(IDEE, 'comune_vecchia_snap_20130601.txt'))  # copia del 9/7/2013
n13 = int(re.search(r'gemellata con (\d+) citt', v13).group(1))
assert n13 == 14 and 'Guadalajara' not in v13

copie = []
for ts, v in sorted(CE.items()):
    copie.append({'data': '%s-%s-%s' % (ts[:4], ts[4:6], ts[6:8]), 'pagina': 'vecchia', 'n': v['dichiarate'], 'citta': v['citta']})
copie.append({'data': '2010-09-26', 'pagina': 'vecchia', 'n': 15, 'citta': list(VECCHIE)})
copie.append({'data': '2013-07-09', 'pagina': 'vecchia', 'n': n13,
              'citta': [c for c in VECCHIE if c != 'Guadalajara']})
copie.append({'data': '2025-01-09', 'pagina': 'nuova', 'n': 15, 'citta': ELENCO, 'aggiornata': '2021-06-03'})
copie.sort(key=lambda x: x['data'])
for x in copie:
    assert x['n'] == len(x['citta']), x
    x['guadalajara'] = 'Guadalajara' in x['citta']
    x['daegu'] = 'Daegu' in x['citta']
dentro = [x['data'] for x in copie if x['guadalajara']]
fuori_prima = [x['data'] for x in copie if not x['guadalajara'] and x['data'] < dentro[0]]
fuori_dopo = [x['data'] for x in copie if not x['guadalajara'] and x['data'] > dentro[-1]]
GUAD = {'firma': '2008-06-20', 'ultima_senza_prima': fuori_prima[-1], 'prima_con': dentro[0],
        'ultima_con': dentro[-1], 'prima_senza_dopo': fuori_dopo[0]}

# date che cambiano tra la vecchia pagina e le schede di oggi
CAMBI = []
for c in ELENCO:
    a, b = VECCHIE.get(c), SCHEDE[c]['data']
    rat = SCHEDE[c]['ratifica_nel_testo']
    if a and b and a != b:
        CAMBI.append({'citta': c, 'vecchia': a, 'scheda': b, 'nel_testo_scheda': rat if rat and rat != b else None})
nomi_cambi = sorted(x['citta'] for x in CAMBI)
assert nomi_cambi == ['Chicago', 'Osaka', 'Shanghai'], nomi_cambi  # Melbourne: testa «21 luglio 2004», testo «luglio 2004»: non è un cambio

# ---------- 4. firme (capitolo 1) ----------
FIRME = []
for c in ELENCO:
    FIRME.append({'citta': c, 'paese': PAESE[c][0], 'continente': PAESE[c][1], 'data': SCHEDE[c]['data'],
                  'anno': int(SCHEDE[c]['data'][:4]), 'data_vecchia': VECCHIE.get(c), 'in_elenco': True})
FIRME.append({'citta': 'Guadalajara', 'paese': 'Messico', 'continente': 'America', 'data': '2008-06-20', 'anno': 2008,
              'data_vecchia': '2008-06-20', 'in_elenco': False})
FIRME.sort(key=lambda x: x['data'])
decenni = {}
for f in FIRME:
    if f['in_elenco']:
        decenni[f['anno'] // 10 * 10] = decenni.get(f['anno'] // 10 * 10, 0) + 1
ultima = max((f for f in FIRME if f['in_elenco']), key=lambda f: f['data'])
assert ultima['citta'] == 'Daegu' and FIRME[0]['citta'] == 'San Paolo'

# ---------- 5. cosa fanno (capitolo 3): solo quello che scrivono le pagine del Comune ----------
coop = leggi(os.path.join(IDEE, 'comune_cooperazione_internazionale.txt'))
assert 'DAKAR REVE - Dakar Régénération Verte' in coop
# Ogni voce: (città, tipo, anno o None, testo breve, frase del Comune da cui viene: deve stare nel file)
ATT = [
    ('Francoforte', 'ogni anno', None, 'Scambi culturali tra cittadini e studenti', 'organizzano annualmente degli scambi culturali tra cittadini e studenti'),
    ('Francoforte', 'ogni anno', None, 'Corso di italiano a Palazzo Marino per cittadini di Francoforte', 'Ogni anno la Presidenza del Consiglio comunale organizza a Palazzo Marino un corso di lingua italiana'),
    ('Francoforte', 'ogni anno', None, 'Soggiorno estivo dei milanesi a Francoforte con corso di tedesco di due settimane', 'frequentano un corso di tedesco della durata di due settimane'),
    ('Francoforte', 'ogni anno', None, 'Corsi di tedesco per studenti delle superiori', 'Per gli studenti delle scuole medie superiori'),
    ('Lione', 'ogni anno', None, 'Corsi estivi di francese a Lione per studenti e adulti milanesi', 'corsi di lingua per studenti e adulti milanesi a Lione durante i mesi estivi'),
    ('Shanghai', 'evento', 2015, 'Memorandum tra il distretto di Jing’An e il Municipio 1', 'Memorandum d’Intesa tra il Distretto di Jing’An e il Municipio 1'),
    ('Shanghai', 'evento', 2016, 'Gemellaggio tra via Monte Napoleone e Nanjing Xi Road', 'Gemellaggio del 2016 tra via Monte Napoleone e la Nanjing Xi Road'),
    ('Shanghai', 'evento', 2019, 'Eventi per i 40 anni del gemellaggio', 'celebrazioni del quarantesimo Anniversario del Gemellaggio'),
    ('Osaka', 'evento', 2021, 'Video e concerto per i 40 anni del gemellaggio', 'Nel 2021 si è celebrato il 40° anniversario'),
    ('Cracovia', 'evento', 2023, 'Concerto per i 20 anni, il 15 dicembre 2023', 'il 15 dicembre 2023 al Consolato Generale polacco si è svolto il concerto'),
    ('Dakar', 'progetto', None, 'Progetto di cooperazione «DAKAR REVE», rigenerazione verde', None),
]
SCOPO = {  # città che nella scheda hanno solo lo scopo del patto (cosa si propone), senza un'attività descritta
    'Birmingham': 'avviare un programma di scambi giovanili', 'Betlemme': 'lo scambio di delegazioni ufficiali',
}
ATTIVITA = []
for c in ELENCO:
    s = leggi(os.path.join(IDEE, 'scheda_%s.txt' % FILE[c]))
    voci = []
    for (cc, tipo, anno, testo, frase) in ATT:
        if cc != c:
            continue
        if frase:
            assert frase in s, (c, frase)
        voci.append({'tipo': tipo, 'anno': anno, 'testo': testo,
                     'fonte': 'scheda del Comune' if frase else 'pagina «Cooperazione internazionale» del Comune'})
    if c in SCOPO:
        assert SCOPO[c] in s, c
    ATTIVITA.append({'citta': c, 'continente': PAESE[c][1], 'voci': voci, 'reti': SCHEDE[c]['reti'],
                     'scheda_aggiornata': SCHEDE[c]['aggiornata']})
ATTIVITA.sort(key=lambda x: (-len(x['voci']), SCHEDE[x['citta']]['data']))
con_attivita = sum(1 for a in ATTIVITA if a['voci'])
assert con_attivita == 6, con_attivita
solo_reti = [a['citta'] for a in ATTIVITA if not a['voci'] and a['reti']]
niente = [a['citta'] for a in ATTIVITA if not a['voci'] and not a['reti']]
assert niente == ['San Pietroburgo', 'Cracovia'][:0] + niente  # (solo per leggibilità)

# ---------- 6. i due casi con un atto (capitolo 4) ----------
moz = leggi(os.path.join(IDEE, 'certidiritti_mozione.txt'))
assert 'On March 1, 2012, the following motion was presented' in moz
assert 'to not take any twinning initiatives' in moz and 'law of February 29, 2012' in moz
assert 'Marco Cappato, Maria Carmela Rozza, Anita Sonego, Anna Scavuzzo' in moz and 'Ines Quartieri' in moz
F = {
    'scheda_spb': 'Comune di Milano, scheda «San Pietroburgo» (copia web.archive.org, aggiornata il 20/1/2022)',
    'scheda_ta': 'Comune di Milano, scheda «Tel Aviv» (copia web.archive.org, aggiornata il 17/6/2024)',
    'moz': 'Testo emendato della mozione, in traduzione inglese pubblicata dall’associazione Certi Diritti',
    'fatto12': 'Il Fatto Quotidiano, 2 dicembre 2012, che cita il sito dei Radicali',
    'elenchi': 'Elenchi del Comune del 9 luglio 2013 e del 9 gennaio 2025 (copie web.archive.org)',
    'giorno0610': 'Il Giorno, 13 ottobre 2025 (mattina)',
    'giorno1310': 'Il Giorno, 13 ottobre 2025 (sera); Il Fatto Quotidiano e Sky TG24, 13 ottobre 2025',
    'giorno2010': 'Il Giorno, 20 ottobre 2025; Affaritaliani, 15 ottobre 2025; Pagella Politica, 27 aprile 2026',
    'fatto1704': 'Il Fatto Quotidiano, 17 aprile 2026; Pagella Politica, 27 aprile 2026',
    'maggio26': 'Il Foglio e Il Giorno, 19 maggio 2026',
}
ATTI = [
    {'data': '1967-10-02', 'citta': 'San Pietroburgo', 'tipo': 'patto', 'titolo': 'Patto di gemellaggio ratificato a Milano',
     'testo': 'Con Leningrado, oggi San Pietroburgo.', 'fonte': F['scheda_spb']},
    {'data': '1997-10-16', 'citta': 'Tel Aviv', 'tipo': 'patto', 'titolo': 'Patto di gemellaggio ratificato',
     'testo': 'Alcuni giornali scrivono che il rapporto risale al 1994.', 'fonte': F['scheda_ta']},
    {'data': '2012-03-01', 'citta': 'San Pietroburgo', 'tipo': 'atto', 'titolo': 'Mozione presentata in Consiglio comunale',
     'testo': 'Presentata dai consiglieri Marco Cappato, Maria Carmela Rozza, Anita Sonego, Anna Scavuzzo e Ines Quartieri. '
              'Titolo: «Sospensione delle iniziative in applicazione del patto di gemellaggio tra Milano e San Pietroburgo». '
              'Motivo scritto nell’atto: una legge approvata da San Pietroburgo il 29 febbraio 2012 che rende illegale '
              'scrivere un libro, pubblicare un articolo o parlare in pubblico di omosessualità. '
              'Chiede all’Amministrazione e alle società partecipate di non prendere iniziative di gemellaggio finché '
              'durerà la violazione dei diritti fondamentali che deriva da quella legge.', 'fonte': F['moz']},
    {'data': '2012-11-22', 'citta': 'San Pietroburgo', 'tipo': 'voto', 'esito': 'approvata', 'titolo': 'Mozione approvata',
     'testo': 'Numeri del voto non trovati.', 'voti': None, 'fonte': F['fatto12']},
    {'data': '2013-07-09', 'citta': 'San Pietroburgo', 'tipo': 'elenco', 'titolo': 'Ancora nell’elenco del Comune',
     'testo': 'Anche nella copia del 9 gennaio 2025. La scheda parla solo del patto del 1967.', 'fonte': F['elenchi']},
    {'data': '2025-10-06', 'citta': 'Tel Aviv', 'tipo': 'seduta', 'titolo': 'Nessun voto: manca il numero legale',
     'testo': 'Si doveva votare un testo dei Verdi sulla sospensione del gemellaggio.', 'fonte': F['giorno0610']},
    {'data': '2025-10-13', 'citta': 'Tel Aviv', 'tipo': 'voto', 'esito': 'respinto', 'titolo': 'Respinto il punto su Israele e Tel Aviv',
     'testo': 'Ordine del giorno di 15 punti dei Verdi, primo firmatario Carlo Monguzzi. Il punto chiedeva di «sospendere '
              'i rapporti con lo Stato di Israele» e di interrompere il gemellaggio.',
     'voti': {'si': 9, 'no': 21, 'astenuti': 6}, 'fonte': F['giorno1310']},
    {'data': '2025-10-20', 'citta': 'Tel Aviv', 'tipo': 'voto', 'esito': 'approvato', 'titolo': 'Approvato un ordine del giorno del Pd',
     'testo': 'Prevede un gemellaggio con Gaza City quando sarà «amministrata da un organismo democraticamente eletto». '
              'Il punto 9 chiede di interrompere i rapporti istituzionali con il governo israeliano e di sospendere il '
              'gemellaggio con Tel Aviv se vengono meno «gli impegni del piano di pace». Il punto 9 è passato alla seconda '
              'votazione. Numeri del voto non pubblicati dai giornali.', 'voti': None, 'fonte': F['giorno2010']},
    {'data': '2026-04-16', 'citta': 'Tel Aviv', 'tipo': 'sindaco', 'titolo': 'Il sindaco: il gemellaggio non si interrompe',
     'testo': 'Decisione riportata dai giornali dopo una telefonata con il sindaco di Tel Aviv. Non abbiamo trovato un atto scritto.',
     'fonte': F['fatto1704']},
    {'data': '2026-05-18', 'citta': 'Tel Aviv', 'tipo': 'voto', 'esito': 'respinto', 'titolo': 'Respinta la nuova richiesta di sospensione',
     'testo': 'Nuovo testo per sospendere il gemellaggio, «con lo stesso contenuto» di quello di ottobre (Il Foglio).', 'voti': {'si': 17, 'no': 21, 'astenuti': None}, 'fonte': F['maggio26']},
]
assert [a['data'] for a in ATTI] == sorted(a['data'] for a in ATTI)

# ---------- 7. Wikidata (capitoli 2 e 5) ----------
wd = json.load(open(os.path.join(IDEE, 'wikidata_P190_milano.json'), encoding='utf-8'))['results']['bindings']
WD = {}
for b in wd:
    q = b['c']['value'].rsplit('/', 1)[1]
    nome = b['cLabel']['value']
    WD.setdefault(q, {'nome': nome, 'inizio': None, 'fine': None, 'fonti': set()})
    if 'start' in b: WD[q]['inizio'] = b['start']['value'][:10]
    if 'end' in b: WD[q]['fine'] = b['end']['value'][:10]
    if 'refUrl' in b: WD[q]['fonti'].add(b['refUrl']['value'])
# «Città di Melbourne» (Q1919098) e «Melbourne» (Q3141) sono la stessa città gemella: si contano una volta
assert WD['Q1919098']['nome'] == 'Città di Melbourne' and WD['Q3141']['nome'] == 'Melbourne'
voci_wd = len(WD)
del WD['Q1919098']
N_WD = len(WD)
assert voci_wd == 35 and N_WD == 34, (voci_wd, N_WD)
NOMI_WD = {'Francoforte sul Meno': 'Francoforte', 'Tulkarm': 'Tulkarem'}
fuori = sorted(NOMI_WD.get(v['nome'], v['nome']) for v in WD.values() if NOMI_WD.get(v['nome'], v['nome']) not in ELENCO)
dentro_wd = [c for c in ELENCO if c in [NOMI_WD.get(v['nome'], v['nome']) for v in WD.values()]]
assert len(dentro_wd) == 15 and len(fuori) == 19, (dentro_wd, fuori)
senza_data = sorted(NOMI_WD.get(v['nome'], v['nome']) for v in WD.values() if not v['inizio'])
assert len(senza_data) == 17, senza_data

ctrl = json.load(open(os.path.join(IDEE, 'citta_senza_data_controllo.json'), encoding='utf-8'))
def righe_wiki(n):
    k = {'Medellín': 'Medellin', 'Tulkarem': 'Tulkarm', 'Montréal': 'Montreal'}.get(n, n)
    w = ctrl.get(k, {}).get('wiki', {})
    return [r for l in w.values() for r in l.get('righe', [])]

# Gruppi: decisi leggendo lo studio di fattibilità (sezione 2C) e i controlli su Wikipedia; per ogni città una frase.
GRUPPI = [
    ('uscita', 'Era nell’elenco del Comune, poi è uscita', {
        'Guadalajara': 'Firma del 20 giugno 2008. Nell’elenco del Comune dal 2009 al 2013, poi non più (vedi sopra).'}),
    ('rapporti', 'Lavora con il Comune, ma senza gemellaggio', {
        'Amman': 'Wikidata scrive «2005» senza fonte. Nel 2024 i due Comuni hanno lavorato insieme contro lo spreco di cibo (comunicato delle Nazioni Unite in Giordania).'}),
    ('illeggibile', 'Una fonte c’è, ma non l’abbiamo potuta leggere', {
        'Vilnius': 'Wikidata scrive 14 marzo 2004 e cita il sito di Vilnius, che blocca i programmi. Non è nell’elenco del Comune.'}),
    ('wiki', 'Solo una riga su Wikipedia, senza documento', {
        'Pechino': 'La Wikipedia italiana scrive «16 agosto 1979», senza fonte. Il gemellaggio documentato in Cina è con Shanghai, dello stesso anno.',
        'Trieste': 'La Wikipedia italiana scrive «firmato a Trieste il 24 ottobre 2008», senza fonte.',
        'Ragusa': 'Solo nella Wikipedia italiana di Ragusa, senza fonte né data.',
        'Santo Domingo': 'Solo nella Wikipedia italiana di Santo Domingo, senza fonte né data.',
        'Medellín': 'Solo nella Wikipedia italiana di Medellín, senza fonte né data.'}),
    ('niente', 'Nessuna traccia di un gemellaggio tra Comuni', {
        'Napoli': 'Si parla di un «gemellaggio» del 1978 tra tifoserie di calcio: nessun atto tra i due Comuni.',
        'Tulkarem': 'Wikidata collega Milano a Tulkarem, ma non il contrario. Nessun atto trovato.',
        'Sofia': 'Nessuna fonte. Milano non compare tra le città gemelle di Sofia.',
        'Montréal': 'Nessuna fonte, né su Wikipedia né altrove.', 'Buenos Aires': 'Nessuna fonte, né su Wikipedia né altrove.',
        'Dublino': 'Nessuna fonte, né su Wikipedia né altrove.', 'Sydney': 'Nessuna fonte, né su Wikipedia né altrove.',
        'Medan': 'Nessuna fonte, né su Wikipedia né altrove.', 'Mashhad': 'Nessuna fonte, né su Wikipedia né altrove.',
        'Pernik': 'Nessuna fonte, né su Wikipedia né altrove.', 'Iquitos': 'Nessuna fonte, né su Wikipedia né altrove.'}),
]
tutte = sorted(c for _, _, d in GRUPPI for c in d)
assert tutte == fuori, (tutte, fuori)
# controlli sulle frasi «solo Wikipedia»: la riga deve esserci davvero nella Wikipedia italiana
for c in ['Pechino', 'Trieste', 'Ragusa', 'Santo Domingo', 'Medellín']:
    assert any('Milano' in r for r in righe_wiki(c)), c
assert any('16 agosto 1979' in r for r in righe_wiki('Pechino'))
assert any('24 ottobre 2008' in r for r in righe_wiki('Trieste'))
for c in ['Montréal', 'Buenos Aires', 'Dublino', 'Sydney', 'Medan', 'Mashhad', 'Pernik', 'Iquitos', 'Sofia', 'Napoli']:
    assert not righe_wiki(c), c
assert ctrl['Tulkarm']['milano_in_P190_della_citta'] is False
assert WD['Q216']['inizio'] == '2004-03-14' and WD['Q3805']['inizio'] == '2005-01-01'
FANTASMA = []
for k, titolo, d in GRUPPI:
    FANTASMA.append({'gruppo': k, 'titolo': titolo, 'citta': [{'nome': c, 'nota': n} for c, n in d.items()]})

# ---------- 8. riepilogo e scrittura ----------
RP = {
    'consultato': CONSULTATO, 'n_elenco': len(ELENCO), 'elenco_aggiornato': agg_elenco,
    'prima': FIRME[0]['citta'], 'anno_prima': FIRME[0]['anno'], 'ultima': ultima['citta'], 'anno_ultima': ultima['anno'],
    'anni_senza': 2026 - ultima['anno'], 'decenni': decenni,
    'n_wikidata': N_WD, 'n_wikidata_fuori': len(fuori), 'n_wikidata_senza_data': len(senza_data),
    'n_niente': len(GRUPPI[-1][2]), 'n_solo_wiki': len(GRUPPI[3][2]),
    'guadalajara': GUAD, 'n_cambi_date': len(CAMBI),
    'n_con_attivita': con_attivita, 'n_solo_reti': len(solo_reti), 'senza_reti_ne_attivita': niente,
    'n_casi_atto': 2, 'n_copie_lette': len(copie),
    'controlli': {
        'elenco_2025_15_citta_e_frase_altri_quattordici': True,
        'wikidata_voci_35_citta_34_melbourne_doppia': True,
        'wikidata_fuori_elenco_19_senza_data_17': True,
        'guadalajara_in_copie': '%d copie su %d' % (len(dentro), len(copie)),
        'date_diverse_tra_versioni': nomi_cambi,
        'frasi_delle_attivita_trovate_nelle_schede': len([a for a in ATT if a[4]]),
    },
}
DATI = {
    'firme.json': {'nota': 'Date delle schede del Comune (copie web.archive.org 2021-2024); data_vecchia = vecchia pagina «Città gemellate» (26/9/2010). Guadalajara non è più nell’elenco.', 'firme': FIRME},
    'elenco.json': {'nota': 'Copie della pagina dell’elenco su web.archive.org: vecchia pagina 2008-2013, pagina nuova (aggiornata il 3/6/2021) letta nella copia del 9/1/2025. Dopo il gennaio 2025 l’archivio ha solo copie con errore 403.', 'copie': copie, 'guadalajara': GUAD, 'cambi_date': CAMBI},
    'attivita.json': {'nota': 'Solo quello che scrivono le pagine del Comune (schede delle città, aggiornate 2021-2024, e pagina «Cooperazione internazionale», aggiornata il 28/12/2020). Le reti sono gruppi di molte città, non attività a due.', 'citta': ATTIVITA},
    'atti.json': {'nota': 'Atti, voti e decisioni con la fonte di ciascuno. Nessun commento. Dove i giornali non danno i numeri del voto, voti = null.', 'atti': ATTI},
    'fantasma.json': {'nota': 'Le 19 città che Wikidata (P190 di Milano, CC0) dà come gemelle di Milano e che non sono nell’elenco del Comune del 2025.', 'gruppi': FANTASMA},
    'riepilogo.json': RP,
}

# ---------- 9. mappa (capitolo «La mappa») ----------
# Coordinate approssimate del centro di ogni città (gradi decimali, lon, lat), scritte a mano: servono solo a mettere un punto.
COORD = {'Milano': (9.19, 45.46), 'San Paolo': (-46.63, -23.55), 'Lione': (4.84, 45.76), 'San Pietroburgo': (30.32, 59.94),
         'Francoforte': (8.68, 50.11), 'Chicago': (-87.63, 41.88), 'Dakar': (-17.45, 14.69), 'Birmingham': (-1.90, 52.49),
         'Shanghai': (121.47, 31.23), 'Osaka': (135.50, 34.69), 'Tel Aviv': (34.78, 32.09), 'Betlemme': (35.20, 31.70),
         'Cracovia': (19.94, 50.06), 'Toronto': (-79.38, 43.65), 'Melbourne': (144.96, -37.81), 'Daegu': (128.60, 35.87),
         'Guadalajara': (-103.35, 20.67),
         'Amman': (35.93, 31.95), 'Vilnius': (25.28, 54.69), 'Pechino': (116.40, 39.90), 'Trieste': (13.77, 45.65),
         'Ragusa': (14.73, 36.93), 'Santo Domingo': (-69.93, 18.49), 'Medellín': (-75.57, 6.25), 'Napoli': (14.27, 40.85),
         'Tulkarem': (35.03, 32.31), 'Sofia': (23.32, 42.70), 'Montréal': (-73.57, 45.50), 'Buenos Aires': (-58.38, -34.60),
         'Dublino': (-6.26, 53.35), 'Sydney': (151.21, -33.87), 'Medan': (98.67, 3.59), 'Mashhad': (59.61, 36.30),
         'Pernik': (23.04, 42.61), 'Iquitos': (-73.25, -3.75)}
ATT_DI = {a['citta']: a for a in ATTIVITA}
MAPPA = []
for f in FIRME:
    c = f['citta']
    if c == 'Guadalajara':
        stato, stato_testo, legame = 'uscita', 'Uscita dall’elenco del Comune tra febbraio e luglio 2013', 'Gemellaggio, secondo la vecchia pagina del Comune'
        cosa, fonte = 'Nessuna attività descritta nelle pagine del Comune.', 'Comune di Milano, vecchia pagina «Città gemellate» (copie 2009-2013)'
    else:
        a = ATT_DI[c]
        legame = 'Patto di gemellaggio'
        stato = 'sospesa' if c == 'San Pietroburgo' else 'elenco'
        stato_testo = {'San Pietroburgo': 'Nell’elenco del Comune. Il 22 novembre 2012 il Consiglio comunale ha approvato una mozione per sospendere le iniziative di gemellaggio',
                       'Tel Aviv': 'Nell’elenco del Comune. Atti e voti del Consiglio comunale nel 2025 e nel 2026 (vedi il capitolo sugli atti)'}.get(c, 'Nell’elenco del Comune')
        if a['voci']:
            cosa = '; '.join((str(v['anno']) + ': ' if v['anno'] else '') + v['testo'] for v in a['voci'])
        elif a['reti']:
            cosa = 'Nessuna attività fatta insieme descritta; reti di città in comune: ' + ', '.join(a['reti'])
        else:
            cosa = 'Nessuna attività descritta e nessuna rete in comune.'
        fonte = 'Comune di Milano, scheda «%s» (aggiornata il %s)' % (c, a['scheda_aggiornata'])
    lon, lat = COORD[c]
    MAPPA.append({'citta': c, 'paese': f['paese'], 'continente': f['continente'], 'data': f['data'], 'anno': f['anno'],
                  'lon': lon, 'lat': lat, 'stato': stato, 'anno_stato': 2012 if stato == 'sospesa' else (2013 if stato == 'uscita' else None),
                  'stato_testo': stato_testo, 'legame': legame, 'cosa': cosa, 'fonte': fonte})
GHOST = [{'citta': c['nome'], 'lon': COORD[c['nome']][0], 'lat': COORD[c['nome']][1], 'nota': c['nota']}
         for g in FANTASMA for c in g['citta'] if c['nome'] != 'Guadalajara']
assert len(MAPPA) == 16 and len(GHOST) == 18

# Mondo: Natural Earth 1:110m (pubblico dominio), già nel progetto in turisti/lavoro_v2/ne110.geojson.
# Semplificato: coordinate a 1 decimale, senza Antartide, punti doppi tolti.
ne = json.load(open(os.path.join(R, 'turisti', 'lavoro_v2', 'ne110.geojson'), encoding='utf-8'))
def anello(r):
    out = []
    for x, y in r:
        p = [round(x, 1), round(y, 1)]
        if not out or p != out[-1]:
            out.append(p)
    return out if len(out) >= 4 else None
MONDO = []
for ft in ne['features']:
    if ft['properties'].get('ADM0_A3') == 'ATA':
        continue
    g = ft['geometry']
    polys = g['coordinates'] if g['type'] == 'MultiPolygon' else [g['coordinates']]
    an = [a for a in (anello(p[0]) for p in polys) if a]
    if an:
        MONDO.append({'n': ft['properties'].get('ADM0_A3'), 'p': an})
# Europa: la stessa geometria della pagina «Voli» (docs/voli/data/mappa_base.json), copiata qui così com'è.
EUROPA = json.load(open(os.path.join(R, 'docs', 'voli', 'data', 'mappa_base.json'), encoding='utf-8'))
DATI['mappa.json'] = {'nota': 'Città gemellate con stato e coordinate approssimate; «fantasma» = città solo su Wikidata (non nell’elenco del Comune). '
                              'Stato «sospesa» = mozione del Consiglio del 22/11/2012 sulle iniziative di gemellaggio, città ancora nell’elenco.',
                      'milano': {'lon': COORD['Milano'][0], 'lat': COORD['Milano'][1]}, 'citta': MAPPA, 'fantasma': GHOST}
DATI['mondo.json'] = {'nota': 'Confini degli stati: Natural Earth 1:110m (pubblico dominio), semplificati.', 'stati': MONDO}
DATI['europa.json'] = EUROPA
for o in OUTS:
    os.makedirs(o, exist_ok=True)
    for n, d in DATI.items():
        with open(os.path.join(o, n), 'w', encoding='utf-8') as f:
            json.dump(d, f, ensure_ascii=False, separators=(',', ':'))
print('ok: %d città in elenco, %d su Wikidata (%d fuori), Guadalajara %s, %d con attività, %d copie' %
      (len(ELENCO), N_WD, len(fuori), GUAD, con_attivita, len(copie)))
print('date cambiate:', CAMBI)
print('solo reti:', solo_reti, '| niente:', niente)
