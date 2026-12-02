"""
06_unisci_classificazione.py

Unisce la tabella di base (raw/base_premiati.csv) con le classificazioni 2007-2026 lette dalle motivazioni
(raw/classificazione/out_N.json) e produce:
  dati/premiati.csv            tabella finale (senza motivazioni)
  dati/motivazioni_locali.csv  id + motivazione (resta fuori dal sito: testi del Comune senza licenza)
  dati/da_rivedere.csv         casi incerti (nome, anno, campo dubbio, perche')
  dati/copertura.csv           premiati per anno, fonte principale, giudizio
METODO: per 2007-2026 ambito, sesso, tipo, imprenditore, religioso vengono dalle classificazioni (lettura
  della motivazione; per il 2026 conoscenza generale perche' mancano le motivazioni). Per 1946-2006 (solo
  elenco nome/anno/premio) sesso da nome proprio e titoli, tipo da parole chiave, ambito solo se i titoli
  (Mons., Don, On., Gen., Maestro) o il nome dell'ente lo dicono; altrimenti vuoto.
Riprendibile: tutto da file locali.
"""
import csv, json, os, re, sys, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ambrlib as L
from overrides import WP_AGGIUNTE

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(BASE, "raw")
DATI = os.path.join(BASE, "dati")
os.makedirs(DATI, exist_ok=True)

base = list(csv.DictReader(open(os.path.join(RAW, "base_premiati.csv"), encoding="utf-8")))
# le classificazioni sono legate all'id della prima versione della base (raw/classificazione/base_v1_per_id.csv);
# si ricollegano alle righe attuali con la chiave (anno, categoria, nome_fonte)
v1 = {r["id"]: (r["anno"], r["categoria"], r["nome_fonte"]) for r in csv.DictReader(
    open(os.path.join(RAW, "classificazione", "base_v1_per_id.csv"), encoding="utf-8"))}
cls_key = {}
for n in range(1, 6):
    for x in json.load(open(os.path.join(RAW, "classificazione", f"out_{n}.json"), encoding="utf-8")):
        cls_key[v1[str(x["id"])]] = x
# 2026: l'attestato "Commissariati Garibaldi-Venezia e Lorenteggio" e' stato diviso in due righe dopo il confronto con altre testate
_old = ("2026", "attestato", "Commissariati di Polizia Garibaldi-Venezia e Lorenteggio")
if _old in cls_key:
    for nm in ("Commissariato di Polizia Garibaldi-Venezia", "Commissariato di Polizia Lorenteggio"):
        c2 = dict(cls_key[_old]); c2["nome"] = nm
        cls_key[("2026", "attestato", nm)] = c2
# 2026: ruoli letti negli articoli (Affaritaliani 13/11/2026, milanobiz.it) dopo la classificazione per nome
CORR_2026 = {
    "Franz Wilhelm Baruffaldi Preis": dict(ambito="sanita_medicina", sesso="M", nota="chirurgo del Niguarda (articoli di stampa)"),
    "Francesco Imprezzabile": dict(ambito="sicurezza_soccorso", sesso="M", nota="agente di Polizia Locale morto durante un inseguimento (stampa)"),
    "Elena Pero": dict(ambito="informazione_giornalismo", sesso="F", nota="giornalista sportiva, tennis (stampa)"),
    "Achille Barosi": dict(ambito="altro", sesso="M", nota="giovane vittima dell'incendio di Crans-Montana (stampa)"),
    "Chiara Costanzo": dict(ambito="altro", sesso="F", nota="giovane vittima dell'incendio di Crans-Montana (stampa)"),
    "Enrico Rizzi": dict(ambito="politica_istituzioni", sesso="M", nota="politico (Affaritaliani)"),
}
for _k, _v in CORR_2026.items():
    for _kk in list(cls_key):
        if _kk[0] == "2026" and cls_key[_kk]["nome"] == _k:
            cls_key[_kk] = dict(cls_key[_kk], classificazione="conoscenza", **_v)
NAME_POST = {
    (2014, "Nino Formicola, in arte Gaspare"): "Nino Formicola (Gaspare)",
    (2017, "Pasquale Di Molfetta - Linus"): "Pasquale Di Molfetta (Linus)",
}
cls = {}
for b0 in base:
    k = (b0["anno"], b0["categoria"], b0["nome_fonte"])
    if k in cls_key:
        cls[b0["id"]] = cls_key[k]
try:
    extra = json.load(open(os.path.join(RAW, "classificazione", "correzioni.json"), encoding="utf-8"))
    for k, v in extra.items():
        cls.setdefault(k, {}).update(v)
except FileNotFoundError:
    pass

out, motiv, rivedere = [], [], []
scartati_placeholder = []


def add_rev(r, campo, perche, livello="incerto"):
    rivedere.append([r["anno"], r["nome"], r["categoria"], campo, perche, r["classificazione"], livello])


for b in base:
    y = int(b["anno"])
    # righe segnaposto delle pagine del Comune ("Inserire il nome / Descrizione")
    if (b["nome_pulito"] or "").strip().lower() in ("nome", "") and b["fonte_elenco"] == "archivio_comune" and y >= 2007 and b["motivazione"].strip().lower() == "descrizione":
        scartati_placeholder.append(b)
        continue
    r = dict(id=b["id"], anno=y, categoria=b["categoria"], nome=b["nome"], nome_fonte=b["nome_fonte"], tipo=b["tipo"],
             sesso=b["sesso"], ambito=b["ambito"], imprenditore=b["imprenditore"], religioso=b["religioso"],
             alla_memoria=b["alla_memoria"], fonte_elenco=b["fonte_elenco"], fonte_url=b["fonte_url"],
             ha_motivazione=b["ha_motivazione"], classificazione=b["classificazione"], note=b["note"])
    notes = [n for n in b["note"].split(" | ") if n]
    c = cls.get(b["id"])
    if c:
        r["nome"] = c["nome"]
        r["tipo"] = c["tipo"]
        r["sesso"] = c["sesso"] if c["tipo"] == "persona" else ""
        r["ambito"] = c["ambito"]
        r["imprenditore"] = int(c["imprenditore"])
        r["religioso"] = int(c["religioso"]) if c["tipo"] == "persona" else 0
        r["classificazione"] = c["classificazione"]
        notes = [n for n in notes if not n.startswith("titoli in fonte")]
        if c.get("titoli"):
            notes.append("titoli in fonte: " + c["titoli"])
        if c.get("nota"):
            notes.append(c["nota"])
        if "(" in (b["nome_pulito"] or ""):
            notes.append("in fonte: " + b["nome_pulito"])
        if y == 2026:
            r["ha_motivazione"] = 0
    else:
        # righe 1946-2006 (e 2 righe extra del PDF 2007-2011)
        if r["tipo"] == "persona":
            if r["sesso"] == "incerto":
                add_rev(r, "sesso", "nome proprio ambiguo o assente nell'elenco storico (nessuna motivazione)")
        if r["tipo"] == "ente":
            r["sesso"] = ""
    if r["tipo"] == "ente":
        r["religioso"] = 0
    # imprenditore vuoto per le righe senza motivazione; religioso 0/1 gia' impostato
    if (y, r["nome"]) in NAME_POST:
        notes.append("in fonte: " + r["nome"])
        r["nome"] = NAME_POST[(y, r["nome"])]
    r["note"] = " | ".join(notes)
    if c and c["classificazione"] == "incerta":
        add_rev(r, "ambito", c.get("nota") or "classificazione incerta")
    elif c and c.get("nota") and y >= 2007 and re.search(r"anche|dubb|ambigu|\?|incert|tra |oppure|non chiaro|sesso|imprenditore", c["nota"], re.I):
        add_rev(r, "ambito/altro", c["nota"], "ambito_ambiguo")
    if c and r["tipo"] == "persona" and r["sesso"] == "incerto":
        add_rev(r, "sesso", c.get("nota") or "sesso non deducibile")
    out.append(r)
    if b["motivazione"].strip():
        motiv.append([b["id"], b["anno"], b["nome"], b["motivazione"]])

WP_URL = "https://it.wikipedia.org/wiki/Ambrogino_d%27oro"
for i, (anno, cat, nome, tipo, sesso, amb, imp, rel, nota) in enumerate(WP_AGGIUNTE, 1):
    r = dict(id=f"wp{i}", anno=anno, categoria=cat, nome=nome, nome_fonte=nome, tipo=tipo, sesso=sesso, ambito=amb,
             imprenditore=imp, religioso=rel, alla_memoria=1 if cat == "medaglia_memoria" else 0,
             fonte_elenco="wikipedia", fonte_url=WP_URL, ha_motivazione=0,
             classificazione="nome" if amb else "incerta",
             note=("solo su Wikipedia, assente dall'elenco del Comune trovato" + ("; " + nota if nota else "")))
    if tipo == "persona" and nome.split()[0].lower() in ("giuseppe",):
        pass
    out.append(r)
    add_rev(r, "presenza", "voce presente solo su Wikipedia (non nell'elenco ufficiale del Comune)", "fonte_debole")

COLS = ["id", "anno", "categoria", "nome", "tipo", "sesso", "ambito", "imprenditore", "religioso", "alla_memoria",
        "fonte_elenco", "fonte_url", "ha_motivazione", "classificazione", "note", "nome_fonte"]
out.sort(key=lambda r: (r["anno"], r["categoria"], r["nome"]))
with open(os.path.join(DATI, "premiati.csv"), "w", encoding="utf-8", newline="") as f:
    w = csv.DictWriter(f, fieldnames=COLS, extrasaction="ignore")
    w.writeheader()
    w.writerows(out)
with open(os.path.join(DATI, "motivazioni_locali.csv"), "w", encoding="utf-8", newline="") as f:
    w = csv.writer(f)
    w.writerow(["id", "anno", "nome", "motivazione"])
    w.writerows(motiv)
with open(os.path.join(DATI, "da_rivedere.csv"), "w", encoding="utf-8", newline="") as f:
    w = csv.writer(f)
    w.writerow(["anno", "nome", "categoria", "campo_dubbio", "perche", "classificazione", "livello"])
    w.writerows(sorted(rivedere, key=lambda x: (x[0], x[1])))
print(collections.Counter(x[6] for x in rivedere))
print(len(out), "righe;", len(scartati_placeholder), "segnaposto scartati;", len(rivedere), "casi da rivedere")
