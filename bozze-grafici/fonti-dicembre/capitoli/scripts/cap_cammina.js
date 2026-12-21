/* ---------- capitolo nuovo: la città per chi cammina (bagni, vedovelle, panchine) ---------- */
var CM=null,CM_M=0,CM_V=true,CM_Q='';
var CM_COL={est:'#F58220',inv:'#1d64a8',ved:'#00A19A'};
var CM_MESI=['gennaio','febbraio','marzo','aprile','maggio','giugno','luglio','agosto','settembre','ottobre','novembre','dicembre'];
var CM_SC=['#cfe2f3','#8fbbe3','#4f93cf','#1d64a8','#0b3a6f'],CM_TX=['#0b0d12','#0b0d12','#0b0d12','#fff','#fff'],CM_LIM=[5,10,15,20];
function cmP(v){return f0(100*v)+'%'}
function cmMin(v){return v>=99?'–':(v<10?f1(v):f0(v))}
function cmCl(v){var i=0;while(i<4&&v>=CM_LIM[i])i++;return i}
function cmChiuso(m){return m<2||m>9}
function cmNome(n){return n.length>26?n.split(' - ')[0]:n}
function cmInit(){
  js('cammina.json').then(function(r){
    CM=r;
    try{
      CM.nilOk=CM.nil.filter(function(q){return q.ab>=3000});
      draw(cmCurve);draw(cmCinque);draw(cmMappa);cmTabelle();cmControlli();cmRicerca();
    }catch(e){console.error(e);$('ch-cm-curve').textContent='Errore nei grafici: '+e.message}
  }).catch(function(e){console.error(e);$('ch-cm-curve').textContent='Dati non caricati'});
}
function cmCurve(){
  var box=$('ch-cm-curve'),W=width('ch-cm-curve'),H=270,m={l:42,r:12,t:12,b:40},pw=W-m.l-m.r,ph=H-m.t-m.b,MX=30,cu=CM.curve;
  function X(a){return m.l+pw*a/MX}function Y(v){return m.t+ph*(1-v)}
  var s=svgOpen(W,H);
  [0,.25,.5,.75,1].forEach(function(v){s+=L(m.l,Y(v),W-m.r,Y(v),v?C.grid:C.axis,1)+T(m.l-6,Y(v)+4,cmP(v),{a:'end',c:'m'})});
  [0,5,10,15,20,25,30].forEach(function(a){s+=T(X(a),H-m.b+16,a,{a:'middle',c:'m'})});
  s+=T(W-m.r,H-6,'minuti a piedi dal bagno più vicino',{a:'end',c:'m'});
  s+=L(X(15),m.t,X(15),H-m.b,C.ink,1)+T(X(15)+5,H-m.b-8,'un quarto d’ora',{c:'h'});
  [['bagno_estate',CM_COL.est],['bagno_inverno',CM_COL.inv],['vedovella',CM_COL.ved]].forEach(function(z){
    s+='<path d="M'+cu[z[0]].map(function(v,a){return r1(X(a))+' '+r1(Y(v))}).join('L')+'" fill="none" stroke="'+z[1]+'" stroke-width="2.6" stroke-linejoin="round" stroke-linecap="round"/>';
  });
  var e=cu.bagno_estate[15],i=cu.bagno_inverno[15];
  s+='<circle cx="'+r1(X(15))+'" cy="'+r1(Y(e))+'" r="5" fill="'+CM_COL.est+'" stroke="#fff" stroke-width="2"/><circle cx="'+r1(X(15))+'" cy="'+r1(Y(i))+'" r="5" fill="'+CM_COL.inv+'" stroke="#fff" stroke-width="2"/>';
  s+=T(X(15)-9,Y(e)-5,cmP(e),{a:'end',c:'h b',st:'font-size:13px'})+T(X(15)+9,Y(i)+17,cmP(i),{c:'h b',st:'font-size:13px'});
  var bw=pw/MX;
  for(var a=0;a<=MX;a++){
    var t='<b>Entro '+a+(a===1?' minuto':' minuti')+' a piedi</b><br>bagno, da marzo a ottobre: <b>'+cmP(cu.bagno_estate[a])+'</b><br>bagno, da novembre a febbraio: <b>'+cmP(cu.bagno_inverno[a])+'</b><br>vedovella: <b>'+cmP(cu.vedovella[a])+'</b>';
    s+='<rect x="'+r1(X(a)-bw/2)+'" y="'+m.t+'" width="'+r1(bw)+'" height="'+ph+'" fill="transparent"'+tip(t)+'/>';
  }
  box.innerHTML=s+'</svg>';
}
function cmCinque(){
  var box=$('ch-cm-cinque'),W=width('ch-cm-cinque'),ci=CM.citta,lw=W<400?138:170,vw=44,bx=lw,pw=W-bx-vw,bh=22,gp=14,H=5*(bh+gp)+4;
  var V=[['panchina','panchina (nel verde)',CM_COL.ved],['cestino','cestino (nel verde)',CM_COL.ved],['vedovella','vedovella',CM_COL.ved],['bagno_estate','un bagno (mar-ott)',CM_COL.est],['bagno_inverno','un bagno (nov-feb)',CM_COL.inv]];
  var s=svgOpen(W,H);
  V.forEach(function(z,k){
    var v=ci[z[0]].entro5,y=2+k*(bh+gp);
    s+=T(0,y+16,z[1],{c:'k',st:'font-size:12.5px'});
    s+='<rect x="'+bx+'" y="'+y+'" width="'+r1(pw)+'" height="'+bh+'" fill="#f0f1f4"/>';
    s+=hbar(bx,bx+pw*v,y,bh,z[2],tip('<b>'+cmP(v)+'</b> dei milanesi ha una '+z[1]+' entro 5 minuti a piedi'));
    s+=T(bx+pw*v+6,y+16,cmP(v),{c:'k',st:'font-size:13px'});
  });
  box.innerHTML=s+'</svg>';
}
function cmMappa(){
  var box=$('ch-cm-mappa'),W=width('ch-cm-mappa'),bb=[9.04,45.387,9.278,45.536],K=Math.cos(45.465*Math.PI/180),sc=W/((bb[2]-bb[0])*K),H=Math.round((bb[3]-bb[1])*sc);
  function P(a){return [r1((a[0]-bb[0])*K*sc),r1((bb[3]-a[1])*sc)]}
  var s=svgOpen(W,H);
  s+='<g fill="#f1f2f5" stroke="#cfd3da" stroke-width=".6">'+CM.nil.map(function(q){return q.p.map(function(a){return '<path d="M'+a.map(function(c){return P(c).join(' ')}).join('L')+'Z"/>'}).join('')}).join('')+'</g>';
  if(CM_V)s+='<g fill="'+CM_COL.ved+'" opacity=".8">'+CM.vedovelle.map(function(a){var p=P(a);return '<circle cx="'+p[0]+'" cy="'+p[1]+'" r="1.5"/>'}).join('')+'</g>';
  var chi=cmChiuso(CM_M),B=CM.bagni.slice().sort(function(a,b){return b[2]-a[2]}),g='',h='';
  B.forEach(function(b){
    var p=P(b),t=b[2],spento=chi&&t===2;
    var nome=['Bagno fisso, aperto tutto l’anno','Bagno mobile, aperto tutto l’anno','Bagno mobile, aperto solo da marzo a ottobre'][t]+(spento?'<br><b>chiuso a '+CM_MESI[CM_M]+'</b>':'');
    if(t===0)g+='<rect x="'+r1(p[0]-3.6)+'" y="'+r1(p[1]-3.6)+'" width="7.2" height="7.2" fill="'+CM_COL.inv+'" stroke="#fff" stroke-width="1"/>';
    else g+='<circle cx="'+p[0]+'" cy="'+p[1]+'" r="'+(spento?3.9:3.7)+'" fill="'+(spento?'#fff':t===1?CM_COL.inv:CM_COL.est)+'" stroke="'+(spento?CM_COL.est:'#fff')+'" stroke-width="'+(spento?1.5:1)+'"/>';
    h+='<circle cx="'+p[0]+'" cy="'+p[1]+'" r="11" fill="transparent"'+tip(nome)+'/>';
  });
  box.innerHTML=s+g+h+'</svg>';
}
function cmStato(){
  var chi=cmChiuso(CM_M),n=CM.conteggi.bagni,st=CM.conteggi.bagni_per_tipo['mobile / marzo - ottobre'];
  $('cm-aperti').textContent=chi?n-st:n;
  $('cm-stato').innerHTML=chi?'bagni pubblici aperti a '+CM_MESI[CM_M]+'<br>'+st+' bagni mobili sono chiusi da novembre a febbraio':'bagni pubblici aperti a '+CM_MESI[CM_M]+'<br>da marzo a ottobre sono aperti tutti';
  [].forEach.call($('cm-mesi').children,function(b,j){b.setAttribute('aria-pressed',String(j===CM_M))});
}
function cmControlli(){
  var mb=$('cm-mesi');
  mb.innerHTML=CM_MESI.map(function(n,i){return '<button type="button" data-m="'+i+'"'+(cmChiuso(i)?' class="inv"':'')+' aria-label="'+n+'">'+n.slice(0,3)+'</button>'}).join('');
  mb.addEventListener('click',function(e){var b=e.target.closest('button');if(!b)return;CM_M=+b.getAttribute('data-m');cmStato();cmMappa()});
  $('cm-cv').addEventListener('change',function(e){CM_V=e.target.checked;cmMappa()});
  cmStato();
}
function cmRicerca(){
  $('cm-scala').innerHTML='<span style="margin-right:4px">minuti a piedi:</span>'+['meno di 5','5-10','10-15','15-20','oltre 20'].map(function(t,i){return '<span><i style="background:'+CM_SC[i]+'"></i>'+t+'</span>'}).join('');
  var inp=$('cm-in');
  function vai(){
    var v=inp.value.trim().toLowerCase(),N=CM.nilOk.slice().sort(function(a,b){return b.m_bagno_inv-a.m_bagno_inv});
    var Lq=v?N.filter(function(q){return q.n.toLowerCase().indexOf(v)>=0}):N.slice(0,18);
    $('cm-tab').tBodies[0].innerHTML=Lq.map(function(q){
      return '<tr'+(q.n==='Affori'?' class="ev"':'')+'><th scope="row">'+esc(cmNome(q.n))+'</th>'+['m_bagno_est','m_bagno_inv','m_ved','m_pan'].map(function(k){var c=cmCl(q[k]);return '<td style="background:'+CM_SC[c]+';color:'+CM_TX[c]+'" title="'+esc(q.n)+': '+cmMin(q[k])+' minuti">'+cmMin(q[k])+'</td>'}).join('')+'</tr>';
    }).join('')||'<tr><td colspan="5">Nessun quartiere con questo nome, o ha meno di 3.000 abitanti.</td></tr>';
    $('cm-piu').textContent=v?'':'Sono i 18 quartieri più lontani dal bagno d’inverno, su '+CM.nilOk.length+'. Scrivi un nome per vedere gli altri.';
  }
  inp.addEventListener('input',vai);vai();
}
function cmTabelle(){
  var cu=CM.curve,ci=CM.citta;
  $('tab-cm-curve').innerHTML='<thead><tr><th>Minuti a piedi</th><th>bagno, mar-ott</th><th>bagno, nov-feb</th><th>vedovella</th></tr></thead><tbody>'+[0,2,5,8,10,12,15,20,25,30].map(function(a){return '<tr><td>entro '+a+'</td><td>'+cmP(cu.bagno_estate[a])+'</td><td>'+cmP(cu.bagno_inverno[a])+'</td><td>'+cmP(cu.vedovella[a])+'</td></tr>'}).join('')+'</tbody>';
  $('tab-cm-cinque').innerHTML='<thead><tr><th></th><th>entro 5 min</th><th>entro 15 min</th><th>mediana (min)</th></tr></thead><tbody>'+[['panchina','Panchina (nel verde)'],['cestino','Cestino (nel verde)'],['vedovella','Vedovella'],['bagno_estate','Bagno, mar-ott'],['bagno_inverno','Bagno, nov-feb']].map(function(z){var c=ci[z[0]];return '<tr><td>'+z[1]+'</td><td>'+cmP(c.entro5)+'</td><td>'+cmP(c.entro15)+'</td><td>'+f1(c.mediana_min)+'</td></tr>'}).join('')+'</tbody>';
  var pt=CM.conteggi.bagni_per_tipo;
  $('tab-cm-mappa').innerHTML='<thead><tr><th>Tipo di bagno (parole del Comune)</th><th>Bagni</th><th>Aperti a gennaio-febbraio, novembre-dicembre</th><th>Aperti da marzo a ottobre</th></tr></thead><tbody>'+[['fisso / permanente','Fisso'],['mobile / annuale','Mobile, tutto l’anno'],['mobile / marzo - ottobre','Mobile, marzo-ottobre']].map(function(z,i){return '<tr><td>'+z[1]+'</td><td>'+pt[z[0]]+'</td><td>'+(i<2?'sì':'no')+'</td><td>sì</td></tr>'}).join('')+'<tr><td><b>Totale</b></td><td><b>'+CM.conteggi.bagni+'</b></td><td><b>'+(CM.conteggi.bagni-pt['mobile / marzo - ottobre'])+'</b></td><td><b>'+CM.conteggi.bagni+'</b></td></tr></tbody>';
}
