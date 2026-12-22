(function(){
'use strict';
var DATA='data/';
var NS='http://www.w3.org/2000/svg';
var INK='#0b0d12',INK2='#3b414c',MUT='#5f6673',GR='#e6e8ec',ASSE='#9aa1ad';
var MI='#E30613',BLU='#0072BC',GIALLO='#FFD500';
var CLASSI=[{a:0,c:'#8fbbe3',n:'meno di 4.000 m²'},{a:4000,c:'#4f93cf',n:'4-6.000'},
  {a:6000,c:'#1d64a8',n:'6-10.000'},{a:10000,c:'#0b3a6f',n:'da 10.000'}];
var STATO={aperta:'aperta',dubbia:'dubbia',carta:'mai aperta: solo sulla carta'};
function $(id){return document.getElementById(id)}
function el(t,a,p){var e=document.createElementNS(NS,t);for(var k in a)e.setAttribute(k,a[k]);if(p)p.appendChild(e);return e}
function tx(p,x,y,s,a){var e=el('text',Object.assign({x:x,y:y,'font-size':12,fill:INK2},a||{}),p);e.textContent=s;return e}
function halo(t,c){t.setAttribute('paint-order','stroke');t.setAttribute('stroke',c||'#fff');t.setAttribute('stroke-width',3);t.setAttribute('stroke-linejoin','round');return t}
function num(v,d){var s=Math.abs(v).toFixed(d||0).split('.');s[0]=s[0].replace(/\B(?=(\d{3})+(?!\d))/g,'.');return (v<0?'−':'')+s.join(',')}
function mq(v){return num(v)+' m²'}
function km(v){return num(v,1)+' km'}
function svgPunto(svg,e){var p=svg.createSVGPoint();p.x=e.clientX;p.y=e.clientY;return p.matrixTransform(svg.getScreenCTM().inverse())}
function errore(e){$('hl').innerHTML='<p>Dati non caricati: '+e.message+'</p>'}

Promise.all(['centri.json','comuni.json'].map(function(f){return fetch(DATA+f,{cache:'no-cache'}).then(function(r){if(!r.ok)throw new Error(f);return r.json()})}))
.then(function(v){try{pagina(v[0],v[1])}catch(e){console.error(e);errore(e)}}).catch(errore);

function pagina(D,C){
  var M=D.meta;
  var schede=[
    {h:'t-mappa',c:BLU,n:num(M.rapporto,1)+' <small>volte</small>',p:'i metri quadri dei grandi negozi aperti <b>fuori Milano</b> rispetto a quelli in città.'},
    {h:'t-fasce',c:'#0b3a6f',n:num(Math.round(M.quota_5_15))+'<small>%</small>',p:'di quei metri quadri sta tra <b>5 e 15 km</b> dal Duomo.'},
    {h:'t-cinque',g:1,n:String(M.n_carta),p:'strutture dell’elenco regionale <b>mai aperte</b>: esistono solo sulla carta.'},
    {h:'t-quadro',g:1,n:num(M.mq_carta)+' <small>m²</small>',p:'autorizzati e mai aperti: circa <b>uno su '+({7:'sette',8:'otto',9:'nove'}[Math.round(M.mq_tot/M.mq_carta)]||Math.round(M.mq_tot/M.mq_carta))+'</b> di tutto l’elenco.'}
  ];
  $('hl').innerHTML=schede.map(function(s){return '<a href="#'+s.h+'"'+(s.g?' class="giallo"':' style="--c:'+s.c+'"')+'><b class="n">'+s.n+'</b><p>'+s.p+'</p><span class="vai">↓ il grafico</span></a>'}).join('');
  mappa(D,C);fasce(D);venti(D);serie(D);quadro(D);cinque(D);
}

/* ---------- 1: la mappa a cerchi ---------- */
function mappa(D,C){
  var M=D.meta,S=D.strutture,svg=$('g-mappa'),W=343,R=20,c=W/2,s=(W/2-2)/R;
  var kx=111.32*Math.cos(45.4642*Math.PI/180),ky=110.54;
  function P(lon,lat){return [c+(lon-9.19)*kx*s,c-(lat-45.4642)*ky*s]}
  function tracciato(g){var parti=g.type==='Polygon'?[g.coordinates]:g.coordinates,d='';
    parti.forEach(function(poly){poly.forEach(function(r){r.forEach(function(p,i){var q=P(p[0],p[1]);d+=(i?'L':'M')+q[0].toFixed(1)+' '+q[1].toFixed(1)});d+='Z'})});return d}
  svg.setAttribute('viewBox','0 0 '+W+' '+W);
  el('circle',{cx:c,cy:c,r:R*s},el('clipPath',{id:'taglio'},el('defs',{},svg)));
  var g=el('g',{'clip-path':'url(#taglio)'},svg);
  C.features.forEach(function(f){var mb=f.properties.g==='MB';
    el('path',{d:tracciato(f.geometry),fill:mb?'#fff':'#eef1f5',stroke:mb?'#d3d8e0':'#fff','stroke-width':.8},g)});
  C.features.forEach(function(f){if(f.properties.g==='MILANO')el('path',{d:tracciato(f.geometry),fill:'none',stroke:MI,'stroke-width':2,'stroke-linejoin':'round'},g)});
  [5,10,15,20].forEach(function(k){el('circle',{cx:c,cy:c,r:k*s,fill:'none',stroke:k===20?INK:'#8d98a8','stroke-width':k===20?1.2:.9},svg)});
  var vede=S.filter(function(x){return x.km<=R}),pt=[];
  var gD=el('g',{},svg);
  function classe(v){var k=CLASSI[0];CLASSI.forEach(function(q){if(v>=q.a)k=q});return k}
  vede.filter(function(x){return x.stato!=='carta'}).sort(function(a,b){return a.mq-b.mq}).forEach(function(x){
    var p=P(x.lon,x.lat),k=classe(x.mq);
    el('circle',x.stato==='dubbia'?{cx:p[0],cy:p[1],r:4.2,fill:'#fff',stroke:'#1d64a8','stroke-width':1.8}
      :{cx:p[0],cy:p[1],r:4.5,fill:k.c,stroke:k.a?'#fff':'#1d64a8','stroke-width':k.a?1:.9},gD);
    pt.push({x:p[0],y:p[1],s:x});
  });
  vede.filter(function(x){return x.stato==='carta'}).forEach(function(x){
    var p=P(x.lon,x.lat);
    if(/^Esselunga Santa Giulia/.test(x.nome)){p=[p[0]+11,p[1]+5]}   // stesso punto del centro commerciale: spostato di poco
    el('circle',{cx:p[0],cy:p[1],r:6.5,fill:GIALLO,stroke:'#000','stroke-width':1.6},gD);
    pt.push({x:p[0],y:p[1],s:x});
  });
  el('rect',{x:c-3,y:c-3,width:6,height:6,fill:INK,stroke:'#fff','stroke-width':1},svg);
  halo(tx(svg,c,c+16,'Duomo',{'text-anchor':'middle','font-weight':700,fill:INK}));
  [5,10,15].forEach(function(k){var a=232*Math.PI/180;halo(tx(svg,c+k*s*Math.sin(a),c-k*s*Math.cos(a)+4,k+' km',{'text-anchor':'middle',fill:MUT}))});
  function etichetta(re,testo,dx,dy,ancora){var q=pt.filter(function(z){return re.test(z.s.nome)})[0];if(q)halo(tx(svg,q.x+dx,q.y+dy,testo,{'font-weight':800,fill:INK,'text-anchor':ancora||'start'}))}
  etichetta(/^Westfield/,'Westfield',10,4);
  etichetta(/^Centro commerciale Santa Giulia/,'Santa Giulia (2)',4,21,'start');
  etichetta(/Olgettina/,'via Padova',9,-5);
  etichetta(/Incis/,'ex Incis',10,4);
  var mb=P(9.262,45.612);
  halo(tx(svg,mb[0],mb[1],'Monza e Brianza',{'text-anchor':'middle',fill:MUT}));
  halo(tx(svg,mb[0],mb[1]+14,'(non contata)',{'text-anchor':'middle',fill:MUT}));

  var segno=el('circle',{r:9,fill:'none',stroke:INK,'stroke-width':2,visibility:'hidden','pointer-events':'none'},svg);
  function mostra(q,px,py){
    segno.setAttribute('cx',q.x);segno.setAttribute('cy',q.y);segno.setAttribute('visibility','visible');
    var x=q.s,righe=[{v:mq(x.mq),l:'autorizzati'},{v:x.comune,l:'· '+km(x.km)+' dal Duomo'},{v:STATO[x.stato],l:x.nota_breve?'· '+x.nota_breve:''}];
    mostraTip(px,py,x.nome,righe);
  }
  function via(){segno.setAttribute('visibility','hidden');nascondiTip()}
  function cerca(e){var p=svgPunto(svg,e),best=null,d=18;
    pt.forEach(function(q){var dd=Math.hypot(q.x-p.x,q.y-p.y);if(dd<d){d=dd;best=q}});
    if(best)mostra(best,e.pageX,e.pageY);else via()}
  svg.addEventListener('pointermove',cerca);svg.addEventListener('pointerdown',cerca);svg.addEventListener('click',cerca);
  svg.addEventListener('pointerleave',function(e){if(e.pointerType==='mouse')via()});
  var ordine=pt.slice().sort(function(a,b){return b.s.mq-a.s.mq}),i=-1;
  svg.setAttribute('tabindex','0');
  svg.addEventListener('keydown',function(e){var d={ArrowRight:1,ArrowDown:1,ArrowLeft:-1,ArrowUp:-1}[e.key];if(!d)return;e.preventDefault();
    i=(i+d+ordine.length)%ordine.length;var q=ordine[i],b=svg.getBoundingClientRect(),z=b.width/W;
    mostra(q,b.left+window.scrollX+q.x*z,b.top+window.scrollY+q.y*z)});
  svg.addEventListener('blur',via);

  $('t-mappa').textContent='Fuori Milano i grandi negozi aperti hanno '+num(M.rapporto,1)+' volte i metri quadri della città';
  $('k-mappa').innerHTML=CLASSI.map(function(k,j){var sopra=CLASSI[j+1]?CLASSI[j+1].a:1e9;
      var n=vede.filter(function(x){return x.stato==='aperta'&&x.mq>=k.a&&x.mq<sopra}).length;
      return '<span><i class="c" style="background:'+k.c+'"></i>'+k.n+' ('+n+')</span>'}).join('')+
    '<span><i class="g"></i>mai aperte ('+vede.filter(function(x){return x.stato==='carta'}).length+')</span>'+
    '<span><i class="v"></i>dubbie ('+vede.filter(function(x){return x.stato==='dubbia'}).length+')</span>'+
    '<span><i class="r"></i>confine di Milano</span>';
  $('n-mappa').innerHTML='Aperti <b>'+mq(M.ap_fuori)+'</b> negli altri '+M.comuni_fuori+' comuni della Città metropolitana, <b>'+mq(M.ap_milano)+'</b> a Milano. La mappa si ferma a 20 km dal Duomo: oltre ci sono altre '+(S.length-vede.length)+' strutture, che sono nella tabella.';
  tabella($('tab-mappa'),['Nome e comune','m²','km','Stato'],S.map(function(x){
    return [x.nome+' · '+x.comune,num(x.mq),num(x.km,1),x.stato==='carta'?'mai aperta':x.stato]}),[1,2]);
}

/* ---------- 2: metri quadri per distanza ---------- */
function colonna(x,y,w,h){var r=Math.min(4,h);return 'M'+x+' '+(y+h)+'V'+(y+r)+'Q'+x+' '+y+' '+(x+r)+' '+y+'H'+(x+w-r)+'Q'+(x+w)+' '+y+' '+(x+w)+' '+(y+r)+'V'+(y+h)+'Z'}
function fasce(D){
  var M=D.meta,F=D.fasce,svg=$('g-fasce'),W=343,H=270,L=30,T=58,B=42,max=450000,tot=M.ap_milano+M.ap_fuori;
  svg.setAttribute('viewBox','0 0 '+W+' '+H);
  var h=H-T-B,passo=(W-L)/F.length,lw=34;
  function y(v){return T+h-v/max*h}
  [0,200000,400000].forEach(function(v){el('line',{x1:L,x2:W,y1:y(v),y2:y(v),stroke:v?GR:ASSE,'stroke-width':1},svg);tx(svg,L-4,y(v)+4,String(v/1000),{'text-anchor':'end',fill:MUT})});
  F.forEach(function(f,i){
    var x=L+i*passo+(passo-lw)/2,cen=i===1||i===2;
    var g=el('g',{},svg);
    el('rect',{x:L+i*passo,y:T,width:passo,height:h,fill:'transparent'},g);
    el('path',{d:colonna(x,y(f.mq),lw,y(0)-y(f.mq)),fill:cen?'#1d64a8':'#8fbbe3'},g);
    tx(g,x+lw/2,y(f.mq)-5,num(Math.round(f.mq/1000)),{'text-anchor':'middle','font-weight':800,fill:INK,'font-size':13});
    tx(svg,x+lw/2,y(0)+15,f.nome,{'text-anchor':'middle'});
    var r=[{v:mq(f.mq),l:'aperti'},{v:num(100*f.mq/tot,1)+'%',l:'del totale aperto'},{v:String(f.n),l:'strutture'}];
    if(f.mq_milano)r.push({v:mq(f.mq_milano),l:'a Milano'});
    agganciaTip(g,(f.da<25?f.nome+' km':'Oltre 25 km')+' dal Duomo',r);
  });
  var x0=L+passo+(passo-lw)/2,x1=L+2*passo+(passo-lw)/2+lw,yb=26;
  el('path',{d:'M'+x0+' '+(yb+7)+'V'+yb+'H'+x1+'V'+(yb+7),fill:'none',stroke:INK,'stroke-width':1.5},svg);
  tx(svg,(x0+x1)/2,yb-7,num(M.quota_5_15,1)+'% tra 5 e 15 km',{'text-anchor':'middle','font-weight':800,fill:INK,'font-size':14});
  tx(svg,(L+W)/2,H-6,'chilometri dal Duomo',{'text-anchor':'middle',fill:MUT});
  $('t-fasce').textContent='Quasi due terzi dei metri quadri aperti stanno tra 5 e 15 km dal Duomo';
  $('n-fasce').innerHTML='Entro 5 chilometri, cioè nella parte centrale della città, ci sono <b>'+mq(F[0].mq)+'</b>; nella sola fascia tra 5 e 10 chilometri <b>'+mq(F[1].mq)+'</b>.';
  tabella($('tab-fasce'),['Distanza (km)','Strutture','m² aperti','Quota'],F.map(function(f){return [f.nome,String(f.n),num(f.mq),num(100*f.mq/tot,1)+'%']}),[1,2,3]);
}

/* ---------- 3: le venti più grandi ---------- */
function venti(D){
  var V=D.strutture.slice(0,20),svg=$('g-venti'),W=343,T=24,riga=37,X0=190,X1=336,max=140000,H=T+V.length*riga+4;
  svg.setAttribute('viewBox','0 0 '+W+' '+H);
  function x(v){return X0+v/max*(X1-X0)}
  [[0,'0'],[50000,'50 mila'],[100000,'100 mila']].forEach(function(t){
    el('line',{x1:x(t[0]),x2:x(t[0]),y1:T-6,y2:H-4,stroke:t[0]?GR:ASSE,'stroke-width':1},svg);
    tx(svg,x(t[0]),12,t[1],{'text-anchor':'middle',fill:MUT})});
  V.forEach(function(s,i){
    var y=T+i*riga,cy=y+riga/2,g=el('g',{},svg);
    el('rect',{x:0,y:y,width:W,height:riga,fill:'transparent'},g);
    tx(g,0,y+15,s.breve,{'font-weight':700,fill:INK,'font-size':13});
    tx(g,0,y+30,s.comune+' · '+km(s.km),{fill:MUT});
    el('line',{x1:X0,x2:X1,y1:cy,y2:cy,stroke:GR,'stroke-width':1},g);
    var px=x(s.mq);
    el('circle',s.stato==='carta'?{cx:px,cy:cy,r:6.5,fill:GIALLO,stroke:'#000','stroke-width':1.6}
      :s.stato==='dubbia'?{cx:px,cy:cy,r:5.2,fill:'#fff',stroke:'#1d64a8','stroke-width':2.2}
      :{cx:px,cy:cy,r:6,fill:s.milano?MI:BLU,stroke:'#fff','stroke-width':1.5},g);
    var sin=px>X1-52;
    halo(tx(g,sin?px-10:px+10,cy+4,num(s.mq),{'text-anchor':sin?'end':'start','font-weight':700,fill:INK}));
    var r=[{v:mq(s.mq),l:'autorizzati'},{v:s.comune,l:'· '+km(s.km)+' dal Duomo'},{v:STATO[s.stato],l:s.nota_breve?'· '+s.nota_breve:''}];
    agganciaTip(g,s.nome,r);
  });
  var fuori=V.filter(function(s){return !s.milano}).length,carta=V.filter(function(s){return s.stato==='carta'}).length,dub=V.filter(function(s){return s.stato==='dubbia'}).length;
  $('t-venti').textContent='Delle venti più grandi dell’elenco, '+fuori+' sono fuori Milano';
  $('n-venti').innerHTML='Tra queste venti, <b>'+carta+'</b> sono solo progetti e <b>'+dub+'</b> è dubbia. La prima dell’elenco, '+mq(V[0].mq)+' a '+V[0].comune+', non esiste ancora.';
  tabella($('tab-venti'),['Nome e comune','m²','km','Stato'],V.map(function(s){return [s.nome+' · '+s.comune,num(s.mq),num(s.km,1),s.stato==='carta'?'mai aperta':s.stato]}),[1,2]);
}

/* ---------- 4: la serie 2005-2026 ---------- */
function serie(D){
  var S=D.serie,A=S.anni,n=A.length,svg=$('g-serie'),W=343,H=270,L=47,R=8,T=22,B=26,max=1400000;
  svg.setAttribute('viewBox','0 0 '+W+' '+H);
  function x(i){return L+i*(W-L-R)/(n-1)}
  function y(v){return T+(H-T-B)*(1-v/max)}
  [[0,'0'],[500000,'0,5 mln'],[1000000,'1 mln']].forEach(function(t){
    el('line',{x1:L,x2:W,y1:y(t[0]),y2:y(t[0]),stroke:t[0]?GR:ASSE,'stroke-width':1},svg);tx(svg,L-4,y(t[0])+4,t[1],{'text-anchor':'end',fill:MUT})});
  [2005,2010,2015,2020,2026].forEach(function(a){tx(svg,x(A.indexOf(a)),H-8,String(a),{'text-anchor':a===2005?'start':a===2026?'end':'middle',fill:MUT})});
  var segno=el('line',{y1:T,y2:y(0),stroke:INK,'stroke-width':1,visibility:'hidden'},svg);
  [[S.fuori,BLU],[S.milano,MI]].forEach(function(z){
    el('path',{d:z[0].map(function(v,i){return (i?'L':'M')+x(i).toFixed(1)+' '+y(v).toFixed(1)}).join(''),fill:'none',stroke:z[1],'stroke-width':2.2,'stroke-linejoin':'round'},svg)});
  function punto(v,i,c){el('circle',{cx:x(i),cy:y(v),r:4,fill:c,stroke:'#fff','stroke-width':2},svg)}
  var i13=A.indexOf(2013),u=n-1;
  [0,i13,u].forEach(function(i){punto(S.fuori[i],i,BLU)});punto(S.milano[0],0,MI);punto(S.milano[u],u,MI);
  function scr(px,py,t,an,fw){halo(tx(svg,px,py,t,{'text-anchor':an,'font-weight':fw||700,fill:INK}))}
  scr(x(0),y(S.fuori[0])+20,num(Math.round(S.fuori[0]/1000))+' mila','start');
  scr(x(i13),y(S.fuori[i13])-10,'2013: '+num(S.fuori[i13]),'middle');
  scr(W-R,y(S.fuori[u])+20,num(S.fuori[u]),'end');
  scr(x(0),y(S.milano[0])-9,num(Math.round(S.milano[0]/1000))+' mila','start');
  scr(W-R,y(S.milano[u])-10,num(S.milano[u]),'end');
  scr(x(13),y(S.fuori[13])+38,'fuori Milano','middle',800);
  scr(x(13),y(S.milano[13])-10,'Milano','middle',800);
  var zona=el('rect',{x:L-4,y:0,width:W-L+4,height:H-B,fill:'transparent'},svg);
  function muovi(e){var p=svgPunto(svg,e),i=Math.max(0,Math.min(n-1,Math.round((p.x-L)/((W-L-R)/(n-1)))));
    segno.setAttribute('x1',x(i));segno.setAttribute('x2',x(i));segno.setAttribute('visibility','visible');
    mostraTip(e.pageX,e.pageY,'Autorizzati nel '+A[i],[{v:mq(S.fuori[i]),l:'fuori Milano',c:BLU},{v:mq(S.milano[i]),l:'a Milano',c:MI}])}
  zona.addEventListener('pointermove',muovi);zona.addEventListener('pointerdown',muovi);zona.addEventListener('click',muovi);
  zona.setAttribute('class','vicino');
  zona.addEventListener('pointerleave',function(e){if(e.pointerType==='mouse'){segno.setAttribute('visibility','hidden');nascondiTip()}});
  var cresc=Math.round(100*(S.fuori[i13]/S.fuori[0]-1)),calo=S.fuori[u-1]-S.fuori[u];
  $('t-serie').textContent='Sulla carta, fuori Milano i metri quadri sono cresciuti del '+cresc+'% fino al 2013, poi quasi più niente';
  $('n-serie').innerHTML='Il calo del 2026, <b>'+mq(calo)+'</b> fuori Milano, è quasi tutto un’autorizzazione che esce dall’elenco: <b>'+mq(S.uscite[0])+'</b> di MilanoSesto in viale Italia, a Sesto San Giovanni. Altri '+mq(S.uscite[1])+' sono un Coin a San Vittore Olona.';
  tabella($('tab-serie'),['Anno','m² fuori Milano','m² a Milano'],A.map(function(a,i){return [String(a),num(S.fuori[i]),num(S.milano[i])]}),[1,2]);
}

/* ---------- 5: autorizzati contro aperti (una barra sola) ---------- */
function quadro(D){
  var M=D.meta,S=D.strutture,svg=$('g-quadro'),W=343,H=300,g=2,y0=48,hb=56;
  svg.setAttribute('viewBox','0 0 '+W+' '+H);
  var west=S.filter(function(s){return /^Westfield/.test(s.nome)})[0].mq,altre=M.mq_carta-west,aperti=M.ap_fuori+M.ap_milano;
  var pezzi=[
    {v:M.ap_fuori,fill:BLU,tip:'Aperti fuori Milano'},
    {v:M.ap_milano,fill:MI,tip:'Aperti a Milano',t:'Milano, aperti'},
    {v:M.mq_dubbie,fill:'#fff',bordo:'#1d64a8',tip:'Dubbi: non si sa se ci sono',t:'Dubbi'},
    {v:west,fill:GIALLO,bordo:'#000',tip:'Westfield a Segrate: mai aperto',t:'Westfield, mai aperto'},
    {v:altre,fill:GIALLO,bordo:'#000',tip:'Le altre quattro mai aperte',t:'Altre quattro, mai aperte'}
  ];
  function x(v){return v/M.mq_tot*W}
  function graffa(a,b,testo,an){
    el('path',{d:'M'+(a+.75)+' '+(y0-3)+'V'+(y0-9)+'H'+(b-.75)+'V'+(y0-3),fill:'none',stroke:INK,'stroke-width':1.5},svg);
    var alto=an==='end';   // la seconda etichetta sta una riga sopra, con un filo fino alla sua graffa
    if(alto)el('path',{d:'M'+(a+b)/2+' '+(y0-9)+'V'+(y0-28),stroke:INK,'stroke-width':1},svg);
    tx(svg,alto?W:0,alto?y0-33:y0-15,testo,{'text-anchor':an,'font-weight':800,fill:INK,'font-size':13});
  }
  graffa(0,x(aperti)-g/2,'aperti: '+num(Math.round(100*aperti/M.mq_tot))+'%','start');
  graffa(x(aperti+M.mq_dubbie)+g/2,W,'mai aperti: '+mq(M.mq_carta),'end');
  var prima=0;
  pezzi.forEach(function(b,i){
    var a=x(prima)+(i?g/2:0),z=x(prima+b.v)-(i<pezzi.length-1?g/2:0),w=z-a,gr=el('g',{},svg),m=b.bordo?1:0;
    prima+=b.v;
    el('rect',{x:a+m,y:y0+m,width:w-2*m,height:hb-2*m,fill:b.fill,stroke:b.bordo||'none','stroke-width':b.bordo?2:0},gr);
    if(!i){
      tx(gr,a+8,y0+23,'Fuori Milano, aperti',{fill:'#fff','font-weight':600,'font-size':13});
      tx(gr,a+8,y0+43,mq(b.v),{fill:'#fff','font-weight':800,'font-size':16});
    }else{
      var riga=y0+hb+26+(i-1)*48,cx=a+w/2;
      el('rect',{x:0,y:riga-18,width:W,height:44,fill:'transparent'},gr);
      el('path',{d:'M'+cx+' '+(y0+hb+2)+'V'+riga+'H'+(cx-7),fill:'none',stroke:INK,'stroke-width':1},gr);
      halo(tx(gr,cx-11,riga+4,b.t,{'text-anchor':'end',fill:INK,'font-size':13}));
      halo(tx(gr,cx-11,riga+21,mq(b.v),{'text-anchor':'end','font-weight':800,fill:INK,'font-size':14}));
    }
    agganciaTip(gr,b.tip,[{v:mq(b.v),l:''},{v:num(100*b.v/M.mq_tot,1)+'%',l:'dell’elenco'}]);
  });
  $('t-quadro').textContent='Nell’elenco ci sono '+num(M.mq_tot)+' m²: quelli davvero aperti sono '+num(aperti);
  $('n-quadro').innerHTML='La barra intera è quello che è stato autorizzato. Blu e rosso sono aperti (<b>'+num(Math.round(100*aperti/M.mq_tot))+'%</b>), in giallo quello che non è mai stato aperto (<b>'+mq(M.mq_carta)+'</b>), in bianco quello su cui non sappiamo.';
  var righe=[['Fuori Milano','aperti'],['A Milano','aperti']];
  var som=function(mi,st){return S.filter(function(s){return s.milano===mi&&s.stato===st}).reduce(function(a,b){return a+b.mq},0)};
  tabella($('tab-quadro'),['Stato','Fuori Milano (m²)','A Milano (m²)','In tutto'],[['aperti','aperta'],['dubbi','dubbia'],['mai aperti','carta']].map(function(r){
    var a=som(false,r[1]),b=som(true,r[1]);return [r[0],num(a),num(b),num(a+b)]}).concat([['autorizzati',num(M.mq_tot-S.filter(function(s){return s.milano}).reduce(function(a,b){return a+b.mq},0)),num(S.filter(function(s){return s.milano}).reduce(function(a,b){return a+b.mq},0)),num(M.mq_tot)]]),[1,2,3]);
}

/* ---------- 6: le cinque che non ci sono ---------- */
function cinque(D){
  var L=D.strutture.filter(function(s){return s.stato==='carta'}),ul=$('l-cinque');
  L.forEach(function(s){
    var li=document.createElement('li'),testa=document.createElement('div');testa.className='testa';
    var h=document.createElement('h4');h.textContent=s.nome;
    var d=document.createElement('span');d.className='dove';d.textContent=s.comune+' · '+km(s.km)+' dal Duomo';h.appendChild(d);
    var m=document.createElement('span');m.className='mq';m.textContent=mq(s.mq);
    testa.appendChild(h);testa.appendChild(m);li.appendChild(testa);
    var p=document.createElement('p');p.textContent=s.nota;li.appendChild(p);
    var f=document.createElement('p');f.className='f';f.append('Da dove viene: ');
    s.fonti.forEach(function(z,i){if(i)f.append(' · ');var a=document.createElement('a');a.href=z[1];a.textContent=z[0];a.rel='noopener';f.appendChild(a)});
    li.appendChild(f);ul.appendChild(li);
  });
  $('t-cinque').textContent='Le cinque che non ci sono: '+num(D.meta.mq_carta)+' m² autorizzati e mai aperti';
}
})();
