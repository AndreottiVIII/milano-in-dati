(function(){
'use strict';
var DATA='data/';
var NS='http://www.w3.org/2000/svg';
function $(id){return document.getElementById(id)}
function el(t,a,p){var e=document.createElementNS(NS,t);for(var k in a)e.setAttribute(k,a[k]);if(p)p.appendChild(e);return e}
function tx(p,x,y,s,a){var e=el('text',Object.assign({x:x,y:y,'font-size':12,fill:'#3b414c'},a||{}),p);e.textContent=s;return e}
function halo(t){t.setAttribute('paint-order','stroke');t.setAttribute('stroke','#fff');t.setAttribute('stroke-width',3);t.setAttribute('stroke-linejoin','round');return t}
function f0(v){return String(Math.round(v)).replace(/\B(?=(\d{3})+(?!\d))/g,'.')}
function f1(v){return v.toLocaleString('it-IT',{minimumFractionDigits:1,maximumFractionDigits:1})}
function mln(v){return f1(v/1000)}              /* migliaia di t -> milioni */
function somma(a){return a.reduce(function(s,x){return s+x},0)}
function esc(s){return String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;')}
var GRIGIO='#9aa1ad',BL5='#0b3a6f',BL4='#1d64a8',BL3='#4f93cf',BL2='#8fbbe3',BL1='#cfe2f3',INK='#0b0d12',MUT='#5f6673',GR='#e6e8ec',ASSE='#9aa1ad',ROSSO='#E30613';

fetch(DATA+'merci.json',{cache:'no-cache'}).then(function(r){if(!r.ok)throw new Error('dati');return r.json()}).then(function(D){
  try{pagina(D)}catch(e){console.error(e);$('hl').innerHTML='<p>Errore nella pagina: '+e.message+'</p>'}
}).catch(function(e){$('hl').innerHTML='<p>Dati non caricati: '+e.message+'</p>'});

function pagina(D){
  var n=D.anni.length-1,sca=D.sca[n],alg=sca*1000/365,testa=sca*1000/D.pop;
  var q40=100*D.entro40/D.tot,qf=100*D.classi[0]/D.tot;
  var rif=D.tipi.filter(function(t){return t.n.indexOf('rifiuti')===0})[0],posRif=D.tipi.indexOf(rif)+1;
  var cards=[
    {c:ROSSO,h:'t-mappa',n:f0(D.tot),p:'furgoni e camion entrano a Milano in un giorno feriale del <b>2016</b>.'},
    {c:'#00A651',h:'t-mucchi',n:f0(q40)+'<small>%</small>',p:'parte da una zona a <b>meno di 40 km</b> dal centro (2016).'},
    {c:'#FFD500',h:'t-classi',n:f0(qf)+'<small>%</small>',p:'sono <b>furgoni</b> fino a 3,5 tonnellate (2016).'},
    {c:'#0072BC',h:'t-cosa',n:mln(rif.m)+'<small> mln t</small>',p:'di <b>rifiuti e materie da riciclo</b> scaricate in un anno in provincia: il '+(posRif===2?'secondo carico dopo il cibo':posRif+'° carico')+' (media 2023-2025).'},
    {c:'#7B3FA0',h:'t-forbice',n:f0(Math.round(alg/1000)*1000),p:'<b>tonnellate al giorno</b> scaricate dai camion in provincia nel 2025: '+f1(testa)+' a testa in un anno.'},
    {c:'#F58220',h:'t-europa',n:D.eu_posto+'ª',p:'provincia d’<b>Europa</b> per merci scaricate nel 2025, su '+f0(D.eu_n)+'; '+D.it_posto+'ª in Italia.'}
  ];
  $('hl').innerHTML=cards.map(function(t){return '<a href="#'+t.h+'" style="--c:'+t.c+'"><b class="n">'+t.n+'</b><p>'+t.p+'</p><span class="vai">↓ il grafico</span></a>'}).join('');
  Array.prototype.forEach.call(document.querySelectorAll('.v'),function(s){s.textContent=f0(D[s.dataset.v])});
  mappa(D);mucchi(D);porte(D);classi(D);cosa(D);forbice(D);europa(D);
}

/* ---------- 1: la mappa a zone ---------- */
var SOGLIE=[25,75,150,300],COL=['#f4f5f7',BL1,BL2,BL3,BL4,BL5],NOMI=['nessuno','1-24','25-74','75-149','150-299','300 e più'];
function classe(v){v=Math.round(v);if(v<1)return 0;for(var i=0;i<SOGLIE.length;i++)if(v<SOGLIE[i])return i+1;return 5}
function elenco(c){return c.length>4?c.slice(0,4).join(', ')+' e altri '+(c.length-4):c.join(', ')}
function mappa(D){
  var svg=$('g-mappa'),W=343,M=D.mezzo,k=W/(2*M),C=W/2;
  svg.setAttribute('viewBox','0 0 '+W+' '+W);svg.style.overflow='hidden';
  el('rect',{x:0,y:0,width:W,height:W,fill:'#fff'},svg);
  var g=el('g',{transform:'translate('+C+' '+C+') scale('+k+')'},svg),conta=[0,0,0,0,0,0];
  D.zone.forEach(function(z){
    var v=somma(z.v),c=classe(v);if(!z.mi&&!z.aer)conta[c]++;
    if(!z.p)return;
    var p=el('path',{d:z.p,fill:z.mi?ROSSO:z.aer?GRIGIO:COL[c],'class':'zona vicino'+(z.mi?' mi':z.aer||c?'':' zero')},g);
    var titolo=z.mi?'Milano':z.aer?z.aer:elenco(z.c);
    var lin=z.aer&&D.porte.filter(function(q){return q[0]===z.aer})[0];
    var righe=z.mi?[{c:ROSSO,v:'Milano',l:'la destinazione'}]:z.aer?[{c:GRIGIO,v:lin?f0(lin[1]):'0',l:'veicoli al giorno, contati nel tabellone'}]:[{c:COL[c],v:f0(v),l:'veicoli al giorno'},{v:f0(z.v[2]),l:'oltre 12 t'},{v:f0(z.d)+' km',l:'dal centro'}];
    function su(e){p.classList.add('su');mostraTip(e.pageX,e.pageY,titolo,righe)}
    p.addEventListener('pointermove',su);p.addEventListener('pointerdown',su);
    p.addEventListener('pointerleave',function(e){p.classList.remove('su');if(e.pointerType==='mouse')nascondiTip()});
    if(!z.mi&&!z.aer)p.addEventListener('click',function(){var n=z.c[0];$('c-in').value=n;scegli(n)});
  });
  var scelta=el('g',{'class':'scelta',transform:g.getAttribute('transform'),'pointer-events':'none'},svg);
  var sopra=el('g',{'pointer-events':'none'},svg);
  [20,40].forEach(function(r){
    el('circle',{cx:C,cy:C,r:r*k,fill:'none',stroke:INK,'stroke-width':1,'stroke-dasharray':'4 3',opacity:.75},sopra);
    halo(tx(sopra,C,C-r*k+(r===40?14:-4),r+' km',{'text-anchor':'middle','font-weight':700,fill:INK}));
  });
  halo(tx(sopra,C,C+4,'Milano',{'text-anchor':'middle','font-weight':800,fill:INK,'font-size':14}));
  /* le zone da cui partono più veicoli, con un nome noto */
  var NOTI=['Saronno','Cantù','Assago','San Donato Milanese','Paderno Dugnano'];
  var prime=D.zone.filter(function(z){return !z.mi&&z.p}).sort(function(a,b){return somma(b.v)-somma(a.v)}).slice(0,5);
  prime.forEach(function(z){
    var nome=z.c.filter(function(c){return NOTI.indexOf(c)>=0})[0]||z.c[0],x=C+z.x[0]*k,y=C+z.x[1]*k,dx=x>C;
    if(nome==='San Donato Milanese')nome='San Donato';
    if(nome==='Paderno Dugnano')nome='Paderno';
    el('circle',{cx:x,cy:y,r:3,fill:'#fff',stroke:INK,'stroke-width':1.5},sopra);
    halo(tx(sopra,x+(dx?6:-6),y+(y>C?12:-3),nome,{'text-anchor':dx?'start':'end','font-weight':700,fill:INK}));
  });
  el('line',{x1:W-8-10*k,x2:W-8,y1:W-8,y2:W-8,stroke:INK,'stroke-width':2},sopra);
  halo(tx(sopra,W-8,W-13,'10 km',{'text-anchor':'end',fill:INK}));
  $('k-mappa').innerHTML='<span>Veicoli al giorno, tra parentesi quante zone:</span>'+NOMI.map(function(t,i){return '<span><i style="background:'+COL[i]+(i<2?';outline:1px solid #8a929e':'')+'"></i>'+t+' ('+conta[i]+')</span>'}).join('')+'<span><i style="background:'+ROSSO+'"></i>Milano</span><span><i style="background:'+GRIGIO+'"></i>Linate, contato a parte</span>';

  /* scrivi il tuo comune */
  var per={};D.zone.forEach(function(z){if(z.mi)return;z.c.forEach(function(c){(per[c]=per[c]||[]).push(z)})});
  var tutti=Object.keys(per).sort(function(a,b){return a.localeCompare(b,'it')});
  tutti.forEach(function(n){var o=document.createElement('option');o.value=n;$('c-lista').appendChild(o)});
  function scegli(nome){
    var zz=per[nome],v=[0,0,0],altri=[],d=0,peso=0;
    zz.forEach(function(z){for(var i=0;i<3;i++)v[i]+=z.v[i];z.c.forEach(function(c){if(c!==nome&&altri.indexOf(c)<0)altri.push(c)});var p=somma(z.v)||1;d+=z.d*p;peso+=p});
    var t=somma(v);
    scelta.replaceChildren();zz.forEach(function(z){if(z.p)el('path',{d:z.p},scelta)});
    var fuori=!zz.some(function(z){return z.p&&Math.abs(z.x[0])<=M&&Math.abs(z.x[1])<=M});
    $('c-scheda').innerHTML='<h4>Da '+esc(nome)+' a Milano</h4><div class="righe"><div><b>'+f0(t)+'</b>veicoli merci al giorno (2016)</div><div><b>'+f0(d/peso)+' km</b>dal centro, in linea d’aria</div></div>'+
      '<div class="righe tre"><div><b>'+f0(v[0])+'</b>furgoni</div><div><b>'+f0(v[1])+'</b>camion 3,5-12 t</div><div><b>'+f0(v[2])+'</b>camion oltre 12 t</div></div>'+
      (altri.length?'<p>La Regione conta '+esc(nome)+' insieme a '+esc(elenco(altri))+': i numeri sono di tutta la zona.</p>':'')+
      (fuori?'<p>È fuori dal riquadro della mappa.</p>':'');
  }
  function cerca(parziale){
    var t=$('c-in').value.trim().toLowerCase();if(!t)return;
    if(t==='milano'){scelta.replaceChildren();$('c-scheda').innerHTML='<p class="vuota">Milano è la destinazione. I viaggi da una parte all’altra della città, circa '+f0(D.interni)+' al giorno, qui non sono contati.</p>';return}
    var q=tutti.filter(function(c){return c.toLowerCase()===t})[0];
    if(!q&&parziale)q=tutti.filter(function(c){return c.toLowerCase().indexOf(t)===0})[0]||tutti.filter(function(c){return c.toLowerCase().indexOf(t)>=0})[0];
    if(q)scegli(q);else if(parziale)$('c-scheda').innerHTML='<p class="vuota">Nessun comune lombardo con questo nome: scegli dall’elenco.</p>';
  }
  $('c-in').addEventListener('input',function(){cerca(false)});
  $('c-in').addEventListener('change',function(){cerca(true)});
  $('c-in').value='Monza';if(per.Monza){scegli('Monza');scelta.replaceChildren()}  /* all'inizio niente contorno sulla mappa */
  var cima=D.zone.filter(function(z){return !z.mi&&!z.aer}).sort(function(a,b){return somma(b.v)-somma(a.v)});
  var z0=cima[0];
  $('t-mappa').textContent='Nel 2016 la zona lombarda che mandava più furgoni e camion a Milano era quella di '+z0.c[0]+': '+f0(somma(z0.v))+' al giorno';
  tabella($('tab-mappa'),['Zona (comuni)','Veicoli al giorno','Oltre 12 t','km'],cima.filter(function(z){return Math.round(somma(z.v))>0}).map(function(z){return [z.c.join(', '),f0(somma(z.v)),f0(z.v[2]),f0(z.d)]}));
}

/* ---------- 2: barre per distanza di partenza ---------- */
function mucchi(D){
  var svg=$('g-mucchi'),W=343,B=D.bande,L=82,R=46,RH=31,HB=19,T=20,SEP=30,QUI=4;
  var mx=Math.max.apply(null,B.map(function(b){return b[1]})),H=T+B.length*RH+SEP;
  var X=function(v){return v/mx*(W-L-R)};
  svg.setAttribute('viewBox','0 0 '+W+' '+H);
  tx(svg,0,13,'km dal centro',{fill:MUT});
  tx(svg,W,13,'veicoli al giorno',{'text-anchor':'end',fill:MUT});
  B.forEach(function(b,i){
    var y=T+i*RH+(i<QUI?0:SEP),g=el('g',{},svg),leg=b[1]-b[2],nome=b[0]==='da fuori'?'da fuori':b[0]+' km';
    el('rect',{x:0,y:y,width:W,height:RH,fill:'transparent'},g);
    tx(g,L-8,y+RH/2+5,nome,{'text-anchor':'end',fill:INK,'font-size':13});
    el('rect',{x:L,y:y+(RH-HB)/2,width:X(leg),height:HB,fill:BL2},g);
    el('rect',{x:L+X(leg),y:y+(RH-HB)/2,width:X(b[2]),height:HB,fill:BL5},g);
    tx(g,L+X(b[1])+6,y+RH/2+5,f0(b[1]),{'font-weight':800,fill:INK,'font-size':13});
    var titolo=b[0]==='da fuori'?'Da fuori':b[0]==='oltre 50'?'Oltre 50 km, in Lombardia':'Tra '+b[0].replace('-',' e ')+' km';
    agganciaTip(g,titolo,[{v:f0(b[1]),l:'veicoli al giorno'},{c:BL2,v:f0(leg),l:'furgoni e camion fino a 12 t'},{c:BL5,v:f0(b[2]),l:'camion oltre 12 t ('+f0(100*b[2]/b[1])+'%)'}]);
  });
  el('line',{x1:L,x2:L,y1:T,y2:H,stroke:ASSE},svg);
  var y40=T+QUI*RH+4;
  el('line',{x1:0,x2:W,y1:y40,y2:y40,stroke:INK,'stroke-width':1,'stroke-dasharray':'3 3'},svg);
  tx(svg,W,y40+18,'↑ entro 40 km: '+f0(100*D.entro40/D.tot)+'%',{'text-anchor':'end','font-weight':800,fill:INK,'font-size':13});
  var vic=B.slice(0,4),tv=somma(vic.map(function(b){return b[1]})),pv=somma(vic.map(function(b){return b[2]}));
  var fu=B[B.length-1];
  $('t-mucchi').textContent='Da vicino arrivano soprattutto furgoni e camion piccoli, da lontano i camion pesanti';
  $('n-mucchi').innerHTML='Tra chi parte entro 40 km i camion oltre 12 tonnellate sono <b>'+f0(100*pv/tv)+'%</b>; tra chi arriva da fuori sono <b>'+f0(100*fu[2]/fu[1])+'%</b>.';
  tabella($('tab-mucchi'),['Distanza dal centro','Veicoli al giorno','Oltre 12 t','Quota oltre 12 t'],B.map(function(b){return [b[0]==='da fuori'?'da fuori':b[0]+' km',f0(b[1]),f0(b[2]),f0(100*b[2]/b[1])+'%']}));
}

/* ---------- 3: il tabellone ---------- */
function porte(D){
  var P=D.porte;
  $('porte').innerHTML=P.slice(0,10).map(function(p){
    var tipo=p[4]===p[1]?'tutti camion oltre 12 t':f0(p[4])+' camion oltre 12 t'+(p[2]?', '+f0(p[2])+' furgoni':'');
    return '<li><span class="da">'+esc(p[0])+'</span><span class="q">'+f0(p[1])+'</span><span class="p">'+tipo+'</span></li>';
  }).join('');
  var gen=P.filter(function(p){return p[0]==='Porto di Genova'})[0];
  $('t-porte').textContent='Nel 2016 dal porto di Genova partivano per Milano '+f0(gen[1])+' camion al giorno'+(gen[4]===gen[1]?', tutti oltre le 12 tonnellate':'');
  $('n-porte').innerHTML='In tutto le partenze senza una zona lombarda sono <b>'+f0(D.fuori)+'</b> al giorno, su '+f0(D.tot)+'.';
  tabella($('tab-porte'),['Partenza','Veicoli al giorno','Furgoni','3,5-12 t','Oltre 12 t'],P.map(function(p){return [p[0],f0(p[1]),f0(p[2]),f0(p[3]),f0(p[4])]}));
}

/* ---------- 4: la barra dei veicoli ---------- */
function classi(D){
  var svg=$('g-classi'),W=343,H=52,N=['furgoni fino a 3,5 t','camion da 3,5 a 12 t','camion oltre 12 t'],C=[BL2,BL3,BL5],x=0;
  svg.setAttribute('viewBox','0 0 '+W+' '+H);
  D.classi.forEach(function(v,i){
    var w=v/D.tot*(W-4),g=el('g',{},svg),q=100*v/D.tot;
    el('rect',{x:x,y:0,width:w,height:H,fill:C[i]},g);
    tx(g,x+8,H/2+6,f0(q)+'%',{fill:i===2?'#fff':INK,'font-weight':800,'font-size':17});
    agganciaTip(g,N[i],[{c:C[i],v:f0(v),l:'al giorno ('+f0(q)+'%)'}]);
    x+=w+2;
  });
  $('n3').innerHTML=D.classi.map(function(v,i){return '<div style="--c:'+C[i]+'"><b>'+f0(v)+'</b>'+N[i]+'</div>'}).join('');
  var q=D.classi[0]/D.tot;
  $('t-classi').textContent=(q>0.6&&q<0.7?'Nel 2016 quasi due veicoli merci su tre erano furgoni':'Nel 2016 i furgoni erano il '+f0(100*q)+'% dei veicoli merci');
  tabella($('tab-classi'),['Veicolo','Al giorno','Quota'],D.classi.map(function(v,i){return [N[i],f0(v),f1(100*v/D.tot)+'%']}).concat([['Totale',f0(D.tot),'100%']]));
}

/* ---------- 5: che cosa arriva ---------- */
function cosa(D){
  var svg=$('g-cosa'),W=343,RH=36,T=D.tipi.slice(0,12),H=T.length*RH+24,R=14;
  svg.setAttribute('viewBox','0 0 '+W+' '+H);
  var mx=Math.ceil(Math.max.apply(null,T.map(function(t){return t.max}))/4000)*4000,X=function(v){return 6+v/mx*(W-6-R)};
  for(var v=0;v<=mx;v+=4000){
    el('line',{x1:X(v),x2:X(v),y1:0,y2:H-22,stroke:GR},svg);
    tx(svg,X(v),H-7,f0(v/1000),{'text-anchor':v?'middle':'start',fill:MUT});
  }
  T.forEach(function(t,i){
    var y=i*RH,g=el('g',{},svg);
    el('rect',{x:0,y:y,width:W,height:RH,fill:'transparent'},g);
    var nome=tx(g,0,y+14,t.n,{fill:INK,'font-weight':i<3?800:400,'font-size':13});halo(nome);
    el('line',{x1:X(t.min),x2:X(t.max),y1:y+25,y2:y+25,stroke:'#c5c9d0','stroke-width':4,'stroke-linecap':'round'},g);
    el('circle',{cx:X(t.m),cy:y+25,r:6,fill:i<3?BL5:BL3,stroke:'#fff','stroke-width':2},g);
    halo(tx(g,W,y+14,mln(t.m),{'text-anchor':'end','font-weight':700,fill:INK,'font-size':13}));
    agganciaTip(g,t.n,[{c:i<3?BL5:BL3,v:mln(t.m),l:'milioni di t (media 2023-25)'},{v:mln(t.min)+' - '+mln(t.max),l:'dal 2012'}]);
  });
  var tot=somma(D.tipi.map(function(t){return t.m}));
  var posta=D.tipi.filter(function(t){return t.n.indexOf('posta')===0})[0];
  var k=D.tipi.map(function(t){return t.n});
  $('t-cosa').textContent=(k[0].indexOf('alimentari')===0&&k[1].indexOf('rifiuti')===0)?'Nei camion, dopo il cibo vengono i rifiuti':'Che cosa scaricano i camion';
  /* gli anni in cui i rifiuti non sono secondi */
  var no=[];[0,1,2].forEach(function(j){
    var r=D.tipi.slice().sort(function(a,b){return (b.anni[j]||0)-(a.anni[j]||0)}).map(function(t){return t.n});
    var p=r.indexOf(k[1])+1;if(p!==2)no.push('nel solo '+(2023+j)+' erano al '+p+'° posto');
  });
  $('n-cosa').innerHTML='«Rifiuti e materie da riciclo» sono rifiuti urbani e di altro tipo, più i materiali recuperati da riusare. È un secondo posto di media'+(no.length?': '+no.join(', '):'')+'. Posta e pacchi pesano il <b>'+f0(100*posta.m/tot)+'%</b>: in gran parte viaggiano su furgoni, che questa statistica non vede.';
  tabella($('tab-cosa'),['Merce (milioni di t)','2023','2024','2025','Media'],D.tipi.map(function(t){return [t.n].concat(t.anni.map(function(a){return a==null?'-':mln(a)}),[mln(t.m)])}));
}

/* ---------- 6: la forbice ---------- */
function perAnno(svg,W,H,L,R,T,B,a0,a1,X,dice){
  var cur=el('line',{x1:0,x2:0,y1:T,y2:H-B,stroke:INK,'stroke-width':1,opacity:0},svg);
  var hit=el('rect',{x:L,y:0,width:W-L-R,height:H,fill:'transparent','class':'vicino'},svg);
  hit.style.cursor='crosshair';
  var att=a1,tasti=false;
  function mostra(a,px,py){att=a;cur.setAttribute('x1',X(a));cur.setAttribute('x2',X(a));cur.setAttribute('opacity',.45);var d=dice(a);mostraTip(px,py,d[0],d[1])}
  function su(e){
    var r=svg.getBoundingClientRect(),x=(e.clientX-r.left)*W/r.width,best=a0,bd=1e9;
    for(var a=a0;a<=a1;a++){var dd=Math.abs(X(a)-x);if(dd<bd){bd=dd;best=a}}
    tasti=false;mostra(best,e.pageX,e.pageY);
  }
  function via(){cur.setAttribute('opacity',0);nascondiTip()}
  hit.addEventListener('pointermove',su);hit.addEventListener('pointerdown',su);
  hit.addEventListener('pointerleave',function(e){if(e.pointerType==='mouse')via()});
  svg.setAttribute('tabindex','0');
  svg.addEventListener('keydown',function(e){
    if(e.key!=='ArrowLeft'&&e.key!=='ArrowRight')return;e.preventDefault();
    var a=Math.max(a0,Math.min(a1,att+(e.key==='ArrowLeft'?-1:1))),r=svg.getBoundingClientRect();
    tasti=true;mostra(a,r.left+window.scrollX+X(a)*r.width/W,r.top+window.scrollY+r.height/3);
  });
  svg.addEventListener('blur',function(){if(tasti)via();else cur.setAttribute('opacity',0)});
}
function forbice(D){
  var svg=$('g-forbice'),W=343,H=244,L=26,R=44,T=20,B=26,A=D.anni,n=A.length-1,a0=A[0],a1=A[n];
  svg.setAttribute('viewBox','0 0 '+W+' '+H);
  var X=function(a){return L+4+(a-a0)/(a1-a0)*(W-L-R-4)},Y=function(v){return T+(60000-v)/30000*(H-T-B)};
  [30000,40000,50000,60000].forEach(function(v){el('line',{x1:L,x2:W-R+4,y1:Y(v),y2:Y(v),stroke:v>30000?GR:ASSE},svg);tx(svg,L-5,Y(v)+4,v/1000,{'text-anchor':'end',fill:MUT})});
  [2012,2016,2019,2022,2025].forEach(function(a){tx(svg,X(a),H-6,a,{'text-anchor':'middle',fill:MUT})});
  [[D.car,MUT],[D.sca,ROSSO]].forEach(function(s){
    el('path',{d:'M'+s[0].map(function(v,i){return X(A[i]).toFixed(1)+','+Y(v).toFixed(1)}).join('L'),fill:'none',stroke:s[1],'stroke-width':2.5,'stroke-linejoin':'round','stroke-linecap':'round'},svg);
    el('circle',{cx:X(a1),cy:Y(s[0][n]),r:4.5,fill:s[1],stroke:'#fff','stroke-width':2},svg);
    tx(svg,X(a1)+7,Y(s[0][n])+4,mln(s[0][n]),{'font-weight':800,fill:INK,'font-size':13});
  });
  tx(svg,W,Y(D.sca[n])-12,'scaricate',{'text-anchor':'end','font-weight':700,fill:INK});
  tx(svg,W,Y(D.car[n])+20,'caricate',{'text-anchor':'end','font-weight':700,fill:INK});
  var min=Math.min.apply(null,D.sca),im=D.sca.indexOf(min);
  el('circle',{cx:X(A[im]),cy:Y(min),r:4.5,fill:'#fff',stroke:ROSSO,'stroke-width':2},svg);
  halo(tx(svg,X(A[im]),Y(min)+28,'minimo '+A[im]+': '+mln(min),{'text-anchor':'middle',fill:INK}));
  perAnno(svg,W,H,L,R,T,B,a0,a1,X,function(a){var i=a-a0;return [String(a),[{c:ROSSO,v:mln(D.sca[i]),l:'milioni di t scaricate'},{c:MUT,v:mln(D.car[i]),l:'caricate'}]]});
  var piu=D.sca.filter(function(v,i){return v>D.car[i]}).length;
  $('t-forbice').textContent='In '+piu+' anni su '+A.length+' in provincia di Milano si è scaricato più di quanto si è caricato';
  $('n-forbice').innerHTML='Nel 2025 sono arrivate <b>'+mln(D.sca[n])+' milioni di tonnellate</b>: il '+f0(100*(D.sca[n]/min-1))+'% in più del '+A[im]+', l’anno più basso, e il '+f0(100*(D.sca[n]/D.sca[0]-1))+'% in più del '+a0+'.';
  tabella($('tab-forbice'),['Anno (milioni di t)','Scaricate','Caricate'],A.map(function(a,i){return [String(a),mln(D.sca[i]),mln(D.car[i])]}).reverse());
}

/* ---------- 7: l'Europa ---------- */
function europa(D){
  var svg=$('g-europa'),W=343,L=146,R=40,RH=23,SEP=34,E=D.eu,I=D.it,H=(E.length+I.length)*RH+SEP;
  svg.setAttribute('viewBox','0 0 '+W+' '+H);
  var mx=E[0][2];
  function riga(r,y){
    var g=el('g',{},svg),mi=r[1]==='Milano',it=r[3]==='IT',w=r[2]/mx*(W-L-R),c=mi?ROSSO:it?BL4:'#aab1bc';
    el('rect',{x:0,y:y,width:W,height:RH,fill:'transparent'},g);
    tx(g,L-7,y+16,r[0]+'ª '+r[1],{'text-anchor':'end',fill:INK,'font-weight':mi?800:it?700:400,'font-size':12});
    el('path',{d:'M'+L+','+(y+4)+'h'+(w-4)+'a4,4 0 0 1 4,4v7a4,4 0 0 1 -4,4h'+(-(w-4))+'z',fill:c},g);
    tx(g,L+w+5,y+16,mln(r[2]),{'font-weight':mi?800:600,fill:INK});
    agganciaTip(g,r[1]+' ('+r[4]+')',[{c:c,v:mln(r[2]),l:'milioni di t, '+r[0]+'ª su '+f0(D.eu_n)}]);
  }
  E.forEach(function(r,i){riga(r,i*RH)});
  var y0=E.length*RH;
  tx(svg,0,y0+22,'Poi le altre italiane',{'font-weight':800,fill:INK,'font-size':13});
  el('line',{x1:0,x2:W,y1:y0+6,y2:y0+6,stroke:INK,'stroke-width':1,'stroke-dasharray':'3 3'},svg);
  I.forEach(function(r,i){riga(r,y0+SEP+i*RH)});
  el('line',{x1:L,x2:L,y1:0,y2:y0,stroke:ASSE},svg);
  el('line',{x1:L,x2:L,y1:y0+SEP,y2:H,stroke:ASSE},svg);
  var mi=E.filter(function(r){return r[1]==='Milano'})[0];
  $('t-europa').textContent='Milano è '+D.eu_posto+'ª in Europa, Barcellona scarica '+f1(E[0][2]/mi[2])+' volte tanto';
  var spagna=E.filter(function(r){return r[3]==='ES'&&r[0]<D.eu_posto}).length;
  var br=E.filter(function(r){return r[1]==='Brescia'})[0];
  $('n-europa').innerHTML='Delle '+(D.eu_posto-1)+' province davanti a Milano, <b>'+spagna+'</b> sono spagnole.'+(br?' In Italia solo Brescia scarica di più.':'');
  tabella($('tab-europa'),['Provincia','Posto','Milioni di t'],E.concat(I).map(function(r){return [r[1]+' ('+r[4]+')',r[0]+'ª',mln(r[2])]}));
}
})();
