"""Nuove partite IVA: Milano, Lombardia, non residenti, e confronto con le imprese iscritte al Registro.
Fonte: MEF, Dipartimento delle Finanze, Osservatorio sulle partite IVA (aperture di partite IVA per provincia e per anno;
tabella regione x natura giuridica). I diritti del sito sono riservati: si pubblicano solo somme annue, con la citazione,
e nessuna tabella copiata.
I CSV letti sono quelli scaricati il 30/11/2026 da _esplorazione/dati_nuovi_scripts/osiva_scarica*.py.

Uso: python -I -X utf8 partite_iva.py <milano-in-dati_dir assoluto>
Legge:  _esplorazione/dati_nuovi/mef_partite_iva/serie_province_lombardia.csv
        _esplorazione/dati_nuovi/mef_partite_iva/v2_regione_per_natura_giuridica_<anno>_b1.csv e _b2.csv  (riga Lombardia)
        docs/imprese/data/milano_annuale.csv   (imprese iscritte al Registro, provincia di Milano senza Monza)
Scrive (file NUOVI):
        docs/imprese/data/partite_iva.json
        docs/imprese/data/partite_iva_milano.csv
"""
import csv, json, os, sys

P = sys.argv[1]
M = os.path.join(P, "_esplorazione", "dati_nuovi", "mef_partite_iva")
D = os.path.join(P, "docs", "imprese", "data")


def num(x):
    x = x.strip().replace(".", "").replace(",", ".")
    return float(x) if x else None


def leggi(path):
    with open(path, encoding="utf-8", newline="") as fh:
        return list(csv.reader(fh, delimiter=";"))


# ---- aperture per provincia, 2009-2025
s = leggi(os.path.join(M, "serie_province_lombardia.csv"))
anni = [int(a) for a in s[0][1:]]
serie = {}
for r in s[1:]:
    if r[0] in ("provincia", "Provincia"):
        continue
    serie[r[0]] = {a: int(num(v)) for a, v in zip(anni, r[1:])}
mi, tot = serie["Milano"], serie["TOTALE"]
mb = serie["Monza E Brianza"]
# controllo: la somma delle 12 province e il totale
for a in anni:
    somma = sum(v[a] for k, v in serie.items() if k != "TOTALE")
    assert somma == tot[a], (a, somma, tot[a])

# ---- non residenti e totale Lombardia dalla tabella regione x natura giuridica
non_res, tot_nat = {}, {}
for a in range(2011, 2026):
    f1 = os.path.join(M, "v2_regione_per_natura_giuridica_%d_b1.csv" % a)
    f2 = os.path.join(M, "v2_regione_per_natura_giuridica_%d_b2.csv" % a)
    r1, r2 = leggi(f1), leggi(f2)
    assert r1[1] == ["Persone fisiche", "Società di persone", "Società di capitali", "Non residenti"], r1[1]
    riga1 = [r for r in r1 if r and r[0] == "Lombardia"][0]
    riga2 = [r for r in r2 if r and r[0] == "Lombardia"][0]
    non_res[a] = int(num(riga1[4]))
    tot_nat[a] = int(num(riga2[2]))
    assert tot_nat[a] == tot[a], (a, tot_nat[a], tot[a])   # stesso totale lombardo nelle due tabelle

# ---- imprese iscritte al Registro, provincia di Milano senza Monza
iscr = {}
with open(os.path.join(D, "milano_annuale.csv"), encoding="utf-8", newline="") as fh:
    for r in csv.DictReader(fh):
        if r["perimetro"].startswith("provincia di Milano (senza"):
            iscr[int(r["anno"])] = int(r["iscrizioni"])
assert iscr[2025] == 26262, iscr[2025]

righe = []
for a in anni:
    resto = tot[a] - mi[a]
    righe.append({
        "anno": a, "milano": mi[a], "lombardia": tot[a], "lombardia_senza_milano": resto,
        "quota_milano_pct": round(100 * mi[a] / tot[a], 1),
        "non_residenti_lombardia": non_res.get(a), "iscritte_registro": iscr.get(a),
        "rapporto_piva_su_iscritte": round(mi[a] / iscr[a], 2) if a in iscr else None,
        "var_pct_milano": round(100 * (mi[a] / mi[a - 1] - 1), 1) if a - 1 in mi else None,
    })

for r in righe:
    print(r)

R = {r["anno"]: r for r in righe}
print("--- controlli")
print("Milano 2025 / 2024:", mi[2025], mi[2024], "variazione %", round(100 * (mi[2025] / mi[2024] - 1), 1))
print("rapporto 2025", round(mi[2025] / iscr[2025], 2), "2016", round(mi[2016] / iscr[2016], 2))
print("quota Milano 2025 su Lombardia", R[2025]["quota_milano_pct"], "2016", R[2016]["quota_milano_pct"], "2009", R[2009]["quota_milano_pct"])
print("resto Lombardia 2016", R[2016]["lombardia_senza_milano"], "2025", R[2025]["lombardia_senza_milano"], "2021", R[2021]["lombardia_senza_milano"])
print("non residenti 2016", non_res[2016], "2021", non_res[2021], "2024", non_res[2024], "2025", non_res[2025])
print("aumento 2016-2024 Milano", mi[2024] - mi[2016], "non residenti", non_res[2024] - non_res[2016])
print("aumento 2020-2021 Milano", mi[2021] - mi[2020], "non residenti", non_res[2021] - non_res[2020], "resto Lombardia", R[2021]["lombardia_senza_milano"] - R[2020]["lombardia_senza_milano"])
print("Milano senza non residenti lombardi (minimo): 2016", mi[2016] - non_res[2016], "2024", mi[2024] - non_res[2024], "2025", mi[2025] - non_res[2025])
print("non residenti su Lombardia %: 2016", round(100 * non_res[2016] / tot[2016], 1), "2021", round(100 * non_res[2021] / tot[2021], 1), "2025", round(100 * non_res[2025] / tot[2025], 1))
print("fuori Lombardia? non residenti in Italia 2021 = 41.478 (nazionale)")

out = {
    "fonte": "MEF, Dipartimento delle Finanze, Osservatorio sulle partite IVA (aperture annue; sito consultato il 30/11/2026)",
    "licenza": "Nessuna licenza: diritti riservati. Si pubblicano solo somme annue con la citazione della fonte.",
    "perimetro": "Provincia di Milano senza Monza e Brianza (che e provincia a se).",
    "anni": righe,
    "note": {
        "non_residenti": "Soggetti non residenti in Italia con partita IVA italiana, in tutta la Lombardia (tabella per regione e natura giuridica). Il dettaglio per provincia non esiste: che siano soprattutto a Milano e un'ipotesi.",
        "iscritte_registro": "Imprese iscritte al Registro delle imprese, provincia di Milano senza Monza e Brianza (Movimprese, InfoCamere per Unioncamere).",
    },
}
with open(os.path.join(D, "partite_iva.json"), "w", encoding="utf-8") as fh:
    json.dump(out, fh, ensure_ascii=False, indent=1)
with open(os.path.join(D, "partite_iva_milano.csv"), "w", encoding="utf-8", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["anno", "aperture_partite_iva_milano", "variazione_pct_su_anno_prima", "aperture_lombardia", "aperture_lombardia_senza_milano",
                "quota_milano_su_lombardia_pct", "non_residenti_lombardia", "imprese_iscritte_registro_milano", "partite_iva_per_impresa_iscritta"])
    for r in righe:
        w.writerow([r["anno"], r["milano"], "" if r["var_pct_milano"] is None else r["var_pct_milano"], r["lombardia"], r["lombardia_senza_milano"],
                    r["quota_milano_pct"], "" if r["non_residenti_lombardia"] is None else r["non_residenti_lombardia"],
                    "" if r["iscritte_registro"] is None else r["iscritte_registro"], "" if r["rapporto_piva_su_iscritte"] is None else r["rapporto_piva_su_iscritte"]])
print("scritti i file")
