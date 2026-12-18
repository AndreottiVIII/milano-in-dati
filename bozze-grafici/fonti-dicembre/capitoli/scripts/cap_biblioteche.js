/* ---------- 1. prestiti fatti 100 il 2013: libri, DVD e CD, totale (stesso asse) ---------- */
function scaffale(){
  var box=$('ch-scaffale'),W=width('ch-scaffale'),l=34,r=W<500?100:124,t=18,b=24,H=W<500?300:330,tot=D.totali,LI=D.libri_audiolibri_per_anno,NB=D.non_book_dvd_cd_per_anno;
  function X(a){return l+(a-2013)/(2025-2013)*(W-l-r)}
  function Y(v){return t+(1-v/110)*(H-t-b)}
  var serie=ANNI.map(function(a){return{a:a,T:tot[a],t:100*tot[a]/tot[2013],L:LI[a]!=null&&a<=2023?LI[a]:null,N:NB[a]!=null&&a<=2023?NB[a]:null,l:LI[a]!=null&&a<=2023?100*LI[a]/LI[2013]:null,n:NB[a]!=null&&a<=2023?100*NB[a]/NB[2013]:null}});
  var s=svgOpen(W,H);
  [0,25,50,75,100].forEach(function(v){s+=L(l,Y(v),W-r,Y(v),v===100?C.axis:C.grid,1)+T(l-6,Y(v)+4,v,{a:'end',c:'m'})});
  s+=T(l+2,Y(100)-6,'2013 = 100',{c:'m'});
  [2013,2016,2019,2022,2025].forEach(function(a){s+=T(X(a),H-6,a,{a:'middle',c:'m'})});
  // il 2020: biblioteche chiuse per mesi
  s+='<rect x="'+r1(X(2019.5))+'" y="'+t+'" width="'+r1(X(2020.5)-X(2019.5))+'" height="'+(H-t-b)+'" fill="#fff3c4"/>';
  s+=T(X(2020),t+10,'Covid',{a:'middle',c:'m'});
  [['l','#0072BC','libri'],['n','#F58220','DVD, CD e altro'],['t','#0b0d12','totale']].forEach(function(z){
    var k=z[0],c=z[1],nm=z[2],p=serie.filter(function(x){return x[k]!=null});
    s+='<polyline points="'+p.map(function(x){return r1(X(x.a))+','+r1(Y(x[k]))}).join(' ')+'" fill="none" stroke="'+c+'" stroke-width="'+(k==='t'?2:3)+'" stroke-linejoin="round" stroke-linecap="round"/>';
    var La=p[p.length-1],lx=X(La.a)+8,ly=Y(La[k])+(k==='t'?-2:4.5);
    s+='<circle cx="'+r1(X(La.a))+'" cy="'+r1(Y(La[k]))+'" r="4.5" fill="'+c+'" stroke="#fff" stroke-width="2"/>';
    s+=T(lx,ly,f0(La[k]),{c:'b'})+T(lx,ly+14,nm+(k==='t'?'':' (2023)'),{c:'m'});
  });
  serie.forEach(function(x){
    var tp='<b>'+x.a+'</b>, fatto 100 il 2013<br>'+sw('#0b0d12')+'totale: '+f0(x.t)+' ('+f0(x.T)+' prestiti)';
    if(x.l!=null)tp+='<br>'+sw('#0072BC')+'libri: '+f0(x.l)+' ('+f0(x.L)+')<br>'+sw('#F58220')+'DVD, CD e altro: '+f0(x.n)+' ('+f0(x.N)+')';
    else tp+='<br>dettaglio per tipo non disponibile';
    s+='<rect x="'+r1(X(x.a)-(W-l-r)/24)+'" y="'+t+'" width="'+r1((W-l-r)/12)+'" height="'+(H-t-b)+'" fill="transparent"'+tip(tp)+'/>';
  });
  box.innerHTML=s+'</svg>';
  var ind=(1-tot[2025]/tot[2013])*100,nb=(NB[2023]/NB[2013]-1)*100,lb=(LI[2023]/LI[2013]-1)*100;
  $('t-scaffale').textContent='Dal 2013 i prestiti sono scesi del '+f0(ind)+'%: a sparire sono i DVD e i CD ('+sg0(nb)+'%), i libri tengono ('+sg0(lb)+'%)';
  $('lg-scaffale').innerHTML='<span><i class="ln" style="background:#0072BC"></i>Libri e audiolibri</span><span><i class="ln" style="background:#F58220"></i>DVD, CD e altro</span><span><i class="ln" style="background:#0b0d12"></i>Totale</span>';
  $('nt-scaffale').innerHTML='Nel 2013 un prestito su '+f0(1/(NB[2013]/(LI[2013]+NB[2013])))+' era un DVD, un CD o un altro oggetto; nel 2023 uno su '+f0(1/(NB[2023]/(LI[2023]+NB[2023])))+'. Il 2020 è basso per le chiusure: vedi <a href="../anno-covid/">L\'anno del Covid</a>. Dopo il Covid i libri sono tornati vicini al livello di prima ('+f0(100*LI[2023]/LI[2013])+' su 100 nel 2023), i DVD e i CD no ('+f0(100*NB[2023]/NB[2013])+' su 100): una spiegazione possibile, che questi dati non provano, è lo streaming. Dal 2024 il dettaglio per tipo non c’è: resta solo il totale ('+f0(100*tot[2025]/tot[2013])+' su 100 nel 2025).';
  if(!$('tab-scaffale').firstChild){
    var tb='<thead><tr><th>Anno</th><th>Prestiti</th><th>Libri</th><th>DVD, CD, altro</th><th>Totale (2013=100)</th><th>Libri (=100)</th><th>Altro (=100)</th></tr></thead><tbody>';
    serie.forEach(function(x){tb+='<tr><td>'+x.a+'</td><td>'+f0(x.T)+'</td><td>'+(x.L!=null?f0(x.L):'–')+'</td><td>'+(x.N!=null?f0(x.N):'–')+'</td><td>'+f1(x.t)+'</td><td>'+(x.l!=null?f1(x.l):'–')+'</td><td>'+(x.n!=null?f1(x.n):'–')+'</td></tr>'});
    $('tab-scaffale').innerHTML=tb+'</tbody>';
  }
}
