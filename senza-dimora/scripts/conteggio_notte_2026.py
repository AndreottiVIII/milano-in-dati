"""Conteggio ISTAT delle persone senza dimora in una notte (26 gennaio 2026) nei 14 comuni centro di area metropolitana.
Uso: python -I -X utf8 senza-dimora/scripts/conteggio_notte_2026.py <Report_Il-conteggio-delle-PSD-14-CCAM.pdf>
Scrive docs/senza-dimora/data/conteggio_notte_2026.json e conteggio_notte_2026.csv.

FONTE: ISTAT, «Le persone senza dimora: il conteggio nei 14 Comuni centro di area metropolitana. Primi risultati
gennaio 2026», comunicato del 25/3/2026, Prospetto 1 (CC BY 4.0):
https://www.istat.it/comunicato-stampa/le-persone-senza-dimora-il-conteggio-nei-14-comuni-centro-di-area-metropolitana-primi-risultati/
(copia del PDF: _idee/corriere_2026-12-18/fonti/raw/senza-dimora/ nella cartella principale; serve pypdf).

COSA CONTA: persone di almeno 18 anni che nella notte del 26/1/2026 erano in strada (spazi pubblici, sistemazioni di fortuna)
o ospiti delle strutture di accoglienza notturna. Esclusi minori, insediamenti, stabili occupati, ospiti di privati.
Non confrontabile con le indagini ISTAT precedenti (lo scrive l'ISTAT) ne' con gli iscritti in anagrafe.

CONTROLLI (il programma si ferma se uno fallisce): 14 comuni; in struttura + in strada = totale per ogni riga;
la somma dei 14 = riga TOTALE (10.037); la quota in strada ricalcolata = quella stampata (al decimale).
"""
import csv, json, os, re, sys, logging
import pypdf
logging.disable(logging.WARNING)
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(R, 'docs', 'senza-dimora', 'data')


def check(nome, ok, info=''):
    print(('OK     ' if ok else 'ERRORE ') + nome, info)
    if not ok:
        raise SystemExit(1)


testo = '\n'.join(p.extract_text() for p in pypdf.PdfReader(sys.argv[1]).pages)
i = testo.find('PROSPETTO 1.')
check('Prospetto 1 trovato', i >= 0)
blocco = testo[i:i + 3000]
num = lambda s: int(s.replace('.', ''))
dec = lambda s: float(s.replace(',', '.'))
riga = re.compile(r'^\s*([A-Z][A-Za-z ]+?|TOTALE 14 CCAM)\s+([\d.]+)\s+([\d.]+)\s+([\d.]+)\s+([\d,]+)\s+([\d.]+)\s+([\d,]+)\s*$', re.M)
citta, tot = [], None
for m in riga.finditer(blocco):
    r = {'comune': m.group(1).strip(), 'in_struttura': num(m.group(2)), 'in_strada': num(m.group(3)), 'totale': num(m.group(4)),
         'in_strada_pct': dec(m.group(5)), 'posti_letto': num(m.group(6)), 'posti_su_persone_pct': dec(m.group(7))}
    if r['comune'].startswith('TOTALE'):
        tot = r
        break
    citta.append(r)
check('14 comuni e la riga del totale', len(citta) == 14 and tot is not None, [c['comune'] for c in citta])
check('in struttura + in strada = totale, ogni riga', all(c['in_struttura'] + c['in_strada'] == c['totale'] for c in citta + [tot]))
check('somma dei 14 = totale', all(sum(c[k] for c in citta) == tot[k] for k in ('in_struttura', 'in_strada', 'totale', 'posti_letto')),
      (tot['totale'], sum(c['totale'] for c in citta)))
check('quota in strada ricalcolata = stampata', all(abs(round(c['in_strada'] / c['totale'] * 100, 1) - c['in_strada_pct']) < 0.051 for c in citta + [tot]))
citta.sort(key=lambda c: -c['totale'])
for k, c in enumerate(citta, 1):
    c['posto'] = k
mi = next(c for c in citta if c['comune'] == 'Milano')
check('Milano: 1.641 (1.040 + 601), 2ª dopo Roma 2.621', (mi['totale'], mi['in_struttura'], mi['in_strada'], mi['posto']) == (1641, 1040, 601, 2)
      and citta[0]['comune'] == 'Roma' and citta[0]['totale'] == 2621)
out = {'notte': '2026-01-26', 'comunicato': '2026-03-25',
       'fonte': 'ISTAT, Le persone senza dimora: il conteggio nei 14 Comuni centro di area metropolitana, primi risultati gennaio 2026, Prospetto 1 (CC BY 4.0)',
       'url': 'https://www.istat.it/comunicato-stampa/le-persone-senza-dimora-il-conteggio-nei-14-comuni-centro-di-area-metropolitana-primi-risultati/',
       'chi': 'persone di almeno 18 anni in strada o ospiti delle strutture di accoglienza notturna, nella notte del 26 gennaio 2026',
       'totale_14': tot, 'citta': citta}
with open(os.path.join(OUT, 'conteggio_notte_2026.json'), 'w', encoding='utf-8', newline='') as f:
    json.dump(out, f, ensure_ascii=False, separators=(',', ':'))
with open(os.path.join(OUT, 'conteggio_notte_2026.csv'), 'w', encoding='utf-8', newline='') as f:
    w = csv.DictWriter(f, ['posto', 'comune', 'in_struttura', 'in_strada', 'totale', 'in_strada_pct', 'posti_letto', 'posti_su_persone_pct'], delimiter=';')
    w.writeheader(); w.writerows(citta)
print('Milano', mi, '| prime 3', [(c['comune'], c['totale']) for c in citta[:3]], '| totale', tot['totale'])
