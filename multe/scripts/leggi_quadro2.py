"""Legge le pagine 'Quadro 2 - Entrate' del certificato al conto consuntivo (Ministero dell'Interno)
e stampa le righe su polizia municipale / codice della strada / sanzioni. Uso: python -I leggi_quadro2.py file.html ..."""
import re, html, sys
for fn in sys.argv[1:]:
    s = open(fn, encoding="utf-8", errors="replace").read()
    t = re.sub(r"<script.*?</script>|<style.*?</style>", "", s, flags=re.S)
    t = re.sub(r"</t[dh]>", " | ", t); t = re.sub(r"</tr>", "\n", t)
    t = re.sub(r"<[^>]+>", "", t); t = html.unescape(t); t = re.sub(r"[ \t]+", " ", t)
    print("==", fn)
    m = re.search(r"dati assenti|non presente|nessun dato", t, re.I)
    if m: print("  (nota:", m.group(0), ")")
    for l in t.split("\n"):
        if re.search(r"strada|sanzion|ammend|contrav|polizia|TOTALE ENTRATE EXTRA|TITOLO III", l, re.I) and "|" in l:
            print("  ", l.strip()[:220])
