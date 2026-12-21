"""Legge dall'anteprima (porta 8823) i titoli e le tessere costruiti dal JavaScript e scrive titoli_neve-e-nebbia.json (testo per chi non ha JavaScript),
poi misura l'altezza dei riquadri a 375 e 1000 px e scrive riserva_neve-e-nebbia.txt (spazio riservato, niente salti di pagina).
Uso: python -I -X utf8 titoli_neve.py   (poi di nuovo fai_neve-e-nebbia.py)"""
import os, json
from playwright.sync_api import sync_playwright
QUI = os.path.dirname(os.path.abspath(__file__))
URL = 'http://localhost:8823/anteprima/fc-neve-e-nebbia/'
RIS = ['hl', 'ult-box', 'ch-mesi', 'tri-85', 'p-85', 'lg-85', 'ch-85', 'tab-ev', 'ch-gelo']
with sync_playwright() as p:
    b = p.chromium.launch(channel='msedge')
    pg = b.new_page(viewport={'width': 375, 'height': 900})
    pg.goto(URL, wait_until='networkidle'); pg.wait_for_timeout(1500)
    d = pg.evaluate("""()=>{
      var hl=[].slice.call(document.querySelectorAll('#hl a')).map(function(a){return {h:a.getAttribute('href').slice(1),n:a.querySelector('.n').textContent.trim(),p:a.querySelector('p').textContent.trim()}});
      var tit=[].slice.call(document.querySelectorAll('h3[id^="t-"]')).map(function(e){return {id:e.id,t:e.textContent.trim()}}).filter(function(x){return x.t});
      var c=document.querySelectorAll('.ult-c'),u=null;
      if(c.length==2){var t=function(e){return [].map.call(e.children,function(x){return x.textContent}).join(' ').replace(/\\s+/g,' ').trim()};u='L\\'ultima nevicata a Milano. '+t(c[0])+' '+t(c[1])}
      return {hl:hl,titoli:tit,ultima:u}}""")
    # i titoli con id già presenti come <h3> statici (tabelle) restano; l'elenco segue l'ordine della pagina
    json.dump(d, open(os.path.join(QUI, 'titoli_neve-e-nebbia.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(len(d['hl']), 'tessere,', len(d['titoli']), 'titoli')
    pg.close()
    mis = {}
    for w in (375, 1000):
        pg = b.new_page(viewport={'width': w, 'height': 900})
        pg.goto(URL, wait_until='networkidle'); pg.wait_for_timeout(1500)
        mis[w] = pg.evaluate("(ids)=>ids.map(function(i){var e=document.getElementById(i);return [i,e?Math.ceil(e.getBoundingClientRect().height):0]})", RIS)
        pg.close()
    b.close()
def regole(w):
    return ''.join('#%s:not(:has(*)){min-height:%dpx}' % (i, h) for i, h in mis[w] if h)
txt = '@media (max-width:599px){%s}@media (min-width:600px){%s}' % (regole(375), regole(1000))
open(os.path.join(QUI, 'riserva_neve-e-nebbia.txt'), 'w', encoding='utf-8').write(txt)
print(txt)
