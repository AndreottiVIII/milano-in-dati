"""GFCI: legge rango di Milano e numero di centri in classifica da ogni PDF (raw/gfci/), con PyMuPDF.
Rango: primo numero intero dopo la parola 'Milan' nella prima tabella principale che la contiene.
Numero di centri: il numero intero piu' alto nella stessa colonna, su tutte le pagine di quella tabella.
Edizione n: marzo se dispari, settembre se pari, anno 2007 + (n-1)//2. Scrive raw/gfci/letture.json."""
import os, re, glob, json, pymupdf as fitz
R = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'raw', 'gfci')
out = {}
for f in sorted(glob.glob(os.path.join(R, 'gfci_*.pdf'))):
    n = int(re.search(r'gfci_(\d+)', f).group(1)); d = fitz.open(f)
    found = None
    for p in d:
        tx = p.get_text()
        if not re.search(r'(?i)rank', tx): continue
        W = p.get_text('words')
        for w in W:
            if w[4].strip('*,') != 'Milan': continue
            yc = (w[1] + w[3]) / 2
            row = sorted([v for v in W if abs((v[1] + v[3]) / 2 - yc) < 2.5 and v[0] > w[2]], key=lambda v: v[0])
            nums = [v for v in row if re.fullmatch(r'=?\d{1,3}', v[4])]
            if nums and row[0] is nums[0] and len(nums) >= 2 and int(nums[0][4].strip('=')) < 200:
                found = (p.number, nums[0], ' '.join(v[4] for v in row)); break
        if found: break
    if not found: print(n, 'non trovato'); continue
    pn, tok, riga = found; x0 = tok[0]
    title = d[pn].get_text().split('\n')
    key = next((l for l in title if re.search(r'(?i)ranks and ratings|table', l)), '')
    tot = 0
    for p in d:
        if p.number < pn - 2 or p.number > pn + 2: continue
        if p.number != pn and not re.search(r'(?i)ranks and ratings', p.get_text()): continue
        W2 = p.get_text('words'); rows = {}
        for v in W2: rows.setdefault(round((v[1] + v[3]) / 5), []).append(v)
        for r in rows.values():
            r.sort(key=lambda v: v[0])
            for i, v in enumerate(r):
                if re.fullmatch(r'=?\d{1,3}', v[4]):
                    if i > 0 and re.search(r'[A-Za-z]', r[i-1][4]) and sum(1 for u in r[i:] if re.fullmatch(r'=?\d{1,3}', u[4])) >= 3:
                        tot = max(tot, int(v[4].strip('=')))
                    break
    out[n] = {'edizione': n, 'anno': 2007 + (n - 1) // 2, 'mese': 3 if n % 2 else 9, 'rango': int(tok[4].strip('=')),
              'ex_aequo': tok[4].startswith('='), 'centri': tot, 'pagina_pdf': pn + 1, 'riga': riga[:80], 'tabella': key[:60]}
    print(n, out[n]['anno'], out[n]['mese'], out[n]['rango'], tot, 'p', pn + 1, '|', riga[:50], '|', key[:40])
json.dump(out, open(os.path.join(R, 'letture.json'), 'w'), indent=1, ensure_ascii=False)
