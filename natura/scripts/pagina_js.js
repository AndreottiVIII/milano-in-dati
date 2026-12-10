/* ---------- in alto ---------- */
var NOMEG={'uccelli':'Uccelli','piante':'Piante','insetti':'Insetti','mammiferi':'Mammiferi','rettili e anfibi':'Rettili e anfibi','funghi':'Funghi','altri':'Altri animali'};
function nice(mx,k){var raw=mx/k,p=Math.pow(10,Math.floor(Math.log(raw)/Math.LN10)),f=raw/p,u=f<=1?1:f<=2?2:f<=5?5:10;return u*p}
function ultimo(a){return a[a.length-1]}
function mesePiu(m){var b=0;m.forEach(function(v,i){if(v>m[b])b=i});return b}
function specieNome(k){var s=SBY[k];if(s)return nm(s);var c=D.cal_nomi&&D.cal_nomi[k];if(c)return c.it?cap(c.it):c.sci;return null}
function nomeDa(o){return o.it?cap(o.it):o.sci}

function highlights(){
  var A=D.anni,Y=D.meta.anni,n=Y.length,tot=D.meta.n,g=gtot('uccelli'),i15=0,i24=Y.indexOf(2024);
  var q=N.slice().sort(function(a,b){return b.specie-a.specie})[0];
  var al=D.alieni,al0=al.top[0];
  var maxm=mesePiu(D.mesi_tutti);
  var H=[
    {c:C.m2,h:'t-anni',n:f0(Math.round(tot/1000))+'<small>&nbsp;mila</small>',p:'segnalazioni di animali e piante dentro i confini del Comune, dal '+Y[0]+' al '+ultimo(Y)+'.'},
    {c:C.m3,h:'t-gruppi',n:f0(D.meta.specie),p:'specie diverse: '+f0(gtot('piante').specie)+' di piante, '+f0(gtot('insetti').specie)+' di insetti, '+f0(g.specie)+' di uccelli, '+f0(gtot('mammiferi').specie)+' di mammiferi.'},
    {c:C.m4,h:'t-gruppi',n:f0(Math.round(100*g.n/tot))+'<small>&nbsp;su 100</small>',p:'segnalazioni sono di uccelli. I mammiferi sono '+f1(100*gtot('mammiferi').n/tot).replace('.',',')+' su 100.'},
    {c:C.m5,h:'t-persone',n:'×'+f0(Math.round(A.n[i24]/A.n[i15])),p:'le segnalazioni in un anno: '+f0(A.n[i24])+' nel 2024 contro '+f0(A.n[i15])+' nel '+Y[0]+'. Le persone che segnalano su iNaturalist: da '+f0(A.persone_inat[i15])+' a '+f0(A.persone_inat[i24])+'.'},
    {c:C.ora,h:'t-cal',n:MESI[maxm],p:'è il mese con più segnalazioni ('+f0(D.mesi_tutti[maxm])+'). Il più povero è '+MESI[D.mesi_tutti.indexOf(Math.min.apply(null,D.mesi_tutti))]+'.'},
    {c:C.teal,h:'t-alieni',n:f0(Math.round(100*al.quota))+'<small>&nbsp;su 100</small>',p:'segnalazioni sono di specie arrivate da fuori. La più vista: '+(al0.it||al0.sci).toLowerCase()+' ('+f0(al0.n)+').'}
  ];
  $('hl').innerHTML=H.map(function(t){return '<a href="#'+t.h+'" style="--c:'+t.c+'"><b class="n">'+t.n+'</b><p>'+t.p+'</p><span class="vai">↓ il grafico</span></a>'}).join('');
}

/* ---------- 1. anni ---------- */
function anni(){
  var A=D.anni,Y=D.meta.anni,n=Y.length,W=width('ch-anni'),H=270,m={l:42,r:6,t:30,b:26},pw=W-m.l-m.r,ph=H-m.t-m.b;
  var mx=Math.max.apply(null,A.n),stp=nice(mx,5),top=Math.ceil(mx/stp)*stp;
  function X(i){return m.l+i*pw/n}function Yv(v){return m.t+ph-v/top*ph}
  var st=pw/n,bw=Math.min(44,st*0.78),s=svgOpen(W,H),imx=A.n.indexOf(mx);
  for(var t=0;t<=top;t+=stp){s+=L(m.l,Yv(t),W-m.r,Yv(t),t?C.grid:C.axis);s+=T(m.l-6,Yv(t)+4,f0(t),{a:'end',c:'m'})}
  var lab='';
  Y.forEach(function(a,i){
    var x=X(i)+(st-bw)/2,y0=0,tp='<b>'+a+'</b><br>Segnalazioni: '+f0(A.n[i]);
    SO.forEach(function(k){var v=A.fonti[k][i];if(!v)return;s+='<rect x="'+r1(x)+'" y="'+r1(Yv(y0+v))+'" width="'+r1(bw)+'" height="'+r1(Yv(y0)-Yv(y0+v)+0.4)+'" fill="'+SC[k]+'"/>';y0+=v;tp+='<br>'+sw(SC[k])+SN[k]+': '+f0(v)});
    s+='<rect x="'+r1(X(i))+'" y="'+m.t+'" width="'+r1(st)+'" height="'+ph+'" fill="transparent"'+tip(tp)+'/>';
    if((a-Y[0])%2===0)lab+=T(x+bw/2,H-8,a,{a:'middle',c:'m'});
    var show=(i===0)||(i===n-1)||(i===imx);
    if(show)lab+=T(x+bw/2,Yv(A.n[i])-6,f0(A.n[i]),{a:'middle',c:'k'});
  });
  $('ch-anni').innerHTML=s+lab+'</svg>';
  $('lg-anni').innerHTML=SO.map(function(k){return '<span>'+sw(SC[k])+SN[k]+'</span>'}).join('');
  var i24=Y.indexOf(2024),i25=n-1;
  $('t-anni').textContent='Le segnalazioni sono passate da '+f0(A.n[0])+' nel '+Y[0]+' a '+f0(A.n[i24])+' nel 2024';
  $('nt-anni').innerHTML='Il numero dipende da chi manda i dati. Il calo del 2025 viene soprattutto dall’atlante degli uccelli nidificanti, che arriva al 2024 ('+f0(A.fonti.atlanti[i24])+' segnalazioni nel 2024, '+f0(A.fonti.atlanti[i25])+' nel 2025). Le piante di Pl@ntNet passano da '+f0(A.fonti.plantnet[Y.indexOf(2022)])+' nel 2022 a '+f0(A.fonti.plantnet[Y.indexOf(2023)])+' nel 2023: non sappiamo se sia un calo vero o dipenda da come i dati arrivano a GBIF. L’anno 2026 non c’è: è incompleto.';
}

/* ---------- 1b. persone ---------- */
function persone(){
  var A=D.anni,Y=D.meta.anni,n=Y.length,W=width('ch-persone'),H=240,m={l:40,r:100,t:16,b:26},pw=W-m.l-m.r,ph=H-m.t-m.b;
  var e=A.persone_ebird,g=A.persone_inat,mx=Math.max.apply(null,e.concat(g)),stp=nice(mx,4),top=Math.ceil(mx/stp)*stp;
  function X(i){return m.l+i*pw/(n-1)}function Yv(v){return m.t+ph-v/top*ph}
  var s=svgOpen(W,H);
  for(var t=0;t<=top;t+=stp){s+=L(m.l,Yv(t),W-m.r,Yv(t),t?C.grid:C.axis);s+=T(m.l-6,Yv(t)+4,f0(t),{a:'end',c:'m'})}
  function linea(v,col){return '<path d="'+v.map(function(y,i){return (i?'L':'M')+r1(X(i))+' '+r1(Yv(y))}).join('')+'" fill="none" stroke="'+col+'" stroke-width="3" stroke-linejoin="round" stroke-linecap="round"/>'}
  s+=linea(e,SC.ebird)+linea(g,SC.inat);
  Y.forEach(function(a,i){
    if((a-Y[0])%5===0)s+=T(X(i),H-8,a,{a:i===0?'start':i===n-1?'end':'middle',c:'m'});
    s+='<circle cx="'+r1(X(i))+'" cy="'+r1(Yv(e[i]))+'" r="3.5" fill="'+SC.ebird+'"/><circle cx="'+r1(X(i))+'" cy="'+r1(Yv(g[i]))+'" r="3.5" fill="'+SC.inat+'"/>';
    s+='<rect x="'+r1(X(i)-pw/(n-1)/2)+'" y="'+m.t+'" width="'+r1(pw/(n-1))+'" height="'+ph+'" fill="transparent"'+tip('<b>'+a+'</b><br>'+sw(SC.ebird)+'eBird: '+f0(e[i])+' persone, '+f0(A.n_ebird[i])+' segnalazioni<br>'+sw(SC.inat)+'iNaturalist: '+f0(g[i])+' persone, '+f0(A.n_inat[i])+' segnalazioni')+'/>';
  });
  var ye=Yv(e[n-1]),yg=Yv(g[n-1]),sw_=Math.abs(ye-yg)<16;
  s+=T(X(n-1)+10,(sw_&&ye>yg?ye+8:ye)+4,'<tspan class="b" style="fill:'+SC.ebird+'">eBird '+f0(e[n-1])+'</tspan>');
  s+=T(X(n-1)+10,(sw_&&yg>=ye?yg+8:sw_?yg-8:yg)+4,'<tspan class="b" style="fill:'+SC.inat+'">iNaturalist '+f0(g[n-1])+'</tspan>');
  $('ch-persone').innerHTML=s+'</svg>';
  var pe0=A.n_ebird[0]/e[0],pe1=A.n_ebird[n-1]/e[n-1];
  $('t-persone').textContent='Le persone che segnalano sono molte di più: su iNaturalist da '+f0(g[0])+' nel '+Y[0]+' a '+f0(g[n-1])+' nel '+Y[n-1];
  $('nt-persone').innerHTML='Più segnalazioni non vuol dire più animali: vuol dire più gente che guarda e fotografa. Su eBird ogni persona segnala in media '+f0(pe0)+' volte in un anno nel '+Y[0]+' e '+f0(pe1)+' nel '+Y[n-1]+'. Pl@ntNet e gli atlanti non indicano chi segnala: non si possono contare.';
}

/* ---------- 2. gruppi ---------- */
function gruppi(){
  var G=D.gruppi.filter(function(g){return g.n>0}),W=width('ch-gruppi'),rh=46,H=G.length*rh+4,mx=G[0].n,s=svgOpen(W,H);
  G.forEach(function(g,i){
    var y=i*rh+2,col=gcol(g.id),bw=Math.max(3,(W-2)*g.n/mx);
    s+=T(0,y+14,NOMEG[g.id],{c:'b'})+T(tw(NOMEG[g.id],13,true)+8,y+14,f0(g.n)+' segnalazioni · '+f0(g.specie)+' specie',{c:'m'});
    s+=hbar(0,bw,y+22,14,col,tip('<b>'+NOMEG[g.id]+'</b><br>'+f0(g.n)+' segnalazioni<br>'+f0(g.specie)+' specie diverse'));
  });
  $('ch-gruppi').innerHTML=s+'</svg>';
  var u=gtot('uccelli'),p=gtot('piante'),tot=D.meta.n;
  $('t-gruppi').textContent=Math.round(100*u.n/tot)+' segnalazioni su 100 sono di uccelli; le piante hanno più specie ('+f0(p.specie)+' contro '+f0(u.specie)+') ma molte meno segnalazioni';
}

function barreSpecie(id,gruppiL,righeFn){
  /* righeFn: ritorna [{gr:'nome gruppo', col, righe:[{nome,n,tp}]}] */
  var W=width(id),blocchi=righeFn(),mx=0;blocchi.forEach(function(b){b.righe.forEach(function(r){mx=Math.max(mx,r.n)})});
  var y=2,s='';
  blocchi.forEach(function(b){
    s+='<rect x="0" y="'+(y+3)+'" width="12" height="12" rx="2" fill="'+b.col+'"/>'+T(18,y+14,b.gr,{c:'b'});y+=24;
    b.righe.forEach(function(r){
      var bw=Math.max(3,(W-2)*r.n/mx);
      s+=T(0,y+12,esc(r.nome),{c:'k'})+T(W,y+12,f0(r.n),{a:'end',c:'m'});
      s+=hbar(0,bw,y+18,11,b.col,tip(r.tp));y+=36;
    });
    y+=4;
  });
  $(id).innerHTML=svgOpen(W,y)+s+'</svg>';
}
function campioni(){
  var ordine=['uccelli','piante','insetti','mammiferi','rettili e anfibi'];
  barreSpecie('ch-campioni',null,function(){return ordine.map(function(g){return{gr:NOMEG[g],col:gcol(g),righe:D.campioni[g].map(function(o){return{nome:nomeDa(o),n:o.n,tp:'<b>'+esc(nomeDa(o))+'</b><br>'+esc(o.sci)+'<br>'+f0(o.n)+' segnalazioni'}})}})});
  var c=D.campioni;
  $('t-campioni').textContent='La più vista è la '+nomeDa(c.uccelli[0]).toLowerCase()+' ('+f0(c.uccelli[0].n)+'); tra le piante '+nomeDa(c.piante[0]).toLowerCase()+', tra gli insetti '+nomeDa(c.insetti[0]).toLowerCase();
}

/* ---------- 3. calendario ---------- */
function calendario(){
  var W=width('ch-cal'),lw=Math.min(150,Math.max(104,Math.round(W*0.42))),cw=(W-lw-2)/12,rh=24,gh=26,s='',y=0;
  function scala(v,mx){if(!v)return '#eef0f3';var r=v/mx;return r<0.1?'#eef0f3':r<0.3?BL[0]:r<0.55?BL[1]:r<0.8?BL[2]:r<1?BL[3]:BL[4]}
  function trunc(t,w){if(tw(t,13)<=w)return t;while(t.length>3&&tw(t+'…',13)>w)t=t.slice(0,-1);return t+'…'}
  var HEAD='';for(var i=0;i<12;i++)HEAD+=T(lw+i*cw+cw/2,12,ML[i],{a:'middle',c:'m'});
  s+=HEAD;y=20;
  function intest(t){s+=T(0,y+17,t,{c:'b'});y+=gh}
  function riga(nome,m,col,nota){
    var mx=Math.max.apply(null,m),n=sum(m);
    var ord=m.map(function(v,i){return[v,i]}).sort(function(a,b){return b[0]-a[0]}).slice(0,3);
    var tp='<b>'+esc(nome)+'</b><br>'+f0(n)+' segnalazioni<br>Più segnalazioni in: '+ord.map(function(o){return MESI[o[1]]+' ('+f0(o[0])+')'}).join(', ');
    s+='<g'+tip(tp)+'>'+T(0,y+16,esc(trunc(nome,lw-8)),{c:col||''});
    for(var i=0;i<12;i++)s+='<rect x="'+r1(lw+i*cw+1)+'" y="'+(y+2)+'" width="'+r1(cw-2)+'" height="'+(rh-4)+'" rx="2" fill="'+scala(m[i],mx)+'"/>';
    s+='<rect x="0" y="'+y+'" width="'+W+'" height="'+rh+'" fill="transparent"/></g>';y+=rh;
  }
  intest('Per confronto: tutte le segnalazioni');
  riga('Tutti gli uccelli',D.mesi_gruppo.uccelli,'b');riga('Tutte le piante',D.mesi_gruppo.piante,'b');
  var gr=[['anno','Si vedono tutto l’anno'],['estate','Arrivano per l’estate'],['inverno','Passano l’inverno'],['fiori','Piante: quando si fotografano']];
  gr.forEach(function(g){
    intest(g[1]);
    D.cal[g[0]].forEach(function(k){var sp=SBY[k];riga(specieNome(k),sp.m)});
  });
  $('ch-cal').innerHTML=svgOpen(W,y+2)+s+'</svg>';
  function primo(l){return l.map(function(k){return SBY[k]}).sort(function(a,b){return b.n-a.n})[0]}
  var e=primo(D.cal.estate),iv=primo(D.cal.inverno);
  $('t-cal').textContent='Il '+nm(e).toLowerCase()+' si segnala soprattutto in '+MESI[mesePiu(e.m)]+' e quasi mai d’inverno; il '+nm(iv).toLowerCase()+' fa il contrario';
  var mu=D.mesi_gruppo.uccelli.map(function(v,i){return[v,i]}).sort(function(x,y){return y[0]-x[0]}).slice(0,3).map(function(o){return MESI[o[1]]});
  $('nt-cal').textContent='Alcuni mesi hanno più segnalazioni di altri in ogni caso: per gli uccelli '+elenco(mu)+' (righe di confronto). Per questo anche le specie che ci sono tutto l’anno hanno caselle scure in quei mesi. Le specie sono scelte con una regola: tra gli uccelli con almeno 300 segnalazioni, le sei più concentrate in estate (giugno-agosto) e le sei più concentrate in inverno (dicembre-febbraio); tra le piante, quattro con il picco in mesi diversi.';
}

/* ---------- mappe dei quartieri ---------- */
function proj(W){
  var k=Math.cos(45.46*Math.PI/180),x0=1e9,x1=-1e9,y0=1e9,y1=-1e9;
  function anelli(f){var g=f.geometry;return g.type==='Polygon'?g.coordinates:[].concat.apply([],g.coordinates)}
  N.forEach(function(o){anelli(o.f).forEach(function(rg){rg.forEach(function(p){var x=p[0]*k,y=p[1];if(x<x0)x0=x;if(x>x1)x1=x;if(y<y0)y0=y;if(y>y1)y1=y})})});
  var sc=(W-2)/(x1-x0);
  return{H:Math.ceil((y1-y0)*sc)+2,
   path:function(f){return anelli(f).map(function(rg){return 'M'+rg.map(function(p){return r1(1+(p[0]*k-x0)*sc)+' '+r1(1+(y1-p[1])*sc)}).join('L')+'Z'}).join('')},
   bb:function(f){var a=1e9,b=-1e9,c=1e9,d=-1e9;anelli(f).forEach(function(rg){rg.forEach(function(q){var x=1+(q[0]*k-x0)*sc,y=1+(y1-q[1])*sc;a=Math.min(a,x);b=Math.max(b,x);c=Math.min(c,y);d=Math.max(d,y)})});return{x:(a+b)/2,y:(c+d)/2,w:b-a,h:d-c}}};
}
/* disegna la mappa; col(o) ritorna il colore; tp(o) il testo al tocco; etich: nomi da scrivere */
function disegnaMappa(id,col,tp,etich){
  var W=width(id),P=proj(W),H=P.H,s=svgOpen(W,H),sS='';
  N.forEach(function(o){var isS=o.i===sel;
    var el='<path d="'+P.path(o.f)+'" fill="'+col(o)+'" stroke="'+(isS?C.ink:'#fff')+'" stroke-width="'+(isS?3:0.8)+'" stroke-linejoin="round" data-n="'+o.i+'"'+tip(tp(o))+' style="cursor:pointer"/>';
    if(isS)sS=el;else s+=el});
  s+=sS;
  var pl=placer(W,H,4),lab='',ld='';
  (etich||[]).forEach(function(o){var b=P.bb(o.f),r=pl.place(b.x,b.y,o.sn,3,['u','d','r','l','ur','ul','dr','dl']);ld+=lead(b.x,b.y,r);lab+=T(r.x,r.y,esc(o.sn),{c:'halo',st:'font-size:13px;pointer-events:none'})});
  if(sel&&(etich||[]).indexOf(BY[sel])<0){var o=BY[sel],b=P.bb(o.f),r=pl.place(b.x,b.y,o.sn,3,['u','d','r','l']);ld+=lead(b.x,b.y,r);lab+=T(r.x,r.y,esc(o.sn),{c:'halo',st:'font-size:13px;pointer-events:none'})}
  $(id).innerHTML=s+ld+lab+'</svg>';
}
function clsNome(i){return i===0?'meno di '+f0(TH[0]):i===4?f0(TH[3])+' o più':f0(TH[i-1])+' – '+f0(TH[i]-1)}

function mappa(){
  var cnt=[0,0,0,0,0],poco=0;N.forEach(function(o){if(o.cl<0)poco++;else cnt[o.cl]++});
  var top=N.slice().sort(function(a,b){return b.dens-a.dens}).slice(0,3).filter(function(o){return !o.poco});
  function tp(o){return '<b>'+esc(o.sn)+'</b><br>'+f0(o.oss)+' segnalazioni, '+f0(o.specie)+' specie<br>'+(o.km2?f0(o.dens)+' per km²':'')+(o.poco?'<br>pochi dati':'')}
  disegnaMappa('ch-mappa',function(o){return o.cl<0?'#d5d8de':BL[o.cl]},tp,top);
  $('lg-mappa').innerHTML=BL.map(function(c,i){return '<span><i style="background:'+c+';border:1px solid #d0d3d9"></i>'+clsNome(i)+' <b>&nbsp;'+cnt[i]+'</b></span>'}).join('')+(poco?'<span><i style="background:#d5d8de"></i>pochi dati <b>&nbsp;'+poco+'</b></span>':'');
  var d=N.filter(function(o){return !o.poco}).map(function(o){return o.dens}).sort(function(a,b){return a-b}),med=d[Math.floor(d.length/2)];
  $('t-mappa').textContent='Si segnala da '+f0(d[0])+' a '+f0(d[d.length-1])+' volte per chilometro quadrato: in testa ci sono quartieri molto piccoli';
  $('nt-mappa').innerHTML='Mediana dei quartieri: '+f0(med)+' segnalazioni per km². In testa '+elenco(top.map(function(o){return o.sn}))+', tutti sotto il mezzo chilometro quadrato: bastano poche segnalazioni per farli salire. La mappa dice dove si guarda, non dove vivono gli animali.';
}

function sforzo(){
  var P=N.filter(function(o){return o.oss>0}),W=width('ch-sforzo'),H=300,m={l:44,r:10,t:12,b:40},pw=W-m.l-m.r,ph=H-m.t-m.b;
  var x0=Math.log(8)/Math.LN10,x1=Math.log(30000)/Math.LN10,mxs=Math.max.apply(null,P.map(function(o){return o.specie})),stp=nice(mxs,4),yt=Math.ceil(mxs/stp)*stp;
  function X(v){return m.l+(Math.log(v)/Math.LN10-x0)/(x1-x0)*pw}function Yv(v){return m.t+ph-v/yt*ph}
  var s=svgOpen(W,H);
  for(var t=0;t<=yt;t+=stp){s+=L(m.l,Yv(t),W-m.r,Yv(t),t?C.grid:C.axis);s+=T(m.l-6,Yv(t)+4,f0(t),{a:'end',c:'m'})}
  [100,1000,10000].forEach(function(v){s+=L(X(v),m.t,X(v),m.t+ph,C.grid)+T(X(v),m.t+ph+16,f0(v),{a:'middle',c:'m'})});
  s+=T(m.l+pw/2,H-4,'segnalazioni (ogni tacca vale 10 volte la precedente)',{a:'middle',c:'m'});
  s+=T(m.l,m.t-1,'specie diverse',{c:'m'});
  var pl=placer(W,H,2);P.forEach(function(o){pl.block(X(o.oss)-6,Yv(o.specie)-6,X(o.oss)+6,Yv(o.specie)+6)});
  var dots='',sS='';
  P.forEach(function(o){var isS=o.i===sel;
    var el='<circle cx="'+r1(X(o.oss))+'" cy="'+r1(Yv(o.specie))+'" r="'+(isS?7:5)+'" fill="'+C.m4+'" fill-opacity="'+(isS?1:0.8)+'" stroke="'+(isS?C.ink:'#fff')+'" stroke-width="'+(isS?2.5:1.2)+'" data-n="'+o.i+'"'+tip('<b>'+esc(o.sn)+'</b><br>'+f0(o.oss)+' segnalazioni<br>'+f0(o.specie)+' specie')+'/>';
    if(isS)sS=el;else dots+=el});
  var lab='',ld='',nom=P.slice().sort(function(a,b){return b.specie-a.specie}).slice(0,3);
  if(sel&&nom.indexOf(BY[sel])<0)nom.push(BY[sel]);
  nom.forEach(function(o){var x=X(o.oss),y=Yv(o.specie),r=pl.place(x,y,o.sn,5,['l','ul','u','dl','d']);ld+=lead(x,y,r);lab+=T(r.x,r.y,esc(o.sn),{c:'halo',st:'font-size:13px;pointer-events:none'})});
  $('ch-sforzo').innerHTML=s+dots+sS+ld+lab+'</svg>';
  var b=nom[0];
  $('t-sforzo').textContent='Il quartiere con più specie è '+b.sn+' ('+f0(b.specie)+'): ma è anche dove si guarda di più';
  $('nt-sforzo').textContent='I punti stanno quasi tutti su una fila: più si guarda, più specie compaiono. Un quartiere con tante specie è soprattutto un quartiere dove si è guardato molto, non per forza il più ricco di natura.';
}

/* ---------- 5. specie introdotte ---------- */
function alieni(){
  var al=D.alieni,an=al.top.filter(function(o){return o.g!=='piante'}).slice(0,8),pi=al.top.filter(function(o){return o.g==='piante'}).slice(0,5);
  function riga(o){return{nome:nomeDa(o),n:o.n,tp:'<b>'+esc(nomeDa(o))+'</b><br>'+esc(o.sci)+'<br>'+f0(o.n)+' segnalazioni, in '+o.anni+' anni su 11'}}
  var W=width('ch-alieni'),bl=[];
  /* una barra per specie, colore del gruppo */
  var mx=al.top[0].n,y=2,s='';
  [['Animali',an],['Piante',pi]].forEach(function(b){
    s+=T(0,y+14,b[0],{c:'b'});y+=24;
    b[1].forEach(function(o){var r=riga(o),bw=Math.max(3,(W-2)*o.n/mx);
      s+=T(0,y+12,esc(r.nome),{c:'k'})+T(W,y+12,f0(o.n),{a:'end',c:'m'});
      s+=hbar(0,bw,y+18,11,gcol(o.g),tip(r.tp));y+=36});
    y+=4});
  $('ch-alieni').innerHTML=svgOpen(W,y)+s+'</svg>';
  var gg=[];al.top.forEach(function(o){if(gg.indexOf(o.g)<0&&(an.concat(pi)).indexOf(o)>=0)gg.push(o.g)});
  $('lg-alieni').innerHTML=gg.map(function(g){return '<span>'+sw(gcol(g))+NOMEG[g]+'</span>'}).join('');
  var a0=al.top[0];
  $('t-alieni').textContent='Il '+(a0.it||a0.sci).toLowerCase()+' è la specie introdotta più segnalata: '+f0(a0.n)+' volte';
  $('nt-alieni').innerHTML='Nei dati ci sono '+f0(al.specie)+' specie dell’elenco ufficiale delle specie introdotte in Italia, per '+f0(al.n)+' segnalazioni: '+f0(Math.round(100*al.quota))+' su 100. Molte sono piante da giardino e da viale; tra gli animali spiccano il parrocchetto, l’ibis sacro, lo scoiattolo grigio e le testuggini d’acqua. Introdotta non vuol dire dannosa.';
}

/* ---------- scelta: una specie ---------- */
function trovaSp(k){
  var r=S.filter(function(s){return nz(nm(s))===k||nz(s.sci)===k});
  return r.length?r[0]:null;
}
function schedaSp(){
  var box=$('ris-sp');
  if(!selSp){box.innerHTML='Scegli una specie dal menu, oppure scrivi le prime lettere.';$('fig-sp').style.display='none';return}
  var s=selSp,tot=D.meta.n;$('fig-sp').style.display='block';
  var nq=Object.keys(s.q).length,m=mesePiu(s.m);
  box.innerHTML='<b class="big">'+esc(nm(s))+'</b><i>'+esc(s.sci)+'</i> · '+esc(NOMEG[s.g]||s.g).toLowerCase()+(s.alien?' · specie introdotta':'')+'<p>'+f0(s.n)+' segnalazioni dal '+D.meta.anni[0]+' al '+ultimo(D.meta.anni)+', in '+nq+' quartieri su '+N.length+'. Il mese con più segnalazioni è '+MESI[m]+'.</p>';
  /* mesi */
  var W=width('ch-sp-mesi'),H=150,mm={l:2,r:2,t:22,b:22},pw=W-4,ph=H-mm.t-mm.b,mx=Math.max.apply(null,s.m),st=pw/12,bw=st*0.7,sv=svgOpen(W,H);
  s.m.forEach(function(v,i){var h=v/mx*ph,x=mm.l+i*st+(st-bw)/2;
    sv+='<rect x="'+r1(x)+'" y="'+r1(mm.t+ph-h)+'" width="'+r1(bw)+'" height="'+r1(Math.max(h,v?2:0))+'" fill="'+gcol(s.g)+'"'+tip('<b>'+MESI[i]+'</b><br>'+f0(v)+' segnalazioni')+'/>';
    sv+=T(x+bw/2,H-6,ML[i],{a:'middle',c:'m'});
    if(i===m)sv+=T(x+bw/2,mm.t+ph-h-5,f0(v),{a:'middle',c:'k'})});
  sv+=L(mm.l,mm.t+ph,W-mm.r,mm.t+ph,C.axis);
  $('ch-sp-mesi').innerHTML=sv+'</svg>';
  /* mappa */
  var v=Object.keys(s.q).map(function(k){return s.q[k]}).sort(function(a,b){return a-b}),n=v.length,th=n>4?[1,2,3].map(function(k){return v[Math.round(k*n/4)]}):[];
  var cls=function(c){if(!c)return -1;var i=0;while(i<th.length&&c>=th[i])i++;return i};
  var pal=['#cfe2f3','#8fbbe3','#4f93cf','#0b3a6f'];
  disegnaMappa('ch-sp-mappa',function(o){var c=s.q[o.i]||0,i=cls(c);return i<0?'#eef0f3':pal[Math.min(i,3)]},function(o){var c=s.q[o.i]||0;return '<b>'+esc(o.sn)+'</b><br>'+(c?f0(c)+' segnalazioni di questa specie':'mai segnalata qui')+'<br>('+f0(o.oss)+' segnalazioni in tutto)'},[]);
  var lg=th.length?'meno di '+th[0]+', '+th[0]+'–'+(th[1]-1)+', '+th[1]+'–'+(th[2]-1)+', '+th[2]+' o più':'';
  $('lg-sp').innerHTML='<span>'+sw('#eef0f3')+'mai segnalata</span>'+pal.map(function(c,i){var t=th.length?(i===0?'meno di '+th[0]:i===3?th[2]+' o più':th[i-1]+'–'+(th[i]-1)):'';return th.length?'<span><i style="background:'+c+';border:1px solid #d0d3d9"></i>'+t+'</span>':''}).join('');
  $('src-sp').textContent='Segnalazioni di questa specie per quartiere (le prime 300 specie per segnalazioni). Dove si guarda di più compaiono più segnalazioni di tutto: confronta con la mappa «Dove si guarda».';
}

/* ---------- scelta: un quartiere ---------- */
function schedaQ(){
  var box=$('ris');
  if(!sel){box.innerHTML='Scrivi il nome di un quartiere, oppure toccalo su una mappa.';return}
  var o=BY[sel],ord=N.filter(function(x){return !x.poco}).sort(function(a,b){return b.dens-a.dens}),rk=ord.indexOf(o)+1;
  var h='<b class="big">'+esc(o.sn)+'</b>'+f0(o.oss)+' segnalazioni di '+f0(o.specie)+' specie diverse'+(o.km2?', '+f0(o.dens)+' per chilometro quadrato'+(rk?' (il '+rk+'° quartiere su '+ord.length+')':''):'')+'.';
  if(o.poco)h+='<p>Qui ci sono pochissimi dati: si guarda poco, non vuol dire che ci sia poca natura.</p>';
  else{h+='<p>Più segnalate:</p><ol>'+o.top.slice(0,5).map(function(t){return '<li>'+esc(nomeDa(t))+' ('+f0(t.n)+')</li>'}).join('')+'</ol>'}
  box.innerHTML=h;
}

function setupFinder(){
  function msg(h,id){$(id).innerHTML=h}
  var q=$('q');
  function trova(k){var m=N.filter(function(x){return nz(x.n)===k||nz(x.sn)===k});return m.length===1?m[0]:null}
  q.addEventListener('input',function(){var k=nz(q.value),c=k?trova(k):null;if(c)pick(c.i,false);else if(!k)pick(null,false)});
  q.addEventListener('change',function(){var k=nz(q.value);if(!k)return;var c=trova(k);if(c){pick(c.i,true);return}
    var m=N.filter(function(x){return nz(x.n).indexOf(k)===0||nz(x.sn).indexOf(k)===0});
    if(m.length===1)pick(m[0].i,true);else if(m.length>1)msg('Ci sono più quartieri che iniziano così: '+m.slice(0,6).map(function(x){return esc(x.sn)}).join(', ')+(m.length>6?'…':'')+'. Scrivi qualche lettera in più.','ris');
    else msg('Non trovo «'+esc(q.value)+'» tra gli 88 quartieri. Controlla come è scritto, oppure tocca un quartiere sulla mappa.','ris')});
  document.addEventListener('click',function(e){var p=e.target.closest&&e.target.closest('[data-n]');if(p)pick(+p.getAttribute('data-n'),true)});
  var qs=$('q-sp');
  qs.addEventListener('input',function(){var k=nz(qs.value),s=k?trovaSp(k):null;if(s){pickSp(s,false)}});
  qs.addEventListener('change',function(){var k=nz(qs.value);if(!k)return;var s=trovaSp(k);if(s){pickSp(s,true);return}
    var m=S.filter(function(x){return nz(nm(x)).indexOf(k)===0});
    if(m.length===1)pickSp(m[0],true);else if(m.length>1)msg('Ce ne sono più di una: '+m.slice(0,6).map(function(x){return esc(nm(x))}).join(', ')+(m.length>6?'…':'')+'. Scrivi qualche lettera in più.','ris-sp');
    else msg('Non trovo «'+esc(qs.value)+'» tra le 300 specie più segnalate. Prova con un altro nome.','ris-sp')});
  /* partenza: la specie estiva più segnalata */
  var d=D.cal.estate.map(function(k){return SBY[k]}).sort(function(a,b){return b.n-a.n})[0];
  selSp=d;qs.value=nm(d);
}
function pick(id,scrivi){
  sel=id;
  if(scrivi){var c=BY[id];$('q').value=c?c.sn:''}
  RD.forEach(function(f){f()});
}
function pickSp(s,scrivi){selSp=s;if(scrivi)$('q-sp').value=nm(s);schedaSp()}

/* ---------- testi in fondo ---------- */
function fonti(){
  var m=D.meta,F=D.fonti;
  var base='Fonte: GBIF.org, segnalazioni dentro i confini del Comune di Milano, dal '+m.anni[0]+' al '+ultimo(m.anni)+' (scaricate il 9 dicembre 2026). Licenze degli archivi: CC BY 4.0, CC BY-NC 4.0 e CC0; vedi in fondo.';
  ['src-anni','src-persone','src-gruppi','src-campioni','src-cal','src-mappa','src-sforzo','src-q'].forEach(function(id){$(id).textContent=base});
  $('src-alieni').textContent=base+' Elenco delle specie introdotte: GRIIS Italia, DOI 10.15468/n4iafs, CC BY 4.0.';
  $('src-top').innerHTML='<b>Dati fino a:</b> '+ultimo(m.anni)+'. Tutti i numeri: GBIF.org, segnalazioni di persone e di strumenti dentro il Comune di Milano, '+f0(m.n)+' dal '+m.anni[0]+' al '+ultimo(m.anni)+'. Sono avvistamenti segnalati, non un censimento.';
  var tit={ebird:'eBird',inat:'iNaturalist'};
  $('piede').innerHTML='<p><b>Fonti e licenze.</b> GBIF.org (9 dicembre 2026), GBIF Occurrence Search, segnalazioni di animali, piante e funghi osservati da persone o da strumenti, dentro i confini del Comune di Milano, dal 2015 al 2025. Archivi con più segnalazioni: '+F.slice(0,6).map(function(f){var l=/by-nc/.test(f.licenza)?'CC BY-NC 4.0':/by\//.test(f.licenza)?'CC BY 4.0':'CC0';return esc(f.titolo)+' ('+esc(f.editore)+', <a href="https://doi.org/'+f.doi+'">doi.org/'+f.doi+'</a>, '+l+', '+f0(f.n)+' segnalazioni)'}).join('; ')+'. Su tutte le segnalazioni: '+f0(D.licenze.by)+' CC BY 4.0, '+f0(D.licenze.bync)+' CC BY-NC 4.0, '+f0(D.licenze.cc0)+' CC0. Sono pubblicati solo conteggi, nessuna foto e nessuna segnalazione singola, come permettono le licenze. Specie introdotte: GRIIS, <i>Global Register of Introduced and Invasive Species, Italia</i> (CC BY 4.0), DOI <a href="https://doi.org/10.15468/n4iafs">10.15468/n4iafs</a>. Nomi italiani: Catalogue of Life e EUNIS, tramite GBIF. Quartieri: confini semplificati dei NIL del Comune di Milano; superfici dalla pagina <a href="../verde/">Parchi e verde</a>.</p><p>Programmi e note: <a href="https://github.com/AndreottiVIII/milano-in-dati">github.com/AndreottiVIII/milano-in-dati</a>.</p>';
}
function limiti(){
  var m=D.meta,A=D.anni,Y=m.anni,i24=Y.indexOf(2024);
  var Lx=[
   '<b>Sono segnalazioni, non un censimento.</b> Ogni numero dice quante volte qualcuno ha visto e scritto qualcosa. Dove e quando la gente guarda di più, si segnala di più, anche se gli animali sono gli stessi.',
   '<b>Il totale cambia con gli archivi, non solo con la natura.</b> L’atlante degli uccelli nidificanti dell’Università di Milano (2009-2024) fa '+f0(A.fonti.atlanti[i24])+' segnalazioni nel 2024 e quasi nulla nel 2025; Pl@ntNet scende da '+f0(A.fonti.plantnet[Y.indexOf(2022)])+' segnalazioni nel 2022 a '+f0(A.fonti.plantnet[Y.indexOf(2023)])+' nel 2023, senza che sappiamo il motivo. Per questo il 2025 è più basso del 2024. L’anno 2026 ('+f0(m.n_2026)+' segnalazioni) è tolto perché incompleto.',
   '<b>Gli uccelli pesano troppo.</b> '+f0(Math.round(100*gtot('uccelli').n/m.n))+' segnalazioni su 100 sono di uccelli, perché eBird e gli atlanti sono fatti per gli uccelli. Mammiferi e rettili sono pochi: pochi non vuol dire che siano rari in città.',
   '<b>Di iNaturalist ci sono solo le segnalazioni con identificazione confermata dalla comunità</b> («ricerca»): quelle ancora da identificare non sono su GBIF. Gran parte delle piante di Pl@ntNet è riconosciuta in automatico da un programma: qualche errore c’è.',
   '<b>Persone contate, mai nominate.</b> Le persone distinte si contano dal codice di chi segnala, solo su eBird e iNaturalist; la stessa persona su due app vale due. Nessun nome è pubblicato.',
   '<b>Quartieri.</b> Ogni segnalazione va al quartiere (NIL) in cui cade il punto, con confini semplificati: qualcuna sul bordo può finire nel quartiere accanto. Sono tolte le '+f0(m.imprecise)+' segnalazioni con posizione incerta oltre un chilometro (alcune posizioni sono rese volutamente imprecise dagli archivi) e '+f0(m.senza_quartiere)+' che cadono fuori dai confini semplificati. Dove ci sono meno di '+m.soglia_poco+' segnalazioni il quartiere è grigio.',
   '<b>Specie introdotte.</b> Valgono per l’elenco ufficiale italiano, che è per tutta l’Italia: una specie può essere introdotta in una regione e autoctona in un’altra. Per questo la gazza (<i>Pica pica</i>) e la tarantola muraiola (<i>Tarentola mauritanica</i>) sono tolte dal conto: per Milano non possiamo dire che siano arrivate da fuori. Tra le piante ci sono molte specie coltivate in giardini e viali.',
   '<b>Calendario.</b> Alcuni mesi hanno più segnalazioni di altri in generale (si vede nelle righe di confronto): per questo ogni specie va letta rispetto alla riga di tutti gli uccelli. Le specie sono scelte con una regola scritta in «Come è fatto», non una per una.',
   '<b>Nomi.</b> I nomi italiani vengono dai cataloghi che GBIF raccoglie; dove manca, c’è il nome scientifico. Alcune specie hanno più nomi comuni.',
   '<b>Non fatto.</b> Nessuna stima di quanti animali ci siano, nessuna correzione per lo sforzo di osservazione, nessun conteggio per specie rara o minacciata.'
  ];
  $('limiti-lista').innerHTML=Lx.map(function(x){return '<li>'+x+'</li>'}).join('');
}
function metodo(){
  var m=D.meta;
  var Lx=[
   'Tutti i numeri sono calcolati dai file di questa pagina quando si apre.',
   'Le segnalazioni sono state chieste a GBIF una pagina alla volta, con una pausa di un secondo tra le richieste: osservazioni fatte da persone o da strumenti, solo dove la specie è stata vista (non dove è assente), dentro il confine del Comune di Milano e negli anni 2015-2025. Il totale scaricato coincide con quello che GBIF dà con i suoi conteggi per anno (differenza: una sola segnalazione senza mese su '+f0(m.n+m.n_2026)+').',
   'Un gruppo di animali o piante è deciso dalla classe e dal regno: uccelli, piante, insetti, mammiferi, rettili e anfibi, funghi, altri animali. Le '+f0(m.n_senza_specie)+' segnalazioni fermate al genere o alla famiglia contano nei totali ma non nelle specie.',
   'Archivi: eBird, iNaturalist, Pl@ntNet (due archivi) e tre archivi dell’Università di Milano (atlante degli uccelli nidificanti, atlante degli uccelli invernali, vertebrati urbani) sono ciascuno un colore; gli altri sono sommati.',
   'Persone: numero di codici diversi che hanno segnalato qualcosa in un anno, per eBird e iNaturalist.',
   'Quartieri: i punti con posizione incerta oltre un chilometro sono tolti dalle mappe e dai conti per quartiere; quelli senza incertezza dichiarata restano. Segnalazioni per km² = segnalazioni divise per la superficie del quartiere (dalla pagina Parchi e verde).',
   'Calendario: per ogni specie, il numero di segnalazioni in ogni mese di tutti gli anni insieme; la casella più scura è il mese con più segnalazioni di quella specie. Righe scelte con una regola: tra gli uccelli con almeno 300 segnalazioni, le sei con la quota più alta in giugno-agosto e le sei con la quota più alta in dicembre-febbraio; le quattro più segnalate tra le altre; tra le piante con almeno 150 segnalazioni, quattro con il picco in mesi diversi (prima le più concentrate).',
   'Specie introdotte: le specie dell’elenco GRIIS Italia che compaiono nei dati, confrontate con il codice di specie di GBIF.',
   'Scelta della specie: valgono le 300 specie con più segnalazioni, con i loro conti per mese e per quartiere.'
  ];
  $('metodo-lista').innerHTML=Lx.map(function(x){return '<li>'+x+'</li>'}).join('');
}
