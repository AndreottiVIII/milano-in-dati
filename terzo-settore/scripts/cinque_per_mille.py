"""Il 5 per mille dei grandi enti con sede a Milano e delle altre 17 grandi citta.
Fonte: Agenzia delle Entrate, "5 per mille anno finanziario 2025 - Elenco enti destinatari del contributo ammessi
in una o piu categorie di beneficiari", 7 file CSV (aggiornati al 5/11/2026), scaricati il 30/11/2026.
Nessuna licenza scritta sul sito: elenco pubblicato per legge; si usano solo somme per citta e per categoria e i nomi
degli enti (organizzazioni, mai persone).

Uso: python -I -X utf8 cinque_per_mille.py <milano-in-dati_dir assoluto>
Legge:  _esplorazione/dati_nuovi/cinque_per_mille/ade/parte1..7.csv
        terzo-settore/pulito/runts_enti_italia_senza_persone.csv   (per sezione RUNTS, tramite codice fiscale)
        docs/terzo-settore/data/citta.csv                          (abitanti 1/1/2025 delle 18 grandi citta)
        docs/terzo-settore/data/riepilogo.json                     (residenti Milano e Italia)
Scrive (file NUOVI, non modifica quelli esistenti):
        docs/terzo-settore/data/cinque_per_mille.json
        docs/terzo-settore/data/cinque_per_mille_citta.csv
        docs/terzo-settore/data/cinque_per_mille_milano_primi.csv
"""
import csv, glob, json, os, sys

P = sys.argv[1]
ADE = os.path.join(P, "_esplorazione", "dati_nuovi", "cinque_per_mille", "ade")
D = os.path.join(P, "docs", "terzo-settore", "data")


def num(s):
    s = s.strip().replace(".", "").replace(",", ".")
    return float(s) if s else 0.0


def intero(s):
    s = s.strip().replace(".", "")
    return int(s) if s else 0


# ---------------------------------------------------------------- lettura
rows = []
for f in sorted(glob.glob(os.path.join(ADE, "parte*.csv"))):
    with open(f, encoding="utf-8-sig", errors="replace", newline="") as fh:
        lines = fh.read().splitlines()
    i = [k for k, l in enumerate(lines) if l.startswith("Prog;")][0]
    for r in csv.DictReader(lines[i:], delimiter=";"):
        if not r["Prog"].strip():
            continue
        rows.append({
            "cf": r["Codice fiscale"].strip("'").strip(),
            "nome": r["Denominazione"].strip(),
            "reg": r["Regione"].strip(),
            "pr": r["PR"].strip(),
            "com": r["Comune"].strip().upper(),
            "ets": r["ETS"].strip() == "X",
            "asd": r["ASD"].strip() == "X",
            "rsc": r["Ricerca scientifica"].strip() == "X",
            "rsa": r["Ricerca sanitaria"].strip() == "X",
            "cmn": r["Comuni"].strip() == "X",
            "bc": r["Beni culturali e paesaggistici"].strip() == "X",
            "ap": r["Enti Gestori aree protette"].strip() == "X",
            "scelte": intero(r["Numero scelte"]),
            "imp": num(r["Importo totale erogabile"]),
        })
n_tot = len(rows)
assert n_tot == 96059, n_tot
doppi = n_tot - len({r["cf"] for r in rows})
tot_imp = sum(r["imp"] for r in rows)
tot_scelte = sum(r["scelte"] for r in rows)
senza_importo = sum(1 for r in rows if r["imp"] == 0)
print("enti", n_tot, "codici fiscali ripetuti", doppi, "importo", round(tot_imp), "scelte", tot_scelte, "senza importo", senza_importo)

# ---------------------------------------------------------------- citta
CITTA = {"Roma": "RM", "Milano": "MI", "Napoli": "NA", "Torino": "TO", "Palermo": "PA", "Genova": "GE",
         "Bologna": "BO", "Firenze": "FI", "Bari": "BA", "Catania": "CT", "Verona": "VR", "Venezia": "VE",
         "Messina": "ME", "Padova": "PD", "Brescia": "BS", "Parma": "PR", "Trieste": "TS", "Prato": "PO"}
ab = {}
with open(os.path.join(D, "citta.csv"), encoding="utf-8", newline="") as fh:
    for r in csv.DictReader(fh):
        ab[r["citta"]] = int(r["abitanti_2025"])
assert set(ab) == set(CITTA), set(ab) ^ set(CITTA)
riep = json.load(open(os.path.join(D, "riepilogo.json"), encoding="utf-8"))
ab_mi = ab["Milano"]


def citta_stat(nome, pr):
    r = [x for x in rows if x["com"] == nome.upper() and x["pr"] == pr]
    imp = sum(x["imp"] for x in r)
    r.sort(key=lambda x: -x["imp"])
    return {
        "citta": nome, "pr": pr, "enti": len(r), "scelte": sum(x["scelte"] for x in r), "importo": round(imp, 2),
        "abitanti": ab[nome], "euro_per_abitante": round(imp / ab[nome], 2),
        "enti_per_10000": round(len(r) / ab[nome] * 1e4, 1),
        "primo_ente": r[0]["nome"] if r else "", "primo_ente_importo": round(r[0]["imp"], 2) if r else 0,
        "primo_ente_pct": round(100 * r[0]["imp"] / imp, 1) if imp else 0,
        "primi10_pct": round(100 * sum(x["imp"] for x in r[:10]) / imp, 1) if imp else 0,
        "importo_senza_primo": round(imp - (r[0]["imp"] if r else 0), 2),
        "euro_per_abitante_senza_primo": round((imp - (r[0]["imp"] if r else 0)) / ab[nome], 2),
        "mediana_importo_ente": round(sorted(x["imp"] for x in r)[len(r) // 2], 2) if r else 0,
    }


citta = [citta_stat(n, p) for n, p in CITTA.items()]
citta.sort(key=lambda c: -c["euro_per_abitante"])
for c in citta:
    print("%-9s enti %5d  %12.0f euro  %7.1f euro/ab  primo %4.1f%%  primi10 %4.1f%%  senza primo %6.1f euro/ab" % (
        c["citta"], c["enti"], c["importo"], c["euro_per_abitante"], c["primo_ente_pct"], c["primi10_pct"], c["euro_per_abitante_senza_primo"]))
tot_18 = sum(c["importo"] for c in citta)
print("18 citta importo", round(tot_18), "quota su Italia", round(100 * tot_18 / tot_imp, 1))

# ---------------------------------------------------------------- Milano
mi = [x for x in rows if x["com"] == "MILANO" and x["pr"] == "MI"]
mi.sort(key=lambda x: -x["imp"])
imp_mi = sum(x["imp"] for x in mi)
scelte_mi = sum(x["scelte"] for x in mi)
print("Milano enti", len(mi), "importo", round(imp_mi), "scelte", scelte_mi, "quota importo", round(100 * imp_mi / tot_imp, 2), "quota scelte", round(100 * scelte_mi / tot_scelte, 2))

# concentrazione
conc = []
for k in (1, 3, 5, 10, 50, 100, 500):
    s = sum(x["imp"] for x in mi[:k])
    conc.append({"primi": k, "importo": round(s, 2), "pct": round(100 * s / imp_mi, 1)})
print("concentrazione", conc)
# nomi brevi per i grafici (scelti a mano, uno per ente tra i primi 15)
BREVI = [("FONDAZIONE AIRC", "AIRC, ricerca sul cancro"), ("EMERGENCY", "Emergency"), ("ISTITUTO EUROPEO DI ONCOLOGIA", "IEO, oncologia"),
         ("FONDAZIONE UMBERTO VERONESI", "Fondazione Veronesi"), ("FONDAZIONE IRCCS ISTITUTO NAZIONALE DEI TUMORI", "Istituto nazionale dei tumori"),
         ("OSPEDALE S. RAFFAELE", "Ospedale San Raffaele"), ("FAI - FONDO", "FAI, ambiente"), ("VIDAS", "VIDAS"),
         ("FONDAZIONE PEZZOLI", "Fondazione Pezzoli, Parkinson"), ("CENTRO CARDIOLOGICO", "Centro cardiologico Monzino"), ("ACTIONAID", "ActionAid"),
         ("ASSOCIAZIONE OPERA SAN FRANCESCO", "Associazione Opera San Francesco"), ("FONDAZIONE OPERA SAN FRANCESCO", "Fondazione Opera San Francesco"),
         ("LEGA ITALIANA PER LA LOTTA", "Lega italiana lotta ai tumori"), ("FONDAZIONE IRCCS ISTITUTO NEUROLOGICO", "Istituto neurologico Besta")]


def breve(nome):
    for k, v in BREVI:
        if nome.upper().startswith(k):
            return v
    return nome.title()


primi = []
for x in mi[:15]:
    primi.append({"nome": x["nome"], "breve": breve(x["nome"]), "importo": round(x["imp"], 2), "scelte": x["scelte"], "pct": round(100 * x["imp"] / imp_mi, 2),
                  "ets": x["ets"], "ricerca": x["rsc"] or x["rsa"], "asd": x["asd"]})
    print("  ", x["nome"][:60], round(x["imp"]), x["scelte"], "ETS" if x["ets"] else "", "RICERCA" if (x["rsc"] or x["rsa"]) else "")

# classi di importo
CL = [(0, 1000, "meno di 1.000 euro"), (1000, 5000, "da 1.000 a 5.000"), (5000, 20000, "da 5.000 a 20.000"),
      (20000, 100000, "da 20.000 a 100.000"), (100000, 1000000, "da 100.000 a 1 milione"), (1000000, 1e12, "1 milione o piu")]


def classi(lst):
    out = []
    tot = sum(x["imp"] for x in lst)
    for a, b, n in CL:
        s = [x for x in lst if a <= x["imp"] < b]
        out.append({"n": n, "da": a, "enti": len(s), "enti_pct": round(100 * len(s) / len(lst), 1),
                    "importo": round(sum(x["imp"] for x in s), 2), "importo_pct": round(100 * sum(x["imp"] for x in s) / tot, 1)})
    return out


cl_mi, cl_it = classi(mi), classi(rows)
for a, b in zip(cl_mi, cl_it):
    print("  classe", a["n"], "| Milano enti", a["enti"], a["enti_pct"], "% importo", a["importo_pct"], "% | Italia enti", b["enti_pct"], "% importo", b["importo_pct"], "%")

# categorie (prima categoria in cui l'ente e ammesso: ricerca, poi Terzo settore, poi sport, poi il resto)
def cat(x):
    if x["rsc"] or x["rsa"]:
        return "Ricerca"
    if x["ets"]:
        return "Terzo settore"
    if x["asd"]:
        return "Sport dilettantistico"
    return "Altro (comuni, beni culturali, aree protette)"


NOMI_CAT = ["Ricerca", "Terzo settore", "Sport dilettantistico", "Altro (comuni, beni culturali, aree protette)"]


def per_cat(lst):
    tot = sum(x["imp"] for x in lst)
    out = []
    for n in NOMI_CAT:
        s = [x for x in lst if cat(x) == n]
        out.append({"n": n, "enti": len(s), "enti_pct": round(100 * len(s) / len(lst), 1), "importo": round(sum(x["imp"] for x in s), 2),
                    "importo_pct": round(100 * sum(x["imp"] for x in s) / tot, 1)})
    return out


cat_mi, cat_it = per_cat(mi), per_cat(rows)
for a, b in zip(cat_mi, cat_it):
    print("  categoria", a["n"], "| Milano", a["enti"], a["importo_pct"], "% | Italia", b["enti"], b["importo_pct"], "%")
# ricerca: sanitaria / scientifica, separate
for lab, f in (("ricerca sanitaria", "rsa"), ("ricerca scientifica", "rsc")):
    print("  ", lab, "Milano", sum(1 for x in mi if x[f]), round(sum(x["imp"] for x in mi if x[f])), "Italia", sum(1 for x in rows if x[f]), round(sum(x["imp"] for x in rows if x[f])))
# quota di Milano per categoria (sul totale Italia della stessa categoria)
for a, b in zip(cat_mi, cat_it):
    print("  quota Milano su Italia, %s: enti %.1f%% importo %.1f%%" % (a["n"], 100 * a["enti"] / b["enti"], 100 * a["importo"] / b["importo"]))

# sezione RUNTS (tramite codice fiscale) per gli enti di Milano
runts = {}
with open(os.path.join(P, "terzo-settore", "pulito", "runts_enti_italia_senza_persone.csv"), encoding="utf-8", newline="") as fh:
    for r in csv.DictReader(fh, delimiter=";"):
        runts[r["cf"]] = r
SEZ = {"ORGANIZZAZIONI DI VOLONTARIATO": "Volontariato (ODV)", "ASSOCIAZIONI DI PROMOZIONE SOCIALE": "Promozione sociale (APS)",
       "IMPRESE SOCIALI": "Imprese sociali", "ALTRI ENTI DEL TERZO SETTORE": "Altri enti del Terzo settore"}
sez = {}
fuori = []
for x in mi:
    r = runts.get(x["cf"])
    k = SEZ.get(r["sezione"], "Altro RUNTS") if r else "Non nel RUNTS"
    s = sez.setdefault(k, {"n": k, "enti": 0, "importo": 0.0})
    s["enti"] += 1
    s["importo"] += x["imp"]
    if not r:
        fuori.append(x)
sez_mi = []
for k, s in sorted(sez.items(), key=lambda kv: -kv[1]["importo"]):
    sez_mi.append({"n": k, "enti": s["enti"], "importo": round(s["importo"], 2), "importo_pct": round(100 * s["importo"] / imp_mi, 1)})
    print("  sezione RUNTS", k, s["enti"], round(s["importo"]), round(100 * s["importo"] / imp_mi, 1), "%")
print("  non nel RUNTS: ASD", sum(1 for x in fuori if x["asd"]), "ricerca", sum(1 for x in fuori if x["rsc"] or x["rsa"]), "primi", [(x["nome"][:30], round(x["imp"])) for x in fuori[:4]])
# i RUNTS di Milano con la sigla "5 per mille": quanti sono nell'elenco ADE per CF
runts_mi_5 = [r for r in runts.values() if r["comune"].upper() == "MILANO" and r["provincia"] == "MI"]
cf_ade = {x["cf"] for x in rows}
print("RUNTS Milano", len(runts_mi_5), "di cui con 5x1000 Si", sum(1 for r in runts_mi_5 if r["cinque_per_mille"] == "Si"), "e presenti nell'elenco ADE", sum(1 for r in runts_mi_5 if r["cf"] in cf_ade))

# per scelta (euro per ogni firma)
print("euro per scelta: Milano", round(imp_mi / scelte_mi, 1), "Italia", round(tot_imp / tot_scelte, 1))
# enti di Milano ogni 10.000 abitanti: uguale all'Italia?
print("Milano scelte per abitante", round(scelte_mi / ab_mi, 2))

# Italia senza i grandi: importo dell'Italia senza i primi 10 enti di Milano
imp_it_senza_mi = tot_imp - imp_mi
print("Italia senza gli enti di Milano", round(imp_it_senza_mi))

# ---------------------------------------------------------------- scrittura
out = {
    "fonte": "Agenzia delle Entrate, 5 per mille anno finanziario 2025, elenco enti destinatari ammessi (CSV, aggiornato al 5/11/2026)",
    "scaricato": "2026-11-30",
    "italia": {"enti": n_tot, "importo": round(tot_imp, 2), "scelte": tot_scelte, "enti_senza_importo": senza_importo,
               "euro_per_scelta": round(tot_imp / tot_scelte, 2), "classi": cl_it, "categorie": cat_it},
    "milano": {"enti": len(mi), "importo": round(imp_mi, 2), "scelte": scelte_mi,
               "quota_importo_pct": round(100 * imp_mi / tot_imp, 1), "quota_enti_pct": round(100 * len(mi) / n_tot, 1),
               "quota_scelte_pct": round(100 * scelte_mi / tot_scelte, 1),
               "euro_per_scelta": round(imp_mi / scelte_mi, 2), "euro_per_abitante": round(imp_mi / ab_mi, 2),
               "abitanti": ab_mi, "concentrazione": conc, "primi": primi, "classi": cl_mi, "categorie": cat_mi, "sezioni_runts": sez_mi,
               "enti_senza_importo": sum(1 for x in mi if x["imp"] == 0), "non_runts": len(fuori), "non_runts_importo": round(sum(x["imp"] for x in fuori), 2)},
    "citta": citta,
}
with open(os.path.join(D, "cinque_per_mille.json"), "w", encoding="utf-8") as fh:
    json.dump(out, fh, ensure_ascii=False, indent=1)
with open(os.path.join(D, "cinque_per_mille_citta.csv"), "w", encoding="utf-8", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["citta", "enti", "scelte", "importo_euro", "abitanti_2025", "euro_per_abitante", "quota_primo_ente_pct", "quota_primi_10_enti_pct", "euro_per_abitante_senza_primo_ente"])
    for c in citta:
        w.writerow([c["citta"], c["enti"], c["scelte"], c["importo"], c["abitanti"], c["euro_per_abitante"], c["primo_ente_pct"], c["primi10_pct"], c["euro_per_abitante_senza_primo"]])
with open(os.path.join(D, "cinque_per_mille_milano_primi.csv"), "w", encoding="utf-8", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["posto", "ente", "scelte", "importo_euro", "quota_su_milano_pct"])
    for i, x in enumerate(mi[:50], 1):
        w.writerow([i, x["nome"], x["scelte"], x["imp"], round(100 * x["imp"] / imp_mi, 2)])
print("scritti i file")
