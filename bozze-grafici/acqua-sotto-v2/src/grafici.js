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
function fv(v){return v.toLocaleString('it-IT',{maximumFractionDigits:3})}
var BL5='#0b3a6f',BL4='#1d64a8',BL3='#4f93cf',BL2='#8fbbe3',BL1='#cfe2f3',INK='#0b0d12',MUT='#5f6673',GR='#e6e8ec',AX='#9aa1ad',VERDE='#00A651',ACQ='#0072BC',ORA='#F58220';

fetch(DATA+'acqua.json',{cache:'no-cache'}).then(function(r){if(!r.ok)throw new Error('dati');return r.json()}).then(function(D){
  try{pagina(D)}catch(e){console.error(e);$('hl').innerHTML='<p>Errore nella pagina: '+e.message+'</p>'}
}).catch(function(e){$('hl').innerHTML='<p>Dati non caricati: '+e.message+'</p>'});

var CORTI={'Buenos Aires - Porta Venezia - Porta Monforte':'Porta Venezia-B. Aires','Porta Garibaldi - Porta Nuova':'Garibaldi-Porta Nuova','Niguarda - Ca’ Granda - Prato Centenaro - Q.re Fulvio Testi':'Niguarda','Magenta - S.Vittore':'Magenta-San Vittore','Porta Ticinese - Conchetta':'Ticinese-Conchetta','Stadera - Chiesa Rossa - Q.re Torretta - Conca Fallata':'Chiesa Rossa','Taliedo - Morsenchio - Q.re Forlanini':'Forlanini','Porta Ticinese - Conca del Naviglio':'C. del Naviglio','Maggiore - Musocco - Certosa':'Musocco','Lambrate - Ortica':'Lambrate','Loreto - Casoretto - NoLo':'Loreto-NoLo'};
function corto(n){return CORTI[n]||n.replace(/ - /g,'-')}
function lungo(n){return n.replace(/ - /g,'-')}
var NOMI={chcl3:['Triclorometano (cloroformio)','cloroformio'],trielina:['Trielina + tetracloroetilene','trielina + tetracloroetilene'],cromo:['Cromo esavalente','cromo esavalente'],nichel:['Nichel','nichel'],ammonio:['Ammonio','ammonio'],pfos:['PFOS (un PFAS)','PFOS'],atrazina:['Atrazina (diserbante)','atrazina'],desetil:['Atrazina-desetil (suo derivato)','atrazina-desetil'],bam:['Diclorobenzammide (resto di diserbante)','diclorobenzammide'],fito:['Pesticidi, tutti insieme','somma dei pesticidi']};

var NIL={},SPIE;
function nomeSpia(s){return corto(NIL[s.i].n)}
var TIPO={acq:'pozzo dell’acquedotto',abb:'pozzo per abbassare la falda',pdc:'pozzo per pompe di calore',altri:'pozzo per altri usi',piezometro:'tubo di misura'};
function vociSpia(s){return s.sopra.length?s.sopra.map(function(k){return NOMI[k][1]}).join(', '):'nessuna'}

function pagina(D){
  var N=D.num;
  D.nil.forEach(function(q){NIL[q.i]=q});
  SPIE=D.spie;
  var ord=D.nil.slice().sort(function(a,b){return b.pdc-a.pdc});
  var tric=D.sost.filter(function(s){return s.id==='chcl3'})[0];
  var cards=[
    {c:VERDE,h:'t-mappa',n:f0(N.pozzi),p:'pozzi nel comune di Milano: <b>'+f0(100*N.pdc/N.pozzi)+'%</b> serve pompe di calore.'},
    {c:BL5,h:'t-mappa',n:f0(N.km1),p:'pozzi per pompe di calore <b>entro un chilometro dal Duomo</b>: '+f0(N.dens_km1)+' per km², la media della città è '+f0(N.dens_citta)+'.'},
    {c:BL4,h:'t-classifica',n:f0(ord[0].pdc),p:'pozzi per pompe di calore nel solo quartiere <b>'+corto(ord[0].n)+'</b>.'},
    {c:ACQ,h:'t-sezione',n:f0(D.prof.pdc.mediana)+'<small>m</small>',p:'la profondità a metà dei pozzi per pompe di calore; quelli dell’acquedotto: <b>'+f0(D.prof.acq.mediana)+' m</b>.'},
    {c:'var(--ora)',h:'t-sost',n:f0(100*tric.so/tric.n)+'<small>%</small>',p:'delle analisi della <b>falda</b> in città ha il cloroformio sopra il limite per le acque sotterranee.'},
    {c:'var(--m5)',h:'t-spie',n:f0(N.spie_chcl3)+'<small>su '+N.spie+'</small>',p:'pozzi spia in cui il cloroformio ha superato il limite almeno una volta (2018-2021).'}
  ];
  $('hl').innerHTML=cards.map(function(t){return '<a href="#'+t.h+'" style="--c:'+t.c+'"><b class="n">'+t.n+'</b><p>'+t.p+'</p><span class="vai">↓ il grafico</span></a>'}).join('');
  Array.prototype.forEach.call(document.querySelectorAll('.v'),function(s){s.textContent=f0(N[s.dataset.v])});
  grafMappa(D,ord);grafClassifica(D,ord);grafSezione(D);grafSost(D);grafSpie(D);
}

/* ---------- 1: la mappa ---------- */
function grafMappa(D,ord){
  var N=D.num,svg=$('g-mappa'),W=343,box=[99,99,-99,-99],K=Math.cos(45.465*Math.PI/180);
  D.contorni.forEach(function(q){q.p.forEach(function(r){r.forEach(function(c){box[0]=Math.min(box[0],c[0]);box[1]=Math.min(box[1],c[1]);box[2]=Math.max(box[2],c[0]);box[3]=Math.max(box[3],c[1])})})});
  var s=W/((box[2]-box[0])*K),H=Math.ceil((box[3]-box[1])*s)+4;
  svg.setAttribute('viewBox','0 0 '+W+' '+H);
  function P(lo,la){return [(lo-box[0])*K*s,(box[3]-la)*s+2]}
  function disegno(q){return q.p.map(function(r){return 'M'+r.map(function(c){var p=P(c[0],c[1]);return p[0].toFixed(1)+','+p[1].toFixed(1)}).join('L')+'Z'}).join('')}
  var CL=['#ffffff',BL1,BL2,BL3,BL4,BL5],NOM=['nessuno','fino a 5','5-12','12-25','25-50','oltre 50'];
  function classe(d){return d===0?0:d<=5?1:d<=12?2:d<=25?3:d<=50?4:5}
  var geo={},poli={},g=el('g',{},svg),gp=el('g',{'pointer-events':'none'},svg),bordo=el('g',{'pointer-events':'none'},svg),gs=el('g',{},svg),vista='punti';
  D.contorni.forEach(function(c){
    var q=NIL[c.i];geo[c.i]=c;
    var p=el('path',{d:disegno(c),'fill-rule':'evenodd','stroke-linejoin':'round'},g);poli[c.i]=p;
    p.style.cursor='pointer';
    p.addEventListener('click',function(){$('q-in').value=lungo(q.n);scegli(q)});
    p.addEventListener('pointermove',function(e){if(e.pointerType!=='mouse')return;mostraTip(e.pageX,e.pageY,lungo(q.n),[{c:VERDE,v:f0(q.pdc),l:'pozzi per pompe di calore'},{v:f1(q.dens),l:'per km²'}])});
    p.addEventListener('pointerleave',nascondiTip);
  });
  /* i pozzi: un tracciato per tipo */
  var tratti=['','','',''];
  D.punti.forEach(function(x){
    var p=P(x[0],x[1]),X=p[0].toFixed(1),Y=p[1].toFixed(1),k=x[2];
    if(k===1)tratti[1]+='M'+(p[0]-1.8).toFixed(1)+','+(p[1]-1.8).toFixed(1)+'h3.6v3.6h-3.6z';
    else{var r=k===0?1.5:k===2?2.3:1.4;tratti[k]+='M'+X+','+Y+'m'+(-r)+',0a'+r+','+r+' 0 1,0 '+(2*r)+',0a'+r+','+r+' 0 1,0 '+(-2*r)+',0'}
  });
  var punti=el('g',{},gp);
  el('path',{d:tratti[3],fill:'#aeb4be'},punti);
  el('path',{d:tratti[0],fill:VERDE,'fill-opacity':.85},punti);
  el('path',{d:tratti[1],fill:ACQ},punti);
  el('path',{d:tratti[2],fill:'none',stroke:INK,'stroke-width':1.1},punti);
  /* un chilometro dal Duomo */
  var d=P(D.duomo[0],D.duomo[1]),r1=s/111.32,cer=el('g',{},gp);
  el('circle',{cx:d[0],cy:d[1],r:r1,fill:'none',stroke:INK,'stroke-width':1.5},cer);
  el('rect',{x:d[0]-2.5,y:d[1]-2.5,width:5,height:5,fill:INK,stroke:'#fff','stroke-width':1},cer);
  el('line',{x1:d[0]+r1*.71,y1:d[1]+r1*.71,x2:W-66,y2:H-36,stroke:INK,'stroke-width':1},cer);
  halo(tx(cer,W,H-22,f0(N.km1)+' pozzi',{'text-anchor':'end','font-weight':800,fill:INK,'font-size':13}));
  halo(tx(cer,W,H-7,'entro 1 km dal Duomo',{'text-anchor':'end',fill:INK}));
  /* i pozzi spia: cerchio nero con il numero di voci sopra il limite */
  var POS={'Chiesa Rossa':'d','Tre Torri':'d','Forlanini':'g2','Bande Nere':'s','Conca del Naviglio':'g','C. del Naviglio':'g','Niguarda':'d','Musocco':'d','Lambrate':'g2','Muggiano':'d'};
  D.spie.forEach(function(sp){
    var p=P(sp.lon,sp.lat),n=nomeSpia(sp).replace('C. del','Conca del'),gg=el('g',{},gs),po=POS[n]||'d';
    el('circle',{cx:p[0],cy:p[1],r:14,fill:'transparent'},gg);
    el('circle',{cx:p[0],cy:p[1],r:8.5,fill:INK,stroke:'#fff','stroke-width':1.5},gg);
    tx(gg,p[0],p[1]+4.3,String(sp.sopra.length),{'text-anchor':'middle','font-weight':800,fill:'#fff'});
    var a={'font-weight':700,fill:INK},x=p[0]+11,y=p[1]+4;
    if(po==='s'){x=p[0]-11;a['text-anchor']='end'}
    if(po==='g'){x=p[0];y=p[1]+21;a['text-anchor']='middle'}
    if(po==='g2'){x=W;y=p[1]+21;a['text-anchor']='end'}
    halo(tx(gg,x,y,n,a));
    agganciaTip(gg,'Pozzo spia di '+n,[{v:String(sp.sopra.length),l:'voci sopra il limite'},{v:String(sp.prelievi),l:'prelievi, 2018-2021'},{v:f0(sp.prof)+' m',l:TIPO[sp.tipo]}]);
    function apri(){
      $('q-scheda').innerHTML='<h4>Pozzo spia di '+n+'</h4><p>È un '+TIPO[sp.tipo]+', profondo '+f0(sp.prof)+' metri. Sopra il limite per le falde almeno una volta: <b>'+vociSpia(sp)+'</b>. Prelievi dal 2018 al 2021: '+sp.prelievi+'.</p>';
    }
    gg.addEventListener('click',apri);
    gg.addEventListener('keydown',function(e){if(e.key==='Enter'||e.key===' '){e.preventDefault();apri()}});
  });
  function scegli(q,muto){
    bordo.replaceChildren();
    if(!muto){
    el('path',{d:disegno(geo[q.i]),fill:'none',stroke:'#fff','stroke-width':4.5,'stroke-linejoin':'round'},bordo);
    el('path',{d:disegno(geo[q.i]),fill:'none',stroke:INK,'stroke-width':2.2,'stroke-linejoin':'round'},bordo);
    }
    $('q-scheda').innerHTML='<h4>'+lungo(q.n)+'</h4><div class="righe">'+
      '<div><b>'+f0(q.pdc)+'</b>pozzi per pompe di calore</div>'+
      '<div><b>'+f1(q.dens)+'</b>per km² (città: '+f0(N.dens_citta)+')</div>'+
      '<div><b>'+f0(q.acq)+'</b>pozzi dell’acquedotto</div>'+
      '<div><b>'+f0(q.abb)+'</b>per abbassare la falda</div></div>'+
      (q.falda==null?'':'<p>A marzo 2022 la falda stava in media <b>'+f1(q.falda)+' metri</b> sotto il suolo.</p>');
  }
  function colora(){
    var punto=vista==='punti';
    D.contorni.forEach(function(c){
      var q=NIL[c.i],k=classe(q.dens);
      poli[c.i].setAttribute('fill',punto?'#f4f5f7':CL[k]);
      poli[c.i].setAttribute('stroke',punto?'#c9ced6':(k?'#fff':'#9aa1ad'));
      poli[c.i].setAttribute('stroke-width',.8);
    });
    punti.setAttribute('display',punto?'inline':'none');
    cer.setAttribute('display',punto?'inline':'none');
    var spia='<span><i class="n">3</i>&nbsp;pozzo spia: voci sopra il limite</span>';
    if(punto){
      $('k-mappa').innerHTML='<span><i class="c" style="background:'+VERDE+'"></i>pompe di calore ('+f0(N.pdc)+')</span><span><i class="q" style="background:'+ACQ+'"></i>acquedotto ('+f0(N.acq)+')</span><span><i class="c" style="background:#fff;border:2px solid '+INK+'"></i>abbassamento della falda ('+f0(N.abb)+')</span><span><i class="c" style="background:#aeb4be"></i>altri usi ('+f0(N.altri)+')</span>'+spia;
      $('s-mappa').textContent='Ogni segno è un pozzo. Il cerchio grande è un chilometro attorno al Duomo.';
    }else{
      var conta=[0,0,0,0,0,0];D.nil.forEach(function(q){conta[classe(q.dens)]++});
      $('k-mappa').innerHTML=NOM.map(function(n,i){return '<span><i style="background:'+CL[i]+(i<2?';outline:1px solid #8a929e':'')+'"></i>'+n+' ('+conta[i]+')</span>'}).join('')+spia;
      $('s-mappa').textContent='Pozzi per pompe di calore per chilometro quadrato, in ogni quartiere. Tra parentesi, quanti quartieri.';
    }
    Array.prototype.forEach.call($('vista').children,function(b){b.setAttribute('aria-pressed',b.dataset.v===vista)});
  }
  Array.prototype.forEach.call($('vista').children,function(b){b.addEventListener('click',function(){vista=b.dataset.v;colora();nascondiTip()})});
  var dl=$('q-lista');D.nil.map(function(q){return lungo(q.n)}).sort().forEach(function(n){var o=document.createElement('option');o.value=n;dl.appendChild(o)});
  var inp=$('q-in');
  function cerca(parziale){
    var t=inp.value.trim().toLowerCase();if(!t)return;
    var q=D.nil.filter(function(q){return lungo(q.n).toLowerCase()===t})[0];
    if(!q&&parziale)q=D.nil.filter(function(q){return lungo(q.n).toLowerCase().indexOf(t)>=0})[0];
    if(q)scegli(q);else if(parziale)$('q-scheda').innerHTML='<p class="vuota">Nessun quartiere con questo nome: scegli dall’elenco.</p>';
  }
  inp.addEventListener('input',function(){cerca(false)});
  inp.addEventListener('change',function(){cerca(true)});
  colora();scegli(ord[0],true);
  $('t-mappa').textContent='I pozzi delle pompe di calore si stringono in centro, quelli dell’acquedotto stanno fuori';
  $('n-mappa').innerHTML='Nel chilometro attorno al Duomo ci sono <b>'+f0(N.dens_km1)+'</b> pozzi per pompe di calore per km², '+f0(N.dens_km1/N.dens_citta)+' volte la media della città. Sulla mappa mancano '+f0(N.senza_coord+N.fuori)+' pozzi senza una posizione utile. I nove cerchi neri sono i pozzi spia del capitolo <a href="#falda">sulla falda</a>.';
  tabella($('tab-mappa'),['Quartiere','Pompe di calore','Per km²','Acquedotto','Abbassam.'],ord.map(function(q){return [lungo(q.n),f0(q.pdc),f1(q.dens),f0(q.acq),f0(q.abb)]}));
}

/* ---------- 1b: la classifica ---------- */
function grafClassifica(D,ord){
  var svg=$('g-classifica'),W=343,L=146,R=36,RH=26,T=ord.slice(0,10),H=T.length*RH+2,N=D.num;
  svg.setAttribute('viewBox','0 0 '+W+' '+H);
  T.forEach(function(q,i){
    var y=i*RH,w=q.pdc/T[0].pdc*(W-L-R),g=el('g',{},svg);
    el('rect',{x:0,y:y,width:W,height:RH,fill:'transparent'},g);
    tx(g,L-8,y+17,corto(q.n),{'text-anchor':'end',fill:INK});
    el('path',{d:'M'+L+','+(y+6)+'h'+(w-4)+'a4,4 0 0 1 4,4v6a4,4 0 0 1 -4,4h'+(-(w-4))+'z',fill:BL4},g);
    tx(g,L+w+6,y+17,f0(q.pdc),{'font-weight':700,fill:INK,'font-size':13});
    agganciaTip(g,lungo(q.n),[{c:BL4,v:f0(q.pdc),l:'pozzi per pompe di calore'},{v:f1(q.dens),l:'per km²'}]);
  });
  el('line',{x1:L,x2:L,y1:0,y2:H,stroke:AX},svg);
  var tre=T[0].pdc+T[1].pdc+T[2].pdc,c=D.comuni;
  $('t-classifica').textContent=corto(T[0].n)+', '+corto(T[1].n)+' e '+corto(T[2].n)+' hanno '+f0(tre)+' dei '+f0(N.pdc)+' pozzi per pompe di calore';
  $('n-classifica').innerHTML='Anche fuori città Milano è un caso a sé: ha il <b>'+f0(100*c[0][1]/N.pdc_cm)+'%</b> dei pozzi per pompe di calore di tutta la Città metropolitana. Il secondo comune è '+c[1][0]+', con '+f0(c[1][1])+'.';
  tabella($('tab-classifica'),['Comune della Città metropolitana','Pozzi per pompe di calore'],c.map(function(x){return [x[0].replace(' Sul ',' sul '),f0(x[1])]}));
}

/* ---------- 2: la sezione del sottosuolo ---------- */
function grafSezione(D){
  var svg=$('g-sezione'),W=343,T=44,K=3.5,MAX=140,H=T+MAX*K+8,N=D.num;
  svg.setAttribute('viewBox','0 0 '+W+' '+H);
  var Y=function(m){return T+m*K};
  var USI=[['pdc','pompe di calore',VERDE,48],['abb','abbassamento',INK,145],['acq','acquedotto',ACQ,234]];
  el('rect',{x:40,y:Y(N.falda_duomo),width:W-64,height:Y(MAX)-Y(N.falda_duomo),fill:BL1},svg);
  [20,40,60,80,100,120,140].forEach(function(m){el('line',{x1:40,x2:W-24,y1:Y(m),y2:Y(m),stroke:'#fff','stroke-width':1},svg);tx(svg,36,Y(m)+4,m+' m',{'text-anchor':'end',fill:MUT})});
  tx(svg,36,Y(0)+1,'strada',{'text-anchor':'end',fill:MUT});
  el('rect',{x:40,y:Y(0)-6,width:W-40,height:6,fill:INK},svg);
  halo(tx(svg,W-28,Y(N.falda_duomo)+15,'la falda',{'text-anchor':'end','font-weight':700,fill:INK}));
  var maxq=0;USI.forEach(function(u){var p=D.prof[u[0]];p.isto.forEach(function(v){maxq=Math.max(maxq,v/p.n)})});
  var righe=[];
  USI.forEach(function(u){
    var p=D.prof[u[0]],x=u[3];
    tx(svg,x,14,u[1],{'font-weight':700,fill:INK});
    tx(svg,x,29,'a metà: '+f0(p.mediana)+' m',{fill:INK});
    p.isto.forEach(function(v,i){
      if(!v)return;
      var w=Math.max(v/p.n/maxq*72,1.5),g=el('g',{},svg);
      el('rect',{x:x,y:Y(i*10),width:74,height:10*K,fill:'transparent'},g);
      el('rect',{x:x,y:Y(i*10)+1,width:w,height:10*K-2,fill:u[2]},g);
      agganciaTip(g,u[1]+', tra '+(i*10)+' e '+(i*10+10)+' metri',[{c:u[2],v:f0(v),l:(v===1?'pozzo, ':'pozzi, ')+(100*v/p.n<1?'meno dell’1%':'il '+f0(100*v/p.n)+'%')+' di quelli con la profondità'}]);
    });
    el('line',{x1:x-5,x2:x+76,y1:Y(p.mediana),y2:Y(p.mediana),stroke:INK,'stroke-width':2,'pointer-events':'none'},svg);
  });
  /* il Duomo capovolto, come metro */
  var xd=W-14;
  el('rect',{x:xd-5,y:Y(0),width:10,height:N.duomo_m*K,fill:'#aeb4be'},svg);
  el('path',{d:'M'+(xd-5)+','+(Y(N.duomo_m))+'l5,10l5,-10z',fill:'#aeb4be'},svg);
  var t=tx(svg,0,0,'il Duomo capovolto: '+f1(N.duomo_m)+' m',{'text-anchor':'middle',fill:INK,'font-weight':700});
  t.setAttribute('transform','translate('+(xd-10)+','+Y(70)+') rotate(-90)');halo(t);
  $('t-sezione').textContent='Le pompe di calore si fermano attorno ai '+f0(D.prof.pdc.mediana)+' metri, l’acquedotto scende oltre i '+f0(Math.floor(D.prof.acq.mediana/10)*10);
  $('n-sezione').innerHTML='Metà dei pozzi dell’acquedotto va oltre i <b>'+f0(D.prof.acq.mediana)+' metri</b>: quasi quanto è alto il Duomo. La profondità è scritta per '+f0(D.prof.pdc.n)+' pozzi per pompe di calore su '+f0(N.pdc)+', '+f0(D.prof.abb.n)+' di abbassamento su '+f0(N.abb)+' e '+f0(D.prof.acq.n)+' dell’acquedotto su '+f0(N.acq)+'. Oltre i 140 metri, fuori dal disegno: '+f0(D.prof.pdc.oltre+D.prof.abb.oltre+D.prof.acq.oltre)+' pozzi.';
  var rg=[];for(var i=0;i<14;i++)rg.push([(i*10)+'-'+(i*10+10)+' m',f0(D.prof.pdc.isto[i]),f0(D.prof.abb.isto[i]),f0(D.prof.acq.isto[i])]);
  rg.push(['oltre 140 m',f0(D.prof.pdc.oltre),f0(D.prof.abb.oltre),f0(D.prof.acq.oltre)]);
  tabella($('tab-sezione'),['Profondità','Pompe di calore','Abbassam.','Acquedotto'],rg);
}

/* ---------- 3a: le sostanze ---------- */
function grafSost(D){
  var svg=$('g-sost'),W=343,L=8,R=8,RH=40,T=18;
  var S=D.sost.filter(function(s){return s.n>=20&&s.so>0}).sort(function(a,b){return b.so/b.n-a.so/a.n||b.tr/b.n-a.tr/a.n});
  var H=T+S.length*RH+18;
  svg.setAttribute('viewBox','0 0 '+W+' '+H);
  var X=function(q){return L+q*(W-L-R)};
  [0,.25,.5,.75,1].forEach(function(v){el('line',{x1:X(v),x2:X(v),y1:T,y2:H-18,stroke:GR},svg);tx(svg,X(v),H-4,f0(v*100)+'%',{'text-anchor':v===0?'start':v===1?'end':'middle',fill:MUT})});
  tx(svg,W,11,'sopra il limite',{'text-anchor':'end',fill:MUT});
  S.forEach(function(s,i){
    var y=T+i*RH,g=el('g',{},svg),a=s.so/s.n,b=s.tr/s.n;
    el('rect',{x:0,y:y,width:W,height:RH,fill:'transparent'},g);
    halo(tx(g,L-4,y+15,NOMI[s.id][0],{fill:INK,'font-weight':i<2?700:400,'font-size':13}));
    halo(tx(g,W,y+15,f0(100*a)+'%',{'text-anchor':'end',fill:INK,'font-weight':800,'font-size':13}));
    el('line',{x1:X(a),x2:X(b),y1:y+28,y2:y+28,stroke:AX,'stroke-width':2},g);
    el('circle',{cx:X(b),cy:y+28,r:5,fill:'#fff',stroke:INK,'stroke-width':2},g);
    el('circle',{cx:X(a),cy:y+28,r:5.5,fill:ORA,stroke:'#fff','stroke-width':1.5},g);
    agganciaTip(g,NOMI[s.id][0],[{c:ORA,v:f0(s.so)+' su '+f0(s.n),l:'analisi sopra il limite'},{v:f0(s.tr)+' su '+f0(s.n),l:'analisi in cui è trovata'},{v:fv(s.lim)+' µg/l',l:'il limite'},{v:s.pso+' su '+s.pt,l:'pozzi spia sopra'}]);
  });
  var c=S.filter(function(s){return s.id==='chcl3'})[0],t=S.filter(function(s){return s.id==='trielina'})[0];
  $('t-sost').textContent='Il cloroformio supera il limite in '+f0(c.so)+' analisi su '+f0(c.n)+', trielina e tetracloroetilene in '+f0(t.so);
  var pf=D.sost.filter(function(s){return s.id==='pfos'})[0];
  $('n-sost').innerHTML='I primi due sono solventi a base di cloro. Le altre voci superano il limite in una o due analisi, in un solo pozzo. Il PFOS, uno dei PFAS, è stato misurato solo '+pf.n+' volte, '+(pf.so===1?'una':pf.so)+' sopra il limite.';
  tabella($('tab-sost'),['Sostanza','Analisi','Trovata','Sopra','Limite µg/l'],D.sost.slice().sort(function(a,b){return b.so/b.n-a.so/a.n}).map(function(s){return [NOMI[s.id][0],f0(s.n),f0(s.tr),f0(s.so),fv(s.lim)]}));
}

/* ---------- 3b: i nove pozzi spia ---------- */
function grafSpie(D){
  var svg=$('g-spie'),W=343,AXW=30,GAP=8,PW=(W-AXW-2*GAP)/3,PH=92,TH=34,RH=TH+PH+14,H=3*RH+16;
  svg.setAttribute('viewBox','0 0 '+W+' '+H);
  var lim=D.sost.filter(function(s){return s.id==='chcl3'})[0].lim;
  var t0=Date.parse('2018-01-01'),t1=Date.parse('2021-12-31');
  var med=function(s){var v=s.chcl3.map(function(x){return x[1]}).sort(function(a,b){return a-b});var n=v.length;return (v[Math.floor((n-1)/2)]+v[Math.ceil((n-1)/2)])/2};
  var S=D.spie.slice().sort(function(a,b){return med(b)-med(a)});
  S.forEach(function(sp,i){
    var col=i%3,rig=Math.floor(i/3),x0=AXW+col*(PW+GAP),y0=rig*RH,top=y0+TH,n=nomeSpia(sp);
    var Y=function(v){return top+(1-(Math.log10(v)+2)/3.1)*PH};
    var X=function(d){return x0+7+(Date.parse(d)-t0)/(t1-t0)*(PW-14)};
    var sopra=sp.chcl3.filter(function(x){return !x[2]&&x[1]>lim}).length;
    tx(svg,x0,y0+13,n,{fill:INK,'font-weight':700});
    tx(svg,x0,y0+28,sopra+' su '+sp.chcl3.length+' sopra',{fill:MUT});
    el('rect',{x:x0,y:top,width:PW,height:PH,fill:'#f4f5f7'},svg);
    [0.01,0.1,1,10].forEach(function(v){el('line',{x1:x0,x2:x0+PW,y1:Y(v),y2:Y(v),stroke:'#dfe2e7'},svg);if(col===0)tx(svg,AXW-4,Y(v)+4,fv(v),{'text-anchor':'end',fill:MUT})});
    el('line',{x1:x0,x2:x0+PW,y1:Y(lim),y2:Y(lim),stroke:INK,'stroke-width':1.5},svg);
    el('path',{d:'M'+sp.chcl3.filter(function(x){return !x[2]}).map(function(x){return X(x[0]).toFixed(1)+','+Y(x[1]).toFixed(1)}).join('L'),fill:'none',stroke:AX,'stroke-width':1},svg);
    sp.chcl3.forEach(function(x){
      var su=!x[2]&&x[1]>lim,g=el('g',{},svg);
      el('circle',{cx:X(x[0]),cy:Y(x[1]),r:4,fill:x[2]?'#fff':su?ORA:BL3,stroke:x[2]?MUT:'#fff','stroke-width':x[2]?1.8:1},g);
      el('circle',{cx:X(x[0]),cy:Y(x[1]),r:8,fill:'transparent'},g);
      var g_=x[0].split('-');
      agganciaTip(g,n+', '+g_[2]+'/'+g_[1]+'/'+g_[0],x[2]?[{v:'meno di '+fv(x[1])+' µg/l',l:'di cloroformio'}]:[{c:su?ORA:BL3,v:fv(x[1])+' µg/l',l:'di cloroformio'},{v:su?f1(x[1]/lim)+' volte':'sotto',l:su?'il limite':'il limite'}]);
    });
    if(rig===2){tx(svg,x0,top+PH+14,'2018',{fill:MUT});tx(svg,x0+PW,top+PH+14,'2021',{'text-anchor':'end',fill:MUT})}
  });
  $('t-spie').textContent='In '+D.num.spie_chcl3+' pozzi spia su '+D.num.spie+' il cloroformio ha superato il limite almeno una volta';
  var mx=null;S.forEach(function(s){s.chcl3.forEach(function(x){if(!x[2]&&(!mx||x[1]>mx[1]))mx=[nomeSpia(s),x[1],x[0]]})});
  $('n-spie').innerHTML='Il valore più alto è a '+mx[0]+', nel '+mx[2].slice(0,4)+': '+fv(mx[1])+' µg/l, circa '+f0(mx[1]/lim)+' volte il limite per le falde. A Muggiano le due analisi sono sotto il limite.';
  var NUM=['nessuno','uno','due','tre','quattro','cinque','sei','sette','otto','nove'],na=D.num.spie_acq,np=D.num.spie_pie,al=D.num.spie-na-np;
  $('s-spie').textContent='Non sono pozzi fatti apposta: '+NUM[na]+' sono dell’acquedotto, '+NUM[al]+' servono ad altro (industria, irrigazione, abbassare la falda) e '+NUM[np]+' è un tubo di misura.';
  tabella($('tab-spie'),['Pozzo spia','Tipo','Profondità','Cloroformio: analisi sopra','Tutte le voci sopra il limite'],S.map(function(s){return [nomeSpia(s),TIPO[s.tipo],f0(s.prof)+' m',s.chcl3.filter(function(x){return !x[2]&&x[1]>lim}).length+' su '+s.chcl3.length,vociSpia(s)]}));
}
})();
