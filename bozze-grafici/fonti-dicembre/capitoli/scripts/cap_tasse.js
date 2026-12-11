/* ---------- 1. le quattro tasse per abitante, in euro di oggi, 2015 = 100 ---------- */
function tasseReali(){
  var M=D.milano,n=M.anni.length,i1=n-1;
  var SER=[
   {k:'casa',nome:'Casa (IMU e TASI)',breve:'Casa',col:C.imu,ids:['imu','tasi']},
   {k:'tari',nome:'Rifiuti (TARI)',breve:'Rifiuti',col:C.tari,ids:['tari']},
   {k:'add',nome:'Addizionale IRPEF',breve:'Addizionale IRPEF',col:C.add,ids:['addizionale']},
   {k:'sog',nome:'Imposta di soggiorno',breve:'Soggiorno',col:C.sog,ids:['soggiorno']}];
  SER.forEach(function(s){
    s.v=M.anni.map(function(a,i){return s.ids.reduce(function(t,id){return t+trib(id).nom_euro[i]},0)/M.abitanti[i]*100/M.foi[i]});
    s.ix=s.v.map(function(x){return 100*x/s.v[0]});
  });
  var tot=M.anni.map(function(a,i){return SER.reduce(function(t,s){return t+s.v[i]},0)}),varp=100*(tot[i1]/tot[0]-1);
  var box=$('ch-monete'),W=width('ch-monete');
  /* a destra: nome e valori di ogni linea; la larghezza si misura sul testo */
  var lab=SER.map(function(s){return {s:s,y:0,h:32,l2:f0(s.ix[i1])+' · '+f0(s.v[i1])+' € a testa'}});
  var rr=Math.ceil(Math.max.apply(null,lab.map(function(o){return Math.max(tw(o.s.breve,13,true),tw(o.l2,12))})))+30;
  var l=30,top=24,ph=W<500?250:300,YM=240,base=top+ph,H=base+28,pw=W-l-rr;
  function X(a){return l+(a-M.anni[0])/(M.anni[i1]-M.anni[0])*pw}
  function Y(v){return top+(1-v/YM)*ph}
  var s=svgOpen(W,H);
  s+=T(0,12,'indice, 2015 = 100',{c:'m'});
  [0,50,100,150,200].forEach(function(v){
    s+=L(l,Y(v),l+pw+6,Y(v),v===100?C.ink:C.grid,v===100?1.5:1)+T(l-5,Y(v)+4,String(v),{a:'end',c:v===100?'b':'m'});
  });
  M.anni.forEach(function(a){if(a%5===0)s+=T(X(a),base+18,String(a),{a:a===M.anni[0]?'start':a===M.anni[i1]?'end':'middle',c:'m'});else s+=L(X(a),base,X(a),base+4,C.axis,1)});
  SER.forEach(function(r){
    s+='<polyline points="'+M.anni.map(function(a,i){return r1(X(a))+','+r1(Y(r.ix[i]))}).join(' ')+'" fill="none" stroke="'+r.col+'" stroke-width="'+(r.k==='sog'?3.2:2.6)+'" stroke-linejoin="round" stroke-linecap="round"/>';
  });
  /* il buco del 2020 nella linea del soggiorno */
  var sg=SER[3],j20=M.anni.indexOf(2020);
  if(j20>=0&&sg.ix[j20]<60)s+=T(X(2020),Y(sg.ix[j20])+19,'Covid',{a:'middle',c:'m'});
  /* una fascia per anno: toccandola si leggono i quattro valori */
  M.anni.forEach(function(a,i){
    var x0=i?(X(M.anni[i-1])+X(a))/2:X(a)-3,x1=i<i1?(X(a)+X(M.anni[i+1]))/2:X(a)+3;
    var t='<b>'+a+' · euro di oggi per abitante</b>'+SER.map(function(r){return '<br>'+sw(r.col)+r.nome+': '+f0(r.v[i])+' € (indice '+f0(r.ix[i])+')'}).join('')+'<br><b>Totale: '+f0(tot[i])+' €</b> (indice '+f0(100*tot[i]/tot[0])+')';
    s+='<rect x="'+r1(x0)+'" y="'+top+'" width="'+r1(x1-x0)+'" height="'+ph+'" fill="transparent"'+tip(t)+'/>';
  });
  /* etichette a destra, distanziate */
  lab.forEach(function(o){o.y=Y(o.s.ix[i1])});
  lab.sort(function(a,b){return a.y-b.y});spread(lab,top-6,base+4);
  lab.forEach(function(o){var r=o.s,x=l+pw+14;
    s+='<circle cx="'+r1(X(M.anni[i1]))+'" cy="'+r1(Y(r.ix[i1]))+'" r="4.5" fill="'+r.col+'"/>';
    if(Math.abs(o.y-Y(r.ix[i1]))>2)s+=L(X(M.anni[i1])+5,Y(r.ix[i1]),x-4,o.y,r.col,1);
    s+='<rect x="'+x+'" y="'+r1(o.y-13)+'" width="4" height="30" fill="'+r.col+'"/>'+T(x+9,o.y-1,esc(r.breve),{c:'b'})+T(x+9,o.y+15,o.l2,{c:'m'});
  });
  box.innerHTML=s+'</svg>';
  var sgl=SER[3];
  $('t-monete').textContent='Contando l’inflazione, le tasse del Comune per abitante sono '+(varp<0?'scese':'salite')+' del '+f0(Math.abs(varp))+'% dal '+M.anni[0]+(sgl.ix[i1]>200?'. Solo quella di soggiorno, pagata dai turisti, è più che raddoppiata':'');
  var imuq=100*trib('imu').nom_euro[i1]/SER.reduce(function(t,r){return t+r.ids.reduce(function(u,id){return u+trib(id).nom_euro[i1]},0)},0);
  $('nt-monete').innerHTML='In tutto le quattro tasse valevano <b>'+f0(tot[0])+' euro per abitante nel '+M.anni[0]+'</b> e <b>'+f0(tot[i1])+' nel '+M.anni[i1]+'</b>, in euro di oggi. '+'L’IMU resta la prima tassa: nel '+M.anni[i1]+' vale '+f0(imuq)+' euro ogni 100 di queste quattro tasse.';
  var q=function(i){return 100*trib('soggiorno').nom_euro[i]/SER.reduce(function(t,r){return t+r.ids.reduce(function(u,id){return u+trib(id).nom_euro[i]},0)},0)};
  $('pp-monete').innerHTML='Il conto è nostro, non del Comune: l’importo messo a bilancio di ogni tassa è diviso per i residenti al 1° gennaio e riportato a prezzi del '+M.anni[i1]+'. Gli euro «per abitante» dividono anche le tasse pagate da chi non abita a Milano (turisti, imprese, seconde case). L’imposta di soggiorno, la tassa che pagano i visitatori, passa dal '+f0(q(0))+'% del totale nel '+M.anni[0]+' all’'+f0(q(i1))+'% nel '+M.anni[i1]+'; il buco del 2020 è il Covid, senza turisti.';
}
