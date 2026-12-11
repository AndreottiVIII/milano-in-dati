/* ---------- 1. dal picco al 2034: ogni ordine misurato sul suo anno migliore ---------- */
var PK=null,OR_NOME=['Infanzia','Elementari','Medie'];
function pkVal(k){ /* serie intera (passato + scenario centrale) e suo massimo */
  var c=D.citta[OR[k].k],s=c.passato.concat(c.centrale),m=Math.max.apply(null,s);
  return{s:s,m:m,y:D.anni_passati.concat(D.anni_futuri)[s.indexOf(m)]};
}
function picco(){
  var box=$('ch-banchi'),W=width('ch-banchi'),H=Math.round(Math.min(W*0.9,420)),m={l:30,r:92,t:12,b:26};
  var A=D.anni_passati.concat(D.anni_futuri),n=A.length,ip=D.anni_passati.length-1,pw=W-m.l-m.r;
  function X(i){return m.l+i/(n-1)*pw}
  var pk=OR.map(function(o,k){return pkVal(k)}),mn=100;
  OR.forEach(function(o,k){var c=D.citta[o.k];[c.passato,c.centrale,c.nati_in_calo,c.nati_in_risalita].forEach(function(a){a.forEach(function(v){mn=Math.min(mn,v/pk[k].m*100)})})});
  var y0=Math.min(60,Math.floor((mn-1)/10)*10);
  function Y(v){return m.t+(102-v)/(102-y0)*(H-m.t-m.b)}
  PK={l:m.l,pw:pw,n:n,ip:ip};
  var s=svgOpen(W,H),ticks=[];
  for(var g=y0;g<=100;g+=10)s+=L(m.l,Y(g),m.l+pw,Y(g),g===100?C.axis:C.grid)+T(m.l-4,Y(g)+4,g,{a:'end',c:'m'});
  /* zona dello scenario: da toccare per scegliere l'anno */
  s+='<rect x="'+r1(X(ip))+'" y="'+m.t+'" width="'+r1(X(n-1)-X(ip))+'" height="'+(H-m.t-m.b)+'" fill="#f4f5f7" style="cursor:pointer"/>';
  s+=T(X(ip)+4,m.t+14,'scenario',{c:'m'});
  [2010,2015,2020,2025,2030,2034].forEach(function(a){s+=T(X(A.indexOf(a)),H-6,a,{a:'middle',c:'m'})});
  var lab=[];
  OR.forEach(function(o,k){
    var c=D.citta[o.k],M=pk[k].m,last0=last(c.passato)/M*100;
    function ps(arr,from){return arr.map(function(v,j){return (j?'L':'M')+r1(X(from+j))+' '+r1(Y(v))}).join('')}
    var f=[last0].concat(c.centrale.map(function(v){return v/M*100})),lo=[last0].concat(c.nati_in_calo.map(function(v){return v/M*100})),hi=[last0].concat(c.nati_in_risalita.map(function(v){return v/M*100}));
    if(Math.abs(last(hi)-last(lo))>0.5)s+='<path d="'+ps(hi,ip)+lo.slice().reverse().map(function(v,j){return 'L'+r1(X(ip+lo.length-1-j))+' '+r1(Y(v))}).join('')+'Z" fill="'+o.col+'" fill-opacity=".16"/>';
    s+='<path d="'+ps(c.passato.map(function(v){return v/M*100}),0)+'" fill="none" stroke="'+o.col+'" stroke-width="3" stroke-linejoin="round"/>';
    s+='<path d="'+ps(f,ip)+'" fill="none" stroke="'+o.col+'" stroke-width="3" stroke-dasharray="5 4"/>';
    s+='<circle cx="'+r1(X(A.indexOf(pk[k].y)))+'" cy="'+r1(Y(100))+'" r="5" fill="'+o.col+'" stroke="#fff" stroke-width="1.5"'+tip('<b>'+OR_NOME[k]+'</b>: anno migliore '+pk[k].y+'<br>'+f0(M)+' alunni')+'/>';
    lab.push({y:Y(last(f)),k:k,v:last(f),a:last(c.centrale)});
  });
  /* il cursore: una riga verticale e un anello su ogni linea */
  var xm=X(ip+yIdx);
  s+=L(xm,m.t,xm,H-m.b,C.ink,1.5);
  OR.forEach(function(o,k){var c=D.citta[o.k],v=(yIdx===0?last(c.passato):c.centrale[yIdx-1])/pk[k].m*100;s+='<circle cx="'+r1(xm)+'" cy="'+r1(Y(v))+'" r="5.5" fill="#fff" stroke="'+o.col+'" stroke-width="2.5"/>'});
  /* etichette a destra, distanziate */
  dodge(lab,30,m.t+10,H-m.b-4);
  lab.forEach(function(x){var o=OR[x.k];s+=T(X(n-1)+8,x.yy,OR_NOME[x.k],{c:'b',st:'fill:'+o.col})+T(X(n-1)+8,x.yy+15,f0(x.v)+' · '+f0(x.a),{c:'m'})});
  box.innerHTML=s+'</svg>';
  /* titolo e testi */
  var q=OR.map(function(o,k){return 100-last(D.citta[o.k].centrale)/pk[k].m*100});
  var qmin=Math.round(Math.min.apply(null,q)),qmax=Math.round(Math.max.apply(null,q));
  $('t-banchi').textContent='Infanzia, elementari e medie: nel 2034 ognuna avrà '+(qmin>=22&&qmax<=28?'circa un quarto':'dal '+qmin+'% al '+qmax+'%')+' di alunni in meno del suo anno migliore';
  var gp=D.gia_nati.filter(function(x){return x.ordine==='primaria'})[0];
  $('nt-picco').innerHTML='Il picco è passato da un ordine all’altro: l’infanzia nel '+pk[0].y+', le elementari nel '+pk[1].y+', le medie nel '+pk[2].y+'. Fino al '+gp.ultimo_anno_con_tutti_i_bambini_gia_nati+' i bambini che andranno alle elementari sono già nati e abitano a Milano: quel calo è già scritto.';
  lettura(pk);
}
function lettura(pk){
  var yr=2024+yIdx,tot0=0,totY=0,cl0=0,clY=0,rows='',rng=[];
  OR.forEach(function(o,k){
    var c=D.citta[o.k],v0=cv(k,0),vY=cv(k,yIdx);
    tot0+=v0;totY+=vY;cl0+=classiOra(k);clY+=yIdx===0?classiOra(k):c.centrale[yIdx-1]/c.alunni_per_classe_2024;
    rows+='<tr><td><i style="background:'+o.col+'"></i>'+OR_NOME[k]+'</td><td>'+f0(vY)+'</td><td>'+(yIdx?pc(vY/v0*100-100):'')+'</td><td>'+f0(vY/pk[k].m*100)+'</td></tr>';
    if(yIdx>=4&&o.k!=='sec1'&&Math.abs(c.nati_in_risalita[yIdx-1]-c.nati_in_calo[yIdx-1])>150)rng.push(OR_NOME[k].toLowerCase()+' '+f0(c.nati_in_calo[yIdx-1])+'–'+f0(c.nati_in_risalita[yIdx-1]));
  });
  var dl=cl0-clY,ys=yr+'/'+String(yr+1).slice(2);
  $('anno-v').textContent=ys;
  $('nt-banchi').innerHTML='<table class="kt"><tr><th>Nel '+ys+'</th><th>Alunni</th><th>Sul 2024</th><th>Anno migliore = 100</th></tr>'+rows+'<tr class="tot"><td>Tutte e tre</td><td>'+f0(totY)+'</td><td>'+(yIdx?pc(totY/tot0*100-100):'')+'</td><td></td></tr></table>'+
    (yIdx===0?'<p class="note">Nel 2024/25 gli alunni sono quelli veri, gli ultimi pubblicati. Sposta il cursore avanti.</p>':'<p class="note">Rispetto al 2024/25 sono <b>'+f0(h100(tot0-totY))+'</b> alunni in meno: a parità di alunni per classe, circa <b>'+f0(Math.round(dl/10)*10)+'</b> classi in meno (solo un conto, non un piano).'+(rng.length?' Con meno o più nascite: '+rng.join('; ')+'.':'')+'</p>');
}
function pickAnno(e){
  var svg=e.target.closest&&e.target.closest('svg');if(!svg||!PK)return;
  var x=e.clientX-svg.getBoundingClientRect().left,i=Math.round((x-PK.l)/PK.pw*(PK.n-1))-PK.ip;
  if(i<0)return;i=Math.min(10,i);stop();yIdx=i;$('anno').value=i;picco();
}

