/* Profilo: una striscia per tema con le 14 città metropolitane, Milano in rosso (modello: «dot strip plot», Financial Times Visual Vocabulary) */
function bnRighe(){
  var n=V.domini.length,out=[];
  for(var i=0;i<n;i++){
    var v=V.citta.map(function(c){return {n:c.n,p:c.d[i]}}).filter(function(x){return x.p!=null}).sort(function(a,b){return b.p-a.p});
    var m=v.filter(function(x){return x.n==='Milano'})[0];
    out.push({i:i,t:SHORT[i],full:V.domini[i],mi:m.p,rk:1+v.filter(function(x){return x.p>m.p}).length,v:v});
  }
  out.sort(function(a,b){return b.mi-a.mi});
  return out;
}
function bnTitolo(R){
  var nc=V.citta.length,n=R.length,pri=R.filter(function(r){return r.rk===1}).length,sec=R.filter(function(r){return r.rk===2}).length;
  var ia=V.domini.indexOf('Ambiente'),amb=R.filter(function(r){return r.i===ia})[0];
  if(pri>0)return 'Milano è la prima delle '+nc+' grandi città in '+pri+' temi su '+n+', seconda in '+sec;
  return 'Milano non è mai la prima delle '+nc+' grandi città: è seconda in '+sec+' temi su '+n+(amb?', e '+(amb.rk===nc-1?'penultima':o(amb.rk)+' su '+nc)+' per l’ambiente':'');
}
function bnNota(R){
  var n=R.length,k=R.filter(function(r){return r.v.slice(0,r.rk-1).some(function(x){return x.n==='Bologna'||x.n==='Firenze'})}).length;
  var sotto=R.filter(function(r){return r.mi<50}).map(function(r){return r.t.toLowerCase()});
  var elenco=sotto.length>1?sotto.slice(0,-1).join(', ')+' e '+sotto[sotto.length-1]:sotto.join('');
  return 'In <b>'+k+' temi su '+n+'</b> davanti a Milano c’è Bologna o Firenze (o tutte e due).'+(sotto.length?' Milano sta sotto 50, la metà della scala, solo in '+(sotto.length===1?'un tema: ':sotto.length+' temi: ')+elenco+'.':'');
}
function optC(){
  var box=$('ch-c'),W=width('ch-c'),R=bnRighe(),narrow=W<520,rh=narrow?46:40,m={l:narrow?8:178,r:narrow?44:50,t:26};
  var pw=W-m.l-m.r,H=m.t+R.length*rh+26,s=svgOpen(W,H);
  function X(v){return m.l+pw*v/100}
  [0,50,100].forEach(function(v){
    s+=L(X(v),m.t-4,X(v),H-24,C.grid,1)+T(X(v),H-7,v===0?'0 ultima':v===100?'100 prima':'50',{a:v===0?'start':v===100?'end':'middle',c:'m'});
  });
  s+=T(W,m.t-10,'posto',{a:'end',c:'m'});
  R.forEach(function(d,k){
    var y=m.t+k*rh,cy=narrow?y+30:y+rh/2+6;
    s+=narrow?T(m.l-4,y+14,esc(d.t),{c:'b'}):T(m.l-14,cy+4,esc(d.t),{a:'end',c:'b'});
    s+=L(X(0),cy,X(100),cy,'#cfd3da',1);
    d.v.forEach(function(t,j){if(t.n!=='Milano'&&j>0)s+='<circle cx="'+r1(X(t.p))+'" cy="'+cy+'" r="5" fill="#8fbbe3" fill-opacity=".85" stroke="#fff" stroke-width=".75"/>'});
    var b=d.v[0],xb=X(b.p);
    if(b.n!=='Milano'){
      /* se è quasi sopra Milano, il pallino blu scuro è più grande e resta visibile attorno a quello rosso */
      s+='<circle cx="'+r1(xb)+'" cy="'+cy+'" r="'+(xb-X(d.mi)<3.5?10.5:6)+'" fill="#0b3a6f" stroke="#fff" stroke-width="1"/>';
      s+=T(Math.min(xb,X(100)),cy-11,esc(b.n==='Reggio di Calabria'?'Reggio C.':b.n),{a:xb>W*.62?'end':'middle',c:'m'});
    }
    s+='<circle cx="'+r1(X(d.mi))+'" cy="'+cy+'" r="7.5" fill="'+C.mi+'" stroke="#fff" stroke-width="1.5"/>';
    s+=T(W,cy+5,o(d.rk),{a:'end',c:'r',st:'font-size:15px'});
    var top3=d.v.slice(0,3).map(function(x,j){return (j+1)+'º '+(x.n==='Milano'?'<b>Milano</b>':esc(x.n))+' '+f0(x.p)}).join('<br>');
    s+='<rect x="0" y="'+(y-2)+'" width="'+W+'" height="'+rh+'" fill="transparent"'+tip('<b>'+esc(d.full)+'</b><br>Milano: '+f0(d.mi)+' su 100, '+o(d.rk)+' tra le 14<br>'+top3+(d.rk>3?'<br>…':''))+'/>';
  });
  box.innerHTML=s+'</svg>';
  $('nn-c').innerHTML=bnNota(R);
}
