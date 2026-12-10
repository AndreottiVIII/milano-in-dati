"""Estrae il testo del PDF di metodo JRC (GHSL_UCDB_R2024_V1_2.pdf) in un file di testo, per leggere le definizioni."""
import sys, pymupdf
d = pymupdf.open(sys.argv[1])
open(sys.argv[2], 'w', encoding='utf-8').write('\n'.join('=== pag %d\n%s' % (i + 1, p.get_text()) for i, p in enumerate(d)))
