var FD=null,MB=['gen','feb','mar','apr','mag','giu','lug','ago','set','ott','nov','dic'],ML=['gennaio','febbraio','marzo','aprile','maggio','giugno','luglio','agosto','settembre','ottobre','novembre','dicembre'];
var RHO='#0072BC',CIT='#F58220';
/* 1. il 2025 giorno per giorno: una riga per mese */
function calendario(){
  var W=larg('ch-fiere'),sx=30,rh=50,u=4.6,cw=(W-sx-1)/31,s=svgOpen(W,12*rh+18),g=[],i,k=0,m;
  for(i=0;i<365;i++)g.push([[],[]]);
  FD.fiere2025.forEach(function(f){for(var x=f[0];x<=Math.min(f[1],364);x++)g[x][f[2]].push(f[3])});
  var pos={};
  for(m=0;m<12;m++){
    var yb=m*rh+rh-4,nd=new Date(Date.UTC(2025,m+1,0)).getUTCDate();
    s+=T(0,yb-1,MB[m],{c:'m'})+L(sx,yb+.5,W,yb+.5,'#d5d9e0',1);
    for(i=1;i<=nd;i++,k++){
      var x=sx+(i-1)*cw,a=g[k][0].length,b=g[k][1].length;
      pos[k]=[x,m*rh+11];
      if(a)s+='<rect x="'+r1(x+.7)+'" y="'+r1(yb-a*u)+'" width="'+r1(cw-1.4)+'" height="'+r1(a*u)+'" fill="'+RHO+'"/>';
      if(b)s+='<rect x="'+r1(x+.7)+'" y="'+r1(yb-(a+b)*u-(a?1.5:0))+'" width="'+r1(cw-1.4)+'" height="'+r1(b*u)+'" fill="'+CIT+'"/>';
      if(a+b){
        var tp='<b>'+i+' '+ML[m]+' 2025</b>: '+(a+b)+(a+b>1?' fiere aperte':' fiera aperta')+(a?'<br>A Rho: '+g[k][0].join(', '):'')+(b?'<br>In città: '+g[k][1].join(', '):'');
        s+='<rect x="'+r1(x)+'" y="'+r1(m*rh+14)+'" width="'+r1(cw)+'" height="'+(rh-18)+'" fill="transparent"'+tipa(tp)+'/>';
      }
    }
  }
  /* i nomi grandi: giorno dell'anno (da 0) e testo */
  [[22,'Milano Home'],[38,'Mido e BIT'],[97,'Salone del Mobile'],[124,'Tuttofood'],[146,'Ipack-Ima'],[249,'Micam'],[289,'Host'],[307,'EICMA'],[339,'Artigiano in fiera']].forEach(function(e){
    var p=pos[e[0]],w=tw(e[1],12,true),x=Math.min(p[0],W-w-1),alto=0,d;
    /* il nome sta subito sopra le colonne che copre */
    for(d=0;d<365;d++)if(pos[d][1]===p[1]&&pos[d][0]+cw>x&&pos[d][0]<x+w){var a=g[d][0].length,b=g[d][1].length;alto=Math.max(alto,(a+b)*u+(a&&b?1.5:0))}
    var yb=p[1]-11+rh-4;
    s+=T(x,yb-alto-5,e[1],{c:'b hh',st:'font-size:12px'});
  });
  [1,15,31].forEach(function(d){s+=T(sx+(d-.5)*cw,12*rh+13,d,{c:'m',a:'middle'})});
  $('ch-fiere').innerHTML=s+'</svg>';
}
/* 2. un punto per mese: giornate di fiera e notti */
function mesiFiere(){
  var W=larg('ch-fm'),H=330,sx=30,dx=8,su=26,giu=40,x0=0,x1=40,y0=850000,y1=1350000;
  function X(v){return sx+(v-x0)/(x1-x0)*(W-sx-dx)}
  function Y(v){return su+(y1-v)/(y1-y0)*(H-su-giu)}
  var s=svgOpen(W,H);
  [0.9e6,1e6,1.1e6,1.2e6,1.3e6].forEach(function(v){s+=L(sx,Y(v),W-dx,Y(v),'#e6e8ec')+T(0,Y(v)+4,fd(v/1e6,1),{c:'m'})});
  [0,10,20,30,40].forEach(function(v){s+=L(X(v),su,X(v),H-giu,'#e6e8ec')+T(X(v),H-giu+16,v,{c:'m',a:v===40?'end':'middle'})});
  s+=T(0,11,'milioni di notti al mese (l’asse parte da 0,85)',{c:'m'});
  s+=T(W-dx,H-5,'giornate di fiera al mese →',{c:'m',a:'end'});
  var forte={4:1,7:1,8:1},ord=[7,4,8,2,10,1,12,5,9,11,3,6];
  var P=ord.map(function(m){var d=FD.mesi[m-1];return{x:X(d[1]),y:Y(d[2]),r:forte[m]?7:5.5,t:forte[m]?ML[m-1]:MB[m-1],b:!!forte[m],m:m,d:d}});
  var E=etichette(P,sx+2,W,su-10,H-giu-1);
  P.forEach(function(p){s+='<circle cx="'+r1(p.x)+'" cy="'+r1(p.y)+'" r="'+p.r+'" fill="'+(forte[p.m]?'#0b3a6f':'#4f93cf')+'" stroke="#fff" stroke-width="2"/>'});
  P.forEach(function(p,i){var e=E[i];if(e)s+=T(e.x,e.y,p.t,{c:(p.b?'b ':'')+'hh',st:'font-size:12px'})});
  P.forEach(function(p){s+='<circle cx="'+r1(p.x)+'" cy="'+r1(p.y)+'" r="13" fill="transparent"'+tipa('<b>'+ML[p.m-1]+'</b><br>'+fd(p.d[1],1)+' giornate di fiera in media<br>'+fd(p.d[2]/1e6,2)+' milioni di notti')+'/>'});
  $('ch-fm').innerHTML=s+'</svg>';
}
carica('fiere.json',function(d){
  FD=d;
  disegna(calendario);disegna(mesiFiere);
  var an={};d.serie.forEach(function(r){an[r[0]]=r});
  $('nt-fiere').innerHTML='Nel calendario della Regione le fiere a Rho sono passate da <b>'+an[2019][1]+'</b> nel 2019 a <b>'+an[2025][1]+'</b> nel 2025, quelle in città da <b>'+an[2019][2]+'</b> a <b>'+an[2025][2]+'</b>.';
  tabella('tb-fiere',['Anno','A Rho','In città','Giorni con una fiera'],d.serie.map(function(r){return [r[0]+(r[0]===2027?' (annunciate)':''),r[1],r[2],r[3]]}),'Una fiera conta nell’anno in cui comincia.');
  tabella('tb-fm',['Mese','Giornate di fiera','Milioni di notti'],d.mesi.map(function(r){return [ML[r[0]-1],fd(r[1],1),fd(r[2]/1e6,2)]}),'Medie del 2016-2019 e del 2022-2025.');
},'ch-fiere');
