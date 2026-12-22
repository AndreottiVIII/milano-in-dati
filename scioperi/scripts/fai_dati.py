# -*- coding: utf-8 -*-
"""fai_dati.py - i giorni di sciopero che toccano i mezzi ATM di Milano.

Fonte: Ministero delle Infrastrutture e dei Trasporti, Osservatorio sui conflitti sindacali, elenco scioperi,
https://scioperi.mit.gov.it/scioperi (scioperi/raw/scioperi.tsv, fatto da scarica.py). Il sito non dichiara una licenza:
il repo non contiene l'elenco e il sito non offre file con le date, solo conteggi.

Regola, per ogni proclamazione (stato «Effettuato» per i giorni fatti):
 A  ATM: settore «Trasporto pubblico locale» e la categoria nomina ATM e Milano (negli scioperi aerei «ATM» vuol dire
    gestione del traffico aereo: non contano).
 B  trasporto pubblico locale nazionale, escluse quelle che nominano una sola società.
 C  sciopero generale di tutti i settori, o di tutti i trasporti, o del trasporto pubblico locale con altri, nazionale,
    purché non escluda il trasporto locale o i trasporti, non lo limiti a un elenco di aziende senza ATM e non lo
    sposti ad altra data.
 Più poche correzioni a mano (MANO), lette sul testo intero della riga.
Un giorno conta una volta sola. Il giorno è quello con più ore di sciopero: uno sciopero che comincia la sera
(dalle 15 in poi: nei treni di solito alle 21) e finisce il giorno dopo conta per il giorno dopo.

Scrive:
 bozze-grafici/scioperi-v2/src/giorni.json    i giorni (serve alla casella e ai grafici, finisce dentro la pagina)
 bozze-grafici/scioperi-v2/data/conteggi.json solo conteggi (il file che si può scaricare)
 scioperi/raw/decisioni.tsv                   una riga per proclamazione, con il motivo (resta sul PC)
Uso: python -I -X utf8 scioperi/scripts/fai_dati.py"""
import csv, io, os, re, json, collections, datetime

QUI = os.path.dirname(os.path.abspath(__file__))
R0 = os.path.dirname(os.path.dirname(QUI))
RAW = os.path.join(QUI, '..', 'raw', 'scioperi.tsv')
V2 = os.path.join(R0, 'bozze-grafici', 'scioperi-v2')
AL = datetime.date(2026, 12, 22)          # giorno dello scarico
DAL = datetime.date(2014, 1, 1)
TPL = 'Trasporto pubblico locale'
G = ['lun', 'mar', 'mer', 'gio', 'ven', 'sab', 'dom']

R = list(csv.DictReader(io.open(RAW, encoding='utf-8'), delimiter='\t', quoting=csv.QUOTE_NONE))


def d(s):
    return datetime.datetime.strptime(s, '%d/%m/%Y').date()


TUTTI = re.compile(r"SCIOPERO GENERALE|SCIOPERO NAZIONALE DI SOLIDARIETA|SCIOPERO PLURISETTORIALE CATEGORIE PUBBLICHE E PRIVATE")
SOLO_ALTRO = re.compile(r"FERROVIAR|AEROPORTUAL|LOGISTICA$|RISTORAZIONE|PUBBLICA AMMINISTRAZIONE.*SANITA|APPALTATRICI|PERSONALE ADDETTO ALLA LOGISTICA")
TRASPORTI = re.compile(r"SCIOPERO GENERALE (DEI|COMPARTI) TRASPORTI|SCIOPERO NAZIONALE DEI TRASPORTI|TRASPORTI PUBBLICI E PRIVATI|TRASPORTO PUBBLICO LOCALE|\bTPL\b")
LISTA_TPL = re.compile(r"PER (IL )?TPL[^A-Z]{0,3}(SOCC|ADERISCONO)|\*TPL|TPL\(")
TPLW = re.compile(r"TRASPORTO PUBBLICO( LOCALE)?|\bTPL\b|(SETTORE|SETTORI|COMPARTO) (DEI |DEL )?TRASPORTI\b|INTERO SETTORE TRASPORTI|TRASPORTO PASSEGGERI|DIFFERIMENTO DEI SETTORI DEI TRASPORTI")
LUOGO = re.compile(r"CITTA'|PROV\.|REGIONE|REG\.|\bSOCC?\.|GRUPPO|VARIE SOCC|\d+ AZIENDE")


def esclusione(testo):
    """'tpl' se la riga esclude il trasporto locale (o lo sposta), 'interessate' se esclude le aziende già in sciopero
    in altri giorni, None altrimenti. Le esclusioni di città, regioni o società diverse da ATM non contano."""
    if 'DIFFERIMENTO DEI SETTORI DEI TRASPORTI' in testo:
        return 'tpl'
    for m in re.finditer(r"ESCLUS\w*\s+([^-;]{0,160})", testo):
        cl = m.group(1)
        t = TPLW.search(cl)
        if not t:
            continue
        if 'INTERESSAT' in cl:
            return 'interessate'
        dopo = cl[max(0, t.start() - 15):]
        if LUOGO.search(dopo) and not re.search(r"\bATM\b", dopo):
            continue
        return 'tpl'
    return None


# correzioni a mano: (data, sindacato contiene) -> (decisione, motivo)
MANO = {
    ('2016-07-15', 'ORSA'): ('no', 'solo imprese ferroviarie che fanno anche TPL, non ATM'),
    ('2021-11-01', 'FISI'): ('dubbio', 'generale di 15 giorni che comincia nella franchigia del 30/10-5/11, quando il TPL non può scioperare'),
    ('2024-05-16', 'CUB'): ('no', 'il 16/5 solo merci su rotaia; il TPL è spostato al 19/5'),
    ('2021-12-16', 'CGIL'): ('dubbio', 'generale CGIL-UIL che esclude 7 aziende TPL senza nominarle'),
    ('2026-05-01', 'USI'): ('dubbio', 'generale del 1° maggio di una sigla piccola: non nomina il TPL'),
    ('2021-10-15', 'UNIONE MOVIMENTI'): ('dubbio', 'generale di un movimento minore, durata e modalità non indicate'),
    ('2023-05-02', 'SLAI'): ('dubbio', 'solidarietà dei settori privati e degli appalti del servizio pubblico'),
}


def giorno(x):
    """La data con più ore di sciopero: se comincia dalle 15 in poi e finisce il giorno dopo, è il giorno dopo."""
    a = d(x['inizio'])
    m = re.search(r"DALLE (\d\d?)[.:]\d\d DEL", x['modalita'].upper())
    if x['fine'] and m and int(m.group(1)) >= 15 and (d(x['fine']) - a).days == 1:
        return d(x['fine'])
    return a


def e_atm(x):
    c = x['categoria'].upper()
    return x['settore'] == TPL and bool(re.search(r'\bATM\b', c)) and 'MILANO' in c


ATM_GIORNI = {giorno(x) for x in R if x['stato'] == 'Effettuato' and e_atm(x)}


def decide(x):
    """(gruppo, 'si'|'no'|'dubbio', motivo) oppure None se la riga non è candidata."""
    c = x['categoria'].upper(); s = x['settore']; ril = x['rilevanza']
    tutto = ' '.join([c, x['modalita'].upper(), x['note'].upper()])
    dd = d(x['inizio']).isoformat()
    for (k, sind), v in MANO.items():
        if k == dd and sind in x['sindacato'].upper():
            return ('C',) + v
    if e_atm(x):
        return ('A', 'si', 'sciopero ATM')
    if s == TPL and ril == 'Nazionale':
        if re.search(r'\bSOCC?\.?\s|\bSOC\b|REG\.', c):
            return ('B', 'no', 'TPL di una sola società')
        return ('B', 'si', 'TPL nazionale')
    if s in ('Generale', 'Plurisettoriale') and ril == 'Nazionale':
        if SOLO_ALTRO.search(c) and not TRASPORTI.search(c):
            return ('C', 'no', 'settore che non è il TPL')
        if not (TUTTI.search(c) or TRASPORTI.search(c)):
            return ('C', 'no', 'categoria non generale')
        ee = [esclusione(t) for t in (c, x['modalita'].upper(), x['note'].upper())]
        e = 'tpl' if 'tpl' in ee else ('interessate' if 'interessate' in ee else None)
        if e == 'tpl':
            return ('C', 'no', 'esclude il TPL o i trasporti')
        if e == 'interessate':
            if any(abs((a - giorno(x)).days) <= 10 for a in ATM_GIORNI):
                return ('C', 'no', 'esclude le aziende TPL già in sciopero: ATM aveva scioperato in quei giorni')
            return ('C', 'si', 'esclude solo le aziende TPL già in sciopero, ma ATM non lo era')
        if LISTA_TPL.search(tutto) and 'ATM' not in tutto:
            return ('C', 'no', 'TPL solo con aziende elencate, ATM no')
        return ('C', 'si', 'generale o di tutti i trasporti')
    return None


fatti = {}; annunciati = set(); dubbi = set(); traccia = []; spostati = set()
for x in R:
    r = decide(x)
    if not r:
        continue
    dd = giorno(x)
    traccia.append((dd, r, x))
    if r[1] == 'si':
        annunciati.add(dd)
        if x['stato'] == 'Effettuato':
            fatti.setdefault(dd, False)
            if r[0] == 'A':
                fatti[dd] = True
            if dd != d(x['inizio']):
                spostati.add((d(x['inizio']).isoformat(), dd.isoformat()))
    elif r[1] == 'dubbio' and x['stato'] == 'Effettuato':
        dubbi.add(dd)
saltati = sorted(annunciati - set(fatti))
dubbi = sorted(dubbi - set(fatti))
atm = sorted(k for k, v in fatti.items() if v)
trenord = {giorno(x) for x in R if x['stato'] == 'Effettuato' and 'TRENORD' in x['categoria'].upper()}
eff = [x for x in R if x['stato'] == 'Effettuato']
ita = collections.Counter(giorno(x).weekday() for x in eff)
assert min(fatti) >= DAL and max(fatti) <= AL


def sett(S):
    c = collections.Counter(x.weekday() for x in S)
    return [c[i] for i in range(7)]


anni = list(range(DAL.year, AL.year + 1))
conteggi = {
    'fonte': 'Ministero delle Infrastrutture e dei Trasporti, Osservatorio sui conflitti sindacali, elenco scioperi (scioperi.mit.gov.it). Conteggi di Milano in dati.',
    'dal': DAL.isoformat(), 'al': AL.isoformat(),
    'nota': 'Giorni con almeno uno sciopero proclamato e non revocato che tocca i mezzi ATM; un giorno conta una volta.',
    'giorni': len(fatti), 'giorni_atm': len(atm), 'venerdi': sett(fatti)[4],
    'venerdi_nel_periodo': sum(1 for i in range((AL - DAL).days + 1) if (DAL + datetime.timedelta(i)).weekday() == 4),
    'annunciati_e_saltati': len(saltati), 'in_dubbio': len(dubbi),
    'per_giorno_della_settimana_lun_dom': {
        'mezzi_di_milano_giorni': sett(fatti), 'solo_atm_giorni': sett(atm), 'trenord_giorni': sett(trenord),
        'italia_trasporti_proclamazioni': [ita[i] for i in range(7)]},
    'per_mese_gen_dic': [sum(1 for k in fatti if k.month == m) for m in range(1, 13)],
    'per_anno': [{'anno': a, 'giorni': sum(1 for k in fatti if k.year == a),
                  'di_venerdi': sum(1 for k in fatti if k.year == a and k.weekday() == 4),
                  'solo_atm': sum(1 for k in atm if k.year == a),
                  'annunciati_e_saltati': sum(1 for k in saltati if k.year == a)} for a in anni],
}
giorni = {'al': AL.isoformat(), 'giorni': [[k.isoformat(), int(v)] for k, v in sorted(fatti.items())],
          'saltati': [k.isoformat() for k in saltati], 'dubbi': [k.isoformat() for k in dubbi]}


def scrivi(f, o, **kw):
    os.makedirs(os.path.dirname(f), exist_ok=True)
    io.open(f, 'w', encoding='utf-8', newline='\n').write(json.dumps(o, ensure_ascii=False, **kw))
    print(os.path.relpath(f, R0), os.path.getsize(f), 'byte')


scrivi(os.path.join(V2, 'src', 'giorni.json'), giorni, separators=(',', ':'))
scrivi(os.path.join(V2, 'data', 'conteggi.json'), conteggi, indent=1)
with io.open(os.path.join(QUI, '..', 'raw', 'decisioni.tsv'), 'w', encoding='utf-8', newline='') as f:
    w = csv.writer(f, delimiter='\t')
    w.writerow(['data', 'giorno', 'stato', 'gruppo', 'decisione', 'motivo', 'sindacato', 'categoria', 'modalita', 'note'])
    for dd, r, x in sorted(traccia, key=lambda t: t[0]):
        w.writerow([dd.isoformat(), G[dd.weekday()], x['stato'][:3], r[0], r[1], r[2], x['sindacato'], x['categoria'][:150], x['modalita'][:150], x['note'][:150]])

n = len(fatti); s = sett(fatti)
print('giorni', n, 'venerdì', s[4], '%.1f%%' % (100 * s[4] / n), 'ven+lun %.1f%%' % (100 * (s[4] + s[0]) / n))
print('settimana', s, 'atm', sett(atm), len(atm), 'trenord', sett(trenord), len(trenord), 'italia', [ita[i] for i in range(7)], len(eff))
print('anni', [(a['anno'], a['giorni'], a['di_venerdi'], a['solo_atm'], a['annunciati_e_saltati']) for a in conteggi['per_anno']])
print('mesi', conteggi['per_mese_gen_dic'], 'venerdì nel periodo', conteggi['venerdi_nel_periodo'])
print('saltati', len(saltati), 'dubbi', dubbi, 'spostati al giorno dopo', sorted(spostati))
print('ultimi 12', [(k.isoformat(), G[k.weekday()]) for k in sorted(fatti)[-12:]])
