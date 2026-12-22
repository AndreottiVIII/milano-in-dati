var PR=null;
function sciame(){
  var W=larg('ch-ricarica'),sx=4,dx=5,x1=1600,r=3.3,passo=2*r+.7,n=PR.grandi.length;
  function X(v){return sx+v/x1*(W-sx-dx)}
  var P=PR.grandi.map(function(g,i){return{g:g,pos:i+1,x:X(g[2]),y:0}}).sort(function(a,b){return (b.g[0]==='Milano')-(a.g[0]==='Milano')||a.g[2]-b.g[2]}),messi=[],alto=0,basso=0;
  P.forEach(function(p){
    for(var k=0;;k++){
      var y=(k%2?1:-1)*Math.ceil(k/2)*(passo/2);
      if(messi.every(function(q){var a=q.x-p.x,b=q.y-y;return a*a+b*b>=passo*passo*.98})){p.y=y;break}
    }
    messi.push(p);alto=Math.min(alto,p.y);basso=Math.max(basso,p.y);
  });
  var su=38,giu=38,y0=su-alto+r+2,H=y0+basso+r+2+giu+22,s=svgOpen(W,H);
  [0,500,1000,1500].forEach(function(v){s+=L(X(v),y0+alto-r-4,X(v),H-20,'#e6e8ec')+T(X(v),H-5,punti(String(v)),{c:'m',a:v?'middle':'start'})});
  /* i nomi: due righe sopra e due sotto lo sciame, con un filo fino al pallino */
  var occ=[];
  var nomi=[['Milano',-1],['Amsterdam',-1],['Bruxelles',-1],['Anversa',1],['Parigi',1],['Utrecht',-1],['Rotterdam',1],['Napoli',1]],testi='',fili='';
  nomi.forEach(function(e){
    var p=P.filter(function(q){return q.g[0]===e[0]})[0];if(!p)return;
    var mi=e[0]==='Milano',w=tw(e[0],12,mi),lati=[e[1],-e[1]],i,j,k;
    for(i=0;i<2;i++)for(j=0;j<2;j++){
      var ry=lati[i]<0?(j?14:30):(y0+basso+r+16+j*16);
      for(k=0;k<3;k++){
        var x=[p.x-w/2,p.x-w+6,p.x-6][k];x=Math.max(0,Math.min(W-w,x));
        if(occ.every(function(o){return o[2]!==ry||x+w+6<=o[0]||x>=o[1]+6})){
          occ.push([x,x+w,ry]);
          fili+=L(p.x,p.y+y0+(lati[i]<0?-r:r),p.x,lati[i]<0?ry+4:ry-11,mi?'#E30613':'#9aa1ad',1);
          testi+=T(x,ry,e[0],{c:(mi?'b ':'')+'hh',st:'font-size:12px'+(mi?';fill:#E30613':'')});
          return;
        }
      }
    }
  });
  s+=fili;
  P.forEach(function(p){
    var g=p.g,mi=g[0]==='Milano';
    s+='<circle cx="'+r1(p.x)+'" cy="'+r1(y0+p.y)+'" r="'+(mi?r+1.2:r)+'" fill="'+(mi?'#E30613':g[1]==='IT'?'#0b3a6f':'#4f93cf')+'"/>';
  });
  P.forEach(function(p){var g=p.g;s+='<circle cx="'+r1(p.x)+'" cy="'+r1(y0+p.y)+'" r="'+(g[0]==='Milano'?7:r+.6)+'" fill="transparent"'+tipa('<b>'+g[0]+'</b> ('+p.pos+'ª su '+n+')<br>'+f0(g[2])+' punti ogni 100.000 abitanti<br>uno ogni '+f0(g[4]/g[3])+' abitanti')+'/>'});
  $('ch-ricarica').innerHTML=s+testi+'</svg>';
}
carica('ricarica_europa.json',function(d){
  PR=d;disegna(sciame);
  var m=d.milano;
  $('nt-ricarica').innerHTML='In provincia di Milano i punti pubblici erano <b>'+f0(m['2023'])+'</b> nel 2023 e sono <b>'+f0(m['2025'])+'</b> nel 2025: +'+fd((m['2025']/m['2023']-1)*100,0)+'%. Per numero è la prima provincia italiana; per abitante è <b>'+d.pos_abitanti+'ª su '+d.grandi.length+'</b> grandi province europee, e tra le italiane fanno meglio Torino e Brescia. Un punto di ricarica carica un’auto alla volta.';
  var righe=[];d.grandi.forEach(function(g,i){if(i<10||g[1]==='IT'||/^(Parigi|Vienna|Berlino|Madrid)$/.test(g[0]))righe.push([(i+1)+'ª '+g[0],f0(g[2]),f0(g[4]/g[3]),f0(g[3])])});
  tabella('tb-ricarica',['Provincia','Ogni 100.000','Uno ogni … abitanti','Punti'],righe,'Nel 2025. Le prime dieci, le italiane con più di un milione di abitanti e alcune grandi capitali; le altre sono nel file in fondo alla pagina.');
},'ch-ricarica');
