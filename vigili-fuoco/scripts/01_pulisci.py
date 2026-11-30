"""Vigili del fuoco: interventi per tipo e per mese, comando provinciale di Milano (= tutta la provincia), 2019-2026.
Fonte: Corpo nazionale dei Vigili del fuoco, portale open data (https://opendata.vigilfuoco.it/), licenza CC BY 4.0.
Popolazione: ISTAT, residenti al 1 gennaio per provincia (demo.istat.it), CC BY 4.0.
Legge raw/ (zip scaricati da 00_scarica.py e 02_scarica_popolazione.py), scrive pulito/ e i file della pagina in docs/vigili-fuoco/data/.
Uso: python -I -X utf8 vigili-fuoco/scripts/01_pulisci.py
Si puo' rilanciare quando si vuole: non ha stato, rifa' tutto da raw/."""
import csv, glob, io, json, os, zipfile, collections, datetime, statistics

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))      # .../milano-in-dati/vigili-fuoco
ROOT = os.path.dirname(BASE)
RAW = os.path.join(BASE, 'raw')
PUL = os.path.join(BASE, 'pulito')
OUT = os.path.join(ROOT, 'docs', 'vigili-fuoco', 'data')
for d in (PUL, OUT):
    os.makedirs(d, exist_ok=True)

MESI = ['Gennaio', 'Febbraio', 'Marzo', 'Aprile', 'Maggio', 'Giugno', 'Luglio', 'Agosto', 'Settembre', 'Ottobre', 'Novembre', 'Dicembre']
ANNI = list(range(2019, 2027))
ANNO_RIF = 2024          # ultimo anno intero con dati completi (vedi NOTE.md)
MEDIA_DA, MEDIA_A = 2022, 2024   # anni per il "mese tipico"

# tipo -> (cartella, filtro sul dettaglio o None, nome breve)
TIPI = [
    ('soccorso', 'interventi-effettuati-del-tipo-soccorsi-e-salvataggi', 'Soccorso a persone', 'Soccorso a persone'),
    ('incendi', 'interventi-effettuati-del-tipo-incendi-ed-esplosioni', None, 'Incendi ed esplosioni'),
    ('porte', 'interventi-effettuati-del-tipo-aperture-porte-e-finestre', None, 'Porte e finestre da aprire'),
    ('ascensori', 'interventi-effettuati-per-il-tipo-ascensori-bloccati', None, 'Ascensori bloccati'),
    ('stradali', 'interventi-effettuati-del-tipo-incidenti-stradali', None, 'Incidenti stradali'),
    ('acqua', 'interventi-effettuati-del-tipo-acqua', None, 'Danni d\'acqua e allagamenti'),
    ('insetti', 'interventi-effettuati-per-il-tipo-bonifica-da-insetti', None, 'Nidi di vespe e insetti'),
    ('alberi', 'interventi-effettuati-del-tipo-alberi-pericolanti', None, 'Alberi pericolanti'),
    ('gas', 'interventi-effettuati-del-tipo-fuga-di-gas', None, 'Fughe di gas'),
    ('animali', 'interventi-effettuati-per-il-tipo-salvataggio-animali', None, 'Animali salvati'),
    ('statica', 'interventi-effettuati-del-tipo-statica', None, 'Crolli e dissesti'),
    ('falsi', 'interventi-effettuati-del-tipo-falso-allarme', None, 'Falsi allarmi'),
]
MACRO = 'interventi-di-soccorso-tecnico-urgente-distribuiti-per-categorie-di-macrofamiglia'

# province da confrontare: nome nel file VVF -> (nome ISTAT, nome per la pagina)
PROVINCE = [('MILANO', 'Milano'), ('ROMA', 'Roma'), ('NAPOLI', 'Napoli'), ('TORINO', 'Torino'), ('PALERMO', 'Palermo'),
            ('BARI', 'Bari'), ('CATANIA', 'Catania'), ('BOLOGNA', 'Bologna'), ('FIRENZE', 'Firenze'), ('GENOVA', 'Genova')]


def righe_zip(f):
    z = zipfile.ZipFile(f)
    for n in z.namelist():
        if n.lower().endswith('.csv'):
            testo = z.read(n).decode('utf-8-sig', 'replace')
            for r in csv.DictReader(io.StringIO(testo), delimiter=';'):
                yield r


def carica(cartella, filtro=None):
    """-> lista (anno, mese, provincia, n) senza intestazioni sbagliate; filtro = dettaglio tipologia"""
    out = []
    for f in sorted(glob.glob(os.path.join(RAW, cartella, '*.zip'))):
        for r in righe_zip(f):
            if filtro and r.get('DETTAGLIO TIPOLOGIA', '').strip() != filtro:
                continue
            try:
                a = int(r['ANNO']); m = MESI.index(r['MESE'].strip().capitalize()) + 1; n = int(r['NUMERO INTERVENTI'])
            except (ValueError, KeyError):
                continue
            out.append((a, m, r['COMANDO PROVINCIALE'].strip().upper(), n))
    return out


def popolazione():
    """-> {anno: {provincia ISTAT: residenti al 1 gennaio}} e {anno: totale Italia}"""
    pop, ita = {}, {}
    for a in range(2019, 2027):
        z = zipfile.ZipFile(os.path.join(RAW, 'istat', 'POSAS_%d_Province.zip' % a))
        t = z.read(z.namelist()[0]).decode('utf-8-sig').splitlines()
        rd = csv.reader(t[1:], delimiter=';')
        next(rd)
        d = {}
        for r in rd:
            if len(r) >= 4 and r[2] == '999':
                d[r[1]] = int(r[-1])
        pop[a] = d; ita[a] = sum(d.values())
    return pop, ita


def serie_mensile(righe, prov='MILANO'):
    d = collections.defaultdict(int)
    for a, m, p, n in righe:
        if p == prov:
            d[(a, m)] += n
    return d


def main():
    dati = {}
    for k, cart, filtro, nome in TIPI:
        dati[k] = carica(cart, filtro)
    macro = carica(MACRO)

    # ---------- 1. serie mensili di Milano, per tipo ----------
    mens = {k: serie_mensile(dati[k]) for k in dati}
    mens['totale'] = serie_mensile(macro)

    # ---------- 2. controlli: dove i dati si interrompono (confronto con lo stesso mese dell'anno prima, tutta Italia) ----------
    ita = {}
    for k in list(dati) + ['totale']:
        src = macro if k == 'totale' else dati[k]
        d = collections.defaultdict(int)
        for a, m, p, n in src:
            d[(a, m)] += n
        ita[k] = d
    rotture = {}
    for k in ita:
        prima = None
        for a in (2025, 2026):
            for m in range(1, 13):
                v, v0 = ita[k].get((a, m), 0), ita[k].get((a - 1, m), 0)
                if v0 and v < 0.6 * v0 and prima is None and (a, m) <= (2026, 8) and (a, m) >= (2025, 6):
                    prima = (a, m)
        rotture[k] = prima

    # ---------- 3. tabella lunga ----------
    with open(os.path.join(OUT, 'interventi_milano_mensili.csv'), 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f, delimiter=';')
        w.writerow(['tipo', 'anno', 'mese', 'interventi_provincia_milano', 'dati_completi'])
        nomi = {k: nome for k, c, fl, nome in TIPI}; nomi['totale'] = 'Tutti gli interventi'
        for k in ['totale'] + [t[0] for t in TIPI]:
            for a in ANNI:
                for m in range(1, 13):
                    if (a, m) in mens[k]:
                        w.writerow([nomi[k], a, m, mens[k][(a, m)], 'si' if (a < 2025 or (a == 2025 and m <= 5)) else 'no'])
    # una copia in pulito/
    import shutil
    shutil.copy(os.path.join(OUT, 'interventi_milano_mensili.csv'), os.path.join(PUL, 'interventi_milano_mensili.csv'))

    # ---------- 4. per anno ----------
    def anno(k, a):
        return sum(mens[k].get((a, m), 0) for m in range(1, 13))
    def mese_tipico(k):
        # valore di mezzo (mediana) dei tre anni: un solo mese eccezionale (per esempio il temporale del luglio 2023) non sposta il mese tipico
        return [statistics.median([mens[k].get((a, m), 0) for a in range(MEDIA_DA, MEDIA_A + 1)]) for m in range(1, 13)]
    tipi_out = []
    for k in ['totale'] + [t[0] for t in TIPI]:
        ya = {a: anno(k, a) for a in range(2019, 2025)}
        m24 = [mens[k].get((ANNO_RIF, m), 0) for m in range(1, 13)]
        tip = mese_tipico(k)
        media = sum(tip) / 12
        idx = [round(v / media * 100) if media else 0 for v in tip]
        itm = [statistics.median([ita[k].get((a, m), 0) for a in range(MEDIA_DA, MEDIA_A + 1)]) for m in range(1, 13)]
        itmed = sum(itm) / 12
        g5_25 = sum(mens[k].get((2025, m), 0) for m in range(1, 6)); g5_24 = sum(mens[k].get((2024, m), 0) for m in range(1, 6))
        tipi_out.append({
            'k': k, 'nome': nomi[k], 'anni': ya, 'mesi_2024': m24, 'mesi_tipici': [round(v, 1) for v in tip], 'indice_mesi': idx,
            'italia_indice_mesi': [round(v / itmed * 100) if itmed else 0 for v in itm],
            'mese_max': idx.index(max(idx)) + 1, 'mese_min': idx.index(min(idx)) + 1,
            'gen_mag_2024': g5_24, 'gen_mag_2025': g5_25,
            'rottura_italia': list(rotture[k]) if rotture[k] else None,
            'mesi_per_anno': {str(a): [mens[k].get((a, m)) for m in range(1, 13)] for a in ANNI},
        })

    # ---------- 5. province per abitante ----------
    pop, popita = popolazione()
    prov_out = []
    for vv, nome in PROVINCE:
        tot = {}
        for k in ['totale'] + [t[0] for t in TIPI]:
            src = macro if k == 'totale' else dati[k]
            tot[k] = sum(n for a, m, p, n in src if p == vv and a == ANNO_RIF)
        p0 = pop[ANNO_RIF][nome]; p1 = pop[ANNO_RIF + 1][nome]
        pm = (p0 + p1) / 2
        prov_out.append({'nome': nome, 'pop_1gen2024': p0, 'pop_1gen2025': p1, 'pop_media': round(pm), 'n': tot,
                         'per_10mila': {k: round(v / pm * 10000, 2) for k, v in tot.items()}})
    pmi = (popita[ANNO_RIF] + popita[ANNO_RIF + 1]) / 2
    ita_tot = {}
    for k in ['totale'] + [t[0] for t in TIPI]:
        src = macro if k == 'totale' else dati[k]
        ita_tot[k] = sum(n for a, m, p, n in src if a == ANNO_RIF)
    italia = {'nome': 'Italia', 'pop_media': round(pmi), 'n': ita_tot, 'per_10mila': {k: round(v / pmi * 10000, 2) for k, v in ita_tot.items()}}

    # i comandi che compaiono nei file (per verificare i nomi)
    nomi_comandi = sorted({p for a, m, p, n in dati['incendi']})

    # ---------- 6. pioggia di Milano (dal sito), per mese ----------
    pi = []
    for a in range(2019, 2026):
        fp = os.path.join(ROOT, 'docs', 'pioggia', 'data', 'anni', '%d.json' % a)
        if not os.path.exists(fp):
            continue
        v = json.load(open(fp, encoding='utf-8'))['v']
        d0 = datetime.date(a, 1, 1)
        mm = collections.defaultdict(float); gmax = collections.defaultdict(float); g30 = collections.defaultdict(int)
        for i, x in enumerate(v):
            if x is None or x < 0:
                continue
            dd = d0 + datetime.timedelta(days=i)
            mm[dd.month] += x; gmax[dd.month] = max(gmax[dd.month], x)
            if x >= 30:
                g30[dd.month] += 1
        for m in range(1, 13):
            pi.append({'anno': a, 'mese': m, 'mm': round(mm[m], 1), 'max_giorno': round(gmax[m], 1), 'giorni_30': g30[m],
                       'alberi': mens['alberi'].get((a, m)), 'acqua': mens['acqua'].get((a, m))})

    # i due modi di contare gli stessi tipi nel 2025: scheda dedicata e voce della scheda dei soccorsi (per il controllo)
    soc = carica('interventi-effettuati-del-tipo-soccorsi-e-salvataggi')  # tutte le voci
    det25 = collections.defaultdict(int)
    for f in sorted(glob.glob(os.path.join(RAW, 'interventi-effettuati-del-tipo-soccorsi-e-salvataggi', '*2025.zip'))):
        for r in righe_zip(f):
            if r['COMANDO PROVINCIALE'].strip().upper() == 'MILANO':
                det25[r['DETTAGLIO TIPOLOGIA'].strip()] += int(r['NUMERO INTERVENTI'])
    conf25 = {'ascensori': [anno('ascensori', 2025), det25['Ascensori bloccati']], 'animali': [anno('animali', 2025), det25['Salvataggio animali']]}
    # 2019-2024: la voce dei soccorsi e la scheda dedicata coincidono?
    coincide = True
    for k, voce in (('ascensori', 'Ascensori bloccati'), ('animali', 'Salvataggio animali'), ('insetti', 'Bonifica da insetti'), ('soccorso', 'Soccorso a persone')):
        for a_ in range(2019, 2025):
            v = sum(n for aa, m, p, n in carica('interventi-effettuati-del-tipo-soccorsi-e-salvataggi', voce) if p == 'MILANO' and aa == a_)
            if v != anno(k, a_):
                coincide = False
    out = {
        'confronto_2025': conf25, 'schede_coincidono_2019_2024': coincide,
        'meta': {'anno_rif': ANNO_RIF, 'media_da': MEDIA_DA, 'media_a': MEDIA_A, 'scaricato': '2026-11-30',
                 'ultimo_mese_2026': max(m for (a, m) in mens['incendi'] if a == 2026),
                 'ultimo_mese_ok_2025': 5, 'comandi_nei_file': len(nomi_comandi), 'anni': list(range(2019, 2025))},
        'tipi': tipi_out, 'province': prov_out, 'italia': italia, 'pioggia': pi,
        'nazione_ascensori': [ita['ascensori'][(2024, 8)], ita['ascensori'][(2025, 8)]],
        'nazione_porte': [ita['porte'][(2024, 8)], ita['porte'][(2025, 8)]],
    }
    with open(os.path.join(OUT, 'riepilogo.json'), 'w', encoding='utf-8') as f:
        json.dump(out, f, ensure_ascii=False, separators=(',', ':'))
    with open(os.path.join(PUL, 'riepilogo.json'), 'w', encoding='utf-8') as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    # tabelle per chi scarica
    with open(os.path.join(OUT, 'province_per_abitante_2024.csv'), 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f, delimiter=';')
        w.writerow(['provincia', 'residenti_media_2024_2025'] + [nomi[k] + ' (totale 2024)' for k in ['totale'] + [t[0] for t in TIPI]] +
                   [nomi[k] + ' (ogni 10.000 abitanti)' for k in ['totale'] + [t[0] for t in TIPI]])
        for p in prov_out + [italia]:
            ks = ['totale'] + [t[0] for t in TIPI]
            w.writerow([p['nome'], p['pop_media']] + [p['n'][k] for k in ks] + [str(p['per_10mila'][k]).replace('.', ',') for k in ks])
    with open(os.path.join(OUT, 'interventi_per_anno_2019_2024.csv'), 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f, delimiter=';')
        w.writerow(['tipo'] + list(range(2019, 2025)) + ['variazione_2024_su_2019_%', 'gen-mag_2024', 'gen-mag_2025', 'variazione_gen-mag_%'])
        for t in tipi_out:
            y = t['anni']
            var = round((y[2024] / y[2019] - 1) * 100, 1) if y[2019] else ''
            v5 = round((t['gen_mag_2025'] / t['gen_mag_2024'] - 1) * 100, 1) if t['gen_mag_2024'] else ''
            w.writerow([t['nome']] + [y[a] for a in range(2019, 2025)] + [str(var).replace('.', ','), t['gen_mag_2024'], t['gen_mag_2025'], str(v5).replace('.', ',')])
    with open(os.path.join(PUL, 'controlli.json'), 'w', encoding='utf-8') as f:
        json.dump({'rotture_italia_primo_mese_sotto_60pct': {k: v for k, v in rotture.items()},
                   'comandi': nomi_comandi,
                   'italia_mensile_2025': {k: [ita[k].get((2025, m), 0) for m in range(1, 13)] for k in ita},
                   'italia_mensile_2024': {k: [ita[k].get((2024, m), 0) for m in range(1, 13)] for k in ita}}, f, ensure_ascii=False, indent=1)
    print('scritto', OUT)
    print('rotture', rotture)
    for t in tipi_out:
        print(t['nome'], t['anni'], 'mese max', t['mese_max'], 'gen-mag 24/25', t['gen_mag_2024'], t['gen_mag_2025'])


if __name__ == '__main__':
    main()
