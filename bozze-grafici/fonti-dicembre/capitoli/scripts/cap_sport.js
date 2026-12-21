/* ---------- 3b. piscine e centri Milanosport, 2010-2019 ---------- */
var PU,PP,PUY='2019';
var PNOME={'QUARTO CAGNINO':'Quarto Cagnino','DE MARCHI':'De Marchi','CAMBINI FOSSATI':'Cambini Fossati',"SANT'ABBONDIO":'Sant’Abbondio','XXV APRILE':'XXV Aprile','CAPPELLI SFORZA':'Cappelli Sforza','ALLIANZ CLOUD':'Allianz Cloud'};
var PAPERTE=['ROMANO','ARGELATI','SCARIONI'],PSOSP=['MINCIO','SOLARI',"SANT'ABBONDIO"];
function pnome(k){return PNOME[k]||k.charAt(0)+k.slice(1).toLowerCase()}
function plin(x1,y1,x2,y2,c,w){return '<line x1="'+r1(x1)+'" y1="'+r1(y1)+'" x2="'+r1(x2)+'" y2="'+r1(y2)+'" stroke="'+c+'" stroke-width="'+(w||1)+'"/>'}
function piscineDati(){
  Promise.all([getJ(DATA+'piscine_uso.json'),getJ(DATA+'piscine_pioggia.json')]).then(function(r){
    PU=r[0];PP=r[1].estati;
    draw(piscineUso);draw(piscinePioggia);draw(piscineFrecce);
  }).catch(function(e){console.error(e);$('ch-pu').innerHTML='<p>Dati non caricati: '+esc(e.message)+'</p>'});
}
/* A: classifica dei centri, con il selettore dell'anno */
function piscineUso(){
  var W=width('ch-pu'),a=PUY,rows=[];
  var bt=$('sel-pu');
  if(!bt.children.length){
    bt.innerHTML=PU.anni.map(function(y){return '<button type="button" data-y="'+y+'">'+y+'</button>'}).join('');
    Array.prototype.forEach.call(bt.children,function(b){b.addEventListener('click',function(){PUY=b.getAttribute('data-y');piscineUso()})});
  }
  Array.prototype.forEach.call(bt.children,function(b){b.setAttribute('aria-pressed',b.getAttribute('data-y')===a?'true':'false')});
  Object.keys(PU.impianti).forEach(function(k){var v=PU.impianti[k][a];if(v&&v[0]+v[1]>3000)rows.push([k,v[0],v[1]])});
  rows.sort(function(p,q){return q[1]+q[2]-p[1]-p[2]});
  var m={l:W<420?112:136,r:56,t:4,b:30},H=28,mx=270000,pw=W-m.l-m.r,n=rows.length;
  function X(v){return m.l+pw*v/mx}
  var s=svgOpen(W,m.t+n*H+m.b);
  [0,100000,200000].forEach(function(t){
    s+=plin(X(t),m.t,X(t),m.t+n*H,t?C.grid:C.axis)+T(X(t),m.t+n*H+17,t?f0(t/1000)+' mila':'0',{a:'middle',c:'m'});
  });
  rows.forEach(function(r,i){
    var k=r[0],y=m.t+i*H,sosp=a==='2019'&&PSOSP.indexOf(k)>=0;
    var nome=pnome(k)+(PAPERTE.indexOf(k)>=0?' *':'')+(sosp?' †':'');
    s+=T(m.l-7,y+H/2+4,esc(nome),{a:'end',c:k==='COZZI'?'b':'',st:'font-size:12.5px'});
    s+='<rect x="'+r1(X(0))+'" y="'+r1(y+5)+'" width="'+r1(Math.max(0,X(r[1])-X(0)))+'" height="'+(H-10)+'" fill="'+C.m4+'"/>';
    s+='<rect x="'+r1(X(r[1]))+'" y="'+r1(y+5)+'" width="'+r1(Math.max(0,X(r[1]+r[2])-X(r[1])))+'" height="'+(H-10)+'" fill="'+C.m2+'"/>';
    if(i<3||k==='COZZI')s+=T(X(r[1]+r[2])+5,y+H/2+4,f0(r[1]+r[2]),{c:'k'});
    s+='<rect x="0" y="'+y+'" width="'+W+'" height="'+H+'" fill="transparent" data-t="'+esc('<b>'+pnome(k)+', '+a+'</b><br>ingressi del pubblico: '+f0(r[1])+'<br>presenze ai corsi: '+f0(r[2]))+'"/>';
  });
  $('ch-pu').innerHTML=s+'</svg>';
  var t=PU.totali[a],cz=PU.impianti.COZZI[a];
  $('nn-pu').innerHTML='<b>'+a+'</b>: '+f0(t[0])+' ingressi del pubblico e '+f0(t[1])+' presenze ai corsi. La Cozzi fa il '+f0(cz[0]/t[0]*100)+'% degli ingressi del pubblico. Si vedono i centri con più di 3.000 presenze in un anno. * Piscina solo all’aperto, aperta d’estate.'+(a==='2019'?' † Nel 2019 le presenze ai corsi di questi tre centri sono un decimo di quelle del 2018: può essere un errore del file (vedi i limiti dei dati).':'');
}
/* B: giorni di pioggia d'estate contro ingressi alle piscine all'aperto, e la Cozzi al coperto */
function piscinePioggia(){
  var W=width('ch-pp'),H=W<420?290:320,m={l:54,r:12,t:28,b:46},pw=W-m.l-m.r,ph=H-m.t-m.b,ymax=130000,x0=8,x1=34;
  function X(d){return m.l+pw*(d-x0)/(x1-x0)}function Y(v){return m.t+ph-ph*v/ymax}
  var s=svgOpen(W,H);
  [0,40000,80000,120000].forEach(function(v){s+=plin(m.l,Y(v),W-m.r,Y(v),v?C.grid:C.axis)+T(m.l-6,Y(v)+4,v?f0(v/1000)+' mila':'0',{a:'end',c:'m'})});
  [10,15,20,25,30].forEach(function(d){s+=plin(X(d),m.t+ph,X(d),m.t+ph+5,C.axis)+T(X(d),m.t+ph+19,d,{a:'middle',c:'m'})});
  s+=T(W-m.r,m.t+ph+38,'giorni di pioggia, giugno-agosto',{a:'end',c:'m'});
  s+=T(4,12,'ingressi del pubblico, Romano + Argelati',{c:'m'});
  s+='<rect x="'+r1(X(29))+'" y="'+m.t+'" width="'+r1(W-m.r-X(29))+'" height="'+ph+'" fill="'+C.m3+'" fill-opacity=".3"/>';
  var OFF={2010:[-9,4,'end'],2011:[9,4,'start'],2012:[-9,4,'end'],2013:[9,-5,'start'],2014:[-11,-11,'end'],2015:[-9,4,'end'],2016:[9,4,'start'],2017:[-9,4,'end'],2018:[9,15,'start'],2019:[-9,4,'end']};
  PP.forEach(function(e){
    var v=e.romano+e.argelati,cx=X(e.giorni_pioggia),cy=Y(v),hi=e.anno===2014,o=OFF[e.anno];
    s+='<circle cx="'+r1(cx)+'" cy="'+r1(cy)+'" r="'+(hi?8:6)+'" fill="'+(hi?C.ora:C.m4)+'" stroke="#fff" stroke-width="2"/>';
    s+=T(cx+o[0],cy+o[1],e.anno,{a:o[2],c:hi?'b':'',st:'font-size:12px'});
    s+='<circle cx="'+r1(cx)+'" cy="'+r1(cy)+'" r="16" fill="transparent" data-t="'+esc('<b>Estate '+e.anno+'</b><br>'+e.giorni_pioggia+' giorni di pioggia, '+f1(e.mm).replace(/,0$/,'')+' mm<br>Romano + Argelati: '+f0(v)+' ingressi<br>Romano '+f0(e.romano)+', Argelati '+f0(e.argelati))+'"/>';
  });
  var e14=PP.filter(function(e){return e.anno===2014})[0];
  s+=T(X(33.6),Y(e14.romano+e14.argelati)+36,'409 mm in tre mesi',{a:'end',c:'m'});
  $('ch-pp').innerHTML=s+'</svg>';
  var e13=PP.filter(function(e){return e.anno===2013})[0],a13=e13.romano+e13.argelati,a14=e14.romano+e14.argelati;
  $('nn-pp').innerHTML='Tra giugno e agosto 2014 sono caduti 409 mm in 31 giorni di pioggia; negli altri nove anni i giorni di pioggia vanno da 11 a 23. Romano e Argelati passano da '+f0(a13)+' ingressi nel 2013 a '+f0(a14)+' nel 2014 (−'+f0((1-a14/a13)*100)+'%). Nei dieci anni le due cose vanno in direzione opposta (correlazione −0,85): è una descrizione di dieci estati, non una regola.';
  /* la Cozzi, coperta */
  var W2=width('ch-pc'),H2=160,m2={l:4,r:4,t:30,b:26},bw=(W2-m2.l-m2.r)/PP.length,cm=150000,s2=svgOpen(W2,H2),ph2=H2-m2.t-m2.b;
  PP.forEach(function(e,i){
    var h=ph2*e.cozzi/cm,x=m2.l+i*bw+bw*.14,w=bw*.72,hi=e.anno===2014,y=m2.t+ph2-h;
    s2+='<rect x="'+r1(x)+'" y="'+r1(y)+'" width="'+r1(w)+'" height="'+r1(h)+'" fill="'+(hi?C.ora:C.m4)+'"/>';
    s2+=T(x+w/2,H2-8,W2<420?String(e.anno).slice(2):e.anno,{a:'middle',c:hi?'b':'m'});
    if(hi)s2+=T(x+w/2,y-6,f0(e.cozzi),{a:'middle',c:'k'});
    s2+='<rect x="'+r1(m2.l+i*bw)+'" y="'+m2.t+'" width="'+r1(bw)+'" height="'+ph2+'" fill="transparent" data-t="'+esc('<b>Cozzi, '+e.anno+'</b><br>'+f0(e.cozzi)+' ingressi del pubblico')+'"/>';
  });
  s2+=plin(m2.l,m2.t+ph2,W2-m2.r,m2.t+ph2,C.axis);
  var top0=Math.min.apply(null,PP.slice(0,3).map(function(e){return m2.t+ph2-ph2*e.cozzi/cm}));
  s2+=T(m2.l+bw*.14,top0-8,f0(PP[0].cozzi),{a:'start',c:'k',st:'paint-order:stroke;stroke:#fff;stroke-width:3px'});
  $('ch-pc').innerHTML=s2+'</svg>';
}
/* C: frecce 2010 -> 2019 per centro */
function piscineFrecce(){
  var W=width('ch-pf'),R=[];
  Object.keys(PU.impianti).forEach(function(k){var v=PU.impianti[k],a=(v['2010']||[0])[0],b=(v['2019']||[0])[0];if(a>=5000&&b>=5000)R.push([k,a,b,(b/a-1)*100])});
  R.sort(function(p,q){return q[3]-p[3]});
  var m={l:W<420?112:136,r:48,t:4,b:30},H=29,mx=130000,pw=W-m.l-m.r,n=R.length;
  function X(v){return m.l+pw*v/mx}
  var s=svgOpen(W,m.t+n*H+m.b);
  [0,40000,80000,120000].forEach(function(t){s+=plin(X(t),m.t,X(t),m.t+n*H,t?C.grid:C.axis)+T(X(t),m.t+n*H+17,t?f0(t/1000)+' mila':'0',{a:'middle',c:'m'})});
  R.forEach(function(r,i){
    var y=m.t+i*H+H/2,su=r[2]>=r[1],col=su?C.m4:C.ora,xa=X(r[1]),xb=X(r[2]),sg=su?1:-1,ev=r[0]==='SUZZANI'||r[0]==='CARELLA';
    s+=T(m.l-8,y+4,esc(pnome(r[0])),{a:'end',c:ev?'b':'',st:'font-size:12.5px'});
    if(Math.abs(xb-xa)>8)s+=plin(xa,y,xb-sg*5,y,col,3)+'<polygon points="'+r1(xb)+','+r1(y)+' '+r1(xb-sg*9)+','+r1(y-5)+' '+r1(xb-sg*9)+','+r1(y+5)+'" fill="'+col+'"/>';
    s+='<circle cx="'+r1(xa)+'" cy="'+r1(y)+'" r="4" fill="'+col+'"/>';
    var p=Math.round(r[3]);
    s+=T(Math.max(xa,xb)+9,y+4,(p===0?'':p>0?'+':'−')+Math.abs(p)+'%',{c:'k'});
    s+='<rect x="0" y="'+r1(y-H/2)+'" width="'+W+'" height="'+H+'" fill="transparent" data-t="'+esc('<b>'+pnome(r[0])+'</b><br>2010: '+f0(r[1])+' ingressi<br>2019: '+f0(r[2])+' ingressi')+'"/>';
  });
  $('ch-pf').innerHTML=s+'</svg>';
  var a0=0,b0=0;R.forEach(function(r){a0+=r[1];b0+=r[2]});
  $('nn-pf').innerHTML='Insieme, i '+n+' centri passano da '+f0(a0)+' a '+f0(b0)+' ingressi del pubblico ('+f0((b0/a0-1)*100)+'%): '+R.filter(function(r){return r[3]<0}).length+' calano, '+R.filter(function(r){return r[3]>=0}).length+' crescono. Un calo forte può voler dire lavori o orari ridotti: il file non lo dice.';
}

