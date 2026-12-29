/* ---------- biglietti a testa: il ritmo di un anno ---------- */
var BT=null,PZ=null,PZSEL=1978;
function bpInit(){
  getJ(DATI_N+'biglietti.json').then(function(r){BT=r.anni;btTesti();draw(btRitmo)}).catch(function(e){console.error(e);$('t-bt').textContent='Dati non caricati'});
  getJ(DATI_N+'prezzi.json').then(function(r){PZ=r.anni;pzTesti();draw(pzMisura)}).catch(function(e){console.error(e);$('t-pz').textContent='Dati non caricati'});
}
function btDi(a){return BT.filter(function(d){return d.a===a})[0]}
function btMax(){return BT.filter(function(d){return d.t}).sort(function(p,q){return q.t-p.t})[0]}
function mln(n){return (n/1e6).toFixed(2).replace('.',',')}
function btTip(d){return d.t?'<b>'+d.a+'</b><br>'+f1(d.t)+' biglietti per abitante<br>uno ogni '+Math.round(365/d.t)+' giorni<br>'+f0(d.n)+' biglietti venduti':'<b>'+d.a+'</b><br>manca il dato'}
function btTesti(){
  var mx=btMax(),u=last(BT);
  $('t-bt').textContent='Nel '+mx.a+' a Milano si vendevano quasi '+Math.ceil(mx.t)+' biglietti del cinema per abitante, nel '+u.a+' meno di '+Math.ceil(u.t);
  $('nt-bt').innerHTML='<p class="note"><b>'+mx.a+'</b>, l’anno più alto tra quelli che conosciamo: '+f0(mx.n)+' biglietti per '+mln(mx.pop)+' milioni di abitanti. In media uno ogni '+Math.round(365/mx.t)+' giorni.</p>'+
   '<p class="note"><b>'+u.a+'</b>, l’ultimo anno: '+f0(u.n)+' biglietti per '+mln(u.pop)+' milioni di abitanti. In media uno ogni '+Math.round(365/u.t)+' giorni.</p>';
}
function btRitmo(){
  var W=width('ch-bt'),ml=42,mr=40,pw=W-ml-mr,rh=16,top=22,gap=58,y=top,s='',mx=btMax().a,ul=last(BT).a;
  s+=T(ml,13,'gennaio',{c:'m'})+T(ml+pw,13,'dicembre',{a:'end',c:'m'});
  s+='<defs><pattern id="bt-h" width="7" height="7" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="7" height="7" fill="#fff"/><rect width="1.4" height="7" fill="#d5d9df"/></pattern></defs>';
  BT.forEach(function(d,i){
    if(i&&d.a-BT[i-1].a>1){
      s+='<rect x="0" y="'+(y+5)+'" width="'+W+'" height="'+(gap-10)+'" fill="url(#bt-h)"/>'+T(W/2,y+gap/2-2,'dal 1942 al 1994',{a:'middle',c:'b',st:'paint-order:stroke;stroke:#fff;stroke-width:6px;stroke-linejoin:round'})+T(W/2,y+gap/2+14,'per Milano non abbiamo il dato',{a:'middle',st:'font-size:12px;fill:#2f3440;paint-order:stroke;stroke:#fff;stroke-width:6px;stroke-linejoin:round'});
      y+=gap}
    var f=d.a===mx||d.a===ul;
    s+='<g'+tip(btTip(d))+'><rect x="0" y="'+y+'" width="'+W+'" height="'+rh+'" fill="#fff"/><rect x="'+ml+'" y="'+(y+7.5)+'" width="'+pw+'" height="1" fill="#d5d9df"/>'+T(ml-8,y+12.5,d.a,{a:'end',c:f?'b':'m',st:f?'font-size:13px':'font-size:12px'});
    if(d.t){var p=pw/d.t;for(var x=p/2;x<pw;x+=p)s+='<rect x="'+r1(ml+x-1.75)+'" y="'+(y+2)+'" width="3.5" height="12" rx="1.6" fill="'+C.m1+'"/>';
      s+=T(W-1,y+12.5,f1(d.t),{a:'end',c:f?'b':'m',st:f?'font-size:13px':'font-size:12px'})}
    else s+=T(ml+pw/2,y+12,'manca il dato',{a:'middle',st:'font-size:12px;fill:#5f6673;paint-order:stroke;stroke:#fff;stroke-width:8px'});
    s+='</g>';y+=rh});
  $('ch-bt').innerHTML=svgOpen(W,y+4)+s+'</svg>';
}

/* ---------- prezzo del biglietto: tutto misurato in biglietti ---------- */
var PZV=[{k:'ca',n:'taglio di capelli',c:'#0b3a6f'},{k:'ta',n:'taxi',c:'#4f93cf'},{k:'tr',n:'tram',c:'#1d64a8'}];
function pzDi(a){return PZ.filter(function(d){return d.a===a})[0]}
function pzTesti(){
  $('t-pz').textContent='Nel 1953 un taglio di capelli costava quasi un biglietto e mezzo del cinema, nel 1978 più di due';
}
function pzCard(){
  var d=pzDi(PZSEL);
  function r(n,v){return '<tr><td>'+n+'</td><td>'+f0(v)+' lire</td><td>'+f1(v/d.ci)+'</td></tr>'}
  $('pz-card').innerHTML='<span class="t">Milano, '+d.a+': il cinema costa '+f0(d.ci)+' lire</span><table class="kt"><tr><th></th><th>prezzo</th><th>in biglietti</th></tr>'+r('Taglio di capelli',d.ca)+r('Taxi, 4 persone per 2 km',d.ta)+r('Tram',d.tr)+'</table><p class="note">Annuario statistico italiano '+d.vol+', p. '+d.pag+'.</p><div class="vt-bt"><button type="button" id="pz-pr" aria-label="Anno prima">← prima</button><button type="button" id="pz-su" aria-label="Anno dopo">dopo →</button></div>';
  $('pz-pr').disabled=d.a===PZ[0].a;$('pz-su').disabled=d.a===last(PZ).a;
  $('pz-pr').onclick=function(){PZSEL--;pzSegna()};$('pz-su').onclick=function(){PZSEL++;pzSegna()};
}
var PZG=null;
function pzSegna(){
  var g=PZG,d=pzDi(PZSEL),x=g.X(d.a),s=L(x,g.t,x,g.b,C.ink,1.5);
  PZV.forEach(function(v){s+=circ(x,g.Y(d[v.k]/d.ci),4.5,v.c,' stroke="#fff" stroke-width="1.5"')});s+=circ(x,g.Y(1),4.5,C.m1,' stroke="#fff" stroke-width="1.5"');
  $('pz-mk').innerHTML=s;pzCard();
}
function pzMisura(){
  var W=width('ch-pz'),sm=W<560,m={l:26,r:14,t:30,b:62},H=sm?388:420,ph=H-m.t-m.b,y0=1948,y1=1978,pw=W-m.l-m.r,hi=2.4,s='';
  function X(a){return m.l+(a-y0+(a>1952?1:0))/(y1-y0+1)*pw}function Y(v){return m.t+ph-v/hi*ph}
  PZG={X:X,Y:Y,t:m.t,b:m.t+ph};
  [0,0.5,1.5,2].forEach(function(v){s+=L(m.l,Y(v),W-m.r,Y(v),C.grid)+T(m.l-6,Y(v)+4,v===0||v===2?v:f1(v),{a:'end',c:'m'})});
  s+=T(m.l-6,Y(1)+4,'1',{a:'end',c:'b',st:'font-size:12px'});
  var P1=PZ.filter(function(d){return d.a<=1952}),P2=PZ.filter(function(d){return d.a>=1953});
  // fascia della rottura
  s+='<rect x="'+r1(X(1952)+2)+'" y="'+m.t+'" width="'+r1(X(1953)-X(1952)-4)+'" height="'+ph+'" fill="#eef0f3"/>';
  s+=T(1,13,'quanti biglietti del cinema',{c:'m'});
  var xr=(X(1952)+X(1953))/2,yr=m.t+ph/2;s+='<text transform="translate('+r1(xr+4)+' '+r1(yr)+') rotate(-90)" text-anchor="middle" style="font-size:12px;fill:#2f3440">1953: regole di rilevazione nuove</text>';
  function via(P,f){return 'M'+P.map(function(d){return r1(X(d.a))+' '+r1(Y(f(d)))}).join('L')}
  // area tra il taglio di capelli e il biglietto
  [P1,P2].forEach(function(P){
    s+='<path d="'+via(P,function(d){return d.ca/d.ci})+'L'+r1(X(last(P).a))+' '+r1(Y(1))+'L'+r1(X(P[0].a))+' '+r1(Y(1))+'Z" fill="#cfe2f3" fill-opacity=".75"/>';
    s+=L(X(P[0].a),Y(1),X(last(P).a),Y(1),C.m1,4,' stroke-linecap="round"');
    PZV.forEach(function(v){s+='<path d="'+via(P,function(d){return d[v.k]/d.ci})+'" fill="none" stroke="'+v.c+'" stroke-width="2.6" stroke-linejoin="round" stroke-linecap="round"/>'})});
  var h='paint-order:stroke;stroke:#fff;stroke-width:4px;stroke-linejoin:round;font-size:13px;font-weight:700';
  s+=T(X(1964),Y(1.72),'taglio di capelli',{a:'middle',st:h})+T(X(1964),Y(0.58),'taxi',{a:'middle',st:h})+T(X(1964),Y(0.25),'tram',{a:'middle',st:h})+T(sm?X(1961)+4:X(1964),Y(1.06),'biglietto del cinema = 1',{a:sm?'start':'middle',st:'font-size:12px;font-weight:700'});
  // lire del biglietto sotto l'asse
  var yb=m.t+ph;s+=L(m.l,yb,W-m.r,yb,C.axis);
  (sm?[1948,1953,1960,1966,1972,1978]:[1948,1953,1956,1960,1964,1968,1972,1975,1978]).forEach(function(a){var an=a===1978?'end':a===1948?'start':'middle',x=a===1978?X(a)+12:a===1948?X(a)-6:X(a);s+=L(X(a),yb,X(a),yb+4,C.axis)+T(x,yb+18,a,{a:an,c:'m'})+T(x,yb+37,f0(pzDi(a).ci),{a:an,c:'b'})});
  s+=T(m.l-6,yb+55,'in basso: prezzo del biglietto del cinema, in lire di quell’anno',{c:'m'});
  s+='<g id="pz-mk" pointer-events="none"></g><rect x="'+m.l+'" y="0" width="'+pw+'" height="'+(yb+40)+'" fill="#fff" fill-opacity="0" style="cursor:pointer"/>';
  var box=$('ch-pz');box.innerHTML=svgOpen(W,H).replace('aria-hidden="true"','aria-hidden="true" style="touch-action:pan-y"')+s+'</svg>';
  function va(e){var r=box.firstChild.getBoundingClientRect(),px=e.clientX-r.left,b=PZ[0],bd=1e9;PZ.forEach(function(d){var q=Math.abs(X(d.a)-px);if(q<bd){bd=q;b=d}});if(b.a!==PZSEL){PZSEL=b.a;pzSegna()}}
  box.onclick=va;box.onpointermove=function(e){if(e.pointerType==='mouse')va(e)};
  pzSegna();
}
