/* ---------- 2. età: due curve che contano i morti dell'anno ---------- */
function etaCum(E,arr){ /* [[età, quota dei morti sotto quell'età, in %]] da 0 a 105; ultima classe chiusa a 105 */
  var tot=0,s=0,p=[[0,0]];arr.forEach(function(v){tot+=v});
  E.classi.forEach(function(c,i){s+=arr[i];var b=/\+$/.test(c)?105:parseInt(c.split('-')[1],10)+1;p.push([b,s/tot*100])});
  return p;
}
function etaA(p,e){ /* quota sotto l'età e, interpolando dentro la classe */
  for(var i=1;i<p.length;i++)if(p[i][0]>=e){var a=p[i-1],b=p[i];return a[1]+(e-a[0])/(b[0]-a[0])*(b[1]-a[1])}
  return 100;
}
function eta(){
  var E=D.eta,box=$('ch-eta'),W=width('ch-eta'),H=Math.round(Math.min(W*0.95,430)),m={l:30,r:14,t:24,b:34},pw=W-m.l-m.r,ph=H-m.t-m.b,A0=40,A1=105;
  var pu=etaCum(E,E.M),pd=etaCum(E,E.F);
  function X(a){return m.l+(a-A0)/(A1-A0)*pw}
  function Y(q){return m.t+(100-q)/100*ph}
  function serie(p){var o=[[A0,etaA(p,A0)]];p.forEach(function(x){if(x[0]>A0)o.push(x)});return o}
  var su=serie(pu),sd=serie(pd);
  function path(o){return o.map(function(x,i){return (i?'L':'M')+r1(X(x[0]))+' '+r1(Y(x[1]))}).join('')}
  var s=svgOpen(W,H);
  [0,25,50,75,100].forEach(function(q){s+=L(m.l,Y(q),W-m.r,Y(q),q===50?C.axis:C.grid,1,q===50?' stroke-dasharray="4 3"':'')+T(m.l-5,Y(q)+4,q,{a:'end',c:'m'})});
  [40,50,60,70,80,90,100].forEach(function(a){s+=T(X(a),H-12,a===100?'100 anni':a,{a:'middle',c:'m'})});
  s+=T(m.l+2,m.t-9,'morti ogni 100 con meno di…',{c:'m'});
  /* fascia tra le due curve */
  s+='<path d="'+path(su)+sd.slice().reverse().map(function(x){return 'L'+r1(X(x[0]))+' '+r1(Y(x[1]))}).join('')+'Z" fill="'+C.don+'" fill-opacity=".16"/>';
  s+='<path d="'+path(su)+'" fill="none" stroke="'+C.uo+'" stroke-width="3" stroke-linejoin="round"/>';
  s+='<path d="'+path(sd)+'" fill="none" stroke="'+C.don+'" stroke-width="3" stroke-linejoin="round"/>';
  /* punti sui confini delle classi, da toccare */
  for(var a=45;a<=100;a+=5){
    var qu=etaA(pu,a),qd=etaA(pd,a);
    s+='<circle cx="'+r1(X(a))+'" cy="'+r1(Y(qu))+'" r="2.5" fill="#fff" stroke="'+C.uo+'" stroke-width="1.5"/><circle cx="'+r1(X(a))+'" cy="'+r1(Y(qd))+'" r="2.5" fill="#fff" stroke="'+C.don+'" stroke-width="1.5"/>';
    s+='<rect x="'+r1(X(a)-(X(50)-X(45))/2)+'" y="'+m.t+'" width="'+r1(X(50)-X(45))+'" height="'+ph+'" fill="transparent"'+tip('<b>Morti con meno di '+a+' anni</b><br>'+sw(C.uo)+'uomini: '+f0(qu)+' su 100<br>'+sw(C.don)+'donne: '+f0(qd)+' su 100')+'/>';
  }
  /* i due punti di metà */
  [['M',C.uo,-1,'uomini: '],['F',C.don,1,'donne: ']].forEach(function(z){
    var a=E.mediana[z[0]],x=X(a);
    s+=L(x,Y(50),x,H-m.b+3,z[1],1.5)+'<circle cx="'+r1(x)+'" cy="'+r1(Y(50))+'" r="5.5" fill="'+z[1]+'" stroke="#fff" stroke-width="1.5"/>';
    s+=T(x+z[2]*7,Y(50)+(z[2]<0?-9:18),z[3]+f0(a),{a:z[2]<0?'end':'start',c:'b',st:'fill:'+z[1]+';paint-order:stroke;stroke:#fff;stroke-width:4px;stroke-linejoin:round'});
  });
  s+=T(X(70)-4,Y(22),'uomini',{a:'end',c:'b',st:'fill:'+C.uo+';paint-order:stroke;stroke:#fff;stroke-width:4px;stroke-linejoin:round'});
  s+=T(X(76)+4,Y(9),'donne',{c:'b',st:'fill:'+C.don+';paint-order:stroke;stroke:#fff;stroke-width:4px;stroke-linejoin:round'});
  box.innerHTML=s+'</svg>';
  var q70u=etaA(pu,70),q70d=etaA(pd,70),o90u=100-etaA(pu,90),o90d=100-etaA(pd,90);
  $('nt-eta').innerHTML='Su 100 morti, <b>prima dei 70 anni</b> sono '+f0(q70u)+' uomini e '+f0(q70d)+' donne; <b>dopo i 90 anni</b> sono '+f0(o90u)+' uomini e '+f0(o90d)+' donne.';
  $('t-eta').textContent='Nella città metropolitana di Milano, metà degli uomini morti nel '+E.anno+' non era arrivata a '+f0(E.mediana.M)+' anni. Per le donne il traguardo di metà è '+f0(E.mediana.F);
}

