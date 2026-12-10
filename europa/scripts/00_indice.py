"""Scrive in testo il foglio Index (dizionario delle variabili) dell'Excel JRC GHS-UCDB 2024 Europa."""
import openpyxl, sys
wb = openpyxl.load_workbook(sys.argv[1], read_only=True)
out = open(sys.argv[2], 'w', encoding='utf-8')
for name in ('Description', 'Index'):
    ws = wb[name]
    out.write('#### ' + name + '\n')
    for row in ws.iter_rows(values_only=True):
        v = [str(x).replace('\n', ' ') for x in row if x is not None]
        if v: out.write(' | '.join(v) + '\n')
