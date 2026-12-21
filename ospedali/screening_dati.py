# -*- coding: utf-8 -*-
"""Capitolo «Gli screening del colon e del seno» della pagina ospedali: dati per i grafici.

Fonti (Regione Lombardia, Osservatorio epidemiologico, DG Welfare; scaricate il 21/12/2026 con l'API pubblica, 1 richiesta al secondo,
robots.txt rispettato; i file grezzi sono in _idee/fonti_2026-12-21/bozze/salute/raw/, fuori da docs/):
- Screening Mammografico, https://www.dati.lombardia.it/d/mh7d-5xj6 : licenza CC0 1.0 (letta dalla scheda).
- Dataset_Screening_Colorettale, https://www.dati.lombardia.it/d/b7vr-pcbr : la scheda NON indica licenza, attribuzione né descrizione
  (riletta il 21/12/2026: api/views e api/catalog). Per decisione di Davide il colon si CITA soltanto: i suoi numeri stanno nel grafico e nel
  testo della pagina, NESSUN file scaricabile. Per questo qui il colon va in un file fuori da docs/ (ospedali/pulito/), che il programma
  del capitolo (bozze-grafici/fonti-dicembre/capitoli/scripts/fai2_ospedali.py) scrive dentro la pagina.
Definizioni (Osservatorio nazionale screening): Adesione = persone che fanno l'esame / persone invitate; Estensione = invitate / popolazione
bersaglio dell'anno. 50-69 anni = somma delle classi 50-54, 55-59, 60-64, 65-69 (il valore e' ricalcolato da numeratore e denominatore;
nella mammografia coincide con la riga «Totale 50-69» del portale). Colon per sesso: fascia «Totale» (tutte le eta' invitate, dal 2021 fino a 74 anni).
Uscita:
- docs/ospedali/data/screening_mammografia_ats.json   (CC0, pubblico)
- ospedali/pulito/screening_colon_grafico.json         (solo i numeri che stanno nei grafici; non va in docs/ come file)
Uso: python -I -X utf8 ospedali/screening_dati.py   (riparte da zero ogni volta, e' veloce)"""
import os, json, collections
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(R, '_idee', 'fonti_2026-12-21', 'bozze', 'salute', 'raw')
NOMI = [("MILANO", "Milano"), ("BRIANZA", "Brianza"), ("MONTAGNA", "Montagna"), ("BERGAMO", "Bergamo"), ("VAL PADANA", "Val Padana"),
        ("PAVIA", "Pavia"), ("BRESCIA", "Brescia"), ("INSUBRIA", "Insubria"), ("REGIONE", "Lombardia")]
CLASSI = ("50-54", "55-59", "60-64", "65-69")
ANNI = list(range(2016, 2024))

def ente(s):
    for k, v in NOMI:
        if k in s:
            return v
    raise ValueError(s)

def carica(nome):
    d = json.load(open(os.path.join(RAW, 'screening_%s.json' % nome), encoding='utf-8'))
    campo = 'fascia_eta' if nome == 'mammo' else 'fascia_et'
    uniche = {}
    for x in d:
        num, den = float(x['numeratore']), float(x['denominatore'])
        k = (x['indicatore'], ente(x['ente']), int(x['anno']), x[campo].replace(' ', ''), x.get('sesso', 'Donne' if nome == 'mammo' else 'Totale'))
        uniche[k] = (num, den)
    return uniche

def somma50_69(u, ind, en, an, se):
    p = [u.get((ind, en, an, c, se)) for c in CLASSI]
    if None in p:
        return None
    return sum(x[0] for x in p), sum(x[1] for x in p)

def serie(u, se):
    """adesione 50-69 per ente e anno, e conti di Milano"""
    ad, conti = collections.defaultdict(dict), {}
    for en in {k[1] for k in u}:
        for an in ANNI:
            r = somma50_69(u, 'Adesione', en, an, se)
            if r and r[1]:
                ad[en][an] = round(100 * r[0] / r[1], 3)
                if en == 'Milano':
                    b = somma50_69(u, 'Estensione', en, an, se)
                    conti[an] = {'esami': int(r[0]), 'invitati': int(r[1]), 'bersaglio': int(b[1]) if b else None}
    return ad, conti

def posizioni(ad):
    pos = {}
    for an in ANNI:
        v = sorted(((ad[e][an], e) for e in ad if e != 'Lombardia'), reverse=True)
        pos[an] = [e for _, e in v].index('Milano') + 1
    return pos

# ---------------- mammografia (CC0): file pubblico
um = carica('mammo')
adm, cm = serie(um, 'Donne')
# controllo contro la riga «Totale 50-69» del portale: stesso valore al decimale
sc = []
for en in adm:
    for an in ANNI:
        t = um.get(('Adesione', en, an, 'Totale50-69', 'Donne'))
        if t and t[1]:
            sc.append(abs(100 * t[0] / t[1] - adm[en][an]))
assert max(sc) < 0.01, max(sc)  # stesso valore della riga «Totale 50-69» del portale
posm = posizioni(adm)
mamm = {
    'fonte': "Regione Lombardia, Osservatorio epidemiologico (DG Welfare), «Screening Mammografico», https://www.dati.lombardia.it/d/mh7d-5xj6, licenza CC0 1.0. Calcoli di Milano in dati: donne di 50-69 anni, somma delle classi 50-54, 55-59, 60-64 e 65-69.",
    'adesione_pct': 'donne che hanno fatto la mammografia ogni 100 invitate, 50-69 anni, per ATS e anno',
    'anni': ANNI,
    'ats': {e: {str(a): v for a, v in sorted(d.items())} for e, d in sorted(adm.items())},
    'milano_conti': {str(a): c for a, c in sorted(cm.items())},
    'posizione_milano_su_8': {str(a): p for a, p in posm.items()},
}
os.makedirs(os.path.join(R, 'docs', 'ospedali', 'data'), exist_ok=True)
fp = os.path.join(R, 'docs', 'ospedali', 'data', 'screening_mammografia_ats.json')
json.dump(mamm, open(fp, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))

# ---------------- colon (licenza assente: solo i numeri dei grafici, fuori da docs/)
uc = carica('colon')
adc, cc = serie(uc, 'Totale')
posc = posizioni(adc)
ats8 = [e for e in adc if e != 'Lombardia']
assert len(ats8) == 8
altre = {}
for an in ANNI:
    v = sorted((adc[e][an], e) for e in ats8 if e != 'Milano')
    altre[an] = [v[0][0], v[0][1], v[-1][0], v[-1][1]]
sessi = {}
for k, (num, den) in uc.items():
    ind, en, an, fa, se = k
    if ind == 'Adesione' and an == 2023 and fa == 'Totale' and se in ('Donne', 'Uomini') and den:
        sessi.setdefault(en, {})[se] = round(100 * num / den, 3)
col = {
    'anni': ANNI,
    'ats': ats8,
    'ades2023': {e: adc[e][2023] for e in adc},
    'milano': {str(a): adc['Milano'][a] for a in ANNI},
    'lombardia': {str(a): adc['Lombardia'][a] for a in ANNI},
    'altre': {str(a): altre[a] for a in ANNI},
    'pos': {str(a): posc[a] for a in ANNI},
    'milano_conti': {str(a): cc[a] for a in ANNI},
    'sessi2023': {e: [sessi[e]['Donne'], sessi[e]['Uomini']] for e in sessi},
    'secondi': {str(a): sorted((adc[e][a], e) for e in ats8)[1] for a in ANNI},
}
fc = os.path.join(R, 'ospedali', 'pulito', 'screening_colon_grafico.json')
json.dump(col, open(fc, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))

# ---------------- controlli e stampa
print('mammografia: posizione di Milano', posm)
print('colon: posizione di Milano', posc)
print('colon 2023 per ATS', dict(sorted(col['ades2023'].items(), key=lambda x: x[1])))
print('colon Milano', col['milano'], 'Lombardia', col['lombardia'])
print('colon secondo posto dal basso', col['secondi'])
print('colon Milano conti', cc[2023], cc[2019], cc[2020])
print('mammo Milano conti', cm[2023], 'ades', adm['Milano'][2023], 'brianza', adm['Brianza'][2023], 'valpadana', adm['Val Padana'][2023], 'insubria', adm['Insubria'][2023], 'lombardia', adm['Lombardia'][2023])
print('colon sessi Milano', sessi['Milano'], 'Lombardia', sessi['Lombardia'])
print('byte mammografia', os.path.getsize(fp), 'colon (fuori da docs)', os.path.getsize(fc))
