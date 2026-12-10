"""GFCI: con PyMuPDF trova ogni parola 'Milan' nei PDF e stampa le parole sulla stessa riga (stessa altezza),
con il titolo della pagina, per leggere rango e punteggio senza gli slittamenti di pdftotext."""
import os, glob, sys, fitz
R = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'raw', 'gfci')
fs = sys.argv[1:] or sorted(glob.glob(os.path.join(R, 'gfci_*.pdf')))
for f in fs:
    f = f if os.path.isabs(f) else os.path.join(R, f)
    d = fitz.open(f); print('=====', os.path.basename(f), d.page_count, 'pagine')
    for p in d:
        W = p.get_text('words')
        tx = p.get_text()
        if 'rank' not in tx.lower(): continue
        for w in W:
            if w[4].strip('*,') == 'Milan':
                yc = (w[1] + w[3]) / 2
                row = sorted([v for v in W if abs((v[1] + v[3]) / 2 - yc) < 2.5 and v[0] >= w[0] - 5], key=lambda v: v[0])
                s = ' '.join(v[4] for v in row)
                if any(c.isdigit() for c in s):
                    titolo = next((l for l in tx.split('\n') if 'Table' in l or 'Ranks' in l or 'GFCI' in l), '')[:70]
                    print('  p%d [%s] %s' % (p.number + 1, titolo, s[:110]))
