(function(){
'use strict';
var DATA='data/';
var NS='http://www.w3.org/2000/svg';
function $(id){return document.getElementById(id)}
function el(t,a,p){var e=document.createElementNS(NS,t);for(var k in a)e.setAttribute(k,a[k]);if(p)p.appendChild(e);return e}
function tx(p,x,y,s,a){var e=el('text',Object.assign({x:x,y:y,'font-size':12,fill:'#3b414c'},a||{}),p);e.textContent=s;return e}
function halo(t){t.setAttribute('paint-order','stroke');t.setAttribute('stroke','#fff');t.setAttribute('stroke-width',3);t.setAttribute('stroke-linejoin','round');return t}
function fmt(v,d){d=d||0;var s=Math.abs(v).toFixed(d).split('.');s[0]=s[0].replace(/\B(?=(\d{3})+(?!\d))/g,'.');return (v<0&&Number(Math.abs(v).toFixed(d))!==0?'−':'')+s.join(',')}
function f0(v){return fmt(v,0)}
function f1(v){return fmt(v,1)}
function sg(v){return (v>0?'+':v<0?'−':'')+Math.abs(v)}
var INK='#0b0d12',INK2='#3b414c',MUT='#5f6673',GR='#e6e8ec',ASSE='#9aa1ad';
var ROSSO='#E30613',RISO='#1d64a8',RISO_L='#2a8fd6',VITE='#7B3FA0',ALTRI='#b7d3ee',VUOTO='#eceef1',GIALLO='#FFD500';

fetch(DATA+'agricola.json',{cache:'no-cache'}).then(function(r){if(!r.ok)throw new Error('dati');return r.json()}).then(function(D){
  try{pagina(D)}catch(e){console.error(e);$('hl').innerHTML='<p>Errore nella pagina: '+e.message+'</p>'}
}).catch(function(e){$('hl').innerHTML='<p>Dati non caricati: '+e.message+'</p>'});

function calcoli(D){
  var n=D.anni.length-1,C={};
  C.n=n;C.anno=D.anni[n];C.a0=D.anni[0];
  C.riso=D.riso_mi[n];C.vigna=D.vigna.m2;
  C.risoCm=D.riso_cm[n];C.viteCm=D.vite_cm[n];
  C.viteVar=Math.round(100*(D.vite_cm[n]/D.vite_cm[0]-1));
  C.risoVar=Math.round(100*(D.riso_cm[n]/D.riso_cm[0]-1));
  C.lista=D.comuni.lista;
  C.ordRiso=C.lista.filter(function(c){return c.r>0}).sort(function(a,b){return b.r-a.r});
  C.ordVite=C.lista.filter(function(c){return c.v>0||c.n==='Milano'}).sort(function(a,b){return b.v-a.v});
  C.posto=D.comuni.posto_milano;C.conRiso=D.comuni.con_riso;
  C.sc=C.lista.filter(function(c){return c.n==='San Colombano al Lambro'})[0];
  C.scQuota=Math.round(100*C.sc.v/C.viteCm);
  var I=D.istat,k=I.anni.length-1;
  C.I=I;C.k=k;C.k24=I.anni.indexOf(2024);C.k23=I.anni.indexOf(2023);
  C.var24=Math.round(100*(I.uva_q[C.k24]/I.uva_q[C.k23]-1));
  return C;
}

function pagina(D){
  var C=calcoli(D);
  var carte=[
    {c:ROSSO,h:'campi',n:f0(C.riso)+'<small>ha</small>',p:'di <b>riso</b> coltivati dentro il comune di Milano nel '+C.anno+'.'},
    {c:ROSSO,h:'citta',n:f0(C.vigna)+'<small>m²</small>',p:'di <b>vigna</b> dichiarata dentro il comune: '+D.vigna.particelle+' piccole particelle vicine.',v:'il riquadro'},
    {c:ROSSO,h:'comuni',n:C.posto+'°',p:'il posto di Milano tra i '+C.conRiso+' comuni del riso della città metropolitana.'},
    {c:VITE,h:'vigne',n:C.scQuota+'<small>%</small>',p:'delle vigne della città metropolitana sta a <b>San Colombano al Lambro</b>.'},
    {c:VITE,h:'tempo',n:sg(C.viteVar)+'<small>%</small>',p:'gli ettari di <b>vigna</b> nella città metropolitana dal '+C.a0+' al '+C.anno+'.'},
    {c:VITE,h:'vendemmia',n:sg(C.var24)+'<small>%</small>',p:'l’uva da vino raccolta nel <b>2024</b> rispetto al 2023.'}
  ];
  $('hl').innerHTML=carte.map(function(t){return '<a href="#'+t.h+'" style="--c:'+t.c+'"><b class="n">'+t.n+'</b><p>'+t.p+'</p><span class="vai">↓ '+(t.v||'il grafico')+'</span></a>'}).join('');
  grafCampi(D,C);grafMappa(D,C);grafBarre(D,C);grafVigne(D,C);grafTempo(D,C);grafVendemmia(D,C);grafVino(D,C);riquadro(D,C);
}

/* ---------- 1: i campi ---------- */
function grafCampi(D,C){
  var M=D.mappa,svg=$('g-campi'),W=343,H=Math.round(M.H/10);
  svg.setAttribute('viewBox','0 0 '+W+' '+H);
  var g=el('g',{},svg);
  el('path',{d:M.confine,fill:'#f0f1f4'},g);
  var campi=M.campi,forme=campi.map(function(c,i){return el('path',{d:c[5],fill:c[0]===0?RISO:ALTRI,'data-i':i},g)});
  el('path',{d:M.confine,fill:'none',stroke:ROSSO,'stroke-width':1.5,'vector-effect':'non-scaling-stroke','pointer-events':'none'},g);
  var scelto=el('path',{d:'',fill:'none',stroke:INK,'stroke-width':2.2,'vector-effect':'non-scaling-stroke','pointer-events':'none'},g);
  var et=el('g',{'pointer-events':'none'},svg);
  var vista=[0,0,M.W,M.H];
  function P(x,y){return [(x-vista[0])*W/vista[2],(y-vista[1])*W/vista[2]]}
  function disegna(z){
    vista=z==='tutta'?[0,0,M.W,M.H]:M.zoom[z];
    var s=W/vista[2];
    g.setAttribute('transform','scale('+s+') translate('+(-vista[0])+','+(-vista[1])+')');
    et.replaceChildren();
    function dentro(p){return p[0]>8&&p[0]<W-8&&p[1]>8&&p[1]<H-8}
    var du=P(M.duomo[0],M.duomo[1]);
    if(dentro(du)){el('circle',{cx:du[0],cy:du[1],r:3,fill:INK},et);halo(tx(et,du[0]+6,du[1]+4,'Duomo',{fill:INK,'font-weight':700}))}
    var v=P(D.vigna.x,D.vigna.y);
    if(dentro(v)){
      el('circle',{cx:v[0],cy:v[1],r:9,fill:'none',stroke:'#fff','stroke-width':5},et);
      el('circle',{cx:v[0],cy:v[1],r:9,fill:'none',stroke:VITE,'stroke-width':2.5},et);
      var destra=v[0]<W-130;
      halo(tx(et,destra?v[0]+14:v[0]-14,v[1]+4,'la vigna: '+f0(C.vigna)+' m²',{fill:INK,'font-weight':700,'text-anchor':destra?'start':'end'}));
    }
  }
  function mostra(i,e){
    var c=campi[i],nome=D.gruppi[c[0]];
    scelto.setAttribute('d',c[5]);
    $('scheda-campo').innerHTML='<b>'+nome.charAt(0).toUpperCase()+nome.slice(1)+': '+(c[1]<0.01?'meno di 0,01':fmt(c[1],2))+' ettari</b>coltura principale di questa particella nel '+C.anno+', quartiere '+D.quartieri[c[2]]+'.';
  }
  function tocco(e){
    var i=e.target.getAttribute&&e.target.getAttribute('data-i');
    if(i==null){
      var r=svg.getBoundingClientRect(),x=(e.clientX-r.left)*W/r.width,y=(e.clientY-r.top)*W/r.width,min=196;
      campi.forEach(function(c,k){var p=P(c[3],c[4]),d=(p[0]-x)*(p[0]-x)+(p[1]-y)*(p[1]-y);if(d<min){min=d;i=k}});
    }
    if(i!=null)mostra(+i,e);
  }
  svg.addEventListener('click',tocco);
  svg.addEventListener('pointermove',function(e){if(e.pointerType==='mouse')tocco(e)});
  var bt=$('z-campi').querySelectorAll('button');
  bt.forEach(function(b){b.addEventListener('click',function(){
    bt.forEach(function(x){x.setAttribute('aria-pressed',x===b?'true':'false')});disegna(b.dataset.z)})});
  disegna('tutta');
  $('t-campi').textContent='Dentro Milano '+f0(C.riso)+' ettari di riso e '+f0(C.vigna)+' metri quadri di vigna';
  tabella($('tab-campi'),['Coltura nel comune, '+C.anno,'Ettari'],D.colture_mi.map(function(c){var s=c[0];return [s.charAt(0).toUpperCase()+s.slice(1),f1(c[1])]}));
  tabella($('tab-quartieri'),['Riso per quartiere, '+C.anno,'Ettari'],D.riso_quartieri.map(function(q){return [q[0],f1(q[1])]}));
  $('tab-quartieri').querySelector('summary').textContent='Tabella: il riso quartiere per quartiere';
  var q=D.riso_quartieri;
  var secondo=D.colture_mi.slice(1).sort(function(a,b){return b[1]-a[1]})[0];
  $('n-campi').innerHTML='Il riso è la coltura più estesa della città: copre circa il <b>'+fmt(100*C.riso/D.meta.milano_ha,0)+'%</b> di tutto il comune, davanti a '+secondo[0]+' ('+f0(secondo[1])+' ettari). Per ogni metro quadro di vigna ce ne sono circa <b>'+f0(Math.round(C.riso*1e4/C.vigna/1000)*1000)+'</b> di risaia. Il quartiere con più riso è '+q[0][0]+' ('+f0(q[0][1])+' ettari).';
}

/* ---------- 2a: la mappa dei comuni ---------- */
var CLASSI=[[0,0,VUOTO,'niente riso'],[0,5,'#cfe2f3','fino al 5%'],[5,15,'#8fbbe3','5-15%'],[15,30,'#4f93cf','15-30%'],[30,101,'#1d64a8','oltre il 30%']];
function classe(c){if(!c.r)return 0;var q=100*c.r/c.a;for(var i=1;i<CLASSI.length;i++)if(q<CLASSI[i][1])return i;return 4}
function grafMappa(D,C){
  var svg=$('g-mappa'),W=343,H=Math.round(D.comuni.H/10);
  svg.setAttribute('viewBox','0 0 '+W+' '+H);
  var g=el('g',{transform:'scale(.1)'},svg),conta=[0,0,0,0,0],mi;
  C.lista.forEach(function(c){
    var k=classe(c);conta[k]++;
    var p=el('path',{d:c.d,fill:CLASSI[k][2],stroke:'#fff','stroke-width':.7,'vector-effect':'non-scaling-stroke'},g);
    if(c.n==='Milano')mi=c;
    var pos=c.r?C.ordRiso.indexOf(c)+1:0;
    var righe=[{c:CLASSI[k][2],v:c.r?f0(c.r)+' ettari':'niente',l:'di riso nel '+C.anno}];
    if(c.r)righe.push({v:f1(100*c.r/c.a)+'%',l:'del territorio'},{v:pos+'°',l:'su '+C.conRiso+' per ettari'});
    agganciaTip(p,c.n,righe);
  });
  el('path',{d:mi.d,fill:'none',stroke:ROSSO,'stroke-width':2,'vector-effect':'non-scaling-stroke','pointer-events':'none'},g);
  var top=C.lista.filter(function(c){return c.r>0}).sort(function(a,b){return b.r/b.a-a.r/a.a})[0];
  function nome(c,dx,dy,anc,testo){halo(tx(svg,c.x/10+dx,c.y/10+dy,testo||c.n,{fill:INK,'font-weight':700,'text-anchor':anc,'pointer-events':'none'}))}
  nome(mi,0,4,'middle');
  nome(top,0,4,'middle');
  halo(tx(svg,Math.min(W-2,C.sc.x/10+12),C.sc.y/10-14,'San Colombano al Lambro',{fill:INK,'font-weight':700,'text-anchor':'end','pointer-events':'none'}));
  $('k-mappa').innerHTML=CLASSI.map(function(c,i){return '<span><i style="background:'+c[2]+(i<2?';outline:1px solid #9aa1ad':'')+'"></i>'+c[3]+' ('+conta[i]+')</span>'}).join('');
  $('t-mappa').textContent='Il riso sta a sud-ovest: a '+top.n+' copre il '+f0(100*top.r/top.a)+'% del territorio';
  var perQuota=C.ordRiso.slice().sort(function(a,b){return b.r/b.a-a.r/a.a});
  tabella($('tab-mappa'),['Comune','Ettari di riso','Quota del territorio'],perQuota.map(function(c){return [c.n,f0(c.r),f1(100*c.r/c.a)+'%']}));
}

/* ---------- 2b: la classifica ---------- */
function barra(x,y,w,h,r){r=Math.min(r,w);return 'M'+x+' '+y+'h'+(w-r)+'a'+r+' '+r+' 0 0 1 '+r+' '+r+'v'+(h-2*r)+'a'+r+' '+r+' 0 0 1 '+(-r)+' '+r+'h'+(r-w)+'z'}
function grafBarre(D,C){
  var V=C.ordRiso.slice(0,10),svg=$('g-barre'),W=343,L=136,R=62,RH=26,H=V.length*RH+4,max=V[0].r;
  svg.setAttribute('viewBox','0 0 '+W+' '+H);
  V.forEach(function(c,i){
    var y=2+i*RH,mi=c.n==='Milano',w=c.r/max*(W-L-R),g=el('g',{},svg);
    el('rect',{x:0,y:y,width:W,height:RH,fill:'transparent'},g);
    tx(g,L-8,y+17,c.n,{'text-anchor':'end',fill:mi?ROSSO:INK,'font-weight':mi?800:400});
    el('path',{d:barra(L,y+5,w,16,4),fill:mi?ROSSO:RISO},g);
    tx(g,L+w+6,y+17,f0(c.r)+' ha',{fill:INK,'font-weight':700});
    agganciaTip(g,c.n,[{c:mi?ROSSO:RISO,v:f0(c.r)+' ettari',l:'di riso nel '+C.anno},{v:(i+1)+'°',l:'su '+C.conRiso},{v:f1(100*c.r/c.a)+'%',l:'del territorio'}]);
  });
  var mi=C.ordRiso[C.posto-1];
  $('t-barre').textContent='Milano è al '+C.posto+'° posto, con '+f0(mi.r)+' ettari: la prima è '+V[0].n+', con '+f0(V[0].r);
  $('n-barre').innerHTML='Milano è grande: il riso ne copre il '+f0(100*mi.r/mi.a)+'% del territorio, ma in ettari sono più di quelli di '+(C.conRiso-C.posto)+' dei '+C.conRiso+' comuni che lo coltivano. Nella città metropolitana il riso occupa '+f0(C.risoCm)+' ettari: di questi, il '+f0(100*C.riso/C.risoCm)+'% è dentro Milano.';
  tabella($('tab-barre'),['Posto e comune','Ettari di riso'],V.map(function(c,i){return [(i+1)+'. '+c.n,f0(c.r)]}));
}

/* ---------- 3: le vigne ---------- */
function ha(v){return v<1?fmt(v,2):f1(v)}
function grafVigne(D,C){
  var svg=$('g-vigne'),W=343,L=154,Rm=60,RH=30;
  var sc=C.sc,mi=C.lista.filter(function(c){return c.n==='Milano'})[0];
  var altri=C.lista.filter(function(c){return c.v>0&&c.n!==sc.n&&c.n!=='Milano'}).sort(function(a,b){return b.v-a.v});
  var primi=altri.slice(0,2),resto=altri.slice(2),vr=resto.reduce(function(s,c){return s+c.v},0);
  var voci=[{n:sc.n,v:sc.v}].concat(primi.map(function(c){return {n:c.n,v:c.v}}));
  voci.push({n:'altri '+resto.length+' comuni',v:vr,t:'Altri '+resto.length+' comuni insieme'});
  voci.push({n:'Milano',v:mi.v,mi:true});
  voci.sort(function(a,b){return b.v-a.v});
  svg.setAttribute('viewBox','0 0 '+W+' '+(voci.length*RH+4));
  el('line',{x1:L,x2:L,y1:2,y2:voci.length*RH+2,stroke:ASSE},svg);
  voci.forEach(function(o,i){
    var y=2+i*RH,w=Math.max(1,o.v/sc.v*(W-L-Rm)),col=o.mi?ROSSO:VITE,g=el('g',{},svg);
    el('rect',{x:0,y:y,width:W,height:RH,fill:'transparent'},g);
    tx(g,L-8,y+19,o.n,{'text-anchor':'end',fill:o.mi?ROSSO:INK,'font-weight':o.mi?800:400});
    el('path',{d:barra(L,y+7,w,16,4),fill:col},g);
    tx(g,L+w+6,y+19,ha(o.v)+' ha',{fill:INK,'font-weight':700});
    agganciaTip(g,o.t||o.n,[{c:col,v:ha(o.v)+' ettari',l:'di vite nel '+C.anno},{v:f1(100*o.v/C.viteCm)+'%',l:'della città metropolitana'}]);
  });
  $('t-vigne').textContent=C.scQuota+' ettari di vigna su 100 stanno a San Colombano al Lambro';
  tabella($('tab-vigne'),['Comune','Ettari di vite, '+C.anno],C.ordVite.map(function(c){return [c.n,c.v<0.005?'meno di 0,01':ha(c.v)]}));
}

/* ---------- 4: nel tempo ---------- */
function grafTempo(D,C){
  var svg=$('g-tempo'),W=343,H=250,L=30,R=34,T=10,B=24,A=D.anni,n=A.length-1,lo=60,hi=130;
  svg.setAttribute('viewBox','0 0 '+W+' '+H);
  var X=function(i){return L+i/n*(W-L-R)},Y=function(v){return T+(hi-v)/(hi-lo)*(H-T-B)};
  for(var v=lo;v<=hi;v+=10){if(v===130||v===70||v===90||v===110)continue;el('line',{x1:L,x2:W-R,y1:Y(v),y2:Y(v),stroke:v===100?ASSE:GR},svg);tx(svg,L-5,Y(v)+4,v,{'text-anchor':'end',fill:MUT})}
  [0,3,6,9,12].forEach(function(i){tx(svg,X(i),H-6,A[i],{'text-anchor':'middle',fill:MUT})});
  var S=[[D.riso_cm,RISO_L],[D.riso_mi,ROSSO],[D.vite_cm,VITE]];
  S.forEach(function(s){
    var ind=s[0].map(function(x){return 100*x/s[0][0]});
    el('path',{d:ind.map(function(x,i){return (i?'L':'M')+X(i).toFixed(1)+' '+Y(x).toFixed(1)}).join(''),fill:'none',stroke:s[1],'stroke-width':2,'stroke-linejoin':'round','stroke-linecap':'round'},svg);
    el('circle',{cx:X(n),cy:Y(ind[n]),r:4,fill:s[1],stroke:'#fff','stroke-width':2},svg);
    tx(svg,X(n)+8,Y(ind[n])+4,f0(ind[n]),{fill:INK,'font-weight':700,'font-size':13});
  });
  var cur=el('line',{x1:0,x2:0,y1:T,y2:H-B,stroke:INK,'stroke-width':1,opacity:0},svg);
  var hit=el('rect',{x:L-8,y:T,width:W-L-R+16,height:H-T-B,fill:'transparent','class':'vicino'},svg);
  function su(e){
    var r=svg.getBoundingClientRect(),x=(e.clientX-r.left)*W/r.width;
    var i=Math.max(0,Math.min(n,Math.round((x-L)/(W-L-R)*n)));
    cur.setAttribute('x1',X(i));cur.setAttribute('x2',X(i));cur.setAttribute('opacity',.4);
    mostraTip(e.pageX,e.pageY,String(A[i]),[{c:RISO_L,v:f0(D.riso_cm[i])+' ha',l:'riso, città metropolitana'},{c:ROSSO,v:f0(D.riso_mi[i])+' ha',l:'riso dentro Milano'},{c:VITE,v:f0(D.vite_cm[i])+' ha',l:'vigne, città metropolitana'}]);
  }
  hit.addEventListener('pointermove',su);hit.addEventListener('pointerdown',su);
  hit.addEventListener('pointerleave',function(e){if(e.pointerType!=='mouse')return;cur.setAttribute('opacity',0);nascondiTip()});
  $('t-tempo').textContent='Dal '+C.a0+' le vigne hanno perso il '+Math.abs(C.viteVar)+'%; il riso va su e giù';
  var mn=Math.min.apply(null,D.riso_cm),mx=Math.max.apply(null,D.riso_cm),I=C.I;
  $('n-tempo').innerHTML='Le vigne della città metropolitana passano da '+f0(D.vite_cm[0])+' a '+f0(C.viteCm)+' ettari. Il riso invece oscilla tra '+f0(mn)+' e '+f0(mx)+' ettari, e dentro Milano tra '+f0(Math.min.apply(null,D.riso_mi))+' e '+f0(Math.max.apply(null,D.riso_mi))+'. Il '+sg(C.risoVar)+'% rispetto al '+C.a0+' non è una crescita stabile: il '+C.a0+' era un anno basso. Le stime ISTAT, che partono dal '+I.anni[0]+', vedono il riso della provincia passare da '+f0(I.riso_ha[0])+' a '+f0(I.riso_ha[C.k])+' ettari, cioè in calo.';
  tabella($('tab-tempo'),['Anno','Riso città metr. (ha)','Riso Milano (ha)','Vigne città metr. (ha)'],A.map(function(a,i){return [String(a),f0(D.riso_cm[i]),f0(D.riso_mi[i]),f1(D.vite_cm[i])]}));
}

/* ---------- 5: la vendemmia ---------- */
function grafVendemmia(D,C){
  var I=C.I,svg=$('g-vendemmia'),W=343,H=250,L=44,R=4,T=34,B=24,n=I.anni.length,max=25000;
  svg.setAttribute('viewBox','0 0 '+W+' '+H);
  var Y=function(v){return T+(1-v/max)*(H-T-B)},bw=(W-L-R)/n;
  [0,5000,10000,15000,20000,25000].forEach(function(v){el('line',{x1:L,x2:W-R,y1:Y(v),y2:Y(v),stroke:v?GR:ASSE},svg);tx(svg,L-5,Y(v)+4,f0(v),{'text-anchor':'end',fill:MUT})});
  I.anni.forEach(function(a,i){
    var x=L+i*bw+1,w=bw-2,q=I.uva_q[i],y=Y(q),h=Y(0)-y,r=Math.min(4,w/2,h),g=el('g',{},svg);
    el('rect',{x:L+i*bw,y:T,width:bw,height:H-T-B,fill:'transparent'},g);
    el('path',{d:'M'+x+' '+Y(0)+'v'+(-(h-r))+'a'+r+' '+r+' 0 0 1 '+r+' '+(-r)+'h'+(w-2*r)+'a'+r+' '+r+' 0 0 1 '+r+' '+r+'v'+(h-r)+'z',fill:a===2024?GIALLO:VITE,stroke:a===2024?INK:'none','stroke-width':1},g);
    var righe=[{c:a===2024?GIALLO:VITE,v:f0(q)+' quintali',l:'di uva da vino'},{v:f0(I.uva_ha[i])+' ettari',l:'di vigna'}];
    if(I.vino_hl[i]!=null)righe.push({v:f0(I.vino_hl[i])+' ettolitri',l:'di vino'});
    agganciaTip(g,'Vendemmia '+a,righe);
    if(a===2010||a===2015||a===2020||a===2025)tx(svg,x+w/2,H-6,a,{'text-anchor':'middle',fill:MUT});
  });
  var x0=L+bw/2,x4=L+C.k24*bw+bw/2;
  halo(tx(svg,L+2,Y(I.uva_q[0])-6,f0(I.uva_q[0]),{fill:INK,'font-weight':700}));
  el('line',{x1:x4,x2:x4,y1:28,y2:Y(I.uva_q[C.k24])-3,stroke:INK2},svg);
  tx(svg,W-R,11,'2024: '+f0(I.uva_q[C.k24])+' quintali',{'text-anchor':'end',fill:INK,'font-weight':800});
  tx(svg,W-R,25,sg(C.var24)+'% sul 2023',{'text-anchor':'end',fill:INK2});
  halo(tx(svg,W-R,Y(I.uva_q[C.k])-6,f0(I.uva_q[C.k]),{'text-anchor':'end',fill:INK,'font-weight':700}));
  $('t-vendemmia').textContent='Nel 2024 la vendemmia è crollata del '+Math.abs(C.var24)+'%; nel 2025 è risalita';
  $('n-vendemmia').innerHTML='Nel 2025 si sono raccolti <b>'+f0(I.uva_q[C.k])+' quintali</b>: più del doppio del 2024, ma ancora meno dei '+f0(I.uva_q[C.k23])+' del 2023. La vigna in provincia è scesa da '+f0(I.uva_ha[0])+' ettari nel 2010 a '+f0(I.uva_ha[C.k])+' nel 2025.';
  tabella($('tab-vendemmia'),['Anno','Ettari di vigna','Quintali di uva'],I.anni.map(function(a,i){return [String(a),f0(I.uva_ha[i]),f0(I.uva_q[i])]}));
}

/* ---------- 6: che vino ---------- */
function grafVino(D,C){
  var I=C.I,k=C.k,tot=I.vino_hl[k],dop=I.dop_hl[k],igp=I.igp_hl[k],altro=tot-dop-igp;
  var parti=[['DOP',dop,'#5b2a78','#fff','DOP, denominazione di origine'],['IGP',igp,'#a974c4',INK,'IGP, indicazione geografica'],['',altro,'#c3c8d0',INK,'senza denominazione']];
  var svg=$('g-vino'),W=343,H=80;
  svg.setAttribute('viewBox','0 0 '+W+' '+H);
  var x=0;
  parti.forEach(function(p,i){
    var w=p[1]/tot*W,q=Math.round(100*p[1]/tot),g=el('g',{},svg);
    el('rect',{x:x+(i?1:0),y:0,width:w-(i&&i<2?2:1),height:58,fill:p[2]},g);
    if(p[0]){tx(g,x+9,24,p[0],{fill:p[3],'font-size':15,'font-weight':700});tx(g,x+9,46,q+'%',{fill:p[3],'font-size':18,'font-weight':800})}
    else{tx(g,x+w/2,35,q+'%',{fill:p[3],'font-weight':800,'text-anchor':'middle','font-size':13});tx(g,W,73,'senza denominazione',{'text-anchor':'end',fill:INK2})}
    agganciaTip(g,p[4],[{c:p[2],v:f0(p[1])+' ettolitri',l:'nel '+I.anni[k]},{v:q+'%',l:'del vino della provincia'}]);
    x+=w;
  });
  $('k-vino').innerHTML=parti.map(function(p){return '<span><i style="background:'+p[2]+'"></i>'+p[4]+': '+f0(p[1])+' hl</span>'}).join('');
  $('t-vino').textContent='Del vino del '+I.anni[k]+', '+Math.round(100*igp/tot)+' litri su 100 sono IGP e '+Math.round(100*dop/tot)+' DOP';
  $('s-vino').textContent='In tutto '+f0(tot)+' ettolitri di vino, circa '+f0(Math.round(tot*100/0.75/1000)*1000)+' bottiglie da 0,75 litri.';
  var righe=[];
  I.anni.forEach(function(a,i){if(I.vino_hl[i]==null)return;righe.push([String(a),f0(I.dop_hl[i]),f0(I.igp_hl[i]),f0(I.vino_hl[i]-I.dop_hl[i]-I.igp_hl[i]),f0(I.vino_hl[i])])});
  tabella($('tab-vino'),['Anno (ettolitri)','DOP','IGP','Senza','Totale'],righe);
}

/* ---------- 7: il riquadro ---------- */
function riquadro(D,C){
  var V=D.vigna,anni=Object.keys(V.mensa);
  $('r-vigna').innerHTML='Nel '+C.anno+' le aziende agricole dichiarano dentro Milano <b>'+f0(V.m2)+' metri quadri di vite</b>: '+V.particelle+' particelle vicine, da '+V.min+' a '+V.max+' metri quadri l’una, nella periferia ovest, a circa '+f1(V.km_duomo)+' chilometri dal Duomo.'+(anni.length?' Dal '+anni[0]+' al '+anni[anni.length-1]+' risultavano anche '+f0(V.mensa[anni[0]])+' metri quadri di uva da tavola, in un altro posto; nel '+C.anno+' non ci sono più.':'');
}
})();
