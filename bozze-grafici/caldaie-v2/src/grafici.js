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
var BL5='#0b3a6f',BL4='#1d64a8',BL3='#4f93cf',BL2='#8fbbe3',BL1='#cfe2f3',INK='#0b0d12',MUT='#5f6673',GR='#e6e8ec',VERDE='#00A651',GIALLO='#ffeea0';

fetch(DATA+'caldaie.json',{cache:'no-cache'}).then(function(r){if(!r.ok)throw new Error('dati');return r.json()}).then(function(D){
  try{pagina(D)}catch(e){console.error(e);$('hl').innerHTML='<p>Errore nella pagina: '+e.message+'</p>'}
}).catch(function(e){$('hl').innerHTML='<p>Dati non caricati: '+e.message+'</p>'});

var CORTI={'Buenos Aires - Porta Venezia - Porta Monforte':'Porta Venezia-B. Aires','Stazione Centrale - Ponte Seveso':'Stazione Centrale','Q.re Gallaratese - Q.re San Leonardo - Lampugnano':'Gallaratese','Loreto - Casoretto - NoLo':'Loreto-NoLo','Villapizzone - Cagnola - Boldinasco':'Villapizzone-Cagnola','Porta Garibaldi - Porta Nuova':'Garibaldi-Porta Nuova','Baggio - Q.re degli Olmi - Q.re Valsesia':'Baggio','Gratosoglio - Q.re Missaglia - Q.re Terrazze':'Gratosoglio'};
function corto(n){return CORTI[n]||n.replace(/ - /g,'-')}
function lungo(n){return n.replace(/ - /g,'-')}
var EDIF={case:'case',uffici:'uffici',industria:'industria e artigiani',commercio:'negozi',sport:'sport',alberghi:'alberghi',scuole:'scuole',altro:'altro'};

/* grafico per anni: si tocca ovunque e si legge l'anno più vicino */
function perAnno(svg,W,H,L,R,T,B,a0,a1,X,dice){
  var cur=el('line',{x1:0,x2:0,y1:T,y2:H-B,stroke:INK,'stroke-width':1,opacity:0},svg);
  var hit=el('rect',{x:L,y:0,width:W-L-R,height:H,fill:'transparent','class':'vicino'},svg);
  hit.style.cursor='crosshair';
  var att=a1,tasti=false;
  function mostra(a,px,py){
    att=a;cur.setAttribute('x1',X(a));cur.setAttribute('x2',X(a));cur.setAttribute('opacity',.45);
    var d=dice(a);mostraTip(px,py,d[0],d[1]);
  }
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

function pagina(D){
  var N=D.num;
  var cond={};D.cond.forEach(function(c){cond[c[0]]=100*c[2]/c[1]});
  var pompe={};D.pompe.forEach(function(c){pompe[c[0]]=c[1]});
  var senza=D.nil.filter(function(q){return q.tlr===0}).length;
  var gq=D.nil.slice().sort(function(a,b){return b.gasolio-a.gasolio||b.gasolio_2024-a.gasolio_2024});
  var cards=[
    {c:BL4,h:'t-cond',n:f1(cond[2024])+'<small>%</small>',p:'delle caldaie installate nel 2024 è a condensazione; nel 2015 era il <b>'+f0(cond[2015])+'%</b>.'},
    {c:BL5,h:'t-eta',n:f0(N.prima_2000_recenti),p:'caldaie installate <b>prima del 2000</b> che hanno un controllo dal 2022 in poi.'},
    {c:VERDE,h:'t-pompe',n:f0(pompe[2024]),p:'pompe di calore grandi (almeno 12 kW) installate nel <b>2024</b> per scaldare; nel 2005 erano '+f0(pompe[2005])+'.'},
    {c:BL3,h:'t-rete',n:f0(N.tlr),p:'<b>sottostazioni del teleriscaldamento</b> registrate; '+senza+' quartieri su '+D.nil.length+' non ne hanno nessuna.'},
    {c:'var(--m5)',h:'t-punti',n:f0(N.gasolio),p:'caldaie <b>a gasolio</b> registrate; '+f0(N.gasolio_dal_2024)+' hanno un controllo dal 2024.'},
    {c:'var(--ora)',h:'t-classifica',n:f0(gq[0].gasolio),p:'caldaie a gasolio registrate nel quartiere <b>'+corto(gq[0].n)+'</b>, il primo; poi '+corto(gq[1].n)+' ('+gq[1].gasolio+') e '+corto(gq[2].n)+' ('+gq[2].gasolio+').'}
  ];
  $('hl').innerHTML=cards.map(function(t){return '<a href="#'+t.h+'" style="--c:'+t.c+'"><b class="n">'+t.n+'</b><p>'+t.p+'</p><span class="vai">↓ il grafico</span></a>'}).join('');
  Array.prototype.forEach.call(document.querySelectorAll('.v'),function(s){
    s.textContent=f0({oltre35:N.caldaie_oltre_35,c2000:N.caldaie_2000,vuote:N.tlr_vuote}[s.dataset.v]);
  });
  var NOMI={};D.nil.forEach(function(q){NOMI[q.i]=q.n});
  grafCond(D);grafEta(D);grafPompe(D);
  grafRete(D);
  grafPunti(D,NOMI);grafEdifici(D);
  grafMappa(D,NOMI);grafClassifica(D,gq);
  grafGradi();
}

/* ---------- 1a: condensazione ---------- */
function grafCond(D){
  var svg=$('g-cond'),W=343,H=264,L=36,R=44,T=44,B=28,a0=2001,a1=2024;
  svg.setAttribute('viewBox','0 0 '+W+' '+H);
  var X=function(a){return L+(a-a0)/(a1-a0)*(W-L-R)},Y=function(v){return T+(100-v)/100*(H-T-B)};
  var g=el('g',{},svg),V={},C={};
  D.cond.forEach(function(c){V[c[0]]=100*c[2]/c[1];C[c[0]]=c});
  el('rect',{x:X(2015),y:T-6,width:X(2016)-X(2015),height:H-T-B+6,fill:GIALLO},g);
  [0,25,50,75,100].forEach(function(v){el('line',{x1:L,x2:W-R,y1:Y(v),y2:Y(v),stroke:v?GR:'#9aa1ad'},g);tx(g,L-5,Y(v)+4,v+'%',{'text-anchor':'end',fill:MUT})});
  [2001,2005,2010,2015,2020,2024].forEach(function(a){tx(g,X(a),H-6,a,{'text-anchor':'middle',fill:MUT})});
  tx(g,X(2016),14,'26 settembre 2015:',{'text-anchor':'end','font-weight':700,fill:INK});
  tx(g,X(2016),29,'nuove regole europee',{'text-anchor':'end',fill:INK});
  el('path',{d:'M'+D.cond.map(function(c){return X(c[0]).toFixed(1)+','+Y(V[c[0]]).toFixed(1)}).join('L'),fill:'none',stroke:'#0072BC','stroke-width':2.5,'stroke-linejoin':'round','stroke-linecap':'round'},g);
  [2001,2015,2017,2024].forEach(function(a){el('circle',{cx:X(a),cy:Y(V[a]),r:4.5,fill:'#0072BC',stroke:'#fff','stroke-width':2},g)});
  halo(tx(g,X(2001)+2,Y(V[2001])-9,f0(V[2001])+'%',{'font-weight':700,fill:INK}));
  halo(tx(g,X(2015)-6,Y(V[2015])-7,f0(V[2015])+'%',{'text-anchor':'end','font-weight':700,fill:INK}));
  halo(tx(g,X(2017)+7,Y(V[2017])+9,f0(V[2017])+'%',{'font-weight':700,fill:INK}));
  halo(tx(g,X(2024)+6,Y(V[2024])+4,f1(V[2024])+'%',{'font-weight':800,fill:INK}));
  perAnno(svg,W,H,L,R,T,B,a0,a1,X,function(a){return ['Caldaie installate nel '+a,[{c:'#0072BC',v:f1(V[a])+'%',l:'a condensazione'},{v:f0(C[a][2])+' su '+f0(C[a][1]),l:'caldaie'}]]});
  $('t-cond').textContent='Nel 2015 era a condensazione meno di una caldaia nuova su tre, nel 2024 più di nove su dieci';
  $('n-cond').innerHTML='In due anni la quota passa dal <b>'+f0(V[2015])+'%</b> (2015) al <b>'+f0(V[2017])+'%</b> (2017). Il salto coincide con le regole europee sull’efficienza (Ecodesign), obbligatorie dal 26 settembre 2015 per le caldaie messe in vendita.';
  tabella($('tab-cond'),['Anno d’installazione','Caldaie','A condensazione','Quota'],D.cond.map(function(c){return [String(c[0]),f0(c[1]),f0(c[2]),f1(V[c[0]])+'%']}));
}

/* ---------- 1b: età ---------- */
function grafEta(D){
  var svg=$('g-eta'),W=343,H=236,L=46,R=2,T=40,B=28,a0=1970,a1=2026,N=D.num;
  svg.setAttribute('viewBox','0 0 '+W+' '+H);
  var bw=(W-L-R)/(a1-a0+1),E={};D.eta.forEach(function(e){E[e[0]]=e[1]});
  var mx=Math.ceil(Math.max.apply(null,D.eta.map(function(e){return e[1]}))/5000)*5000;
  if(mx>10000&&Math.max.apply(null,D.eta.map(function(e){return e[1]}))<11500)mx=11500;
  var X=function(a){return L+(a-a0+.5)*bw},Y=function(v){return T+(mx-v)/mx*(H-T-B)};
  var g=el('g',{},svg);
  [0,5000,10000].forEach(function(v){el('line',{x1:L,x2:W-R,y1:Y(v),y2:Y(v),stroke:v?GR:'#9aa1ad'},g);tx(g,L-5,Y(v)+4,f0(v),{'text-anchor':'end',fill:MUT})});
  D.eta.forEach(function(e){
    var a=e[0],v=e[1];if(!v)return;
    var vuota=a===2000||a>=2025;
    el('rect',{x:L+(a-a0)*bw+.6,y:Y(v),width:bw-1.2,height:Math.max(Y(0)-Y(v),.6),fill:vuota?'#fff':(a<2000?BL5:BL3),stroke:vuota?BL3:'none','stroke-width':vuota?1:0},g);
  });
  [1970,1980,1990,2000,2010,2020].forEach(function(a){tx(g,X(a),H-6,a,{'text-anchor':'middle',fill:MUT})});
  halo(tx(g,X(2000),Y(E[2000])-6,'2000?',{'text-anchor':'middle',fill:INK}));
  /* graffa: prima del 2000 */
  var y=Y(2600);
  el('path',{d:'M'+(X(1970)-1)+','+(y+6)+'V'+y+'H'+(X(1999)+1)+'V'+(y+6),fill:'none',stroke:INK,'stroke-width':1},g);
  tx(g,X(1970),y-22,'prima del 2000:',{fill:INK});
  tx(g,X(1970),y-7,f0(N.prima_2000_recenti)+' caldaie',{'font-weight':800,fill:INK});
  el('line',{x1:L+(2015-a0)*bw,x2:L+(2015-a0)*bw,y1:T-32,y2:H-B,stroke:INK,'stroke-width':1,'stroke-dasharray':'3 3'},g);
  halo(tx(g,L+(2015-a0)*bw-5,T-22,'dal 2015 in poi →',{'text-anchor':'end',fill:INK,'font-weight':700}));
  perAnno(svg,W,H,L,R,T,B,a0,a1,X,function(a){return ['Installate nel '+a,[{v:f0(E[a]||0),l:'caldaie con controllo dal 2022'}]]});
  var q=100*N.recenti_dal_2015/N.recenti_con_anno;
  $('t-eta').textContent='Più di metà delle caldaie controllate di recente è stata installata dal 2015 in poi';
  $('n-eta').innerHTML='Dal 2015 in poi è il <b>'+f0(q)+'%</b>. Prima del 2000 sono '+f0(N.prima_2000_recenti)+' ('+f0(D.eta_prima_1970)+' anche prima del 1970, fuori dal grafico). Il 2000 è quasi certamente gonfiato da caldaie senza data certa; il 2025 e il 2026 sono incompleti.';
  tabella($('tab-eta'),['Anno d’installazione','Caldaie'],D.eta.filter(function(e){return e[1]}).reverse().map(function(e){return [String(e[0]),f0(e[1])]}));
}

/* ---------- 1c: pompe di calore grandi ---------- */
function grafPompe(D){
  var svg=$('g-pompe'),W=343,H=224,L=38,R=40,T=24,B=26,a0=2001,a1=2024,N=D.num;
  svg.setAttribute('viewBox','0 0 '+W+' '+H);
  var P={};D.pompe.forEach(function(c){P[c[0]]=c[1]});
  var X=function(a){return L+6+(a-a0)/(a1-a0)*(W-L-R-6)},Y=function(v){return T+(1600-v)/1600*(H-T-B)};
  var g=el('g',{},svg);
  [0,500,1000,1500].forEach(function(v){el('line',{x1:L,x2:W-R+6,y1:Y(v),y2:Y(v),stroke:v?GR:'#9aa1ad'},g);tx(g,L-5,Y(v)+4,f0(v),{'text-anchor':'end',fill:MUT})});
  for(var a=a0;a<=a1;a++){
    el('line',{x1:X(a),x2:X(a),y1:Y(0),y2:Y(P[a]),stroke:VERDE,'stroke-width':2},g);
    el('circle',{cx:X(a),cy:Y(P[a]),r:4.5,fill:VERDE,stroke:'#fff','stroke-width':1.5},g);
  }
  [2001,2005,2010,2015,2020,2024].forEach(function(a){tx(g,X(a),H-6,a,{'text-anchor':'middle',fill:MUT})});
  halo(tx(g,X(2005),Y(P[2005])-9,f0(P[2005]),{'text-anchor':'middle','font-weight':700,fill:INK}));
  halo(tx(g,X(2023)+2,Y(P[2023])-9,f0(P[2023]),{'text-anchor':'end','font-weight':700,fill:INK}));
  halo(tx(g,X(2024)+8,Y(P[2024])+4,f0(P[2024]),{'font-weight':800,fill:INK}));
  perAnno(svg,W,H,L,R,T,B,a0,a1,X,function(a){return ['Installate nel '+a,[{c:VERDE,v:f0(P[a]),l:'pompe di calore di almeno 12 kW'}]]});
  $('t-pompe').textContent='Le pompe di calore grandi installate in un anno: da '+f0(P[2005])+' nel 2005 a '+f0(P[2024])+' nel 2024';
  $('n-pompe').innerHTML='Delle '+f0(N.pompe_grandi)+' registrate in tutto, il <b>'+f0(100*N.pompe_grandi_uffici_negozi/N.pompe_grandi)+'%</b> è in uffici e negozi. Gli impianti delle case fatti solo di piccole pompe di calore (sotto 12 kW) non vanno registrati, quindi qui non ci sono. Il 2025, con '+f0(P[2025])+' finora, è incompleto e non è disegnato.';
  tabella($('tab-pompe'),['Anno d’installazione','Pompe di calore'],D.pompe.slice().reverse().map(function(c){return [c[0]===2025?'2025 (incompleto)':String(c[0]),f0(c[1])]}));
}

/* ---------- mappe ---------- */
var K=Math.cos(45.465*Math.PI/180);
function limiti(D){
  var b=[99,99,-99,-99];
  D.contorni.forEach(function(q){q.p.forEach(function(r){r.forEach(function(c){b[0]=Math.min(b[0],c[0]);b[1]=Math.min(b[1],c[1]);b[2]=Math.max(b[2],c[0]);b[3]=Math.max(b[3],c[1])})})});
  return b;
}
function base(svg,box,W){
  var s=W/((box[2]-box[0])*K),H=Math.round((box[3]-box[1])*s);
  svg.setAttribute('viewBox','0 0 '+W+' '+H);svg.style.overflow='hidden';
  return {P:function(lo,la){return [(lo-box[0])*K*s,(box[3]-la)*s]},W:W,H:H,s:s,svg:svg};
}
function disegno(M,q){return q.p.map(function(r){return 'M'+r.map(function(c){var p=M.P(c[0],c[1]);return p[0].toFixed(1)+','+p[1].toFixed(1)}).join('L')+'Z'}).join('')}
function centroide(q){ /* centro dell'anello più grande */
  var best=null,ba=0;
  q.p.forEach(function(r){var a=0,x=0,y=0;for(var i=0;i<r.length-1;i++){var f=r[i][0]*r[i+1][1]-r[i+1][0]*r[i][1];a+=f;x+=(r[i][0]+r[i+1][0])*f;y+=(r[i][1]+r[i+1][1])*f}
    if(Math.abs(a)>ba){ba=Math.abs(a);best=[x/(3*a),y/(3*a)]}});
  return best;
}

/* ---------- 2: teleriscaldamento ---------- */
function grafRete(D){
  var svg=$('g-rete'),M=base(svg,limiti(D),343);
  var COL=['#ffffff',BL1,BL2,BL3,BL4,BL5,'#c5c9d0'],NOM=['nessuna','fino al 10%','10-25%','25-40%','40-55%','oltre il 55%','potenza non scritta'];
  function senzaKw(q){return q.tlr>0&&q.tlr_vuote===q.tlr}
  function classe(q){if(!q.tlr)return 0;if(senzaKw(q))return 6;var v=q.pct;return v<=10?1:v<=25?2:v<=40?3:v<=55?4:5}
  function quota(q){return !q.tlr?'0%':senzaKw(q)?'non si sa':f1(q.pct)+'%'}
  var Q={};D.nil.forEach(function(q){Q[q.i]=q});
  var ord=D.nil.slice().sort(function(a,b){return (b.pct||0)-(a.pct||0)});
  var conta=[0,0,0,0,0,0,0],geo={};
  var g=el('g',{},svg),bordo=el('g',{'pointer-events':'none'},svg),lab=el('g',{'pointer-events':'none'},svg);
  D.contorni.forEach(function(c){
    var q=Q[c.i],k=classe(q);conta[k]++;geo[c.i]=c;
    var p=el('path',{d:disegno(M,c),fill:COL[k],'fill-rule':'evenodd',stroke:k?'#fff':'#b4bac4','stroke-width':k?1:.8,'stroke-linejoin':'round'},g);
    agganciaTip(p,lungo(q.n),[{c:COL[k],v:quota(q),l:senzaKw(q)?'(potenza non scritta)':'della potenza'},{v:f0(q.tlr),l:'sottostazioni'}]);
    p.addEventListener('click',function(){$('q-in').value=lungo(q.n);scegli(q)});
    p.addEventListener('keydown',function(e){if(e.key==='Enter'||e.key===' '){e.preventDefault();scegli(q)}});
  });
  ord.slice(0,3).forEach(function(q){
    var cc=centroide(geo[q.i]),p=M.P(cc[0],cc[1]),sx=p[0]>M.W/2;
    el('circle',{cx:p[0],cy:p[1],r:3,fill:'#fff',stroke:INK,'stroke-width':1.5},lab);
    halo(tx(lab,p[0]+(sx?-7:7),p[1]+4,corto(q.n)+' '+f0(q.pct)+'%',{'text-anchor':sx?'end':'start','font-weight':700,fill:INK}));
  });
  $('k-rete').innerHTML=NOM.map(function(n,i){return !conta[i]?'':'<span><i style="background:'+COL[i]+(i<2?';outline:1px solid #8a929e':'')+'"></i>'+n+' ('+conta[i]+')</span>'}).join('');
  function scegli(q){
    bordo.replaceChildren();el('path',{d:disegno(M,geo[q.i]),fill:'none',stroke:INK,'stroke-width':2.2,'stroke-linejoin':'round'},bordo);
    var rk=ord.indexOf(q)+1;
    $('q-scheda').innerHTML='<h4>'+lungo(q.n)+'</h4><div class="righe">'+
      '<div><b>'+quota(q)+'</b>della potenza è della rete</div>'+
      '<div><b>'+f0(q.tlr)+'</b>sottostazioni ('+f1(q.mw_tlr)+' MW)</div>'+
      '<div><b>'+f0(q.caldaie)+'</b>caldaie registrate</div>'+
      '<div><b>'+f0(q.gasolio)+'</b>di queste a gasolio</div></div>'+
      (!q.tlr?'<p>Nel catasto non c’è nessuna sottostazione in questo quartiere.</p>':senzaKw(q)?'<p>Le sottostazioni ci sono, ma nel catasto la loro potenza non è scritta: la quota non si può calcolare.</p>':'<p>'+rk+'° quartiere su '+D.nil.length+' per quota della rete.'+(q.tlr_vuote?' Attenzione: per '+f0(q.tlr_vuote)+(q.tlr_vuote===1?' sottostazione':' sottostazioni')+' la potenza non è scritta, quindi la quota vera è più alta.':'')+'</p>');
  }
  var dl=$('q-lista'),nomi=D.nil.map(function(q){return lungo(q.n)});
  nomi.forEach(function(n){var o=document.createElement('option');o.value=n;dl.appendChild(o)});
  var inp=$('q-in');
  function cerca(parziale){
    var t=inp.value.trim().toLowerCase();if(!t)return;
    var q=D.nil.filter(function(q){return lungo(q.n).toLowerCase()===t})[0];
    if(!q&&parziale)q=D.nil.filter(function(q){return lungo(q.n).toLowerCase().indexOf(t)>=0})[0];
    if(q)scegli(q);else if(parziale)$('q-scheda').innerHTML='<p class="vuota">Nessun quartiere con questo nome: scegli dall’elenco.</p>';
  }
  inp.addEventListener('input',function(){cerca(false)});
  inp.addEventListener('change',function(){cerca(true)});
  scegli(ord[0]);
  var senza=conta[0];
  $('t-rete').textContent='A Bicocca due terzi della potenza per scaldare viene dalla rete; in '+senza+' quartieri su '+D.nil.length+' non c’è nessuna sottostazione';
  tabella($('tab-rete'),['Quartiere','Sottostazioni','MW','Quota'],ord.map(function(q){return [lungo(q.n),f0(q.tlr),senzaKw(q)?'non scritta':f1(q.mw_tlr),quota(q)]}));
}

/* ---------- la scheda di una caldaia a gasolio ---------- */
function scheda(box,c,NOMI){
  box.innerHTML='<h4>Caldaia a gasolio installata nel '+c[0]+'</h4><div class="righe">'+
    '<div><b>'+f0(c[2])+' kW</b>di potenza</div>'+
    '<div><b>'+(c[1]||'nessuno')+'</b>ultimo controllo registrato</div>'+
    '<div><b>'+(c[4]?'sì':'no')+'</b>a condensazione</div>'+
    '<div><b>'+EDIF[c[7]]+'</b>tipo di edificio</div></div>'+
    '<p>'+(c[3]?'Quartiere: '+lungo(NOMI[c[3]])+'.':'Quartiere non trovato.')+'</p>';
}
function righeTip(c){return [{v:f0(c[2])+' kW',l:EDIF[c[7]]},{v:String(c[1]||'nessuno'),l:'ultimo controllo'}]}
function pallino(g,x,y,r,pieno,sw){return el('circle',{cx:x.toFixed(1),cy:y.toFixed(1),r:r,fill:pieno?BL4:'#fff',stroke:pieno?'#fff':BL4,'stroke-width':pieno?.6:sw},g)}
/* tocco: il pallino più vicino al dito */
function vicino(svg,W,H,punti,box,NOMI){
  var segno=el('circle',{r:7,fill:'none',stroke:INK,'stroke-width':2,opacity:0,'pointer-events':'none'},svg);
  var hit=el('rect',{x:0,y:0,width:W,height:H,fill:'transparent','class':'vicino'},svg);hit.style.cursor='pointer';
  function trova(e){
    var r=svg.getBoundingClientRect(),x=(e.clientX-r.left)*W/r.width,y=(e.clientY-r.top)*W/r.width,best=null,bd=1e9;
    punti.forEach(function(p){var d=Math.hypot(p[0]-x,p[1]-y);if(d<bd){bd=d;best=p}});
    return bd<=14?best:null;
  }
  hit.addEventListener('pointermove',function(e){if(e.pointerType!=='mouse')return;var p=trova(e);if(!p){nascondiTip();return}mostraTip(e.pageX,e.pageY,'Installata nel '+p[2][0],righeTip(p[2]))});
  hit.addEventListener('pointerleave',nascondiTip);
  hit.addEventListener('click',function(e){var p=trova(e);if(!p)return;scheda(box,p[2],NOMI);segno.setAttribute('cx',p[0]);segno.setAttribute('cy',p[1]);segno.setAttribute('opacity',1)});
}
function chiavePallini(id,a,b){$(id).innerHTML='<span><i class="c" style="background:'+BL4+'"></i>controllo dal 2024 ('+a+')</span><span><i class="c" style="background:#fff;border:2px solid '+BL4+'"></i>controllo più vecchio o mancante ('+b+')</span>'}

/* ---------- 3a: i pallini per anno ---------- */
function grafPunti(D,NOMI){
  var svg=$('g-punti'),W=343,G=D.gasolio,N=D.num;
  var cw=(W-4)/47,r=3.1,passo=7.1;
  var posto=function(a){return a<1980?0:a-1980+2};
  var pile={};G.forEach(function(c){var k=posto(c[0]);(pile[k]=pile[k]||[]).push(c)});
  var alto=Math.max.apply(null,Object.keys(pile).map(function(k){return pile[k].length}));
  var H=Math.ceil(alto*passo+34),baseY=H-22;
  svg.setAttribute('viewBox','0 0 '+W+' '+H);
  var g=el('g',{},svg),punti=[];
  var X=function(k){return 2+(k+.5)*cw};
  el('line',{x1:0,x2:X(0)+cw*.7,y1:baseY+2,y2:baseY+2,stroke:'#9aa1ad'},g);
  el('line',{x1:X(2)-cw*.7,x2:W,y1:baseY+2,y2:baseY+2,stroke:'#9aa1ad'},g);
  Object.keys(pile).forEach(function(k){
    pile[k].sort(function(a,b){return (b[1]>=2024)-(a[1]>=2024)}).forEach(function(c,i){
      var x=X(+k),y=baseY-r-1-i*passo;pallino(g,x,y,r,c[1]>=2024,1.3);punti.push([x,y,c]);
    });
  });
  tx(g,0,H-5,'1970',{fill:MUT});
  [1985,1995,2005,2015].forEach(function(a){tx(g,X(posto(a)),H-5,a,{'text-anchor':'middle',fill:MUT})});
  tx(g,X(posto(2024))+4,H-5,'2024',{'text-anchor':'end',fill:MUT});
  var max=0,am=0;var per={};G.forEach(function(c){per[c[0]]=(per[c[0]]||0)+1;if(per[c[0]]>max){max=per[c[0]];am=c[0]}});
  tx(g,X(posto(am))+8,baseY-(max-1)*passo+2,max+' nel '+am,{fill:INK,'font-weight':700});
  vicino(svg,W,H,punti,$('p-scheda'),NOMI);
  $('p-scheda').innerHTML='<p class="vuota">Tocca un pallino per leggere la scheda della caldaia.</p>';
  chiavePallini('k-punti',f0(N.gasolio_dal_2024),f0(N.gasolio-N.gasolio_dal_2024));
  $('s-gasolio').textContent='Nel catasto ci sono ancora '+f0(N.gasolio)+' caldaie a gasolio su '+f0(N.caldaie)+'. Ecco quante sono state controllate da poco e come sono.';
  $('t-punti').textContent='Delle '+f0(N.gasolio)+' caldaie a gasolio registrate, '+f0(N.gasolio_dal_2024)+' hanno un controllo dal 2024';
  $('n-punti').innerHTML='Stanno in '+f0(N.gasolio_impianti)+' impianti. Sono quasi tutte grandi: <b>'+f0(N.gasolio_oltre_35)+'</b> superano i 35 kW. Solo '+f0(N.gasolio_condensazione)+' sono a condensazione. Il mucchio del 2000 è probabilmente gonfiato da caldaie senza data certa.';
  var anni=Object.keys(per).sort().reverse();
  tabella($('tab-punti'),['Anno d’installazione','Registrate','Controllo dal 2024'],anni.map(function(a){return [a,f0(per[a]),f0(G.filter(function(c){return c[0]===+a&&c[1]>=2024}).length)]}));
}

/* ---------- 3b: che edifici ---------- */
function grafEdifici(D){
  var svg=$('g-edifici'),W=343,L=128,R=30,RH=26,E=D.gasolio_edifici,H=E.length*RH+2,N=D.num;
  svg.setAttribute('viewBox','0 0 '+W+' '+H);
  var mx=Math.max.apply(null,E.map(function(e){return e[1]}));
  E.forEach(function(e,i){
    var y=i*RH,w=e[1]/mx*(W-L-R),g=el('g',{},svg);
    el('rect',{x:0,y:y,width:W,height:RH,fill:'transparent'},g);
    tx(g,L-8,y+17,EDIF[e[0]],{'text-anchor':'end',fill:INK,'font-size':13});
    el('path',{d:'M'+L+','+(y+5)+'h'+(w-4)+'a4,4 0 0 1 4,4v8a4,4 0 0 1 -4,4h'+(-(w-4))+'z',fill:BL4},g);
    tx(g,L+w+6,y+17,f0(e[1]),{'font-weight':700,fill:INK,'font-size':13});
    agganciaTip(g,EDIF[e[0]],[{c:BL4,v:f0(e[1]),l:'caldaie a gasolio, il '+f0(100*e[1]/N.gasolio)+'%'}]);
  });
  el('line',{x1:L,x2:L,y1:0,y2:H,stroke:'#9aa1ad'},svg);
  var case_=E.filter(function(e){return e[0]==='case'})[0][1];
  $('t-edifici').textContent=(case_>N.gasolio/2?'Più di metà delle caldaie a gasolio scalda case':'Le caldaie a gasolio, per tipo di edificio')+': '+f0(case_)+' su '+f0(N.gasolio);
  $('n-edifici').textContent='Il tipo di edificio è quello scritto nel catasto. «Case» comprende le abitazioni e gli edifici assimilati; «altro» ospedali, luoghi di cultura, di ritrovo e di ristoro.';
  tabella($('tab-edifici'),['Tipo di edificio','Caldaie','Quota'],E.map(function(e){return [EDIF[e[0]],f0(e[1]),f1(100*e[1]/N.gasolio)+'%']}));
}

/* ---------- 4a: la mappa dei pallini ---------- */
var CENTRO=[9.166,45.450,9.214,45.479];
function grafMappa(D,NOMI){
  var pts=D.gasolio.filter(function(c){return c[5]!=null}).sort(function(a,b){return (a[1]>=2024)-(b[1]>=2024)});
  var dentro=pts.filter(function(c){return c[5]>=CENTRO[0]&&c[5]<=CENTRO[2]&&c[6]>=CENTRO[1]&&c[6]<=CENTRO[3]});
  function disegnaMappa(svg,box,r,sw,etichette){
    var M=base(svg,box,343),g=el('g',{'aria-hidden':'true'},svg),punti=[],visti={};
    D.contorni.forEach(function(q){el('path',{d:disegno(M,q),fill:'#f4f5f7',stroke:'#c9ced6','stroke-width':.8},g)});
    var fg=el('g',{'aria-hidden':'true'},svg);
    pts.forEach(function(c){
      var p=M.P(c[5],c[6]);if(p[0]<0||p[1]<0||p[0]>M.W||p[1]>M.H)return;
      /* più caldaie allo stesso numero civico: a spirale, così si vedono tutte */
      var k=c[5]+' '+c[6],n=visti[k]||0;visti[k]=n+1;
      var x=p[0]+(n?Math.cos(n*2.4)*r*1.5*Math.sqrt(n):0),y=p[1]+(n?Math.sin(n*2.4)*r*1.5*Math.sqrt(n):0);
      pallino(fg,x,y,r,c[1]>=2024,sw);punti.push([x,y,c]);
    });
    etichette(M,el('g',{'pointer-events':'none'},svg));
    vicino(svg,M.W,M.H,punti,$('m-scheda'),NOMI);
    return M;
  }
  disegnaMappa($('g-mappa'),limiti(D),2.7,1.1,function(M,g){
    var a=M.P(CENTRO[0],CENTRO[3]),b=M.P(CENTRO[2],CENTRO[1]);
    el('rect',{x:a[0],y:a[1],width:b[0]-a[0],height:b[1]-a[1],fill:'none',stroke:INK,'stroke-width':1.5,'stroke-dasharray':'4 3'},g);
    halo(tx(g,b[0]+4,a[1]+2,'centro',{'font-weight':700,fill:INK}));
    var km=M.s/111.2;
    el('line',{x1:M.W-6-2*km,x2:M.W-6,y1:M.H-8,y2:M.H-8,stroke:MUT,'stroke-width':1.5},g);
    halo(tx(g,M.W-6,M.H-13,'2 km',{'text-anchor':'end',fill:MUT}));
  });
  disegnaMappa($('g-centro'),CENTRO,4,1.6,function(M,g){
    var d=M.P(9.1919,45.4642);
    el('rect',{x:d[0]-3.5,y:d[1]-3.5,width:7,height:7,fill:INK},g);
    halo(tx(g,d[0]+7,d[1]+4,'Duomo',{'font-weight':800,fill:INK}));
    [['Parco Sforzesco',9.1748,45.4727],['Brera',9.1880,45.4728],['Darsena',9.1785,45.4525],['Porta Venezia',9.2050,45.4752],['Tribunale',9.2015,45.4603]].forEach(function(l){
      var p=M.P(l[1],l[2]);halo(tx(g,p[0],p[1],l[0],{'text-anchor':'middle',fill:INK}));
    });
  });
  $('m-scheda').innerHTML='<p class="vuota">Tocca un pallino sulla mappa per leggere la scheda della caldaia.</p>';
  var ok=function(l){return l.filter(function(c){return c[1]>=2024}).length};
  chiavePallini('k-mappa',f0(ok(pts)),f0(pts.length-ok(pts)));
  var fuori=D.gasolio.filter(function(c){return c[5]==null});
  $('t-mappa').textContent='Le caldaie a gasolio si addensano in centro: '+f0(dentro.length)+' su '+f0(pts.length)+' stanno nel riquadro';
  $('n-mappa').innerHTML='Il riquadro misura circa 3,8 km per 3,2: meno di un decimo di Milano, con il <b>'+f0(100*dentro.length/pts.length)+'%</b> delle caldaie a gasolio sulla mappa. Sulla mappa ce ne sono '+f0(pts.length)+' su '+f0(D.gasolio.length)+': per le altre '+f0(fuori.length)+' non si è trovato il numero civico.';
  var resto=pts.filter(function(c){return dentro.indexOf(c)<0});
  tabella($('tab-mappa'),['Zona','Registrate','Controllo dal 2024'],[['Nel riquadro del centro',dentro],['Nel resto della città',resto],['Senza punto sulla mappa',fuori]].map(function(z){return [z[0],f0(z[1].length),f0(ok(z[1]))]}));
}

/* ---------- 4b: la classifica ---------- */
function grafClassifica(D,gq){
  var svg=$('g-classifica'),W=343,L=148,R=28,RH=26,T=gq.slice(0,10),H=T.length*RH+2;
  svg.setAttribute('viewBox','0 0 '+W+' '+H);
  var X=function(v){return v/T[0].gasolio*(W-L-R)};
  T.forEach(function(q,i){
    var y=i*RH,g=el('g',{},svg);
    el('rect',{x:0,y:y,width:W,height:RH,fill:'transparent'},g);
    tx(g,L-8,y+17,corto(q.n),{'text-anchor':'end',fill:INK,'font-size':12});
    var a=X(q.gasolio_2024),b=X(q.gasolio);
    el('rect',{x:L,y:y+6,width:a,height:14,fill:BL4},g);
    if(q.gasolio>q.gasolio_2024)el('rect',{x:L+a+2,y:y+6.75,width:Math.max(b-a-2.75,1),height:12.5,fill:'#fff',stroke:BL4,'stroke-width':1.5},g);
    tx(g,L+b+6,y+17,f0(q.gasolio),{'font-weight':700,fill:INK,'font-size':13});
    agganciaTip(g,lungo(q.n),[{c:BL4,v:f0(q.gasolio),l:'registrate'},{v:f0(q.gasolio_2024),l:'con un controllo dal 2024'}]);
  });
  el('line',{x1:L,x2:L,y1:0,y2:H,stroke:'#9aa1ad'},svg);
  var tot=D.num.gasolio,in2024=gq.reduce(function(s,q){return s+q.gasolio_2024},0),reg=gq.reduce(function(s,q){return s+q.gasolio},0);
  chiavePallini('k-classifica',f0(D.num.gasolio_dal_2024),f0(tot-D.num.gasolio_dal_2024));
  $('k-classifica').innerHTML=$('k-classifica').innerHTML.replace(/class="c" /g,'');
  var tre=T[0].gasolio+T[1].gasolio+T[2].gasolio;
  $('t-classifica').textContent=corto(T[0].n)+', '+corto(T[1].n)+' e '+corto(T[2].n)+' hanno '+f0(tre)+' delle '+f0(tot)+' caldaie a gasolio registrate';
  $('n-classifica').innerHTML='Contando solo quelle con un controllo dal 2024: '+T.slice().sort(function(a,b){return b.gasolio_2024-a.gasolio_2024}).slice(0,4).map(function(q){return corto(q.n)+' '+f0(q.gasolio_2024)}).join(', ')+'. Per '+f0(tot-reg)+' caldaie non si è trovato il quartiere.';
  tabella($('tab-classifica'),['Quartiere','Registrate','Controllo dal 2024'],gq.filter(function(q){return q.gasolio}).map(function(q){return [lungo(q.n),f0(q.gasolio),f0(q.gasolio_2024)]}).concat([['Quartiere non trovato',f0(tot-reg),f0(D.num.gasolio_dal_2024-in2024)]]));
}
/* ---------- 5: il clima ---------- */
var GRADI=/*GRADI*/null;
function grafGradi(){
  if(!GRADI)return;
  var G=GRADI,svg=$('g-gradi'),W=343,H=290,L=34,R=78,T=10,B=26,a0=G.anni[0],a1=G.anni[G.anni.length-1];
  svg.setAttribute('viewBox','0 0 '+W+' '+H);
  var X=function(a){return L+(a-a0)/(a1-a0)*(W-L-R)},Y=function(v){return T+(450-v)/450*(H-T-B)},g=el('g',{},svg);
  [0,100,200,300,400].forEach(function(v){el('line',{x1:L,x2:W-R,y1:Y(v),y2:Y(v),stroke:v===100?INK:v?GR:'#9aa1ad','stroke-width':v===100?1.3:1},g);tx(g,L-5,Y(v)+4,v,{'text-anchor':'end',fill:v===100?INK:MUT,'font-weight':v===100?700:400})});
  [1980,1990,2000,2010,2025].forEach(function(a){tx(g,X(a),H-6,a,{'text-anchor':'middle',fill:MUT})});
  var ult={};
  [['hdd','#0072BC','scaldare'],['cdd','#F58220','raffrescare']].forEach(function(s){
    var ind=G[s[0]].map(function(v){return 100*v/G.base[s[0]]});
    ind.forEach(function(v,i){el('circle',{cx:X(G.anni[i]),cy:Y(v),r:2.8,fill:s[1],'fill-opacity':.5},g)});
    var d='';
    for(var i=5;i<ind.length;i++){var m=0;for(var j=i-5;j<=i;j++)m+=ind[j];d+=(i>5?'L':'M')+X(G.anni[i]).toFixed(1)+','+Y(m/6).toFixed(1)}
    el('path',{d:d,fill:'none',stroke:s[1],'stroke-width':3,'stroke-linejoin':'round','stroke-linecap':'round'},g);
    var u=100*G.oggi[s[0]]/G.base[s[0]];ult[s[0]]=Math.round(u);
    tx(g,X(a1)+7,Y(u),Math.round(u),{'font-weight':800,fill:INK,'font-size':15});
    tx(g,X(a1)+7,Y(u)+17,s[2],{fill:'#3b414c'});
  });
  perAnno(svg,W,H,L,R,T,B,a0,a1,X,function(a){
    var i=a-a0;
    return [String(a),[{c:'#0072BC',v:f0(100*G.hdd[i]/G.base.hdd),l:'scaldare ('+f0(G.hdd[i])+' gradi giorno)'},{c:'#F58220',v:f0(100*G.cdd[i]/G.base.cdd),l:'raffrescare ('+f0(G.cdd[i])+')'}]];
  });
  $('c-gradi').innerHTML='<div style="--c:#0072BC"><b>'+ult.hdd+'</b><span>freddo da scaldare in un anno dal 2020, contro 100 negli anni Ottanta</span></div>'+
    '<div style="--c:#F58220"><b>'+ult.cdd+'</b><span>caldo da raffrescare in un anno dal 2020, contro 100 negli anni Ottanta</span></div>';
  $('t-gradi').textContent='Rispetto agli anni Ottanta il freddo da scaldare è calato di circa un quarto, il caldo da raffrescare è triplicato';
  $('n-gradi').innerHTML='In gradi giorno: il freddo da scaldare passa da <b>'+f0(G.base.hdd)+'</b> in media negli anni Ottanta a <b>'+f0(G.oggi.hdd)+'</b> dal 2020; il caldo da raffrescare da <b>'+f0(G.base.cdd)+'</b> a <b>'+f0(G.oggi.cdd)+'</b>. Il freddo resta molto più grande del caldo. Sono un bisogno calcolato dalle temperature, non i consumi delle caldaie.';
  tabella($('tab-gradi'),['Anno','Scaldare','Raffrescare'],G.anni.map(function(a,i){return [String(a),f0(G.hdd[i]),f0(G.cdd[i])]}).reverse());
}
})();
