/* ---------- capitolo nuovo: l'affitto sul calendario ---------- */
var CL={anno:2024,a:0,s:0};
var CLB='#4f93cf',CLX='#0b3a6f';
function clTxt(x){var r=Math.round(x*2)/2,n=Math.floor(r);return r%1?(n?n+' giorni e mezzo':'mezza giornata'):n+(n===1?' giorno':' giorni')}
function clNum(v){
  v=String(v).trim().replace(/\s|€/g,'');if(!v)return 0;
  if(/^\d{1,3}(\.\d{3})+(,\d+)?$/.test(v))v=v.replace(/\./g,'').replace(',','.');else v=v.replace(',','.');
  var x=parseFloat(v);return isFinite(x)&&x>0?x:0;
}
function clCella(i,a,b){
  var fa=Math.max(0,Math.min(1,a-i)),fb=Math.max(0,Math.min(1,b-i)),ba=Math.min(fa,fb),ex=Math.max(0,fa-fb),p1=ba*100,p2=(ba+ex)*100;
  var bg=p2<=0?'#fff':'linear-gradient(90deg,'+CLB+' 0 '+r1(p1)+'%,'+CLX+' '+r1(p1)+'% '+r1(p2)+'%,#fff '+r1(p2)+'% 100%)';
  var col=ex>ba?'#fff':'var(--ink)';
  return '<span class="d" style="background:'+bg+';color:'+col+'">'+(i+1)+'</span>';
}
function clCal(tit,a,b,vuoto){
  var h='<p class="clt">'+tit+'</p><div class="clg'+(vuoto?' vuoto':'')+'" role="img" aria-label="'+(vuoto?'Calendario vuoto: scrivi affitto e stipendio':'Calendario di 22 giorni di lavoro: '+fd(a,1)+' servono per l’affitto')+'">';
  ['L','M','M','G','V'].forEach(function(w){h+='<span class="w" aria-hidden="true">'+w+'</span>'});
  for(var i=0;i<22;i++)h+=clCella(i,vuoto?0:a,b);
  return h+'</div>';
}
function cal(){
  var A=D.affitto_lavoro,r=A.filter(function(x){return x.anno===CL.anno})[0],ref=A.reduce(function(m,x){return x.ore<m.ore?x:m},A[0]);
  var ga=r.ore/8,gr=ref.ore/8,ha=CL.a>0&&CL.s>0,gb=ha?Math.min(22,CL.a/CL.s*173/8):0,gbRaw=ha?CL.a/CL.s*173/8:0;
  $('cl-a').innerHTML=clCal('Milanese tipo, '+r.anno,ga,gr,false)+'<p class="cln"><b>'+fd(ga,1)+'</b> giorni</p><p class="clc">confronto: '+ref.anno+', '+fd(gr,1)+' giorni</p>';
  $('cl-b').innerHTML=clCal('Tu',gb,ga,!ha)+(ha?'<p class="cln"><b>'+fd(gbRaw,1)+'</b> giorni</p><p class="clc">confronto: il milanese tipo, '+r.anno+'</p>':'<p class="clc clm">Scrivi qui sotto il tuo affitto e il tuo stipendio: i giorni colorati compaiono qui.</p>');
  $('cl-yv').textContent=CL.anno;
  var t='<b>'+r.anno+': '+clTxt(ga)+' di lavoro</b> per un mese d’affitto. Affitto di 60 m²: '+f0(r.affitto)+' €; reddito di mezzo: '+f0(r.reddito)+' € al mese; l’affitto ne prende il '+fd(r.quota,1)+'%.';
  var p0=A[0],g0=p0.ore/8;
  if(r.anno!==ref.anno)t+=' Nel '+ref.anno+', l’anno più leggero, erano '+fd(gr,1)+' giorni: '+fd(ga-gr,1)+' in più.';
  if(r.anno!==p0.anno&&p0.anno!==ref.anno)t+=' Nel '+p0.anno+', il primo anno della serie, erano '+fd(g0,1)+' giorni: '+(ga>=g0?fd(ga-g0,1)+' in più.':fd(g0-ga,1)+' in meno.');
  if(ha){
    var d=gbRaw-ga;
    t+='<p><b>'+(gbRaw>22?'Con i tuoi numeri: tutto il mese, e non basta':'Con i tuoi numeri: '+fd(gbRaw,1)+' giorni')+'</b>, il '+fd(CL.a/CL.s*100,0)+'% dello stipendio. '+(gbRaw>22?'Servirebbero '+fd(gbRaw,1)+' giorni e il mese ne ha 22. ':'')+(Math.abs(d)<0.05?'Come il milanese tipo.':fd(Math.abs(d),1)+' giorni '+(d>0?'in più':'in meno')+' del milanese tipo del '+r.anno+'.')+'</p>';
  }
  $('cl-ris').innerHTML=t;
}
function calInit(){
  var A=D.affitto_lavoro,z=last(A),ref=A.reduce(function(m,x){return x.ore<m.ore?x:m},A[0]);
  CL.anno=z.anno;
  var mx=A.reduce(function(m,x){return x.ore>m.ore?x:m},A[0]);
  $('t-cal').textContent='Un mese d’affitto costa al milanese tipo '+clTxt(z.ore/8)+' di lavoro'+(mx===z?': il massimo dal '+A[0].anno:'')+'. Nel '+ref.anno+' erano '+clTxt(ref.ore/8).replace(/ giorni$/,'');
  $('nt-cal').innerHTML='Il milanese tipo è chi sta a metà classifica dei redditi dichiarati, prima delle tasse: se scrivi il tuo stipendio netto, i giorni escono più di quelli del confronto, perché l’affitto pesa di più su quello che arriva sul conto. Per un confronto giusto scrivi lo stipendio lordo.';
  var rg=$('cl-rg');rg.min=A[0].anno;rg.max=z.anno;rg.value=z.anno;
  function leggi(){CL.a=clNum($('cl-af').value);CL.s=clNum($('cl-st').value);cal()}
  rg.addEventListener('input',function(){CL.anno=+this.value;cal()});
  ['cl-af','cl-st'].forEach(function(i){$(i).addEventListener('input',leggi);$(i).addEventListener('change',leggi)});
  cal();
}
