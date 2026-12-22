(function(){
'use strict';
var DATA='data/';
var NS='http://www.w3.org/2000/svg';
function $(id){return document.getElementById(id)}
function el(t,a,p){var e=document.createElementNS(NS,t);for(var k in a)e.setAttribute(k,a[k]);if(p)p.appendChild(e);return e}
function tx(p,x,y,s,a){var e=el('text',Object.assign({x:x,y:y,'font-size':12,fill:'#3b414c'},a||{}),p);e.textContent=s;return e}
function halo(t){t.setAttribute('paint-order','stroke');t.setAttribute('stroke','#fff');t.setAttribute('stroke-width',3);t.setAttribute('stroke-linejoin','round');return t}
function f1(v){var s=(Math.round(Math.abs(v)*10)/10).toLocaleString('it-IT',{minimumFractionDigits:1,maximumFractionDigits:1});return (v<0&&s!=='0,0'?'−':'')+s}
function g1(v){return f1(v)+' °C'}
function sg1(v){var s=f1(v);return (v>0.049?'+':'')+s}
var BL5='#0b3a6f',BL4='#1d64a8',BL3='#4f93cf',BL2='#8fbbe3',INK='#0b0d12',INK2='#3b414c',MUT='#5f6673',GR='#e6e8ec',GRIG='#b8bec8',ORA='#F58220';
var GIORNI=['24 dic','25 dic','26 dic','27 dic','28 dic','29 dic','30 dic','31 dic','1 gen'];
var GLUNGHI=['vigilia (24/12)','Natale','Santo Stefano','27/12','28/12','29/12','30/12','31/12','Capodanno (1/1)'];
var MESI=['gennaio','febbraio','marzo','aprile','maggio','giugno','luglio','agosto','settembre','ottobre','novembre','dicembre'];

fetch(DATA+'natale.json',{cache:'no-cache'}).then(function(r){if(!r.ok)throw new Error('dati');return r.json()}).then(function(D){
  try{pagina(D)}catch(e){console.error(e);$('hl').innerHTML='<p>Errore nella pagina: '+e.message+'</p>'}
}).catch(function(e){$('hl').innerHTML='<p>Dati non caricati: '+e.message+'</p>'});

function med(t){return (t&&t[0]!=null&&t[1]!=null)?(t[0]+t[1])/2:null}
function avg(a){var s=0,n=0;a.forEach(function(v){if(v!=null){s+=v;n++}});return n?s/n:null}

/* ---------- calcoli ---------- */
function calcoli(D){
  var B=D.brera,a1=D.meta.brera_a;
  var N25=B.filter(function(b){return med(b.t[1])!=null}).map(function(b){return {a:b.a,mn:b.t[1][0],mx:b.t[1][1],m:med(b.t[1]),f:b.f}});
  var ord=N25.slice().sort(function(p,q){return p.m-q.m||p.a-q.a});
  // periodi di 30 anni all'indietro dall'ultimo anno
  var P=[],e=a1;
  while(e-29>=D.meta.brera_da){P.unshift({a0:e-29,a1:e});e-=30}
  if(e>=D.meta.brera_da)P.unshift({a0:D.meta.brera_da,a1:e});
  P.forEach(function(p){
    var xs=B.filter(function(b){return b.a>=p.a0&&b.a<=p.a1});
    p.n=xs.length;
    p.mn=avg(xs.map(function(b){return b.t[1]?b.t[1][0]:null}));
    p.mx=avg(xs.map(function(b){return b.t[1]?b.t[1][1]:null}));
    p.m=avg(xs.map(function(b){return med(b.t[1])}));
    p.gelo=[];
    for(var i=0;i<9;i++){
      var v=xs.map(function(b){return b.t[i]?b.t[i][0]:null}).filter(function(x){return x!=null});
      p.gelo.push({n:v.length,s:v.filter(function(x){return x<0}).length});
    }
    var s=0,n=0;for(var i2=1;i2<8;i2++){s+=p.gelo[i2].s;n+=p.gelo[i2].n}
    p.geloSett=100*s/n;
  });
  var primo=P.filter(function(p){return p.n>=30})[0],ult=P[P.length-1];
  var geloMax=P.slice().sort(function(p,q){return q.geloSett-p.geloSett})[0];
  // neve a Linate
  var NV=D.neve.filter(function(n){return n.l});
  var conDato=NV.filter(function(n){return n.l[1]!=null});
  var bianchi=conDato.filter(function(n){return n.l[1]>0});
  var nevicava=conDato.filter(function(n){return n.l[1]===2});
  var ultimoN=nevicava[nevicava.length-1];
  var dopo=conDato.filter(function(n){return n.a>ultimoN.a}).length;
  var settNeve=NV.filter(function(n){return n.l.indexOf(2)>=0});
  var ultimaSett=settNeve[settNeve.length-1];
  var malp=D.neve.filter(function(n){return n.m&&n.m[1]===2}).map(function(n){return n.a});
  return {N25:N25,ord:ord,P:P,primo:primo,ult:ult,geloMax:geloMax,NV:NV,conDato:conDato,bianchi:bianchi,nevicava:nevicava,ultimoN:ultimoN,dopo:dopo,settNeve:settNeve,ultimaSett:ultimaSett,malp:malp,a1:a1};
}
function elenco(a){return a.length<2?a.join(''):a.slice(0,-1).join(', ')+' e '+a[a.length-1]}

function pagina(D){
  var C=calcoli(D);
  var fr=C.ord[0],ca=C.ord[C.ord.length-1];
  var cm81=C.bianchi.filter(function(n){return n.l[1]===1});
  var diff=C.ult.m-C.primo.m;
  var cards=[
    {c:'var(--mi)',h:'t-neve',n:String(C.bianchi.length),p:'Natali bianchi a Linate su '+C.conDato.length+', dal 1951: nevicava nel '+elenco(C.nevicava.map(function(n){return n.a}))+(cm81.length?', nel '+elenco(cm81.map(function(n){return n.a}))+' c’era neve per terra.':'.')},
    {c:'var(--m2)',h:'t-neve',n:String(C.ultimoN.a),p:'l’ultima volta che ha nevicato a Natale: da allora <b>'+C.dopo+' Natali</b> di fila senza neve.'},
    {c:'var(--m3)',h:'t-strisce',n:f1(fr.m)+'<small>°C</small>',p:'la media del <b>Natale più freddo</b>, nel '+fr.a+': minima '+g1(fr.mn)+', massima '+g1(fr.mx)+'.'},
    {c:'var(--m4)',h:'t-strisce',n:f1(ca.m)+'<small>°C</small>',p:'la media del <b>Natale più caldo</b>, nel '+ca.a+': minima '+g1(ca.mn)+', massima '+g1(ca.mx)+'.'},
    {c:'var(--m5)',h:'t-trentenni',n:sg1(diff)+'<small>°C</small>',p:'il Natale di oggi ('+C.ult.a0+'-'+C.ult.a1+') rispetto a due secoli fa ('+C.primo.a0+'-'+C.primo.a1+'), in media.'},
    {c:'var(--ora)',h:'t-settimana',n:Math.round(C.ult.geloSett)+'<small>%</small>',p:'le notti sotto zero tra Natale e Capodanno negli ultimi trent’anni; nel '+C.geloMax.a0+'-'+C.geloMax.a1+' erano il '+Math.round(C.geloMax.geloSett)+'%.'}
  ];
  $('hl').innerHTML=cards.map(function(t){return '<a href="#'+t.h+'" style="--c:'+t.c+'"><b class="n">'+t.n+'</b><p>'+t.p+'</p><span class="vai">↓ il grafico</span></a>'}).join('');
  grafStrisce(D,C);grafTrentenni(D,C);grafSettimana(D,C);grafCielo();grafNeve(D,C);grafTuo(D,C);
}

/* ---------- 1: ogni Natale ---------- */
function classe(mn,mx){
  if(mx<0)return {c:BL5,n:'giorno di ghiaccio: massima sotto zero'};
  if(mx>=10)return {c:ORA,n:'mite: massima di 10 °C o più'};
  if(mn<0)return {c:BL3,n:'gelata: minima sotto zero'};
  return {c:GRIG,n:'senza gelo'};
}
function grafStrisce(D,C){
  var svg=$('g-strisce'),W=343,H=300,L=28,R=10,T=14,Bt=24;
  svg.setAttribute('viewBox','0 0 '+W+' '+H);
  var a0=D.meta.brera_da,a1=C.a1;
  var lo=Math.floor(Math.min.apply(null,C.N25.map(function(d){return d.mn}))/5)*5,hi=Math.ceil(Math.max.apply(null,C.N25.map(function(d){return d.mx}))+1);
  var X=function(a){return L+(a-a0)/(a1-a0)*(W-L-R)},Y=function(t){return T+(hi-t)/(hi-lo)*(H-T-Bt)};
  var g=el('g',{'aria-hidden':'true'},svg);
  for(var t=lo;t<=hi;t+=5){el('line',{x1:L,x2:W-R,y1:Y(t),y2:Y(t),stroke:t===0?'#9aa1ad':GR,'stroke-width':1},g);tx(g,L-4,Y(t)+4,(t<0?'−':'')+Math.abs(t),{'text-anchor':'end',fill:MUT,'font-size':12})}
  tx(g,L-4,Y(Math.floor(hi/5)*5)-12,'°C',{'text-anchor':'end',fill:MUT,'font-size':12});
  [1800,1850,1900,1950,2000].forEach(function(a){tx(g,X(a),H-6,a,{'text-anchor':'middle',fill:MUT})});
  var cont={};
  C.N25.forEach(function(d){var k=classe(d.mn,d.mx);cont[k.c]=(cont[k.c]||0)+1;
    el('line',{x1:X(d.a),x2:X(d.a),y1:Y(d.mn),y2:Y(d.mx),stroke:k.c,'stroke-width':1.3,'stroke-linecap':'round'},g)});
  // media di 30 Natali
  var byA={};C.N25.forEach(function(d){byA[d.a]=d});
  var pts=[];
  for(var a=a0+29;a<=a1;a++){var v=[];for(var b=a-29;b<=a;b++)if(byA[b])v.push(byA[b].m);if(v.length>=25)pts.push([a,avg(v)])}
  el('path',{d:'M'+pts.map(function(p){return X(p[0]).toFixed(1)+','+Y(p[1]).toFixed(1)}).join('L'),fill:'none',stroke:INK,'stroke-width':2,'stroke-linejoin':'round'},g);
  var ul=pts[pts.length-1];
  halo(tx(g,X(ul[0])-2,Y(ul[1])-8,g1(ul[1]),{'text-anchor':'end','font-weight':700,fill:INK}));
  var fr=C.ord[0],ca=C.ord[C.ord.length-1];
  el('circle',{cx:X(fr.a),cy:Y(fr.mn),r:3,fill:BL5},g);
  halo(tx(g,X(fr.a)+5,Y(fr.mn)+13,fr.a+': '+g1(fr.mn)+' / '+g1(fr.mx),{'font-weight':700,fill:INK}));
  el('circle',{cx:X(ca.a),cy:Y(ca.mx),r:3,fill:ORA},g);
  halo(tx(g,X(ca.a)-5,Y(ca.mx)-6,ca.a+': '+g1(ca.mn)+' / '+g1(ca.mx),{'text-anchor':'end','font-weight':700,fill:INK}));
  // chiave con i conteggi
  var CL=[[BL5,'giorno di ghiaccio'],[BL3,'gelata'],[GRIG,'senza gelo'],[ORA,'mite (massima 10 °C o più)']];
  $('k-strisce').innerHTML=CL.map(function(c){return '<span><i style="background:'+c[0]+'"></i>'+c[1]+' ('+(cont[c[0]]||0)+')</span>'}).join('')+'<span><i class="l" style="background:'+INK+'"></i>media di 30 Natali</span>';
  // tocco: anno più vicino
  var cur=el('line',{x1:0,x2:0,y1:T,y2:H-Bt,stroke:INK,'stroke-width':1,opacity:0},svg);
  var hit=el('rect',{x:L,y:0,width:W-L-R,height:H,fill:'transparent'},svg);
  hit.style.cursor='crosshair';
  function su(e){
    var r=svg.getBoundingClientRect(),x=(e.clientX-r.left)*W/r.width;
    var a=Math.round(a0+(x-L)/(W-L-R)*(a1-a0));a=Math.max(a0,Math.min(a1,a));
    var d=byA[a];if(!d)return;
    cur.setAttribute('x1',X(a));cur.setAttribute('x2',X(a));cur.setAttribute('opacity',.5);
    mostraTip(e.pageX,e.pageY,'25 dicembre '+a,[{c:classe(d.mn,d.mx).c,v:g1(d.mn),l:'minima'},{v:g1(d.mx),l:'massima'},{v:g1(d.m),l:'media del giorno'}]);
  }
  hit.addEventListener('pointermove',su);hit.addEventListener('pointerdown',su);
  hit.addEventListener('pointerleave',function(){cur.setAttribute('opacity',0);nascondiTip()});
  $('t-strisce').textContent='Il Natale più freddo è stato quello del '+fr.a+', con una media di '+g1(fr.m)+'; il più caldo quello del '+ca.a+', con '+g1(ca.m);
  var miti=C.N25.filter(function(d){return d.mx>=10}),mitiUlt=miti.filter(function(d){return d.a>=C.ult.a0});
  var ghi=C.N25.filter(function(d){return d.mx<0}),ghiUlt=ghi[ghi.length-1];
  var recMin=C.N25.slice().sort(function(p,q){return p.mn-q.mn})[0],recMax=C.N25.slice().sort(function(p,q){return q.mx-p.mx})[0];
  $('n-strisce').innerHTML='Dal '+a0+' i Natali miti, con la massima di almeno 10 °C, sono <b>'+miti.length+'</b>: <b>'+mitiUlt.length+'</b> negli ultimi trent’anni. Il Natale con la notte più fredda è del '+recMin.a+' (minima '+g1(recMin.mn)+'), quello con il pomeriggio più caldo del '+recMax.a+' (massima '+g1(recMax.mx)+'). L’ultimo Natale senza mai salire sopra zero è del '+ghiUlt.a+'.';
  tabella($('tab-strisce'),['Anno','Minima','Massima','Media'],C.N25.slice().reverse().map(function(d){return [String(d.a),g1(d.mn),g1(d.mx),g1(d.m)]}));
}

/* ---------- 2: per trent'anni ---------- */
function grafTrentenni(D,C){
  var svg=$('g-trentenni'),W=343,L=78,R=34,T=24,RH=32,P=C.P,H=T+P.length*RH+22;
  svg.setAttribute('viewBox','0 0 '+W+' '+H);
  var lo=Math.floor(Math.min.apply(null,P.map(function(p){return p.mn}))-2),hi=Math.ceil(Math.max.apply(null,P.map(function(p){return p.mx}))+1);
  var X=function(t){return L+(t-lo)/(hi-lo)*(W-L-R)};
  var g=el('g',{},svg);
  for(var t=Math.ceil(lo/2)*2;t<=hi;t+=2){el('line',{x1:X(t),x2:X(t),y1:T-6,y2:H-20,stroke:t===0?'#9aa1ad':GR,'stroke-width':1},g);tx(g,X(t),H-5,(t<0?'−':'')+Math.abs(t)+(t+2>hi?' °C':''),{'text-anchor':'middle',fill:MUT})}
  P.forEach(function(p,i){
    var y=T+i*RH+RH/2,ul=i===P.length-1;
    var r=el('g',{},g);
    el('rect',{x:0,y:y-RH/2,width:W,height:RH,fill:'transparent'},r);
    tx(r,0,y+4,p.a0+'-'+p.a1,{'font-weight':ul?800:600,fill:INK,'font-size':13});
    el('line',{x1:X(p.mn),x2:X(p.mx),y1:y,y2:y,stroke:'#c9ced6','stroke-width':3,'stroke-linecap':'round'},r);
    el('circle',{cx:X(p.mn),cy:y,r:5.5,fill:BL4,stroke:'#fff','stroke-width':2},r);
    el('circle',{cx:X(p.mx),cy:y,r:5.5,fill:ORA,stroke:'#fff','stroke-width':2},r);
    halo(tx(r,X(p.mn)-9,y+4,f1(p.mn),{'text-anchor':'end',fill:INK2,'font-weight':ul?800:400}));
    halo(tx(r,X(p.mx)+9,y+4,f1(p.mx),{fill:INK2,'font-weight':ul?800:400}));
    agganciaTip(r,'25 dicembre, '+p.a0+'-'+p.a1+' ('+p.n+' anni)',[{c:BL4,v:g1(p.mn),l:'minima media'},{c:ORA,v:g1(p.mx),l:'massima media'},{v:g1(p.m),l:'media del giorno'}]);
  });
  $('t-trentenni').textContent='Oggi a Natale la massima è in media di '+g1(C.ult.mx)+': due secoli fa era di '+g1(C.primo.mx);
  var fredd=P.slice().sort(function(p,q){return p.m-q.m})[0],prec=P[P.length-2];
  $('n-trentenni').innerHTML='Negli ultimi trent’anni ('+C.ult.a0+'-'+C.ult.a1+') la media del giorno di Natale è <b>'+g1(C.ult.m)+'</b>: '+sg1(C.ult.m-C.primo.m)+' °C rispetto al '+C.primo.a0+'-'+C.primo.a1+' e '+sg1(C.ult.m-prec.m)+' °C rispetto ai trent’anni prima. I Natali più freddi sono stati quelli del '+fredd.a0+'-'+fredd.a1+' (media '+g1(fredd.m)+').'+((C.ult.mx-C.primo.mx)>2*(C.ult.mn-C.primo.mn)?' Sale soprattutto la massima, la temperatura del pomeriggio: '+sg1(C.ult.mx-C.primo.mx)+' °C; la minima della notte '+sg1(C.ult.mn-C.primo.mn)+' °C.':'');
  tabella($('tab-trentenni'),['Anni','Minima media','Massima media','Media','Differenza dal '+C.primo.a0+'-'+C.primo.a1],P.map(function(p){return [p.a0+'-'+p.a1,g1(p.mn),g1(p.mx),g1(p.m),sg1(p.m-C.primo.m)+' °C']}));
}

/* ---------- 3: la settimana ---------- */
var RAMPA=[[0,20,'#cfe2f3',INK],[20,40,BL2,INK],[40,60,BL3,'#fff'],[60,80,BL4,'#fff'],[80,101,BL5,'#fff']];
function rampa(v){for(var i=0;i<RAMPA.length;i++)if(v>=RAMPA[i][0]&&v<RAMPA[i][1])return RAMPA[i];return RAMPA[RAMPA.length-1]}
function grafSettimana(D,C){
  var svg=$('g-settimana'),W=343,L=78,T=34,P=C.P,CW=(W-L)/9,RH=27,H=T+P.length*RH+2;
  svg.setAttribute('viewBox','0 0 '+W+' '+H);
  var g=el('g',{},svg);
  GIORNI.forEach(function(d,i){
    var x=L+i*CW+CW/2,p=d.split(' ');
    tx(g,x,13,p[0],{'text-anchor':'middle',fill:INK,'font-weight':i===1?800:600,'font-size':13});
    tx(g,x,27,p[1],{'text-anchor':'middle',fill:MUT});
  });
  var cont=RAMPA.map(function(){return 0});
  P.forEach(function(p,j){
    var y=T+j*RH;
    tx(g,0,y+RH/2+4,p.a0+'-'+p.a1,{'font-weight':j===P.length-1?800:600,fill:INK,'font-size':13});
    p.gelo.forEach(function(q,i){
      var v=100*q.s/q.n,r=rampa(v);cont[RAMPA.indexOf(r)]++;
      var c=el('g',{},g);
      el('rect',{x:L+i*CW+1,y:y+1,width:CW-2,height:RH-2,fill:r[2],rx:2},c);
      tx(c,L+i*CW+CW/2,y+RH/2+4,Math.round(v),{'text-anchor':'middle',fill:r[3],'font-weight':600,'font-size':12});
      agganciaTip(c,GLUNGHI[i]+', '+p.a0+'-'+p.a1,[{c:r[2],v:Math.round(v)+'%',l:'notti sotto zero'},{v:q.s+' su '+q.n,l:'anni'}]);
    });
  });
  $('k-settimana').innerHTML=RAMPA.map(function(r,i){if(!cont[i])return '';return '<span><i style="background:'+r[2]+'"></i>'+(i===0?'meno del '+r[1]+'%':i===RAMPA.length-1?r[0]+'% o più':r[0]+'-'+r[1]+'%')+' ('+cont[i]+')</span>'}).join('');
  $('t-settimana').textContent='Negli ultimi trent’anni gela il '+Math.round(C.ult.geloSett)+'% delle notti tra Natale e Capodanno; nel '+C.geloMax.a0+'-'+C.geloMax.a1+' il '+Math.round(C.geloMax.geloSett)+'%';
  var u=C.ult,i25=u.gelo[1],i1=u.gelo[8];
  $('n-settimana').innerHTML='Negli ultimi trent’anni a Natale la minima è scesa sotto zero <b>'+i25.s+' volte su '+i25.n+'</b>, a Capodanno <b>'+i1.s+' su '+i1.n+'</b>. Il numero in ogni casella è la percentuale. Il periodo più freddo della serie è il '+C.geloMax.a0+'-'+C.geloMax.a1+'.';
  tabella($('tab-settimana'),['Anni'].concat(GIORNI),P.map(function(p){return [p.a0+'-'+p.a1].concat(p.gelo.map(function(q){return Math.round(100*q.s/q.n)+'%'}))}));
}

/* ---------- 3b: il cielo delle feste ---------- */
var CIELO=/*CIELO*/null;
function grafCielo(){
  if(!CIELO)return;
  var svg=$('g-cielo'),A=CIELO.anni,W=343,L=38,CW=(W-L-2)/9,T=36,RP=12,H=T+A.length*RP+40;
  svg.setAttribute('viewBox','0 0 '+W+' '+H);
  var SOLE='#FFD500',VARI='#dfe2e8',GRIGIO='#4a505c';
  function cl(q){return q<0?{n:'senza misura',c:'#fff'}:q>=CIELO.soglie.sereno?{n:'sereno',c:SOLE}:q<CIELO.soglie.grigio?{n:'grigio',c:GRIGIO}:{n:'variabile',c:VARI}}
  var g=el('g',{},svg);
  GIORNI.forEach(function(d,i){var p=d.split(' ');
    tx(g,L+i*CW+CW/2,28,p[0],{'text-anchor':'middle',fill:INK,'font-weight':i===1?800:600,'font-size':i===1?13:12})});
  tx(g,L+4*CW,12,'dicembre',{'text-anchor':'middle',fill:MUT});
  tx(g,L+8.5*CW,12,'gen',{'text-anchor':'middle',fill:MUT});
  el('line',{x1:L+2,x2:L+8*CW-3,y1:16,y2:16,stroke:'#c9ced6'},g);
  var tot=0,gr=0,se=0,per=[0,0,0,0,0,0,0,0,0];
  A.forEach(function(r,j){
    var a=r[0],y=T+j*RP,riga=el('g',{},svg),righe=[];
    el('rect',{x:L,y:y,width:9*CW,height:RP,fill:'transparent'},riga);
    if(j===0||a%5===0&&j>2&&j<A.length-3||j===A.length-1)tx(riga,0,y+10,a,{fill:MUT});
    r[1].forEach(function(q,i){
      var k=cl(q);
      el('rect',{x:L+i*CW+1,y:y+1,width:CW-2,height:RP-2,fill:k.c,stroke:q<0?GR:'none'},riga);
      if(q>=0){tot++;if(k.n==='grigio'){gr++;per[i]++}if(k.n==='sereno')se++}
      righe.push({c:k.c,v:GIORNI[i],l:q<0?'senza misura':k.n+', '+q+'% della luce'});
    });
    agganciaTip(riga,'Dalla vigilia di Natale '+a+' a Capodanno '+(a+1),righe);
  });
  var yb=T+A.length*RP+6;
  tx(g,0,yb+12,'grigi',{fill:MUT});
  per.forEach(function(n,i){tx(g,L+i*CW+CW/2,yb+12,n,{'text-anchor':'middle',fill:INK,'font-weight':800,'font-size':i===1?13:12})});
  tx(g,L+4.5*CW,yb+29,'volte grigio su '+A.length+' anni',{'text-anchor':'middle',fill:MUT});
  $('t-cielo').textContent='Tra la vigilia e Capodanno, su cento giorni '+Math.round(100*gr/tot)+' sono grigi e '+Math.round(100*se/tot)+' sereni';
  var im=per.indexOf(Math.min.apply(null,per));
  var na=A.map(function(r){return r[1][1]}),ng=na.filter(function(q){return q>=0&&q<CIELO.soglie.grigio}).length,ns=na.filter(function(q){return q>=CIELO.soglie.sereno}).length;
  $('n-cielo').innerHTML='Il giorno di Natale il cielo è stato grigio <b>'+ng+' volte su '+na.length+'</b>, sereno '+ns+'. La data con meno giorni grigi è '+(im===8?'il 1° gennaio':'il '+(24+im)+' dicembre')+': '+per[im]+' in '+A.length+' anni.';
  tabella($('tab-cielo'),['Anno'].concat(GIORNI),A.slice().reverse().map(function(r){return [String(r[0])].concat(r[1].map(function(q){return q<0?'–':cl(q).n==='variabile'?'var.':cl(q).n}))}));
}

/* ---------- 4: la neve ---------- */
function grafNeve(D,C){
  var svg=$('g-neve'),W=343,L=36,CW=19,RP=6.6,T=34,N=D.neve,H=T+N.length*RP+6,GX=L+9*CW;
  svg.setAttribute('viewBox','0 0 '+W+' '+H);
  var g=el('g',{},svg);
  el('rect',{x:L+CW,y:T-4,width:CW,height:N.length*RP+6,fill:'#e8f0f9'},g);
  GIORNI.forEach(function(d,i){var p=d.split(' ');
    tx(g,L+i*CW+CW/2,27,p[0],{'text-anchor':'middle',fill:INK,'font-weight':i===1?800:600,'font-size':i===1?13:12})});
  tx(g,L+4*CW,11,'dicembre',{'text-anchor':'middle',fill:MUT,'font-size':12});
  tx(g,L+8.5*CW,11,'gen',{'text-anchor':'middle',fill:MUT,'font-size':12});
  el('line',{x1:L+2,x2:L+8*CW-3,y1:15,y2:15,stroke:'#c9ced6','stroke-width':1},g);
  // quali anni annotare
  var ann=[],prec=-99;
  N.forEach(function(n,j){
    if(!n.l)return;
    var cad=n.l.filter(function(c){return c===2}).length,ter=n.l.filter(function(c){return c===1}).length;
    var t=null;
    if(n.l[1]===2)t='neve a Natale';
    else if(n.l[1]===1)t=(n.lcm&&n.lcm[1]?n.lcm[1]+' cm':'neve')+' a terra';
    else if(n===C.ultimaSett&&cad)t='neve '+cad+' giorni';
    else if(cad>=5)t='neve '+cad+' giorni';
    if(t&&j-prec>=3){ann.push([j,n.a+': '+t]);prec=j}
  });
  N.forEach(function(n,j){
    var y=T+j*RP+RP/2;
    if(n.a%10===0||j===0)tx(g,0,y+4,n.a,{fill:MUT,'font-size':12});
    var r=el('g',{},g);
    el('rect',{x:L,y:y-RP/2,width:9*CW,height:RP,fill:'transparent'},r);
    var righe=[];
    if(!n.l){righe.push({v:'dati scarsi',l:'in tutta la settimana'})}
    else{
      n.l.forEach(function(c,i){
        var x=L+i*CW+CW/2;
        if(c===2)el('circle',{cx:x,cy:y,r:3.1,fill:BL4},r);
        else if(c===1)el('circle',{cx:x,cy:y,r:2.4,fill:'#fff',stroke:BL3,'stroke-width':1.5},r);
        else if(c===0)el('circle',{cx:x,cy:y,r:1.1,fill:'#c9ced6'},r);
      });
      var cad=[],ter=[],man=[];
      n.l.forEach(function(c,i){if(c===2)cad.push(GIORNI[i]);else if(c===1)ter.push(GIORNI[i]+(n.lcm&&n.lcm[i]?' ('+n.lcm[i]+' cm)':''));else if(c==null)man.push(GIORNI[i])});
      righe.push({c:n.l[1]===2?BL4:null,v:n.l[1]===2?'nevicava':n.l[1]===1?'neve per terra':n.l[1]===0?'niente neve':'dati scarsi',l:'a Natale'});
      if(cad.length)righe.push({v:'nevicava:',l:cad.join(', ')});
      if(ter.length)righe.push({v:'neve per terra:',l:ter.join(', ')});
      if(man.length)righe.push({v:'dati scarsi:',l:man.join(', ')});
    }
    agganciaTip(r,'Linate, dalla vigilia di Natale '+n.a+' a Capodanno '+(n.a+1),righe);
  });
  ann.forEach(function(a){var y=T+a[0]*RP+RP/2;
    el('line',{x1:GX+2,x2:GX+8,y1:y,y2:y,stroke:INK2,'stroke-width':1},g);
    tx(g,GX+10,y+4,a[1],{fill:INK,'font-weight':600,'font-size':12,'pointer-events':'none'})});
  var nev=C.nevicava.map(function(n){return n.a});
  $('t-neve').textContent='Dal 1951 a Linate ha nevicato a Natale solo '+(nev.length===3?'tre':nev.length)+' volte: nel '+elenco(nev);
  var sett=C.settNeve.length,tot=C.NV.length;
  $('n-neve').innerHTML='In <b>'+sett+'</b> dei '+tot+' anni con i dati ha nevicato almeno un giorno tra la vigilia e Capodanno; l’ultima volta nel <b>'+C.ultimaSett.a+'</b>. Dopo il '+C.ultimoN.a+' sono passati <b>'+C.dopo+' Natali</b> senza neve. A Malpensa ha nevicato a Natale negli stessi anni: '+elenco(C.malp)+'. Nel 2009 la vigilia c’erano 25 cm per terra a Linate, ma il 25 la misura manca.';
  tabella($('tab-neve'),['Anno','Natale','Giorni con neve che cade','Giorni con neve per terra'],N.filter(function(n){return n.l&&n.l.some(function(c){return c>0})}).reverse().map(function(n){
    return [String(n.a),n.l[1]===2?'nevicava':n.l[1]===1?'neve per terra':n.l[1]===0?'no':'dati scarsi',String(n.l.filter(function(c){return c===2}).length),String(n.l.filter(function(c){return c===1}).length)]}));
}

/* ---------- 5: il tuo Natale ---------- */
function grafTuo(D,C){
  var svg=$('g-tuo'),W=343,L=12,R=12,T=22,Bt=24,BIN=0.5,PIT=7,r0=3.1;
  var lo=Math.floor(C.ord[0].m),hi=Math.ceil(C.ord[C.ord.length-1].m);
  var nb=Math.round((hi-lo)/BIN),bw=(W-L-R)/nb;
  var bins={};C.N25.slice().sort(function(p,q){return p.a-q.a}).forEach(function(d){var b=Math.min(nb-1,Math.floor((d.m-lo)/BIN));(bins[b]=bins[b]||[]).push(d);d.k=bins[b].length-1;d.b=b});
  var mx=Math.max.apply(null,Object.keys(bins).map(function(k){return bins[k].length}));
  var H=T+mx*PIT+Bt;
  svg.setAttribute('viewBox','0 0 '+W+' '+H);
  var X=function(t){return L+(t-lo)/(hi-lo)*(W-L-R)},Yb=H-Bt;
  var g=el('g',{},svg);
  el('line',{x1:L,x2:W-R,y1:Yb+1,y2:Yb+1,stroke:'#9aa1ad','stroke-width':1},g);
  for(var t=Math.ceil(lo/2)*2;t<=hi;t+=2)tx(g,X(t),H-6,(t<0?'−':'')+Math.abs(t)+(t+2>hi?' °C':''),{'text-anchor':'middle',fill:MUT});
  var pos={};
  C.N25.forEach(function(d){
    var x=L+d.b*bw+bw/2,y=Yb-r0-1-d.k*PIT,rec=d.a>=C.ult.a0;
    pos[d.a]=[x,y];
    var c=el('circle',{cx:x,cy:y,r:r0,fill:rec?ORA:GRIG},g);
    agganciaTip(c,'25 dicembre '+d.a,[{c:rec?ORA:GRIG,v:g1(d.m),l:'media del giorno'},{v:g1(d.mn)+' / '+g1(d.mx),l:'minima / massima'}]);
  });
  var sel=el('g',{'pointer-events':'none'},svg);
  var top30=C.ord.slice(-30),rec30=top30.filter(function(d){return d.a>=C.ult.a0}).length;
  $('t-tuo').textContent='Dei 30 Natali più caldi dal '+D.meta.brera_da+', '+rec30+' sono degli ultimi trent’anni';
  // elenco degli anni
  var dl=$('a-lista');dl.innerHTML=C.N25.slice().reverse().map(function(d){return '<option value="'+d.a+'">'}).join('');
  var byA={};D.brera.forEach(function(b){byA[b.a]=b});var nvA={};D.neve.forEach(function(n){nvA[n.a]=n});
  var rank={};C.ord.forEach(function(d,i){rank[d.a]=i+1});
  function scegli(a){
    var b=byA[a];if(!b||!b.t[1])return;
    sel.replaceChildren();
    var p=pos[a];
    el('circle',{cx:p[0],cy:p[1],r:r0+2.4,fill:'none',stroke:INK,'stroke-width':2},sel);
    var yl=Math.max(12,p[1]-10);
    halo(tx(sel,Math.min(W-30,Math.max(30,p[0])),yl,String(a),{'text-anchor':'middle','font-weight':800,fill:INK,'font-size':13}));
    function mm(t){return t&&t[0]!=null&&t[1]!=null?'<b>'+f1(t[0])+' / '+f1(t[1])+'</b>':'<b>–</b>'}
    var n=C.N25.length,rk=rank[a];
    var h='<h4>Il Natale del '+a+'</h4><p class="mm">Minima / massima del giorno, in °C, a Brera</p><div class="righe tre">'+
      '<div>'+mm(b.t[0])+'vigilia</div>'+
      '<div>'+mm(b.t[1])+'Natale</div>'+
      '<div>'+mm(b.t[2])+'Santo Stefano</div>'+
      '<div>'+mm(b.t[7])+'31 dicembre</div>'+
      '<div>'+mm(b.t[8])+'1° gennaio '+(a+1)+'</div>'+
      '<div><b>'+(rk<=n/2?rk+'°':(n-rk+1)+'°')+'</b>'+(rk<=n/2?'più freddo':'più caldo')+' su '+n+'</div></div>';
    var nv=nvA[a];
    if(a<1951)h+='<p class="neve">Neve: per gli anni prima del 1951 non abbiamo osservazioni adatte.</p>';
    else if(nv&&nv.l){
      var c=nv.l[1],cad=nv.l.filter(function(x){return x===2}).length;
      h+='<p class="neve"><b>Neve a Linate:</b> '+(c===2?'a Natale nevicava':c===1?'a Natale c’era neve per terra'+(nv.lcm&&nv.lcm[1]?' ('+nv.lcm[1]+' cm)':''):c===0?'a Natale niente neve':'per Natale i dati sono scarsi')+
        (cad?'; tra la vigilia e Capodanno ha nevicato '+(cad===1?'un giorno':cad+' giorni')+'.':'; tra la vigilia e Capodanno non ha nevicato.')+'</p>';
    } else h+='<p class="neve">Neve: per quell’anno le osservazioni di Linate sono troppo scarse.</p>';
    $('scheda').innerHTML=h;
  }
  var inp=$('a-in');
  function prova(){var a=parseInt(inp.value,10);if(byA[a]&&byA[a].t[1])scegli(a)}
  inp.addEventListener('input',prova);inp.addEventListener('change',prova);
  scegli(C.a1);
}
})();
