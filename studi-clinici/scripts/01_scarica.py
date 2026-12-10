"""Studi clinici con almeno un centro in Italia: scarico da ClinicalTrials.gov (API ufficiale v2, National Library of Medicine).
Salva le pagine grezze (gzip) in studi-clinici/raw/italia/pag_NNN.json.gz e l'elenco degli studi trovati dalla ricerca «Milan, Italy»
in studi-clinici/raw/milan_query_nct.txt. Una richiesta ogni 1,5 secondi (il file robots.txt chiede almeno 1 secondo di pausa).
Riprende da dove si è fermato: le pagine già scaricate non si riscaricano (il gettone della pagina dopo è dentro il file).
Uso: python -I -X utf8 studi-clinici/scripts/01_scarica.py"""
import os, sys, json, time, gzip, urllib.request, urllib.parse, urllib.error
QUI = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(os.path.dirname(QUI), 'raw')
UA = 'milano-in-dati/1.0 (dati aperti; ricerca su studi clinici a Milano)'
BASE = 'https://clinicaltrials.gov/api/v2/studies'
PAUSA = 1.5
CAMPI = ('NCTId,BriefTitle,LeadSponsorName,LeadSponsorClass,Condition,ConditionMeshTerm,ConditionAncestorTerm,'
         'Phase,StudyType,StartDate,OverallStatus,LocationFacility,LocationCity,LocationCountry,LocationGeoPoint')
def chiedi(params, tentativi=5):
    url = BASE + '?' + urllib.parse.urlencode(params)
    for t in range(tentativi):
        try:
            rq = urllib.request.Request(url, headers={'User-Agent': UA, 'Accept-Encoding': 'gzip'})
            with urllib.request.urlopen(rq, timeout=120) as r:
                b = r.read()
                if r.headers.get('Content-Encoding') == 'gzip': b = gzip.decompress(b)
                return json.loads(b)
        except (urllib.error.URLError, urllib.error.HTTPError, TimeoutError, ConnectionError) as e:
            attesa = 10 * (t + 1)
            if isinstance(e, urllib.error.HTTPError) and e.code == 429: attesa = 60 * (t + 1)
            print('errore', e, '- riprovo fra', attesa, 's', flush=True); time.sleep(attesa)
    raise SystemExit('troppi errori')

def scarica_italia():
    d = os.path.join(RAW, 'italia'); os.makedirs(d, exist_ok=True)
    token = None; n = 0
    while True:
        f = os.path.join(d, 'pag_%03d.json.gz' % n)
        if os.path.exists(f):
            j = json.loads(gzip.open(f, 'rt', encoding='utf-8').read())
        else:
            p = {'query.locn': 'Italy', 'pageSize': '1000', 'fields': CAMPI, 'countTotal': 'true'}
            if token: p['pageToken'] = token
            j = chiedi(p)
            gzip.open(f, 'wt', encoding='utf-8').write(json.dumps(j, ensure_ascii=False))
            print('pagina', n, 'studi', len(j['studies']), 'totale', j.get('totalCount'), flush=True)
            time.sleep(PAUSA)
        token = j.get('nextPageToken'); n += 1
        if not token: break
    print('pagine italiane:', n)

def scarica_query_milano():
    f = os.path.join(RAW, 'milan_query_nct.txt')
    if os.path.exists(f): return
    ids = []; token = None
    while True:
        p = {'query.locn': 'Milan, Italy', 'pageSize': '1000', 'fields': 'NCTId'}
        if token: p['pageToken'] = token
        j = chiedi(p); ids += [s['protocolSection']['identificationModule']['nctId'] for s in j['studies']]
        token = j.get('nextPageToken'); time.sleep(PAUSA)
        if not token: break
    open(f, 'w').write('\n'.join(ids)); print('studi della ricerca «Milan, Italy»:', len(ids))

if __name__ == '__main__':
    scarica_query_milano(); scarica_italia()
