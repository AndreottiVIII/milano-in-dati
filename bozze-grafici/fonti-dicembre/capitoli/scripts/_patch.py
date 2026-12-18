"""Attrezzi comuni per le bozze dei capitoli ISTAT di dicembre: si parte da docs/<pagina>/index.html (SOLA LETTURA), si sostituiscono pezzi precisi
(ogni testo da sostituire deve esserci il numero di volte atteso) e si scrive bozze-grafici/fonti-dicembre/capitoli/<pagina>/index.html,
poi l'anteprima docs/anteprima/fc-<pagina>/index.html (noindex). Schema copiato da bozze-grafici/regole/scripts/_patch.py."""
import os, subprocess, sys
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))))
QUI = os.path.dirname(os.path.abspath(__file__))
def leggi(pagina):
    return open(os.path.join(R, 'docs', pagina, 'index.html'), encoding='utf-8').read()
def sost(h, vecchio, nuovo, n=1):
    assert h.count(vecchio) == n, 'trovato %d volte (atteso %d): %r' % (h.count(vecchio), n, vecchio[:90])
    return h.replace(vecchio, nuovo)
def dopo(h, segno, nuovo):
    assert h.count(segno) == 1, 'segno trovato %d volte: %r' % (h.count(segno), segno[:80])
    return h.replace(segno, segno + nuovo)
def prima_di(h, segno, nuovo):
    assert h.count(segno) == 1, 'segno trovato %d volte: %r' % (h.count(segno), segno[:80])
    return h.replace(segno, nuovo + segno)
def scrivi(pagina, h):
    d = os.path.join(R, 'bozze-grafici', 'fonti-dicembre', 'capitoli', pagina)
    os.makedirs(d, exist_ok=True)
    open(os.path.join(d, 'index.html'), 'w', encoding='utf-8', newline='\n').write(h)
    subprocess.check_call([sys.executable, '-I', '-X', 'utf8', os.path.join(QUI, 'anteprima_fc.py'), pagina])
def kit():
    return open(os.path.join(QUI, '_kit.js'), encoding='utf-8').read()
