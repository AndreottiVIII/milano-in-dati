"""Quanto sono lunghi i periodi di fila SENZA neve a Linate? (per la scheda «L'ultima nevicata a Milano»)
Un giorno «con neve» e' un giorno (UTC) con almeno un rapporto con neve (anche mista a pioggia): per i dati NOAA
snow_obs_strict oppure snow_metar_text (prima del 2006: solo strict); per i dati IEM (dal 2011) snow_text.
Si elencano i periodi tra un giorno con neve e il successivo, con quanti giorni mancano dai dati (meno di 4 ore osservate).
Uso: python -I -X utf8 record_digiuno.py <cartella_strand_originale> <cartella_di_lavoro> [stazione]"""
import sys, os
import pandas as pd
import numpy as np

orig, lav = [os.path.abspath(a) for a in sys.argv[1:3]]
st = sys.argv[3] if len(sys.argv) > 3 else "LINATE"
isd = pd.read_csv(os.path.join(orig, "pulito", "giorni_neve_nebbia.csv"), usecols=["date", "station", "isd_n_hours", "snow_obs_wide", "snow_metar_text", "snow_obs_strict"])
isd = isd[isd.station == st].copy()
isd["neve"] = ((isd.snow_metar_text == 1) | (isd.snow_obs_strict == 1)).astype(int)
isd["ore"] = isd.isd_n_hours
iem = pd.read_csv(os.path.join(lav, "pulito", "iem_giorni.csv"))
iem = iem[(iem.station == st) & (iem.date >= "2011-01-01")].copy()
iem["neve"] = iem.snow_text.astype(int)
iem["ore"] = iem.n_hours
isd = isd[isd.date < "2011-01-01"]   # dal 2011 si usano i METAR dell'IEM (piu' completi dei dati NOAA, che dal 2024 hanno giorni a meta')
d = pd.concat([isd[["date", "neve", "ore"]], iem[["date", "neve", "ore"]]]).drop_duplicates("date").sort_values("date")
d = d[d.date >= "1951-10-01"].reset_index(drop=True)
d["dt"] = pd.to_datetime(d.date)
d["ok"] = d.ore >= 4
nv = d[d.neve == 1].reset_index(drop=True)
rows = []
for a, b in zip(nv.dt[:-1], nv.dt[1:]):
    n = (b - a).days - 1
    mancanti = int((d[(d.dt > a) & (d.dt < b)].ok == False).sum() + max(0, n - len(d[(d.dt > a) & (d.dt < b)])))
    rows.append((a.date(), b.date(), n, mancanti))
G = pd.DataFrame(rows, columns=["ultimo_giorno_con_neve", "giorno_con_neve_dopo", "giorni_senza", "giorni_senza_dati"])
G["affidabile"] = G.giorni_senza_dati <= 0.05 * G.giorni_senza
print("Periodi piu' lunghi senza neve (tutti):")
print(G.sort_values("giorni_senza", ascending=False).head(12).to_string(index=False))
print("\nSolo con dati quasi completi (<=5% di giorni senza dati):")
print(G[G.affidabile].sort_values("giorni_senza", ascending=False).head(8).to_string(index=False))
ultimo = nv.dt.iloc[-1]
fine = d.dt.iloc[-1]
print("\nUltimo giorno con neve:", ultimo.date(), " ultimo giorno nei dati:", fine.date(), " giorni passati da allora fino a quel giorno:", (fine - ultimo).days)
