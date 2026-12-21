"""Dai METAR/SPECI scaricati da scarica_iem.py ai conteggi giornalieri (giorno UTC, come nei dati NOAA della pagina).
Scrive <cartella>/pulito/iem_giorni.csv: una riga per stazione (LINATE, MALPENSA) e giorno con rapporti.
Colonne: date, station, n_rep (rapporti), n_hours (ore UTC con almeno un rapporto), snow_text (neve nel testo METAR, stessa regola di
`snow_metar_text` dei dati NOAA: SN o SG, escluso BLSN/DRSN; comprende VCSN), snow_in_atto (come snow_text ma senza VC: neve che cade sulla
stazione), snow_pura (neve in atto non mista a pioggia), snow_hours (ore UTC con neve in atto), snow_heavy (neve forte: +SN),
fog_vis (FG con visibilita' sotto 1000 m nello stesso rapporto), vis_lt1km (visibilita' minima sotto 1000 m), min_vis_m.
Uso: python -I -X utf8 iem_giorni.py <cartella_di_lavoro>
Come modulo: analizza(metar) e giorni_da_righe(righe) servono anche a aggiorna_ultima_nevicata.py."""
import sys, os, re, csv, glob, collections

NOME = {"LIML": "LINATE", "LIMC": "MALPENSA"}
re_tok = re.compile(r"^([-+]|VC)?(MI|PR|BC|DR|BL|SH|TS|FZ)*(DZ|RA|SN|SG|IC|PL|GR|GS|UP|BR|FG|FU|VA|DU|SA|HZ|PY|PO|SQ|FC|SS|DS)+$")
re_wind = re.compile(r"^(VRB|\d{3})\d{2,3}(G\d{2,3})?(KT|MPS)$")
DESC = ("MI", "PR", "BC", "DR", "BL", "SH", "TS", "FZ")


def analizza(metar):
    """-> (neve_testo, neve_in_atto, neve_forte, nebbia, vis_m, neve_pura) per un rapporto; None se non e' un METAR/SPECI"""
    body = metar.split("=")[0]
    for kw in (" BECMG", " TEMPO", " NOSIG", " RMK"):
        k = body.find(kw)
        if k >= 0:
            body = body[:k]
    toks = body.split()
    if len(toks) < 3:
        return None
    neve = atto = forte = fog = pura = False
    vis = None
    visdone = False
    for t in toks[2:]:
        if t == "CAVOK":
            vis = 10000
        if not visdone and re.match(r"^\d{4}$", t) and vis is None:
            vis = int(t); visdone = True
        if re_wind.match(t) or re.match(r"^\d{3}V\d{3}$", t):
            continue
        if re_tok.match(t):
            vc = t.startswith("VC")
            core = t.lstrip("+-")
            if vc:
                core = core[2:]
            desc = []                       # qualificatori (MI PR BC DR BL SH TS FZ), poi fenomeni a coppie di lettere
            while core[:2] in DESC:
                desc.append(core[:2]); core = core[2:]
            fen = [core[i:i + 2] for i in range(0, len(core), 2)]
            if ("SN" in fen or "SG" in fen) and "DR" not in desc and "BL" not in desc:
                neve = True
                if not vc:
                    atto = True
                    if "RA" not in fen and "DZ" not in fen:
                        pura = True         # neve non mista a pioggia
                    if t.startswith("+") and "SN" in fen:
                        forte = True
            if "FG" in fen and not vc:
                fog = True
    return neve, atto, forte, fog, vis, pura


def giorni_da_righe(righe):
    """righe: iterabile di (stazione 'LINATE'/'MALPENSA', 'YYYY-MM-DD HH:MM', metar) -> dict {(staz, data): conteggi}"""
    out = collections.defaultdict(lambda: dict(rep=0, h=set(), neve=0, atto=0, pura=0, sh=set(), forte=0, fogvis=0, vis1=0, minvis=None))
    for staz, valid, m in righe:
        a = analizza(m)
        if a is None:
            continue
        d, h = valid[:10], int(valid[11:13])
        x = out[(staz, d)]
        x["rep"] += 1; x["h"].add(h)
        neve, atto, forte, fog, vis, pura = a
        if neve: x["neve"] = 1
        if atto: x["atto"] = 1; x["sh"].add(h)
        if pura: x["pura"] = 1
        if forte: x["forte"] = 1
        if vis is not None:
            if x["minvis"] is None or vis < x["minvis"]: x["minvis"] = vis
            if vis < 1000:
                x["vis1"] = 1
                if fog: x["fogvis"] = 1
    return out


def leggi_csv_iem(fn):
    staz = NOME.get(os.path.basename(fn).split("_")[0])
    if not staz:
        return
    with open(fn, encoding="utf-8", errors="replace", newline="") as f:
        for r in csv.DictReader(f):
            yield staz, r["valid"], r["metar"]


if __name__ == "__main__":
    base = os.path.abspath(sys.argv[1])

    def tutte():
        for fn in sorted(glob.glob(os.path.join(base, "raw", "iem", "*_*.csv"))):
            yield from leggi_csv_iem(fn)
    righe = giorni_da_righe(tutte())
    os.makedirs(os.path.join(base, "pulito"), exist_ok=True)
    dest = os.path.join(base, "pulito", "iem_giorni.csv")
    with open(dest, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["date", "station", "n_rep", "n_hours", "snow_text", "snow_in_atto", "snow_pura", "snow_hours", "snow_heavy", "fog_vis", "vis_lt1km", "min_vis_m"])
        for (st, d), x in sorted(righe.items(), key=lambda k: (k[0][0], k[0][1])):
            w.writerow([d, st, x["rep"], len(x["h"]), x["neve"], x["atto"], x["pura"], len(x["sh"]), x["forte"], x["fogvis"], x["vis1"], "" if x["minvis"] is None else x["minvis"]])
    print("scritto", dest, len(righe), "righe")
