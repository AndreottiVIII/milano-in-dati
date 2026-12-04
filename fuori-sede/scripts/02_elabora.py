"""Elabora i file MUR e OMI e scrive i dati della pagina «Fuori sede» in bozze-grafici/fuori-sede-v2/data/
(pagina nuova: quando sarà pubblicata, i file andranno in docs/fuori-sede/data/).
Uso: python -I -X utf8 fuori-sede/scripts/02_elabora.py

FONTI (tutte lette dal PC, nessuna richiesta online)
- MUR, Ufficio di statistica, dati-ustat.mur.gov.it, licenza IODL 2.0, dati dell'Anagrafe nazionale studenti (ANS):
  * 14a iscritti per ateneo, provincia della sede del corso, regione e provincia di RESIDENZA, gruppo (2010/11-2025/26)
    -> universita/dati_grezzi/mur_14a_residenza_sede_gruppo.csv (codice sede: provincia di Milano = 215)
  * 12 immatricolati, stesso dettaglio (2009/10-2025/26)
    -> fuori-sede/dati_grezzi/mur_12_immatricolati_residenza_sede_gruppo.csv (codice sede ISTAT: Milano = 15)
  * 14c iscritti per provincia della SCUOLA SUPERIORE e provincia del corso, senza ateneo (2010/11-2024/25)
    -> universita/dati_grezzi/mur_14c_in_sede_fuori_sede.csv
  * DSU 2025, posti alloggio per comune al 1/11/2025 -> fuori-sede/dati_grezzi/mur_dsu_2025_alloggi_comune.csv
  Il 2025/26 è provvisorio. Telematiche escluse dai file 12, 13, 14a. Nel 14a le caselle sotto 5 sono tolte.
- Agenzia delle Entrate, OMI, Rapporto immobiliare residenziale 2022-2026, «Le locazioni», canone mensile medio
  €/m² dei nuovi contratti ordinari di lungo periodo (ORD_L) -> docs/prezzi-case/data/locazioni_registrate.csv
  (già nel sito, scritto da prezzi-case/scripts/12_locazioni_registrate.py).

METODO
- «Corsi a Milano» = corsi nella provincia di Milano degli otto atenei che hanno sede lì: i sette di Milano
  (Statale, Politecnico, Cattolica, Bicocca, Bocconi, IULM, San Raffaele) e Humanitas (Rozzano).
  Nel file 12 del 2025/26 compaiono anche 249 matricole dell'Università di Perugia con sede «15» (Milano):
  nel 14a non ci sono, sembra un errore di codice e restano fuori.
- Gruppi di residenza: Lombardia; Centro-Nord = altre regioni del Nord e del Centro (Lazio, Marche, Toscana,
  Umbria comprese); Sud e isole = Abruzzo, Molise, Campania, Puglia, Basilicata, Calabria, Sicilia, Sardegna;
  Estero = «regione estera»; «non fornita» a parte (pochissimi casi).
- 14c: provincia della scuola superiore; Sud con i codici ISTAT delle province del Sud; estero = codice 998.
  Il 14c non ha l'ateneo: conta tutti i corsi nella provincia di Milano (gli otto atenei più eventuali altri).
- Altre città: stessa misura per provincia della sede (14a/12), tutti gli atenei non telematici di quella provincia.
- Posti alloggio: somma dei comuni della provincia; «da fuori regione» = residenti in un'altra regione o all'estero.

CONTROLLI (lo script si ferma se uno non torna)
- la somma dei gruppi è uguale al totale, anno per anno;
- i numeri della verifica di fattibilità (4/12/2026) tornano: 2022/23 Sud 19.656, 2025/26 Sud 15.186 ed estero 16.204;
- il 14c (secondo file, misura diversa) va nella stessa direzione: diplomati al Sud in calo dal 2022/23 al 2024/25;
- il totale per ateneo è uguale alla somma degli atenei;
- mai sommati livelli diversi: le province si sommano solo dentro lo stesso anno e la stessa sede.
"""
import csv, io, json, os, collections
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
U = os.path.join(R, 'universita', 'dati_grezzi')
F = os.path.join(R, 'fuori-sede', 'dati_grezzi')
OUT = os.path.join(R, 'bozze-grafici', 'fuori-sede-v2', 'data')
os.makedirs(OUT, exist_ok=True)


def rd(p):
    b = open(p, 'rb').read()
    try:
        t = b.decode('utf-8-sig')
    except UnicodeDecodeError:
        t = b.decode('cp1252')
    return list(csv.DictReader(io.StringIO(t), delimiter=';'))


def y0(s):
    return int(s[:4])


SUD = {'ABRUZZO', 'MOLISE', 'CAMPANIA', 'PUGLIA', 'BASILICATA', 'CALABRIA', 'SICILIA', 'SARDEGNA'}
SUD_ISTAT = set(range(61, 93)) | {94, 95, 101, 102, 110, 111}   # codici delle province del Sud e delle isole (14c)


def gruppo(reg):
    r = reg.strip().upper()
    if r == 'LOMBARDIA':
        return 'lomb'
    if 'ESTER' in r:
        return 'est'
    if 'NON FORNITA' in r:
        return 'nf'
    if r in SUD:
        return 'sud'
    return 'cn'


ATE = [  # nome nel MUR, id, nome breve
    ('Milano', 'statale', 'Statale'),
    ('Milano Politecnico', 'poli', 'Politecnico'),
    ('Milano Cattolica', 'cattolica', 'Cattolica'),
    ('Milano Bicocca', 'bicocca', 'Bicocca'),
    ('Milano Bocconi', 'bocconi', 'Bocconi'),
    ('Milano IULM', 'iulm', 'IULM'),
    ('Milano San Raffaele', 'sanraf', 'San Raffaele'),
    ('Rozzano (MI) Humanitas University', 'humanitas', 'Humanitas'),
]
MUR2ID = {a[0]: a[1] for a in ATE}
# provincia della sede: codice nel 14a, codice nel 12 (ISTAT), nome della città nei file OMI e DSU
CITTA = [('Milano', '215', '15', 'MILANO'), ('Roma', '258', '58', 'ROMA'), ('Torino', '201', '1', 'TORINO'),
         ('Bologna', '237', '37', 'BOLOGNA'), ('Firenze', '248', '48', 'FIRENZE'), ('Padova', '28', '28', None),
         ('Pisa', '50', '50', None), ('Pavia', '18', '18', None), ('Genova', '210', '10', 'GENOVA')]
REG_SEDE = {'Milano': 'LOMBARDIA', 'Roma': 'LAZIO', 'Torino': 'PIEMONTE', 'Bologna': 'EMILIA ROMAGNA', 'Firenze': 'TOSCANA',
            'Padova': 'VENETO', 'Pisa': 'TOSCANA', 'Pavia': 'LOMBARDIA', 'Genova': 'LIGURIA'}
DSU_PROV = {'Milano': '015', 'Roma': '058', 'Torino': '001', 'Bologna': '037', 'Firenze': '048', 'Padova': '028',
            'Pisa': '050', 'Pavia': '018', 'Genova': '010'}
S14 = {c[1]: c[0] for c in CITTA}
S12 = {c[2]: c[0] for c in CITTA}

# ---------------- iscritti (14a) ----------------
m14 = rd(os.path.join(U, 'mur_14a_residenza_sede_gruppo.csv'))
isc = collections.defaultdict(collections.Counter)                 # anno -> gruppo (corsi a Milano)
isc_ate = collections.defaultdict(lambda: collections.defaultdict(collections.Counter))   # id -> anno -> gruppo
isc_prov = collections.defaultdict(collections.Counter)            # anno -> (regione, provincia)
isc_citta = collections.defaultdict(lambda: collections.defaultdict(collections.Counter))  # città -> anno -> gruppo|fr
sud_ovunque = collections.Counter()                                # anno -> residenti al Sud iscritti ovunque
for r in m14:
    a = y0(r['AnnoA']); v = int(r['Iscritti']); g = gruppo(r['ResidenzaR']); n = r['AteneoNOME']; sp = r['SedeP']
    if g == 'sud':
        sud_ovunque[a] += v
    if sp in S14:
        c = S14[sp]
        isc_citta[c][a][g] += v
        isc_citta[c][a]['tot'] += v
        if r['ResidenzaR'].strip().upper() != REG_SEDE[c]:
            isc_citta[c][a]['fr'] += v           # fuori regione, estero compreso
    if sp == '215':
        assert n in MUR2ID, 'ateneo inatteso con sede a Milano: ' + n
        isc[a][g] += v; isc[a]['tot'] += v
        isc_ate[MUR2ID[n]][a][g] += v; isc_ate[MUR2ID[n]][a]['tot'] += v
        isc_prov[a][(g, r['ResidenzaP'].strip())] += v

# ---------------- immatricolati (12) ----------------
m12 = rd(os.path.join(F, 'mur_12_immatricolati_residenza_sede_gruppo.csv'))
imm = collections.defaultdict(collections.Counter)
imm_prov = collections.defaultdict(collections.Counter)
imm_citta = collections.defaultdict(lambda: collections.defaultdict(collections.Counter))
escluse = collections.Counter()
for r in m12:
    a = y0(r['AnnoA']); v = int(r['immatricolati']); g = gruppo(r['RegioneRES']); n = r['AteneoNOME']; sp = r['CODIstatProvCorso']
    if sp in S12:
        c = S12[sp]
        if c == 'Milano' and n not in MUR2ID:
            escluse[(a, n)] += v
            continue
        imm_citta[c][a][g] += v; imm_citta[c][a]['tot'] += v
    if sp == '15' and n in MUR2ID:
        imm[a][g] += v; imm[a]['tot'] += v
        imm_prov[a][(g, r['ProvinciaRES'].strip())] += v
assert sum(escluse.values()) == 249 and all(k[0] == 2025 and k[1] == 'Perugia' for k in escluse), escluse

# ---------------- scuola superiore (14c) ----------------
m14c = rd(os.path.join(U, 'mur_14c_in_sede_fuori_sede.csv'))
dip = collections.defaultdict(collections.Counter)
for r in m14c:
    if r['provcorso'].strip().upper() != 'MILANO':
        continue
    a = y0(r['AnnoA']); v = int(r['Isc']); d = int(r['IstatProvD'])
    g = 'est' if d == 998 else 'nd' if d == 999 else 'sud' if d in SUD_ISTAT else 'altro'
    dip[a][g] += v; dip[a]['tot'] += v

# ---------------- OMI e DSU ----------------
omi = collections.defaultdict(dict)
for r in csv.DictReader(open(os.path.join(R, 'docs', 'prezzi-case', 'data', 'locazioni_registrate.csv'), encoding='utf-8')):
    if r['segmento'] == 'ORD_L':
        omi[r['citta']][int(r['anno_dati'])] = float(r['canone_mensile_eur_m2'])
dsu = collections.Counter(); dsu_comune = {}
for r in rd(os.path.join(F, 'mur_dsu_2025_alloggi_comune.csv')):
    dsu[r['CODICE_PROVINCIA']] += int(r['NUMERO'])
    if r['CODICE_PROVINCIA'] in DSU_PROV.values():
        dsu_comune[(r['CODICE_PROVINCIA'], r['NOME_COMUNE'].upper())] = int(r['NUMERO'])

# ---------------- controlli ----------------
G5 = ('lomb', 'cn', 'sud', 'est', 'nf')
for d in (isc, imm):
    for a, x in d.items():
        assert sum(x[g] for g in G5) == x['tot'], (a, x)
for a, x in dip.items():
    assert x['est'] + x['nd'] + x['sud'] + x['altro'] == x['tot']
for a in isc:
    assert sum(isc_ate[i][a]['tot'] for i in isc_ate) == isc[a]['tot']
    assert isc_citta['Milano'][a]['tot'] == isc[a]['tot']
assert isc[2022]['sud'] == 19656 and isc[2025]['sud'] == 15186 and isc[2025]['est'] == 16204, (isc[2022], isc[2025])
assert dip[2024]['sud'] < dip[2022]['sud'], 'il 14c non conferma il calo'
assert dsu_comune[('015', 'MILANO')] == 5836

# ---------------- confezione ----------------
A14 = sorted(isc); A12 = sorted(imm); A14c = sorted(dip)


def riga(x):
    return [x['tot'], x['lomb'], x['cn'], x['sud'], x['est'], x['nf']]


def pc(a, b):
    return round(100.0 * (a / b - 1), 1)


out = {'meta': {'colonne': ['totale', 'lombardia', 'centro_nord', 'sud_isole', 'estero', 'non_fornita'],
                'provvisorio': 2025, 'scarico': '2026-12-02',
                'nota': 'Corsi nella provincia di Milano degli otto atenei con sede lì (i sette di Milano e Humanitas). Fonte MUR, IODL 2.0.'}}
out['iscritti'] = {str(a): riga(isc[a]) for a in A14}
out['matricole'] = {str(a): riga(imm[a]) for a in A12}
out['diploma'] = {str(a): [dip[a]['tot'], dip[a]['sud'], dip[a]['est']] for a in A14c}
out['sud_ovunque'] = {str(a): sud_ovunque[a] for a in sorted(sud_ovunque)}

# primo anno in cui l'estero supera il Sud
def sorpasso(d):
    for a in sorted(d):
        if d[a]['est'] > d[a]['sud']:
            return a
out['sorpasso'] = {'iscritti': sorpasso(isc), 'matricole': sorpasso(imm)}
out['picco_sud'] = {'iscritti': max(A14, key=lambda a: isc[a]['sud']), 'matricole': max(A12, key=lambda a: imm[a]['sud'])}

# province (fuori dalla Lombardia), 2022/23 e 2025/26
P0, P1 = 2022, 2025
prov = []
chiavi = {k for k in isc_prov[P0] if k[0] in ('sud', 'cn')} | {k for k in isc_prov[P1] if k[0] in ('sud', 'cn')}
for k in chiavi:
    if 'NON DEFINITA' in k[1].upper():
        continue
    prov.append({'p': k[1], 'g': k[0], 'i0': isc_prov[P0][k], 'i1': isc_prov[P1][k], 'm0': imm_prov[P0][k], 'm1': imm_prov[P1][k]})
prov.sort(key=lambda x: -x['i0'])
out['province'] = prov            # tutte le province fuori dalla Lombardia (la pagina sceglie le prime del Sud)
out['province_n'] = {'sud_cali': sum(1 for x in prov if x['g'] == 'sud' and x['i1'] < x['i0']),
                     'sud_n': sum(1 for x in prov if x['g'] == 'sud'),
                     'cn_cali': sum(1 for x in prov if x['g'] == 'cn' and x['i1'] < x['i0']),
                     'cn_n': sum(1 for x in prov if x['g'] == 'cn')}
# il calo del Sud quanto è concentrato nelle prime province?
calo_sud = isc[P0]['sud'] - isc[P1]['sud']
top_sud = sorted([x for x in prov if x['g'] == 'sud'], key=lambda x: -x['i0'])
out['province_n']['calo_sud'] = calo_sud
out['province_n']['calo_prime10_sud'] = sum(x['i0'] - x['i1'] for x in top_sud[:10])

# atenei
ate = []
for nome, i, breve in ATE:
    d = isc_ate[i]
    ate.append({'id': i, 'n': breve, 'a25': riga(d[2025]), 'a22': riga(d[2022]), 'a15': riga(d[2015]) if d[2015]['tot'] else None})
out['atenei'] = ate

# città
cit = []
for c, _, _, omi_nome in CITTA:
    x0, x1 = isc_citta[c][P0], isc_citta[c][P1]
    m0, m1 = imm_citta[c][P0], imm_citta[c][P1]
    o = omi.get(omi_nome) if omi_nome else None
    cit.append({'c': c, 's0': x0['sud'], 's1': x1['sud'], 'sv': pc(x1['sud'], x0['sud']),
                'ms0': m0['sud'], 'ms1': m1['sud'], 'msv': pc(m1['sud'], m0['sud']),
                'e0': x0['est'], 'e1': x1['est'], 'tot1': x1['tot'], 'fr1': x1['fr'],
                'aff25': o[2025] if o else None, 'aff21': o[2021] if o else None,
                'posti': dsu[DSU_PROV[c]]})
out['citta'] = cit
out['sud_ovunque_var'] = pc(sud_ovunque[P1], sud_ovunque[P0])
out['posti_milano_comune'] = dsu_comune[('015', 'MILANO')]

json.dump(out, open(os.path.join(OUT, 'fuori_sede.json'), 'w', encoding='utf-8', newline=''), ensure_ascii=False, separators=(',', ':'))

# ---------------- CSV per chi vuole scaricare ----------------
def w(nome, head, rows):
    with open(os.path.join(OUT, nome), 'w', encoding='utf-8', newline='') as f:
        c = csv.writer(f, delimiter=';'); c.writerow(head); c.writerows(rows)


H = ['anno_accademico', 'totale', 'lombardia', 'centro_nord', 'sud_isole', 'estero', 'residenza_non_fornita']
w('provenienza_per_anno.csv', ['misura'] + H,
  [['iscritti', '%d/%02d' % (a, (a + 1) % 100)] + riga(isc[a]) for a in A14] +
  [['immatricolati', '%d/%02d' % (a, (a + 1) % 100)] + riga(imm[a]) for a in A12])
w('province_2022_2025.csv', ['provincia_di_residenza', 'gruppo', 'iscritti_2022_23', 'iscritti_2025_26', 'immatricolati_2022_23', 'immatricolati_2025_26'],
  [[x['p'], {'sud': 'Sud e isole', 'cn': 'Centro-Nord'}[x['g']], x['i0'], x['i1'], x['m0'], x['m1']] for x in prov])
w('atenei_provenienza.csv', ['ateneo', 'anno_accademico'] + H[1:],
  [[x['n'], lab] + x[k] for x in ate for k, lab in (('a15', '2015/16'), ('a22', '2022/23'), ('a25', '2025/26')) if x[k]])
w('citta_confronto.csv', ['provincia_sede', 'iscritti_sud_2022_23', 'iscritti_sud_2025_26', 'variazione_pct', 'immatricolati_sud_2022_23',
                          'immatricolati_sud_2025_26', 'iscritti_fuori_regione_2025_26', 'posti_alloggio_dsu_2025', 'canone_omi_2025_eur_m2_mese'],
  [[x['c'], x['s0'], x['s1'], x['sv'], x['ms0'], x['ms1'], x['fr1'], x['posti'], x['aff25']] for x in cit])

# ---------------- riepilogo a schermo ----------------
for a in A14:
    x = isc[a]; print('isc', a, x['tot'], 'sud', x['sud'], 'est', x['est'], 'cn', x['cn'], 'lomb %.1f' % (100 * x['lomb'] / x['tot']))
for a in A12:
    x = imm[a]; print('imm', a, x['tot'], 'sud', x['sud'], 'est', x['est'], 'cn', x['cn'])
for a in A14c:
    print('dip', a, dip[a]['tot'], 'sud', dip[a]['sud'], 'est', dip[a]['est'])
print('sorpasso', out['sorpasso'], 'picco', out['picco_sud'])
print('sud ovunque', sud_ovunque[P0], sud_ovunque[P1], out['sud_ovunque_var'])
for x in prov[:25]:
    print('prov', x)
print(out['province_n'])
for x in ate:
    t = x['a25']; print(x['n'], t[0], 'fuoriL %.0f sud %.1f est %.1f' % (100 * (t[0] - t[1]) / t[0], 100 * t[3] / t[0], 100 * t[4] / t[0]),
                        ('2015 sud %.1f est %.1f' % (100 * x['a15'][3] / x['a15'][0], 100 * x['a15'][4] / x['a15'][0])) if x['a15'] else '')
for x in cit:
    print(x)
print('byte json', os.path.getsize(os.path.join(OUT, 'fuori_sede.json')))
