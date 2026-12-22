var PF=null,EST='#0072BC',ITA='#00A651';
function mln(v){return fd(v/1e6,1)}
function colonne(){
  var W=larg('ch-piatt'),H=270,sx=4,dx=4,su=24,giu=24,mx=10.2e6,n=PF.serie.length,passo=(W-sx-dx)/n,bw=Math.min(46,passo*.68),s=svgOpen(W,H);
  function Y(v){return su+(1-v/mx)*(H-su-giu)}
  [5e6,1e7].forEach(function(v){s+=L(0,Y(v),W,Y(v),'#e6e8ec')+T(0,Y(v)-4,(v/1e6)+' mln',{c:'m hh'})});
  PF.serie.forEach(function(r,i){
    var x=sx+i*passo+(passo-bw)/2,it=r[1],es=r[2],ye=Y(es),yt=Y(es+it),rr=4;
    s+='<rect x="'+r1(x)+'" y="'+r1(ye)+'" width="'+r1(bw)+'" height="'+r1(Y(0)-ye)+'" fill="'+EST+'"/>';
    s+='<path d="M'+r1(x)+' '+r1(ye-2)+'V'+r1(yt+rr)+'Q'+r1(x)+' '+r1(yt)+' '+r1(x+rr)+' '+r1(yt)+'H'+r1(x+bw-rr)+'Q'+r1(x+bw)+' '+r1(yt)+' '+r1(x+bw)+' '+r1(yt+rr)+'V'+r1(ye-2)+'Z" fill="'+ITA+'"/>';
    s+=T(x+bw/2,yt-6,mln(r[3]),{a:'middle',c:r[0]===2025||r[0]===2019?'b hh':'hh'});
    s+=T(x+bw/2,H-7,W<520?'’'+String(r[0]).slice(2):r[0],{a:'middle',c:'m'});
    s+='<rect x="'+r1(sx+i*passo)+'" y="'+su+'" width="'+r1(passo)+'" height="'+(H-su-giu)+'" fill="transparent"'+tipa('<b>'+r[0]+'</b><br>'+mln(r[3])+' milioni di notti<br>dall’estero: '+mln(es)+'<br>italiani: '+mln(it))+'/>';
  });
  s+=L(0,Y(0)+.5,W,Y(0)+.5,'#0b0d12');
  $('ch-piatt').innerHTML=s+'</svg>';
}
function punticitta(){
  var W=larg('ch-citta'),H=380,sx=20,dx=10,su=24,giu=40,x0=-30,x1=140,y1=9;
  function X(v){return sx+(v-x0)/(x1-x0)*(W-sx-dx)}
  function Y(v){return su+(1-v/y1)*(H-su-giu)}
  var s=svgOpen(W,H);
  [0,2,4,6,8].forEach(function(v){s+=L(sx,Y(v),W-dx,Y(v),'#e6e8ec')+T(0,Y(v)+4,v,{c:'m'})});
  [0,50,100].forEach(function(v){s+=L(X(v),su,X(v),H-giu,v?'#e6e8ec':'#9aa1ad')+T(X(v),H-giu+16,(v?'+':'')+v+'%',{c:'m',a:'middle'})});
  s+=T(0,11,'notti per abitante nel 2025',{c:'m'})+T(W-dx,H-5,'notti in più o in meno dal 2019 →',{c:'m',a:'end'});
  var prima=['Milano','Roma','Parigi','Barcellona','Firenze','Venezia','Berlino','Atene','Madrid','Napoli','Budapest','Praga','Bruxelles','Dublino','Vienna','Copenaghen'];
  var P=prima.map(function(n){var c=PF.citta.filter(function(r){return r[0]===n})[0],cr=(c[2]/c[1]-1)*100,pa=c[2]/c[3];
    return{x:X(cr),y:Y(pa),r:n==='Milano'?7:5,t:n,b:n==='Milano',c:c,cr:cr,pa:pa}});
  var E=etichette(P,sx+1,W,su-8,H-giu-1);
  P.forEach(function(p,i){var e=E[i];if(e&&e.lontana){var ex=Math.max(e.x,Math.min(p.x,e.x+e.w)),ey=e.y<p.y?e.y+4:e.y-11;s+=L(p.x,p.y,ex,ey,'#9aa1ad',1)}});
  P.slice().reverse().forEach(function(p){s+='<circle cx="'+r1(p.x)+'" cy="'+r1(p.y)+'" r="'+p.r+'" fill="'+(p.t==='Milano'?'#E30613':'#7d8592')+'" stroke="#fff" stroke-width="2"/>'});
  P.forEach(function(p,i){var e=E[i];if(e)s+=T(e.x,e.y,p.t,{c:(p.b?'b ':'')+'hh',st:'font-size:12px'+(p.b?';fill:#E30613':'')})});
  P.forEach(function(p){s+='<circle cx="'+r1(p.x)+'" cy="'+r1(p.y)+'" r="12" fill="transparent"'+tipa('<b>'+p.t+'</b><br>'+(p.cr>=0?'+':'')+fd(p.cr,0)+'% dal 2019<br>'+fd(p.pa,1)+' notti per abitante nel 2025<br>'+mln(p.c[2])+' milioni di notti')+'/>'});
  $('ch-citta').innerHTML=s+'</svg>';
}
carica('piattaforme.json',function(d){
  PF=d;disegna(colonne);disegna(punticitta);
  var u=d.serie[d.serie.length-1],pm=d.prime2025[0];
  $('nt-piatt').innerHTML='Nel 2025 sono <b>'+mln(u[3])+' milioni</b>: '+fd(u[2]/u[3]*100,0)+' su 100 di ospiti dall’estero. Davanti a tutte in Europa c’è la provincia di '+pm[0]+' ('+mln(pm[1])+' milioni); in Italia Milano è '+d.pos_italia['2025']+'ª, dietro Roma.';
  $('nt-citta').innerHTML='Sono 16 grandi città scelte per il confronto. Guardando tutte le '+d.crescono_di_piu[1]+' province europee con più di un milione di abitanti, '+d.crescono_di_piu[0]+' crescono più di Milano, per esempio Bari (+'+d.altre.Bari+'%) e Bergamo (+'+d.altre.Bergamo+'%).';
  tabella('tb-piatt',['Anno','Estero','Italiani','Totale','Posto in Europa'],d.serie.map(function(r){return [r[0],mln(r[2]),mln(r[1]),mln(r[3]),d.pos[r[0]]+'ª']}),'Milioni di notti. Il posto è tra le province con il dato (circa 1.200).');
  tabella('tb-citta',['Città','2019','2025','Crescita','Per abitante'],d.citta.map(function(c){var g=(c[2]/c[1]-1)*100;return [c[0],mln(c[1]),mln(c[2]),(g>=0?'+':'')+fd(g,0)+'%',fd(c[2]/c[3],1)]}),'Milioni di notti; per abitante, nel 2025.');
},'ch-piatt');
