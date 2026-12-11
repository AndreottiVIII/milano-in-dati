/* ---------- 1. la catena delle allergie (sostituisce il «nastro» a caselle) ---------- */
var ANNO='tip';
var ALBERI={'Corylus':1,'Alnus':1,'Cupressaceae/Taxaceae':1,'Platanaceae':1,'Betula':1,'Fraxinus':1,'Quercus':1};
var TCOL={a:{lo:'#cfe2f3',hi:'#1d64a8',ln:'#0b3a6f'},e:{lo:'#c6ead6',hi:'#00A651',ln:'#007a3c'}};
var CAPK=6;
function nd(v){return Math.round(v*10)/10%1===0?f0(v):f1(v)}
function nomeCorto(k){var n=nome(k);return n==='Cipressi e affini'?'Cipressi':n}
function valori(k,anno){
  var t=tx(k),a=anno==='tip'?N.tip[k]:(N.anni[k]&&N.anni[k][anno]?N.anni[k][anno].v:null);
  if(!a)return null;
  return a.map(function(v){return v==null?null:v/t.sog[2]});
}
function catena(anno){
  var V={};ORD.forEach(function(k){V[k]=valori(k,anno)});
  return Array.apply(null,Array(36)).map(function(_,i){
    var mis=0,alti=[];
    ORD.forEach(function(k){var v=V[k]&&V[k][i];if(v!=null){mis++;if(v>=1)alti.push(k)}});
    return mis?alti:null;
  });
}
/* da un elenco di decadi (vero/falso/null) a: prima decade alta, ultima, buchi in mezzo */
function tratto(c){
  var i0=-1,i1=-1,g=[];
  c.forEach(function(a,i){if(a&&a.length){if(i0<0)i0=i;i1=i}});
  for(var i=i0;i<=i1;i++)if(!(c[i]&&c[i].length))g.push(i);
  return {i0:i0,i1:i1,buchi:g};
}
function giornoIni(i){return [1,11,21][i%3]}
function giornoFin(i){var m=Math.floor(i/3),k=i%3;return k===2?MLEN[m]:[10,20][k]}
function dal(i){var d=giornoIni(i);return (d===11?'dall’11':'dal '+d)+' '+MESIL[Math.floor(i/3)]}
function al(i){var d=giornoFin(i);return 'al '+d+' '+MESIL[Math.floor(i/3)]}
function decLung(i){var m=Math.floor(i/3);return giornoIni(i)+'-'+giornoFin(i)+' '+MESIL[m]}
function curvaSeg(p){
  var d='';
  for(var i=0;i<p.length-1;i++){
    var p0=p[Math.max(i-1,0)],p1=p[i],p2=p[i+1],p3=p[Math.min(i+2,p.length-1)];
    var c1=[p1[0]+(p2[0]-p0[0])/6,Math.min(p1[1]+(p2[1]-p0[1])/6,Math.max(p1[1],p2[1]))];
    var c2=[p2[0]-(p3[0]-p1[0])/6,Math.min(p2[1]-(p3[1]-p1[1])/6,Math.max(p1[1],p2[1]))];
    d+=' C'+r1(c1[0])+','+r1(c1[1])+' '+r1(c2[0])+','+r1(c2[1])+' '+r1(p2[0])+','+r1(p2[1]);
  }
  return d;
}
function legNastroNuovo(){
  $('lg-nastro').innerHTML='<span>'+'<i style="background:'+TCOL.a.hi+'"></i>alberi</span><span><i style="background:'+TCOL.e.hi+'"></i>erbe</span><span><i style="background:linear-gradient(90deg,'+TCOL.a.lo+' 50%,'+TCOL.a.hi+' 50%)"></i>colore pieno: sopra la soglia alta</span>';
}
/* titolo della catena nell'anno tipico: la stessa frase finisce nell'elenco per chi non ha JavaScript */
function titoloCatena(anno){
  var c=catena(anno),t=tratto(c),n=t.i1-t.i0+1;
  if(anno==='tip')return 'In un anno tipico, '+dal(t.i0)+' '+al(t.i1)+' non c’è un periodo di dieci giorni senza un polline sopra la soglia alta';
  var b=t.buchi.length;
  return 'Nel '+anno+' i pollini sopra la soglia alta vanno '+dal(t.i0)+' '+al(t.i1)+(b===0?', senza buchi':b===1?', con un solo buco: il periodo '+decLung(t.buchi[0]):', con '+b+' buchi')+'';
}
function buildNastro(){
  var W=width('ch-nastro'),lm=Math.min(86,Math.round(W*.26)),cw=(W-lm-2)/36,rh=34,K=11,top=18,sh=14,s0=top+6;
  var V={};ORD.forEach(function(k){V[k]=valori(k,ANNO)});
  var righe=ORD.map(function(k){var v=V[k],pk=0,pv=-1;if(v)v.forEach(function(x,i){if(x!=null&&x>pv){pv=x;pk=i}});
    var tp=N.tip[k].map(function(x){return x/tx(k).sog[2]}),pt=0,pm=-1;tp.forEach(function(x,i){if(x>pm){pm=x;pt=i}});
    return {k:k,v:v,max:pv,pt:pt}});
  righe.sort(function(a,b){return a.pt-b.pt});
  var head=10;righe.forEach(function(r,j){if(r.v)head=Math.max(head,Math.min(CAPK,r.max)*K-j*rh)});
  var b0=s0+sh+6+head,H=b0+(righe.length-1)*rh+12;
  function X(i){return lm+(i+.5)*cw}
  var s=svgOpen(W,H);
  for(var m=0;m<12;m++){var x=lm+m*3*cw;s+=(cw*3>=24||m%2===0?T(x+1.5*cw,12,MESI[m],{a:'middle',c:'m'}):'')+L(x,top-4,x,H-4,C.grid,1)}
  /* striscia: almeno un polline sopra la soglia alta */
  var c=catena(ANNO);
  s+=T(lm-6,s0+sh-3,'Almeno uno',{a:'end',c:'b'});
  c.forEach(function(a,i){
    var ok=a&&a.length,nm=a?a.map(function(k){return nomeCorto(k).toLowerCase()}).join(', '):'';
    s+='<rect x="'+r1(lm+i*cw)+'" y="'+s0+'" width="'+r1(cw+.4)+'" height="'+sh+'" fill="'+(ok?TCOL.a.ln:'#fff')+'"'+(a?'':' stroke="#e6e8ec"')+tip(decLung(i)+(ANNO==='tip'?' · anno tipico':' · '+ANNO)+': '+(!a?'senza misure':ok?'sopra la soglia alta: '+nm:'nessun polline sopra la soglia alta'))+'/>';
  });
  var etich=[],hits='';
  righe.forEach(function(r,j){
    var k=r.k,t=tx(k),base=b0+j*rh,col=TCOL[ALBERI[k]?'a':'e'],v=r.v;
    s+=T(lm-6,base-(r.max>CAPK?11:4),'<tspan class="b">'+esc(nomeCorto(k))+'</tspan>',{a:'end'});
    if(!v)return;
    var idx=[];v.forEach(function(x,i){if(x!=null)idx.push(i)});
    var a=idx[0],b=idx[idx.length-1];
    var pts=idx.map(function(i){return [X(i),base-Math.min(v[i],CAPK)*K]});
    var ini=a===0?[[lm,base]]:[],fin=b===35?[[lm+36*cw,base]]:[];
    var pp=ini.concat(pts).concat(fin);
    var d='M'+r1(a===0?lm:pp[0][0])+','+base+'L'+r1(pp[0][0])+','+r1(pp[0][1])+curvaSeg(pp)+'L'+r1(pp[pp.length-1][0])+','+base+'Z';
    s+='<path d="'+d+'" fill="#fff"/><path d="'+d+'" fill="'+col.lo+'"/>';
    s+='<clipPath id="nc'+j+'"><rect x="0" y="0" width="'+W+'" height="'+r1(base-K)+'"/></clipPath><path d="'+d+'" fill="'+col.hi+'" clip-path="url(#nc'+j+')"/>';
    s+='<path d="M'+r1(pp[0][0])+','+r1(pp[0][1])+curvaSeg(pp)+'" fill="none" stroke="'+col.ln+'" stroke-width="1.3"/>';
    s+=L(lm,base,W,base,C.axis,.8);
    /* zone da toccare: una per decade */
    for(var i=0;i<36;i++){
      var x=v[i],ok=x!=null;
      hits+='<rect x="'+r1(lm+i*cw)+'" y="'+r1(base-rh+4)+'" width="'+r1(cw)+'" height="'+(rh-4)+'" fill="transparent"'+tip('<b>'+esc(nome(k))+'</b>, '+decLung(i)+' · '+(ANNO==='tip'?'anno tipico':ANNO)+'<br>'+(ok?'giorno peggiore '+nf(x*t.sog[2])+' granuli/m³: '+(x>=1?f1(x)+' volte la soglia alta ('+nf(t.sog[2])+')':'sotto la soglia alta ('+nf(t.sog[2])+')'):'senza abbastanza misure'))+'/>';
    }
    if(r.max>CAPK)etich.push({x:lm-6,y:base+4,t:'picco ×'+f0(r.max)});
  });
  etich.forEach(function(e){s+=T(e.x,e.y,e.t,{c:'m',a:'end'})});
  s+=hits;
  s+='</svg>';
  $('ch-nastro').innerHTML=s;
  legNastroNuovo();
  /* bottoni */
  [].forEach.call(document.querySelectorAll('#g-nastro [data-an]'),function(b){b.setAttribute('aria-pressed',b.getAttribute('data-an')===ANNO?'true':'false')});
  $('t-nastro').innerHTML=titoloCatena(ANNO);
  /* nota sotto il grafico */
  var tp=tratto(catena('tip')),g=N.alti.Gramineae,gt=med(Object.keys(g).filter(function(y){return +y<2026}).map(function(y){return g[y]}));
  if(ANNO==='tip'){
    var ok=0,tot=0,ecc=[];
    Object.keys(N.anni.Gramineae).map(Number).filter(function(y){return y<2026}).forEach(function(y){
      var cy=catena(y),buchi=[];for(var i=5;i<=tp.i1;i++)if(!(cy[i]&&cy[i].length))buchi.push(i);
      tot++;if(!buchi.length)ok++;else ecc.push(y+' ('+buchi.map(decLung).join(', ')+')');
    });
    $('nt-nastro').innerHTML='La catena è continua: appena un polline scende sotto la soglia alta, un altro è già sopra. Restano fuori solo i dieci giorni di inizio gennaio e il periodo da ottobre a fine dicembre. Negli anni veri la catena regge quasi sempre: dal '+decLung(5).split('-')[0]+' febbraio al '+giornoFin(tp.i1)+' settembre non ci sono buchi in '+ok+' anni su '+tot+' (2007-2025)'+(ecc.length?(ecc.length===1?'; fa eccezione il ':'; fanno eccezione ')+ecc.join(' e '):'')+'. Con la soglia media, invece, i mesi coperti sono '+mesiMedia()+' su 12.';
  }else{
    var c26=catena(2026),t26=tratto(c26);
    var lastMis=-1;c26.forEach(function(a,i){if(a!==null)lastMis=i});
    var fr='';
    t26.buchi.forEach(function(i){
      var cand=ORD.map(function(k){var v=N.anni[k][2026]&&N.anni[k][2026].v[i];return v==null?null:{k:k,r:v/tx(k).sog[2],v:v,s:tx(k).sog[2]}}).filter(Boolean).sort(function(a,b){return b.r-a.r}).slice(0,2);
      fr+=' Il '+decLung(i)+' nessun polline supera la soglia alta, ma per poco: '+cand.map(function(x){return nomeCorto(x.k).toLowerCase()+' '+nd(x.v)+' granuli contro '+nd(x.s)}).join(', ')+'.';
    });
    $('nt-nastro').innerHTML='Le creste del 2026 sono più alte e più spigolose perché è un solo anno, non una mediana.'+fr+' Le graminacee hanno avuto '+f0(g[2026])+' giorni sopra la soglia alta, contro '+f0(gt)+' in un anno tipico. Le misure del 2026 arrivano fino al '+giornoFin(lastMis)+' '+MESIL[Math.floor(lastMis/3)]+'.';
  }
}
document.addEventListener('click',function(e){var b=e.target.closest&&e.target.closest('[data-an]');if(b&&N){ANNO=b.getAttribute('data-an');buildNastro()}});
