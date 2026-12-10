"""GFCI: per ogni PDF scaricato stampa la riga di Milano nella tabella principale (la prima riga 'Milan' seguita da numeri)
con 2 righe prima e dopo e l'intestazione piu' vicina, per la lettura a occhio. Le letture finali sono in gfci_letture.json."""
import os, re, glob
R = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'raw', 'gfci')
for f in sorted(glob.glob(os.path.join(R, 'gfci_*.pdf.txt'))):
    L = open(f, encoding='utf-8', errors='ignore').read().split('\n')
    hits = [i for i, l in enumerate(L) if re.match(r'^\s*Milan\s+=?\d', l)]
    print('=====', os.path.basename(f), 'righe Milan:', len(hits))
    if not hits: continue
    i = hits[0]
    hd = [j for j in range(max(0, i-120), i) if re.search(r'(?i)rank', L[j])]
    tt = [j for j in range(max(0, i-200), i) if re.search(r'(?i)table|ranks and ratings|GFCI \d+ *rank', L[j])]
    if tt: print('  TIT', L[tt[-1]].strip()[:120])
    if hd: print('  HDR', L[hd[-1]].rstrip()[:150])
    for j in range(i-2, i+3): print('  ', L[j].rstrip()[:150])
