/* ---------- 3. i centenari: la punta della piramide e la serie anno per anno (k03) ---------- */
var CN_FOC=false;
function candele(){
  var EC=E.citta,n=EC.cF.length-1,PK=C.pink,BL=C.m4,box=$('ch-can'),W=width('ch-can'),h='';
  var f25=CT.F[n].slice(90),m25=CT.M[n].slice(90),f99=CT.F[0].slice(90),m99=CT.M[0].slice(90);
  /* piramide: da 90 a 100 anni e più, 2025 (barre) e 1999 (contorno nero) */
  var mid=44,rh=22,top=18,H1=top+11*rh+6,side=(W-mid)/2-4,mx=Math.max.apply(null,f25.concat(f99,m25,m99)),cx=W/2;
  function sc(v){return v/mx*(side-34)}
  var s=svgOpen(W,H1),pf=[],pm=[];
  s+=T(cx-mid/2-4,top-5,'donne',{a:'end',c:'m'})+T(cx+mid/2+4,top-5,'uomini',{c:'m'});
  for(var k=10;k>=0;k--){
    var y=top+(10-k)*rh,lab=k===10?'100+':String(90+k),big=k===10;
    s+=T(cx,y+rh/2+4.5,lab,{a:'middle',c:big?'b':'m'});
    [[f25,f99,-1,PK,'Donne',pf],[m25,m99,1,BL,'Uomini',pm]].forEach(function(g){
      var v=g[0][k],v9=g[1][k],dir=g[2],ww=sc(v),x0=dir<0?cx-mid/2-ww:cx+mid/2;
      s+='<g tabindex="0" role="img" aria-label="'+g[4]+' di '+(big?'100 anni e più':lab+' anni')+': '+f0(v)+' nel 2025, '+f0(v9)+' nel 1999"'+tip('<b>'+g[4]+' di '+(big?'100 anni e più':lab+' anni')+'</b><br>'+f0(v)+' nel 2025<br>'+f0(v9)+' nel 1999')+'>'
        +'<rect x="'+r1(x0)+'" y="'+(y+2)+'" width="'+r1(Math.max(ww,1))+'" height="'+(rh-4)+'" rx="2" fill="'+g[3]+'"/>'
        +'<rect x="'+r1(dir<0?cx-mid/2-side:cx+mid/2)+'" y="'+y+'" width="'+r1(side)+'" height="'+rh+'" fill="transparent"/></g>';
      if(big||k===0)s+=T(dir<0?x0-5:x0+ww+5,y+rh/2+4.5,f0(v),{a:dir<0?'end':'start',c:big?'b':'m',st:big?'font-size:14px':''});
      var xx=dir<0?cx-mid/2-sc(v9):cx+mid/2+sc(v9);g[5].push([xx,y+1],[xx,y+rh-1]);
    });
  }
  [[pf,-1],[pm,1]].forEach(function(g){var x0=cx+g[1]*mid/2,pts=[[x0,top+1]].concat(g[0],[[x0,top+11*rh-1]]);
    s+='<polyline points="'+pts.map(function(q){return r1(q[0])+','+r1(q[1])}).join(' ')+'" fill="none" stroke="#0b0d12" stroke-width="1.5" stroke-linejoin="round" pointer-events="none"/>'});
  h+=s+'</svg>';
  var c25=EC.cF[n]+EC.cM[n],c0=EC.cF[0]+EC.cM[0],qf=EC.cF[n]/c25*100,rat=EC.cF[n]/EC.cM[n];
  h+='<p class="note" style="margin:.5em 0 0">Ogni età sopra i 90 si è allargata, ma la punta molto di più: a 100 anni e più erano '+f0(c0)+' nel 1999, sono '+f0(c25)+' nel 2025. Le donne sono '+f0(EC.cF[n])+', gli uomini '+f0(EC.cM[n])+': a quest’età per ogni uomo ci sono circa '+f0(rat)+' donne.</p>';
  /* serie: centenari anno per anno, con il biennio dei registri */
  h+='<p class="b" style="margin:1.3em 0 0;font-size:1rem;font-weight:750">Anno per anno</p><p class="sub" style="margin:0 0 .3em;font-size:.9rem;color:var(--mut)">Residenti con 100 anni e più al 31 dicembre.</p>';
  var l=34,r=W<420?84:96,t=14,b=24,H2=230,X=function(a){return l+(a-1999)/26*(W-l-r)},Y=function(v){return t+(1-v/800)*(H2-t-b)};
  s=svgOpen(W,H2);
  s+='<rect x="'+r1(X(2001))+'" y="'+t+'" width="'+r1(X(2003)-X(2001))+'" height="'+(H2-t-b)+'" fill="#fff1b8"/>'+T(X(2002),t+12,'registri',{a:'middle',c:'m',st:'fill:#2f3440'});
  [0,200,400,600,800].forEach(function(v){s+=L(l,Y(v),W-r,Y(v),C.grid)+T(l-6,Y(v)+4,f0(v),{a:'end',c:'m'})});
  [1999,2005,2010,2015,2020,2025].forEach(function(a){s+=T(X(a),H2-6,a,{a:'middle',c:'m'})});
  [['cF',PK,'donne'],['cM',BL,'uomini']].forEach(function(g){
    var pts=EC[g[0]].map(function(v,i){return r1(X(1999+i))+','+r1(Y(v))}).join(' ');
    s+='<polyline points="'+pts+'" fill="none" stroke="'+g[1]+'" stroke-width="2.4" stroke-linejoin="round"/>';
    var v=EC[g[0]][n];s+='<circle cx="'+r1(X(2025))+'" cy="'+r1(Y(v))+'" r="4" fill="'+g[1]+'" stroke="#fff" stroke-width="2"/>'+T(X(2025)+8,Y(v)+4.5,f0(v)+' '+g[2],{c:'b'});
  });
  for(var i=0;i<=n;i++){var a=1999+i;
    s+='<g tabindex="0" role="img" aria-label="'+a+': '+f0(EC.cF[i])+' donne, '+f0(EC.cM[i])+' uomini"'+tip('<b>'+a+'</b><br>'+f0(EC.cF[i])+' donne<br>'+f0(EC.cM[i])+' uomini<br>'+f0(EC.cF[i]+EC.cM[i])+' in tutto<br>'+f0(EC.r[i])+' residenti')+'><rect x="'+r1(X(a)-(W-l-r)/52)+'" y="'+t+'" width="'+r1((W-l-r)/26)+'" height="'+(H2-t-b)+'" fill="transparent"/></g>'}
  box.innerHTML=h+s+'</svg>';
  if(!CN_FOC){CN_FOC=true;
    box.addEventListener('focusin',function(e){var el=e.target.closest&&e.target.closest('[data-t]');if(!el)return;var q=el.getBoundingClientRect();showTip({pageX:q.left+window.scrollX+q.width/2,pageY:q.top+window.scrollY},el)});
    box.addEventListener('focusout',function(){TIP.style.display='none'})}
  $('lg-can').innerHTML='<span><i style="background:'+PK+'"></i>donne 2025</span><span><i style="background:'+BL+'"></i>uomini 2025</span><span><i style="background:#fff;border:1.5px solid #0b0d12"></i>profilo 1999</span>';
  var c01=EC.cF[2]+EC.cM[2],c03=EC.cF[4]+EC.cM[4],dr=EC.r[2]-EC.r[4];
  $('cap-can').innerHTML='Il picco del 2001 ('+f0(c01)+') e il calo del 2003 ('+f0(c03)+') non sono fatti demografici: sono i registri. Dopo il censimento del 2001 il Comune ha rivisto l’anagrafe, e nello stesso biennio i residenti scendono di '+f0(dr)+'. È la spiegazione più probabile, non verificata (vedi i limiti dei dati).';
  $('t-can').textContent=(c25>3*c0&&c25<4*c0&&qf>=85&&qf<90?'I centenari di Milano sono più che triplicati in 26 anni: '+f0(c25)+', e '+f0(qf)+' su 100 sono donne':'I centenari sono '+f0(c25)+', erano '+f0(c0)+' nel 1999: '+f0(qf)+' su 100 sono donne');
  var tb='<div class="sc"><table><caption>Da 90 anni a 100 e più, residenti nel 2025 e nel 1999</caption><tr><th>Età</th><th>Donne 2025</th><th>Uomini 2025</th><th>Donne 1999</th><th>Uomini 1999</th></tr>';
  for(k=0;k<11;k++)tb+='<tr><td>'+(k===10?'100+':90+k)+'</td><td>'+f0(f25[k])+'</td><td>'+f0(m25[k])+'</td><td>'+f0(f99[k])+'</td><td>'+f0(m99[k])+'</td></tr>';
  tb+='</table></div><div class="sc"><table><caption>Residenti di 100 anni e più, anno per anno</caption><tr><th>Anno</th><th>Donne</th><th>Uomini</th><th>Totale</th><th>Residenti</th></tr>';
  for(i=0;i<=n;i++)tb+='<tr><td>'+(1999+i)+'</td><td>'+f0(EC.cF[i])+'</td><td>'+f0(EC.cM[i])+'</td><td>'+f0(EC.cF[i]+EC.cM[i])+'</td><td>'+f0(EC.r[i])+'</td></tr>';
  $('tb-can').innerHTML=tb+'</table></div>';
}

