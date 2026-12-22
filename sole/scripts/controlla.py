"""Controllo delle anteprime (sole e capitoli «Feste grigie» e «gradi giorno»): errori, sbordi, grafici vuoti, testi sotto 12 px, foto.
Uso: python -m http.server 8849 --bind 127.0.0.1 --directory docs
     python -I -X utf8 sole/scripts/controlla.py <pagina> <nome_foto> [porta]"""
import sys, os, json
from playwright.sync_api import sync_playwright
nome, idea = sys.argv[1], sys.argv[2]
porta = sys.argv[3] if len(sys.argv) > 3 else '8849'
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
out = os.path.join(R, '_idee', 'fonti_2026-12-22b', 'costruiti', idea)
JS = r'''()=>{
 const r={sbordo:document.documentElement.scrollWidth-document.documentElement.clientWidth,fuori:[],vuoti:[],piccoli:[],sovr:[]};
 document.querySelectorAll('.ch svg').forEach(s=>{ const b=s.getBoundingClientRect(), k=b.width/s.viewBox.baseVal.width, T=[...s.querySelectorAll('text')];
   if(!s.querySelector('path,rect,circle,line')||b.height<20) r.vuoti.push(s.id);
   T.forEach(t=>{const fs=parseFloat(getComputedStyle(t).fontSize)*k; if(fs<11.95) r.piccoli.push(s.id+':'+t.textContent+' '+fs.toFixed(1));
     const q=t.getBoundingClientRect(); if(q.left<b.left-1||q.right>b.right+1) r.fuori.push(s.id+':'+t.textContent);});
   const Q=T.map(t=>[t.textContent,t.getBoundingClientRect()]);
   for(let i=0;i<Q.length;i++)for(let j=i+1;j<Q.length;j++){const a=Q[i][1],c=Q[j][1];
     if(Math.min(a.right,c.right)-Math.max(a.left,c.left)>1&&Math.min(a.bottom,c.bottom)-Math.max(a.top,c.top)>3) r.sovr.push(s.id+': '+Q[i][0]+' | '+Q[j][0]);}
 });
 document.querySelectorAll('body *').forEach(e=>{ if(e.closest('svg'))return; if([...e.childNodes].some(n=>n.nodeType===3&&n.textContent.trim())){
   const fs=parseFloat(getComputedStyle(e).fontSize); if(fs<11.95&&e.offsetParent) r.piccoli.push(e.tagName+' '+e.textContent.slice(0,30)+' '+fs)}});
 return r}'''
with sync_playwright() as p:
    b = p.chromium.launch()
    for w in (375, 1280):
        pg = b.new_page(viewport={'width': w, 'height': 800}, device_scale_factor=1)
        err = []
        pg.on('pageerror', lambda e: err.append(str(e)))
        pg.on('console', lambda m: err.append(m.text) if m.type == 'error' else None)
        pg.on('response', lambda r: err.append('%d %s' % (r.status, r.url)) if r.status >= 400 else None)
        pg.route(lambda u: not u.startswith('http://127.0.0.1'), lambda route: route.abort())
        pg.goto('http://127.0.0.1:%s/anteprima/%s/' % (porta, nome))
        pg.wait_for_timeout(1500)
        print(w, 'errori', err)
        print(w, json.dumps(pg.evaluate(JS), ensure_ascii=False))
        pg.screenshot(path=out + '_%d.png' % w, full_page=True)
        pg.close()
    b.close()
