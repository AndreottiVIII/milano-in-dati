"""Controlli della pagina «Milano 1881, via per via» a 375 e 1280 px: menu dei capitoli, numeri in alto, ricerca di nove vie, mappa, strisce; i numeri sono ricontati dalle voci.
Uso: server su docs/ alla porta 8796, poi python -X utf8 milano-1881/scripts/controlla.py [indirizzo del sito]"""
import csv,os,re,collections,sys,json
from playwright.sync_api import sync_playwright
Q=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,Q);SITO=(sys.argv[1] if len(sys.argv)>1 else 'http://localhost:8796/')+'milano-1881/'
from donne import donna
R=list(csv.DictReader(open(Q+'/../pulito/savallo1881.csv',encoding='utf-8-sig'),delimiter=';'))
VI=json.load(open(Q+'/../../docs/milano-1881/data/vie.json',encoding='utf-8'))['vie'];INV={r['nome_per_esteso']:r['via_nella_guida'] for r in csv.DictReader(open(Q+'/../../docs/milano-1881/data/vie.csv',encoding='utf-8-sig'),delimiter=';')}
C=collections.Counter;M=C(r['mestiere'] for r in R);VV=C(r['via'] for r in R);VM=C((r['via'],r['mestiere']) for r in R);DO=C(r['mestiere'] for r in R if donna(r['nome']))
f=lambda n:f'{n:,}'.replace(',','.');guai=[];fatti=0
def ok(x,t):
    global fatti;fatti+=1
    if not x: guai.append(t);print('  GUAIO',t)
def fermo(g):
    a=None;n=0
    for _ in range(60):
        g.wait_for_timeout(100);y=g.evaluate('scrollY');n=n+1 if y==a else 0;a=y
        if n>=4: return
def trascina(c,g):
    d=c.new_cdp_session(g);t=lambda k,y:d.send('Input.dispatchTouchEvent',dict(type=k,touchPoints=[dict(x=180,y=y)] if y else []))
    t('touchStart',560)
    for y in range(550,250,-15): t('touchMove',y);g.wait_for_timeout(16)
    t('touchEnd',None);g.wait_for_timeout(500)
VIE=[('Corso San Gottardo','san gottardo'),('Corso Loreto','corso loreto'),('Via Giuseppe Mazzini','giuseppe mazzini'),('Via Monte Napoleone','montenapoleone'),('Galleria Vittorio Emanuele','galleria vittorio'),('Via San Primo','s. primo'),('Via San Damiano','via san damiano')]
# la via sparita con piu' voci e una via con una voce sola
VIE+=[(x,x) for x in(max((v for v in VI if v[4]=='x'),key=lambda v:v[1])[0],next(v[0] for v in VI if v[1]==1 and v[0].startswith('Via')))]
with sync_playwright() as p:
    b=p.chromium.launch()
    for nome,url in(('sito',SITO),):
        for w,h in((375,812),(1280,900)):
            k=f'{nome} {w}';c=b.new_context(viewport={'width':w,'height':h},has_touch=w<600,is_mobile=w<600);g=c.new_page();err=[];rete=[]
            g.on('pageerror',lambda e:err.append(str(e)));g.on('console',lambda m:err.append(m.text) if m.type=='error' else None)
            g.on('request',lambda r:rete.append(r.url) if r.url.startswith('http') and 'localhost' not in r.url else None)
            g.goto(url);g.wait_for_selector('.cs');g.wait_for_timeout(700)
            H=g.evaluate('document.documentElement.scrollHeight')
            for y in range(0,H,500): g.evaluate(f'scrollTo(0,{y})');g.wait_for_timeout(60)
            g.wait_for_timeout(700);sb=lambda:g.evaluate('document.documentElement.scrollWidth-document.documentElement.clientWidth')
            ok(sb()<=0,f'{k}: sbordo {sb()}')
            for s in('g-mappa','g-diffusi','g-donne'): ok(g.evaluate(f"document.querySelectorAll('#{s} path,#{s} rect').length")>10 or g.evaluate(f"document.querySelectorAll('#{s} circle').length")>10,f'{k}: {s} vuoto')
            ok(g.locator('#g-strisce .st').count()==8,f'{k}: strisce')
            ok(g.evaluate("[...document.querySelectorAll('main svg text')].every(t=>parseFloat(getComputedStyle(t).fontSize)*t.ownerSVGElement.getBoundingClientRect().width/t.ownerSVGElement.viewBox.baseVal.width>=11.9)"),f'{k}: testo sotto 12')
            fuori=g.evaluate("[...document.querySelectorAll('main svg text')].filter(t=>{const a=t.getBoundingClientRect(),b=t.ownerSVGElement.getBoundingClientRect();return a.left<b.left-1||a.right>b.right+1}).map(t=>t.textContent)");ok(not fuori,f'{k}: testi fuori {fuori}')
            # --- menu dei capitoli
            H2=g.evaluate("[...document.querySelectorAll('main h2')].map(x=>[x.id,x.textContent])")
            L=g.evaluate("[...document.querySelectorAll('a')].filter(a=>a.closest('nav,header,[class*=cap]')&&/#/.test(a.getAttribute('href')||'')&&!a.closest('main')).map(a=>[a.getAttribute('href').split('#')[1],a.textContent.trim()])")
            ok([x for x in L if x[0] in [q[0] for q in H2]]==H2,f'{k}: capitoli {L}')
            for i,t in H2:
                a=g.locator(f'a[href$="#{i}"]').first;a.evaluate('e=>e.click()');fermo(g)
                y=g.evaluate(f"document.getElementById('{i}').getBoundingClientRect().top");barra=g.evaluate("Math.max(0,...[...document.querySelectorAll('body *')].filter(e=>/fixed|sticky/.test(getComputedStyle(e).position)&&e.getBoundingClientRect().top<=60&&e.getBoundingClientRect().height>20&&e.getBoundingClientRect().height<250&&e.getBoundingClientRect().width>200).map(e=>e.getBoundingClientRect().bottom))")
                ok(barra-2<=y<barra+140,f'{k}: capitolo {i} a {y:.0f}, barra fino a {barra:.0f}')
                att=g.evaluate("[...document.querySelectorAll('.mid-cap a.on')].map(e=>e.getAttribute('href').split('#')[1])");ok(att==[i],f'{k}: menu segna {att} invece di {i}')
            # --- numeri in alto
            for j,i in enumerate(('t-via','t-mappa','t-diffusi','t-donne')):
                g.evaluate('scrollTo(0,0)');g.wait_for_timeout(300);g.locator('#hl a').nth(j).click();fermo(g);y=g.evaluate(f"document.getElementById('{i}').getBoundingClientRect().top");ok(40<y<330,f'{k}: numero {j} porta a {y:.0f}')
            hl=g.locator('#hl').inner_text();T=len(R)
            for x in(f(T),f'{len(VV)} vie',str(VM['Corso S. Gottardo','Formaggi e burro']),f"su {M['Formaggi e burro']}",f(M['Ingegnere e architetto']),f'{sum(DO.values())/T*100:.0f}%'): ok(x in hl,f'{k}: in alto manca {x}')
            # --- ricerca
            for v,q in VIE:
                I=g.locator('#q-via');I.scroll_into_view_if_needed();I.click();I.fill(q);g.wait_for_timeout(200)
                I.press('Enter');g.wait_for_timeout(150);g.evaluate("document.activeElement.blur()");g.wait_for_timeout(450)
                h4=g.locator('#scheda h4').inner_text();ok(h4==v,f'{k}: cerco «{q}», trovo {h4}')
                if h4!=v: continue
                n=VV[INV[v]];ok(g.locator('#scheda .righe b').first.inner_text()==str(n),f'{k}: {v} voci')
                if g.locator('#fine button').count(): g.locator('#fine button').click();g.wait_for_timeout(200)
                n2=g.evaluate("document.querySelectorAll('#g-via .cs button span').length+document.querySelectorAll('#senzan li').length");ok(n2==n,f'{k}: {v} insegne {n2} su {n}')
                ok(g.evaluate("[...document.querySelectorAll('.pari .cs>b')].every(b=>parseInt(b.textContent.replace(/^\\D+/,''))%2===0)&&[...document.querySelectorAll('.dispari .cs>b')].every(b=>parseInt(b.textContent.replace(/^\\D+/,''))%2===1)"),f'{k}: {v} lati')
                ok(sb()<=0,f'{k}: {v} sbordo');og=g.locator('#scheda p').first.inner_text()
                if w==1280: print('   ',v,n,'|',og)
            g.locator('#q-via').fill('xyzw');g.locator('#q-via').press('Enter');g.evaluate("document.activeElement.blur()");g.wait_for_timeout(300);ok(g.locator('#no-via').is_visible(),f'{k}: via inesistente senza avviso')
            # --- mappa
            for m in('Orefice e gioielliere','Giornale','Venditore di sanguisughe','Seta e cascami'):
                I=g.locator('#q-mest');I.click();I.fill(m);I.press('Enter');g.evaluate("document.activeElement.blur()");g.wait_for_timeout(500)
                W=[(x[0],q) for x,q in VM.items() if x[1]==m];ks=sum(int(x) for x in re.findall(r'\((\d+) vi[ae]\)',g.locator('#k-mappa').inner_text()));ok(ks==len(W),f'{k}: mappa {m} {ks} vie su {len(W)}')
                ok(g.locator('#t-mappa').inner_text().startswith(m),f'{k}: titolo mappa {m}')
                tt=g.evaluate("[...document.querySelectorAll('#tab-mappa tbody tr')].map(r=>[...r.cells].map(c=>c.textContent))") or g.evaluate("[...document.querySelectorAll('#tab-mappa tr')].slice(1).map(r=>[...r.cells].map(c=>c.textContent))");ok({(INV[a],int(q)) for a,q in tt}==set(W),f'{k}: tabella {m}')
            g.locator('#zoom').click();g.wait_for_timeout(300);ok(g.locator('#zoom').inner_text()=='Tutta la città',f'{k}: zoom')
            g.locator('#zoom').click();I=g.locator('#q-mest');I.click();I.fill('Formaggi e burro');I.press('Enter');g.evaluate("document.activeElement.blur()");g.wait_for_timeout(400)
            g.locator('#q-via').fill('Via San Primo');g.evaluate("document.activeElement.blur()");g.wait_for_timeout(400)
            P=g.evaluate("(()=>{const s=document.getElementById('g-mappa');s.scrollIntoView({block:'center',behavior:'instant'});const e=[...s.querySelectorAll('path[stroke=\"#0b3a6f\"]')][0],l=e.getTotalLength(),p=e.getPointAtLength(l*.3).matrixTransform(e.getScreenCTM());return[p.x,p.y]})()");g.wait_for_timeout(300)
            (g.touchscreen.tap if w<600 else g.mouse.click)(*P);g.wait_for_timeout(1200);ok(g.locator('#scheda h4').inner_text()=='Corso San Gottardo',f'{k}: tocco sulla mappa porta a '+g.locator('#scheda h4').inner_text());ok(40<g.evaluate("document.getElementById('t-via').getBoundingClientRect().top")<330,f'{k}: il tocco non porta al capitolo 1')
            if w<600:
                ok(g.evaluate("getComputedStyle(document.getElementById('g-mappa')).touchAction").startswith('pan-y'),f'{k}: la mappa blocca lo scorrimento')
                g.evaluate("document.getElementById('g-mappa').scrollIntoView({block:'center',behavior:'instant'})");g.wait_for_timeout(300);y0=g.evaluate('scrollY');trascina(c,g);ok(g.evaluate('scrollY')-y0>150,f'{k}: trascinando sulla mappa la pagina non scorre')
            # --- strisce, primi venti, donne
            for i in range(8):
                t=g.locator('#g-strisce .st').nth(i);v=INV[t.locator('strong').inner_text()];m=t.locator('.t span').inner_text();m=m[0].upper()+m[1:];ok(t.locator('.t b').inner_text()==f'{VM[v,m]} su {VV[v]}',f'{k}: striscia {v}')
            g.locator('#g-strisce .st').nth(7).click();g.wait_for_timeout(1000);ok(g.locator('#scheda h4').inner_text()=='Via San Primo',f'{k}: striscia non apre la via')
            tx=g.evaluate("[...document.querySelectorAll('#g-diffusi text')].map(t=>t.textContent)")
            for i,(m,q) in enumerate(M.most_common(20)): ok(tx[i*3]==m and tx[i*3+2]==f(q),f'{k}: primi venti {m} {tx[i*3:i*3+3]}')
            som=sum(q for _,q in M.most_common(20));n=g.locator('#n-diffusi').inner_text();ok(f(som) in n and f'{som/T*100:.0f}%' in n,f'{k}: somma venti')
            tx=' | '.join(g.evaluate("[...document.querySelectorAll('#g-donne text')].map(t=>t.textContent)"))
            for m in sorted([m for m in M if M[m]>=25 and DO[m]],key=lambda m:-DO[m]/M[m])[:10]: ok(f'{m} | {DO[m]} su {f(M[m])} | {DO[m]/M[m]*100:.0f}%' in tx,f'{k}: donne {m}')
            for m in('Ingegnere e architetto','Ragioniere','Avvocato','Medico','Notaio','Agente di cambio'): ok(DO[m]==0 and f'{m} | 0 su {f(M[m])} | 0%' in tx,f'{k}: zero {m}')
            n=g.locator('#n-donne').inner_text();ok(f(sum(DO.values())) in n and '6,7%' in n,f'{k}: testo donne')
            n=g.locator('.lont').inner_text();ok([int(x) for x in re.findall(r'^\d+$',n,re.M)]==[M[x] for x in('Venditore di sanguisughe','Seme bachi','Carradore','Battiloro','Velocipedi')],f'{k}: mestieri lontani')
            ok(g.evaluate("document.querySelector('.due img').naturalWidth")>0,f'{k}: ritaglio')
            lim=g.locator('#limiti').text_content()
            for x in(f"{sum(not r['numero'] for r in R)} voci non hanno",f"{f(len({r['mestiere_stampato'] for r in R if r['mestiere_stampato']}))} titoli",f"{len([m for m in M if m])} mestieri"): ok(x in lim,f'{k}: limiti, manca {x}')
            te=g.locator('main').inner_text().lower()+lim.lower()
            for x in('casa tua','chi abitava','trappol','undefined','nan'): ok(not re.search(r'\b'+x,te),f'{k}: parola {x}')
            ok(not err,f'{k}: errori {err[:3]}');print(k,'fatto')
            c.close()
    # senza JavaScript
    c=b.new_context(java_script_enabled=False,viewport={'width':375,'height':812});g=c.new_page();g.goto(SITO);t=g.locator('.statico').inner_text();ok(g.locator('.statico').is_visible() and f(len(R)) in t and 'Corso San Gottardo' in t,'statico');ok(g.evaluate('document.documentElement.scrollWidth')<=375,'statico: sbordo')
print('prove',fatti,'GUAI',len(guai))
