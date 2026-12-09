# Scarica da ISTAT (API SDMX, licenza CC BY 4.0) le tabelle sulle coppie che non c'erano ancora.
# UNA richiesta ogni 90 secondi, User-Agent dichiarato, si ferma su 429/403 o dopo due errori di fila.
# Salva in ../raw/ (dati non fidati: si leggono soltanto, mai eseguiti). Riprende da dove si e' fermato.
import os, sys, time, csv, datetime, urllib.request, urllib.error
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(BASE, 'raw'); REG = os.path.join(RAW, '_registro.csv')
UA = 'milanoindati-ricerca/1.0'
R = os.path.dirname(BASE)
sette = '.015146+001272+010025+037006+048017+058091+063049+ITC45+IT...........'
# tutti i comuni della provincia (codici ISTAT dal file dei comuni del sito)
cod = []
for r in csv.DictReader(open(os.path.join(R, 'docs', 'hinterland', 'data', 'comuni.csv'), encoding='utf-8')):
    cod.append(r['cod'])
# l'indirizzo con 188 codici e' rifiutato (400): si chiedono tutti i comuni d'Italia con il carattere jolly e poi si filtra in locale
tutti = '.........'
PIANO = [
    ('DF_DCSS_FAMILY_NUCLEI_3_GC', sette, 'DF_DCSS_FAMILY_NUCLEI_3_GC__9terr.csv'),
    ('DF_DCSS_HCUE_COM_5_COM', tutti, 'DF_DCSS_HCUE_COM_5_COM__tutti_comuni.csv'),
    ('DF_DCSS_FAMILY_NUCLEI_1_GC', sette, 'DF_DCSS_FAMILY_NUCLEI_1_GC__9terr.csv'),
]
def attendi():
    if os.path.exists(REG):
        righe = list(csv.reader(open(REG, encoding='utf-8')))
        if righe:
            ult = datetime.datetime.fromisoformat(righe[-1][0])
            d = 91 - (datetime.datetime.now() - ult).total_seconds()
            if d > 0: time.sleep(d)
err = 0
for df, key, nome in PIANO:
    dest = os.path.join(RAW, nome)
    if os.path.exists(dest) and os.path.getsize(dest) > 0:
        print('gia presente', nome); continue
    attendi()
    url = f"https://esploradati.istat.it/SDMXWS/rest/data/IT1,{df},1.0/{key}"
    req = urllib.request.Request(url, headers={'Accept': 'application/vnd.sdmx.data+csv', 'User-Agent': UA})
    stato = ''; n = 0
    try:
        with urllib.request.urlopen(req, timeout=300) as r:
            b = r.read(); stato = str(r.status); n = len(b)
        open(dest, 'wb').write(b); err = 0
    except urllib.error.HTTPError as e:
        stato = str(e.code); err += 1
    except Exception as e:
        stato = 'ERR ' + type(e).__name__; err += 1
    with open(REG, 'a', encoding='utf-8', newline='') as f:
        csv.writer(f).writerow([datetime.datetime.now().isoformat(timespec='seconds'), url, stato, n, nome])
    print(stato, n, nome, flush=True)
    if stato in ('429', '403') or err >= 2:
        print('STOP'); break
