/* ---------- capitolo nuovo: l'inflazione di Milano, mese per mese (novembre 2026) ---------- */
var INF;
var INM=['gennaio','febbraio','marzo','aprile','maggio','giugno','luglio','agosto','settembre','ottobre','novembre','dicembre'];
var INMB=['gen','feb','mar','apr','mag','giu','lug','ago','set','ott','nov','dic'];
function sd(x){return (x>0?'+':x<0?'−':'')+fd(Math.abs(x),1)}
function inMese(k){return INM[+k.slice(5)-1]+' '+k.slice(0,4)}
function inPrima(){ /* ultimo mese prima dell'ultimo in cui il tasso era almeno quello di oggi */
  var t=INF.tasso,m=INF.mesi,z=t.length-1;
  for(var i=z-1;i>=0;i--)if(t[i]>=t[z])return i;return -1;
}
function inflTitoli(){
  var t=INF.tasso,m=INF.mesi,z=t.length-1,i=inPrima();
  $('t-infl').textContent='A '+inMese(m[z])+' i prezzi a Milano sono più alti del '+fd(t[z],1)+'% rispetto a un anno prima: l’inflazione più alta da '+inMese(m[i])+' ('+sd(t[i]).replace('+','')+'%)';
  var c=INF.capitoli.slice().sort(function(p,q){return q.tend_nov-p.tend_nov}),ca=c[0],al=INF.capitoli.filter(function(x){return x.cod==='01'})[0],ri=INF.capitoli.filter(function(x){return x.cod==='11'})[0];
  $('t-inf2').textContent=ca.breve+' costano il '+fd(ca.tend_nov,1)+'% in più di un anno fa: è il capitolo che sale di più. Cibo '+sd(al.tend_nov)+'%, ristoranti e alberghi '+sd(ri.tend_nov)+'%';
}
function inflTabella(){
  var t=INF.tasso,m=INF.mesi,anni=[];
  m.forEach(function(k){if(anni.indexOf(k.slice(0,4))<0)anni.push(k.slice(0,4))});
  var h='<div class="sc"><table><caption>Inflazione di Milano, in percento sullo stesso mese dell’anno prima</caption><tr><th></th>'+anni.map(function(a){return '<th>'+a+'</th>'}).join('')+'</tr>';
  for(var j=0;j<12;j++){
    h+='<tr><td>'+INMB[j]+'</td>'+anni.map(function(a){var i=m.indexOf(a+'-'+(j<9?'0':'')+(j+1));return '<td>'+(i<0?'':fd(t[i],1))+'</td>'}).join('')+'</tr>';
  }
  $('tb-infl').innerHTML=h+'</table></div>';
}
function infl(){
  var t=INF.tasso,m=INF.mesi,n=t.length,z=n-1,box=$('ch-infl'),W=width('ch-infl'),mob=W<480;
  var padL=mob?30:36,padR=mob?50:56,top=22,ph=mob?220:270,bot=26,H=top+ph+bot,lo=-2,hi=13;
  function X(i){return padL+i/(z)*(W-padL-padR)}
  function Y(v){return top+(hi-v)/(hi-lo)*ph}
  var s=svgOpen(W,H);
  [0,4,8,12].forEach(function(v){
    s+=L(padL,Y(v),W-padR,Y(v),v===0?C.ink:C.grid,v===0?1.5:1)+T(padL-6,Y(v)+4,v+'%',{a:'end',c:'m'});
  });
  m.forEach(function(k,i){if(k.slice(5)==='01'&&(i>0)){s+=L(X(i),Y(0),X(i),Y(0)+5,C.axis,1)}
    if(k.slice(5)==='01'){var yy=k.slice(0,4);s+=T(X(i),top+ph+20,mob?"’"+yy.slice(2):yy,{a:i===0?'start':'middle',c:'m'})}});
  /* riferimento: il 5,8% di settembre 2023 */
  var ip=inPrima(),yr=Y(t[ip]);
  s+=L(X(ip),yr,W-padR,yr,C.axis,1.2,' stroke-dasharray="4 4"');
  s+=T(X(ip)+8,yr-6,fd(t[ip],1)+'% a '+inMese(m[ip]),{c:'m',st:ICH});
  /* la linea */
  var d=m.map(function(k,i){return(i?'L':'M')+r1(X(i))+' '+r1(Y(t[i]))}).join('');
  s+='<path d="'+d+'" fill="none" stroke="'+C.mi+'" stroke-width="3" stroke-linejoin="round" stroke-linecap="round"/>';
  /* il picco del 2022 e l'ultimo mese */
  var ipk=0;t.forEach(function(v,i){if(v>=t[ipk])ipk=i});
  s+='<circle cx="'+r1(X(ipk))+'" cy="'+r1(Y(t[ipk]))+'" r="4" fill="'+C.mi+'"/>'+T(X(ipk),Y(t[ipk])-9,'<tspan class="b">'+fd(t[ipk],1)+'%</tspan>',{a:'middle',st:ICH});
  s+='<circle cx="'+r1(X(z))+'" cy="'+r1(Y(t[z]))+'" r="6" fill="'+C.mi+'" stroke="#fff" stroke-width="2"/>'+T(X(z)+10,Y(t[z])+5,'<tspan class="b" style="font-size:15px">'+fd(t[z],1)+'%</tspan>',{st:'fill:'+C.mi});
  /* tocco */
  var sw=(W-padL-padR)/z;
  m.forEach(function(k,i){
    s+='<rect x="'+r1(X(i)-sw/2)+'" y="'+top+'" width="'+r1(sw)+'" height="'+ph+'" fill="transparent"'+tip('<b>'+esc(inMese(k))+'</b><br>'+sw_(C.mi)+'prezzi '+sd(t[i])+'% sull’anno prima'+(INF.italia[k]!=null?'<br>Italia: '+sd(INF.italia[k])+'%':''))+'/>';
  });
  box.innerHTML=s+'</svg>';
}
function sw_(c){return '<i style="background:'+c+'"></i>'}
function inflNote(){
  var t=INF.tasso,m=INF.mesi,z=t.length-1,IT=INF.italia,k=m[z],kp=m[z-1];
  var i26=m.indexOf('2026-01'),pk=t.indexOf(Math.max.apply(null,t));
  $('nt-infl').innerHTML='A gennaio 2026 era '+sd(t[i26])+'%, a ottobre '+sd(t[z-1])+'%. Il massimo della serie è '+fd(t[pk],1)+'% (a fine 2022). In Italia a '+INM[+k.slice(5)-1]+' è '+sd(IT[k])+'% (a '+INM[+kp.slice(5)-1]+' '+sd(IT[kp])+'%): Milano sta '+fd(IT[k]-t[z],1)+' punti sotto la media del Paese.';
}
function infl2(){
  var c=INF.capitoli.slice().sort(function(p,q){return q.tend_nov-p.tend_nov}),g=INF.generale,box=$('ch-inf2'),W=width('ch-inf2'),mob=W<480;
  var lw=mob?162:200,rw=mob?50:60,top=26,rh=mob?27:30,ph=c.length*rh,H=top+ph+24,lo=-2,hi=24;
  var x0=lw,x1=W-rw;
  function X(v){return x0+(v-lo)/(hi-lo)*(x1-x0)}
  var s=svgOpen(W,H),lab='',tp='';
  [0,10,20].forEach(function(v){s+=L(X(v),top-4,X(v),top+ph,v===0?C.ink:C.grid,v===0?1.5:1)+T(X(v),top+ph+17,v+'%',{a:'middle',c:'m'})});
  c.forEach(function(r,i){
    var y=top+i*rh,col=r.cod==='04'?'#F58220':r.tend_nov>g.tend?'#1d64a8':'#8fbbe3',v=r.tend_nov,bx=X(Math.min(0,v)),bw=Math.abs(X(v)-X(0));
    s+=T(x0-8,y+rh/2+4,esc(r.breve),{a:'end',st:'font-size:13px'+(r.cod==='04'?';font-weight:800':'')});
    s+='<rect x="'+r1(bx)+'" y="'+r1(y+4)+'" width="'+r1(Math.max(1.5,bw))+'" height="'+(rh-8)+'" fill="'+col+'"/>';
    lab+=T(Math.max(X(v),X(0),v<g.tend?X(g.tend):0)+(v<g.tend?8:6),y+rh/2+4,'<tspan class="b">'+sd(v)+'%</tspan>',{a:'start',st:ICH});
    tp+='<rect x="0" y="'+r1(y)+'" width="'+W+'" height="'+rh+'" fill="transparent"'+tip('<b>'+esc(r.nome)+'</b><br>'+sw_(col)+'novembre 2026: '+sd(r.tend_nov)+'% sull’anno prima<br>ottobre 2026: '+sd(r.tend_ott)+'%<br>sul mese prima: '+sd(r.mens_nov)+'%')+'/>';
  });
  var xg=X(g.tend);
  s+=L(xg,top-4,xg,top+ph,C.mi,2,' stroke-dasharray="5 4"');
  s+=lab+tp;
  s+=T(xg,top-10,'<tspan class="b" style="fill:'+C.mi+'">'+fd(g.tend,1)+'%</tspan>',{a:'middle'});
  box.innerHTML=s+'</svg>';
}
function infl2Note(){
  var g=INF.generale;
  $('nt-inf2').innerHTML='La linea rossa è l’inflazione di Milano: '+sd(g.tend)+'%. Solo tre capitoli stanno sopra: casa, acqua, luce e gas, trasporti e comunicazione. Qui ci sono le variazioni dei prezzi, non quanto pesa ogni capitolo sulla spesa di una famiglia. «Casa» sono bollette e affitti, non i mutui né i prezzi delle case.';
  var h='<div class="sc"><table><caption>Prezzi, in percento sull’anno prima</caption><tr><th>Capitolo</th><th>nov 2026</th><th>ott 2026</th><th>gen 2026</th></tr><tr><td><b>Tutti i prezzi</b></td><td>'+sd(g.tend)+'</td><td>'+sd(g.tend_ott)+'</td><td>'+sd(g.tend_gen)+'</td></tr>';
  INF.capitoli.slice().sort(function(p,q){return q.tend_nov-p.tend_nov}).forEach(function(r){h+='<tr><td>'+esc(r.breve)+'</td><td>'+sd(r.tend_nov)+'</td><td>'+sd(r.tend_ott)+'</td><td>'+sd(r.tend_gen)+'</td></tr>'});
  $('tb-inf2').innerHTML=h+'</table></div>';
}
function inflInit(){inflTitoli();inflNote();inflTabella();infl2Note()}
