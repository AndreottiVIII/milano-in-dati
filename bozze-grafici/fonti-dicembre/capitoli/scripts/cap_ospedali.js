/* ---------- 7. gli studi clinici ---------- */
var SCN={'Policlinico (Ca’ Granda)':'Policlinico','Istituto Nazionale dei Tumori':'Istituto dei Tumori','Istituto Europeo di Oncologia':'Istituto Europeo di Oncologia','Istituto Neurologico Besta':'Besta','Ospedale Sacco':'Sacco',
  'Centro Cardiologico Monzino':'Monzino','Istituto Auxologico':'Auxologico','Galeazzi–Sant’Ambrogio':'Galeazzi–Sant’Ambrogio','Università degli Studi di Milano':'Università Statale','Istituto Ortopedico Pini–CTO':'Pini–CTO'};
var SCG={'Sangue e sistema linfatico':'Sangue e linfonodi','Pelle e tessuti connettivi':'Pelle e connettivo','Reni, vie urinarie e genitali':'Reni e vie urinarie','Metabolismo e nutrizione':'Metabolismo','Senza fase (non sui farmaci)':'Non sui farmaci','Ghiandole endocrine':'Ghiandole','Apparato respiratorio':'Polmoni e vie respiratorie'};
function scCitta(){
  var box=$('ch-sc1'),W=width('ch-sc1'),A=SC.anni,n=A.length,mL=34,mR=W<420?94:112,mT=18,mB=26,H=270,s=icSv(W,H);
  var X=function(i){return mL+i/(n-1)*(W-mL-mR)},Y=function(v){return mT+(1-v/50)*(H-mT-mB)},sh=function(a,c){return a[c]/a.it*100};
  for(var v=0;v<=50;v+=10)s+=icLn(mL,Y(v),W-mR,Y(v),v?IC.grid:IC.axis,1)+icTx(mL-6,Y(v)+4,v+'%',{a:'end',c:'m'});
  A.forEach(function(a,i){if(a.y%5===0)s+=icLn(X(i),Y(0),X(i),Y(0)+4,IC.axis,1)+icTx(X(i),H-8,a.y,{a:i===0?'start':i===n-1?'end':'middle',c:'m'})});
  var CC=[['Bologna','#aab0ba',2],['Napoli',IC.gr,2],['Roma',IC.ink,2.4],['Milano',IC.mi,3.4]];
  CC.forEach(function(c){s+='<path d="'+icPath(A.map(function(a,i){return[X(i),Y(sh(a,c[0]))]}))+'" fill="none" stroke="'+c[1]+'" stroke-width="'+c[2]+'" stroke-linejoin="round" stroke-linecap="round"/>'});
  var Ls=CC.map(function(c){var a=A[n-1],v=sh(a,c[0]);s+=icDot(X(n-1),Y(v),c[0]==='Milano'?4.2:3.2,c[1],' stroke="#fff" stroke-width="1"');return{n:c[0],col:c[1]==='#aab0ba'?IC.gr:c[1],v:v,y:Y(v)+4}});
  icSpread(Ls,15,mT+6,H-mB-2);
  Ls.forEach(function(o){s+=icTx(W-mR+9,o.y,o.n+' '+icN(o.v,0)+'%',{c:'b',st:'fill:'+o.col})});
  ['Milano','Roma'].forEach(function(c,k){var v=sh(A[0],c);s+=icTx(X(0)+3,Y(v)-8,icN(v,0)+'%',{c:'b',st:'fill:'+(k?IC.ink:IC.mi)+';'+ICH})});
  var cw=(W-mL-mR)/(n-1);
  A.forEach(function(a,i){s+=icRect(X(i)-cw/2,mT,cw,H-mT-mB,'transparent',icTip('<b>Studi iniziati nel '+a.y+'</b>: '+icN(a.it,0)+' in Italia<br>'+CC.slice().reverse().map(function(c){return c[0]+' '+icN(a[c[0]],0)+' ('+icN(sh(a,c[0]),0)+'%)'}).join('<br>')))});
  box.innerHTML=s+'</svg>';
  var tM=0,tI=0,tR=0,ot={};A.forEach(function(a){if(a.y>=2005){tM+=a.Milano;tR+=a.Roma;tI+=a.it;['Napoli','Bologna','Torino','Firenze','Genova','Padova'].forEach(function(c){ot[c]=(ot[c]||0)+a[c]})}});
  var mx=Math.max.apply(null,Object.keys(ot).map(function(c){return ot[c]/tI*100})),a0=A[0],a1=A[n-1],ap=A.filter(function(a){return a.y===2024})[0];
  $('t-sc1').textContent='Dal 2005 Milano ha un centro in '+icN(tM/tI*100,0)+' studi clinici italiani su 100 e Roma in '+icN(tR/tI*100,0)+'; nessun’altra città arriva a '+icN(Math.ceil(mx/5)*5,0);
  $('nt-sc1').textContent='In tutto gli studi italiani con almeno un centro a Milano sono '+icN(SC.milano,0)+' (il '+icN(SC.milano/SC.italia*100,0)+'%): a Roma '+icN(SC.roma,0)+', a Napoli '+icN(SC.citta_tot[2].n,0)+', a Bologna '+icN(SC.citta_tot[3].n,0)+'. Nel '+ap.y+' gli studi iniziati con un centro a Milano sono stati '+icN(ap.Milano,0)+' su '+icN(ap.it,0)+'; nel '+a0.y+' erano '+icN(a0.Milano,0)+' su '+icN(a0.it,0)+', e le quote dei primi anni oscillano di più perché gli studi erano pochi. Il 2025 può crescere ancora: gli studi si registrano anche dopo l’inizio.';
}
function scStrutture(){
  var box=$('ch-sc2'),W=width('ch-sc2'),R=SC.strutture.filter(function(o){return!o.fuori}).slice(0,12),rh=37,x1=W-50,H=R.length*rh+4,s=icSv(W,H),max=R[0].studi;
  R.forEach(function(o,i){var y=i*rh+2,w=Math.max(2,x1*o.studi/max),nm=SCN[o.n]||o.n;
    s+=icTx(0,y+13,esc(nm),{c:'b'})+icRect(0,y+19,w,13,o.t==='P'?C.m4:C.ora)+icTx(w+6,y+30,icN(o.studi,0),{c:'b'});
    s+=icRect(0,y,W,rh,'transparent',icTip('<b>'+esc(o.n)+'</b> ('+(o.t==='P'?'pubblica':'privata')+')<br>'+icN(o.studi,0)+' studi con un centro qui<br>'+icN(o.dal2015,0)+' iniziati dal 2015'))});
  box.innerHTML=s+'</svg>';
  var I=SC.strutture_info,mi=SC.milano,Hu=SC.strutture.filter(function(o){return o.n==='Humanitas'})[0];
  $('t-sc2').textContent=R[0].n+' ha un centro in '+icN(R[0].studi,0)+' studi clinici, il '+SCN[R[1].n]+' in '+icN(R[1].studi,0)+', l’'+SCN[R[2].n]+' in '+icN(R[2].studi,0);
  $('nt-sc2').textContent='Per '+icN(I.solo_anonimi,0)+' studi con un centro a Milano ('+icN(I.solo_anonimi/mi*100,0)+'%) l’ospedale non è indicato: le aziende scrivono solo «sede dello studio», senza il nome. Non sono nel grafico.';
  $('pp-sc2').textContent='Humanitas ha sede a Rozzano e il Policlinico San Donato a San Donato Milanese: sono fuori dal comune, anche se alcuni studi li registrano come «Milano». Non sono nel grafico. I centri scritti «Rozzano» (in quasi tutti i casi Humanitas) sono in '+icN(SC.limiti.rozzano,0)+' studi, quelli scritti «San Donato» in '+icN(SC.limiti.san_donato,0)+'. Altri '+icN(I.altro,0)+' studi hanno a Milano solo strutture più piccole o con nomi che non abbiamo potuto unire, come nomi di medici o di piccoli centri.';
}
function scGruppi(){
  var box=$('ch-sc3'),W=width('ch-sc3'),G=SC.gruppi,med=SC.quota_media,Mal=G.filter(function(g){return g.tipo==='malattia'}).sort(function(a,b){return b.q-a.q}),Fas=G.filter(function(g){return g.tipo==='fase'});
  var nm=function(g){return SCG[g.nome]||g.nome},lw=Math.ceil(Math.max.apply(null,G.map(function(g){return icTw(nm(g),13)})))+6,x0=lw+6,x1=W-40,lo=20,hi=64,rh=25,hh=30,top=22;
  var H=top+hh+Mal.length*rh+hh+Fas.length*rh+34,s=icSv(W,H),X=function(v){return x0+(v-lo)/(hi-lo)*(x1-x0)},y=top,rows=[];
  function blocco(tit,arr){s+=icTx(0,y+18,tit,{c:'b',st:'font-size:13px'});y+=hh;arr.forEach(function(g){rows.push([g,y+rh/2]);y+=rh})}
  blocco('Per malattia',Mal);blocco('Per fase dello studio',Fas);
  var yb=y+2;
  for(var v=20;v<=60;v+=10)s+=icLn(X(v),top+hh-6,X(v),yb,IC.grid,1)+icTx(X(v),yb+16,v+'%',{a:'middle',c:'m'});
  s+=icLn(X(med),top-6,X(med),yb,IC.ink,1.2,' stroke-dasharray="4 3"')+icTx(X(med)+4,top-8,'media: '+icN(med,0)+'%',{c:'b',st:'font-size:12px'});
  rows.forEach(function(r){var g=r[0],cy=r[1],alto=g.q>=med,col=alto?'#1d64a8':'#8fbbe3';
    s+=icTx(0,cy+4.5,esc(nm(g)),{c:'b',st:'font-weight:600'})+icLn(X(med),cy,X(g.q),cy,col,2.5)+icDot(X(g.q),cy,6,col,alto?' stroke="#fff" stroke-width="1"':' stroke="#4f93cf" stroke-width="1.2"')+icTx(X(g.q)+(alto?10:-10),cy+4.5,icN(g.q,0)+'%',{a:alto?'start':'end',c:'b',st:ICH});
    s+=icRect(0,cy-rh/2,W,rh,'transparent',icTip('<b>'+esc(g.nome)+'</b><br>'+icN(g.it,0)+' studi italiani, '+icN(g.mi,0)+' con un centro a Milano ('+icN(g.q,1)+'%)'))});
  box.innerHTML=s+'</svg>';
  var tum=Mal.filter(function(g){return g.k==='Neoplasms'})[0],f3=Fas.filter(function(g){return g.k==='F3'})[0],men=Mal[Mal.length-1];
  $('t-sc3').textContent='Milano è in '+icN(tum.q,0)+' studi italiani su 100 sui tumori e in '+icN(f3.q,0)+' su 100 di fase 3, ma solo in '+icN(men.q,0)+' su 100 sui '+men.nome.toLowerCase();
  $('s-sc3').textContent='Su 100 studi italiani di ogni gruppo, in quanti c’è almeno un centro a Milano. La linea tratteggiata è la media di tutti gli studi: '+icN(med,0)+' su 100. L’asse parte da 20.';
  var f1=Fas.filter(function(g){return g.k==='F1'})[0],f4=Fas.filter(function(g){return g.k==='F4'})[0],na=Fas.filter(function(g){return g.k==='NA'})[0];
  $('nt-sc3').textContent='La fase dice a che punto è il farmaco: la 1 prova la sicurezza su pochi volontari, la 2 l’effetto, la 3 lo confronta con le cure già in uso su molte persone, la 4 lo segue dopo l’approvazione. Milano pesa di più nelle fasi 1, 2 e 3 ('+icN(f1.q,0)+', '+icN(Fas[1].q,0)+' e '+icN(f3.q,0)+' su 100), meno nella 4 ('+icN(f4.q,0)+') e negli studi non sui farmaci ('+icN(na.q,0)+'): osservazioni, esami, interventi e altro.';
}
function scPagano(){
  var box=$('ch-sc4'),W=width('ch-sc4'),P=SC.pagano,lw=Math.ceil(icTw('2020-2025',13,true))+6,x0=lw+10,x1=W-34,rh=46,top=6,H=top+P.length*rh+34,s=icSv(W,H),X=function(v){return x0+v/100*(x1-x0)};
  for(var v=0;v<=100;v+=25)s+=icLn(X(v),top,X(v),top+P.length*rh,v?IC.grid:IC.axis,1)+icTx(X(v),top+P.length*rh+16,v+'%',{a:v===0?'start':v===100?'end':'middle',c:'m'});
  P.forEach(function(p,i){var cy=top+i*rh+rh/2,a=p.mi.ind/p.mi.n*100,b=p.re.ind/p.re.n*100,hi=Math.max(a,b),lo=Math.min(a,b);
    s+=icTx(0,cy+4.5,p.p,{c:'b'})+icLn(X(lo),cy,X(hi),cy,'#cfd3da',5);
    var pa=a>=b;
    s+=icDot(X(b),cy,6.5,IC.ink2,' stroke="#fff" stroke-width="1.2"')+icDot(X(a),cy,7.5,IC.mi,' stroke="#fff" stroke-width="1.2"');
    s+=icTx(X(a)+(pa?12:-12),cy+4.5,icN(a,0)+'%',{a:pa?'start':'end',c:'b',st:'fill:'+IC.mi+';'+ICH})+icTx(X(b)+(pa?-11:11),cy+4.5,icN(b,0)+'%',{a:pa?'end':'start',c:'b',st:'fill:'+IC.ink2+';'+ICH});
    s+=icRect(0,cy-rh/2,W,rh,'transparent',icTip('<b>Studi iniziati nel '+p.p+'</b><br>Con un centro a Milano: '+icN(p.mi.n,0)+', di cui '+icN(p.mi.ind,0)+' di aziende<br>Senza centri a Milano: '+icN(p.re.n,0)+', di cui '+icN(p.re.ind,0)+' di aziende'))});
  box.innerHTML=s+'</svg>';
  var u=P[P.length-1],p0=P[0],a1=u.mi.ind/u.mi.n*100,b1=u.re.ind/u.re.n*100,b0=p0.re.ind/p0.re.n*100,cm=SC.classi.milano,ind=cm.INDUSTRY,altri=SC.milano-ind;
  $('t-sc4').textContent='Gli studi con un centro a Milano sono promossi da un’azienda nel '+icN(a1,0)+'% dei casi ('+u.p+'); quelli senza Milano nel '+icN(b1,0)+'% (erano il '+icN(b0,0)+'% nel '+p0.p+')';
  var top6=SC.promotori.slice(0,6).map(function(o){return esc(o.n)+' ('+icN(o.studi,0)+')'}).join(', ');
  $('nt-sc4').innerHTML='In tutto, degli '+icN(SC.milano,0)+' studi con un centro a Milano, '+icN(ind,0)+' ('+icN(ind/SC.milano*100,0)+'%) hanno un’azienda come promotore e '+icN(altri,0)+' un ospedale, un’università o un altro ente. I promotori con più studi con un centro a Milano, come sono scritti nell’archivio: '+top6+'.';
}
