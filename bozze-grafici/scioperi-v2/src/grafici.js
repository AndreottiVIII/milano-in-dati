(function(){
'use strict';
var G=__GIORNI__, C=__CONTEGGI__;
var NS='http://www.w3.org/2000/svg';
function $(id){return document.getElementById(id)}
function el(t,a,p){var e=document.createElementNS(NS,t);for(var k in a)e.setAttribute(k,a[k]);if(p)p.appendChild(e);return e}
function tx(p,x,y,s,a){var e=el('text',Object.assign({x:x,y:y,'font-size':12,fill:'#3b414c'},a||{}),p);e.textContent=s;return e}
function halo(t){t.setAttribute('paint-order','stroke');t.setAttribute('stroke','#fff');t.setAttribute('stroke-width',3);t.setAttribute('stroke-linejoin','round');return t}
function f1(v){return v.toLocaleString('it-IT',{maximumFractionDigits:1})}
var ROSSO='#E30613',BL5='#0b3a6f',BL4='#1d64a8',BL3='#4f93cf',BL2='#8fbbe3',BL1='#cfe2f3',INK='#0b0d12',MUT='#5f6673',GR='#e6e8ec';
var GIORNI=['lunedì','martedì','mercoledì','giovedì','venerdì','sabato','domenica'];
var GB=['lun','mar','mer','gio','ven','sab','dom'];
var MESI=['gennaio','febbraio','marzo','aprile','maggio','giugno','luglio','agosto','settembre','ottobre','novembre','dicembre'];
function parti(s){var p=s.split('-').map(Number);var u=Date.UTC(p[0],p[1]-1,p[2]);return {a:p[0],m:p[1]-1,g:p[2],u:u,w:(new Date(u).getUTCDay()+6)%7,doy:(u-Date.UTC(p[0],0,1))/864e5}}
function data(s){var p=parti(s);return (p.g===1?'1°':p.g)+' '+MESI[p.m]+' '+p.a}
function conGiorno(s){return GIORNI[parti(s).w]+' '+data(s)}
function maiuscola(s){return s.charAt(0).toUpperCase()+s.slice(1)}
var TIPO=function(atm){return atm?'sciopero dell’ATM':'sciopero nazionale o generale'};

/* ---------- la casella ---------- */
var IDX={};G.giorni.forEach(function(g){IDX[g[0]]=g});
function rispondi(){
  var v=$('d').value,box=$('risp');
  function scrivi(grande,frase,piccolo){
    box.replaceChildren();
    if(grande){var b=document.createElement('b');b.textContent=grande;box.appendChild(b)}
    var s=document.createElement('span');s.textContent=frase;box.appendChild(s);
    if(piccolo){var m=document.createElement('small');m.textContent=piccolo;box.appendChild(m)}
  }
  if(!/^\d{4}-\d\d-\d\d$/.test(v))return scrivi('','Scegli una data.');
  if(v<'2014-01-01')return scrivi('','L’elenco comincia il 1° gennaio 2014.');
  if(v>G.al)return scrivi('','Qui non si sa: i dati si fermano al '+data(G.al)+'.');
  var prima=null;for(var i=G.giorni.length-1;i>=0;i--){if(G.giorni[i][0]<v){prima=G.giorni[i];break}}
  var ultimo=prima?'L’ultimo prima di quel giorno: '+conGiorno(prima[0])+'.':'';
  var q=maiuscola(conGiorno(v))+': ';
  if(IDX[v])return scrivi('Sì',q+(IDX[v][1]?'sciopero dell’ATM.':'sciopero nazionale o generale che toccava i mezzi ATM.'),ultimo);
  if(G.dubbi.indexOf(v)>=0)return scrivi('Forse',q+'c’era uno sciopero generale, ma l’elenco non dice se toccava l’ATM.',ultimo);
  if(G.saltati.indexOf(v)>=0)return scrivi('No',q+'uno sciopero era stato annunciato, poi è stato revocato, sospeso o spostato.',ultimo);
  scrivi('No',q+'nell’elenco non c’è nessuno sciopero che toccasse i mezzi ATM.',ultimo);
}
$('d').addEventListener('input',rispondi);$('d').addEventListener('change',rispondi);rispondi();

/* ---------- 1: ogni trattino un giorno, due modi di metterli in fila ---------- */
var vista='sett';
var FR=[[0,7],[177,185],[208,246],[303,309],[350,366]]; /* giorni dell'anno, su 366 */
function disegnaGiorni(){
  var svg=$('g-giorni'),W=343,L=34,sett=vista==='sett';
  var T=24,H=sett?660:T+13*32+22;
  svg.replaceChildren();svg.setAttribute('viewBox','0 0 '+W+' '+H);
  var g=el('g',{},svg),segni=[];
  if(sett){
    var ph=590,cw=(W-L)/7,t0=Date.UTC(2014,0,1),t1=Date.UTC(2027,0,1);
    var Y=function(u){return T+(u-t0)/(t1-t0)*ph};
    el('rect',{x:L+4*cw+1,y:T-4,width:cw-2,height:ph+36,fill:'#FFD500','fill-opacity':.25},g);
    GB.forEach(function(n,i){tx(g,L+(i+.5)*cw,13,n,{'text-anchor':'middle','font-weight':i===4?800:600,fill:INK})});
    for(var a=2014;a<=2026;a++){var y=Y(Date.UTC(a,0,1));el('line',{x1:L,x2:W,y1:y,y2:y,stroke:GR},g);if(a%2===0)tx(g,0,y+11,a,{fill:MUT})}
    G.giorni.forEach(function(r){var p=parti(r[0]),x=L+p.w*cw+7,y=Y(p.u);
      el('rect',{x:x,y:y-1.2,width:cw-14,height:2.4,rx:1,fill:r[1]?ROSSO:BL4},g);
      segni.push({r:r,x:x+(cw-14)/2,y:y,bx:x-1.5,by:y-3,bw:cw-11,bh:6})});
    C.per_giorno_della_settimana_lun_dom.mezzi_di_milano_giorni.forEach(function(n,i){
      tx(g,L+(i+.5)*cw,T+ph+24,n,{'text-anchor':'middle','font-weight':800,'font-size':i===4?22:15,fill:INK})});
    tx(g,L,H-4,'giorni di sciopero in tutto',{fill:MUT});
  }else{
    var rh=32,pw=W-L;
    var X=function(d){return L+d/366*pw};
    FR.forEach(function(f){el('rect',{x:X(f[0]),y:T-4,width:X(f[1])-X(f[0]),height:13*rh+4,fill:'#FFD500','fill-opacity':.3},g)});
    var st=[0,31,60,91,121,152,182,213,244,274,305,335];
    st.forEach(function(d,i){tx(g,X(d+15.5),13,'GFMAMGLASOND'.charAt(i),{'text-anchor':'middle',fill:MUT})});
    for(var i=0;i<13;i++){var y0=T+i*rh;el('line',{x1:L,x2:W,y1:y0+rh-3,y2:y0+rh-3,stroke:'#c9cdd4'},g);tx(g,0,y0+rh-8,2014+i,{fill:MUT})}
    G.giorni.forEach(function(r){var p=parti(r[0]),i=p.a-2014,yb=T+i*rh+rh-3,h=p.w===4?25:12,x=X(p.doy+(p.a%4&&p.m>1?1:0));
      el('rect',{x:x-1.3,y:yb-h,width:2.6,height:h,fill:r[1]?ROSSO:BL4},g);
      segni.push({r:r,x:x,y:yb-h/2,bx:x-3,by:yb-h-2,bw:6,bh:h+4})});
    tx(g,X(227),H-4,'agosto',{'text-anchor':'middle','font-weight':700,fill:INK});
  }
  var cur=el('rect',{x:0,y:0,width:0,height:0,fill:'none',stroke:INK,'stroke-width':1.5,opacity:0},svg);
  var hit=el('rect',{x:L,y:T-6,width:W-L,height:H-T-20,fill:'transparent','class':'vicino'},svg);
  hit.style.cursor='crosshair';
  var att=segni.length-1;
  function mostra(k,px,py){
    att=k;var s=segni[k];
    cur.setAttribute('x',s.bx);cur.setAttribute('y',s.by);cur.setAttribute('width',s.bw);cur.setAttribute('height',s.bh);cur.setAttribute('opacity',1);
    mostraTip(px,py,maiuscola(conGiorno(s.r[0])),[{v:TIPO(s.r[1]),l:'',c:s.r[1]?ROSSO:BL4}]);
  }
  function via(){cur.setAttribute('opacity',0);nascondiTip()}
  function su(e){
    var b=svg.getBoundingClientRect(),x=(e.clientX-b.left)*W/b.width,y=(e.clientY-b.top)*W/b.width,best=-1,bd=18*18;
    segni.forEach(function(s,k){
      var dx=s.x-x,dy=s.y-y,d=sett?dx*dx*.4+dy*dy:dx*dx+dy*dy*.4;
      if(d<bd){bd=d;best=k}});
    if(best<0)via();else mostra(best,e.pageX,e.pageY);
  }
  hit.addEventListener('pointermove',su);hit.addEventListener('pointerdown',su);
  hit.addEventListener('pointerleave',function(e){if(e.pointerType==='mouse')via()});
  svg.setAttribute('tabindex','0');
  svg.onkeydown=function(e){
    var k=e.key;if(k!=='ArrowLeft'&&k!=='ArrowRight'&&k!=='ArrowUp'&&k!=='ArrowDown')return;e.preventDefault();
    var n=Math.max(0,Math.min(segni.length-1,att+(k==='ArrowLeft'||k==='ArrowUp'?-1:1))),b=svg.getBoundingClientRect(),s=segni[n];
    mostra(n,b.left+window.scrollX+s.x*b.width/W,b.top+window.scrollY+s.y*b.width/W);
  };
  svg.onblur=via;

  $('k-fr').hidden=sett;
  $('t-giorni').textContent=sett?'La colonna del venerdì si riempie da sola':'Ad agosto il vuoto: nessuno sciopero in tredici anni';
  $('l-giorni').textContent=sett?'Come si legge: sette colonne, da lunedì a domenica. In alto il 2014, in basso il 2026. Più trattini ha una colonna, più si è scioperato in quel giorno. Tocca un trattino per la data.'
    :'Come si legge: una riga per anno, da gennaio a dicembre. I trattini alti sono i venerdì. Le fasce gialle sono i periodi in cui nei trasporti non si può scioperare. Tocca un trattino.';
  $('n-giorni').textContent=sett?'Venerdì o lunedì, attaccati al fine settimana: '+Math.round(100*(C.per_giorno_della_settimana_lun_dom.mezzi_di_milano_giorni[4]+C.per_giorno_della_settimana_lun_dom.mezzi_di_milano_giorni[0])/C.giorni)+' giorni di sciopero su 100. Di sabato e domenica, '+(C.per_giorno_della_settimana_lun_dom.mezzi_di_milano_giorni[5]+C.per_giorno_della_settimana_lun_dom.mezzi_di_milano_giorni[6])+' in tutto.'
    :'Ad agosto nessun giorno di sciopero in tredici anni. I mesi con più giorni sono marzo ('+C.per_mese_gen_dic[2]+'), ottobre ('+C.per_mese_gen_dic[9]+') e novembre ('+C.per_mese_gen_dic[10]+').';
  if(sett){
    var righe=C.per_anno.map(function(a){var c=[0,0,0,0,0,0,0];G.giorni.forEach(function(r){var p=parti(r[0]);if(p.a===a.anno)c[p.w]++});return [a.anno].concat(c)});
    righe.push(['Totale'].concat(C.per_giorno_della_settimana_lun_dom.mezzi_di_milano_giorni));
    tabella($('tab-giorni'),['Anno'].concat(GB),righe);
  }else{
    var ven=[0,0,0,0,0,0,0,0,0,0,0,0];G.giorni.forEach(function(r){var p=parti(r[0]);if(p.w===4)ven[p.m]++});
    tabella($('tab-giorni'),['Mese','Giorni di sciopero','di venerdì'],MESI.map(function(m,i){return [m,C.per_mese_gen_dic[i],ven[i]]}));
  }
}
function cambia(v){
  vista=v;
  Array.prototype.forEach.call(document.querySelectorAll('.anni button'),function(b){b.setAttribute('aria-pressed',b.dataset.v===v)});
  nascondiTip();disegnaGiorni();
}
Array.prototype.forEach.call(document.querySelectorAll('.anni button'),function(b){b.addEventListener('click',function(){cambia(b.dataset.v)})});
Array.prototype.forEach.call(document.querySelectorAll('.hl a[data-vista]'),function(a){a.addEventListener('click',function(){cambia(a.dataset.vista)})});
disegnaGiorni();

/* ---------- 2: quattro elenchi ---------- */
(function(){
  var S=C.per_giorno_della_settimana_lun_dom;
  var RIGHE=[['Mezzi di Milano',S.mezzi_di_milano_giorni,'giorni'],['Solo gli scioperi dell’ATM',S.solo_atm_giorni,'giorni'],
    ['Treni Trenord',S.trenord_giorni,'giorni'],['Italia, tutti i trasporti',S.italia_trasporti_proclamazioni,'proclamazioni']];
  var svg=$('g-confronto'),W=343,T=20,bl=70,cw=W/7;
  svg.setAttribute('viewBox','0 0 '+W+' '+(T+RIGHE.length*bl-8));
  GB.forEach(function(n,i){tx(svg,(i+.5)*cw,12,n,{'text-anchor':'middle','font-weight':i===4?800:600,fill:INK})});
  RIGHE.forEach(function(r,k){
    var y=T+k*bl,tot=r[1].reduce(function(a,b){return a+b},0);
    var t=tx(svg,0,y+16,r[0],{'font-weight':800,'font-size':13,fill:INK});
    var s=el('tspan',{'font-weight':400,'font-size':12,fill:MUT,dx:6},t);s.textContent=tot.toLocaleString('it-IT',{useGrouping:'always'})+' '+r[2];
    r[1].forEach(function(n,i){
      var q=100*n/tot,f=q<8?BL1:q<15?BL2:q<25?BL3:q<40?BL4:BL5,x=i*cw;
      var c=el('g',{},svg);
      el('rect',{x:x+1,y:y+23,width:cw-2,height:38,fill:f},c);
      tx(c,x+cw/2,y+47,Math.round(q)+'%',{'text-anchor':'middle','font-size':13,'font-weight':i===4?800:600,fill:q>=25?'#fff':INK});
      agganciaTip(c,r[0]+', '+GIORNI[i],[{v:n.toLocaleString('it-IT'),l:r[2]+' su '+tot.toLocaleString('it-IT',{useGrouping:'always'})+' ('+f1(q)+'%)'}]);
    });
  });
  tabella($('tab-confronto'),['Elenco'].concat(GB),RIGHE.map(function(r){return [r[0]].concat(r[1].map(function(n){return n.toLocaleString('it-IT',{useGrouping:'always'})}))}));
})();

/* ---------- 3: anno per anno ---------- */
(function(){
  var A=C.per_anno,svg=$('g-anni'),W=343,H=262,L=22,T=38,B=22,max=25,cw=(W-L)/A.length,bw=17;
  svg.setAttribute('viewBox','0 0 '+W+' '+H);
  var Y=function(v){return T+(max-v)/max*(H-T-B)},X=function(i){return L+i*cw+(cw-bw)/2};
  [0,10,20].forEach(function(v){el('line',{x1:L,x2:W,y1:Y(v),y2:Y(v),stroke:v?GR:'#9aa1ad'},svg);tx(svg,L-5,Y(v)+4,v,{'text-anchor':'end',fill:MUT})});
  function cima(x,y,w,h){var r=Math.min(4,h);return 'M'+x+','+(y+h)+'V'+(y+r)+'q0,-'+r+' '+r+',-'+r+'h'+(w-2*r)+'q'+r+',0 '+r+','+r+'V'+(y+h)+'Z'}
  A.forEach(function(a,i){
    var g=el('g',{},svg),x=X(i),y=Y(a.giorni),s=a.annunciati_e_saltati;
    el('rect',{x:L+i*cw,y:T,width:cw,height:H-T-B,fill:'transparent'},g);
    if(s){el('rect',{x:x,y:y,width:bw,height:Y(0)-y,fill:BL4},g);
      var h=Y(0)-Y(s)-2;el('path',{d:cima(x,y-2-h,bw,h),fill:BL2},g)}
    else el('path',{d:cima(x,y,bw,Y(0)-y),fill:BL4},g);
    tx(svg,L+i*cw+cw/2,H-6,'’'+String(a.anno).slice(2),{'text-anchor':'middle',fill:MUT});
    agganciaTip(g,String(a.anno),[{v:String(a.giorni),l:'giorni di sciopero',c:BL4},{v:String(a.di_venerdi),l:'di venerdì'},{v:String(a.solo_atm),l:'dell’ATM'},{v:String(s),l:'annunciati e saltati',c:BL2}]);
  });
  function media(da,a){var z=A.filter(function(r){return r.anno>=da&&r.anno<=a});return z.reduce(function(s,r){return s+r.giorni},0)/z.length}
  var fine=A[A.length-1].anno;
  [[2014,2020,0,6,'start'],[2021,fine,7,A.length-1,'end']].forEach(function(p){
    var m=media(p[0],p[1]),x1=L+p[2]*cw+1,x2=L+(p[3]+1)*cw-1,xt=p[4]==='start'?x1:x2;
    el('line',{x1:x1,x2:x2,y1:Y(m),y2:Y(m),stroke:'#fff','stroke-width':4,'pointer-events':'none'},svg);
    el('line',{x1:x1,x2:x2,y1:Y(m),y2:Y(m),stroke:INK,'stroke-width':2,'pointer-events':'none'},svg);
    tx(svg,xt,12,p[0]+'-'+p[1],{'text-anchor':p[4],fill:MUT});
    tx(svg,xt,28,'media '+f1(m)+' l’anno',{'text-anchor':p[4],'font-weight':800,fill:INK});
  });
  /* due soli numeri sulle colonne: il minimo e il massimo */
  var val=A.map(function(r){return r.giorni});
  [val.indexOf(Math.min.apply(null,val)),val.indexOf(Math.max.apply(null,val))].forEach(function(i){
    var r=A[i],tot=r.giorni+r.annunciati_e_saltati;
    halo(tx(svg,L+i*cw+cw/2,Y(tot)-(r.annunciati_e_saltati?7:5),r.giorni,{'text-anchor':'middle','font-weight':800,fill:INK,'pointer-events':'none'}));
  });
  tabella($('tab-anni'),['Anno','Giorni fatti','di venerdì','solo ATM','saltati'],A.map(function(a){return [a.anno,a.giorni,a.di_venerdi,a.solo_atm,a.annunciati_e_saltati]}));
})();
})();
