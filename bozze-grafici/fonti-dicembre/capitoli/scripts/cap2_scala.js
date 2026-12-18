/* ---------- da fabbrica di opere nuove a museo ---------- */
var MESEL={i:-1},MASEL={i:-1};
function anniTxt(n){return n+(n===1?' anno':' anni')}
function decTxt(k){return k>=2020?'2020-26':k+'-'+String(k+9).slice(2)}
/* B: un punto per opera messa in scena; la mediana del decennio; tre opere di repertorio in colore */
function museoEta(){
  var D=ME,box=$('ch-me'),W=width('ch-me'),PT=D.punti,OP=D.opere;
  var m={l:34,r:8,t:12,b:24},H=W<420?330:380,pw=W-m.l-m.r,y0=1775,y1=2030,mx=0;
  PT.forEach(function(p){if(p[1]>mx)mx=p[1]});var ym=Math.ceil(mx/10)*10;
  function X(y){return m.l+(y-y0)/(y1-y0)*pw}function Y(v){return m.t+H-v/ym*H}
  var hq={};D.evidenza.forEach(function(h){hq[h[0]]=h});
  var out=svgOpen(W,m.t+H+m.b),pos=[];
  for(var v=0;v<=ym;v+=100){out+=L(m.l,Y(v),W-m.r,Y(v),C.grid)+T(m.l-5,Y(v)+4,v,{a:'end',c:'m'})}
  out+=T(m.l+4,Y(Math.floor(ym/100)*100)+16,'anni dalla prima',{c:'m'});
  PT.forEach(function(p,i){var cx=X(p[0]+.5),cy=Y(p[1]);pos.push([cx,cy]);if(hq[OP[p[2]][2]])return;
    out+='<circle cx="'+r1(cx)+'" cy="'+r1(cy)+'" r="1.9" fill="'+C.gr+'" fill-opacity=".55"/>'});
  /* la mediana, al centro del decennio */
  var md=D.decenni.filter(function(d){return d[6]!=null&&d[7]>=5}),dd='';
  md.forEach(function(d,i){dd+=(i?'L':'M')+r1(X(d[0]+(d[0]>=2020?3.5:5)))+','+r1(Y(d[6]))});
  out+='<path d="'+dd+'" fill="none" stroke="#fff" stroke-width="5" stroke-linejoin="round"/><path d="'+dd+'" fill="none" stroke="'+C.ink+'" stroke-width="2.2" stroke-linejoin="round"/>';
  /* le tre opere di repertorio: una diagonale ciascuna, scritta sul primo punto */
  var primo={};
  PT.forEach(function(p,i){var h=hq[OP[p[2]][2]];if(!h)return;
    out+='<circle cx="'+r1(pos[i][0])+'" cy="'+r1(pos[i][1])+'" r="3.2" fill="'+h[2]+'" stroke="#fff" stroke-width="1.2"/>';
    if(!primo[h[0]]||p[0]<primo[h[0]][0])primo[h[0]]=[p[0],pos[i][0],pos[i][1],h]});
  var HAL='paint-order:stroke;stroke:#fff;stroke-width:4px;stroke-linejoin:round';
  var lm=md[md.length-1];out+=T(X(lm[0]+3.5)-6,Y(lm[6])+17,'mediana '+Math.round(lm[6])+' anni',{a:'end',c:'b',st:HAL});
  var m30=D.decenni.filter(function(d){return d[0]===1830})[0];
  var lx=X(1835),ly=Y(m30[6])-(W<420?66:60);
  out+=L(lx,ly+5,lx,Y(m30[6])-5,C.ink,1.2)+T(lx,ly,'anni 1830: '+Math.round(m30[6])+' anni',{a:'middle',c:'b',st:HAL});
  [1800,1850,1900,1950,2000].forEach(function(y){out+=L(X(y),m.t+H,X(y),m.t+H+5,C.axis)+T(X(y),m.t+H+18,y,{a:'middle',c:'m'})});
  out+=L(m.l,m.t+H,W-m.r,m.t+H,C.axis);
  /* la selezione e lo strato che raccoglie il tocco */
  out+='<circle id="me-sel" r="7" cx="-20" cy="-20" fill="none" stroke="'+C.ink+'" stroke-width="2.4"/>';
  out+='<rect id="me-hit" x="'+m.l+'" y="'+m.t+'" width="'+pw+'" height="'+(H+4)+'" fill="transparent" style="cursor:pointer"/>';
  box.innerHTML=out+'</svg>';
  function pick(i){
    var p=PT[i],o=OP[p[2]],dk=Math.floor(p[0]/10)*10,d=D.decenni.filter(function(x){return x[0]===dk})[0];
    MESEL.i=i;var s=$('me-sel');s.setAttribute('cx',r1(pos[i][0]));s.setAttribute('cy',r1(pos[i][1]));
    $('pk-me').innerHTML='<b>'+esc(o[0])+'</b>, in scena nel '+p[0]+': '+(p[1]===0?'una novità, la sua prima rappresentazione.':anniTxt(p[1])+' dopo la prima ('+o[1]+').')+' Nel decennio '+decTxt(dk).replace('-','–')+' l’età tipica era '+anniTxt(Math.round(d[6]))+'.';
  }
  var hit=$('me-hit');
  function trova(e){var r=hit.getBoundingClientRect(),x=(e.clientX-r.left)+m.l,y=(e.clientY-r.top)+m.t,b=-1,bd=1e9;
    for(var i=0;i<pos.length;i++){var dx=pos[i][0]-x,dy=pos[i][1]-y,q=dx*dx+dy*dy;if(q<bd){bd=q;b=i}}
    return bd<=26*26?b:-1}
  hit.addEventListener('click',function(e){var i=trova(e);if(i>=0)pick(i)});
  hit.addEventListener('pointermove',function(e){if(e.pointerType!=='mouse')return;var i=trova(e);if(i>=0&&i!==MESEL.i)pick(i)});
  if(MESEL.i<0){/* si parte dall'ultima messa in scena della Traviata */
    var q=D.evidenza[1][0],b=-1;PT.forEach(function(p,i){if(OP[p[2]][2]===q&&(b<0||p[0]>=PT[b][0]))b=i});MESEL.i=b}
  pick(MESEL.i);
  $('lg-me').innerHTML='<span>'+sw(C.gr).replace('<i ','<i class="dot" ')+'un’opera in un anno</span><span><i class="ln" style="background:var(--ink)"></i>età tipica (mediana) del decennio</span>'+
    D.evidenza.map(function(h){return '<span>'+sw(h[2]).replace('<i ','<i class="dot" ')+esc(h[1])+'</span>'}).join('');
}
/* C: un arco per ogni serata d'apertura, dall'anno della prima rappresentazione all'anno dell'apertura */
function museoApe(){
  var AP=MA.aperture,box=$('ch-ma'),W=width('ch-ma'),L0=8,R0=8,pw=W-L0-R0,y1=2030,mn=2030;
  AP.forEach(function(a){if(a[1]<mn)mn=a[1]});var y0=Math.floor((mn-10)/50)*50;
  function X(y){return L0+(y-y0)/(y1-y0)*pw}
  var ms=0;AP.forEach(function(a){ms=Math.max(ms,a[0]-a[1])});
  var H=(X(y0+ms)-X(y0))/2+30,base=H+6,out=svgOpen(W,base+26);
  function arco(a,col,w,op){var x1=X(a[1]),x2=X(a[0]),r=(x2-x1)/2;
    if(r<.7)return '<circle cx="'+r1(x2)+'" cy="'+base+'" r="'+(w>2?3.4:1.6)+'" fill="'+col+'"/>';
    return '<path d="M'+r1(x1)+','+base+' A'+r1(r)+','+r1(r)+' 0 0 1 '+r1(x2)+','+base+'" fill="none" stroke="'+col+'" stroke-opacity="'+op+'" stroke-width="'+w+'"/>'}
  AP.slice().sort(function(a,b){return (b[0]-b[1])-(a[0]-a[1])}).forEach(function(a){
    out+=arco(a,a[4]==='v'?C.m4:C.axis,1.3,a[4]==='v'?.9:.55)});
  out+=L(L0,base,W-R0,base,C.axis);
  for(var y=Math.ceil(y0/50)*50;y<=2000;y+=50)out+=L(X(y),base,X(y),base+5,C.axis)+T(X(y),base+19,y,{a:'middle',c:'m'});
  out+='<g id="ma-sel"></g>';
  out+='<rect id="ma-hit" x="'+L0+'" y="0" width="'+pw+'" height="'+(base+30)+'" fill="transparent" style="cursor:pointer"/>';
  box.innerHTML=out+'</svg>';
  var HAL='paint-order:stroke;stroke:#fff;stroke-width:4px;stroke-linejoin:round';
  function pick(i){
    var a=AP[i];MASEL.i=i;var x1=X(a[1]),x2=X(a[0]),s=arco(a,C.ink,2.8,1),et=a[0]-a[1];
    var lab=esc(a[2].replace(/ \(.*$/,''))+' '+a[1]+' → '+a[0],tx=(x1+x2)/2,wt=tw(lab,13,true),r=(x2-x1)/2;
    tx=Math.max(wt/2+2,Math.min(W-wt/2-2,tx));
    s+=T(tx,base-Math.max(r,0)-9,lab,{a:'middle',c:'b',st:HAL});
    $('ma-sel').innerHTML=s;
    var chi=a[3]?' di '+esc(a[3]):'',stt=a[4]==='v'?'compositore vivo quella sera':a[4]==='m'?'compositore già morto':'';
    $('pk-ma').innerHTML='<b>'+(a[5]==='a'?'7 dicembre '+a[0]:'Apertura del '+a[0])+': '+esc(a[2])+'</b>'+chi+'. Prima rappresentazione nel '+a[1]+': '+(et===0?'un’opera nuova, appena scritta':et===1?'un’opera dell’anno prima':'l’opera aveva '+anniTxt(et))+(stt?' · '+stt:'')+'.';
  }
  var hit=$('ma-hit');
  function trova(e){var r=hit.getBoundingClientRect(),x=(e.clientX-r.left)+L0,b=-1,bd=1e9;
    AP.forEach(function(a,i){var d=Math.abs(X(a[0]+.5)-x);if(d<bd||(d===bd&&a[0]-a[1]>AP[b][0]-AP[b][1])){bd=d;b=i}});return bd<=20?b:-1}
  hit.addEventListener('click',function(e){var i=trova(e);if(i>=0)pick(i)});
  hit.addEventListener('pointermove',function(e){if(e.pointerType!=='mouse')return;var i=trova(e);if(i>=0&&i!==MASEL.i)pick(i)});
  if(MASEL.i<0){var b=0;AP.forEach(function(a,i){if(a[0]>AP[b][0])b=i});MASEL.i=b}
  pick(MASEL.i);
}
