/* ---------- 8. screening del colon e del seno ---------- */
var SCOL=__SCOL__,SMAM=null,SRBLU='#1d64a8';
var SRN={'Milano':'ATS di Milano','Brianza':'ATS della Brianza','Montagna':'ATS della Montagna','Bergamo':'ATS di Bergamo','Val Padana':'ATS della Val Padana','Pavia':'ATS di Pavia','Brescia':'ATS di Brescia','Insubria':'ATS dell’Insubria','Lombardia':'Lombardia'};
function srDati(){
  getJ(DATA+'screening_mammografia_ats.json').then(function(m){
    SMAM=m;draw(srClass);draw(srAnni);draw(srPersone);draw(srSessi);
  }).catch(function(e){console.error(e);$('ch-sr1a').innerHTML='<p>Dati non caricati: '+esc(e.message)+'</p>'});
}
function srLn(x1,y1,x2,y2,col,w,extra){return L(x1,y1,x2,y2,col,w,extra)}
/* A: classifica delle ATS, barre da zero su 100; la rossa è Milano; linea tratteggiata = Lombardia */
function srRank(id,vals,tipf){
  var W=width(id),lomb=vals.Lombardia,nm=Object.keys(vals).filter(function(e){return e!=='Lombardia'}).sort(function(a,b){return vals[b]-vals[a]}),
      n=nm.length,m={l:W<420?82:92,r:46,t:26,b:26},H=28,pw=W-m.l-m.r,X=function(v){return m.l+pw*v/100},s=svgOpen(W,m.t+n*H+m.b),rects='',labs='',HALO='paint-order:stroke;stroke:#fff;stroke-width:3.5px;stroke-linejoin:round';
  [0,50,100].forEach(function(t){s+=srLn(X(t),m.t-6,X(t),m.t+n*H,t?C.grid:C.axis,1)+T(X(t),m.t+n*H+17,t?t+'%':'0',{a:'middle',c:'m'})});
  nm.forEach(function(e,i){
    var y=m.t+i*H,v=vals[e],mi=e==='Milano';
    s+=T(m.l-8,y+H/2+4.5,e,{a:'end',c:mi?'b':'',st:'font-size:13px'})+hbar(X(0),X(v),y+5,H-10,mi?C.mi:SRBLU);
    labs+=T(X(v)+6,y+H/2+4.5,f0(v)+'%',{c:'k',st:HALO});
    rects+='<rect x="0" y="'+y+'" width="'+W+'" height="'+H+'" fill="transparent"'+tip(tipf(e,v,i+1))+'/>';
  });
  s+=srLn(X(lomb),m.t-8,X(lomb),m.t+n*H,C.ink2,1.5,' stroke-dasharray="6 4"')+T(X(lomb),m.t-12,'Lombardia '+f0(lomb)+'%',{a:'middle',c:'k'});
  $(id).innerHTML=s+labs+rects+'</svg>';
}
function srClass(){
  var c=SCOL.milano_conti['2023'],mm=SMAM.milano_conti['2023'],A=SCOL.ades2023,B={};
  Object.keys(SMAM.ats).forEach(function(e){B[e]=SMAM.ats[e]['2023']});
  srRank('ch-sr1a',A,function(e,v,p){return '<b>'+SRN[e]+'</b>, 2023<br>'+f1(v)+' invitati su 100 hanno fatto il test del colon<br>posto '+p+' su 8'+(e==='Milano'?'<br>'+f0(c.esami)+' test su '+f0(c.invitati)+' persone invitate':'')});
  srRank('ch-sr1b',B,function(e,v,p){return '<b>'+SRN[e]+'</b>, 2023<br>'+f1(v)+' invitate su 100 hanno fatto la mammografia<br>posto '+p+' su 8'+(e==='Milano'?'<br>'+f0(mm.esami)+' esami su '+f0(mm.invitati)+' donne invitate':'')});
  var pv=SCOL.altre['2023'];
  $('nt-sr1').innerHTML='Nel 2023 l’ATS di Milano è a '+f1(A.Milano)+'% e l’ATS di Pavia, la penultima, a '+f1(pv[0])+'%: tra le due c’è mezzo punto. La media della Lombardia è '+f1(A.Lombardia)+'%, il primo posto è della Montagna ('+f1(pv[2])+'%). Per la mammografia l’ultima è l’Insubria ('+f1(B.Insubria)+'%) e Milano è settima con '+f1(B.Milano)+'%; in testa la Brianza ('+f1(B.Brianza)+'%) e la Val Padana ('+f1(B['Val Padana'])+'%).';
}
/* B: il colon anno per anno, Milano contro Lombardia e contro la fascia delle altre sette ATS */
function srAnni(){
  var W=width('ch-sr2'),A=SCOL.anni,n=A.length,mL=42,labM='Milano '+f0(SCOL.milano['2023'])+'%',labL='Lombardia '+f0(SCOL.lombardia['2023'])+'%',
      mR=Math.ceil(Math.max(tw(labM,12,true),tw(labL,12,true)))+26,m={l:mL,r:mR,t:12,b:52},H=250,pw=W-m.l-m.r,ph=H-m.t-m.b,
      X=function(i){return m.l+pw*i/(n-1)},Y=function(v){return m.t+ph*(1-v/70)},s=svgOpen(W,H),rects='';
  [0,20,40,60].forEach(function(v){s+=srLn(m.l,Y(v),W-m.r,Y(v),v?C.grid:C.axis,1)+T(m.l-6,Y(v)+4,v+'%',{a:'end',c:'m'})});
  A.forEach(function(a,i){s+=srLn(X(i),Y(0),X(i),Y(0)+4,C.axis,1);if(a%2===0)s+=T(X(i),Y(0)+17,a,{a:'middle',c:'m'})});
  var hi=A.map(function(a,i){return X(i)+','+Y(SCOL.altre[a][2])}),lo=A.map(function(a,i){return X(i)+','+Y(SCOL.altre[a][0])}).reverse();
  s+='<path d="M'+hi.join('L')+'L'+lo.join('L')+'Z" fill="#cfe2f3"/>';
  function linea(ser,col,w){return '<path d="M'+A.map(function(a,i){return r1(X(i))+' '+r1(Y(ser[a]))}).join('L')+'" fill="none" stroke="'+col+'" stroke-width="'+w+'" stroke-linejoin="round" stroke-linecap="round"/>'}
  s+=linea(SCOL.lombardia,C.ink,2)+linea(SCOL.milano,C.mi,3);
  A.forEach(function(a,i){s+='<circle cx="'+r1(X(i))+'" cy="'+r1(Y(SCOL.milano[a]))+'" r="4.5" fill="'+C.mi+'" stroke="#fff" stroke-width="2"/>'});
  var xe=X(n-1)+9;
  s+=srLn(xe,Y(SCOL.lombardia['2023']),xe+10,Y(SCOL.lombardia['2023']),C.ink,2)+T(xe+14,Y(SCOL.lombardia['2023'])+4,labL,{c:'k'});
  s+=srLn(xe,Y(SCOL.milano['2023']),xe+10,Y(SCOL.milano['2023']),C.mi,3)+T(xe+14,Y(SCOL.milano['2023'])+4,labM,{c:'k'});
  s+=T(X(4),Y(SCOL.milano['2020'])+22,'Covid',{a:'middle',c:'m'});
  /* il posto di Milano tra le otto, anno per anno */
  var yp=Y(0)+38;
  s+=T(0,yp,'posto',{c:'m'});
  A.forEach(function(a,i){var p=SCOL.pos[a];s+=T(X(i),yp,p+'ª',{a:'middle',c:p===8?'k':'m'})});
  var cw=pw/(n-1);
  A.forEach(function(a,i){
    var al=SCOL.altre[a];
    rects+='<rect x="'+r1(X(i)-cw/2)+'" y="'+m.t+'" width="'+r1(cw)+'" height="'+(H-m.t)+'" fill="transparent"'+tip('<b>'+a+'</b><br>ATS di Milano: '+f1(SCOL.milano[a])+'%<br>Lombardia: '+f1(SCOL.lombardia[a])+'%<br>Le altre 7 ATS: da '+f1(al[0])+'% ('+al[1]+') a '+f1(al[2])+'% ('+al[3]+')<br>Milano è '+SCOL.pos[a]+'ª su 8'+(a===2020?'<br>Nel 2020 gli inviti si sono quasi fermati: '+f0(SCOL.milano_conti['2020'].invitati)+' invitati contro '+f0(SCOL.milano_conti['2019'].invitati)+' nel 2019':''))+'/>';
  });
  $('ch-sr2').innerHTML=s+rects+'</svg>';
  var c19=SCOL.milano_conti['2019'].invitati,c20=SCOL.milano_conti['2020'].invitati;
  $('nt-sr2').innerHTML='Nel 2016 Milano era settima: l’ATS di Pavia stava più in basso ('+f1(SCOL.altre['2016'][0])+'%, Milano '+f1(SCOL.milano['2016'])+'%). Dal 2017 Milano è sotto tutte le altre. In tutta la Lombardia il test cala (dal '+f1(SCOL.lombardia['2016'])+'% del 2016 al '+f1(SCOL.lombardia['2023'])+'% del 2023), ma Milano resta sotto: dal 2021 è tra il '+f0(Math.min(SCOL.milano['2021'],SCOL.milano['2022'],SCOL.milano['2023']))+' e il '+f0(Math.max(SCOL.milano['2021'],SCOL.milano['2022'],SCOL.milano['2023']))+'%, la Lombardia tra il '+f0(Math.min(SCOL.lombardia['2021'],SCOL.lombardia['2022'],SCOL.lombardia['2023']))+' e il '+f0(Math.max(SCOL.lombardia['2021'],SCOL.lombardia['2022'],SCOL.lombardia['2023']))+'%. Il distacco dal penultimo posto è piccolo in due anni: '+f1(SCOL.altre['2023'][0]-SCOL.milano['2023'])+' punti nel 2023 e '+f1(SCOL.altre['2017'][0]-SCOL.milano['2017'])+' nel 2017. Nel 2020 gli inviti si sono quasi fermati per il Covid ('+f0(c20)+' persone invitate contro '+f0(c19)+' nel 2019): quell’anno vale poco.';
}
/* C: dall'età giusta all'esame, in persone; barre da zero, stessa scala per i due esami */
function srPersone(){
  var cm=SCOL.milano_conti['2023'],mm=SMAM.milano_conti['2023'],mx=cm.bersaglio;
  var RW=[['Da invitare nell’anno','bersaglio','#8fbbe3'],['Invitate','invitati','#4f93cf'],['Hanno fatto l’esame','esami','#0b3a6f']];
  function pannello(id,c,esame,fem){
    var W=width(id),rh=50,s=svgOpen(W,RW.length*rh+4),rects='',X=function(v){return W*v/mx};
    RW.forEach(function(r,i){
      var y=i*rh+2,v=c[r[1]];
      s+=T(0,y+14,r[0],{st:'font-size:13px'})+T(W,y+14,f0(v),{a:'end',c:'b',st:'font-size:14px'})+hbar(0,X(v),y+20,22,r[2]);
      if(r[1]==='esami'){
        var xe=X(v),xi=X(c.invitati),non=c.invitati-v,tx=f0(non)+' '+(fem?'non l’hanno fatta':'non l’hanno fatto'),tl=tw(tx,12,true);
        s+='<rect x="'+r1(xe+.75)+'" y="'+(y+20.75)+'" width="'+r1(Math.max(1,xi-xe-1.5))+'" height="20.5" fill="#fff" stroke="#9aa1ad" stroke-width="1.5"/>';
        if(xi-xe>=tl+16)s+=T(xe+9,y+35,tx,{c:'k'});else s+=T(xi+8,y+35,tx,{c:'k'});
      }
      var txt=r[1]==='bersaglio'?'Da invitare nell’anno: '+f0(v)+' (la popolazione bersaglio dell’anno)':r[1]==='invitati'?'Invitate: '+f0(v)+', cioè '+f0(100*v/c.bersaglio)+' ogni 100 da invitare':'Hanno fatto l’esame: '+f0(v)+', cioè '+f0(100*v/c.invitati)+' ogni 100 invitate<br>Non l’hanno fatto: '+f0(c.invitati-v);
      rects+='<rect x="0" y="'+y+'" width="'+W+'" height="'+rh+'" fill="transparent"'+tip('<b>'+esame+', ATS di Milano 2023</b><br>'+txt)+'/>';
    });
    s+=srLn(0,0,0,RW.length*rh+2,C.axis,1);
    $(id).innerHTML=s+rects+'</svg>';
  }
  pannello('ch-sr3a',cm,'Test del colon',false);pannello('ch-sr3b',mm,'Mammografia',true);
  $('nt-sr3').innerHTML='<b>Colon:</b> su '+f0(cm.invitati)+' persone invitate il test è stato fatto in '+f0(cm.esami)+' ('+f0(100*cm.esami/cm.invitati)+' su 100); in '+f0(cm.invitati-cm.esami)+' ('+f0(100*(cm.invitati-cm.esami)/cm.invitati)+' su 100) no. <b>Mammografia:</b> su '+f0(mm.invitati)+' donne invitate l’esame è stato fatto in '+f0(mm.esami)+' ('+f0(100*mm.esami/mm.invitati)+' su 100); '+f0(mm.invitati-mm.esami)+' ('+f0(100*(mm.invitati-mm.esami)/mm.invitati)+' su 100) no. «Non l’hanno fatto» vuol dire che l’esame non risulta nello screening pubblico: chi lo ha fatto per conto suo non è contato (vedi i limiti dei dati).';
}
/* D: colon, donne e uomini per ATS */
function srSessi(){
  var W=width('ch-sr4'),S=SCOL.sessi2023,ats=Object.keys(S).filter(function(e){return e!=='Lombardia'}).sort(function(a,b){return S[b][1]-S[a][1]}).concat(['Lombardia']),n=ats.length,
      m={l:W<420?82:92,r:16,t:8,b:26},H=28,pw=W-m.l-m.r,X=function(v){return m.l+pw*(v-20)/60},s=svgOpen(W,m.t+n*H+m.b),rects='';
  [20,40,60,80].forEach(function(t){s+=srLn(X(t),m.t,X(t),m.t+n*H,C.grid,1)+T(X(t),m.t+n*H+17,t+'%',{a:t===80?'end':'middle',c:'m'})});
  var dif=[];
  ats.forEach(function(e,i){
    var y=m.t+i*H,cy=y+H/2,d=S[e][0],u=S[e][1],mi=e==='Milano',lo=e==='Lombardia';
    if(lo){s+=srLn(0,y+1,W,y+1,C.ink,1);}else dif.push(d-u);
    s+=T(m.l-8,cy+4.5,e,{a:'end',c:mi||lo?'b':'',st:'font-size:13px'})+srLn(X(u),cy,X(d),cy,mi?C.mi:'#c3c8d0',mi?3:2)
      +'<circle cx="'+r1(X(d))+'" cy="'+r1(cy)+'" r="6.5" fill="'+C.m5+'" stroke="#fff" stroke-width="2"/><circle cx="'+r1(X(u))+'" cy="'+r1(cy)+'" r="6.5" fill="'+C.m2+'" stroke="#fff" stroke-width="2"/>';
    if(mi)s+=T(X(u)-10,cy+4.5,f0(u)+'%',{a:'end',c:'k'})+T(X(d)+10,cy+4.5,f0(d)+'%',{c:'k'});
    rects+='<rect x="0" y="'+y+'" width="'+W+'" height="'+H+'" fill="transparent"'+tip('<b>'+SRN[e]+'</b>, colon 2023<br>Donne: '+f1(d)+'%<br>Uomini: '+f1(u)+'%<br>Differenza: '+f1(d-u)+' punti')+'/>';
  });
  $('ch-sr4').innerHTML=s+rects+'</svg>';
  var mn=Math.min.apply(null,dif),mx=Math.max.apply(null,dif),M=S.Milano;
  $('nt-sr4').innerHTML='In ognuna delle otto ATS le donne rispondono più degli uomini, da '+f1(mn)+' a '+f1(mx)+' punti in più. A Milano sono '+f1(M[0])+'% le donne e '+f1(M[1])+'% gli uomini: gli uomini dell’ATS di Milano sono gli ultimi in Lombardia, le donne le settime (sotto c’è solo Pavia, '+f1(S.Pavia[0])+'%).';
}
