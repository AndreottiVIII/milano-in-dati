/* ---------- capitolo nuovo: San Siro, lo stadio più pieno (european-football-statistics.co.uk, solo da citare: i numeri stanno qui, nessun file) ---------- */
var SS={{SS}};
var SSN={M:'Milan',I:'Inter',N:'Napoli',R:'Roma'},SSC={M:C.milan,I:C.inter,N:'#5f6673',R:'#b6bcc6'};
function ssSt(s){return s.slice(2)}                              /* 1991-92 -> 91-92 */
function ssB1(){return SS.b[SS.b.length-1]}
function ssGap(r){return r[1]-r[2]}                              /* >0: davanti il Milan */
function ssNum(){
  var b=SS.b.filter(function(r){return r[1]!=null}),n=b.length,m=0,i=0,best=0,cur=0,mx=b[0];
  b.forEach(function(r){var g=ssGap(r);if(g>0)m++;else if(g<0)i++;if(g<0){cur++;if(cur>best)best=cur}else cur=0;if(Math.abs(g)>Math.abs(ssGap(mx)))mx=r});
  var pc=SS.p.filter(function(x){return x[1]}),cnt={};pc.forEach(function(x){cnt[x[1]]=(cnt[x[1]]||0)+1});
  var tail=pc.filter(function(x){return +x[0].slice(0,4)>=1988}),mil=tail.filter(function(x){return x[1]==='M'||x[1]==='I'}).length;
  return {n:n,m:m,i:i,best:best,mx:mx,cnt:cnt,np:pc.length,tail:tail.length,mil:mil};
}
function ssTitoli(){
  var r=ssB1(),N=ssNum(),k=SS.r[0][1]/SS.media;
  $('t-ss1').textContent='Nel '+r[0]+' tra Milan e Inter ci sono '+f0(Math.abs(ssGap(r)))+' spettatori di differenza a partita: il distacco più piccolo dal 1967-68';
  $('t-ss2').textContent='A San Siro vengono '+f1(k)+' volte gli spettatori della media di serie A';
  $('t-ss3').textContent='Chi ha avuto lo stadio più pieno, anno per anno: dal 1988-89 una squadra milanese in '+N.mil+' stagioni su '+N.tail;
}
function ssB(){
  var rows=SS.b.slice().reverse(),box=$('ch-ss1'),W=width('ch-ss1'),mob=W<480,lw=mob?40:46,rw=mob?100:112,top=6,rh=mob?19:22,ph=rows.length*rh,bot=24,H=top+ph+bot,pl=lw,pr=W-rw,lo=20000,hi=80000,rd=mob?4.6:5.4;
  function X(v){return pl+(v-lo)/(hi-lo)*(pr-pl)}
  var s=svgOpen(W,H),i;
  [20000,40000,60000,80000].forEach(function(v){s+=L(X(v),top,X(v),top+ph,C.grid,1)+T(X(v),top+ph+17,f0(v),{a:'middle',c:'m'})});
  s+='<rect x="0" y="'+top+'" width="'+W+'" height="'+rh+'" fill="#f4f5f7"/>';
  rows.forEach(function(r,j){
    var y=top+j*rh+rh/2,cov=r[1]==null;
    s+=T(lw-6,y+4,ssSt(r[0]),{a:'end',c:j===0?'b':'m',st:j===0?'fill:var(--ink)':''});
    if(cov){s+=T(pl+6,y+4,'Covid: dati assenti',{c:'m'});return}
    var xm=X(r[1]),xi=X(r[2]),g=ssGap(r),ah=g>0?'M':'I',ab=Math.abs(g)<5000;
    s+=L(xm,y,xi,y,'#c3c8d0',3)+'<rect x="'+r1(X(r[3])-1.2)+'" y="'+r1(y-6)+'" width="2.4" height="12" fill="#7d8592"/>';
    s+=icDot(g>0?xi:xm,y,rd,g>0?C.inter:C.milan,'stroke="#fff" stroke-width="1.4"')+icDot(g>0?xm:xi,y,rd,g>0?C.milan:C.inter,'stroke="#fff" stroke-width="1.4"');
    s+=icDot(pr+14,y,3.5,SSC[ah])+T(pr+22,y+4,'<tspan class="b">'+SSN[ah]+'</tspan> +'+f0(Math.abs(g)),{st:'font-size:12px'});
  });
  rows.forEach(function(r,j){
    var y=top+j*rh;
    if(r[1]==null)return;
    var g=ssGap(r);
    s+='<rect x="0" y="'+y+'" width="'+W+'" height="'+rh+'" fill="transparent"'+tipa('<b>'+esc(r[0])+'</b><br>'+icSw(C.milan)+'Milan '+f0(r[1])+'<br>'+icSw(C.inter)+'Inter '+f0(r[2])+'<br>media serie A '+f0(r[3])+'<br>distacco '+f0(Math.abs(g))+' ('+(g>0?'Milan':'Inter')+' davanti)')+'/>';
  });
  box.innerHTML=s+'</svg>';
}
function ssB_note(){
  var N=ssNum(),r=ssB1(),g=Math.abs(ssGap(r)),mx=N.mx;
  $('nt-ss1').innerHTML='Dal 1991-92 al 2025-26 le stagioni con dati sono '+N.n+': il Milan è stato davanti '+N.m+' volte, l’Inter '+N.i+'. La serie più lunga è dell’Inter, davanti al Milan per '+N.best+' stagioni di fila (2012-13 → 2023-24, saltando i due anni senza dati per il Covid). Il distacco più grande è del Milan nel '+mx[0]+': '+f0(Math.abs(ssGap(mx)))+'. Nel '+r[0]+' il Milan ha '+f0(r[1])+' spettatori di media e l’Inter '+f0(r[2])+': '+f0(g)+' su più di 73.000 è dentro l’errore di conteggio, da leggere come un pari.';
  var h='<div class="box"><table><caption>Spettatori medi a partita in casa, serie A, dal 1991-92</caption><tr><th>Stagione</th><th class="r">Milan</th><th class="r">Inter</th><th class="r">Distacco</th><th class="r">Media serie A</th></tr>';
  SS.b.slice().reverse().forEach(function(r){h+=r[1]==null?'<tr><td>'+esc(r[0])+'</td><td colspan="4">Covid: nessun dato</td></tr>':'<tr><td>'+esc(r[0])+'</td><td class="r">'+f0(r[1])+'</td><td class="r">'+f0(r[2])+'</td><td class="r">'+(ssGap(r)>0?'Milan +':'Inter +')+f0(Math.abs(ssGap(r)))+'</td><td class="r">'+f0(r[3])+'</td></tr>'});
  $('tb-ss1').innerHTML=h+'</table></div>';
}
function ssC(){
  var R=SS.r,box=$('ch-ss2'),W=width('ch-ss2'),mob=W<480,lw=mob?92:112,rw=52,top=24,rh=mob?23:26,ph=R.length*rh,H=top+ph+8,x0=lw,x1=W-rw,hi=80000;
  function X(v){return x0+v/hi*(x1-x0)}
  var s=svgOpen(W,H),lab='',tp='';
  [0,20000,40000,60000,80000].forEach(function(v){s+=L(X(v),top,X(v),top+ph,v===0?C.ink:C.grid,v===0?1.5:1)});
  R.forEach(function(c,i){
    var y=top+i*rh,col=c[2]==='M'?C.milan:c[2]==='I'?C.inter:'#aab1bd',big=c[2]==='M'||c[2]==='I';
    s+=T(x0-8,y+rh/2+4,esc(c[0]),{a:'end',st:big?'font-weight:800':''})+hbar(x0,X(c[1]),y+4,rh-8,col);
    lab+=T(X(c[1])+6,y+rh/2+4,'<tspan class="b">'+f0(c[1])+'</tspan>',{st:ICH});
    tp+='<rect x="0" y="'+y+'" width="'+W+'" height="'+rh+'" fill="transparent"'+tipa('<b>'+esc(c[0])+'</b><br>'+icSw(col)+f0(c[1])+' spettatori a partita<br>'+f1(c[1]/SS.media)+' volte la media della serie A')+'/>';
  });
  var xa=X(SS.media);
  s+=L(xa,top-6,xa,top+ph,C.ink,2)+lab+tp+T(xa,top-12,'<tspan class="b">media serie A '+f0(SS.media)+'</tspan>',{a:'middle'});
  box.innerHTML=s+'</svg>';
}
function ssC_note(){
  var R=SS.r,r3=R[2];
  $('nt-ss2').innerHTML='Nel 2025-26 il Milan ha '+f0(R[0][1])+' spettatori a partita, l’Inter '+f0(R[1][1])+', terza la '+r3[0]+' con '+f0(r3[1])+'. La media dell’intera serie A è '+f0(SS.media)+': San Siro ne fa '+f1(R[0][1]/SS.media)+' volte. Il confronto premia lo stadio più grande: conta anche quanti posti ci sono.';
  var h='<div class="box"><table><caption>Spettatori medi a partita in casa, serie A 2025-26</caption><tr><th>Squadra</th><th class="r">Spettatori</th><th class="r">Volte la media</th></tr>';
  R.forEach(function(c){h+='<tr><td>'+esc(c[0])+'</td><td class="r">'+f0(c[1])+'</td><td class="r">'+f1(c[1]/SS.media)+'</td></tr>'});
  $('tb-ss2').innerHTML=h+'<tr><td><b>Media serie A</b></td><td class="r"><b>'+f0(SS.media)+'</b></td><td class="r">1,0</td></tr></table></div>';
}
function ssD(){
  var P=SS.p,n=P.length,box=$('ch-ss3'),W=width('ch-ss3'),pl=4,pr=W-4,cw=(pr-pl)/n,top=6,h=34,H=top+h+74;
  function X(i){return pl+i*cw}
  var s=svgOpen(W,H),tp='';
  P.forEach(function(x,i){
    if(!x[1]){s+='<rect x="'+r1(X(i)+.5)+'" y="'+(top+h/2-1)+'" width="'+r1(cw-1)+'" height="2" fill="#c3c8d0"/>';return}
    s+=icRect(X(i)+.4,top,cw-.8,h,SSC[x[1]]);
  });
  P.forEach(function(x,i){
    var t=x[1]?'<b>'+esc(x[0])+'</b><br>'+icSw(SSC[x[1]])+SSN[x[1]]+' prima: '+f0(x[2])+' spettatori a partita':'<b>'+esc(x[0])+'</b><br>Covid: nessun dato';
    tp+='<rect x="'+r1(X(i))+'" y="'+(top-4)+'" width="'+r1(cw)+'" height="'+(h+8)+'" fill="transparent"'+tipa(t)+'/>';
  });
  s+=tp;
  [1970,1980,1990,2000,2010,2020].forEach(function(y){var i=P.findIndex(function(x){return +x[0].slice(0,4)===y});s+=L(X(i),top+h,X(i),top+h+5,C.axis,1)+T(X(i),top+h+19,String(y),{a:'middle',c:'m'})});
  function par(a,b,y,t,al){var i0=P.findIndex(function(x){return +x[0].slice(0,4)===a}),i1=P.findIndex(function(x){return +x[0].slice(0,4)===b})+1;
    s+=L(X(i0)+1,y,X(i1)-1,y,C.ink,1.5)+L(X(i0)+1,y-4,X(i0)+1,y,C.ink,1.5)+L(X(i1)-1,y-4,X(i1)-1,y,C.ink,1.5)+T((X(i0)+X(i1))/2,y+16,t,{a:'middle',c:'b',st:'font-size:12px'})}
  par(1973,1987,top+h+36,'Napoli 1973-88');
  par(1988,2025,top+h+36,'Milan o Inter: 34 stagioni su 36');
  box.innerHTML=s+'</svg>';
}
function ssD_note(){
  var N=ssNum(),P=SS.p.filter(function(x){return x[1]}),h='';
  var nap=P.filter(function(x){return x[1]==='N'}).reduce(function(a,x){return x[2]>a[2]?x:a},[0,'N',0]);
  $('nt-ss3').innerHTML='In '+N.np+' stagioni con dati il Napoli è stato primo '+N.cnt.N+' volte, l’Inter '+N.cnt.I+', il Milan '+N.cnt.M+', la Roma '+N.cnt.R+'. Il Napoli ha avuto lo stadio più pieno per 15 stagioni di fila, dal 1973-74 al 1987-88 (il massimo è del '+nap[0]+': '+f0(nap[2])+'). Dal 1988-89 a una squadra milanese è andata '+N.mil+' stagioni su '+N.tail+'; le altre due sono della Roma (2000-01 e 2014-15).';
  var runs=[],last=null;
  SS.p.forEach(function(x){if(!x[1])return;if(last&&last.c===x[1]){last.b=x[0];last.n++}else{last={c:x[1],a:x[0],b:x[0],n:1};runs.push(last)}});
  var t='<div class="box"><table><caption>La squadra con la media spettatori più alta, a periodi di stagioni consecutive</caption><tr><th>Squadra</th><th>Da</th><th>A</th><th class="r">Stagioni</th></tr>';
  runs.forEach(function(r){t+='<tr><td>'+SSN[r.c]+'</td><td>'+esc(r.a)+'</td><td>'+esc(r.b)+'</td><td class="r">'+r.n+'</td></tr>'});
  $('tb-ss3').innerHTML=t+'</table></div>';
}
function ssInit(){ssTitoli();ssB_note();ssC_note();ssD_note()}
