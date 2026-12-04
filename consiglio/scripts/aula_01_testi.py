"""Aula 01 - estrae il testo delle delibere di Consiglio (PDF gia' scaricati).

Fonte: consiglio/raw/delibere/*.pdf (delibere.comune.milano.it, scaricate il 4/12/2026).
Metodo: pdftotext -raw -enc UTF-8, prime 150 pagine (i blocchi di voto stanno all'inizio,
prima del testo della proposta e degli allegati). Un .txt per PDF in consiglio/pulito/testi/.
Riprende da dove si e' fermato: salta i .txt gia' scritti. Log in pulito/testi/_log.txt.
I testi restano sul PC (contengono anche nomi di privati negli allegati): mai pubblicati.
Uso: python -I -X utf8 aula_01_testi.py <cartella consiglio>
"""
import subprocess, sys, pathlib, time

base = pathlib.Path(sys.argv[1])
src = base / 'raw' / 'delibere'
out = base / 'pulito' / 'testi'
out.mkdir(parents=True, exist_ok=True)
log = open(out / '_log.txt', 'a', encoding='utf-8', newline='')
pdfs = sorted(src.glob('*.pdf'))
fatti = 0
for i, p in enumerate(pdfs, 1):
    t = out / (p.stem + '.txt')
    if t.exists() and t.stat().st_size > 0:
        continue
    t0 = time.time()
    r = subprocess.run(['pdftotext', '-raw', '-enc', 'UTF-8', '-l', '150', str(p), str(t) + '.tmp'],
                       capture_output=True, text=True)
    if r.returncode == 0:
        pathlib.Path(str(t) + '.tmp').replace(t)
        esito = 'ok'
    else:
        esito = 'ERRORE ' + r.stderr.strip()[:200]
    fatti += 1
    log.write(f'{p.name}\t{esito}\t{time.time()-t0:.1f}s\n'); log.flush()
    print(f'[{i}/{len(pdfs)}] {p.name} {esito}', flush=True)
print('FINE, nuovi:', fatti)
