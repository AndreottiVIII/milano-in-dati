"""Dagli studi scaricati (raw/italia) ai file della pagina Ospedali: capitolo «Gli studi clinici».
Fonte: ClinicalTrials.gov, National Library of Medicine (Stati Uniti), API v2, scaricata il 10 dicembre 2026.
Un centro è «a Milano» se la città scritta nello studio è il comune di Milano (Milan, Milano e le varianti con l'indirizzo; Rozzano, San Donato ecc. no).
Uno studio conta una volta per città, anche se lì ha più centri. Anno = anno di inizio dello studio (2000-2025).
Scrive in docs/ospedali/data/: studi_clinici.json (i numeri dei grafici) e cinque tabelle studi_clinici_*.csv. Riprende da zero in pochi secondi.
Uso: python -I -X utf8 studi-clinici/scripts/03_dati.py"""
import os, gzip, json, glob, csv, collections, importlib.util
QUI = os.path.dirname(os.path.abspath(__file__)); RAD = os.path.dirname(os.path.dirname(QUI))
RAW = os.path.join(RAD, 'studi-clinici', 'raw'); OUT = os.path.join(RAD, 'docs', 'ospedali', 'data')
sp = importlib.util.spec_from_file_location('norma', os.path.join(QUI, 'norma.py')); N = importlib.util.module_from_spec(sp); sp.loader.exec_module(N)
DATA_SCARICO = '10 dicembre 2026'
FUORI = {'Humanitas', 'Policlinico San Donato'}   # strutture scritte «Milano» negli studi ma fuori dal comune (Rozzano, San Donato Milanese)
SCRITTO = collections.defaultdict(collections.Counter)   # come compare il nome nella fonte
ANNI = list(range(2000, 2026))
CITTA4 = ['Milano', 'Roma', 'Napoli', 'Bologna']
CITTA_ALTRE = ['Torino', 'Firenze', 'Genova', 'Padova']

def carica():
    R = []
    for f in sorted(glob.glob(os.path.join(RAW, 'italia', 'pag_*.json.gz'))):
        for s in json.loads(gzip.open(f, 'rt', encoding='utf-8').read())['studies']:
            p = s['protocolSection']; L = [l for l in p.get('contactsLocationsModule', {}).get('locations', []) if l.get('country') == 'Italy']
            if not L: continue
            sd = p['statusModule'].get('startDateStruct', {}).get('date'); ds = p.get('designModule', {})
            sc = p['sponsorCollaboratorsModule']['leadSponsor']
            citta = {N.citta(l.get('city')) for l in L}
            strut = {}
            for l in L:
                if N.citta(l.get('city')) == 'Milano':
                    n, t = N.struttura(l.get('facility')); strut[n] = t
                    if n and n != 'altro': SCRITTO[n][(l.get('facility') or '').strip()] += 1
            R.append(dict(id=p['identificationModule']['nctId'], y=int(sd[:4]) if sd else None, citta=citta, mi='Milano' in citta, strut=strut,
                          cls=sc['class'], sp=sc['name'], ph=tuple(ds.get('phases', [])), ty=ds.get('studyType', ''),
                          anc={a['term'] for a in s.get('derivedSection', {}).get('conditionBrowseModule', {}).get('ancestors', [])},
                          mesh={a['term'] for a in s.get('derivedSection', {}).get('conditionBrowseModule', {}).get('meshes', [])}))
    return R

def q(a, b): return round(100.0 * a / b, 1) if b else None

def main():
    R = carica(); tot = len(R); MI = [r for r in R if r['mi']]
    query = set(open(os.path.join(RAW, 'milan_query_nct.txt')).read().split())
    out = {'scarico': DATA_SCARICO, 'italia': tot, 'milano': len(MI), 'roma': sum(1 for r in R if 'Roma' in r['citta']), 'query_milan': len(query)}
    # --- città nel tempo
    totc = collections.Counter(c for r in R for c in r['citta'])
    out['citta_tot'] = [{'c': c, 'n': totc[c]} for c in ['Milano', 'Roma', 'Napoli', 'Bologna', 'Torino', 'Firenze', 'Genova', 'Padova', 'Pavia', 'Pisa']]
    anni = []
    for y in ANNI:
        a = [r for r in R if r['y'] == y]; row = {'y': y, 'it': len(a)}
        for c in CITTA4 + CITTA_ALTRE: row[c] = sum(1 for r in a if c in r['citta'])
        anni.append(row)
    out['anni'] = anni
    # --- strutture
    named = collections.Counter(); named15 = collections.Counter(); tipo = {}
    solo_anon = 0; con_nome = 0
    for r in MI:
        ns = {n for n in r['strut'] if n and n != 'altro'}
        for n in ns:
            named[n] += 1; tipo[n] = r['strut'][n]
            if r['y'] and r['y'] >= 2015: named15[n] += 1
        if ns: con_nome += 1
        elif all(n == '' for n in r['strut']): solo_anon += 1
    out['strutture'] = [{'n': n, 't': tipo[n], 'studi': c, 'dal2015': named15[n], 'fuori': n in FUORI} for n, c in named.most_common()]
    out['strutture_info'] = {'con_nome': con_nome, 'solo_anonimi': solo_anon, 'altro': len(MI) - con_nome - solo_anon}
    # --- gruppi (malattie e fasi): quota degli studi italiani che hanno un centro a Milano
    MAL = [('Neoplasms', 'Tumori'), ('Hemic and Lymphatic Diseases', 'Sangue e sistema linfatico'), ('Skin and Connective Tissue Diseases', 'Pelle e tessuti connettivi'),
           ('Immune System Diseases', 'Sistema immunitario'), ('Genetic Diseases, Inborn', 'Malattie genetiche'), ('Digestive System Diseases', 'Apparato digerente'),
           ('Endocrine System Diseases', 'Ghiandole endocrine'), ('Respiratory Tract Diseases', 'Apparato respiratorio'), ('Urogenital Diseases', 'Reni, vie urinarie e genitali'),
           ('Infections', 'Infezioni'), ('Nervous System Diseases', 'Sistema nervoso'), ('Cardiovascular Diseases', 'Cuore e vasi'),
           ('Nutritional and Metabolic Diseases', 'Metabolismo e nutrizione'), ('Musculoskeletal Diseases', 'Ossa e muscoli'), ('Mental Disorders', 'Disturbi mentali')]
    gruppi = []
    for k, nome in MAL:
        a = [r for r in R if k in r['anc']]; gruppi.append({'tipo': 'malattia', 'k': k, 'nome': nome, 'it': len(a), 'mi': sum(1 for r in a if r['mi'])})
    con_mesh = [r for r in R if r['anc']]
    out['mesh'] = {'it': len(con_mesh), 'mi': sum(1 for r in con_mesh if r['mi']), 'milano_senza': sum(1 for r in MI if not r['anc'])}
    FASI = [('F1', 'Fase 1', lambda r: 'PHASE1' in r['ph'] or 'EARLY_PHASE1' in r['ph']), ('F2', 'Fase 2', lambda r: 'PHASE2' in r['ph']), ('F3', 'Fase 3', lambda r: 'PHASE3' in r['ph']),
            ('F4', 'Fase 4', lambda r: 'PHASE4' in r['ph']), ('NA', 'Senza fase (non sui farmaci)', lambda r: not any(p.startswith(('PHASE', 'EARLY')) for p in r['ph']))]
    for k, nome, f in FASI:
        a = [r for r in R if f(r)]; gruppi.append({'tipo': 'fase', 'k': k, 'nome': nome, 'it': len(a), 'mi': sum(1 for r in a if r['mi'])})
    for g in gruppi: g['q'] = q(g['mi'], g['it'])
    out['gruppi'] = gruppi
    out['quota_media'] = q(len(MI), tot)
    # --- chi paga, per periodo di inizio
    PER = [('2000-2004', 2000, 2004), ('2005-2009', 2005, 2009), ('2010-2014', 2010, 2014), ('2015-2019', 2015, 2019), ('2020-2025', 2020, 2025)]
    pag = []
    for nome, a0, a1 in PER:
        row = {'p': nome}
        for lab, sel in (('mi', True), ('re', False)):
            a = [r for r in R if r['y'] and a0 <= r['y'] <= a1 and r['mi'] == sel]
            row[lab] = {'n': len(a), 'ind': sum(1 for r in a if r['cls'] == 'INDUSTRY')}
        pag.append(row)
    out['pagano'] = pag
    clsm = collections.Counter(r['cls'] for r in MI); clsi = collections.Counter(r['cls'] for r in R)
    out['classi'] = {'milano': dict(clsm), 'italia': dict(clsi)}
    spn = collections.Counter((r['sp'], r['cls']) for r in MI)
    out['promotori'] = [{'n': k[0], 'c': k[1], 'studi': v} for k, v in spn.most_common(12)]
    # --- note sui limiti
    sol = [r for r in R if r['id'] in query and not r['mi']]
    out['limiti'] = {'query_non_comune': len(sol), 'comune_non_query': sum(1 for r in MI if r['id'] not in query),
                     'rozzano': totc['Rozzano'], 'monza': totc['Monza'], 'san_donato': sum(1 for r in R if any(c.startswith('San Donato') for c in r['citta'])), 'humanitas_rozzano_studi': sum(1 for r in R if 'Rozzano' in r['citta']),
                     'senza_data': sum(1 for r in R if r['y'] is None), 'dal_2026': sum(1 for r in R if r['y'] and r['y'] >= 2026),
                     'prima_2000': sum(1 for r in R if r['y'] and r['y'] < 2000), 'milano_senza_data': sum(1 for r in MI if r['y'] is None)}
    os.makedirs(OUT, exist_ok=True)
    json.dump(out, open(os.path.join(OUT, 'studi_clinici.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    # --- tabelle
    def csvw(nome, head, rows):
        with open(os.path.join(OUT, nome), 'w', encoding='utf-8', newline='') as f:
            w = csv.writer(f, delimiter=';', lineterminator='\n'); w.writerow(head); w.writerows(rows)
    csvw('studi_clinici_anni_citta.csv', ['anno_inizio', 'studi_italia'] + ['studi_con_centro_' + c.lower() for c in CITTA4 + CITTA_ALTRE] + ['quota_milano_su_italia_%', 'quota_roma_su_italia_%'],
         [[a['y'], a['it']] + [a[c] for c in CITTA4 + CITTA_ALTRE] + [q(a['Milano'], a['it']), q(a['Roma'], a['it'])] for a in anni])
    csvw('studi_clinici_strutture_milano.csv', ['struttura', 'pubblica_o_privata', 'studi', 'studi_iniziati_dal_2015', 'fuori_dal_comune', 'come_e_scritta_di_solito_nella_fonte'],
         [[s['n'], {'P': 'pubblica', 'R': 'privata'}.get(s['t'], ''), s['studi'], s['dal2015'], 'sì' if s['fuori'] else '', ' | '.join(k for k, v in SCRITTO[s['n']].most_common(3)).replace(';', ',')] for s in out['strutture']])
    csvw('studi_clinici_gruppi.csv', ['gruppo', 'nome', 'studi_italia', 'studi_con_centro_a_milano', 'quota_%'], [[g['tipo'], g['nome'], g['it'], g['mi'], g['q']] for g in gruppi])
    csvw('studi_clinici_chi_paga.csv', ['periodo_inizio', 'studi_con_milano', 'di_cui_industria', 'quota_industria_milano_%', 'studi_senza_milano', 'di_cui_industria_senza_milano', 'quota_industria_senza_milano_%'],
         [[p['p'], p['mi']['n'], p['mi']['ind'], q(p['mi']['ind'], p['mi']['n']), p['re']['n'], p['re']['ind'], q(p['re']['ind'], p['re']['n'])] for p in pag])
    NOMI_CL = {'INDUSTRY': 'azienda', 'OTHER': 'ospedale, università o altro ente', 'NETWORK': 'rete di ricerca', 'OTHER_GOV': 'altro ente pubblico', 'NIH': 'ente pubblico statunitense', 'FED': 'ente pubblico statunitense'}
    FA = lambda ph: '/'.join(p.replace('EARLY_PHASE1', 'fase 1 precoce').replace('PHASE', 'fase ').replace('NA', 'nessuna') for p in ph) if ph else 'non indicata'
    csvw('studi_clinici_milano.csv', ['codice_studio', 'anno_inizio', 'promotore', 'tipo_promotore', 'fase', 'tipo_studio'],
         [[r['id'], r['y'] or '', r['sp'].replace(';', ','), NOMI_CL.get(r['cls'], r['cls'].lower()), FA(r['ph']), {'INTERVENTIONAL': 'sperimentale', 'OBSERVATIONAL': 'osservazionale', 'EXPANDED_ACCESS': 'uso compassionevole'}.get(r['ty'], r['ty'])] for r in sorted(MI, key=lambda r: r['id'])])
    print(json.dumps({k: out[k] for k in ('italia', 'milano', 'roma', 'query_milan', 'strutture_info', 'limiti', 'mesh', 'classi')}, ensure_ascii=False, indent=1))
    print([(s['n'], s['studi']) for s in out['strutture'][:16]])
    print([(g['nome'], g['it'], g['mi'], g['q']) for g in gruppi]); print(pag); print(out['promotori'])
main()
