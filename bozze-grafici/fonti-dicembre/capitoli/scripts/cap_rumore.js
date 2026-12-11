/* ---------- 1. la scala dei decibel (sostituisce l'istogramma giorno/notte) ---------- */
var MOM='notte';
var NOMISC={40:'Biblioteca',60:'Due che parlano',80:'Campanello'};
function colFascia(a,cut){return a+5<=cut?'#cfe2f3':(a>=65?'#0b3a6f':a>=55?'#1d64a8':'#4f93cf')}
function fasce(){
  var box=$('ch-fasce'),W=width('ch-fasce'),POP=D.meta.popolazione,N=D.numeri;
  var S={notte:D.lnight.strade,giorno:D.lden.strade},A=S[MOM],notte=MOM==='notte';
  var lo=35,hi=notte?75:80,rh=46,H=(hi-lo)/5*rh+30,ax=Math.min(140,Math.round(W*.4)),x0=ax+8,xw=W-x0-4,bmax=xw-66;
  var mx=Math.max.apply(null,S.notte.concat(S.giorno));
  var oms=notte?45:53,ue=notte?50:55,cut=notte?45:55;
  function Y(db){return (hi-db)/5*rh+14}
  var s=svgOpen(W,H);
  A.forEach(function(v,i){
    var a=lo+5*i,top=Y(a+5),bw=v/mx*bmax,sopra=a>=cut;
    var nome=i===0?'sotto 40':(notte&&i===A.length-1)?'70 e oltre':(!notte&&i===A.length-1)?'75 e oltre':a+'-'+(a+4);
    s+=RC(x0,top+3,Math.max(bw,1.5),rh-6,colFascia(a,cut));
    s+=T(x0+bw+6,top+rh/2+5+(a<oms&&oms<a+5?11:0),f0(v/1000)+' mila',{c:'b halo'});
    s+=RC(ax,top,W-ax,rh,'transparent',tip('<b>'+(notte?'Di notte':'Su tutta la giornata')+', '+nome+' dB</b><br>'+f0(v)+' persone ('+f1(v/POP*100)+'%) per il solo rumore delle strade'+(sopra?'<br>Sopra '+(notte?'la soglia OMS (45 dB)':'la soglia europea (55 dB)'):'')));
  });
  /* asse dei decibel */
  s+=L(ax,Y(hi),ax,Y(lo),C.ink,2);
  for(var d=lo+5;d<hi;d+=5)s+=L(ax-5,Y(d),ax,Y(d),C.ink,1)+T(ax-8,Y(d)+4,d,{a:'end',c:'b'});
  s+=T(ax-8,Y(hi)-2,'dB',{a:'end',c:'m'})+T(ax-8,Y(lo)+2,'sotto',{a:'end',c:'m'});
  /* suoni di ogni giorno */
  D.scala.filter(function(e){return e[0]>lo&&e[0]<hi}).forEach(function(e){
    s+='<circle cx="'+ax+'" cy="'+r1(Y(e[0]))+'" r="3.5" fill="#fff" stroke="'+C.ink+'" stroke-width="1.5"/>';
    s+=T(4,Y(e[0])+4,NOMISC[e[0]]||e[1],{c:'m'});
  });
  /* soglie: OMS tratteggiata, europea piena */
  s+=L(ax,Y(oms),W,Y(oms),C.ink,2,' stroke-dasharray="6 4"')+T(W,Y(oms)-5,'OMS '+oms+' dB',{a:'end',c:'b halo'});
  s+=L(ax,Y(ue),W,Y(ue),C.ink,1.4)+T(W,Y(ue)-5,'UE '+ue+' dB',{a:'end',c:'b halo'});
  box.innerHTML=s+'</svg>';
  [].forEach.call(document.querySelectorAll('.sc [data-mo]'),function(b){b.setAttribute('aria-pressed',b.getAttribute('data-mo')===MOM?'true':'false')});
  $('lg-fasce').innerHTML='<span>'+sw('#cfe2f3')+'sotto la soglia che si conta</span><span><i style="background:linear-gradient(90deg,#4f93cf,#0b3a6f)"></i>sopra la soglia: più scuro, più rumore</span>';
  var sop=0;A.forEach(function(v,i){if(lo+5*i>=cut)sop+=v});
  $('t-fasce').innerHTML=notte
    ?'Di notte una persona su due tra Milano e Monza vive con il traffico sopra i 45 dB, la soglia OMS per dormire: '+f0(sop)+' persone ('+perc(sop/POP*100)+')'
    :'Di giorno il traffico supera i 55 dB, la soglia europea, per '+f0(sop)+' persone ('+perc(sop/POP*100)+'): più di quattro su dieci';
  var tutte=' Con tutte le sorgenti insieme e la soglia europea le persone sono '+mln(N.giorno55)+' di giorno ('+perc(N.giorno55_pct)+', sopra 55 dB) e '+f0(N.notte50/1000)+' mila di notte ('+perc(N.notte50_pct)+', sopra 50 dB). Sopra i 65 dB di giorno vivono '+f0(N.giorno65/1000)+' mila persone ('+perc(N.giorno65_pct)+'); sopra i 60 dB di notte '+f0(N.notte60/1000)+' mila ('+perc(N.notte60_pct)+').';
  $('nt-fasce').innerHTML=(notte
    ?'Sopra la linea tratteggiata il rumore delle strade supera il livello che l’OMS consiglia per dormire; la linea piena è la soglia europea, 50 dB. La fascia più affollata sopra la linea, 45-49 dB, è poco più di una biblioteca: ma dura tutta la notte.'
    :'Sulla giornata la soglia OMS (linea tratteggiata, 53 dB) cade dentro la fascia 50-54; la linea piena è la soglia europea, 55 dB, e il conto nel titolo parte da lì: è quindi per difetto. Tra 50 e 54 dB, per le sole strade, vivono altre '+f0(N.strade_giorno_50_54/1000)+' mila persone.')+' La scala dei decibel non è «dritta»: ogni 10 dB in più l’orecchio sente un rumore circa doppio. E i 55 dB della soglia europea sono un livello medio di tutta la giornata, non quello di un momento.'+tutte;
}
document.addEventListener('click',function(e){var b=e.target.closest&&e.target.closest('[data-mo]');if(b&&D){MOM=b.getAttribute('data-mo');fasce()}});

