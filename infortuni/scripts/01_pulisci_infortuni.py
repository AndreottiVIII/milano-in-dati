"""Infortuni INAIL, provincia di Milano (luogo di accadimento = 015): dai file grezzi ai conteggi.

Uso:  python -I -X utf8 01_pulisci_infortuni.py [cartella_zip]
Legge gli zip INAIL (open data, CC BY 4.0) e per ogni anno dell'infortunio usa il file piu' recente che lo copre:
  2010-2014 storico_2015, 2015-2019 storico_2020, 2020 storico_2021, 2021-2025 semestrale (rilevazione 30/04/2026).
Non scrive nessuna riga di persona: l'identificativo dell'infortunato non viene mai letto in uscita, solo conteggiato.
Scrive in ../pulito/:
  cubo_milano.csv         conteggi per anno x genere x fascia di eta x nato all'estero x in itinere x gestione x settore x esito x decesso
  mesi_giorni_milano.csv  conteggi per anno x mese x giorno della settimana (con quanti in itinere)
  controlli_milano.json   controlli: righe lette, duplicati, confronti tra file
E in ../raw/fonti.csv i riferimenti ai file originali (indirizzo, data di rilevazione, impronta).
"""
import csv, sys, os, json, zipfile, hashlib, collections, datetime, io

QUI = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(os.path.dirname(QUI), 'pulito')
RAW = os.path.join(os.path.dirname(QUI), 'raw')
BASE = sys.argv[1] if len(sys.argv) > 1 else r'C:\Users\davide\Desktop\ClaudeTower\milano-in-dati\_esplorazione\dati_nuovi\inail_infortuni_2026'
MI = '015'
URL = 'https://dati.inail.it/opendata/downloads/'
FONTI = [
    # nome zip, anni presi da questo file, indirizzo originale
    ('storico_2015.zip', range(2010, 2015), URL + 'dati_storici/2015/semestrale/02/daticoncadenzasemestraleinfortuni/zip/DatiConCadenzaSemestraleInfortuniLombardia_csv.zip'),
    ('storico_2020.zip', range(2015, 2020), URL + 'dati_storici/2020/semestrale/02/daticoncadenzasemestraleinfortuni/zip/DatiConCadenzaSemestraleInfortuniLombardia_csv.zip'),
    ('storico_2021.zip', range(2020, 2021), URL + 'dati_storici/2021/semestrale/02/daticoncadenzasemestraleinfortuni/zip/DatiConCadenzaSemestraleInfortuniLombardia_csv.zip'),
    ('DatiConCadenzaSemestraleInfortuniLombardia_csv.zip', range(2021, 2026), URL + 'daticoncadenzasemestraleinfortuni/zip/DatiConCadenzaSemestraleInfortuniLombardia_csv.zip'),
]
MENSILE = ('DatiConCadenzaMensileInfortuniLombardia_csv.zip', URL + 'daticoncadenzamensileinfortuni/zip/DatiConCadenzaMensileInfortuniLombardia_csv.zip')

# settore: lettera ATECO di primo livello dalla tabella di decodifica INAIL
ateco = {}
with open(os.path.join(BASE, 'tipologiche', 'SettoreAttivitaEconomica.csv'), encoding='latin-1') as f:
    for r in csv.DictReader(f, delimiter=';'):
        ateco[r['SettoreAttivitaEconomica']] = r['CodiceAtecoLiv1']


def fascia(e):
    try:
        e = int(e)
    except ValueError:
        return 'nd'
    if e < 0 or e > 110:
        return 'nd'
    if e < 15: return '00-14'
    if e >= 70: return '70+'
    a = (e // 5) * 5
    return '%02d-%02d' % (a, a + 4)


def righe(zipname):
    zf = zipfile.ZipFile(os.path.join(BASE, zipname))
    with zf.open(zf.infolist()[0]) as raw:
        for r in csv.DictReader(io.TextIOWrapper(raw, encoding='latin-1', newline=''), delimiter=';'):
            if r['LuogoAccadimento'] == MI:
                yield r


def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


cubo = collections.Counter()
mg = collections.Counter()
ctrl = {'file': {}}
for zipname, anni, url in FONTI:
    letti = 0; usati = 0; dup = 0; visti = set(); anni_file = collections.Counter(); ril = collections.Counter()
    for r in righe(zipname):
        letti += 1
        ril[r['DataRilevazione']] += 1
        d = r['DataAccadimento']
        try:
            dt = datetime.datetime.strptime(d, '%d/%m/%Y')
        except ValueError:
            continue
        anni_file[dt.year] += 1
        if dt.year not in anni:
            continue
        cid = r['IdentificativoCaso']
        if cid in visti:
            dup += 1
        visti.add(cid)
        usati += 1
        dec = r['DecisioneIstruttoriaEsitoMortale'].strip() if r['DataMorte'].strip() else ''
        chiave = (dt.year, r['Genere'] or 'nd', fascia(r['Eta']),
                  'estero' if r['LuogoNascita'] not in ('ITAL', '') else ('italia' if r['LuogoNascita'] == 'ITAL' else 'nd'),
                  'itinere' if r['ModalitaAccadimento'] == 'S' else 'lavoro',
                  r['Gestione'] or 'nd', ateco.get(r['SettoreAttivitaEconomica'], 'ND'),
                  r['DefinizioneAmministrativa'] or 'nd', 'decesso' if r['DataMorte'].strip() else '-', dec)
        cubo[chiave] += 1
        k2 = (dt.year, dt.month, dt.weekday())
        mg[k2 + ('t',)] += 1
        if r['ModalitaAccadimento'] == 'S':
            mg[k2 + ('i',)] += 1
    ctrl['file'][zipname] = {'righe_milano': letti, 'usate': usati, 'casi_ripetuti': dup, 'rilevazione': dict(ril), 'righe_per_anno': dict(sorted(anni_file.items()))}
    print(zipname, letti, usati, 'ripetuti', dup, dict(ril))

# 2025 anche dal file mensile (rilevazione piu' recente), solo come confronto
tot = collections.Counter(); itin = collections.Counter()
rilm = collections.Counter()
for r in righe(MENSILE[0]):
    rilm[r['DataRilevazione']] += 1
    try:
        dt = datetime.datetime.strptime(r['DataAccadimento'], '%d/%m/%Y')
    except ValueError:
        continue
    tot[(dt.year, dt.month)] += 1
ctrl['mensile'] = {'rilevazione': dict(rilm), 'per_anno_mese': {'%d-%02d' % k: v for k, v in sorted(tot.items())}}
print('mensile', dict(rilm), {y: sum(v for (a, m), v in tot.items() if a == y) for y in (2024, 2025, 2026)})

os.makedirs(OUT, exist_ok=True)
with open(os.path.join(OUT, 'cubo_milano.csv'), 'w', encoding='utf-8', newline='') as f:
    w = csv.writer(f, delimiter=';')
    w.writerow(['anno', 'genere', 'fascia_eta', 'nascita', 'modalita', 'gestione', 'settore', 'esito', 'decesso', 'decisione_decesso', 'denunce'])
    for k in sorted(cubo):
        w.writerow(list(k) + [cubo[k]])
with open(os.path.join(OUT, 'mesi_giorni_milano.csv'), 'w', encoding='utf-8', newline='') as f:
    w = csv.writer(f, delimiter=';')
    w.writerow(['anno', 'mese', 'giorno_settimana_0lun', 'denunce', 'di_cui_in_itinere'])
    for k in sorted({x[:3] for x in mg}):
        w.writerow(list(k) + [mg[k + ('t',)], mg[k + ('i',)]])
json.dump(ctrl, open(os.path.join(OUT, 'controlli_milano.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

os.makedirs(RAW, exist_ok=True)
with open(os.path.join(RAW, 'fonti.csv'), 'w', encoding='utf-8', newline='') as f:
    w = csv.writer(f, delimiter=';')
    w.writerow(['file', 'anni_usati', 'indirizzo', 'byte', 'sha256'])
    for zipname, anni, url in FONTI + [(MENSILE[0], 'solo confronto 2025-2026', MENSILE[1])]:
        p = os.path.join(BASE, zipname)
        w.writerow([zipname, '%s' % (('%d-%d' % (anni[0], anni[-1])) if not isinstance(anni, str) else anni), url, os.path.getsize(p), sha(p)])
print('righe del cubo', len(cubo))
