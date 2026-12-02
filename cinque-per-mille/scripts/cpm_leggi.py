"""Lettore comune degli elenchi del 5 per mille (Agenzia delle Entrate).

FONTE: Agenzia delle Entrate, "5 per mille - Elenco enti destinatari del contributo ammessi in una o piu'
categorie di beneficiari" (elenco complessivo), un gruppo di CSV per anno finanziario (AF).
I file NON si scaricano da qui (il sito dell'Agenzia blocca i programmi): si mettono a mano in
    cinque-per-mille/raw/afAAAA/parte*.csv
e si scrive la data dell'edizione in cinque-per-mille/scripts/anni.json. Per aggiungere il 2020-2024 basta
questo: i nomi delle colonne che cambiano tra gli anni (Volontariato/ETS, Importo totale/Importo totale
erogabile, la colonna dei resti sotto i 100 euro) sono riconosciuti qui sotto.

METODO:
- ogni file ha qualche riga di titolo; la tabella comincia dalla riga che inizia con "Prog;";
- numeri all'italiana: punto per le migliaia, virgola per i decimali;
- il codice fiscale ha un apostrofo davanti (per Excel): si toglie;
- nelle sette colonne di categoria c'e' "X" (ammesso) e, solo nel 2025, anche "R" (significato non
  spiegato nei file): si tengono entrambi i segni, separati, cosi' chi usa i dati decide.
"""
import csv, glob, json, os

QUI = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(QUI)                     # milano-in-dati/cinque-per-mille
RAW = os.path.join(BASE, 'raw')

# nome breve della categoria -> nomi possibili della colonna nei diversi anni
CATEGORIE = [
    ('ets', ('ETS', 'ETS e ONLUS', 'Volontariato')),  # 2019 "Volontariato"; 2022-2023 "ETS e ONLUS"; dal 2024 "ETS"
    ('asd', ('ASD',)),
    ('rsc', ('Ricerca scientifica',)),
    ('rsa', ('Ricerca sanitaria',)),
    ('cmn', ('Comuni',)),
    ('bc', ('Beni culturali e paesaggistici',)),
    ('ap', ('Enti Gestori aree protette',)),
]


def anni_config():
    with open(os.path.join(QUI, 'anni.json'), encoding='utf-8') as f:
        return json.load(f)


def anni_disponibili():
    """Gli anni con la cartella raw/afAAAA piena E una riga in anni.json, in ordine."""
    cfg = anni_config()
    out = []
    for a in sorted(cfg):
        if glob.glob(os.path.join(RAW, 'af' + a, 'parte*.csv')):
            out.append(a)
    return out


def num(s):
    s = (s or '').strip()
    if not s:
        return 0.0
    return float(s.replace('.', '').replace(',', '.'))


def _col(h, *nomi):
    for n in nomi:
        if n in h:
            return n
    return None


def leggi(anno):
    """Tutte le righe dell'elenco complessivo di un anno finanziario, come dizionari."""
    righe = []
    files = sorted(glob.glob(os.path.join(RAW, 'af' + anno, 'parte*.csv')),
                   key=lambda p: int(''.join(c for c in os.path.basename(p) if c.isdigit()) or 0))
    assert files, 'nessun CSV per AF' + anno
    for f in files:
        with open(f, encoding='utf-8-sig', newline='') as fh:
            lines = fh.read().splitlines()
        i = next(k for k, l in enumerate(lines) if l.startswith('Prog;'))
        h = next(csv.reader([lines[i]], delimiter=';'))
        ctot = [k for k in h if k.startswith('Importo totale')][0]
        cesp = _col(h, 'Importo delle scelte espresse')
        cgen = _col(h, 'Importo proporzionale per le scelte generiche')
        cres = [k for k in h if 'inferiori a 100' in k]
        cat = [(k, _col(h, *nomi)) for k, nomi in CATEGORIE]
        for r in csv.reader(lines[i + 1:], delimiter=';'):
            if len(r) < 14 or not r[1].strip():
                continue
            d = dict(zip(h, r))
            segni = {k: d[c].strip() for k, c in cat if c and d.get(c, '').strip()}
            righe.append(dict(
                prog=int(num(d['Prog'])) if d['Prog'].strip() else None, parte=os.path.basename(f),
                cf=d['Codice fiscale'].strip().strip("'").strip(),
                nome=' '.join(d['Denominazione'].split()),
                reg=d['Regione'].strip(), pr=d['PR'].strip(), com=d['Comune'].strip().upper(),
                cat_x=[k for k, v in segni.items() if v == 'X'],
                cat_r=[k for k, v in segni.items() if v == 'R'],
                altri_segni=sorted({v for v in segni.values() if v not in ('X', 'R')}),
                scelte=int(round(num(d['Numero scelte']))),
                esp=num(d[cesp]) if cesp else 0.0,
                gen=num(d[cgen]) if cgen else 0.0,
                res=num(d[cres[0]]) if cres else 0.0,
                tot=num(d[ctot]),
            ))
    return righe


def e_milano(r):
    """Sede legale nel comune di Milano (non la provincia: San Donato Milanese ecc. restano fuori)."""
    return r['com'] == 'MILANO' and r['pr'] == 'MI'
