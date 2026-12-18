/* ---------- quartieri: una riga del tempo per quartiere ---------- */
function quartieri(S){
  var q={},qm={},q0={};
  S.forEach(function(e){if(e.nil){q[e.nil]=(q[e.nil]||0)+1;qm[e.nil]=(qm[e.nil]||0)+mm(e)}});
  ALL.forEach(function(e){if(e.nil)q0[e.nil]=(q0[e.nil]||0)+1});
  var k0=Object.keys(q0).sort(function(a,b){return q0[b]-q0[a]});
  var ks=Object.keys(q).sort(function(a,b){return q[b]-q[a]||qm[b]-qm[a]}).slice(0,8);
  var W2=width('ch-quart'),rr=W2<500?82:110,l=4,rh=74,top=22,H=top+ks.length*rh+20;
  function X(y){return l+(y-1915)/(2022-1915)*(W2-l-rr)}
  function nome(k){return k.replace(/ - /g,' · ')}
  var s2='';
  if(ks.length){
    s2+='<rect x="'+r1(X(1969))+'" y="'+(top-6)+'" width="'+r1(X(1984.9)-X(1969))+'" height="'+(H-top-14)+'" fill="#fff0b3"/>';
    [1920,1945,1970,1995,2020].forEach(function(a){s2+=L(X(a),top-6,X(a),H-20,'#cfe2f3',1)+T(X(a),H-5,a,{a:'middle',c:'m'})});
    s2+=T(W2,12,'eventi · morti',{a:'end',c:'m'});
    ks.forEach(function(k,i){
      var y0=top+i*rh,yl=y0+42,ev=S.filter(function(e){return e.nil===k}).sort(function(a,b){return a.d<b.d?-1:1});
      s2+=T(l,y0+12,esc(nome(k)),{c:'b',st:'font-size:13px'});
      s2+=L(X(1915),yl,X(2022),yl,'#8fbbe3',2);
      s2+=T(W2,yl+5,q[k]+' · '+qm[k],{a:'end',c:'b',st:'font-size:15px'});
      var fatti=[],big=null;
      ev.forEach(function(e){
        var x=X(e.y+(+e.d.slice(5,7)-1)/12),kk=0;
        while(fatti.some(function(f){return f.k===kk&&Math.abs(f.x-x)<8.5}))kk++;
        fatti.push({x:x,k:kk});
        var cy=yl+(kk%2?1:-1)*Math.ceil(kk/2)*8,m=mm(e);
        s2+=(m>0?circ(x,cy,4.4,'#1d64a8',' stroke="#fff" stroke-width="1.5" style="pointer-events:none"'):circ(x,cy,3.8,'#fff',' stroke="#4f93cf" stroke-width="2" style="pointer-events:none"'));
        s2+=circ(x,cy,11,'transparent',tip('<b>'+esc(e.t)+'</b><br>'+dfmt(e.d)+' · '+(e.m==null?'morti non indicati':m+(m===1?' morto':' morti'))));
        if(m>0&&(!big||m>big.m))big={m:m,x:x,y:e.y};
      });
      if(big&&big.m>=15)s2+=T(Math.min(big.x+8,W2-rr-40),yl+22,big.y+': '+big.m+' morti',{c:'halo',st:'font-size:12px'});
    });
  }
  $('ch-quart').innerHTML=ks.length?svgOpen(W2,H)+s2+'</svg>':'<p class="note">Nessun evento con luogo preciso in questa scelta.</p>';
  // titolo: dai dati di tutti gli eventi
  var k=k0[0],ke=ALL.filter(function(e){return e.nil===k}),a=ke.filter(function(e){return e.y<=1922}),b=ke.filter(function(e){return e.y>=1969&&e.y<=1984});
  function rng(v,lo){var ys=v.map(function(e){return e.y}),m1=Math.min.apply(null,ys),m2=Math.max.apply(null,ys);return m1===m2?String(m1):m1+'-'+String(m2).slice(2)}
  $('t-quart').textContent='Il quartiere '+k+' ha più eventi di violenza politica di ogni altro: '+q0[k]+(a.length+b.length===q0[k]&&a.length&&b.length?', '+a.length+' nel '+rng(a)+' e '+b.length+' tra il '+Math.min.apply(null,b.map(function(e){return e.y}))+' e il '+Math.max.apply(null,b.map(function(e){return e.y})):'');
  // tabella
  var tb='<table class="kt"><caption>Gli eventi del grafico, con i filtri scelti sopra</caption><thead><tr><th style="text-align:left">Quartiere</th><th>Data</th><th style="text-align:left">Evento</th><th>Morti</th></tr></thead><tbody>';
  ks.forEach(function(k){S.filter(function(e){return e.nil===k}).sort(function(a,b){return a.d<b.d?-1:1}).forEach(function(e){tb+='<tr><td style="text-align:left">'+esc(nome(k))+'</td><td>'+esc(dfmt(e.d))+'</td><td style="text-align:left">'+esc(e.t)+'</td><td>'+(e.m==null?'–':e.m)+'</td></tr>'})});
  $('tb-quart').innerHTML=ks.length?tb+'</tbody></table>':'';
}
