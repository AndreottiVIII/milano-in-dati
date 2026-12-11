/* ---------- 4. euro per firma: istogramma a fasce di 10 euro (modello: «histogram», Financial Times Visual Vocabulary) ---------- */
function firma(){
  var F=G.firma[A1],P=F.punti,g=G.firma_stat[A1],W=width('ch-firma'),avg=S1.italia.euro_firma,med=g.mediana;
  var MX=250,BW=10,NB=MX/BW,gap=W<500?70:78,pw=W-gap,cw=pw/NB,top=46,ph=250,base=top+ph,H=base+48,i;
  var bins=[],bR=[],fuori=[],fnome={};for(i=0;i<NB;i++){bins.push(0);bR.push(0)}
  P.forEach(function(p){var v=p[1];if(v>MX){fuori.push(v);fnome[v]=p[2];return}var b=Math.min(NB-1,Math.floor(v/BW));bins[b]++;if(p.length>3)bR[b]++});
  fuori.sort(function(a,b){return b-a});
  var mx=Math.max.apply(null,bins);
  function X(v){return v/MX*pw}
  function Y(c){return base-c/mx*ph}
  var s=svgOpen(W,H);
  [50,100,150].forEach(function(c){if(c<=mx)s+=L(0,Y(c),pw,Y(c),C.grid,1)+T(pw,Y(c)-4,c+(c===150?' enti':''),{a:'end',c:'m'})});
  bins.forEach(function(c,k){if(c)s+=RC(k*cw+.6,Y(c),cw-1.2,base-Y(c),k*BW>=100?'#0b3a6f':'#4f93cf')});
  s+=L(0,base,pw,base,C.ink,1.5);
  [0,50,100,150,200,250].forEach(function(v){s+=T(X(v),base+17,v,{a:v===0?'start':v===MX?'end':'middle',c:'m'})});
  s+=T(0,base+36,'euro per firma, fasce di 10 euro',{c:'m'});
  /* le due righe: media italiana e metà degli enti milanesi */
  s+=L(X(avg),top-24,X(avg),base,C.ink,2,' stroke-dasharray="5 3"')+T(X(avg)+4,top-28,'Italia '+f1(avg),{c:'halo'});
  s+=L(X(med),top-6,X(med),base,C.mi,2)+T(X(med)+4,top-10,'metà degli enti milanesi: '+f0(med),{c:'halo',st:'fill:'+C.mi});
  s+=T(X(BW*10+2),Y(bins[10])-30,'oltre 100: '+g.sopra_100+' enti',{c:'b',st:'fill:#0b3a6f'});
  /* zone da toccare: una colonna intera per fascia */
  bins.forEach(function(c,k){if(!c)return;
    s+='<rect x="'+r1(k*cw)+'" y="'+top+'" width="'+r1(cw)+'" height="'+(base-top)+'" fill="transparent"'+tip('<b>Da '+f0(k*BW)+' a meno di '+f0((k+1)*BW)+' euro per firma</b><br>'+pl(c,'ente','enti')+' ('+f0(100*c/g.n)+'% dei '+f0(g.n)+')'+(bR[k]?'<br>di cui '+bR[k]+' con la R nel file':''))+'/>'});
  /* gli enti fuori scala, a destra */
  if(fuori.length){
    var soglia=Math.floor(fuori[fuori.length-1]/100)*100,xo=pw+10;
    s+=T(W,base-24-fuori.length*16,'oltre '+f0(soglia),{a:'end',c:'m'});
    fuori.forEach(function(v,k){var cy=base-10-(fuori.length-1-k)*16;
      s+=RC(xo,cy-5,8,8,'#0b3a6f')+T(W,cy+4,f0(v)+' €',{a:'end',c:'b',st:'font-size:12px'});
      s+='<rect x="'+r1(xo-2)+'" y="'+(cy-9)+'" width="'+(W-xo+2)+'" height="16" fill="transparent"'+tip('<b>'+esc(fnome[v])+'</b><br>'+f1(v)+' euro per firma')+'/>'});
  }
  $('ch-firma').innerHTML=s+'</svg>';
  var sopraIt=P.filter(function(p){return p[1]>avg}).length,nr=P.filter(function(p){return p.length>3}).length;
  $('t-firma').textContent='Per metà degli enti milanesi una firma vale più di '+f0(med)+' euro. La media italiana è '+f1(avg);
  $('lg-firma').innerHTML='<span><i style="background:#4f93cf"></i>enti fino a 100 euro per firma</span><span><i style="background:#0b3a6f"></i>enti oltre 100 euro</span>';
  $('av-firma').innerHTML='<b>Perché una firma può valere tanto:</b> il 5 per mille è una parte dell’imposta sul reddito di chi firma, quindi vale di più se chi firma paga più imposta.';
  $('nn-firma').innerHTML='<b>'+f0(sopraIt)+'</b> enti su '+f0(g.n)+' stanno sopra la media italiana.';
  var ey=RP.fondazioni_alte[0],kp=RP.fondazioni_alte[1],kp0=kp.anni[0],ey0=ey.anni[0],ai=P.filter(function(p){return p[2]==='Fondazione AIRC'})[0];
  $('pp-firma').innerHTML='I file non dicono nulla su chi firma: non sappiamo chi siano i firmatari di questi enti. La media italiana è di '+f0(avg)+' euro a firma. Sopra i 100 euro a firma ci sono '+g.sopra_100+' enti su '+f0(g.n)+'; a metà della fila stanno '+f0(g.mediana)+' euro. Gli enti con tante firme restano vicini alla media'+(ai?': la Fondazione AIRC, con '+f0(ai[0])+' firme, ha '+f1(ai[1])+' euro a firma':'')+'. Non è un caso di un solo anno: nel '+kp0.anno+' la '+kp.nome+' aveva '+kp0.firme+' firme e '+f0(kp0.euro_firma)+' euro a firma, la '+ey.nome+' (allora «'+ey0.nome_file.toLowerCase().replace(/(^|\s)(\S)/g,function(a,b,c){return b+c.toUpperCase()}).replace(' Ey ',' EY ')+'») '+ey0.firme+' firme e '+f0(ey0.euro_firma)+' euro; con meno di 100 firme non entravano nel grafico.';
}
