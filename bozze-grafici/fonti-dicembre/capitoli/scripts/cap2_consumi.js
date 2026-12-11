function bicchieri(){
  var nomeC=function(n){return n==='Reggio di Calabria'?'Reggio Calabria':n};
  var lit=function(p){return 10*p/(100-p)};
  var R=D.acqua.citta.map(function(c){return{n:nomeC(c.nome),p18:c.perdite_2018,p24:c.perdite_2024,a:lit(c.perdite_2018),b:lit(c.perdite_2024),mi:c.nome==='Milano'}}).sort(function(p,q){return p.b-q.b});
  var W=width('ch-glass'),lw=108,rr=36,rh=30,top=26,MX=18,H=top+R.length*rh+24,s=svgOpen(W,H);
  function X(v){return lw+v/MX*(W-lw-rr)}
  s+='<defs><marker id="glfm" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="4" markerHeight="4" orient="auto"><path d="M0 0L10 5L0 10z" fill="'+C.mi+'"/></marker><marker id="glfb" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="4" markerHeight="4" orient="auto"><path d="M0 0L10 5L0 10z" fill="#1d64a8"/></marker></defs>';
  [0,5,15].forEach(function(v){s+=L(X(v),top-8,X(v),H-24,C.grid,1)+T(X(v),top-14,String(v),{a:'middle',c:'m'})});
  s+=L(X(10),top-8,X(10),H-24,C.mut,1.5,' stroke-dasharray="4 3"')+T(X(10),top-14,'10',{a:'middle',c:'b'});
  s+=T(X(10)-5,H-6,'10: tanta acqua persa quanta ne arriva',{a:'end',c:'m',st:'paint-order:stroke;stroke:#fff;stroke-width:3.5px;stroke-linejoin:round'});
  R.forEach(function(d,i){
    var y=top+i*rh+rh/2,c=d.mi?C.mi:'#1d64a8',peggio=d.b>d.a;
    var t='<b>'+esc(d.n)+'</b><br>Nel 2024 per ogni 10 litri consegnati se ne perdono '+f1(d.b)+' (perde il '+f1(d.p24)+'% dell’acqua messa in rete)<br>Nel 2018: '+f1(d.a)+' ('+f1(d.p18)+'%)';
    if(d.mi)s+='<rect x="0" y="'+r1(y-rh/2+1)+'" width="'+W+'" height="'+(rh-2)+'" fill="#fdeaec"/>';
    s+=T(0,y+4.5,d.n,{c:d.mi?'b':'',st:d.mi?'fill:'+C.mi:''});
    s+='<circle cx="'+r1(X(d.a))+'" cy="'+r1(y)+'" r="3.2" fill="#9aa1ad"/>';
    if(Math.abs(X(d.b)-X(d.a))>6)s+=L(X(d.a),y,X(d.b),y,c,2.6,' marker-end="url(#'+(d.mi?'glfm':'glfb')+')"');
    else s+='<circle cx="'+r1(X(d.b))+'" cy="'+r1(y)+'" r="4" fill="'+c+'"/>';
    s+=T(X(d.b)+(peggio?9:-9),y+4.5,f1(d.b),{a:peggio?'start':'end',c:'b',st:'fill:'+c+';paint-order:stroke;stroke:#fff;stroke-width:3.5px;stroke-linejoin:round'});
    s+='<rect x="0" y="'+r1(y-rh/2)+'" width="'+W+'" height="'+rh+'" fill="transparent"'+tip(t)+'/>'});
  $('ch-glass').innerHTML=s+'</svg>';
  var mi=R.filter(function(c){return c.mi})[0],altre=R.filter(function(c){return !c.mi}),md=med(altre.map(function(c){return c.p24}));
  var ultima=R[R.length-1],peggio=R.filter(function(c){return c.b>c.a}).map(function(c){return c.n});
  var primaSempre=R.every(function(c){return c.mi||(c.b>mi.b&&c.a>mi.a)});
  var elenco=peggio.length>1?peggio.slice(0,-1).join(', ')+' e '+peggio[peggio.length-1]:peggio.join('');
  $('t-glass').textContent=primaSempre?'A Milano per ogni 10 litri che arrivano al rubinetto se ne perdono '+f1(mi.b)+' nei tubi. A '+ultima.n+' '+f1(ultima.b):'A Milano per ogni 10 litri consegnati se ne perdono '+f1(mi.b); 
  $('nn-glass').innerHTML=(primaSempre?'Milano è la prima delle 14 città sia nel 2018 sia nel 2024. ':'')+(peggio.length?'In '+(peggio.length===3?'tre':peggio.length)+' '+(peggio.length===1?'città la freccia va':'città le frecce vanno')+' verso destra: <b>'+elenco+'</b> '+(peggio.length===1?'perde':'perdono')+' più acqua che nel 2018. ':'')+'Misurate in percentuale dell’acqua messa in rete, Milano ne perde l’'+f0(mi.p24)+'%, la città a metà classifica tra le altre 13 il '+f0(md)+'%. Nel 2018 Milano perdeva il '+f1(mi.p18)+'%: è l’anno della pagina <a href="../acqua-del-sindaco/#perdite">L’acqua del sindaco</a>, l’unico che il Comune pubblica.';
  $('ch-glass').setAttribute('aria-label','Frecce: litri persi nella rete idrica ogni 10 consegnati, 14 città, dal 2018 al 2024. Milano '+f1(mi.b)+', '+ultima.n+' '+f1(ultima.b)+'.');
}
