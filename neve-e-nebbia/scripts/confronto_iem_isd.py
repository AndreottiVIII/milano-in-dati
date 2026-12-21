"""Confronta i conteggi dai METAR dell'IEM (pulito/iem_giorni.csv) con quelli dei dati NOAA della pagina (pulito/giorni_neve_nebbia.csv)
sugli anni in cui coesistono (2006-2025), per vedere se si possono unire. Stampa tabelle per anno e per inverno.
Uso: python -I -X utf8 confronto_iem_isd.py <cartella_strand_originale> <cartella_di_lavoro>"""
import sys, os
import pandas as pd

orig, lav = [os.path.abspath(a) for a in sys.argv[1:3]]
isd = pd.read_csv(os.path.join(orig, "pulito", "giorni_neve_nebbia.csv"), usecols=["date", "station", "isd_n_hours", "snow_obs_strict", "snow_metar_text", "fog_code_vis_lt1km", "vis_lt1km_any"])
iem = pd.read_csv(os.path.join(lav, "pulito", "iem_giorni.csv"))
m = isd.merge(iem, on=["date", "station"], how="inner")
m = m[(m.date >= "2006-07-01") & (m.date <= "2025-08-24") & m.station.isin(["LINATE", "MALPENSA"])]
m["anno"] = m.date.str[:4].astype(int)
m["mese"] = m.date.str[5:7].astype(int)
m["inv"] = m.anno + (m.mese >= 11).astype(int)
print("giorni in comune:", len(m), " (ore ISD>=4 e rapporti IEM>=4):", ((m.isd_n_hours >= 4) & (m.n_hours >= 4)).sum())
ok = m[(m.isd_n_hours >= 4) & (m.n_hours >= 4)]
for st in ("LINATE", "MALPENSA"):
    x = ok[ok.station == st]
    print("\n==", st, "NEVE: giorni per anno solare nov-mar (inverni)")
    w = x[x.mese.isin([11, 12, 1, 2, 3])].groupby("inv")[["snow_obs_strict", "snow_metar_text", "snow_text", "snow_in_atto"]].sum()
    print(w.to_string())
    print("accordo giorno per giorno strict vs snow_in_atto: ", pd.crosstab(x.snow_obs_strict, x.snow_in_atto).to_string().replace("\n", " | "))
    print("\n==", st, "NEBBIA per anno: ISD fog_code_vis_lt1km | IEM fog_vis | ISD vis_lt1km_any | IEM vis_lt1km")
    n = x.groupby("anno")[["fog_code_vis_lt1km", "fog_vis", "vis_lt1km_any", "vis_lt1km"]].sum()
    print(n.to_string())
