var CUP_FOCUS=false;
function cup(){
  var U=D.opencup,at=U.per_stato.filter(function(x){return x.STATO_PROGETTO==='ATTIVO'})[0],a=U.attivi_dal_2020,b=U.attivi_dal_2020_in_oc_o_pnrr;
  var P=[{n:'Tutti i progetti abitativi nel registro',s:'ALER, MM, Comune, Regione e altri',cup:U.cup_enti_pubblici,c:U.costo_enti_pubblici},
         {n:'Ancora attivi',s:'tolti i chiusi',cup:at.n,c:at.costo},
         {n:'Attivi e decisi dal 2020',s:'',cup:a.cup,c:a.costo},
         {n:'Con i pagamenti in un dato aperto',s:'OpenCoesione o PNRR',cup:b.cup,c:b.costo}];
  function euro(c){return c>=1e9?nf(c/1e9,2)+' miliardi':nf(c/1e6,0)+' milioni'}
  var W=width('ch-cup'),rh=70,top=4,H=top+P.length*rh+22,mx=P[0].c;
  function X(v){return v/mx*(W-2)}
  var s=svgOpen(W,H);
  [0,1e9,2e9,3e9,4e9].forEach(function(v){s+=L(X(v),top,X(v),H-20,C.grid,1)+T(X(v)+(v?0:1),H-5,v?(v/1e9)+' mld':'0',{a:v?'middle':'start',c:'m'})});
  P.forEach(function(p,i){var y=top+i*rh,yb=y+38,bh=22,last=i===P.length-1,v=euro(p.c),inside=X(p.c)>110;
    var rr=[v+' di costo dichiarato',f0(p.cup)+' progetti'];if(i>0)rr.push(f0(100*p.c/P[i-1].c)+'% del passo prima');
    s+='<g tabindex="0" role="img" aria-label="'+esc(p.n+': '+rr.join(', '))+'"'+tip('<b>'+esc(p.n)+'</b><br>'+rr.join('<br>'))+'>';
    s+=T(0,y+14,esc(p.n),{c:'b'})+T(0,y+30,f0(p.cup)+' progetti'+(p.s?' · '+esc(p.s):''),{c:'m'});
    if(i>0)s+='<rect x="'+r1(X(p.c)+2)+'" y="'+yb+'" width="'+r1(Math.max(0,X(P[i-1].c)-X(p.c)-2))+'" height="'+bh+'" fill="#cfe2f3" rx="3"/>';
    s+='<rect x="0" y="'+yb+'" width="'+r1(Math.max(3,X(p.c)))+'" height="'+bh+'" fill="'+(last?C.ora:'#1d64a8')+'" rx="3"/>';
    s+=T(inside?X(p.c)-8:X(p.c)+8,yb+15.5,v,{a:inside?'end':'start',c:inside?'w':'b',st:inside?'font-size:13px':''});
    s+='<rect x="0" y="'+y+'" width="'+W+'" height="'+(rh-4)+'" fill="transparent"/></g>'});
  $('ch-cup').innerHTML=s+'</svg>';
  $('ch-cup').setAttribute('aria-label','Imbuto in barre, in euro: dal registro dei progetti abitativi ai progetti con pagamenti visibili');
  if(!CUP_FOCUS){CUP_FOCUS=true;
    $('ch-cup').addEventListener('focusin',function(e){var g=e.target.closest&&e.target.closest('[data-t]');if(!g)return;var bb=g.getBoundingClientRect();showTip({pageX:bb.left+bb.width/2+window.scrollX,pageY:bb.top+window.scrollY},g)});
    $('ch-cup').addEventListener('focusout',function(){TIP.style.display='none'})}
  $('t-cup').textContent='Dei '+nf(a.costo/1e9,2)+' miliardi di progetti abitativi attivi dal 2020, i pagamenti si vedono solo per '+f0(100*b.costo/a.costo)+' euro su 100';
  $('nn-cup').innerHTML='In tutto il registro elenca per Milano <b>'+f0(U.cup_enti_pubblici)+'</b> progetti abitativi di ALER, MM, Comune, Regione e Città metropolitana, per '+nf(U.costo_enti_pubblici/1e9,1)+' miliardi dichiarati (ALER da sola '+nf(U.per_ente.filter(function(e){return e.ente==='ALER Milano'})[0].costo/1e9,1)+'). Il registro non dice come sono finanziati: possono essere fondi propri degli enti. Per questi non c’è un dato aperto sui pagamenti: non vuol dire che i soldi non siano stati spesi.';
  $('tab-cup').innerHTML='<thead><tr><th>Passo</th><th>Progetti</th><th>Costo dichiarato (milioni di euro)</th></tr></thead><tbody>'+P.map(function(p){return '<tr><td>'+esc(p.n)+'</td><td>'+f0(p.cup)+'</td><td>'+nf(p.c/1e6,0)+'</td></tr>'}).join('')+'</tbody>';
}
