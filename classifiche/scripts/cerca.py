"""Stampa il testo intorno a una parola (default 'Milan') nei file scaricati in raw/ (HTML o testo dei PDF).
Uso: python -I -X utf8 cerca.py <file> [parola] [caratteri_prima] [caratteri_dopo]"""
import os, re, sys
from bs4 import BeautifulSoup
R = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'raw')
f = sys.argv[1]; w = sys.argv[2] if len(sys.argv) > 2 else 'Milan'
b = int(sys.argv[3]) if len(sys.argv) > 3 else 200; d = int(sys.argv[4]) if len(sys.argv) > 4 else 100
p = os.path.join(R, f)
if os.path.exists(p + '.txt'): t = open(p + '.txt', encoding='utf-8', errors='ignore').read()
else:
    raw = open(p, encoding='utf-8', errors='ignore').read()
    t = BeautifulSoup(raw, 'html.parser').get_text(' | ', strip=True) if '<html' in raw[:3000].lower() or '<!doctype' in raw[:200].lower() else raw
print(f, len(t), 'caratteri')
for m in re.finditer(w, t):
    print('---', t[max(0, m.start()-b):m.end()+d].replace('\n', ' / '))
