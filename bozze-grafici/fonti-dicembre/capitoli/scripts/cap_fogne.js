/* ---------- 3. il profilo del Lambro: da Lesmo al Po, punteggio LIMeco con le cinque classi come fasce ---------- */
function linea(){
  var W=width('ch-linea'),narrow=W<568,l=30,r=narrow?70:90,t=14,b=14,H=narrow?330:350;
  function X(x){return l+16+x/5*(W-l-r-32)}
  function Y(v){return t+(1-v/0.8)*(H-t-b)}
  var BAND=[['elevato',0.66,0.8,'#6aa6dc'],['buono',0.5,0.66,'#b5d3ee'],['sufficiente',0.33,0.5,'#eceef1'],['scarso',0.17,0.33,'#fcc38a'],['cattivo',0,0.17,'#f7983f']];
  var LAM=[['lesmo','Lesmo',0],['peschiera','Peschiera B.',1],['santangelo','Sant’Angelo L.',3],['orio','Orio Litta',4],['po','Po a Somaglia',5]];
  var AFF=[['vettabbia','Vettabbia',2,9],['locate','Lambro Mer. a Locate',2,-9],['lmsantangelo','Lambro Mer. a S. Angelo',2.55,0]];
  function clN(f){var c=cl(f.classe_2020);return c?c.n:''}
  var s='';
  BAND.forEach(function(z){s+='<rect x="'+l+'" y="'+r1(Y(z[2]))+'" width="'+(W-4-l)+'" height="'+r1(Y(z[1])-Y(z[2])-1)+'" fill="'+z[3]+'"/>'+
    T(W-4,(Y(z[1])+Y(z[2]))/2+4,z[0],{a:'end',c:'b',st:'font-size:12px'})});
  [0,0.33,0.66].forEach(function(v){s+=T(l-5,Y(v)+4,v?f2(v).replace(/0$/,''):'0',{a:'end',c:'m'})});
  // affluenti: da dove entrano gli scarichi di Milano
  AFF.forEach(function(a){var f=F(a[0]),x=X(a[2])+a[3];
    s+='<circle cx="'+r1(x)+'" cy="'+r1(Y(f.limeco_2020))+'" r="5" fill="#5f6673" stroke="#fff" stroke-width="2"/>'+
       '<circle cx="'+r1(x)+'" cy="'+r1(Y(f.limeco_2020))+'" r="12" fill="transparent"'+tip('<b>'+esc(f.nome)+'</b><br>'+f2(f.limeco_2020)+' nel 2020 ('+clN(f)+')<br>'+f2(f.limeco_2013)+' nel 2013')+'/>'});
  s+=T(X(2.15),Y(0.035),'↑ scarichi di Milano',{a:'middle',st:'font-size:12px'});
  // Lambro: 2020 linea nera, 2013 pallini vuoti
  s+='<polyline points="'+LAM.map(function(p){return r1(X(p[2]))+','+r1(Y(F(p[0]).limeco_2020))}).join(' ')+'" fill="none" stroke="#0b0d12" stroke-width="2.5" stroke-linejoin="round"/>';
  var POS={lesmo:[-6,-24,'start'],peschiera:[6,24,'end'],santangelo:[0,-14,'middle'],orio:[8,22,'start'],po:[-10,22,'end']};
  LAM.forEach(function(p){var f=F(p[0]),x=X(p[2]);
    if(f.limeco_2013!=null)s+='<circle cx="'+r1(x)+'" cy="'+r1(Y(f.limeco_2013))+'" r="4.5" fill="#fff" stroke="#0b0d12" stroke-width="1.5"/>';
    s+='<circle cx="'+r1(x)+'" cy="'+r1(Y(f.limeco_2020))+'" r="5.5" fill="#0b0d12" stroke="#fff" stroke-width="2"/>';
    s+='<rect x="'+r1(x-16)+'" y="'+t+'" width="32" height="'+(H-t-b)+'" fill="transparent"'+tip('<b>'+esc(f.nome)+'</b><br>'+f2(f.limeco_2020)+' nel 2020 ('+clN(f)+')<br>'+f2(f.limeco_2019)+' nel 2019<br>'+f2(f.limeco_2018)+' nel 2018<br>'+(f.limeco_2013!=null?f2(f.limeco_2013):'dato non disponibile')+' nel 2013')+'/>';
    var q=POS[p[0]];s+=T(x+q[0],Y(f.limeco_2020)+q[1],p[1],{a:q[2],c:'b',st:'font-size:12.5px'})});
  s+=T(X(0)+10,Y(F('lesmo').limeco_2020)+5,f2(F('lesmo').limeco_2020),{c:'b'});
  s+=T(X(3)+8,Y(F('santangelo').limeco_2020)+16,f2(F('santangelo').limeco_2020),{c:'b'});
  s+=T(X(5)-10,Y(F('po').limeco_2020)+5,f2(F('po').limeco_2020),{a:'end',c:'b'});
  $('ch-linea').innerHTML=svgOpen(W,H)+s+'</svg>';
  $('lg-classi').innerHTML='<span><i class="ln" style="background:#0b0d12"></i>Lambro nel 2020</span><span><i class="dot" style="background:#fff;border:2px solid #0b0d12"></i>Lambro nel 2013</span><span><i class="dot" style="background:#5f6673"></i>Vettabbia e Lambro Meridionale, 2020</span>';
  var o=F('orio'),v=F('vettabbia'),g=F('grande'),le=F('lesmo'),sa=F('santangelo');
  $('t-linea').textContent='Il Lambro arriva a Milano «'+cl(le.classe_2020).n+'» e ne esce «'+cl(sa.classe_2020).n+'»: a Sant’Angelo il punteggio è un terzo di quello di Lesmo';
  var nv=['martesana','grande','pavese'].map(F);
  $('nt-linea').innerHTML='Tra Peschiera e Sant’Angelo il Lambro riceve l’acqua dei depuratori di Milano (Nosedo e San Rocco, con la Vettabbia e il Lambro Meridionale), già in classe «scarso» o «cattivo». Solo l’acqua del Po, molto più abbondante, lo riporta a «'+cl(F('po').classe_2020).n+'». Dal 2013 al 2020 nessun punto del Lambro cambia classe. I Navigli (acqua di Ticino e Adda), non nel grafico, sono in classe «'+nv.map(function(f){return cl(f.classe_2020).n}).filter(function(x,i,a){return a.indexOf(x)===i}).join('» e «')+'» in tutti e tre i punti. Sul Lambro scaricano anche altri depuratori (Monza, Peschiera Borromeo) e fogne: la classe di un punto non dice da dove viene l’inquinamento.';
  $('pp-linea').innerHTML='Le distanze tra le stazioni non sono in scala: contano l’ordine, da monte a valle, e il punteggio. La linea segue la strada dell’acqua depurata verso il Po; il giudizio di ogni anno riguarda ossigeno, azoto e fosforo. '+
    'Nella Vettabbia, dove scarica Nosedo, il fosforo è circa '+f0(v.fosforo_ug_l)+' µg/l contro '+f0(g.fosforo_ug_l)+' nel Naviglio Grande; i batteri fecali invece sono pochi ('+f0(v.ecoli_mpn_100ml)+' ogni 100 ml; nel Lambro Meridionale a Locate '+f0(F('locate').ecoli_mpn_100ml)+'): Nosedo dichiara di disinfettare l’acqua per i campi. Lungo il Lambro scaricano anche altri depuratori e le fogne di altri comuni.';
  if(!$('tab-linea').firstChild){
    var tb='<thead><tr><th>Stazione</th><th>2013</th><th>2018</th><th>2019</th><th>2020</th><th>Classe 2020</th></tr></thead><tbody>';
    LAM.concat(AFF).forEach(function(p){var f=F(p[0]);tb+='<tr><td>'+esc(f.nome)+'</td><td>'+(f.limeco_2013!=null?f2(f.limeco_2013):'–')+'</td><td>'+f2(f.limeco_2018)+'</td><td>'+f2(f.limeco_2019)+'</td><td>'+f2(f.limeco_2020)+'</td><td>'+clN(f)+'</td></tr>'});
    $('tab-linea').innerHTML=tb+'</tbody>';
  }
}
