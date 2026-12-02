"""
02_scarica_archivio_comune.py

FONTE: copie su web.archive.org delle pagine ufficiali del Comune di Milano
  https://www.comune.milano.it/benemerenzeciviche/ambroginiANNO   (ANNO 2007-2023; 2024-2025 provati)
  (NON si interroga comune.milano.it: solo l'archivio web, che redirige alla copia piu' vicina.)
METODO: una richiesta ogni 6 secondi, nome del programma dichiarato nello User-Agent.
  Ogni pagina e' salvata in raw/comune_ambroginiANNO.html e non viene riscaricata.
  Se l'archivio risponde 429/503/5xx: attesa crescente e nuovo tentativo (nessun aggiramento);
  dopo 6 tentativi si passa oltre e si riprova alla prossima esecuzione.
  La data della copia usata e' scritta in raw/wayback_log.csv (anno, url, data copia, byte).
Riprendibile: rieseguire il programma; salta le pagine gia' salvate.
"""
import csv, os, re, sys, time
import urllib.request, urllib.error

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(BASE, "raw")
LOG = os.path.join(RAW, "wayback_log.csv")
UA = "milano-in-dati-ricerca/1.0 (dati aperti sui premiati civici; ricerca non commerciale)"
YEARS = [int(a) for a in sys.argv[1:]] or list(range(2007, 2026))
PAUSE = 6


def target(year):
    if year >= 2024:
        return f"https://www.comune.milano.it/ambrogini{year}"
    return f"https://www.comune.milano.it/benemerenzeciviche/ambrogini{year}"


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=90) as r:
        return r.status, r.geturl(), r.read()


log_rows = []
if os.path.exists(LOG):
    log_rows = list(csv.reader(open(LOG, encoding="utf-8")))
else:
    log_rows = [["anno", "url_originale", "url_copia", "data_copia", "byte"]]

for y in YEARS:
    out = os.path.join(RAW, f"comune_ambrogini{y}.html")
    if os.path.exists(out) and os.path.getsize(out) > 20000:
        continue
    # l'ultima copia di www.comune.milano.it e' la pagina di blocco 403: si usa la copia di
    # www2.comune.milano.it (stesse pagine) del gennaio 2026, poi il percorso senza data
    url = "https://web.archive.org/web/20260105id_/" + target(y).replace("://www.", "://www2.")
    done = False
    for attempt in range(6):
        try:
            st, final, data = fetch(url)
            if st == 200 and len(data) > 20000 and b"sfondoRed" in data:
                open(out, "wb").write(data)
                m = re.search(r"/web/(\d{14})", final)
                log_rows.append([y, target(y), final, m.group(1) if m else "", len(data)])
                csv.writer(open(LOG, "w", encoding="utf-8", newline="")).writerows(log_rows)
                print(y, "ok", len(data), final, flush=True)
            else:
                print(y, "risposta strana", st, len(data), final, flush=True)
            done = True
            break
        except urllib.error.HTTPError as e:
            wait = 60 * (attempt + 1) if e.code in (429, 503, 502, 504) else 10
            print(y, "HTTP", e.code, "attendo", wait, flush=True)
            if e.code == 404:
                print(y, "non presente in archivio")
                done = True
                break
            time.sleep(wait)
        except Exception as e:
            print(y, "errore", repr(e), flush=True)
            time.sleep(30)
    time.sleep(PAUSE)
print("fine")
