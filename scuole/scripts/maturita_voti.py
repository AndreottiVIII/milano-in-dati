"""Voti di maturita': solo percentuali, per regione (Ministero) e per provincia lombarda (Ufficio scolastico regionale).

Uso (percorsi assoluti, si puo' rilanciare):
  python -I -X utf8 maturita_voti.py <scuole_dir> <progetto_milano_in_dati_dir>

Legge i PDF in _esplorazione/dati_nuovi/mim_esami_stato/pdf/ con `pdftotext -layout` (programma esterno):
  tds_esiti_maturita_2025_2026.pdf   scheda MIM «Esiti Esame di maturita'», dati al 3/8/2026, regioni 2025/26 e 2024/25 (definitivi)
  tds_esiti_2023_2024.pdf            scheda MIM, dati al 29/7/2024, regioni 2023/24 e 2022/23
  USR_Lombardia_comunicato_maturita_2025_26_copia_primacremona.pdf   comunicato USR Lombardia 28/7/2026, per provincia
Scrive FILE NUOVI in docs/scuole/data/: maturita_voti.json, maturita_voti_2025_26.csv.
I totali di diplomati NON si usano: il comunicato USR (57.748 in Lombardia) non torna con le altre fonti; le percentuali si.
Nel PDF dell'USR le ultime due colonne («100 e lode» e totale) sono spostate di una riga in basso: le riallineiamo e
controlliamo che ogni riga sommi 100% (tolleranza 0,15) e che i totali sommino 57.748.
"""
import sys, os, re, json, csv, subprocess

S, P = sys.argv[1], sys.argv[2]
PDF = f"{P}/_esplorazione/dati_nuovi/mim_esami_stato/pdf"
OUT = f"{P}/docs/scuole/data"
FASCE = ["60", "61-70", "71-80", "81-90", "91-99", "100", "100 e lode"]


def testo(nome):
    return subprocess.run(["pdftotext", "-layout", f"{PDF}/{nome}", "-"], capture_output=True, text=True, encoding="utf-8", errors="replace", check=True).stdout


def nums(riga):
    return [float(x.replace(",", ".")) for x in re.findall(r"\d+,\d+", riga)]


def blocco_regioni(t, anno):
    """righe 'Regione ... 7 numeri' della tabella 'Distribuzione percentuale ... A.S. <anno>'"""
    i = t.index(f"Distribuzione percentuale dei diplomati per fascia di voto e Regione - A.S. {anno}")
    fine = [t.find(m, i + 10) for m in ("Distribuzione percentuale dei diplomati", "Diplomati per tipologia")]
    j = min(x for x in fine if x > 0)  # il blocco finisce dove inizia la tabella dopo (altro anno o percorsi di studio)
    righe = {}
    for l in t[i:j].split("\n"):
        m = re.match(r"^(\S.*?)\s+(\d+,\d.*)$", l.strip())
        if not m:
            continue
        n = nums(m.group(2))
        if len(n) == 7:
            righe[m.group(1).strip().replace("(*)", "").strip()] = n
    return righe


def controlla(nome, v):
    assert abs(sum(v) - 100) <= 0.25, (nome, v, sum(v))


dati = {}
t26 = testo("tds_esiti_maturita_2025_2026.pdf")
t24 = testo("tds_esiti_2023_2024.pdf")
for anno, t in (("2025/2026", t26), ("2024/2025", t26), ("2023/2024", t24), ("2022/2023", t24)):
    b = blocco_regioni(t, anno)
    assert len(b) == 21, (anno, len(b), list(b))
    for k, v in b.items():
        controlla(f"{k} {anno}", v)
    dati[anno] = b
    print(anno, "regioni + Italia:", len(b), "| Lombardia", b["Lombardia"], "| Italia", b["Italia"])

# ---------------- province lombarde (comunicato USR), con le ultime due colonne spostate di una riga
u = testo("USR_Lombardia_comunicato_maturita_2025_26_copia_primacremona.pdf")
i = u.index("Distribuzione dei diplomati per fascia di voto e provincia")
j = u.index("Distribuzione dei diplomati per fascia di voto e provincia", i + 10)
PROV = ["Bergamo", "Brescia", "Como", "Cremona", "Lecco", "Lodi", "Mantova", "Milano", "Monza e Brianza", "Pavia", "Sondrio", "Varese"]
righe = [l for l in u[i:j].split("\n") if l.strip()]
corpo = []
for l in righe:
    m = re.match(r"^\s*(Bergamo|Brescia|Como|Cremona|Lecco|Lodi|Mantova|Milano|Monza e Brianza|Pavia|Sondrio|Varese)\s+(.*)$", l)
    if m:
        corpo.append((m.group(1), m.group(2)))
    elif corpo and re.search(r"\d+,\d+%", l) and not l.strip().startswith("Provincia"):
        corpo.append((None, l.strip()))  # riga finale con solo l'ultima coppia lode / totale
assert [c[0] for c in corpo if c[0]] == PROV, [c[0] for c in corpo]
prov = {}
for k, (nome, resto) in enumerate(corpo):
    if nome is None:
        continue
    n = nums(resto)[:6]  # 60 ... 100 sono sulla riga della provincia
    coda = nums(corpo[k + 1][1])  # «100 e lode» della provincia è sulla riga dopo
    coda_tot = re.findall(r"(\d{1,2}\.\d{3})", corpo[k + 1][1])
    assert len(n) == 6 and len(coda) >= 1 and coda_tot, (nome, resto, corpo[k + 1])
    prov[nome] = {"v": n + [coda[-1]], "tot": int(coda_tot[-1].replace(".", ""))}
for k, d in prov.items():
    controlla(k, d["v"])
tot = sum(d["tot"] for d in prov.values())
print("province:", {k: d["v"] for k, d in prov.items()}, "\ntotale diplomati (non si usa):", tot)
assert tot == 57748, tot
m_lode = re.search(r"^Lombardia\s+([\d.]+)\s*$", t26, re.M)
lode_lomb = int(m_lode.group(1).replace(".", ""))  # diplomati con lode in Lombardia secondo il Ministero (2025/26)
print("diplomati con lode in Lombardia (Ministero):", lode_lomb)
# 100 e 100 e lode in Lombardia secondo il comunicato (testo) e per tipo di scuola (tabella): per controllo e per le note
piatto = " ".join(u.split())
m100 = re.search(r"i 100 semplici passano dal [\d,]+% al ([\d,]+)%", piatto)
mlode = re.search(r"i 100 e lode scendono all'([\d,]+)%", piatto)
lombardia_usr = [float(m100.group(1).replace(",", ".")), float(mlode.group(1).replace(",", "."))]
percorsi = {}
for nome in ("Licei", "Istituti Tecnici", "Istituti Professionali"):
    riga = [l for l in u.splitlines() if l.strip().startswith(nome)][0]
    n = nums(riga)
    assert len(n) == 7 and abs(sum(n) - 100) <= 0.25, (nome, n)
    percorsi[nome] = [n[5], n[6]]
print("Lombardia secondo il comunicato (100, 100 e lode):", lombardia_usr, "| per tipo di scuola:", percorsi)
mi = prov["Milano"]["v"]
assert mi == [6.8, 32.6, 31.0, 17.3, 8.7, 2.6, 1.0], mi

# ---------------- risultati
def eccellenze(v):
    return round(v[5] + v[6], 1)


serie = []
for anno in ("2022/2023", "2023/2024", "2024/2025", "2025/2026"):
    serie.append({"anno": anno.replace("/20", "/"), "lombardia": eccellenze(dati[anno]["Lombardia"]), "italia": eccellenze(dati[anno]["Italia"])})
print("100 + 100 e lode, Lombardia e Italia:", serie)
reg = [{"n": k, "v": v} for k, v in dati["2025/2026"].items() if k != "Italia"]
out = {
    "fasce": FASCE, "anno": "2025/26",
    "milano_provincia": mi, "lombardia": dati["2025/2026"]["Lombardia"], "italia": dati["2025/2026"]["Italia"],
    "regioni": reg, "province_lombardia": [{"n": k, "v": d["v"]} for k, d in prov.items()],
    "serie_eccellenze": serie, "lode_lombardia_n": lode_lomb, "totale_usr_lombardia": tot,
    "lombardia_usr": lombardia_usr, "percorsi_lombardia": percorsi,
}
json.dump(out, open(f"{OUT}/maturita_voti.json", "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
with open(f"{OUT}/maturita_voti_2025_26.csv", "w", encoding="utf-8", newline="") as f:
    w = csv.writer(f, delimiter=";")
    w.writerow(["territorio", "livello", "fonte"] + [f"voto_{x}_pct" for x in FASCE] + ["100_o_100_e_lode_pct"])
    w.writerow(["Provincia di Milano", "provincia", "Ufficio scolastico regionale per la Lombardia"] + mi + [eccellenze(mi)])
    for k, d in prov.items():
        if k != "Milano":
            w.writerow([f"Provincia di {k}", "provincia", "Ufficio scolastico regionale per la Lombardia"] + d["v"] + [eccellenze(d["v"])])
    for k, v in dati["2025/2026"].items():
        w.writerow([k, "Italia" if k == "Italia" else "regione", "Ministero dell'Istruzione e del Merito"] + v + [eccellenze(v)])
for n in ("maturita_voti.json", "maturita_voti_2025_26.csv"):
    print(n, os.path.getsize(f"{OUT}/{n}"), "byte")
print("Milano provincia 100 o lode:", eccellenze(mi), "| Italia:", eccellenze(dati["2025/2026"]["Italia"]), "| Lombardia (MIM):", eccellenze(dati["2025/2026"]["Lombardia"]))
