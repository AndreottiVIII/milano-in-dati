"""Aula 02 - lettura ottica (OCR) delle delibere il cui testo non e' estraibile.

7 delibere del 2023 hanno le pagine del verbale disegnate come immagini o tracciati:
pdftotext restituisce solo il piede di pagina. Qui si disegnano le pagine a 300 dpi
(PyMuPDF) e si leggono con Tesseract (lingua 'eng', l'unica installata: i nomi dei
consiglieri sono in caratteri latini semplici). Si fermano alla prima pagina con
"PROPOSTA DI DELIBERAZIONE" (fine del verbale) o a 15 pagine.
Uscita: consiglio/pulito/testi/<nome>.ocr.txt; riprende saltando i file gia' fatti.
Gli errori di lettura si vedono nei controlli del programma aula_03 (conteggi dei nomi).
Uso: python -I -X utf8 aula_02_immagini.py <cartella consiglio>
"""
import sys, pathlib, subprocess, tempfile, os
import pymupdf

TESS = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
base = pathlib.Path(sys.argv[1])
testi = base / 'pulito' / 'testi'
for t in sorted(testi.glob('DELC_*.txt')):
    if t.name.endswith('.ocr.txt') or 'Risultano presenti' in t.read_text(encoding='utf-8'):
        continue
    out = testi / (t.stem + '.ocr.txt')
    if out.exists():
        continue
    pdf = base / 'raw' / 'delibere' / (t.stem + '.pdf')
    doc = pymupdf.open(pdf)
    pezzi = []
    with tempfile.TemporaryDirectory() as td:
        for i in range(min(15, doc.page_count)):
            png = os.path.join(td, f'p{i}.png')
            doc[i].get_pixmap(dpi=300).save(png)
            r = subprocess.run([TESS, png, 'stdout', '-l', 'eng', '--psm', '4'], capture_output=True)
            txt = r.stdout.decode('utf-8', 'replace')
            pezzi.append(txt)
            if i > 0 and any(l.strip().startswith('PROPOSTA DI DELIBERAZIONE') for l in txt.splitlines()):
                break
    out.write_text('\n'.join(pezzi), encoding='utf-8', newline='')
    print(t.stem, len(pezzi), 'pagine', flush=True)
print('FINE')
