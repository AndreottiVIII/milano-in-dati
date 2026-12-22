var EU=null,CR=[['furti','Furti'],['rapine','Rapine'],['veicoli','Furti di auto e moto'],['omicidi','Omicidi volontari']];
function tasso(v){return fd(v,v<20?1:0)}
function strisce(){
  var box=$('ch-europa'),W=larg('ch-europa'),h='';
  CR.forEach(function(c){
    var k=c[0],cl=EU.reati[k],n=cl.length,i,pos=0;
    for(i=0;i<n;i++)if(cl[i][0]==='Milano'){pos=i;break}
    var mi=cl[pos][2],mx=cl[0][2]*1.012,x0=2,x1=W-3,X=function(v){return x0+v/mx*(x1-x0)},s=svgOpen(W,72);
    var passo=mx>1000?2000:mx>600?200:mx>300?100:2;
    s+=L(x0,49,x1,49,'#0b0d12',1);
    for(var t=0;t<=mx;t+=passo)s+=T(X(t),65,punti(String(t)),{c:'m',a:t===0?'start':X(t)>W-20?'end':'middle'});
    cl.forEach(function(d){if(d[1]!=='IT')s+=L(X(d[2]),25,X(d[2]),48,'#4f93cf',1.4)});
    cl.forEach(function(d){if(d[1]==='IT'&&d[0]!=='Milano')s+=L(X(d[2]),25,X(d[2]),48,'#0b3a6f',1.8)});
    s+=L(X(mi),17,X(mi),48,'#E30613',3.4);
    /* nomi: Milano, poi le province citate */
    var xm=X(mi),lm=tw('Milano',12,true),rosso={c:'b hh',st:'fill:#E30613;font-size:12px'};
    function nome(x,testo,a){s+=T(x,12,testo,{a:a,c:'hh',st:'font-size:12px'})}
    if(k==='furti'){
      s+=T(xm+3,12,'Milano',{a:'end',c:rosso.c,st:rosso.st});
      var col=cl.filter(function(d){return d[0]==='Colonia'})[0],bru=cl.filter(function(d){return d[0]==='Bruxelles'})[0];
      nome(xm+8,'Colonia','start');
      nome(Math.max(X(bru[2])-4,xm+8+tw('Colonia',12)+9),'Bruxelles','start');
      nome(x1,'Parigi','end');
    }else{
      s+=T(Math.max(x0,xm-lm/2),12,'Milano',{c:rosso.c,st:rosso.st});
      nome(x1,k==='rapine'?'Parigi e Bruxelles':cl[0][0],'end');
    }
    /* al tocco: le province di quel tratto di striscia */
    var bin={},bw=14;
    cl.forEach(function(d,j){var b=Math.floor((X(d[2])-x0)/bw);(bin[b]=bin[b]||[]).push([d,j])});
    Object.keys(bin).forEach(function(b){
      var q=bin[b].slice().sort(function(a,z){return (z[0][0]==='Milano')-(a[0][0]==='Milano')});
      var tp=q.slice(0,6).map(function(e){return (e[0][0]==='Milano'?'<b>Milano</b>':e[0][0])+': '+tasso(e[0][2])+' ('+(e[1]+1)+'ª)'}).join('<br>')+(q.length>6?'<br>e altre '+(q.length-6):'');
      s+='<rect x="'+r1(x0+b*bw)+'" y="17" width="'+bw+'" height="34" fill="transparent"'+tipa(tp)+'/>';
    });
    h+='<h4 class="sh">'+c[1]+': Milano '+(pos+1)+'ª su '+n+' <span>('+tasso(mi)+' ogni 100.000)</span></h4>'+s+'</svg>';
  });
  box.innerHTML=h;
}
carica('europa.json',function(d){
  EU=d;disegna(strisce);
  var v=d.reati.veicoli,o=d.reati.omicidi,po=0;o.forEach(function(x,i){if(x[0]==='Milano')po=i+1});
  $('nt-europa').innerHTML='Nei furti di auto e moto le prime quattro sono tutte italiane: '+v.slice(0,4).map(function(x){return x[0]}).join(', ')+'. Negli omicidi volontari Milano è in fondo: <b>'+po+'ª su '+o.length+'</b>. Parigi, Bruxelles e le città tedesche sono contate senza i comuni intorno, e i numeri spagnoli dei furti sembrano incompleti: il confronto va preso con cautela.';
  /* tabella: le prime dieci per furti e tutte le italiane */
  var m={},pos={};
  CR.forEach(function(c){d.reati[c[0]].forEach(function(x,i){(m[x[0]]=m[x[0]]||{paese:x[1]})[c[0]]=tasso(x[2])+' <small>'+(i+1)+'ª</small>'})});
  var nomi=d.reati.furti.filter(function(x,i){return i<10||x[1]==='IT'}).map(function(x){return x[0]});
  tabella('tb-europa',['Provincia','Furti','Rapine','Auto e moto','Omicidi'],nomi.map(function(n){return [n].concat(CR.map(function(c){return m[n][c[0]]||'–'}))}),
    'Ogni 100.000 abitanti nel 2023; in piccolo il posto in classifica. Le prime dieci per furti e tutte le province italiane con più di un milione di abitanti; le altre sono nel file in fondo alla pagina.');
},'ch-europa');
