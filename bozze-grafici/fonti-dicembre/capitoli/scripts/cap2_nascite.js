/* ---------- 2c. i gemelli a Milano dal 1979 ---------- */
var GE=null,GEHALO='paint-order:stroke;stroke:#fff;stroke-width:3.5px;stroke-linejoin:round';
function gemDati(){
  getJ(DATA+'gemelli_milano.json').then(function(j){
    GE=j;draw(gemCurva);draw(gemDecenni);draw(gemTrigemini);draw(gemUnoOgni);
  }).catch(function(e){console.error(e);$('ch-ge1').innerHTML='<p>Dati non caricati: '+esc(e.message)+'</p>'});
}
function gemA(y){return GE.anni[y-1979]}
/* una sola area sensibile sul grafico: il tocco o il mouse scelgono l'anno più vicino */
function gemHit(id,X,y0,y1,A,testo){
  var hit=$(id+'-hit'),cr=$(id+'-cr');
  function at(e){var bb=hit.getBoundingClientRect(),k=Math.max(0,Math.min(A.length-1,Math.round((e.clientX-bb.left)/bb.width*(A.length-1)))),a=A[k];
    hit.setAttribute('data-t',testo(a));cr.setAttribute('x1',r1(X(a.anno)));cr.setAttribute('x2',r1(X(a.anno)));cr.setAttribute('opacity','.4')}
  hit.addEventListener('pointermove',at);hit.addEventListener('click',at);
  hit.addEventListener('pointerleave',function(){cr.setAttribute('opacity','0')});
}
function gemTesto(a){return '<b>'+a.anno+'</b><br>'+f1(a.per_mille)+' parti gemellari o plurimi ogni 1.000<br>uno ogni '+a.uno_ogni+' parti<br>'+f0(a.gemellari)+' gemellari, '+f0(a.trigemini_o_piu)+' trigemini o più<br>su '+f0(a.parti)+' parti'}
/* A: la curva dal 1979 */
function gemCurva(){
  var W=width('ch-ge1'),A=GE.anni,m={l:34,r:16,t:34,b:28},H=262,pw=W-m.l-m.r,ph=H-m.t-m.b,X=function(a){return m.l+pw*(a-1979)/45},Y=function(v){return m.t+ph*(1-v/25)},s=svgOpen(W,H);
  [0,10,20].forEach(function(v){s+=L(m.l,Y(v),W-m.r,Y(v),v?C.grid:C.axis)+T(m.l-6,Y(v)+4,v,{a:'end',c:'m'})});
  [1980,1990,2000,2010,2020].forEach(function(a){s+=L(X(a),Y(0),X(a),Y(0)+4,C.axis)+T(X(a),Y(0)+18,a,{a:'middle',c:'m'})});
  s+='<path d="M'+r1(X(1979))+' '+r1(Y(0))+A.map(function(d){return 'L'+r1(X(d.anno))+' '+r1(Y(d.per_mille))}).join('')+'L'+r1(X(2024))+' '+r1(Y(0))+'Z" fill="'+C.mi+'" fill-opacity=".09"/>';
  s+=path(A.map(function(d){return[X(d.anno),Y(d.per_mille)]}),C.mi,2.5);
  function nota(a,r1t,r2t,dx,dy,anc){var d=gemA(a);
    s+=circ(X(a),Y(d.per_mille),5,C.mi,' stroke="#fff" stroke-width="2"')
      +T(X(a)+dx,Y(d.per_mille)+dy,r1t,{a:anc,c:'b',st:GEHALO})+T(X(a)+dx,Y(d.per_mille)+dy+15,r2t,{a:anc,c:'m',st:GEHALO})}
  nota(1979,f1(gemA(1979).per_mille),'1979',7,22,'start');
  nota(2014,f1(gemA(2014).per_mille),'record, 2014',-8,-26,'end');
  nota(2024,f1(gemA(2024).per_mille),'2024',-2,26,'end');
  s+='<line id="ge1-cr" x1="0" x2="0" y1="'+m.t+'" y2="'+r1(Y(0))+'" stroke="'+C.ink+'" stroke-width="1" opacity="0"/>';
  s+='<rect id="ge1-hit" x="'+r1(m.l)+'" y="'+m.t+'" width="'+r1(pw)+'" height="'+r1(ph)+'" fill="transparent" data-t="" style="cursor:pointer"/>';
  $('ch-ge1').innerHTML=s+'</svg>';
  gemHit('ge1',X,m.t,Y(0),A,gemTesto);
  var p=gemA(2014),a=gemA(1979),u=gemA(2024);
  $('nt-ge1').innerHTML='Nel 1979 i parti gemellari o plurimi erano '+f0(a.gemellari+a.trigemini_o_piu)+' su '+f0(a.parti)+' (uno ogni '+a.uno_ogni+'); nel 2014, l’anno record, '+f0(p.gemellari+p.trigemini_o_piu)+' su '+f0(p.parti)+' (uno ogni '+p.uno_ogni+'); nel 2024 '+f0(u.gemellari+u.trigemini_o_piu)+' su '+f0(u.parti)+' (uno ogni '+u.uno_ogni+'). Da un anno all’altro la linea oscilla anche per caso: in un anno i casi sono tra '+f0(Math.min.apply(null,A.map(function(d){return d.gemellari+d.trigemini_o_piu})))+' e '+f0(Math.max.apply(null,A.map(function(d){return d.gemellari+d.trigemini_o_piu})))+'.';
}
/* A2: decennio per decennio */
function gemDecenni(){
  var W=width('ch-ge2'),D=GE.decenni,rh=38,m={l:W<420?66:76,r:44,t:2,b:4},H=m.t+D.length*rh+m.b,pw=W-m.l-m.r,X=function(v){return m.l+pw*v/22},s=svgOpen(W,H),rects='';
  function nome(d){return d.da+'-'+String(d.a).slice(2)}
  D.forEach(function(d,i){
    var y=m.t+i*rh,v=d.per_mille;
    s+=T(m.l-8,y+rh/2+4.5,nome(d),{a:'end',st:'font-size:13px'})+hbar(X(0),X(v),y+7,rh-14,'#1d64a8')+T(X(v)+6,y+rh/2+4.5,f1(v),{c:'k'});
    var A=GE.anni.filter(function(a){return a.anno>=d.da&&a.anno<=d.a}),pl=A.reduce(function(t,a){return t+a.gemellari+a.trigemini_o_piu},0),pa=A.reduce(function(t,a){return t+a.parti},0);
    rects+='<rect x="0" y="'+y+'" width="'+W+'" height="'+rh+'" fill="transparent"'+tip('<b>'+d.da+'-'+d.a+'</b> ('+d.anni+' anni)<br>'+f1(d.per_mille)+' parti gemellari o plurimi ogni 1.000<br>'+f0(pl)+' su '+f0(pa)+' parti')+'/>';
  });
  s+=L(X(0),0,X(0),H,C.axis);
  $('ch-ge2').innerHTML=s+rects+'</svg>';
  var d80=D[0],d10=D[3],d20=D[4];
  $('nt-ge2').innerHTML='La media sale da '+f1(d80.per_mille)+' negli anni Ottanta a '+f1(d10.per_mille)+' nel 2010-19, poi scende a '+f1(d20.per_mille)+' dal 2020 al 2024.';
}
/* C: i parti con tre o più bambini, anno per anno */
function gemTrigemini(){
  var W=width('ch-ge3'),A=GE.anni,n=A.length,m={l:26,r:8,t:24,b:28},H=214,pw=W-m.l-m.r,ph=H-m.t-m.b,bw=pw/n,X=function(a){return m.l+(a-1979)*bw+bw/2},Y=function(v){return m.t+ph*(1-v/15)},s=svgOpen(W,H);
  [0,5,10,15].forEach(function(v){s+=L(m.l,Y(v),W-m.r,Y(v),v?C.grid:C.axis)+T(m.l-6,Y(v)+4,v,{a:'end',c:'m'})});
  A.forEach(function(d){
    if(d.trigemini_o_piu>0)s+='<rect x="'+r1(X(d.anno)-bw/2+.7)+'" y="'+r1(Y(d.trigemini_o_piu))+'" width="'+r1(Math.max(1,bw-1.4))+'" height="'+r1(Y(0)-Y(d.trigemini_o_piu))+'" fill="'+C.m5+'"/>';
    else s+='<rect x="'+r1(X(d.anno)-bw/2+.7)+'" y="'+r1(Y(0)-2)+'" width="'+r1(Math.max(1,bw-1.4))+'" height="2" fill="'+C.ink+'"/>';
  });
  [1980,1990,2000,2010,2020].forEach(function(a){s+=T(X(a),H-8,a,{a:'middle',c:'m'})});
  var mx=A.reduce(function(b,d){return d.trigemini_o_piu>b.trigemini_o_piu?d:b},A[0]);
  s+=T(X(mx.anno),Y(mx.trigemini_o_piu)-6,mx.trigemini_o_piu,{a:'middle',c:'b'});
  s+=T(W-m.r,Y(11.5),'nessuno nel',{a:'end',c:'b',st:GEHALO})+T(W-m.r,Y(11.5)+15,'2023 e 2024 ↓',{a:'end',c:'b',st:GEHALO});
  s+='<line id="ge3-cr" x1="0" x2="0" y1="'+m.t+'" y2="'+r1(Y(0))+'" stroke="'+C.ink+'" stroke-width="1" opacity="0"/>';
  s+='<rect id="ge3-hit" x="'+r1(m.l)+'" y="'+m.t+'" width="'+r1(pw)+'" height="'+r1(ph)+'" fill="transparent" data-t="" style="cursor:pointer"/>';
  $('ch-ge3').innerHTML=s+'</svg>';
  gemHit('ge3',X,m.t,Y(0),A,function(a){return '<b>'+a.anno+'</b><br>'+(a.trigemini_o_piu?f0(a.trigemini_o_piu)+(a.trigemini_o_piu===1?' parto con tre o più bambini':' parti con tre o più bambini'):'nessun parto con tre o più bambini')+'<br>'+f0(a.gemellari)+' parti gemellari<br>su '+f0(a.parti)+' parti'});
  var tot=A.reduce(function(t,d){return t+d.trigemini_o_piu},0),zero=A.filter(function(d){return d.trigemini_o_piu===0}).map(function(d){return d.anno}),pre=A.filter(function(d){return d.anno<2023}).reduce(function(b,d){return d.trigemini_o_piu<b?d.trigemini_o_piu:b},99);
  $('nt-ge3').innerHTML='In tutto '+f0(tot)+' parti dal 1979. Fino al 2022 ce n’era sempre almeno '+f0(pre)+' all’anno; il '+zero.join(' e il ')+' sono i primi anni senza nessuno. Sono pochi casi: due anni a zero non sono ancora una tendenza. I parti in tutto sono scesi da '+f0(gemA(1979).parti)+' nel 1979 a '+f0(gemA(2024).parti)+' nel 2024, e questo spiega una parte del calo.';
}
/* C2: ogni quanti parti ce n'è uno gemellare */
function gemUnoOgni(){
  var W=width('ch-ge4'),Y4=[1979,1989,1999,2009,2014,2019,2024],rh=36,m={l:44,r:62,t:2,b:26},H=m.t+Y4.length*rh+m.b,pw=W-m.l-m.r,X=function(v){return m.l+pw*v/120},s=svgOpen(W,H),rects='';
  Y4.forEach(function(a,i){
    var d=gemA(a),y=m.t+i*rh,rec=a===2014;
    s+=T(m.l-8,y+rh/2+4.5,a,{a:'end',c:rec?'b':'',st:'font-size:13px'})+hbar(X(0),X(d.uno_ogni),y+7,rh-14,rec?'#0b3a6f':'#4f93cf')+T(X(d.uno_ogni)+6,y+rh/2+4.5,'1 su '+d.uno_ogni,{c:'k'});
    rects+='<rect x="0" y="'+y+'" width="'+W+'" height="'+rh+'" fill="transparent"'+tip('<b>'+a+'</b><br>'+f0(d.gemellari+d.trigemini_o_piu)+' parti gemellari o plurimi su '+f0(d.parti)+'<br>uno ogni '+d.uno_ogni+' parti ('+f1(d.per_mille)+' ogni 1.000)')+'/>';
  });
  s+=L(X(0),0,X(0),m.t+Y4.length*rh,C.axis)+T(m.l,H-6,'← più frequenti',{c:'m'})+T(W-4,H-6,'più rari →',{a:'end',c:'m'});
  $('ch-ge4').innerHTML=s+rects+'</svg>';
  $('nt-ge4').innerHTML='Nel 2014 un parto su '+gemA(2014).uno_ogni+' era gemellare o plurimo, nel 1979 uno su '+gemA(1979).uno_ogni+'. Dal 2014 i gemelli sono tornati più rari: nel 2019 uno su '+gemA(2019).uno_ogni+', nel 2024 uno su '+gemA(2024).uno_ogni+'.';
}
