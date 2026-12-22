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
var INK='#0b0d12',INK2='#3b414c',MUT='#5f6673',GR='#e6e8ec',SOLE='#FFD500',VAR='#dfe2e8',GRIG='#4a505c',BLU='#0072BC',ORA='#F58220',VIOLA='#7B3FA0';
var MESI=['gennaio','febbraio','marzo','aprile','maggio','giugno','luglio','agosto','settembre','ottobre','novembre','dicembre'];
var BREVI=['gen','feb','mar','apr','mag','giu','lug','ago','set','ott','nov','dic'];

fetch(DATA+'sole.json',{cache:'no-cache'}).then(function(r){if(!r.ok)throw new Error('dati');return r.json()}).then(function(D){
  try{pagina(D)}catch(e){console.error(e);$('hl').innerHTML='<p>Errore nella pagina: '+e.message+'</p>'}
}).catch(function(e){$('hl').innerHTML='<p>Dati non caricati: '+e.message+'</p>'});

/* ---------- aiuti sulle date ---------- */
function indice(a,m,g){return Math.round((Date.UTC(a,m-1,g)-Date.UTC(a,0,1))/864e5)}
function daIndice(a,i){var d=new Date(Date.UTC(a,0,1+i));return {m:d.getUTCMonth()+1,g:d.getUTCDate()}}
function giorniMese(a,m){return new Date(Date.UTC(a,m,0)).getUTCDate()}
function primoDi(g){return g===1?'1°':String(g)}
function dataLunga(a,m,g){return primoDi(g)+' '+MESI[m-1]+' '+a}
function dataIso(s){var p=s.split('-').map(Number);return dataLunga(p[0],p[1],p[2])}
function quota(D,a,m,g){var c=D.calendario[a];if(!c)return -1;var v=c[indice(a,m,g)];return v==null?-1:v}
function classe(q){return q>=60?{n:'sereno',N:'Sereno',c:SOLE}:q<20?{n:'grigio',N:'Grigio',c:GRIG}:{n:'variabile',N:'Variabile',c:VAR}}

function pagina(D){
  var N=D.num,y0=D.primo,y1=D.ultimo;
  var natale=D.feste.filter(function(f){return f.m===12&&f.g===25})[0];
  var top=D.anni.slice().sort(function(a,b){return b.s-a.s})[0];
  var dic=D.mesi[11],lug=D.mesi[6];
  var volte=Math.round(lug.kwh/dic.kwh);
  var cards=[
    {c:SOLE,h:'t-cal',n:f0(N.sereni),p:'<b>giorni sereni</b> in un anno, in media dal '+y0+' al '+y1+'.'},
    {c:GRIG,h:'t-mesi',n:f0(N.grigi),p:'<b>giorni grigi</b> in un anno, in media.'},
    {c:BLU,h:'t-luce',n:'1/'+volte,p:'la luce che arriva a terra in un giorno di <b>dicembre</b>, rispetto a un giorno di luglio.'},
    {c:VIOLA,h:'t-feste',n:natale.grigi+' <small>su '+natale.n+'</small>',p:'i <b>Natali grigi</b> dal '+y0+'; quelli sereni sono stati '+natale.sereni+'.'},
    {c:'var(--m2)',h:'t-cal',n:f0(N.fila_grigi.n),p:'i <b>giorni grigi di fila</b> più lunghi, a novembre '+N.fila_grigi.da.slice(0,4)+'.'},
    {c:ORA,h:'t-anni',n:f0(top.s),p:'i giorni sereni del <b>'+top.a+'</b>, l’anno che ne ha avuti di più dal '+y0+'.'}
  ];
  $('hl').innerHTML=cards.map(function(t){return '<a href="#'+t.h+'" style="--c:'+t.c+'"><b class="n">'+t.n+'</b><p>'+t.p+'</p><span class="vai">↓ il grafico</span></a>'}).join('');
  var vm=document.querySelector('.v[data-v="mancanti"]');if(vm)vm.textContent=f0(N.giorni_periodo-N.giorni_misurati);
  var scegli=casella(D);
  grafCal(D,scegli);grafMesi(D);grafLuce(D);grafFeste(D);grafAnni(D);
}

/* ---------- la casella «Che cielo c'era?» e lo stesso giorno negli altri anni ---------- */
function casella(D){
  var sg=$('s-g'),sm=$('s-m'),sa=$('s-a');
  var fine=D.a.split('-').map(Number),aMax=fine[0];
  function opzioni(sel,voci){sel.innerHTML=voci.map(function(v){return '<option value="'+v[0]+'">'+v[1]+'</option>'}).join('')}
  var anni=[];for(var a=aMax;a>=D.primo;a--)anni.push([a,a]);
  opzioni(sa,anni);opzioni(sm,MESI.map(function(m,i){return [i+1,m]}));
  function riempiGiorni(g){
    var n=giorniMese(+sa.value,+sm.value),v=[];for(var i=1;i<=n;i++)v.push([i,i]);
    opzioni(sg,v);sg.value=Math.min(g,n);
  }
  /* si parte dal giorno di oggi nell'ultimo anno intero */
  var oggi=new Date();
  sa.value=D.ultimo;sm.value=oggi.getMonth()+1;riempiGiorni(oggi.getDate());
  function mostra(){
    var a=+sa.value,m=+sm.value,g=+sg.value,iso=a+'-'+String(m).padStart(2,'0')+'-'+String(g).padStart(2,'0');
    var q=quota(D,a,m,g),altri=[];
    for(var y=D.primo;y<=aMax;y++){if(g>giorniMese(y,m))continue;var v=quota(D,y,m,g);if(v>=0)altri.push({a:y,q:v})}
    var h;
    if(iso>D.a)h='<span class="parola">Non ancora</span><p>I dati aperti arrivano al '+dataIso(D.a)+'. Per il '+dataLunga(a,m,g)+' la misura non c’è ancora.</p>';
    else if(D.esclusi.indexOf(iso)>=0)h='<span class="parola">Giorno escluso</span><p>Il '+dataLunga(a,m,g)+' tutti i sensori segnano quasi zero luce: la misura è sospetta e l’abbiamo lasciata fuori. Vedi i limiti dei dati in fondo.</p>';
    else if(q<0)h='<span class="parola">Senza misura</span><p>Per il '+dataLunga(a,m,g)+' non c’è una misura completa da nessun sensore.</p>';
    else{
      var k=classe(q),n=+D.n_sensori[a].charAt(indice(a,m,g));
      var piu=altri.filter(function(x){return x.a!==a&&x.q>q}).length,tot=altri.filter(function(x){return x.a!==a}).length;
      h='<span class="parola">'+k.N+'</span>'+
        '<div class="barra" aria-hidden="true"><i style="width:'+(q/80*100)+'%"></i><s style="left:25%"></s><s style="left:75%"></s></div>'+
        '<div class="tacche" aria-hidden="true"><span style="left:0">0%</span><span style="left:25%">grigio 20%</span><span style="left:75%">sereno 60%</span><span style="left:100%">80%</span></div>'+
        '<p>Il '+dataLunga(a,m,g)+' a Milano è arrivato a terra '+(q===0?'lo ':q===1||q===8||q===11||(q>=80&&q<90)?'l’':'il ')+'<b>'+q+'%</b> della luce possibile ('+(n===1?'un sensore':n+' sensori')+'). Lo stesso giorno ha avuto più luce in <b>'+piu+'</b> degli altri '+tot+' anni.</p>';
    }
    $('esito').innerHTML=h;
    stessoGiorno(D,altri,a,m,g);
  }
  function cambia(){riempiGiorni(+sg.value);mostra()}
  sm.addEventListener('change',cambia);sa.addEventListener('change',cambia);sg.addEventListener('change',mostra);
  mostra();
  return function(a,m,g){sa.value=a;sm.value=m;riempiGiorni(g);mostra()};
}

function stessoGiorno(D,altri,anno,m,g){
  var svg=$('g-giorno'),W=343,L=10,R=10,T=34,R0=6.5,PIT=14,MAX=80;
  svg.replaceChildren();
  var X=function(q){return L+Math.min(q,MAX)/MAX*(W-L-R)};
  /* pallini impilati senza toccarsi */
  var messi=[];
  altri.slice().sort(function(p,q){return p.q-q.q||p.a-q.a}).forEach(function(d){
    var x=X(d.q),k=0;
    while(messi.some(function(o){return Math.abs(o.x-x)<PIT-1&&o.k===k}))k++;
    messi.push({x:x,k:k,d:d});
  });
  var alto=messi.reduce(function(s,o){return Math.max(s,o.k)},0)+1;
  var base=T+alto*PIT,H=base+22;
  svg.setAttribute('viewBox','0 0 '+W+' '+H);
  var g0=el('g',{},svg);
  el('rect',{x:L-R0,y:T-12,width:X(20)-L+R0,height:base-T+12,fill:'#eceef2'},g0);
  el('rect',{x:X(60),y:T-12,width:X(MAX)-X(60)+R0,height:base-T+12,fill:'#fff6c2'},g0);
  tx(g0,L-R0+2,14,'grigio',{fill:INK,'font-weight':700});
  tx(g0,W-R+R0-2,14,'sereno',{fill:INK,'font-weight':700,'text-anchor':'end'});
  el('line',{x1:L-R0,x2:W-R+R0,y1:base+1,y2:base+1,stroke:'#9aa1ad'},g0);
  [0,20,40,60,80].forEach(function(v){tx(g0,X(v),H-4,v+'%',{'text-anchor':v===0?'start':v===80?'end':'middle',fill:MUT})});
  var scelto=null;
  messi.forEach(function(o){
    var y=base-R0-1-o.k*PIT,k=classe(o.d.q),p=el('g',{},svg);
    el('circle',{cx:o.x,cy:y,r:R0,fill:k.c,stroke:k.n==='variabile'?'#8a929e':'#fff','stroke-width':1},p);
    agganciaTip(p,dataLunga(o.d.a,m,g),[{c:k.c,v:o.d.q+'%',l:'della luce possibile: '+k.n}]);
    if(o.d.a===anno)scelto={x:o.x,y:y};
  });
  if(scelto){
    el('circle',{cx:scelto.x,cy:scelto.y,r:R0+2.5,fill:'none',stroke:INK,'stroke-width':2.5,'pointer-events':'none'},svg);
    halo(tx(svg,Math.min(W-22,Math.max(22,scelto.x)),scelto.y-13,String(anno),{'text-anchor':'middle','font-weight':800,fill:INK,'font-size':13,'pointer-events':'none'}));
  }
  var gr=altri.filter(function(x){return x.q<20}).length,se=altri.filter(function(x){return x.q>=60}).length;
  $('t-giorno').textContent='Il '+primoDi(g)+' '+MESI[m-1]+' è stato sereno '+se+(se===1?' volta':' volte')+' e grigio '+gr+(gr===1?' volta':' volte')+', su '+altri.length+' anni';
  tabella($('tab-giorno'),['Anno','Luce arrivata','Cielo'],altri.slice().reverse().map(function(d){return [String(d.a),d.q+'%',classe(d.q).n]}));
}

/* ---------- 1: il calendario ---------- */
function grafCal(D,scegli){
  var svg=$('g-cal'),W=343,L=34,R=1,T=18,RH=11,y0=D.primo,y1=D.ultimo,n=y1-y0+1,H=T+n*RH+2;
  svg.setAttribute('viewBox','0 0 '+W+' '+H);
  var dx=(W-L-R)/366,g=el('g',{},svg);
  MESI.forEach(function(m,i){tx(g,L+(indice(2023,i+1,15))*dx,12,m.charAt(0).toUpperCase(),{'text-anchor':'middle',fill:MUT})});
  var paths={};paths[SOLE]='';paths[VAR]='';paths[GRIG]='';
  for(var a=y0;a<=y1;a++){
    var c=D.calendario[a],y=T+(a-y0)*RH,i=0;
    while(i<c.length){
      if(c[i]<0){i++;continue}
      var col=classe(c[i]).c,j=i+1;
      while(j<c.length&&c[j]>=0&&classe(c[j]).c===col)j++;
      paths[col]+='M'+(L+i*dx).toFixed(2)+','+(y+1)+'h'+((j-i)*dx).toFixed(2)+'v'+(RH-2)+'h-'+((j-i)*dx).toFixed(2)+'z';
      i=j;
    }
    if((a-y0)%5===0||a===y1){if(!(a!==y1&&y1-a<3))tx(g,0,y+9.5,a,{fill:MUT})}
  }
  [VAR,SOLE,GRIG].forEach(function(col){el('path',{d:paths[col],fill:col,'shape-rendering':'crispEdges'},g)});
  /* le due file più lunghe */
  [D.num.fila_grigi,D.num.fila_sereni].forEach(function(f){
    var p=f.da.split('-').map(Number),y=T+(p[0]-y0)*RH,x=L+indice(p[0],p[1],p[2])*dx;
    el('rect',{x:x-1,y:y-.5,width:f.n*dx+2,height:RH+1,fill:'none',stroke:'#fff','stroke-width':3.5},g);
    el('rect',{x:x-1,y:y-.5,width:f.n*dx+2,height:RH+1,fill:'none',stroke:INK,'stroke-width':2},g);
  });
  var cur=el('rect',{x:0,y:0,width:4,height:RH+2,fill:'none',stroke:INK,'stroke-width':1.5,opacity:0},svg);
  var hit=el('rect',{x:L,y:T,width:W-L-R,height:n*RH,fill:'transparent','class':'vicino'},svg);hit.style.cursor='crosshair';
  function trova(e){
    var r=svg.getBoundingClientRect(),x=(e.clientX-r.left)*W/r.width,y=(e.clientY-r.top)*W/r.width;
    var a=Math.max(y0,Math.min(y1,y0+Math.floor((y-T)/RH))),i=Math.max(0,Math.min(D.calendario[a].length-1,Math.floor((x-L)/dx)));
    return {a:a,i:i,d:daIndice(a,i),q:D.calendario[a][i]};
  }
  function su(e){
    var t=trova(e),k=t.q<0?null:classe(t.q);
    cur.setAttribute('x',L+t.i*dx-1.5);cur.setAttribute('y',T+(t.a-y0)*RH-1);cur.setAttribute('opacity',1);
    mostraTip(e.pageX,e.pageY,dataLunga(t.a,t.d.m,t.d.g),[k?{c:k.c,v:t.q+'%',l:'della luce possibile: '+k.n}:{v:'–',l:'senza misura'}]);
  }
  hit.addEventListener('pointermove',su);hit.addEventListener('pointerdown',su);
  hit.addEventListener('pointerleave',function(e){if(e.pointerType==='mouse'){cur.setAttribute('opacity',0);nascondiTip()}});
  hit.addEventListener('click',function(e){var t=trova(e);scegli(t.a,t.d.m,t.d.g)});
  $('t-cal').textContent='In un anno Milano ha in media '+D.num.sereni+' giorni sereni e '+D.num.grigi+' grigi: i grigi si addensano d’inverno';
  var fg=D.num.fila_grigi,fs=D.num.fila_sereni;
  $('n-cal').innerHTML='Le file più lunghe: <b>'+fg.n+' giorni grigi</b> di seguito, dal '+dataIso(fg.da)+' al '+dataIso(fg.a)+'; <b>'+fs.n+' giorni sereni</b>, dal '+dataIso(fs.da)+' al '+dataIso(fs.a)+'. Un tocco sul calendario porta quel giorno anche nella casella in alto.';
  tabella($('tab-cal'),['Anno','Sereni','Variabili','Grigi','Misurati'],D.anni.slice().reverse().map(function(x){
    var v=D.calendario[x.a].filter(function(q){return q>=0}),s=v.filter(function(q){return q>=60}).length,gr=v.filter(function(q){return q<20}).length;
    return [String(x.a),String(s),String(v.length-s-gr),String(gr),String(v.length)]}));
}

/* ---------- 2a: sereni e grigi per mese ---------- */
function grafMesi(D){
  var svg=$('g-mesi'),W=343,L=30,T=8,Bt=22,H=300,M=D.mesi,cw=(W-L)/12,bw=cw-5,alt=H-T-Bt;
  svg.setAttribute('viewBox','0 0 '+W+' '+H);
  var Y=function(v){return T+(100-v)/100*alt},g=el('g',{},svg);
  [0,25,50,75,100].forEach(function(v){tx(g,L-5,Y(v)+4,v,{'text-anchor':'end',fill:MUT});el('line',{x1:L,x2:W,y1:Y(v),y2:Y(v),stroke:GR},g)});
  M.forEach(function(m,i){
    var x=L+i*cw+(cw-bw)/2,c=el('g',{},svg),vari=100-m.s-m.g;
    el('rect',{x:L+i*cw,y:T,width:cw,height:alt,fill:'transparent'},c);
    el('rect',{x:x,y:Y(m.s),width:bw,height:Y(0)-Y(m.s),fill:SOLE},c);
    el('rect',{x:x,y:Y(100-m.g)+1,width:bw,height:Math.max(Y(m.s)-Y(100-m.g)-2,0),fill:VAR},c);
    el('rect',{x:x,y:Y(100),width:bw,height:Math.max(Y(100-m.g)-Y(100)-1,1),fill:GRIG},c);
    tx(c,x+bw/2,Y(0)-6,Math.round(m.s),{'text-anchor':'middle',fill:INK,'font-weight':700});
    var hg=Y(100-m.g)-Y(100);
    if(hg>=17)tx(c,x+bw/2,Y(100)+13,Math.round(m.g),{'text-anchor':'middle',fill:'#fff','font-weight':700});
    else tx(c,x+bw/2,Y(100-m.g)+13,Math.round(m.g),{'text-anchor':'middle',fill:INK,'font-weight':700});
    tx(c,x+bw/2,H-6,BREVI[i],{'text-anchor':'middle',fill:MUT});
    agganciaTip(c,MESI[i]+', su cento giorni',[{c:SOLE,v:f0(m.s),l:'sereni'},{c:VAR,v:f0(vari),l:'variabili'},{c:GRIG,v:f0(m.g),l:'grigi'}]);
  });
  var mg=M.indexOf(M.slice().sort(function(a,b){return b.g-a.g})[0]),ms=M.indexOf(M.slice().sort(function(a,b){return b.s-a.s})[0]);
  $('t-mesi').textContent=MESI[mg].charAt(0).toUpperCase()+MESI[mg].slice(1)+' è il mese più grigio ('+f0(M[mg].g)+' giorni su 100), '+MESI[ms]+' il più sereno ('+f0(M[ms].s)+' su 100)';
  $('n-mesi').innerHTML='Il numero in basso sono i giorni sereni su cento, quello in alto i grigi. A '+MESI[ms]+' i giorni grigi sono <b>meno di '+Math.ceil(M[ms].g)+' su 100</b>; a dicembre sono '+f0(M[11].g)+'.';
  tabella($('tab-mesi'),['Mese','Sereni su 100','Variabili','Grigi','Giorni contati'],M.map(function(m,i){return [MESI[i],f1(m.s),f1(100-m.s-m.g),f1(m.g),f0(m.n)]}));
}

/* ---------- 2b: la luce senza atmosfera e a terra ---------- */
function grafLuce(D){
  var svg=$('g-luce'),W=343,L=32,R=44,T=20,RH=28,M=D.mesi,H=T+12*RH+22,MAX=12;
  svg.setAttribute('viewBox','0 0 '+W+' '+H);
  var X=function(v){return L+8+v/MAX*(W-L-R-12)},g=el('g',{},svg);
  [0,4,8,12].forEach(function(v){el('line',{x1:X(v),x2:X(v),y1:T-4,y2:H-20,stroke:v?GR:'#9aa1ad'},g);tx(g,X(v),H-5,v===12?'12 kWh':v,{'text-anchor':v===12?'end':'middle',fill:MUT})});
  tx(g,W,12,'arriva',{'text-anchor':'end',fill:MUT});
  M.forEach(function(m,i){
    var y=T+i*RH+RH/2,c=el('g',{},svg),p=Math.round(100*m.kwh/m.h0),est=i===6||i===11;
    el('rect',{x:0,y:y-RH/2,width:W,height:RH,fill:'transparent'},c);
    tx(c,0,y+4,BREVI[i],{fill:INK,'font-weight':est?800:400,'font-size':13});
    el('line',{x1:X(m.kwh),x2:X(m.h0),y1:y,y2:y,stroke:'#c9ced6','stroke-width':3},c);
    el('circle',{cx:X(m.h0),cy:y,r:5.5,fill:'#fff',stroke:MUT,'stroke-width':2},c);
    el('circle',{cx:X(m.kwh),cy:y,r:6,fill:SOLE,stroke:INK,'stroke-width':1.5},c);
    if(est){
      halo(tx(c,X(m.kwh)-10,y+4,f1(m.kwh),{'text-anchor':'end',fill:INK,'font-weight':700}));
      halo(tx(c,X(m.h0)+(i===6?-10:10),y+(i===6?-7:4),f1(m.h0),{'text-anchor':i===6?'end':'start',fill:INK2}));
    }
    tx(c,W,y+4,p+'%',{'text-anchor':'end',fill:INK,'font-weight':est?800:600,'font-size':13});
    agganciaTip(c,MESI[i]+', un giorno medio',[{c:SOLE,v:f1(m.kwh)+' kWh',l:'arrivati a terra'},{v:f1(m.h0)+' kWh',l:'senza atmosfera'},{v:p+'%',l:'della luce possibile'}]);
  });
  var lug=M[6],dic=M[11],pl=Math.round(100*lug.kwh/lug.h0),pd=Math.round(100*dic.kwh/dic.h0);
  $('t-luce').textContent='A dicembre arriva a terra un '+(Math.round(lug.kwh/dic.kwh)===6?'sesto':'quinto')+' della luce di luglio: '+f1(dic.kwh)+' kWh al giorno contro '+f1(lug.kwh);
  $('n-luce').innerHTML='Non è solo il sole basso: a luglio arriva a terra il <b>'+pl+'%</b> della luce possibile, a dicembre il <b>'+pd+'%</b>. In un anno arrivano circa <b>'+f0(D.num.kwh_anno)+' kWh</b> per metro quadro.';
  tabella($('tab-luce'),['Mese','A terra (kWh)','Senza atmosfera','Arriva'],M.map(function(m,i){return [MESI[i],f1(m.kwh),f1(m.h0),Math.round(100*m.kwh/m.h0)+'%']}));
}

/* ---------- 3: le feste ---------- */
function grafFeste(D){
  var svg=$('g-feste'),W=343,F=D.feste,RH=44,T=4,H=T+F.length*RH+20;
  svg.setAttribute('viewBox','0 0 '+W+' '+H);
  /* lo zero è il centro dei giorni variabili */
  var sin=0,des=0;F.forEach(function(f){var v=f.n-f.grigi-f.sereni;sin=Math.max(sin,f.grigi+v/2);des=Math.max(des,f.sereni+v/2)});
  var M=Math.ceil(Math.max(sin,des)),cx=W/2,u=(W/2-22)/M,g=el('g',{},svg);
  el('line',{x1:cx,x2:cx,y1:T,y2:H-20,stroke:'#9aa1ad','stroke-dasharray':'3 3'},g);
  F.forEach(function(f,i){
    var y=T+i*RH,v=f.n-f.grigi-f.sereni,x0=cx-v/2*u,c=el('g',{},svg);
    el('rect',{x:0,y:y,width:W,height:RH,fill:'transparent'},c);
    tx(c,0,y+15,f.nome,{fill:INK,'font-weight':700,'font-size':13});
    if(f.grigi)el('rect',{x:x0-f.grigi*u,y:y+21,width:f.grigi*u-1,height:16,fill:GRIG},c);
    el('rect',{x:x0+1,y:y+21,width:Math.max(v*u-2,0),height:16,fill:VAR},c);
    el('rect',{x:x0+v*u,y:y+21,width:f.sereni*u,height:16,fill:SOLE},c);
    halo(tx(c,x0-f.grigi*u-5,y+33.5,f.grigi,{'text-anchor':'end',fill:INK,'font-weight':700,'font-size':13}));
    halo(tx(c,x0+(v+f.sereni)*u+5,y+33.5,f.sereni,{fill:INK,'font-weight':700,'font-size':13}));
    agganciaTip(c,f.nome+', '+f.n+' anni misurati',[{c:GRIG,v:String(f.grigi),l:'volte grigio'},{c:VAR,v:String(v),l:'variabile'},{c:SOLE,v:String(f.sereni),l:'sereno'}]);
  });
  tx(g,0,H-4,'← volte grigio',{fill:MUT});
  tx(g,W,H-4,'volte sereno →',{fill:MUT,'text-anchor':'end'});
  var nat=F.filter(function(f){return f.m===12&&f.g===25})[0],fer=F.filter(function(f){return f.m===8})[0];
  $('t-feste').textContent='A Natale il cielo è stato grigio '+nat.grigi+' volte su '+nat.n+', sereno '+nat.sereni;
  $('n-feste').innerHTML='A Ferragosto '+(fer.grigi?'è stato grigio '+fer.grigi+' volte':'non è mai stato grigio')+': sereno <b>'+fer.sereni+' volte su '+fer.n+'</b>. In tutto dicembre sono grigi '+f0(D.mesi[11].g)+' giorni su 100; il 25 ne conta '+f0(100*nat.grigi/nat.n)+', ma con '+nat.n+' anni soli la differenza può essere un caso.';
  tabella($('tab-feste'),['Festa','Grigio','Variabile','Sereno','Anni'],F.map(function(f){return [f.nome,String(f.grigi),String(f.n-f.grigi-f.sereni),String(f.sereni),String(f.n)]}));
}

/* ---------- 4: i tre sensori ---------- */
function grafAnni(D){
  var svg=$('g-anni'),W=343,H=260,L=30,R=10,T=14,Bt=22,y0=D.primo,y1=D.ultimo,LO=50,HI=200;
  svg.setAttribute('viewBox','0 0 '+W+' '+H);
  var X=function(a){return L+5+(a-y0)/(y1-y0)*(W-L-R-5)},Y=function(v){return T+(HI-v)/(HI-LO)*(H-T-Bt)},g=el('g',{},svg);
  [50,100,150,200].forEach(function(v){el('line',{x1:L,x2:W-R+5,y1:Y(v),y2:Y(v),stroke:v===LO?'#9aa1ad':GR},g);tx(g,L-5,Y(v)+4,v,{'text-anchor':'end',fill:MUT})});
  [1999,2005,2010,2015,2020,2025].forEach(function(a){tx(g,X(a),H-5,a,{'text-anchor':a===y0?'start':a===y1?'end':'middle',fill:MUT})});
  var SERIE=[['via Juvara',BLU],['Lambrate',ORA],['Brera','#00A19A']],V={};
  SERIE.forEach(function(s){
    var m={};D.sensori[s[0]].forEach(function(r){m[r[0]]=r});V[s[0]]=m;
    var d='',penna=false;
    for(var a=y0;a<=y1;a++){
      if(!m[a]){penna=false;continue}
      d+=(penna?'L':'M')+X(a).toFixed(1)+','+Y(m[a][1]).toFixed(1);penna=true;
    }
    el('path',{d:d,fill:'none',stroke:s[1],'stroke-width':2,'stroke-linejoin':'round','stroke-linecap':'round'},g);
    D.sensori[s[0]].forEach(function(r){el('circle',{cx:X(r[0]),cy:Y(r[1]),r:3.5,fill:s[1],stroke:'#fff','stroke-width':1},g)});
  });
  function estremi(a){var v=SERIE.map(function(s){return V[s[0]][a]?V[s[0]][a][1]:null}).filter(function(x){return x!=null});return [Math.min.apply(null,v),Math.max.apply(null,v)]}
  var e22=estremi(2022),j24=V['via Juvara'][2024][1],b24=estremi(2024);
  halo(tx(g,X(2022),Y(e22[1])-8,'2022',{'text-anchor':'middle','font-weight':800,fill:INK}));
  halo(tx(g,X(2024)-7,Y(j24)+10,'2024, via Juvara: '+j24,{'text-anchor':'end','font-weight':700,fill:INK}));
  var cur=el('line',{x1:0,x2:0,y1:T,y2:H-Bt,stroke:INK,'stroke-width':1,opacity:0},svg);
  var hit=el('rect',{x:L,y:0,width:W-L,height:H,fill:'transparent','class':'vicino'},svg);hit.style.cursor='crosshair';
  function su(e){
    var r=svg.getBoundingClientRect(),x=(e.clientX-r.left)*W/r.width;
    var a=Math.max(y0,Math.min(y1,Math.round(y0+(x-L-5)/(W-L-R-5)*(y1-y0))));
    cur.setAttribute('x1',X(a));cur.setAttribute('x2',X(a));cur.setAttribute('opacity',.45);
    mostraTip(e.pageX,e.pageY,'Giorni sereni nel '+a,SERIE.map(function(s){return {c:s[1],v:V[s[0]][a]?String(V[s[0]][a][1]):'–',l:s[0]}}));
  }
  hit.addEventListener('pointermove',su);hit.addEventListener('pointerdown',su);
  hit.addEventListener('pointerleave',function(e){if(e.pointerType==='mouse'){cur.setAttribute('opacity',0);nascondiTip()}});
  $('t-anni').textContent='Il 2022 è tra gli anni più sereni per tutti e tre i sensori, il 2024 segna per tutti un passo indietro';
  $('n-anni').innerHTML='Con il valore di mezzo dei sensori il 2022 ha <b>'+D.anni.filter(function(x){return x.a===2022})[0].s+' giorni sereni</b>. Presi uno per uno: da '+e22[0]+' a '+e22[1]+'. Nel 2024 invece da '+b24[0]+' a '+b24[1]+'. Sul lungo periodo i sensori <b>non concordano</b>: da questi numeri non si può dire se il cielo di Milano si stia schiarendo.';
  var righe=[];for(var a=y1;a>=y0;a--)righe.push([String(a)].concat(SERIE.map(function(s){return V[s[0]][a]?String(V[s[0]][a][1]):'–'})));
  tabella($('tab-anni'),['Anno','via Juvara','Lambrate','Brera'],righe);
}
})();
