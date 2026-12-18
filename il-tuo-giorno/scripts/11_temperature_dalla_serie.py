"""Aggiorna le temperature di "Il tuo giorno" dalla serie GIA' PUBBLICATA nella pagina Temperature.

Fonte: docs/temperature/data/giorni/<decennio>.json (Milano Brera dal 1763: Maugeri e altri fino al 1994, ARPA Lombardia CC0
dopo; li aggiorna il bot di temperature/scripts/aggiorna_mese.py il 2 e il 17 del mese). Non servono i dati grezzi.
Metodo: AGGIUNGE in coda solo i giorni dopo l'ultimo gia' presente; il passato resta quello di oggi. (Il tuo giorno usa
la serie con la correzione di Brera 2008-2016 accesa, la pagina Temperature no: per 2007-2016 i valori differiscono e qui
non si toccano.) Stessa codifica di genera_dati.py (decimi di grado + 600 in base 64, 366 posti per anno, '____' = manca;
entrano solo i giorni con minima E massima). Controlli prima di scrivere: dal 2017 all'ultimo giorno gia' presente le due
serie devono coincidere riga per riga (stesso metodo), e temperature.json rifatto deve restare identico per tutti i giorni
gia' presenti. Se un controllo non torna si ferma e non scrive nulla.
Scrive: docs/il-tuo-giorno/data/temperature.json e i CSV temperature_brera_giornaliere_<primo>-<ultimo>.csv
(divisi per anno sotto 1,4 MB come fa 10_dividi_temperature.py). Non tocca elezioni.json.

Uso:  python -I -X utf8 il-tuo-giorno/scripts/11_temperature_dalla_serie.py [--prova]
"""
import calendar, datetime, glob, json, os, subprocess, sys, tempfile

QUI = os.path.dirname(os.path.abspath(__file__))
R = os.path.dirname(os.path.dirname(QUI))
GIORNI = os.path.join(R, 'docs', 'temperature', 'data', 'giorni')
OUT = os.path.join(R, 'docs', 'il-tuo-giorno', 'data')
ALF = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_"


def cod(v):
    if v is None:
        return "__"
    n = max(0, min(4000, v + 600))
    return ALF[n // 64] + ALF[n % 64]


def serie():
    out = []
    for f in sorted(glob.glob(os.path.join(GIORNI, '[0-9]*.json'))):
        j = json.load(open(f, encoding='utf-8'))
        d0 = datetime.date.fromisoformat(j['da'])
        for i, r in enumerate(j['r']):
            if r is None or r[0] is None or r[1] is None:
                continue
            out.append((d0 + datetime.timedelta(days=i), r[0], r[1]))
    out.sort()
    return out


def main():
    prova = '--prova' in sys.argv
    S = serie()
    vecchio = json.load(open(os.path.join(OUT, 'temperature.json'), encoding='utf-8'))
    vecchi_csv = sorted(glob.glob(os.path.join(OUT, 'temperature_brera_giornaliere_*.csv')))
    righe_v = []
    for f in vecchi_csv:
        righe_v += open(f, encoding='utf-8-sig', newline='').read().splitlines()[1:]
    ultimo_v = datetime.date.fromisoformat(righe_v[-1].split(';')[0])
    pubbl = ['%s;%.2f;%.2f' % (d.isoformat(), tn, tx) for d, tn, tx in S]
    # controllo di metodo: dal 2017 all'ultimo giorno gia' presente, serie pubblicata e file di oggi coincidono
    a17 = [x for x in pubbl if '2017-01-01' <= x[:10] <= ultimo_v.isoformat()]
    v17 = [x for x in righe_v if x[:10] >= '2017-01-01']
    if a17 != v17:
        diversi = [(a, b) for a, b in zip(a17, v17) if a != b][:5]
        sys.exit('STOP: dal 2017 al %s la serie pubblicata non coincide con i CSV di oggi (%d contro %d; es. %s)' % (ultimo_v, len(a17), len(v17), diversi))
    righe = righe_v + [x for x in pubbl if x[:10] > ultimo_v.isoformat()]
    anni = {}
    for x in righe:
        ds, tn, tx = x.split(';')
        d = datetime.date.fromisoformat(ds)
        a = anni.setdefault(d.year, [None] * 366)
        doy = d.timetuple().tm_yday - 1
        if not calendar.isleap(d.year) and doy >= 59:
            doy += 1
        a[doy] = [round(float(tn) * 10), round(float(tx) * 10)]
    temps = {str(a): "".join(cod(g[0]) + cod(g[1]) if g else "____" for g in v) for a, v in sorted(anni.items())}
    for a, s in vecchio['temps'].items():
        n = temps.get(a)
        if int(a) == ultimo_v.year:  # l'anno in corso si confronta solo fino all'ultimo giorno gia' presente
            fino = ultimo_v.timetuple().tm_yday - 1
            if not calendar.isleap(ultimo_v.year) and fino >= 59:
                fino += 1
            n, s = n[:4 * (fino + 1)], s[:4 * (fino + 1)]
        if n != s:
            sys.exit('STOP: temperature.json dell\'anno %s non coincide con quello di oggi' % a)
    nuove = len(righe) - len(righe_v)
    print('serie pubblicata fino al %s; oggi il tuo giorno arriva al %s; giorni nuovi: %d (%s)'
          % (S[-1][0], ultimo_v, nuove, ', '.join(x[:10] for x in righe[len(righe_v):][:3]) + (' ...' if nuove > 3 else '')))
    if prova or nuove <= 0:
        print('niente scritto' + (' (prova)' if prova else ''))
        return
    with open(os.path.join(OUT, 'temperature.json'), 'w', encoding='utf-8') as f:
        json.dump({"anno_min": min(anni), "anno_max": max(anni), "temps": temps}, f, separators=(",", ":"))
    with tempfile.TemporaryDirectory() as t:
        grande = os.path.join(t, 'temperature_brera_giornaliere.csv')
        with open(grande, 'w', encoding='utf-8-sig', newline='') as f:
            f.write('data;minima_gradi;massima_gradi\r\n')
            f.write(''.join(x + '\r\n' for x in righe))
        subprocess.run([sys.executable, '-I', '-X', 'utf8', os.path.join(QUI, '10_dividi_temperature.py'), grande, OUT], check=True)
    print('scritto: temperature.json e CSV fino al', S[-1][0])


main()
