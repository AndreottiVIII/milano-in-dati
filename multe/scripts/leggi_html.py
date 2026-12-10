"""Mostra il testo e i link di una pagina HTML salvata. Uso: python -I leggi_html.py file.html [parola ...]"""
import re, html, sys
src = open(sys.argv[1], encoding="utf-8", errors="replace").read()
t = re.sub(r"<script.*?</script>|<style.*?</style>", "", src, flags=re.S)
t = re.sub(r"<[^>]+>", " ", t); t = html.unescape(re.sub(r"\s+", " ", t))
print(t[:3000])
print("--- link")
keys = [k.lower() for k in sys.argv[2:]]
for m in re.finditer(r'<a[^>]*href="([^"]+)"[^>]*>(.*?)</a>', src, re.S):
    txt = re.sub(r"<[^>]+>", "", m.group(2)).strip()
    if not keys or any(k in (m.group(1) + txt).lower() for k in keys):
        print(m.group(1), "|", html.unescape(re.sub(r"\s+", " ", txt))[:100])
