r"""Coltivazioni nella provincia di Milano, in Lombardia e in Italia, 2010-2025: capitolo "Cosa cresce sui campi" della pagina suolo.

Fonte (tutto locale, nessuna richiesta online):
  ISTAT, Stime delle superfici e produzioni delle coltivazioni agrarie (IstatData, dataflow DCSP_COLTIVAZIONI),
  licenza CC BY 4.0, scarico del 2 dicembre 2026 in istat_scarico_2026-12\raw\:
    101_1015_DF_DCSP_COLTIVAZIONI_2__4terr_015146.csv   superfici e produzione per provincia: IT, ITC4, ITC45   (serie usata)
    101_1015_DF_DCSP_COLTIVAZIONI_1__4terr_015146.csv   superfici e produzione "dati in complesso"              (secondo file, controllo)
    DF_DCAT_CENSAGRIC2020_CROPS_SPA2023_1__4terr_015146.csv  indagine a campione sulle aziende agricole 2023, IT e ITC4 (solo confronto)
  Suolo consumato della citta' metropolitana: lo legge la pagina da docs\suolo\data\riepilogo.json (ISPRA, gia' pubblicato).
Codici: ART = superficie totale in ettari; TP_QUIN_EXT = produzione totale in quintali. Le colture si riconoscono dal codice
  europeo (NOTE_TYPE_OF_CROP_EUCODE, nomenclatura Eurostat delle colture):
    C2000 riso (RICE); C1500 mais da granella (MAIZE); G3000 mais raccolto verde, per foraggio (CEROIS, "mais ceroso");
    C1110 frumento tenero (COMMEAT) + C1120 frumento duro (WHEATD), fratelli dello stesso livello; I1130 soia (SOYA);
    J1000 prati permanenti e pascoli, senza i pascoli magri (PERMGRASSE).
  Territori: ITC45 = provincia (citta' metropolitana) di Milano, 133 comuni; ITC4 Lombardia; IT Italia.
Metodo:
  - serie annua 2010-2025 degli ettari di ogni coltura per i tre territori, come pubblicata; indice 2010 = 100 nella pagina;
  - si parte dal 2010 perche' fino al 2009 ITC45 comprende ancora Monza e Brianza (provincia separata nel 2009): la quota della
    provincia sulla Lombardia crolla di colpo tra 2009 e 2010 per mais, frumento e prati, non per il riso (che in Brianza non c'e').
    Lo stesso difetto e' stato verificato sul file dei matrimoni (ITC45 2004-2008 con IT108). Le quote 2009 e 2010 vanno nel JSON;
  - il 2026 e' una prima stima e manca per il riso: non entra nel grafico, solo nella nota (mais da granella);
  - nessuna somma tra voci di livelli diversi: le sei colture hanno codici europei in rami diversi, si possono sommare tra loro
    (somma usata solo per il confronto 2012-2025 con il suolo consumato); NON si fa un totale di tutte le colture, perche' le
    voci dei foraggi cambiano dettaglio negli anni (alcune iniziano nel 2020 o nel 2024).
Controlli (il programma si ferma se non tornano):
  1. 16 anni (2010-2025) per ogni coltura e territorio, nessun valore mancante, nessuna riga doppia;
  2. secondo file: COLTIVAZIONI_1 da' gli stessi valori di COLTIVAZIONI_2 per tutte le celle usate;
  3. ITC45 <= ITC4 <= IT per ogni coltura e anno;
  4. i codici europei delle sei colture non sono uno dentro l'altro (nessun padre e figlio);
  5. dove c'e' il figlio, il padre lo contiene: frumento tenero (C1110) >= frumento tenero d'inverno (C1111);
  6. resa del riso (quintali per ettaro) tra 40 e 80 in ogni anno e territorio;
  7. il riso 2025 della provincia e' 12.828 ettari e il 5,5% dell'Italia (numeri di IDEE_2.md).
  Confronto stampato (non blocca): l'indagine a campione 2023 sulle aziende da' il mais da granella in Italia entro il 5%,
  ma valori molto diversi per altre voci: va nei limiti dei dati.
Uscite NUOVE in docs\suolo\data\: coltivazioni.json (per la pagina), coltivazioni_2010_2025.csv (per scaricare).
Uso: python -I -X utf8 coltivazioni_istat.py <cartella milano-in-dati>
"""
import sys, os, csv, json

R = sys.argv[1]
RAW = os.path.join(R, 'istat_scarico_2026-12', 'raw')
OUT = os.path.join(R, 'docs', 'suolo', 'data')
F2 = os.path.join(RAW, '101_1015_DF_DCSP_COLTIVAZIONI_2__4terr_015146.csv')
F1 = os.path.join(RAW, '101_1015_DF_DCSP_COLTIVAZIONI_1__4terr_015146.csv')
FSPA = os.path.join(RAW, 'DF_DCAT_CENSAGRIC2020_CROPS_SPA2023_1__4terr_015146.csv')
ANNI = list(range(2010, 2026))
TER = ['ITC45', 'ITC4', 'IT']
# chiave, nome nella pagina, codici ISTAT sommati (stesso livello), codice europeo
COLTURE = [
    ('riso', 'Riso', ['RICE'], ['C2000']),
    ('mais', 'Mais da granella', ['MAIZE'], ['C1500']),
    ('maisverde', 'Mais da foraggio', ['CEROIS'], ['G3000']),
    ('prati', 'Prati permanenti', ['PERMGRASSE'], ['J1000']),
    ('frumento', 'Frumento', ['COMMEAT', 'WHEATD'], ['C1110', 'C1120']),
    ('soia', 'Soia', ['SOYA'], ['I1130']),
]


def ferma(msg):
    print('CONTROLLO FALLITO:', msg)
    sys.exit(1)


def leggi(f):
    """(territorio, tipo dato, coltura, anno) -> valore; codice europeo per coltura."""
    v, eu = {}, {}
    with open(f, encoding='utf-8', newline='') as fh:
        for r in csv.DictReader(fh):
            k = (r['REF_AREA'], r['DATA_TYPE'], r['TYPE_OF_CROP'], int(r['TIME_PERIOD']))
            if k in v:
                ferma('riga doppia %s in %s' % (k, os.path.basename(f)))
            v[k] = float(r['OBS_VALUE'])
            eu[r['TYPE_OF_CROP']] = r['NOTE_TYPE_OF_CROP_EUCODE']
    return v, eu


V, EU = leggi(F2)
V1, _ = leggi(F1)


def ha(t, cods, a, src=V, tipo='ART'):
    tot = 0.0
    for c in cods:
        k = (t, tipo, c, a)
        if k not in src:
            ferma('manca %s' % (k,))
        tot += src[k]
    return tot


# 1-2-3: serie complete, secondo file uguale, province <= regione <= Italia
celle = 0
for chiave, nome, cods, eus in COLTURE:
    for c, e in zip(cods, eus):
        if EU.get(c) != e:
            ferma('codice europeo di %s: %s invece di %s' % (c, EU.get(c), e))
    for a in ANNI:
        x = [ha(t, cods, a) for t in TER]
        if not (x[0] <= x[1] <= x[2]):
            ferma('%s %d: provincia %s, Lombardia %s, Italia %s' % (chiave, a, x[0], x[1], x[2]))
        for t in TER:
            for c in cods:
                k = (t, 'ART', c, a)
                if V1.get(k) != V[k]:
                    ferma('secondo file diverso in %s' % (k,))
                celle += 1
print('controlli 1-3: %d celle, serie complete, secondo file identico, provincia <= Lombardia <= Italia' % celle)

# 4: codici europei non annidati (stesso ramo = uno e' prefisso dell'altro senza gli zeri finali)
tutti = [e for _, _, _, eus in COLTURE for e in eus]
for i, a_ in enumerate(tutti):
    for b_ in tutti[i + 1:]:
        pa, pb = a_.rstrip('0'), b_.rstrip('0')
        if pa.startswith(pb) or pb.startswith(pa):
            ferma('codici annidati %s e %s' % (a_, b_))
print('controllo 4: codici europei in rami diversi', tutti)

# 5: padre >= figlio dove ci sono tutti e due
n5 = 0
for t in TER:
    for a in ANNI:
        p, f = V.get((t, 'ART', 'COMMEAT', a)), V.get((t, 'ART', 'PIGWETWINT', a))
        if p is not None and f is not None:
            n5 += 1
            if f > p + 0.5:
                ferma('frumento d\'inverno %s > frumento tenero %s (%s %d)' % (f, p, t, a))
print('controllo 5: frumento tenero >= frumento tenero d\'inverno in %d casi' % n5)

# 6: resa del riso
for t in TER:
    for a in ANNI:
        resa = ha(t, ['RICE'], a, tipo='TP_QUIN_EXT') / ha(t, ['RICE'], a)
        if not 40 <= resa <= 80:
            ferma('resa del riso %s %d: %.1f q/ha' % (t, a, resa))
print('controllo 6: resa del riso tra 40 e 80 quintali per ettaro')

# 7: numeri dell'idea
r25, ri25 = ha('ITC45', ['RICE'], 2025), ha('IT', ['RICE'], 2025)
if r25 != 12828 or round(r25 / ri25 * 100, 1) != 5.5:
    ferma('riso 2025: %s ettari, %.2f%%' % (r25, r25 / ri25 * 100))
print('controllo 7: riso 2025 provincia %d ettari = %.2f%% dell\'Italia' % (r25, r25 / ri25 * 100))

# quote della provincia sulla Lombardia nel 2009 e nel 2010 (cambio di confini)
quote = {}
for chiave, nome, cods, _ in COLTURE:
    quote[chiave] = {str(a): round(ha('ITC45', cods, a) / ha('ITC4', cods, a) * 100, 1) for a in (2008, 2009, 2010, 2011)}
print('quota provincia/Lombardia 2008-2011:', quote)
for k in ('mais', 'frumento', 'prati'):
    if not quote[k]['2010'] < quote[k]['2009'] - 1:
        ferma('salto 2009-2010 atteso per %s non trovato' % k)

# confronto con l'indagine a campione 2023 (non blocca)
spa = {}
with open(FSPA, encoding='utf-8', newline='') as fh:
    for r in csv.DictReader(fh):
        if r['DATA_TYPE'] == 'ARU':
            spa[(r['REF_AREA'], r['TYPE_OF_CROP'])] = float(r['OBS_VALUE'])
confronto = {}
for t in ('IT', 'ITC4'):
    for c_spa, cods in (('MAIZE', ['MAIZE']), ('RICE', ['RICE']), ('MAIZGRE', ['CEROIS'])):
        a_ = spa[(t, c_spa)]
        b_ = ha(t, cods, 2023)
        confronto['%s_%s' % (t, c_spa)] = {'indagine_aziende_2023': round(a_), 'stime_coltivazioni_2023': round(b_)}
        print('confronto 2023 %s %s: indagine aziende %.0f, stime coltivazioni %.0f (%+.1f%%)' % (t, c_spa, a_, b_, (a_ / b_ - 1) * 100))
d_mais = abs(spa[('IT', 'MAIZE')] / ha('IT', ['MAIZE'], 2023) - 1)
if d_mais > 0.05:
    ferma('mais da granella Italia 2023: le due indagini differiscono del %.1f%%' % (d_mais * 100))

# somma delle sei colture in provincia (rami diversi): 2012 e 2025, per il confronto col suolo consumato 2012-2025
sei = {str(a): round(sum(ha('ITC45', cods, a) for _, _, cods, _ in COLTURE)) for a in (2010, 2012, 2025)}

colture = []
for chiave, nome, cods, eus in COLTURE:
    o = {'k': chiave, 'nome': nome, 'codici_istat': cods, 'codici_eu': eus,
         'ha': {t: [round(ha(t, cods, a)) for a in ANNI] for t in TER}}
    v26 = [V.get(('ITC45', 'ART', c, 2026)) for c in cods]
    o['ha_2026_provvisorio_provincia'] = round(sum(v26)) if all(x is not None for x in v26) else None
    colture.append(o)

riso_q = {t: round(ha(t, ['RICE'], 2025, tipo='TP_QUIN_EXT')) for t in TER}
out = {
    'fonte': 'ISTAT, stime delle superfici e produzioni delle coltivazioni agrarie (DCSP_COLTIVAZIONI), CC BY 4.0, scaricate il 2 dicembre 2026',
    'anni': ANNI,
    'territori': {'ITC45': 'Provincia di Milano', 'ITC4': 'Lombardia', 'IT': 'Italia'},
    'colture': colture,
    'riso_quintali_2025': riso_q,
    'sei_colture_provincia_ha': sei,
    'quota_provincia_su_lombardia_pc': quote,
    'confronto_indagine_aziende_2023': confronto,
    'mais_granella_2006_confini_vecchi': round(ha('ITC45', ['MAIZE'], 2006)),
}
os.makedirs(OUT, exist_ok=True)
with open(os.path.join(OUT, 'coltivazioni.json'), 'w', encoding='utf-8', newline='\n') as fh:
    json.dump(out, fh, ensure_ascii=False, separators=(',', ':'))
with open(os.path.join(OUT, 'coltivazioni_2010_2025.csv'), 'w', encoding='utf-8', newline='') as fh:
    w = csv.writer(fh, delimiter=';', lineterminator='\n')
    w.writerow(['coltura', 'codici_eu', 'territorio', 'anno', 'ettari'])
    for o in colture:
        for t in TER:
            for a, x in zip(ANNI, o['ha'][t]):
                w.writerow([o['nome'], '+'.join(o['codici_eu']), out['territori'][t], a, x])
print('scritti coltivazioni.json e coltivazioni_2010_2025.csv; sei colture in provincia:', sei)
for o in colture:
    h = o['ha']
    print('%-18s prov %6d -> %6d (%+.0f%%)  Lomb %+.0f%%  Italia %+.0f%%  2026 prov: %s' % (
        o['nome'], h['ITC45'][0], h['ITC45'][-1], (h['ITC45'][-1] / h['ITC45'][0] - 1) * 100,
        (h['ITC4'][-1] / h['ITC4'][0] - 1) * 100, (h['IT'][-1] / h['IT'][0] - 1) * 100, o['ha_2026_provvisorio_provincia']))
