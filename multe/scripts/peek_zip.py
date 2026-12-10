"""Guarda dentro uno zip remoto SENZA scaricarlo tutto: legge solo la fine del file
(elenco dei file contenuti) e l'inizio del primo file, con richieste 'Range'.
Uso: python -I peek_zip.py URL cartella_di_uscita [byte_da_leggere_del_primo_file]"""
import sys, struct, zlib, urllib.request, os

def get(url, rng):
    req = urllib.request.Request(url, headers={"Range": "bytes=" + rng, "User-Agent": "milano-in-dati-ricerca"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read(), r.headers

url, out = sys.argv[1], sys.argv[2]
n = int(sys.argv[3]) if len(sys.argv) > 3 else 300000
os.makedirs(out, exist_ok=True)
data, h = get(url, "-70000")
tot = int(h.get("Content-Range", "bytes 0-0/0").split("/")[-1])
print("dimensione zip:", tot)
i = data.rfind(b"PK\x05\x06")
eocd = data[i:i+22]
_, _, _, _, nent, cdsize, cdoff, _ = struct.unpack("<IHHHHIIH", eocd)
print("file contenuti:", nent)
if cdoff == 0xFFFFFFFF or nent == 0xFFFF:
    print("zip64: non gestito"); sys.exit()
cd, _ = get(url, "%d-%d" % (cdoff, cdoff + cdsize - 1))
p = 0; ents = []
for _ in range(nent):
    sig, vm, vn, fl, comp, mt, md, crc, csz, usz, nl, el, cl, dn, ia, ea, lo = struct.unpack("<IHHHHHHIIIHHHHHII", cd[p:p+46])
    name = cd[p+46:p+46+nl].decode("utf-8", "replace")
    ents.append((name, comp, csz, usz, lo)); p += 46 + nl + el + cl
for e in ents[:20]:
    print(e)
name, comp, csz, usz, lo = ents[0]
lh, _ = get(url, "%d-%d" % (lo, lo + 29))
nl, el = struct.unpack("<HH", lh[26:30])
start = lo + 30 + nl + el
raw, _ = get(url, "%d-%d" % (start, start + n - 1))
d = zlib.decompressobj(-15)
txt = d.decompress(raw)
fn = os.path.join(out, "inizio_" + os.path.basename(name))
open(fn, "wb").write(txt)
print("scritto", fn, len(txt), "byte")
