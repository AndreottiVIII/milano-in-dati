"""Scarica il PDF principale di tutte le delibere del Consiglio comunale di Milano
(categoria 90) da delibere.comune.milano.it, le piu' vecchie per prime.

Fonte: interfaccia JSON pubblica /api/documents/?categories=90 ; PDF da
/api/attachments/download/<id> (allegato "Principale", trovato nella pagina /documents/<id>).
robots.txt vuoto. Una richiesta alla volta, almeno 2 s tra l'una e l'altra.
Riprende da dove si e' fermato: salta i file gia' scaricati (registro CSV + file su disco).
Registro: ../raw/registro_delibere.csv
"""
import csv, json, re, sys, time, urllib.request, urllib.error
from pathlib import Path

BASE = "https://delibere.comune.milano.it"
UA = "Mozilla/5.0 (compatible; archivio-bot)"
PAUSA = 2.2
RAW = Path(__file__).resolve().parent.parent / "raw"
OUT = RAW / "delibere"
REG = RAW / "registro_delibere.csv"
ELENCO = RAW / "elenco_delibere.json"
CAMPI = ["id", "data", "numero", "anno", "titolo", "url", "file", "byte", "n_allegati", "esito"]

_ultima = 0.0
def get(url, binario=False):
    global _ultima
    attesa = PAUSA - (time.time() - _ultima)
    if attesa > 0:
        time.sleep(attesa)
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    try:
        with urllib.request.urlopen(req, timeout=300) as r:
            dati = r.read()
    finally:
        _ultima = time.time()
    return dati if binario else dati.decode("utf-8", "replace")

def con_ritentativo(f, *a):
    try:
        return f(*a)
    except Exception as e:
        print("  errore, riprovo:", e, flush=True)
        time.sleep(5)
        return f(*a)

def elenco():
    if ELENCO.exists():
        return json.loads(ELENCO.read_text(encoding="utf-8"))
    docs, p, tot = [], 1, 1
    while p <= tot:
        d = json.loads(con_ritentativo(get, f"{BASE}/api/documents/?categories=90&page={p}"))
        tot = d["total_pages"]
        docs += d["data"]
        print(f"elenco pagina {p}/{tot}", flush=True)
        p += 1
    ELENCO.write_text(json.dumps(docs, ensure_ascii=False), encoding="utf-8")
    return docs

def leggi_registro():
    if not REG.exists():
        return {}
    with open(REG, encoding="utf-8", newline="") as f:
        return {r["id"]: r for r in csv.DictReader(f)}

def scrivi_registro(reg):
    tmp = REG.with_suffix(".tmp")
    with open(tmp, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, CAMPI)
        w.writeheader()
        for r in sorted(reg.values(), key=lambda r: (r["data"], int(r["id"]))):
            w.writerow(r)
    tmp.replace(REG)

def num_pulito(n):
    n = re.sub(r"\s+", "_", str(n).strip())
    return n.zfill(4) if n.isdigit() else re.sub(r"[^\w-]", "", n)

def scarica(doc):
    did = doc["id"]
    pagina = get(f"{BASE}/documents/{did}")
    m = re.search(r'href="/api/attachments/show/(\d+)">\s*Principale', pagina)
    n_all = len(set(re.findall(r'/api/attachments/download/(\d+)', pagina))) - (1 if m else 0)
    if not m:
        raise RuntimeError("allegato Principale non trovato")
    url = f"{BASE}/api/attachments/download/{m.group(1)}"
    dati = get(url, True)
    if not dati.startswith(b"%PDF"):
        raise RuntimeError("non e' un PDF")
    nome = f"DELC_{doc['year']}_{num_pulito(doc['number'])}_{did}.pdf"
    (OUT / nome).write_bytes(dati)
    return url, nome, len(dati), n_all

def main():
    OUT.mkdir(parents=True, exist_ok=True)
    docs = sorted(elenco(), key=lambda d: (d["dt_doc"], d["id"]))
    reg = leggi_registro()
    for i, d in enumerate(docs, 1):
        sid = str(d["id"])
        r = reg.get(sid)
        if r and r["esito"] == "ok" and (OUT / r["file"]).exists():
            continue
        riga = {"id": sid, "data": d["dt_doc"], "numero": d["number"], "anno": d["year"],
                "titolo": " ".join(d["subject"].split()), "url": f"{BASE}/documents/{sid}",
                "file": "", "byte": 0, "n_allegati": "", "esito": ""}
        try:
            url, nome, n, na = con_ritentativo(scarica, d)
            riga.update(url=url, file=nome, byte=n, n_allegati=na, esito="ok")
        except Exception as e:
            riga["esito"] = f"errore: {e}"
        reg[sid] = riga
        scrivi_registro(reg)
        print(f"[{i}/{len(docs)}] {d['dt_doc']} {d['year']}/{d['number']} {riga['byte']} {riga['esito']}", flush=True)
    ok = sum(1 for r in reg.values() if r["esito"] == "ok")
    print(f"FINE: {ok} ok su {len(docs)}", flush=True)

if __name__ == "__main__":
    main()
