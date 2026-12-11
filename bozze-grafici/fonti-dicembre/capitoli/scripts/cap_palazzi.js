/* ---------- 1. palazzi e case costruiti ogni anno: un grafico in due piani, con lo stesso asse degli anni ---------- */
function piani(){
  var c=D.citta,SP=[[1919,1945],[1946,1960],[1961,1970],[1971,1980],[1981,1990],[1991,2000],[2001,2005],[2006,2011]];
  var R=SP.map(function(sp,k){var yrs=sp[1]-sp[0]+1,i=k+1;
    return{a:sp[0],b:sp[1],yrs:yrs,i:i,n:c.per_epoca[i],e:c.per_epoca[i]/yrs,h:c.abitazioni_per_epoca[i],c:c.abitazioni_per_epoca[i]/yrs,cpe:c.abitazioni_per_epoca[i]/c.per_epoca[i],boom:i===2||i===3}});
  var W=width('ch-piani'),l=5,r=5,pw=W-l-r,x0=1919,x1=2012,ph=138,b1=176,b2=b1+196,H=b2+44;
  var me=Math.max.apply(null,R.map(function(q){return q.e})),mc=Math.max.apply(null,R.map(function(q){return q.c}));
  var X=function(y){return l+(y-x0)/(x1-x0)*pw};
  var s=svgOpen(W,H);
  s+=T(0,14,'Palazzi costruiti ogni anno',{c:'b'})+T(0,b1+36,'Case costruite ogni anno, in migliaia',{c:'b'});
  var lab1=[],lab2=[];
  R.forEach(function(q){
    var xa=X(q.a),xb=X(q.b+1),col=q.boom?'#0b3a6f':'#8fbbe3',y1=b1-q.e/me*ph,y2=b2-q.c/mc*ph;
    var t='<b>'+ENAME[q.i]+'</b><br>'+f0(q.n)+' palazzi in '+q.yrs+' anni: '+f0(q.e)+' all’anno<br>'+f0(q.h)+' case occupate: '+f0(q.c)+' all’anno<br>'+f1(q.cpe)+' case per palazzo';
    s+='<g'+tip(t)+'><rect x="'+r1(xa+.8)+'" y="'+r1(y1)+'" width="'+r1(xb-xa-1.6)+'" height="'+r1(b1-y1)+'" fill="'+col+'"/><rect x="'+r1(xa+.8)+'" y="'+r1(y2)+'" width="'+r1(xb-xa-1.6)+'" height="'+r1(b2-y2)+'" fill="'+col+'"/>'
      +'<rect x="'+r1(xa)+'" y="0" width="'+r1(xb-xa)+'" height="'+(b2+2)+'" fill="#fff" fill-opacity="0"/></g>';
    var cx=(xa+xb)/2;
    lab1.push({x:cx,w:tw(f0(q.e),13,true),top:y1,v:f0(q.e),lv:0});
    lab2.push({x:cx,w:tw(f1(q.c/1000),13,true),top:y2,v:f1(q.c/1000),lv:0});
  });
  [lab1,lab2].forEach(function(lab){
    lab.forEach(function(a,i){var again=true,g=0;while(again&&g<4){again=false;for(var j=0;j<i;j++){var o=lab[j];if(o.lv===a.lv&&Math.abs(o.x-a.x)<(o.w+a.w)/2+4){a.lv++;again=true}}g++}});
    lab.forEach(function(a){var y=a.top-5-a.lv*19;if(a.lv>0)s+=L(a.x,a.top-1,a.x,y+3,C.ink2,1);s+=T(a.x,y,a.v,{a:'middle',c:'halo'})});
  });
  s+=L(l,b1,W-r,b1,C.ink,1.5)+L(l,b2,W-r,b2,C.ink,1.5);
  var tk=[[1919,0],[1946,1],[1961,0],[1971,1],[1981,0],[1991,1],[2001,0],[2006,1]];
  tk.forEach(function(k){var yy=b2,ln=k[1]?24:8;s+=L(X(k[0]),yy,X(k[0]),yy+ln-3,C.axis,1);if(k[0]!==2006)s+=T(X(k[0]),yy+ln+11,k[0],{a:k[0]===1919?'start':'middle',c:'m'})});
  s+=L(W-r,b2,W-r,b2+21,C.axis,1)+T(W-r,b2+35,'2011',{a:'end',c:'m'});
  $('ch-piani').innerHTML=s+'</svg>';
  var s60=R[2],s50=R[1],s30=R[0],s90=R[5];
  function volte(x){return x>=4.5&&x<5?'quasi cinque volte':(x>=10&&x<20?'più di dieci volte':f1(x)+' volte')}
  $('t-piani').textContent='Negli anni Sessanta a Milano nascevano '+f0(Math.round(s60.c/1000))+' mila case l’anno: '+volte(s60.c/s30.c)+' più che tra le due guerre, '+volte(s60.c/s90.c)+' più che negli anni Novanta';
  $('nn-piani').innerHTML='Nel 1946–1970 è nato il '+f1(c.edifici_4670_pct)+'% dei palazzi di oggi. Negli anni Sessanta i palazzi sono poco più di quelli degli anni Cinquanta ('+f0(s60.e)+' contro '+f0(s50.e)+' all’anno), ma molto più alti: <b>'+f0(s60.cpe)+' case per palazzo, contro '+f0(s30.cpe)+' tra le due guerre</b>. Prima del 1919, senza una durata: '+f0(c.per_epoca[0])+' palazzi e '+f0(c.abitazioni_per_epoca[0])+' case.';
  $('pp-piani').innerHTML='Su 100 palazzi di oggi, quanti sono di ogni epoca: '+ENAME.map(function(n,i){return n+' '+f1(c.per_epoca_pct[i])}).join('; ')+'. Contando le case, il 1946–1970 vale il '+f1(c.abitazioni_4670_pct)+'%, contro il '+f1(c.edifici_4670_pct)+'% dei palazzi. Dopo il 1980 sono arrivati soltanto '+f1(c.edifici_dopo80_pct)+' palazzi su 100.<br>Case per palazzo, epoca per epoca: '+ENAME.map(function(n,i){return n+' '+f1(c.abitazioni_per_epoca[i]/c.per_epoca[i])}).join('; ')+'.';
}

