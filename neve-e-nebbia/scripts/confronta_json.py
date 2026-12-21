"""Confronta i JSON della pagina pubblicati (docs/neve-e-nebbia/data) con quelli rifatti nella cartella di lavoro.
Stampa solo le differenze: chiavi nuove, righe nuove, valori cambiati nelle righe che esistevano gia'.
Uso: python -I -X utf8 confronta_json.py <cartella_vecchia> <cartella_nuova>"""
import sys, os, json

a, b = [os.path.abspath(x) for x in sys.argv[1:3]]
J = lambda d, n: json.load(open(os.path.join(d, n), encoding="utf-8"))


def conf(x, y, path, out):
    if isinstance(x, dict) and isinstance(y, dict):
        for k in sorted(set(x) | set(y)):
            if k not in x: out.append("NUOVA chiave %s/%s" % (path, k))
            elif k not in y: out.append("PERSA chiave %s/%s" % (path, k))
            else: conf(x[k], y[k], path + "/" + k, out)
    elif isinstance(x, list) and isinstance(y, list):
        if x and isinstance(x[0], dict) and ("w" in x[0] or "y" in x[0] or "d" in x[0]):
            kk = "w" if "w" in x[0] else ("y" if "y" in x[0] else "d")
            mx = {r[kk]: r for r in x}; my = {r[kk]: r for r in y}
            for k in sorted(set(mx) | set(my)):
                if k not in mx: out.append("RIGA NUOVA %s %s=%s: %s" % (path, kk, k, json.dumps(my[k], ensure_ascii=False)))
                elif k not in my: out.append("RIGA PERSA %s %s=%s" % (path, kk, k))
                else: conf(mx[k], my[k], "%s[%s=%s]" % (path, kk, k), out)
        elif x != y:
            out.append("CAMBIATA lista %s: %s -> %s" % (path, json.dumps(x, ensure_ascii=False)[:200], json.dumps(y, ensure_ascii=False)[:200]))
    elif x != y:
        out.append("CAMBIATO %s: %r -> %r" % (path, x, y))


for n in ("inverni.json", "anni.json", "decenni.json", "ricordi.json", "meta.json"):
    out = []
    conf(J(a, n), J(b, n), n, out)
    print("=====", n, ":", len(out), "differenze")
    for r in out[:60]: print("  ", r)
