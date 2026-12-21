/* ---------- capitolo nuovo: la banca sotto casa (First Cisl su dati Banca d'Italia, solo da citare: i numeri stanno qui, nessun file) ---------- */
var BK={{BK}};
var SPM='#E30613',SPI='#0b0d12',SPG='#aab1bd',ICH='paint-order:stroke;stroke:#fff;stroke-width:3.5px;stroke-linejoin:round';
function sp2(x){var r=(Math.round(Math.abs(x)*100)/100).toFixed(2).split('.');return (x<0?'−':'')+grp(r[0])+','+r[1]}
function spP(r){return 100*(r[2]-r[1])/r[1]}                       /* r = [citta, fine 2021, giugno 2026] */
function spMil(){return BK.citta.filter(function(r){return r[0]==='Milano'})[0]}
function spIta(){return BK.citta.filter(function(r){return r[0]==='Italia'})[0]}
function spDt(d){var m=['gen','feb','mar','apr','mag','giu','lug','ago','set','ott','nov','dic'];return m[+d.slice(5,7)-1]+' '+d.slice(0,4)}
function spMes(a,b){return (+b.slice(0,4)-+a.slice(0,4))*12+(+b.slice(5,7)-+a.slice(5,7))}
function spTitoli(){
  var m=spMil(),S=BK.serie,z=S.length-1;
  $('t-sp1').textContent='Milano ha perso '+f0(m[1]-m[2])+' sportelli bancari dal 2021: '+f1(spP(m))+'%, il calo più forte tra le grandi città insieme a Padova';
  $('t-sp2').textContent='Nel primo semestre 2026 a Milano gli sportelli bancari sono scesi di '+(S[z-1][1]-S[z][1]===1?'uno solo':f0(S[z-1][1]-S[z][1]))+': da '+f0(S[z-1][1])+' a '+f0(S[z][1]);
  $('t-sp3').textContent='A Milano chiudevano in media '+f1(spR()[0].r)+' sportelli al mese fino a settembre 2025; nel primo semestre 2026 '+f1(spR()[2].r)+' al mese';
}
function spR(){            /* ritmo: sportelli persi al mese tra un report e il successivo */
  var S=BK.serie,out=[];
  for(var i=1;i<S.length;i++){var n=S[i-1][1]-S[i][1],mm=spMes(S[i-1][0],S[i][0]);out.push({a:S[i-1][0],b:S[i][0],n:n,m:mm,r:n/mm})}
  return out;
}
function spA(){
  var R=BK.citta.slice().sort(function(a,b){return spP(a)-spP(b)}),box=$('ch-sp1'),W=width('ch-sp1'),mob=W<480,lw=mob?64:92,rw=mob?126:140,top=24,rh=mob?27:30,ph=R.length*rh,H=top+ph+8,x0=lw,x1=W-rw,hi=20;
  function X(v){return x0+v/hi*(x1-x0)}
  var s=svgOpen(W,H),lab='',tp='';
  [0,5,10,15,20].forEach(function(v){s+=L(X(v),top-4,X(v),top+ph,v===0?C.ink:C.grid,v===0?1.5:1)+T(X(v),top-10,v===0?'0':'−'+v+'%',{a:'middle',c:'m'})});
  R.forEach(function(r,i){
    var y=top+i*rh,p=spP(r),it=r[0]==='Italia',mi=r[0]==='Milano',col=mi?SPM:it?SPI:SPG;
    if(it)s+=L(4,y,W-4,y,C.ink,1)+L(4,y+rh,W-4,y+rh,C.ink,1);
    s+=T(x0-8,y+rh/2+4,esc(r[0]),{a:'end',st:(mi||it)?'font-weight:800':''})+hbar(x0,X(-p),y+5,rh-10,col);
    lab+=T(X(-p)+7,y+rh/2+4,'<tspan class="b">'+f1(p)+'%</tspan> <tspan style="fill:var(--mut)">'+f0(r[1]-r[2])+' chiusi</tspan>',{st:'font-size:12px'});
    tp+='<rect x="0" y="'+y+'" width="'+W+'" height="'+rh+'" fill="transparent"'+tip('<b>'+esc(r[0])+'</b><br>fine 2021: '+f0(r[1])+' sportelli<br>giugno 2026: '+f0(r[2])+'<br>'+f0(r[1]-r[2])+' in meno ('+f1(p)+'%)')+'/>';
  });
  box.innerHTML=s+lab+tp+'</svg>';
  var m=spMil(),pd=BK.citta.filter(function(r){return r[0]==='Padova'})[0],ro=BK.citta.filter(function(r){return r[0]==='Roma'})[0],it=spIta();
  $('nt-sp1').innerHTML='Milano e Padova sono praticamente pari: '+sp2(spP(m))+'% contro '+sp2(spP(pd))+'%. Roma ha chiuso più sportelli in numero ('+f0(ro[1]-ro[2])+'), ma partiva da '+f0(ro[1])+'. In tutta Italia gli sportelli sono passati da '+f0(it[1])+' a '+f0(it[2])+' ('+f1(spP(it))+'%).';
  var h='<div class="sc"><table><caption>Sportelli bancari, fine 2021 e giugno 2026</caption><tr><th>Città</th><th>Fine 2021</th><th>Giu 2026</th><th>Chiusi</th><th>Variazione</th></tr>';
  R.forEach(function(r){h+='<tr><td>'+(r[0]==='Italia'?'<b>Italia</b>':esc(r[0]))+'</td><td>'+f0(r[1])+'</td><td>'+f0(r[2])+'</td><td>'+f0(r[1]-r[2])+'</td><td>'+sp2(spP(r))+'%</td></tr>'});
  $('tb-sp1').innerHTML=h+'</table></div>';
}
function spYr(d){return +d.slice(0,4)+(+d.slice(5,7)-1)/12+(+d.slice(8,10))/365}
function spB(){
  var S=BK.serie,box=$('ch-sp2'),W=width('ch-sp2'),mob=W<480,padL=mob?34:42,padR=mob?58:70,top=14,ph=mob?210:250,bot=26,H=top+ph+bot,lo=80,hi=100,y0=2021.9,y1=2026.6;
  function X(d){return padL+(spYr(d)-y0)/(y1-y0)*(W-padL-padR)}function Y(v){return top+(hi-v)/(hi-lo)*ph}
  var s=svgOpen(W,H),m0=S[0][1],i0=S[0][2];
  [80,85,90,95,100].forEach(function(v){s+=L(padL,Y(v),W-padR,Y(v),v===100?C.axis:C.grid,1)+T(padL-6,Y(v)+4,String(v),{a:'end',c:'m'})});
  [2022,2023,2024,2025,2026].forEach(function(y){var x=padL+(y-y0)/(y1-y0)*(W-padL-padR);s+=L(x,top+ph,x,top+ph+4,C.axis,1)+T(x,top+ph+18,String(y),{a:'middle',c:'m'})});
  var xa=X(S[0][0]),xb=X(S[1][0]);
  s+='<rect x="'+r1(xa)+'" y="'+top+'" width="'+r1(xb-xa)+'" height="'+ph+'" fill="#f4f5f7"/>'+T((xa+xb)/2,Y(83.5),'nessun dato per città',{a:'middle',c:'m'})+T((xa+xb)/2,Y(83.5)+15,'nei report letti',{a:'middle',c:'m'});
  [[1,SPI,i0],[0,SPM,m0]].forEach(function(k){
    var P=S.map(function(r){return[X(r[0]),Y(100*r[k[0]+1]/k[2])]});
    s+='<path d="M'+r1(P[0][0])+' '+r1(P[0][1])+'L'+r1(P[1][0])+' '+r1(P[1][1])+'" fill="none" stroke="'+k[1]+'" stroke-width="2.6" stroke-linecap="round" stroke-dasharray="0.1 6"/>';
    s+='<path d="M'+P.slice(1).map(function(p){return r1(p[0])+' '+r1(p[1])}).join('L')+'" fill="none" stroke="'+k[1]+'" stroke-width="2.6" stroke-linejoin="round" stroke-linecap="round"/>';
    P.forEach(function(p,i){s+='<circle cx="'+r1(p[0])+'" cy="'+r1(p[1])+'" r="'+(i===P.length-1?5.5:4)+'" fill="'+k[1]+'" stroke="#fff" stroke-width="2"/>'});
    var z=S.length-1;
    s+=T(P[z][0]+10,P[z][1]+4,'<tspan class="b">'+f0(S[z][k[0]+1])+'</tspan>',{st:ICH});
  });
  /* tocco: un cerchio grande per ogni punto di ogni serie */
  S.forEach(function(r,i){[[1,SPM,m0,'Milano'],[2,SPI,i0,'Italia']].forEach(function(k){
    s+='<circle cx="'+r1(X(r[0]))+'" cy="'+r1(Y(100*r[k[0]]/k[2]))+'" r="'+(mob?16:14)+'" fill="transparent"'+tip('<b>'+k[3]+', '+esc(spDt(r[0]))+'</b><br>'+f0(r[k[0]])+' sportelli<br>fatto 100 il 2021: '+f1(100*r[k[0]]/k[2]))+'/>'})});
  box.innerHTML=s+'</svg>';
  var m=spMil(),z=S.length-1;
  $('sp-big').innerHTML='<span class="mi">Milano</span> <b>'+f0(S[0][1])+'</b> <span class="fr">→</span> <b>'+f0(S[z][1])+'</b> <small>sportelli bancari, da fine 2021 a giugno 2026</small>';
  var it=spIta();
  $('nt-sp2').innerHTML='Dal 2021 a settembre 2025 Milano scende più dell’Italia (indice '+f1(100*S[1][1]/S[0][1])+' contro '+f1(100*S[1][2]/S[0][2])+'). Poi il calo quasi si ferma: '+f0(S[z-1][1])+' sportelli a dicembre 2025, '+f0(S[z][1])+' a giugno 2026. In Italia nello stesso semestre ne sono stati persi '+f0(S[z-1][2]-S[z][2])+'. Un semestre fermo non è una tendenza.';
  var h='<div class="sc"><table><caption>Sportelli bancari nei report letti</caption><tr><th>Data</th><th>Milano</th><th>Italia</th><th>Milano, 2021 = 100</th><th>Italia, 2021 = 100</th></tr>';
  S.forEach(function(r){h+='<tr><td>'+esc(spDt(r[0]))+'</td><td>'+f0(r[1])+'</td><td>'+f0(r[2])+'</td><td>'+f1(100*r[1]/S[0][1])+'</td><td>'+f1(100*r[2]/S[0][2])+'</td></tr>'});
  $('tb-sp2').innerHTML=h+'</table></div>';
}
function spC(){
  var R=spR(),box=$('ch-sp3'),W=width('ch-sp3'),mob=W<480,top=6,rh=58,H=top+R.length*rh+4,x0=6,x1=W-52,hi=4;
  function X(v){return x0+v/hi*(x1-x0)}
  var s=svgOpen(W,H);
  R.forEach(function(r,i){
    var y=top+i*rh;
    s+=T(x0,y+16,'<tspan class="b">'+esc(spDt(r.a))+' → '+esc(spDt(r.b))+'</tspan>',{st:'font-size:13px'})+T(x0,y+31,f0(r.n)+' in '+f0(r.m)+' mesi',{c:'m'});
    s+=hbar(x0,X(r.r),y+38,14,SPM)+T(X(r.r)+7,y+50,'<tspan class="b">'+f1(r.r)+'</tspan>',{st:ICH});
    s+='<rect x="0" y="'+y+'" width="'+W+'" height="'+rh+'" fill="transparent"'+tip('<b>'+esc(spDt(r.a))+' → '+esc(spDt(r.b))+'</b><br>'+f0(r.n)+' sportelli in meno in '+f0(r.m)+' mesi<br>'+f1(r.r)+' al mese')+'/>';
  });
  box.innerHTML=s+'</svg>';
  $('nt-sp3').innerHTML='Un solo sportello in meno in sei mesi (da 575 a 574) è un numero troppo piccolo per dire che la discesa è finita: bastano due aperture o due chiusure per cambiare il risultato.';
  var h='<div class="sc"><table><caption>Sportelli di Milano persi tra un report e il successivo</caption><tr><th>Periodo</th><th>Persi</th><th>Mesi</th><th>Al mese</th></tr>';
  R.forEach(function(r){h+='<tr><td>'+esc(spDt(r.a))+' → '+esc(spDt(r.b))+'</td><td>'+f0(r.n)+'</td><td>'+f0(r.m)+'</td><td>'+f1(r.r)+'</td></tr>'});
  $('tb-sp3').innerHTML=h+'</table></div>';
}
function spInit(){spTitoli()}
