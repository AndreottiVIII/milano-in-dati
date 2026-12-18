"""Aggiornamento mensile della pagina "Temperature" (Milano Brera). BOZZA: tutto in una cartella di lavoro, niente in docs/ in modalita' --prova.

Cosa fa (stessi passi del giro a mano descritto in temperature/NOTE.md, ma senza i dati grezzi vecchi):
 1. Ricostruisce la serie giornaliera di base dai file GIA' PUBBLICATI docs/temperature/data/giorni/*.json (non servono ne' raw/ ne' ECA&D)
    e controlla che, rilanciando statistiche.py su quella base, escano gli stessi file di oggi byte per byte (controllo 0).
 2. Scarica da ARPA Lombardia (dati.lombardia.it, CC0) le letture del sensore 5897 "Milano v.Brera" degli ultimi ~165 giorni.
 3. Ricalcola gli ultimi 45 giorni + i giorni nuovi con la STESSA regola della cucitura (solo letture al minuto :00,
    giorno valido con almeno 20 ore, scarto mensile di temperature/scarti_brera.json) e controlla che il ricalcolo dei giorni
    gia' presenti riproduca quelli di oggi (controllo di metodo).
 4. Controlli sui dati nuovi: valori impossibili, giorni mancanti, salti strani, anomalia rispetto al clima, sensore fermo,
    fonte ferma, finestra ARPA troppo corta, cucitura cambiata, cambio d'anno, file oltre 2 MB.
 5. Rilancia statistiche.py (e ogni_anno_una_linea.py) in una copia e confronta con docs/: solo i file attesi possono cambiare.
 6. Solo con --applica e solo se TUTTI i controlli passano: copia i file cambiati in docs/temperature/data e aggiorna la tessera in docs/temi.json.
Se un controllo non torna: scrive il motivo in rapporto_giro.md ed esce con codice 2, SENZA toccare docs/.

Uso:  python -I -X utf8 aggiorna_mese.py [--prova | --applica] [--repo DIR] [--lavoro DIR] [--oggi AAAA-MM-GG] [--arpa-csv FILE]
Codici di uscita: 0 = pronto (o applicato), 10 = niente di nuovo, 2 = un controllo non torna (nulla scritto in docs/),
                  3 = fonte ARPA non raggiungibile o bloccata (403/429), 4 = cambio d'anno: serve un giro a mano.
Riprende da dove si e' fermato: il file scaricato di giornata resta nella cartella di lavoro e non viene riscaricato.
Solo libreria standard + pandas + numpy. Nessun dato personale.
"""
import argparse, glob, hashlib, io, json, os, re, shutil, subprocess, sys, time, urllib.error, urllib.parse, urllib.request
import numpy as np
import pandas as pd

SENSORE = '5897'
DATASET = ['647i-nhxk', 'w9wd-u6jh']       # "mese in corso" (finestra mobile ~7 mesi) e "dal 2021" (oggi fermo al 1/3/2026)
BASE_URL = 'https://www.dati.lombardia.it/resource/%s.json'
UA = 'milanoindati-aggiornamento-mensile/1.0 (+https://milanoindati.it)'
PAUSA = 1.2                                  # robots.txt di dati.lombardia.it: Crawl-delay 1 secondo
GIORNI_RICALCOLO = 45                        # gli ultimi 45 giorni della base vengono ricalcolati (ARPA puo' rivalidare)
GIORNI_SCARICO = 165                         # scarico = 45 di ricalcolo + 120 di prova del metodo
MAX_MANCANTI_NUOVI = 3
SOGLIE = dict(tmax=(-15.0, 42.0), tmin=(-20.0, 30.0), grezzo=(-30.0, 48.0), salto_tmean_avviso=9.0, salto_tmean_stop=12.0,
              salto_orario_avviso=7.0, punta=8.0, escursione_max=25.0, anomalia_avviso=4.0, anomalia_stop=6.0, anomalia_stop_breve=9.0)
FILE_MAX = 2_000_000
FONTI_COD = ['MAUGERI', 'LINATE', 'BRERA_H', 'VICINE_ARPA']
MESI = ['gennaio', 'febbraio', 'marzo', 'aprile', 'maggio', 'giugno', 'luglio', 'agosto', 'settembre', 'ottobre', 'novembre', 'dicembre']


class Fermo(Exception):
    def __init__(self, codice, msg):
        super().__init__(msg); self.codice = codice


class Esito:
    def __init__(self):
        self.errori, self.avvisi, self.info = [], [], []
    def err(self, m): self.errori.append(m); print('  [STOP]', m, flush=True)
    def avv(self, m): self.avvisi.append(m); print('  [avviso]', m, flush=True)
    def nota(self, m): self.info.append(m); print('  ', m, flush=True)


def it(x, dec=1):
    return f'{x:.{dec}f}'.replace('.', ',')


# ------------------------------------------------------------------ base dai file pubblicati
def ricostruisci_base(dati):
    righe, qfl = [], {}
    for f in sorted(glob.glob(os.path.join(dati, 'giorni', '[0-9]*.json'))):
        j = json.load(open(f, encoding='utf-8'))
        d0 = pd.Timestamp(j['da'])
        for i, r in enumerate(j['r']):
            if r is None:
                continue
            righe.append((d0 + pd.Timedelta(days=i), r[0], r[1], r[2], j['fonti'][r[3]], j['qflag'].get(str(i), '')))
    b = pd.DataFrame(righe, columns=['date', 'tmin', 'tmax', 'tmean', 'fonte', 'qflag']).set_index('date').sort_index()
    return b


def scrivi_csv(df, path):
    d = df.copy()
    d.round(2).to_csv(path, index_label='date', float_format='%.2f', lineterminator='\n')


def lancia(script, args, cwd):
    r = subprocess.run([sys.executable, '-I', '-X', 'utf8', script] + args, cwd=cwd, capture_output=True, text=True, encoding='utf-8')
    if r.returncode:
        raise Fermo(2, f'{os.path.basename(script)} e\' finito con errore:\n{r.stdout[-1500:]}\n{r.stderr[-1500:]}')
    return r.stdout


def statistiche_patched(orig, dest, data_scarico):
    t = open(orig, encoding='utf-8').read()
    t2, n = re.subn(r"^DATA_SCARICO = '[^']*'", f"DATA_SCARICO = '{data_scarico}'", t, count=1, flags=re.M)
    if n != 1:
        raise Fermo(2, 'statistiche.py: riga DATA_SCARICO non trovata (e\' cambiato il programma?)')
    open(dest, 'w', encoding='utf-8').write(t2)


def confronta_cartelle(a, b):
    """file (relativi) di b diversi o nuovi rispetto ad a, e file di a assenti in b"""
    def elenco(root):
        out = {}
        for r, _, fs in os.walk(root):
            for f in fs:
                p = os.path.join(r, f); out[os.path.relpath(p, root).replace('\\', '/')] = p
        return out
    A, B = elenco(a), elenco(b)
    cambiati = sorted(k for k in B if k in A and open(A[k], 'rb').read() != open(B[k], 'rb').read())
    nuovi = sorted(k for k in B if k not in A)
    spariti = sorted(k for k in A if k not in B)
    return cambiati, nuovi, spariti


# ------------------------------------------------------------------ scarico ARPA
def get_json(url, params):
    q = url + '?' + urllib.parse.urlencode(params, quote_via=urllib.parse.quote)
    ultimo = None
    for prova in range(4):
        try:
            hdr = {'User-Agent': UA, 'Accept': 'application/json'}
            if os.environ.get('SOCRATA_APP_TOKEN'):          # facoltativo: token gratuito di dati.lombardia.it se i server di GitHub vengono limitati (429)
                hdr['X-App-Token'] = os.environ['SOCRATA_APP_TOKEN']
            req = urllib.request.Request(q, headers=hdr)
            with urllib.request.urlopen(req, timeout=120) as r:
                return json.loads(r.read().decode('utf-8'))
        except urllib.error.HTTPError as e:
            ultimo = f'HTTP {e.code}'
            if e.code in (401, 403, 429):
                raise Fermo(3, f'ARPA risponde {e.code} (blocco o troppe richieste): non insisto. Alternativa: lanciare lo stesso programma dal PC di Davide.')
            if e.code == 400:
                raise Fermo(3, f'ARPA risponde 400: la richiesta non e\' piu\' valida (e\' cambiato il dataset?). {q}')
        except Exception as e:
            ultimo = str(e)
        time.sleep(10 * (prova + 1))
    raise Fermo(3, f'ARPA non raggiungibile dopo 4 tentativi ({ultimo}).')


def scarica_arpa(da, out_csv, es):
    """Righe del sensore 5897 con data >= da, dai due dataset. Una richiesta alla volta, 1,2 s tra l'una e l'altra."""
    righe = []
    for ds in DATASET:
        off = 0
        while True:
            time.sleep(PAUSA)
            rs = get_json(BASE_URL % ds, {'$select': 'data,valore,stato', '$where': f"idsensore='{SENSORE}' AND data >= '{da:%Y-%m-%dT00:00:00}'",
                                          '$order': 'data', '$limit': '50000', '$offset': str(off)})
            for r in rs:
                righe.append((r.get('data'), r.get('valore'), r.get('stato'), ds))
            es.nota(f'{ds}: {len(rs)} righe (pagina da {off})')
            if len(rs) < 50000:
                break
            off += 50000
    d = pd.DataFrame(righe, columns=['data', 'valore', 'stato', 'dataset'])
    d.to_csv(out_csv, index=False, lineterminator='\n')
    return d


def leggi_arpa_csv(p):
    d = pd.read_csv(p, dtype={'stato': str, 'dataset': str})
    for c in ('data', 'valore', 'stato'):
        if c not in d.columns:
            raise Fermo(2, f'colonna {c} assente nel file ARPA: e\' cambiato il formato?')
    return d


# ------------------------------------------------------------------ calcolo di BRERA_H (come build_daily.py + giunzione.py)
def brera_h(d, scarti):
    A = d.copy()
    A['t'] = pd.to_datetime(A['data'])
    A['v'] = pd.to_numeric(A['valore'], errors='coerce')
    A = A[(A.stato == 'VA') & (A.v > -100)].drop_duplicates('t')
    H = A[A.t.dt.minute == 0].copy()
    H['day'] = (H.t - pd.Timedelta('1s')).dt.floor('D')
    g = H.groupby('day').agg(TX=('v', 'max'), TN=('v', 'min'), n=('v', 'count'))
    g = g[g.n >= 20]
    mese = g.index.month
    tmax = (g.TX + np.asarray(scarti['TX'], float)[mese - 1]).round(2)
    tmin = (g.TN + np.asarray(scarti['TN'], float)[mese - 1]).round(2)
    out = pd.DataFrame({'tmin': tmin, 'tmax': tmax}, index=g.index)
    out['tmean'] = ((out.tmin + out.tmax) / 2.0).round(2)
    out['fonte'] = 'BRERA_H'; out['qflag'] = ''
    out.index.name = 'date'
    return out, A, H


# ------------------------------------------------------------------ testo della tessera in home
def testo_tessera(finora):
    r = next(x for x in finora['righe'] if x['var'] == 'tmedia')
    mm, gg = finora['a'].split('-')
    data = f"{int(gg)} {MESI[int(mm) - 1]} {finora['anno']}"
    # mesi senza dati per piu' di meta' dei giorni (nel 2026: marzo): la media li esclude, la tessera lo dice
    manc = finora.get('mesi_con_giorni_mancanti') or {}
    senza = [MESI[int(k) - 1] for k in sorted(manc, key=int) if manc[k] >= 15]
    if senza:
        data += ', ' + (' e '.join([', '.join(senza[:-1]), senza[-1]]) if len(senza) > 1 else senza[0]) + (' esclusi' if len(senza) > 1 else ' escluso')
    val = f"{it(r['valore'])} °C"
    if r['rank_alto'] == 1:
        t = (f"di media dal 1° gennaio al {data}: a pari giorni, è l’anno più caldo dal 1763 a Brera "
             f"(prima: {r['max']['anno']}, {it(r['max']['valore'])} °C)")
    else:
        t = (f"di media dal 1° gennaio al {data}: a pari giorni, è il {r['rank_alto']}° anno più caldo su {r['n']} a Brera "
             f"(il più caldo: {r['max']['anno']}, {it(r['max']['valore'])} °C)")
    return val, t


def aggiorna_tessera(temi_path, vecchio_finora, nuovo_finora, es):
    raw = open(temi_path, 'rb').read().decode('utf-8')
    j = json.loads(raw.lstrip('﻿'))
    t = next((p for p in j['pagine'] if p.get('path') == 'temperature/'), None)
    if not t or 'numero' not in t:
        es.avv('tessera Temperature non trovata in temi.json: non la tocco')
        return None
    atteso = testo_tessera(vecchio_finora)
    if (t['numero']['valore'], t['numero']['testo']) != atteso:
        es.avv('la tessera di temi.json e\' diversa dal modello automatico (scritta a mano?): non la tocco')
        return None
    nuovo = testo_tessera(nuovo_finora)
    enc = lambda s: json.dumps(s, ensure_ascii=False)[1:-1]
    r2 = raw.replace('"valore":"%s","testo":"%s"' % (enc(atteso[0]), enc(atteso[1])), '"valore":"%s","testo":"%s"' % (enc(nuovo[0]), enc(nuovo[1])), 1)
    if r2 == raw and nuovo != atteso:
        es.avv('tessera: testo vecchio non trovato nel file (formato diverso?): non la tocco')
        return None
    return r2, nuovo


# ------------------------------------------------------------------ giro
def main():
    ap = argparse.ArgumentParser()
    g = ap.add_mutually_exclusive_group()
    g.add_argument('--prova', action='store_true', help='(predefinito) scrive solo nella cartella di lavoro')
    g.add_argument('--applica', action='store_true', help='se tutti i controlli passano, scrive in docs/')
    ap.add_argument('--repo'); ap.add_argument('--lavoro'); ap.add_argument('--oggi'); ap.add_argument('--arpa-csv')
    ap.add_argument('--scarti'); ap.add_argument('--statistiche'); ap.add_argument('--ogni-anno'); ap.add_argument('--splice')
    ap.add_argument('--salta-controllo-base', action='store_true')
    a = ap.parse_args()

    qui = os.path.dirname(os.path.abspath(__file__))
    repo = a.repo
    if not repo:
        p = qui
        while p != os.path.dirname(p) and not os.path.exists(os.path.join(p, 'docs', 'temperature', 'data', 'meta.json')):
            p = os.path.dirname(p)
        repo = p
    repo = os.path.abspath(repo)
    dati = os.path.join(repo, 'docs', 'temperature', 'data')
    # dentro il repo (temperature/scripts/) il lavoro va in temperature/lavoro_mensile, che .gitignore esclude (la regola * lascia fuori tutto cio' che non e' elencato)
    lavoro = os.path.abspath(a.lavoro or (os.path.join(os.path.dirname(qui), 'lavoro_mensile') if os.path.basename(qui) == 'scripts' else os.path.join(qui, 'lavoro')))
    stage = os.path.join(lavoro, 'stage'); sdati = os.path.join(stage, 'docs', 'temperature', 'data')
    scarti_p = a.scarti or next(p for p in [os.path.join(repo, 'temperature', 'scarti_brera.json'), os.path.join(qui, 'scarti_brera.json')] if os.path.exists(p))
    stat_p = a.statistiche or os.path.join(repo, 'temperature', 'scripts', 'statistiche.py')
    ogni_p = a.ogni_anno or os.path.join(repo, 'temperature', 'scripts', 'ogni_anno_una_linea.py')
    splice_p = a.splice or os.path.join(repo, 'temperature', 'splice.json')
    oggi = pd.Timestamp(a.oggi) if a.oggi else pd.Timestamp.now('UTC').tz_localize(None).normalize()
    os.makedirs(lavoro, exist_ok=True)
    es = Esito()
    rapporto = []

    def chiudi(codice, titolo):
        righe = [f'# Giro mensile temperature del {oggi:%Y-%m-%d}: {titolo}', '', f'Modalita\': {"applica" if a.applica else "prova"}.', '']
        if es.errori:
            righe += ['## Controlli NON passati (nulla e\' stato scritto in docs/)'] + [f'- {x}' for x in es.errori] + ['']
        if es.avvisi:
            righe += ['## Avvisi'] + [f'- {x}' for x in es.avvisi] + ['']
        righe += ['## Dettagli'] + [f'- {x}' for x in es.info] + [''] + rapporto
        open(os.path.join(lavoro, 'rapporto_giro.md'), 'w', encoding='utf-8').write('\n'.join(righe))
        gh = os.environ.get('GITHUB_OUTPUT')
        if gh:
            open(gh, 'a').write(f'codice={codice}\n')
        print(f'\nFINE ({titolo}) codice {codice}. Rapporto: {os.path.join(lavoro, "rapporto_giro.md")}')
        return codice

    try:
        print('== 0. Base dai file pubblicati')
        meta = json.load(open(os.path.join(dati, 'meta.json'), encoding='utf-8'))
        finora_v = json.load(open(os.path.join(dati, 'finora.json'), encoding='utf-8'))
        base = ricostruisci_base(dati)
        ult_base = base.index.max()
        es.nota(f'base: {len(base)} giorni dal {base.index.min():%Y-%m-%d} al {ult_base:%Y-%m-%d} (meta.json dice {meta["n_giorni"]} fino al {meta["ultimo_giorno"]})')
        if len(base) != meta['n_giorni'] or f'{ult_base:%Y-%m-%d}' != meta['ultimo_giorno']:
            es.err('la base ricostruita dai giorni/*.json non ha lo stesso numero di giorni / ultimo giorno di meta.json')
            return chiudi(2, 'base non fedele')
        # cucitura
        sp = json.load(open(splice_p, encoding='utf-8-sig'))
        attivi = [{k: v for k, v in s.items() if not k.startswith('_') and k not in ('attivo', 'adjust_mensile')} for s in sp['segmenti'] if s.get('attivo', True)]
        if attivi != meta['segmenti']:
            es.err('splice.json (segmenti accesi) e\' diverso da meta.json: la cucitura e\' cambiata, serve un giro a mano con tutti i dati grezzi')
        spenti = [s for s in sp['segmenti'] if not s.get('attivo', True)]
        es.nota('cucitura invariata; segmenti spenti: ' + (', '.join(f"{s['da']}->{s['a']} (correzione Brera 2008-2016 NON accesa)" for s in spenti) or 'nessuno'))
        if es.errori:
            return chiudi(2, 'cucitura cambiata')

        os.makedirs(stage, exist_ok=True)
        shutil.rmtree(os.path.join(stage, 'docs'), ignore_errors=True)
        shutil.copytree(dati, sdati)                       # copia di partenza: i file non rigenerati restano com'erano
        stat0 = os.path.join(lavoro, 'statistiche_base.py'); statistiche_patched(stat_p, stat0, meta['data_scarico'])
        if not a.salta_controllo_base:
            tmp = os.path.join(lavoro, 'ctrl0'); shutil.rmtree(tmp, ignore_errors=True)
            scrivi_csv(base, os.path.join(lavoro, 'base.csv'))
            lancia(stat0, [os.path.join(lavoro, 'base.csv'), splice_p, tmp], lavoro)
            camb0, nuovi0, _spar0 = confronta_cartelle(dati, tmp)      # i file fuori da statistiche.py (calendario, verifica_linate, ogni_anno) non contano
            if camb0 or nuovi0:
                es.err(f'controllo 0: rifacendo le statistiche dalla base ricostruita escono file diversi da quelli pubblicati: {(camb0 + nuovi0)[:8]}')
                return chiudi(2, 'base non fedele')
            es.nota(f'controllo 0 ok: statistiche rifatte dalla sola base: tutti i file prodotti sono identici byte per byte a quelli di docs/')
            shutil.rmtree(tmp, ignore_errors=True)

        print('== 1. Scarico ARPA')
        cut = ult_base - pd.Timedelta(days=GIORNI_RICALCOLO)
        da = ult_base - pd.Timedelta(days=GIORNI_SCARICO)
        csv_arpa = a.arpa_csv or os.path.join(lavoro, f'arpa_{SENSORE}_{oggi:%Y-%m-%d}.csv')
        if os.path.exists(csv_arpa):
            es.nota(f'scarico gia\' fatto oggi, lo riuso: {os.path.basename(csv_arpa)}')
            raw = leggi_arpa_csv(csv_arpa)
        else:
            raw = scarica_arpa(da, csv_arpa, es)
        if len(raw) < 1000:
            es.err(f'ARPA ha dato solo {len(raw)} righe per {GIORNI_SCARICO} giorni: troppo poche')
            return chiudi(2, 'scarico vuoto')
        scarti = json.load(open(scarti_p, encoding='utf-8'))
        tutto, A, H = brera_h(raw, scarti)
        ts_min, ts_max = A.t.min(), A.t.max()
        es.nota(f'ARPA: {len(raw)} righe, {len(A)} valide (VA), letture dal {ts_min:%Y-%m-%d %H:%M} al {ts_max:%Y-%m-%d %H:%M}; {len(H)} al minuto :00')
        # --- controlli sul grezzo
        fuori = A[(A.v < SOGLIE['grezzo'][0]) | (A.v > SOGLIE['grezzo'][1])]
        if len(fuori):
            es.err(f'{len(fuori)} letture valide fuori da {SOGLIE["grezzo"]} C (esempio {fuori.iloc[0].data} = {fuori.iloc[0].v}): sensore guasto?')
        rec = raw[pd.to_datetime(raw.data) >= ult_base - pd.Timedelta(days=30)]
        if len(rec) and (rec.stato == 'VA').mean() < 0.5:
            es.err(f'meno della meta\' delle letture degli ultimi 30 giorni e\' valida ({(rec.stato == "VA").mean():.0%})')
        # punte isolate (un valore molto sopra/sotto entrambi i vicini orari) = errore del sensore; un gradino che resta (temporale: il 29/6/2026
        # -15 C in un'ora, vero) e' solo un avviso
        hh = H.sort_values('t').set_index('t').v
        hh = hh[~hh.index.duplicated()].asfreq('h')
        d1 = hh - hh.shift(1); d2 = hh - hh.shift(-1)
        punte = hh[((d1 > SOGLIE['punta']) & (d2 > SOGLIE['punta'])) | ((d1 < -SOGLIE['punta']) & (d2 < -SOGLIE['punta']))]
        if len(punte):
            es.err(f'{len(punte)} punte isolate (valore a piu\' di {SOGLIE["punta"]} C da entrambi i vicini orari), es. {punte.index[0]} = {punte.iloc[0]}: sensore difettoso?')
        # sensore bloccato: 6 o piu' letture orarie consecutive IDENTICHE (a due decimali non succede con un sensore vivo, nemmeno con la nebbia)
        uguali = (hh.diff() == 0).astype(int)
        corsa = uguali.groupby((uguali == 0).cumsum()).cumsum()
        if (corsa[corsa.index > pd.Timestamp(ult_base)] >= 5).any():
            es.err('sensore bloccato? almeno 6 letture orarie identiche di fila a partire dal ' + f'{corsa[(corsa >= 5) & (corsa.index > pd.Timestamp(ult_base))].index[0]:%Y-%m-%d %H:%M}')
        gradini = (hh.diff().abs() > SOGLIE['salto_orario_avviso']).sum()
        if gradini:
            es.avv(f'{int(gradini)} gradini orari oltre {SOGLIE["salto_orario_avviso"]} C che restano (probabili temporali; controllare: es. 29/6/2026, -15 C in un\'ora, vero)')
        if ts_max < oggi - pd.Timedelta(days=4):
            es.err(f'ultima lettura ARPA del {ts_max:%Y-%m-%d}: la fonte e\' ferma da piu\' di 4 giorni')
        primo_giorno_completo = tutto.index.min()
        if primo_giorno_completo > cut:
            es.err(f'la finestra ARPA parte troppo tardi: primo giorno completo {primo_giorno_completo:%Y-%m-%d}, serve almeno {cut:%Y-%m-%d} '
                   f'(se il giro salta per piu\' di ~5 mesi, i giorni piu\' vecchi spariscono dal dataset "mese in corso")')
        if es.errori:
            return chiudi(2, 'controlli sul grezzo non passati')

        print('== 2. Prova del metodo sui giorni gia\' pubblicati')
        fine_ok = oggi - pd.Timedelta(days=1)                # solo giorni finiti
        tutto = tutto[tutto.index <= fine_ok]
        zona = base.loc[(base.index >= primo_giorno_completo + pd.Timedelta(days=1))]
        zona = zona[zona.fonte == 'BRERA_H']
        confr = zona[['tmin', 'tmax']].join(tutto[['tmin', 'tmax']].rename(columns={'tmin': 'tmin_n', 'tmax': 'tmax_n'}))
        manca = confr.tmin_n.isna()
        diff = ((confr.tmin - confr.tmin_n).abs() > 0.011) | ((confr.tmax - confr.tmax_n).abs() > 0.011)
        diversi = confr[manca | diff]
        es.nota(f'metodo: {len(confr)} giorni gia\' pubblicati ricalcolati dal {confr.index.min():%Y-%m-%d} al {confr.index.max():%Y-%m-%d}; '
                f'identici {len(confr) - len(diversi)}, diversi {len(diversi)}')
        if len(diversi) > 2:
            es.err(f'il ricalcolo non riproduce il passato: {len(diversi)} giorni diversi (es. {", ".join(f"{d:%Y-%m-%d}" for d in diversi.index[:5])}): metodo o dati cambiati')
        elif len(diversi):
            es.avv('giorni gia\' pubblicati che cambiano col ricalcolo: ' + ', '.join(f"{d:%Y-%m-%d}" for d in diversi.index))
        if es.errori:
            return chiudi(2, 'il metodo non riproduce il passato')

        print('== 3. Giorni nuovi')
        nuovi = tutto[tutto.index > ult_base]
        attesi = pd.date_range(ult_base + pd.Timedelta(days=1), fine_ok)
        mancanti = [d for d in attesi if d not in nuovi.index]
        es.nota(f'giorni nuovi: {len(nuovi)} (dal {nuovi.index.min():%Y-%m-%d} al {nuovi.index.max():%Y-%m-%d})' if len(nuovi) else 'nessun giorno nuovo')
        ricalc = tutto[(tutto.index >= cut) & (tutto.index <= ult_base)]
        cambiati_ric = int((confr.loc[confr.index >= cut].pipe(lambda c: (c.tmin_n.isna()) | ((c.tmin - c.tmin_n).abs() > 0.011) | ((c.tmax - c.tmax_n).abs() > 0.011))).sum()) if len(confr) else 0
        if not len(nuovi) and not cambiati_ric:
            es.nota('niente di nuovo da pubblicare')
            return chiudi(10, 'niente di nuovo')
        if len(nuovi) and nuovi.index.max().year != ult_base.year:
            es.err(f'cambio d\'anno ({ult_base.year} -> {nuovi.index.max().year}): cambiano molti file (anno appena chiuso valido, medie 20 anni, gelate, testo della pagina). Serve un giro a mano.')
            return chiudi(4, 'cambio d\'anno')
        if len(mancanti) > MAX_MANCANTI_NUOVI:
            es.err(f'{len(mancanti)} giorni nuovi senza dato (soglia {MAX_MANCANTI_NUOVI}): {", ".join(f"{d:%m-%d}" for d in mancanti[:8])}')
        elif mancanti:
            es.avv('giorni nuovi senza dato (restano buchi nella serie): ' + ', '.join(f'{d:%Y-%m-%d}' for d in mancanti))
        if len(nuovi):
            if (nuovi.tmax < nuovi.tmin).any():
                es.err('giorni con massima sotto la minima: ' + ', '.join(f'{d:%Y-%m-%d}' for d in nuovi.index[nuovi.tmax < nuovi.tmin]))
            for nome, col, (lo, hi) in (('massima', 'tmax', SOGLIE['tmax']), ('minima', 'tmin', SOGLIE['tmin'])):
                f_ = nuovi[(nuovi[col] < lo) | (nuovi[col] > hi)]
                if len(f_):
                    es.err(f'{nome} fuori da [{lo}; {hi}] C: ' + ', '.join(f'{d:%Y-%m-%d}={v}' for d, v in f_[col].items()))
            esc = nuovi.tmax - nuovi.tmin
            if (esc > SOGLIE['escursione_max']).any():
                es.err(f'escursione termica oltre {SOGLIE["escursione_max"]} C in: ' + ', '.join(f'{d:%Y-%m-%d}' for d in esc.index[esc > SOGLIE['escursione_max']]))
            fermo = nuovi[esc < 0.5]
            if len(fermo) >= 2:
                es.err(f'sensore fermo? {len(fermo)} giorni con massima = minima: ' + ', '.join(f'{d:%Y-%m-%d}' for d in fermo.index))
            serie_m = pd.concat([base.tmean.loc[ult_base - pd.Timedelta(days=1):], nuovi.tmean]).sort_index()
            sj = serie_m.diff().abs()[serie_m.index.to_series().diff() == pd.Timedelta(days=1)]
            sj = sj[sj.index > ult_base]
            if (sj > SOGLIE['salto_tmean_stop']).any():
                es.err(f'salto di temperatura media tra due giorni oltre {SOGLIE["salto_tmean_stop"]} C: ' + ', '.join(f'{d:%Y-%m-%d} ({v:.1f})' for d, v in sj[sj > SOGLIE['salto_tmean_stop']].items()))
            elif (sj > SOGLIE['salto_tmean_avviso']).any():
                es.avv(f'salti di media tra due giorni oltre {SOGLIE["salto_tmean_avviso"]} C: ' + ', '.join(f'{d:%Y-%m-%d} ({v:.1f})' for d, v in sj[sj > SOGLIE['salto_tmean_avviso']].items()))
            clim = base[(base.index.year >= 1991) & (base.index.year <= 2020)].groupby(lambda d: d.month).tmean.mean()
            for m, blocco in nuovi.groupby(nuovi.index.month):
                if len(blocco) >= 4:
                    an = blocco.tmean.mean() - clim[m]
                    msg = f'{MESI[m - 1]}: media dei {len(blocco)} giorni nuovi {an:+.1f} C rispetto al 1991-2020'
                    if abs(an) > (SOGLIE['anomalia_stop'] if len(blocco) >= 15 else SOGLIE['anomalia_stop_breve']): es.err(msg + ' (oltre la soglia di sicurezza)')
                    elif abs(an) > SOGLIE['anomalia_avviso']: es.avv(msg)
                    else: es.nota(msg)
        if es.errori:
            return chiudi(2, 'controlli sui dati nuovi non passati')

        print('== 4. Serie nuova e statistiche')
        pezzo = pd.concat([ricalc, nuovi]).sort_index()
        pezzo = pezzo[~pezzo.index.duplicated(keep='last')]
        nuova = base.copy()
        nuova = nuova.drop(index=[d for d in nuova.index if d >= cut and d in pezzo.index])
        nuova = pd.concat([nuova, pezzo[['tmin', 'tmax', 'tmean', 'fonte', 'qflag']]]).sort_index()
        # giorni gia' presenti dopo 'cut' ma assenti nel ricalcolo (es. riempiti dalle vicine): restano come erano
        if not nuova.loc[:cut - pd.Timedelta(days=1)].equals(base.loc[:cut - pd.Timedelta(days=1)]):
            es.err('la storia prima di %s e\' cambiata: impossibile' % f'{cut:%Y-%m-%d}')
            return chiudi(2, 'storia alterata')
        csv_new = os.path.join(lavoro, 'serie_unica_nuova.csv'); scrivi_csv(nuova, csv_new)
        stat1 = os.path.join(lavoro, 'statistiche_nuova.py'); statistiche_patched(stat_p, stat1, f'{oggi:%Y-%m-%d}')
        lancia(stat1, [csv_new, splice_p, sdati], lavoro)
        lancia(ogni_p, [os.path.join(stage)], lavoro)
        camb, nuovi_f, spar = confronta_cartelle(dati, sdati)
        anno = int(nuova.index.max().year); dec = f'giorni/{anno // 10 * 10}.json'
        mesi_toccati = sorted({int(d.month) for d in pezzo.index})
        attesi_f = {'annuale.json', 'clima.json', 'finora.json', 'giorni.json', 'mensile.json', 'meta.json', 'records.json', 'gelate.json',
                    'ogni_anno_una_linea.json', dec} | {f'giorni/ordinati/{m:02d}.json' for m in mesi_toccati}
        fuori_lista = [c for c in camb + nuovi_f if c not in attesi_f]
        if fuori_lista or spar:
            es.err(f'cambiano file che non dovrebbero (gli altri devono restare identici byte per byte): {fuori_lista[:8]} spariti: {spar[:5]}')
        grossi = [(f, os.path.getsize(os.path.join(sdati, f))) for f in camb + nuovi_f if os.path.getsize(os.path.join(sdati, f)) > FILE_MAX]
        if grossi:
            es.err(f'file oltre 2 MB (Google legge solo i primi 2 MB): {grossi}')
        m1 = json.load(open(os.path.join(sdati, 'meta.json'), encoding='utf-8'))
        if m1['ultimo_giorno'] != f'{nuova.index.max():%Y-%m-%d}' or m1['n_giorni'] != len(nuova):
            es.err('meta.json nuovo non coerente con la serie nuova')
        if m1['n_anni_validi'] < meta['n_anni_validi']:
            es.err('il numero di anni validi e\' sceso')
        finora_n = json.load(open(os.path.join(sdati, 'finora.json'), encoding='utf-8'))
        if es.errori:
            return chiudi(2, 'controlli sui file non passati')
        es.nota('file che cambiano: ' + ', '.join(camb + nuovi_f))

        # confronto prima/dopo (per il rapporto)
        rt = lambda f: next(x for x in f['righe'] if x['var'] == 'tmedia')
        rapporto += ['## Prima / dopo', '',
                     '| | prima | dopo |', '|---|---|---|',
                     f'| ultimo giorno | {meta["ultimo_giorno"]} | {m1["ultimo_giorno"]} |',
                     f'| giorni in serie | {meta["n_giorni"]} | {m1["n_giorni"]} |',
                     f'| periodo "finora" | 1 gen - {finora_v["a"]} | 1 gen - {finora_n["a"]} |',
                     f'| media {finora_n["anno"]} nel periodo | {rt(finora_v)["valore"]:.2f} C | {rt(finora_n)["valore"]:.2f} C |',
                     f'| posizione (1 = piu\' caldo) su {rt(finora_n)["n"]} anni | {rt(finora_v)["rank_alto"]} | {rt(finora_n)["rank_alto"]} |',
                     f'| anno precedente piu\' caldo | {rt(finora_v)["max"]["anno"]} ({rt(finora_v)["max"]["valore"]} C) | {rt(finora_n)["max"]["anno"]} ({rt(finora_n)["max"]["valore"]} C) |',
                     f'| giorni confrontati | {finora_v["giorni_confronto"]} su {finora_v["giorni_periodo"]} | {finora_n["giorni_confronto"]} su {finora_n["giorni_periodo"]} |', '',
                     '## Righe nuove della serie', '', '| data | minima | massima | media |', '|---|---|---|---|']
        rapporto += [f'| {d:%Y-%m-%d} | {r.tmin:.2f} | {r.tmax:.2f} | {r.tmean:.2f} |' for d, r in nuovi.iterrows()]
        tess = aggiorna_tessera(os.path.join(repo, 'docs', 'temi.json'), finora_v, finora_n, es)
        if tess:
            rapporto += ['', '## Tessera in home (docs/temi.json)', '', f'- prima: {testo_tessera(finora_v)[0]} - {testo_tessera(finora_v)[1]}', f'- dopo: {tess[1][0]} - {tess[1][1]}']

        if not a.applica:
            es.nota('modalita\' prova: docs/ non toccata. I file nuovi sono in ' + sdati)
            return chiudi(0, 'prova riuscita, pronto da applicare')

        print('== 5. Applico')
        for f in camb + nuovi_f:
            dst = os.path.join(dati, f); os.makedirs(os.path.dirname(dst), exist_ok=True)
            shutil.copyfile(os.path.join(sdati, f), dst + '.tmp'); os.replace(dst + '.tmp', dst)
        if tess:
            tp = os.path.join(repo, 'docs', 'temi.json')
            open(tp + '.tmp', 'wb').write(tess[0].encode('utf-8')); os.replace(tp + '.tmp', tp)
        es.nota('applicato. Restano da fare a mano (PC): strumenti/dopo_pubblicazione.py temperature (testo statico per Google, sitemap, ricerca).')
        return chiudi(0, 'applicato')
    except Fermo as e:
        es.err(str(e))
        return chiudi(e.codice, 'fermato')


if __name__ == '__main__':
    sys.exit(main())
