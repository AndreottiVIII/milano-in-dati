/* ---------- capitolo nuovo: il pieno, pompa per pompa (benzina self, MIMIT, IODL 2.0) ---------- */
var PZ,PZG=null,PZSEL=0,PZPK=[];
var PZCL=[{t:'oltre 5 cent in meno',c:'#1d64a8'},{t:'da 1,5 a 5 cent in meno',c:'#8fbbe3'},{t:'entro 1,5 cent dal prezzo comune',c:'#9aa1ad'},{t:'da 1,5 a 5 cent in più',c:'#fbb77a'},{t:'oltre 5 cent in più',c:'#F58220'}];
function pzDm(p){return Math.round((p-PZ.mediana)*1000)}            /* millesimi di euro sul prezzo comune */
function pzK(p){var d=pzDm(p);return d<-50?0:d<-15?1:d<=15?2:d<=50?3:4}
function pzCent(dm){var c=Math.abs(dm)/10;return (Math.abs(c-Math.round(c))<0.05?f0(c):fd(c,1))}
function pzAnno(y){
  var L=PZ.mensile.filter(function(m){return m[0].slice(0,4)===y}),a=function(f){return L.reduce(function(s,m){return s+f(m)},0)/L.length};
  return {mm:100*a(function(m){return m[6]-m[4]}),fa:100*a(function(m){return m[5]-m[3]}),o20:a(function(m){return m[7]}),n:a(function(m){return m[1]}),med:a(function(m){return m[4]}),k:L.length};
}
function pzTitoli(){
  var P=PZ.pompe,mn=P[0],mx=P[P.length-1],a15=pzAnno('2015'),a25=pzAnno('2025');
  $('t-pm').textContent='Il pieno di benzina più economico di Milano costa '+f0(PZ.litri*(mx[4]-mn[4]))+' euro meno del più caro';
  $('sb-pm').textContent='Benzina self, prezzo alle 8 di domenica 20 dicembre 2026 in '+f0(PZ.n)+' distributori del Comune: da '+fd(mn[4],3)+' € al litro ('+mn[0]+', '+mn[1]+') a '+fd(mx[4],3)+' ('+mx[0]+', '+mx[1]+'). Ogni pallino è un distributore: blu costa meno del prezzo più comune ('+fd(PZ.mediana,3)+' € al litro), arancio di più. Tocca la mappa per leggere il distributore più vicino al dito.';
  $('t-pf').textContent='La pompa più cara di Milano chiede '+f0(a25.mm)+' centesimi al litro più del prezzo comune: nel 2015 erano '+f0(a15.mm);
  $('t-pf2').textContent='Il centro si stringe, da '+f0(a15.fa)+' a '+f0(a25.fa)+' centesimi; la punta si allunga, da +'+f0(a15.mm)+' a +'+f0(a25.mm);
}
function pzGeo(){
  if(PZG)return PZG;
  var g={lo0:9e9,lo1:-9e9,la0:9e9,la1:-9e9,kx:Math.cos(45.46*Math.PI/180)};
  function each(c,f){if(typeof c[0]==='number')f(c);else c.forEach(function(z){each(z,f)})}
  function add(lo,la){g.lo0=Math.min(g.lo0,lo);g.lo1=Math.max(g.lo1,lo);g.la0=Math.min(g.la0,la);g.la1=Math.max(g.la1,la)}
  PZ.municipi.forEach(function(m){each(m.c,function(p){add(p[0],p[1])})});
  PZ.pompe.forEach(function(p){add(p[3],p[2])});
  return PZG=g;
}
function pzCard(i){
  var p=PZ.pompe[i],dm=pzDm(p[4]),k=pzK(p[4]),c=PZCL[k].c;
  var conf=dm===0?'uguale al prezzo più comune':pzCent(dm)+(pzCent(dm)==='1'?' centesimo':' centesimi')+(dm<0?' in meno':' in più')+' del prezzo più comune';
  $('pm-card').style.setProperty('--c',c);
  $('pm-card').innerHTML='<b>'+esc(p[0])+'</b> · '+esc(p[1])+'<br>Benzina self <b>'+fd(p[4],3)+'</b> € al litro: '+conf+'. Un pieno da '+PZ.litri+' litri costa '+fd(PZ.litri*p[4],2)+' €.'+
    '<br><span style="color:var(--mut)">'+(p[5]?'Servito '+fd(p[5],3)+' · ':'')+(p[6]?'gasolio self '+fd(p[6],3):'gasolio self non comunicato')+'</span>';
}
function pzSel(i){
  PZSEL=i;pzCard(i);
  var r=document.getElementById('pm-ring'),G=PZG,p=PZ.pompe[i];
  if(r&&G&&G.X){r.setAttribute('cx',r1(G.X(p[3])));r.setAttribute('cy',r1(G.Y(p[2])));r.setAttribute('r',G.r+3.5);r.setAttribute('stroke',C.ink);}
  [].forEach.call(document.querySelectorAll('.pm2 button'),function(b){b.setAttribute('aria-pressed',+b.getAttribute('data-i')===i?'true':'false')});
}
function pzMappa(){
  var box=$('ch-pm'),W=width('ch-pm'),G=pzGeo(),mob=W<480,sc=(W-4)/((G.lo1-G.lo0)*G.kx),H=Math.round((G.la1-G.la0)*sc)+4;
  function X(lo){return 2+(lo-G.lo0)*G.kx*sc}function Y(la){return 2+(G.la1-la)*sc}
  G.X=X;G.Y=Y;G.r=mob?4.6:6;G.W=W;
  var s=svgOpen(W,H),mp='';
  PZ.municipi.forEach(function(m){
    var polys=m.g==='Polygon'?[m.c]:m.c,d='';
    polys.forEach(function(po){po.forEach(function(ring){d+='M'+ring.map(function(q){return r1(X(q[0]))+' '+r1(Y(q[1]))}).join('L')+'Z'})});
    s+='<path d="'+d+'" fill="#f1f3f6" stroke="#d3d8df" stroke-width="1" stroke-linejoin="round"/>';
  });
  /* il Duomo e il cerchio di 2 km */
  var dx=X(PZ.duomo[1]),dy=Y(PZ.duomo[0]),rr=2/111.2*sc;
  s+='<circle cx="'+r1(dx)+'" cy="'+r1(dy)+'" r="'+r1(rr)+'" fill="none" stroke="#0b0d12" stroke-opacity=".38" stroke-width="1"/>';
  /* i distributori: i più lontani dal prezzo comune sopra */
  var ord=PZ.pompe.map(function(p,i){return i}).sort(function(a,b){return Math.abs(PZ.pompe[a][4]-PZ.mediana)-Math.abs(PZ.pompe[b][4]-PZ.mediana)});
  ord.forEach(function(i){
    var p=PZ.pompe[i],k=pzK(p[4]);
    s+='<circle cx="'+r1(X(p[3]))+'" cy="'+r1(Y(p[2]))+'" r="'+(G.r+(k===0||k===4?1.4:0))+'" fill="'+PZCL[k].c+'" stroke="#fff" stroke-width="1.3"/>';
  });
  s+=T(dx,dy-rr-6,'entro 2 km dal Duomo',{a:'middle',c:'b',st:ICH+';font-size:12px'});
  s+=L(dx-5,dy,dx+5,dy,C.ink,2.4)+L(dx,dy-5,dx,dy+5,C.ink,2.4)+T(dx+8,dy+16,'Duomo',{c:'b',st:ICH+';font-size:12px'});
  s+='<circle id="pm-ring" cx="0" cy="0" r="0" fill="none" stroke="#0b0d12" stroke-width="2.4"/>';
  box.innerHTML=s+'</svg>';
  if(!box.getAttribute('data-ok')){
    box.setAttribute('data-ok','1');box.style.cursor='pointer';
    function pick(e){
      var sv=box.querySelector('svg'),b=sv.getBoundingClientRect(),k=W/b.width,x=(e.clientX-b.left)*k,y=(e.clientY-b.top)*k,best=-1,bd=1e9;
      PZ.pompe.forEach(function(p,i){var d=Math.hypot(G.X(p[3])-x,G.Y(p[2])-y);if(d<bd){bd=d;best=i}});
      if(best>=0&&bd<34)pzSel(best);
    }
    box.addEventListener('click',pick);
    box.addEventListener('pointermove',function(e){if(e.pointerType==='mouse')pick(e)});
  }
  pzSel(PZSEL);
}
function pzLegenda(){
  var cnt=[0,0,0,0,0];PZ.pompe.forEach(function(p){cnt[pzK(p[4])]++});
  $('lg-pm').innerHTML=PZCL.map(function(c,k){return '<span><i class="dot" style="background:'+c.c+'"></i>'+c.t+' · '+cnt[k]+'</span>'}).join('');
}
function pzListe(){
  function li(i,n){var p=PZ.pompe[i],c=PZCL[pzK(p[4])].c;return '<li><button type="button" data-i="'+i+'" style="--c:'+c+'"'+' aria-pressed="false"><b>'+fd(p[4],3)+'</b> '+esc(p[0])+', '+esc(p[1])+'</button></li>'}
  var n=PZ.pompe.length,a='',b='',i;
  for(i=0;i<5;i++)a+=li(i);for(i=n-1;i>=n-5;i--)b+=li(i);
  $('pm-eco').innerHTML=a;$('pm-care').innerHTML=b;
  [].forEach.call(document.querySelectorAll('.pm2 button'),function(el){el.addEventListener('click',function(){pzSel(+el.getAttribute('data-i'))})});
}
function pzNote(){
  var A=PZ.anello,P=PZ.pompe,n=P.length;
  var dif=A.centro_mediana-A.lontano_mediana;
  $('nt-pm').innerHTML='Il centro costa di più: entro 2 km dal Duomo ('+A.centro_n+' distributori) il prezzo comune è '+fd(A.centro_mediana,3)+' €, a 6-8 km ('+A.lontano_n+') è '+fd(A.lontano_mediana,3)+' €: '+f0(Math.round(dif*100))+' centesimi, circa '+f0(Math.round(dif*PZ.litri))+' euro a pieno. Solo '+P.filter(function(p){return pzDm(p[4])<-50}).length+' pompe stanno oltre 5 centesimi sotto il prezzo comune, '+P.filter(function(p){return pzDm(p[4])>50}).length+' oltre 5 sopra. Alla stessa pompa il servito costa in mediana '+f0(PZ.servito_in_piu*100)+' centesimi in più: '+fd(PZ.servito_in_piu*PZ.litri,1)+' euro a pieno. Il gasolio self costa più della benzina: '+fd(PZ.gasolio_mediana,3)+' € al litro in mediana. Su '+f0(PZ.n_impianti)+' distributori del Comune, '+f0(PZ.n)+' hanno un prezzo recente della benzina self.';
}
function pzTabella(){
  var h='<div class="sc"><table><caption>Benzina self, gasolio e servito il 20 dicembre 2026, euro al litro, dal più economico al più caro</caption><tr><th>Marca e via</th><th>Benzina self</th><th>Benzina servito</th><th>Gasolio self</th><th>Gasolio servito</th></tr>';
  PZ.pompe.forEach(function(p){h+='<tr><td>'+esc(p[0])+', '+esc(p[1])+'</td><td>'+fd(p[4],3)+'</td><td>'+(p[5]?fd(p[5],3):'–')+'</td><td>'+(p[6]?fd(p[6],3):'–')+'</td><td>'+(p[7]?fd(p[7],3):'–')+'</td></tr>'});
  $('tb-pm').innerHTML=h+'</table></div>';
  var M=PZ.mensile;
  h='<div class="sc"><table><caption>Benzina self a Milano, euro al litro: media dei valori giornalieri di ogni mese</caption><tr><th>Mese</th><th>Pompe</th><th>Più economica</th><th>10° perc.</th><th>Prezzo comune</th><th>90° perc.</th><th>Più cara</th></tr>';
  M.slice().reverse().forEach(function(m){h+='<tr><td>'+inMese(m[0])+'</td><td>'+f0(m[1])+'</td><td>'+fd(m[2],3)+'</td><td>'+fd(m[3],3)+'</td><td>'+fd(m[4],3)+'</td><td>'+fd(m[5],3)+'</td><td>'+fd(m[6],3)+'</td></tr>'});
  $('tb-pf').innerHTML=h+'</table></div>';
  h='<div class="sc"><table><caption>Medie per anno (2026: gennaio-settembre)</caption><tr><th>Anno</th><th>Pompe al giorno</th><th>Pompa più cara sopra il prezzo comune (cent)</th><th>Fascia 8 su 10 (cent)</th><th>Pompe oltre +20 cent</th></tr>';
  var ys=[];M.forEach(function(m){var y=m[0].slice(0,4);if(ys.indexOf(y)<0)ys.push(y)});
  ys.forEach(function(y){var a=pzAnno(y);h+='<tr><td>'+y+'</td><td>'+f0(a.n)+'</td><td>'+fd(a.mm,1)+'</td><td>'+fd(a.fa,1)+'</td><td>'+fd(a.o20,1)+'</td></tr>'});
  $('tb-pf2').innerHTML=h+'</table></div>';
}
function pzLinee(){
  var M=PZ.mensile,n=M.length,z=n-1,box=$('ch-pf'),W=width('ch-pf'),mob=W<480,padL=mob?34:42,padR=10,top=14,ph=mob?230:280,bot=26,H=top+ph+bot,lo=1.2,hi=3.0;
  function X(i){return padL+i/z*(W-padL-padR)}function Y(v){return top+(hi-v)/(hi-lo)*ph}
  var s=svgOpen(W,H),k;
  [1.5,2,2.5,3].forEach(function(v){s+=L(padL,Y(v),W-padR,Y(v),C.grid,1)+T(padL-6,Y(v)+4,fd(v,1),{a:'end',c:'m'})});
  M.forEach(function(m,i){if(m[0].slice(5)==='01'){var yy=+m[0].slice(0,4);if(yy%2===1){s+=L(X(i),top+ph,X(i),top+ph+4,C.axis,1)+T(X(i),top+ph+18,String(yy),{a:i===0?'start':'middle',c:'m'})}}});
  /* fascia 8 su 10 */
  var up=M.map(function(m,i){return(i?'L':'M')+r1(X(i))+' '+r1(Y(m[5]))}).join(''),dn=M.map(function(m,i){return[X(i),Y(m[3])]}).reverse().map(function(p){return 'L'+r1(p[0])+' '+r1(p[1])}).join('');
  s+='<path d="'+up+dn+'Z" fill="#8fbbe3" fill-opacity=".8"/>';
  s+='<path d="'+icPath(M.map(function(m,i){return[X(i),Y(m[6])]}))+'" fill="none" stroke="#F58220" stroke-width="2" stroke-linejoin="round" stroke-linecap="round"/>';
  s+='<path d="'+icPath(M.map(function(m,i){return[X(i),Y(m[4])]}))+'" fill="none" stroke="#0b0d12" stroke-width="2.6" stroke-linejoin="round" stroke-linecap="round"/>';
  /* etichette di fine serie */
  var e=M[z];
  s+=icDot(X(z),Y(e[4]),4.5,'#0b0d12','stroke="#fff" stroke-width="2"')+icDot(X(z),Y(e[6]),4,'#F58220','stroke="#fff" stroke-width="2"');
  s+=T(X(z)+2,Y(e[4])-9,'<tspan class="b">'+fd(e[4],3)+'</tspan>',{a:'end',st:ICH});
  s+=T(X(z)+2,Y(e[6])-9,'<tspan class="b">'+fd(e[6],2)+'</tspan>',{a:'end',st:ICH});
  /* il massimo della pompa più cara */
  var ik=0;M.forEach(function(m,i){if(m[6]>M[ik][6])ik=i});
  if(ik<z-8)s+=icDot(X(ik),Y(M[ik][6]),3.5,'#F58220','stroke="#fff" stroke-width="1.5"')+T(X(ik)-6,Y(M[ik][6])-8,'<tspan class="b">'+fd(M[ik][6],2)+'</tspan> a '+inMese(M[ik][0]),{a:'end',st:ICH});
  /* tocco: una colonna per mese */
  var sw2=(W-padL-padR)/z;
  M.forEach(function(m,i){
    s+='<rect x="'+r1(X(i)-sw2/2)+'" y="'+top+'" width="'+r1(sw2)+'" height="'+ph+'" fill="transparent"'+tip('<b>'+esc(inMese(m[0]))+'</b><br>'+sw('#0b0d12')+'prezzo comune '+fd(m[4],3)+' €<br>'+sw('#8fbbe3')+'8 pompe su 10 tra '+fd(m[3],3)+' e '+fd(m[5],3)+'<br>'+sw('#F58220')+'la più cara '+fd(m[6],3)+' € (+'+f0(100*(m[6]-m[4]))+' cent)<br>pompe: '+f0(m[1])+', oltre +20 cent: '+fd(m[7],1))+'/>';
  });
  box.innerHTML=s+'</svg>';
  var p=M[z];
  $('nt-pf').innerHTML='Il prezzo comune più alto della serie è quello di '+inMese(M.reduce(function(a,m){return m[4]>a[4]?m:a})[0])+': '+fd(Math.max.apply(null,M.map(function(m){return m[4]})),3)+' € al litro. Le pompe oltre 20 centesimi sopra il prezzo comune erano in media '+f0(pzAnno('2015').o20)+' al giorno nel 2015 e sono '+f0(pzAnno('2025').o20)+' nel 2025.';
}
function pzForbice(){
  var M=PZ.mensile,n=M.length,z=n-1,box=$('ch-pf2'),W=width('ch-pf2'),mob=W<480,padL=mob?30:38,padR=10,top=16,ph=mob?220:260,bot=26,H=top+ph+bot,hi=120,lo=0;
  function X(i){return padL+i/z*(W-padL-padR)}function Y(v){return top+(hi-v)/(hi-lo)*ph}
  var s=svgOpen(W,H);
  [0,20,40,60,80,100].forEach(function(v){s+=L(padL,Y(v),W-padR,Y(v),v===0?C.ink:C.grid,v===0?1.5:1)+T(padL-6,Y(v)+4,String(v),{a:'end',c:'m'})});
  M.forEach(function(m,i){if(m[0].slice(5)==='01'){var yy=+m[0].slice(0,4);if(yy%2===1){s+=L(X(i),Y(0),X(i),Y(0)+4,C.axis,1)+T(X(i),top+ph+18,String(yy),{a:i===0?'start':'middle',c:'m'})}}});
  var pu=M.map(function(m,i){return[X(i),Y(100*(m[6]-m[4]))]}),fa=M.map(function(m,i){return[X(i),Y(100*(m[5]-m[3]))]});
  s+='<path d="'+icPath(fa)+'" fill="none" stroke="#1d64a8" stroke-width="2.2" stroke-linejoin="round" stroke-linecap="round"/>';
  s+='<path d="'+icPath(pu)+'" fill="none" stroke="#F58220" stroke-width="2.2" stroke-linejoin="round" stroke-linecap="round"/>';
  /* medie del 2015 e del 2025 */
  ['2015','2025'].forEach(function(y){
    var a=pzAnno(y),i0=M.findIndex(function(m){return m[0]===y+'-01'}),i1=i0+11;
    s+=L(X(i0),Y(a.mm),X(i1),Y(a.mm),'#F58220',5)+L(X(i0),Y(a.fa),X(i1),Y(a.fa),'#1d64a8',5);
    var xm=y==='2015'?X(i0):X(i1);
    s+=T(xm,Y(a.mm)-9,'<tspan class="b">+'+f0(a.mm)+'</tspan>',{a:y==='2015'?'start':'end',st:ICH});
    s+=T(xm,Y(a.fa)+19,'<tspan class="b">'+f0(a.fa)+'</tspan>',{a:y==='2015'?'start':'end',st:ICH});
  });
  /* il massimo e l'ultimo mese */
  var ik=0;M.forEach(function(m,i){if(m[6]-m[4]>M[ik][6]-M[ik][4])ik=i});
  var mx=100*(M[ik][6]-M[ik][4]);
  s+=icDot(X(ik),Y(mx),3.5,'#F58220','stroke="#fff" stroke-width="1.5"')+T(X(ik)-6,Y(mx)-3,'<tspan class="b">+'+f0(mx)+'</tspan> a '+inMese(M[ik][0]),{a:'end',st:ICH});
  /* tocco */
  var sw2=(W-padL-padR)/z;
  M.forEach(function(m,i){
    s+='<rect x="'+r1(X(i)-sw2/2)+'" y="'+top+'" width="'+r1(sw2)+'" height="'+ph+'" fill="transparent"'+tip('<b>'+esc(inMese(m[0]))+'</b><br>'+sw('#F58220')+'la più cara: +'+f0(100*(m[6]-m[4]))+' cent sul prezzo comune<br>'+sw('#1d64a8')+'fascia 8 pompe su 10: '+f0(100*(m[5]-m[3]))+' cent<br>pompe oltre +20 cent: '+fd(m[7],1))+'/>';
  });
  box.innerHTML=s+'</svg>';
  var a15=pzAnno('2015'),a25=pzAnno('2025');
  $('nt-pf2').innerHTML='Nel 2015 la pompa più cara stava in media '+f0(a15.mm)+' centesimi sopra il prezzo comune, nel 2025 '+f0(a25.mm)+'; il massimo mensile è di '+inMese(M[ik][0])+': '+f0(mx)+'. La fascia dove sta l’80% dei distributori era larga '+f0(a15.fa)+' centesimi nel 2015 e '+f0(a25.fa)+' nel 2025. Nel 2015 comunicavano il prezzo in media '+f0(a15.n)+' pompe al giorno, nel 2025 '+f0(a25.n)+'.';
}
function pzInit(){pzTitoli();pzLegenda();pzListe();pzNote();pzTabella()}
