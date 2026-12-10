"""Ritaglia l'area intorno a una parola in una pagina di PDF e la salva come PNG, per controllare a occhio rango e riga.
Uso: python -I -X utf8 ritaglia.py <pdf> <pagina_1based> <parola> <png_uscita> [occorrenza]"""
import sys, pymupdf as fitz
f, pn, w, out = sys.argv[1], int(sys.argv[2]), sys.argv[3], sys.argv[4]; k = int(sys.argv[5]) if len(sys.argv) > 5 else 0
p = fitz.open(f)[pn - 1]
r = p.search_for(w)[k]
clip = fitz.Rect(max(0, r.x0 - 120), r.y0 - 45, min(p.rect.width, r.x1 + 160), r.y1 + 45)
p.get_pixmap(clip=clip, dpi=200).save(out); print(out)
