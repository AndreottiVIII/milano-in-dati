"""Quali anteprime di docs/anteprima/ si possono togliere? Solo lettura: non cancella niente (cancellare spetta a Davide).

Per ogni cartella docs/anteprima/<nome>/ con un index.html:
  - TOGLIERE, identica: la pagina pubblicata docs/<nome>/index.html e' uguale all'anteprima, tolto quello che
    aggiunge bozze-grafici/anteprima.py (<base>, "non indicizzare", la striscia gialla, lo script delle ancore)
    e i blocchi scritti dagli strumenti (seo, condividi, statico, riserva), e a parte gli spazi;
  - TOGLIERE, la pubblicata e' piu' nuova: l'ultimo salvataggio git della pagina e' dopo quello dell'anteprima;
  - TENERE, in lavorazione: l'anteprima ha modifiche non ancora salvate in git (qualcuno ci sta lavorando);
  - TENERE, anteprima piu' nuova e diversa: c'e' lavoro non ancora pubblicato, da guardare;
  - TENERE, mai pubblicata: docs/<nome>/ non esiste;
  - le prove di questo lavoro (home-v1, home-v2, home-v3, prova-menu) e le cartelle senza index.html stanno a parte.
Fonte: i file di docs/ e la storia git (git log, git status). Stampa l'elenco e il comando per togliere quelle da togliere.

Uso: python -I -X utf8 strumenti/anteprime_superate.py
"""
import datetime, pathlib, re, subprocess, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from sito import DOCS, R

PROVE = {'home-v1', 'home-v2', 'home-v3', 'prova-menu'}


def git(*a):
    return subprocess.run(['git', '-C', str(R)] + list(a), capture_output=True, text=True, encoding='utf-8', errors='replace').stdout


def pulito(s):
    for n in ('seo', 'condividi', 'statico', 'riserva'):
        s = re.sub(r'<!--%s-->.*?<!--/%s-->' % (n, n), '', s, flags=re.S)
    s = re.sub(r'<base [^>]*>|<meta name="robots"[^>]*>', '', s)
    s = re.sub(r'<div style="background:#FFD500.*?</div>', '', s, flags=re.S)
    s = re.sub(r"<script>\s*document\.addEventListener\('click',function\(e\)\{var a=e\.target\.closest.*?</script>", '', s, flags=re.S)
    s = s.replace("var DATA='../anteprima/", "var DATA='")  # anteprime di pagine nuove: i dati stavano accanto
    return re.sub(r'\s+', ' ', s).strip()


def ultimo(path):
    t = git('log', '-1', '--format=%ct', '--', str(path.relative_to(R)).replace('\\', '/')).strip()
    return int(t) if t else 0


def peso(d):
    return sum(f.stat().st_size for f in d.rglob('*') if f.is_file())


def main():
    sporche = set()
    for riga in git('status', '--porcelain', '--', 'docs/anteprima').splitlines():
        m = re.match(r'..\s+"?docs/anteprima/([^/]+)/', riga)
        if m:
            sporche.add(m.group(1))
    gruppi = {k: [] for k in ('identica', 'piu_nuova_pubblicata', 'lavorazione', 'diversa', 'mai', 'prove')}
    for d in sorted((DOCS / 'anteprima').iterdir()):
        if not d.is_dir():
            continue
        fa, fp = d / 'index.html', DOCS / d.name / 'index.html'
        kb = peso(d) / 1024
        if d.name in PROVE or not fa.exists():
            gruppi['prove'].append((d.name, kb, ''))
            continue
        if not fp.exists():
            gruppi['mai'].append((d.name, kb, datetime.date.fromtimestamp(fa.stat().st_mtime).strftime('%d/%m')))
            continue
        if d.name in sporche:
            gruppi['lavorazione'].append((d.name, kb, ''))
            continue
        A, P = pulito(fa.read_text(encoding='utf-8', errors='replace')), pulito(fp.read_text(encoding='utf-8', errors='replace'))
        if A == P:
            gruppi['identica'].append((d.name, kb, ''))
            continue
        ta, tp = ultimo(fa), ultimo(fp)
        nota = 'anteprima %s, pubblicata %s, differenza %+d caratteri' % (
            datetime.date.fromtimestamp(ta).strftime('%d/%m') if ta else '?', datetime.date.fromtimestamp(tp).strftime('%d/%m') if tp else '?', len(A) - len(P))
        gruppi['piu_nuova_pubblicata' if tp > ta else 'diversa'].append((d.name, kb, nota))

    titoli = [('identica', 'DA TOGLIERE: uguali alla pagina pubblicata'),
              ('piu_nuova_pubblicata', 'DA TOGLIERE: la pagina pubblicata è più nuova dell\'anteprima'),
              ('diversa', 'DA TENERE (da guardare): l\'anteprima è più nuova e diversa'),
              ('lavorazione', 'DA TENERE: modifiche non ancora salvate, ci sta lavorando qualcuno'),
              ('mai', 'DA TENERE: pagina mai pubblicata'),
              ('prove', 'Prove di menu e home (da togliere dopo la scelta) o cartelle senza pagina')]
    for k, t in titoli:
        g = gruppi[k]
        print('\n%s: %d (%.1f MB)' % (t, len(g), sum(x[1] for x in g) / 1024))
        for nome, kb, nota in g:
            print('  %-20s %7.0f KB  %s' % (nome, kb, nota))
    via = [x[0] for x in gruppi['identica'] + gruppi['piu_nuova_pubblicata']]
    if via:
        print('\nPer toglierle (solo se Davide lo dice), dalla cartella del progetto:')
        print('  git rm -r -q ' + ' '.join('docs/anteprima/%s' % n for n in via))
    return 0


if __name__ == '__main__':
    sys.exit(main())
