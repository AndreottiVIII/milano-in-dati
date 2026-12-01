"""Residenti di Milano giorno per giorno dall'anagrafe nazionale (ANPR): aggiornamento notturno.

Fonte: ANPR, Dipartimento per la trasformazione digitale, repository https://github.com/italia/anpr-opendata
(file data/popolazione_residente_export.csv, residenti per comune, aggiornato ogni giorno verso le 10:40 ora italiana;
licenza CC0 1.0). Solo libreria standard di Python.

Cosa fa (una sola richiesta di rete, User-Agent "milano-in-dati/1.0"):
1. scarica il file del giorno e ne controlla la forma (intestazione, numero di comuni, una sola data, totale Italia);
2. estrae la riga di Milano (codice ISTAT 015146);
3. se tutto torna, aggiunge una riga a docs/censimenti/data/anpr_milano_giornaliero.csv (la storia non si cancella mai)
   e riscrive docs/censimenti/data/anpr_milano.json (valore di oggi, variazioni, ultimi 400 giorni);
4. se qualcosa non torna NON cambia nulla: resta il valore di prima. Il file non e' buono se:
   - e' vuoto, troncato o con intestazione diversa (meno di 7.500 comuni);
   - ha piu' di una data, o una data che non e' piu' recente dell'ultima gia' salvata;
   - Milano manca o compare piu' di una volta;
   - il totale Italia e' cambiato di piu' di 3.000 persone per giorno di distanza dall'ultimo controllo
     (nei giorni buoni cambia di poche centinaia; nei file rotti di migliaia);
   - Milano e' cambiata di piu' di 2.000 persone per giorno di distanza dall'ultimo valore salvato
     (di solito cambia di poche decine).
   In tutti questi casi esce con codice 0 (non e' un errore del programma) e scrive il motivo.

Uso: python -I -X utf8 censimenti/scripts/aggiorna_anpr.py              (scarica e aggiorna)
     python -I -X utf8 censimenti/scripts/aggiorna_anpr.py --file F.csv  (prova: usa un file gia' scaricato, senza rete)
     python -I -X utf8 censimenti/scripts/aggiorna_anpr.py --solo-json   (rifa' solo il JSON dal CSV, senza rete)
     --dati CARTELLA   (prova: scrive in un'altra cartella invece di docs/censimenti/data)

Codici di uscita: 0 = fatto o niente da fare (file scartato), 2 = errore di rete o file illeggibile.
"""
import csv, datetime as dt, io, json, os, sys, urllib.request

URL = 'https://raw.githubusercontent.com/italia/anpr-opendata/main/data/popolazione_residente_export.csv'
UA = 'milano-in-dati/1.0'
COD_MILANO = '015146'
MIN_COMUNI = 7500
SOGLIA_MILANO_GIORNO = 2000
SOGLIA_ITALIA_GIORNO = 3000
GIORNI_JSON = 400

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
DATI = os.path.join(ROOT, 'docs', 'censimenti', 'data')


def scarica():
    req = urllib.request.Request(URL, headers={'User-Agent': UA})
    with urllib.request.urlopen(req, timeout=90) as r:
        return r.read().decode('utf-8')


def leggi_serie(f_csv):
    """Il CSV della storia: data (AAAA-MM-GG), residenti."""
    serie = {}
    if os.path.exists(f_csv):
        with open(f_csv, encoding='utf-8', newline='') as f:
            for r in csv.DictReader(f):
                serie[dt.date.fromisoformat(r['data'])] = int(r['residenti'])
    return serie


def scrivi_serie(f_csv, serie):
    tmp = f_csv + '.tmp'
    with open(tmp, 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(['data', 'residenti'])
        for d in sorted(serie):
            w.writerow([d.isoformat(), serie[d]])
    os.replace(tmp, f_csv)


def analizza(testo):
    """Ritorna (data, residenti_milano, comuni, totale_italia) oppure solleva ValueError con il motivo."""
    righe = list(csv.DictReader(io.StringIO(testo)))
    if not righe or any(c not in righe[0] for c in ('DATA_ELABORAZIONE', 'COD_ISTAT_COMUNE', 'COMUNE', 'RESIDENTI')):
        raise ValueError('intestazione diversa dal solito o file vuoto')
    if len(righe) < MIN_COMUNI:
        raise ValueError('solo %d comuni (file troncato?)' % len(righe))
    date = {r['DATA_ELABORAZIONE'] for r in righe}
    if len(date) != 1:
        raise ValueError('piu\' di una data nel file: %s' % sorted(date)[:3])
    data = dt.datetime.strptime(date.pop(), '%d-%m-%Y').date()
    try:
        totale = sum(int(r['RESIDENTI']) for r in righe)
    except ValueError:
        raise ValueError('numeri dei residenti non leggibili')
    milano = [r for r in righe if r['COD_ISTAT_COMUNE'].strip() == COD_MILANO]
    if len(milano) != 1 or milano[0]['COMUNE'].strip().upper() != 'MILANO':
        raise ValueError('riga di Milano assente o doppia')
    return data, int(milano[0]['RESIDENTI']), len(righe), totale


def vicino(serie, giorno, tolleranza):
    """Il giorno disponibile piu' vicino a 'giorno' (entro 'tolleranza' giorni), oppure None."""
    for k in range(tolleranza + 1):
        for d in (giorno - dt.timedelta(days=k), giorno + dt.timedelta(days=k)):
            if d in serie:
                return d
    return None


def scrivi_json(f_json, serie, controllo):
    ds = sorted(serie)
    oggi = ds[-1]
    out = {'fonte': 'ANPR, Anagrafe nazionale della popolazione residente (Dipartimento per la trasformazione digitale), CC0',
           'data': oggi.isoformat(), 'residenti': serie[oggi]}
    if len(ds) > 1:
        ieri = ds[-2]
        out['giorno_prima'] = {'data': ieri.isoformat(), 'residenti': serie[ieri], 'variazione': serie[oggi] - serie[ieri]}
    try:
        anno_fa = oggi.replace(year=oggi.year - 1)
    except ValueError:  # 29 febbraio
        anno_fa = oggi.replace(year=oggi.year - 1, day=28)
    dv = vicino({d: v for d, v in serie.items() if d < oggi}, anno_fa, 3)
    if dv:
        out['anno_prima'] = {'data': dv.isoformat(), 'residenti': serie[dv], 'variazione': serie[oggi] - serie[dv]}
    mx = max(ds, key=lambda d: serie[d])
    out['massimo'] = {'data': mx.isoformat(), 'residenti': serie[mx]}
    out['controllo'] = controllo
    inizio = oggi - dt.timedelta(days=GIORNI_JSON - 1)
    out['serie'] = [[d.isoformat(), serie[d]] for d in ds if d >= inizio]
    tmp = f_json + '.tmp'
    with open(tmp, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(out, f, ensure_ascii=False, separators=(',', ':'))
        f.write('\n')
    os.replace(tmp, f_json)
    return out


def main():
    a = sys.argv[1:]
    dati = DATI
    if '--dati' in a:
        dati = a[a.index('--dati') + 1]
    f_csv = os.path.join(dati, 'anpr_milano_giornaliero.csv')
    f_json = os.path.join(dati, 'anpr_milano.json')
    serie = leggi_serie(f_csv)
    vecchio = {}
    if os.path.exists(f_json):
        with open(f_json, encoding='utf-8') as f:
            vecchio = json.load(f)
    controllo = vecchio.get('controllo', {})

    if '--solo-json' in a:
        if not serie:
            print('Nessuna storia da cui partire.'); return 2
        o = scrivi_json(f_json, serie, controllo)
        print('JSON rifatto: %s, %d residenti' % (o['data'], o['residenti'])); return 0

    try:
        if '--file' in a:
            with open(a[a.index('--file') + 1], encoding='utf-8') as f:
                testo = f.read()
        else:
            testo = scarica()
    except Exception as e:
        print('ERRORE di rete o di lettura:', e); return 2
    try:
        data, res, comuni, totale = analizza(testo)
    except ValueError as e:
        print('File scartato:', e, '- resta il valore di prima.'); return 0

    if serie:
        ultimo = max(serie)
        if data == ultimo and serie[ultimo] == res and not controllo.get('totale_italia'):
            controllo = {'data': data.isoformat(), 'comuni': comuni, 'totale_italia': totale}   # prima volta: si fissa il riferimento
            scrivi_json(f_json, serie, controllo)
            print('Riferimento di controllo fissato sul file del %s.' % data); return 0
        if data <= ultimo:
            print('Niente di nuovo: il file e\' del %s, l\'ultimo giorno salvato e\' %s.' % (data, ultimo)); return 0
        giorni = (data - ultimo).days
        if abs(res - serie[ultimo]) > SOGLIA_MILANO_GIORNO * giorni:
            print('File scartato: Milano passa da %d a %d in %d giorno/i (sospetto) - resta il valore di prima.' % (serie[ultimo], res, giorni)); return 0
    if controllo.get('totale_italia') and controllo.get('data'):
        giorni_c = max(1, (data - dt.date.fromisoformat(controllo['data'])).days)
        if abs(totale - controllo['totale_italia']) > SOGLIA_ITALIA_GIORNO * giorni_c:
            print('File scartato: il totale Italia passa da %d a %d (sospetto) - resta il valore di prima.' % (controllo['totale_italia'], totale)); return 0

    serie[data] = res
    controllo = {'data': data.isoformat(), 'comuni': comuni, 'totale_italia': totale}
    os.makedirs(dati, exist_ok=True)
    scrivi_serie(f_csv, serie)
    o = scrivi_json(f_json, serie, controllo)
    g = o.get('giorno_prima', {}).get('variazione')
    print('Aggiornato: %s, %d residenti%s.' % (o['data'], o['residenti'], '' if g is None else ' (%+d sul giorno prima)' % g))
    return 0


if __name__ == '__main__':
    sys.exit(main())
