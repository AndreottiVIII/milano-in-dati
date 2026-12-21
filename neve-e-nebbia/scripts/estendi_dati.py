"""Porta a oggi i dati della pagina «Neve e nebbia» nella cartella di lavoro (NON tocca docs/ ne' i dati originali di pulito/).
Perche': l'archivio NOAA ISD/GSOD si e' fermato il 24/08/2025. Dal 25/08/2025 si usano i METAR dell'IEM (scarica_iem.py, iem_giorni.py).
Cosa fa, nell'ordine:
 1. copia pulito/isd/ e (se manca) raw/noaa/ nella cartella di lavoro;
 2. aggiunge ai file giornalieri di Linate e Malpensa le righe dal 25/08/2025 al penultimo giorno intero dei METAR IEM, con le stesse colonne
    (neve = neve in atto nel testo del METAR, anche mista a pioggia; nebbia = FG con visibilita' sotto 1000 m nello stesso rapporto);
 3. rifa le tabelle (costruisci_giorni.py) e i JSON della pagina (pagina_dati.py) dentro <lavoro>/uscita/.
GSOD non si aggiorna (NOAA vieta /data/ nel robots.txt e comunque e' fermo): i campi GSOD dei periodi nuovi restano vuoti.
Uso: python -I -X utf8 estendi_dati.py <cartella_strand_originale> <cartella_di_lavoro> <serie_unica_brera.csv>"""
import sys, os, shutil, subprocess
import pandas as pd

orig, lav, serie = [os.path.abspath(a) for a in sys.argv[1:4]]
QUI = os.path.dirname(os.path.abspath(__file__))
os.makedirs(os.path.join(lav, "pulito", "isd"), exist_ok=True)
for f in os.listdir(os.path.join(orig, "pulito", "isd")):
    shutil.copy2(os.path.join(orig, "pulito", "isd", f), os.path.join(lav, "pulito", "isd", f))
if not os.path.isdir(os.path.join(lav, "raw", "noaa", "gsod")):
    os.makedirs(os.path.join(lav, "raw", "noaa"), exist_ok=True)
    shutil.copytree(os.path.join(orig, "raw", "noaa", "gsod"), os.path.join(lav, "raw", "noaa", "gsod"))
iem = pd.read_csv(os.path.join(lav, "pulito", "iem_giorni.csv"))
ultimo = iem[iem.n_hours >= 20].date.max()          # ultimo giorno intero
print("ultimo giorno intero nei METAR IEM:", ultimo)
CHIAVE = {"LINATE": "160800-99999", "MALPENSA": "160660-99999"}
for st, k in CHIAVE.items():
    fn = os.path.join(lav, "pulito", "isd", "isd_giorni_%s.csv" % k)
    base = pd.read_csv(fn, dtype={"date": str})
    base = base[base.date <= "2025-08-24"]
    x = iem[(iem.station == st) & (iem.date > "2025-08-24") & (iem.date <= ultimo)]
    n = pd.DataFrame(index=range(len(x)), columns=base.columns)
    n["date"] = x.date.values; n["station"] = k
    n["n_obs"] = x.n_rep.values; n["n_hours"] = x.n_hours.values
    for c in ("n_obs_presentweather", "metar_text_n"): n[c] = x.n_rep.values
    for c in ("n_obs_manual_pw", "n_obs_auto_pw", "n_snowdepth_reports", "metar_auto_n", "metar_text_vv_n", "at_snow", "at_fog"): n[c] = 0
    n["snow_strict_n"] = x.snow_in_atto.values; n["snow_wide_n"] = x.snow_in_atto.values; n["snow_heavy_n"] = x.snow_heavy.values
    n["metar_text_snow_n"] = x.snow_text.values
    for c in ("fog_code_strict_n", "fog_code_wide_n", "fog_code_vis_lt1km_n", "metar_text_fog_n", "metar_text_fogdense_n"): n[c] = x.fog_vis.values
    n["min_vis_m"] = x.min_vis_m.values
    n["report_types"] = ["IEM-METAR:%d" % v for v in x.n_rep.values]
    out = pd.concat([base, n], ignore_index=True)
    out.to_csv(fn, index=False, encoding="utf-8")
    print(st, "righe:", len(base), "+", len(n))
r = subprocess.run([sys.executable, "-I", "-X", "utf8", os.path.join(QUI, "costruisci_giorni.py"), lav, serie], capture_output=True, text=True)
print(r.stdout[-400:], r.stderr[-800:])
if r.returncode: sys.exit(r.returncode)
r = subprocess.run([sys.executable, "-I", "-X", "utf8", os.path.join(QUI, "pagina_dati.py"), lav, os.path.join(lav, "uscita")], capture_output=True, text=True)
print(r.stdout[-1500:], r.stderr[-800:])
