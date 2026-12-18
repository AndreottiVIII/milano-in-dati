/* ---------- chi vede cosa: una colonna per ogni combinazione di fonti (UpSet) ---------- */
function euler(){
  var F=[['pdm','Pietre della Memoria'],['osm','OpenStreetMap'],['wikidata','Wikidata'],['commons','Commons']];
  var combo=Object.keys(P.fonte).map(function(k){return{f:k.split('+'),n:P.fonte[k]}}).sort(function(a,b){return b.n-a.n});
  var tot={};F.forEach(function(x){tot[x[0]]=0;combo.forEach(function(c){if(c.f.indexOf(x[0])>=0)tot[x[0]]+=c.n})});
  var W=width('ch-eu'),lw=W<500?160:180,top=22,bh=170,gap=12,rh=26,nc=combo.length,cw=(W-lw)/nc,mx=combo[0].n,yb=top+bh,H=top+bh+gap+F.length*rh+6;
  function Y(v){return top+bh-v/mx*bh}
  var s=svgOpen(W,H)+L(lw,yb,W,yb,C.axis,1)+T(0,top+8,'targhe',{c:'m'});
  F.forEach(function(x,i){var y=yb+gap+i*rh;
    if(i%2===0)s+='<rect x="0" y="'+y+'" width="'+W+'" height="'+rh+'" fill="#eaf3fb"/>';
    s+=T(0,y+rh/2+4.5,x[1],{st:'font-weight:600;font-size:12.5px'})+T(lw-6,y+rh/2+4.5,tot[x[0]],{a:'end',c:'m'})});
  combo.forEach(function(x,j){
    var cx=lw+j*cw+cw/2,multi=x.f.length>1,c=multi?'#F58220':'#0072BC',bw=Math.min(24,cw-8),ys=[],nm=x.f.map(function(k){return F.filter(function(z){return z[0]===k})[0][1]});
    var g='<rect x="'+r1(cx-bw/2)+'" y="'+r1(Y(x.n))+'" width="'+r1(bw)+'" height="'+r1(yb-Y(x.n))+'" fill="'+c+'" rx="3"/><rect x="'+r1(cx-bw/2)+'" y="'+(yb-2)+'" width="'+r1(bw)+'" height="2" fill="'+c+'"/>';
    g+=T(cx,Y(x.n)-6,x.n,{a:'middle',c:'b'});
    F.forEach(function(z,i){var y=yb+gap+i*rh+rh/2,on=x.f.indexOf(z[0])>=0;if(on)ys.push(y);g+='<circle cx="'+r1(cx)+'" cy="'+r1(y)+'" r="'+(on?6:4)+'" fill="'+(on?C.ink:'#c9ced6')+'"/>'});
    if(ys.length>1)g+=L(cx,ys[0],cx,ys[ys.length-1],C.ink,2.5);
    g+='<rect x="'+r1(lw+j*cw)+'" y="'+(top-10)+'" width="'+r1(cw)+'" height="'+(H-top+10)+'" fill="transparent"'+tip('<b>'+(multi?'In ':'Solo in ')+nm.join(' e in ')+'</b><br>'+x.n+' targhe')+'/>';
    s+=g;
  });
  $('ch-eu').innerHTML=s+'</svg>';
  $('lg-eu').innerHTML='<span>'+sw('#0072BC')+'in una fonte sola</span><span>'+sw('#F58220')+'in due fonti</span>';
  var o12=P.fonte['osm+pdm'],o23=P.fonte['osm+wikidata'],pdm=tot.pdm,osm=tot.osm,tot2=o12+o23,chap=Math.round((pdm+1)*(osm+1)/(o12+1)-1);
  $('nt-eu').innerHTML='<li><b class="nb">1</b><span>Pietre della Memoria e OpenStreetMap, le due fonti grandi, hanno in comune solo '+o12+' targhe: su '+osm+' di OpenStreetMap, appena una su quattro è anche nell’altro elenco.</span></li>'+
    '<li><b class="nb">2</b><span>Quando due elenchi indipendenti si sovrappongono così poco, il totale vero è molto più grande. Con il metodo «cattura e ricattura» dei biologi che contano i pesci di un lago, applicato a queste due fonti, vengono <b>circa '+f0(Math.round(chap/100)*100)+' targhe</b> (l’altra stima della pagina, da OpenStreetMap e Wikidata, dà circa '+f0(Math.round(P.aperti.stima.stima_grezza_totale/100)*100)+'): è solo un ordine di grandezza, cioè «più di mille», non un numero preciso, perché le fonti non cercano a caso.</span></li>';
  $('t-eu').textContent='Su '+f0(P.n)+' targhe solo '+tot2+' sono viste da più di una fonte: le fonti si sovrappongono quasi per niente, quindi le targhe vere sono molte di più';
  if(!$('tab-eu').firstChild){
    var tb='<thead><tr><th>Fonti</th><th>Targhe</th></tr></thead><tbody>';
    combo.forEach(function(x){tb+='<tr><td>'+x.f.map(function(k){return F.filter(function(z){return z[0]===k})[0][1]}).join(' + ')+'</td><td>'+x.n+'</td></tr>'});
    tb+='<tr><td><b>Totale</b></td><td>'+P.n+'</td></tr>';F.forEach(function(x){tb+='<tr><td>In tutto in '+x[1]+'</td><td>'+tot[x[0]]+'</td></tr>'});
    $('tab-eu').innerHTML=tb+'</tbody>';
  }
}
