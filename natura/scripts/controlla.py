# Controlla la bozza in anteprima a 375 e 1000 px: errori, scorrimento laterale, testi sotto 12 px, etichette sovrapposte, numeri in alto.
# Uso: python -I -X utf8 controlla.py [--shot]   (server su porta 8812 che serve docs/)
import sys, json, os
from playwright.sync_api import sync_playwright
shot = '--shot' in sys.argv
url = 'http://localhost:8812/anteprima/natura/'
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'bozze-grafici', 'natura-v2', 'screenshot'); os.makedirs(OUT, exist_ok=True)
JS = r"""()=>{
 const r={};
 r.scrollX=document.documentElement.scrollWidth-document.documentElement.clientWidth;
 const small=[];
 document.querySelectorAll('body *').forEach(e=>{
   if(['SCRIPT','STYLE','defs','pattern','title'].includes(e.tagName))return;
   const t=[...e.childNodes].filter(n=>n.nodeType===3&&n.textContent.trim()).map(n=>n.textContent.trim()).join(' ');
   if(!t)return; const cs=getComputedStyle(e); const rc=e.getBoundingClientRect();
   if(rc.width===0||rc.height===0||cs.visibility==='hidden'||cs.display==='none')return;
   let fs=parseFloat(cs.fontSize); if(e instanceof SVGElement){ const s=e.ownerSVGElement; if(s){const vb=s.viewBox.baseVal; if(vb&&vb.width) fs=fs*(s.getBoundingClientRect().width/vb.width);}}
   if(fs<11.95)small.push(fs.toFixed(1)+' '+t.slice(0,40));
 });
 r.small=small.slice(0,12); r.nsmall=small.length;
 const ov=[];
 document.querySelectorAll('svg').forEach((s,si)=>{
   const ts=[...s.querySelectorAll('text')].filter(t=>t.textContent.trim()&&t.getBoundingClientRect().width>0).map(t=>({t:t.textContent.trim(),b:t.getBoundingClientRect()}));
   for(let i=0;i<ts.length;i++)for(let j=i+1;j<ts.length;j++){
     const a=ts[i].b,b=ts[j].b; const w=Math.min(a.right,b.right)-Math.max(a.left,b.left), h=Math.min(a.bottom,b.bottom)-Math.max(a.top,b.top);
     if(w>3&&h>4){ov.push((s.parentElement.id||('svg'+si))+': "'+ts[i].t.slice(0,25)+'" x "'+ts[j].t.slice(0,25)+'"')}
   }
 });
 r.overlap=ov.slice(0,15); r.noverlap=ov.length;
 const hl=[...document.querySelectorAll('#hl a, .hl a')];
 r.hl=hl.map(a=>{const h=a.getAttribute('href'); let id=h.startsWith('#')?h.slice(1):null; return (a.innerText||'').replace(/\s+/g," ").slice(0,200)+'  ->'+h+(id&&!document.getElementById(id)?'  !!NON TROVATO':'')});
 return r;}"""
with sync_playwright() as p:
    b = p.chromium.launch(channel='msedge')
    for w in (375, 1000):
        pg = b.new_page(viewport={'width': w, 'height': 900})
        errs = []
        pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.goto(url, wait_until='networkidle'); pg.wait_for_timeout(1500)
        r = pg.evaluate(JS)
        print(f'=== natura @ {w}px ===')
        print('errori:', errs[:6]); print('scorrimento laterale (px):', r['scrollX']); print('testi < 12px:', r['nsmall'], r['small'][:8]); print('sovrapposizioni:', r['noverlap'], r['overlap'][:10])
        if w == 375:
            print('NUMERI IN ALTO:'); [print('  ', x) for x in r['hl']]
        if shot: pg.screenshot(path=os.path.join(OUT, f'pagina_{w}.png'), full_page=True)
        pg.close()
    b.close()
