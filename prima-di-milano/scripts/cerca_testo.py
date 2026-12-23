"""Cerca parole nel testo automatico di un PDF ISTAT (solo per trovare le pagine; i numeri si leggono sull'immagine).
Uso: python -I -X utf8 cerca_testo.py <pdf> <parola1> [parola2 ...]"""
import sys, re, pymupdf
pdf = sys.argv[1]; parole = [p.lower() for p in sys.argv[2:]]
d = pymupdf.open(pdf)
for i, pg in enumerate(d):
    t = pg.get_text()
    tl = t.lower()
    for p in parole:
        for m in re.finditer(re.escape(p), tl):
            a = max(0, m.start() - 220); b = min(len(t), m.end() + 220)
            print('PDF', i + 1, '|', p, '|', t[a:b].replace('\n', ' '))
            print('---')
