/* ---------- 1. Italia e frecce: quanto pesa Milano ---------- */
var PESI_FOCUS=false;
function pesi(){
  var P0=D.pesi['2000'],P8=D.pesi['2008'],P3=D.pesi['2023'];
  var R=[{k:'abitanti',n:'Abitanti',a:P0.abitanti,m:P8.abitanti,b:P3.abitanti,chip:'#fde9d6'},
         {k:'occupati',n:'Occupati',a:P0.occupati,m:P8.occupati,b:P3.occupati,chip:'#fbc69b'},
         {k:'pil',n:'PIL',a:P0.pil,m:P8.pil,b:P3.pil,chip:C.ora}];
  R.forEach(function(d){d.x=d.b/P3.abitanti});
  var W=width('ch-pesi'),l=6,r=W<500?64:90,rh=76,top=8,H=top+R.length*rh+24,BL='#1d64a8';
  function X(v){return l+v/12*(W-l-r)}
  var s=svgOpen(W,H);
  s+='<defs><marker id="fr" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="5" markerHeight="5" orient="auto"><path d="M0 0L10 5L0 10z" fill="'+BL+'"/></marker></defs>';
  [0,3,6,9,12].forEach(function(v){s+=L(X(v),top,X(v),H-20,C.grid,1)+T(X(v),H-5,v+'%',{a:v?'middle':'start',c:'m'})});
  s+=T(W,top+12,'rispetto',{a:'end',c:'m'})+T(W,top+26,'agli abitanti',{a:'end',c:'m'});
  R.forEach(function(d,i){var y=top+i*rh+52,pil=d.k==='pil';
    var rr=[f1(d.b)+'% (2023)',f1(d.m)+'% (2008)',f1(d.a)+'% (2000)','×'+f1(d.x)+' rispetto agli abitanti, nel 2023'];
    if(pil)rr.push('Tra 2007 e 2008 il PIL fa un salto, probabile cambio di calcolo: il tratto 2000-2008 non è un confronto sicuro (nota 1)');
    s+='<g tabindex="0" role="img" aria-label="'+esc(d.n+': quota di Milano sull’Italia, '+rr.join(', '))+'"'+tip('<b>'+d.n+': quota di Milano sull’Italia</b><br>'+rr.join('<br>'))+'>';
    s+=T(0,y-26,d.n,{c:'b',st:'font-size:15px'});
    s+='<line x1="'+r1(X(0))+'" x2="'+r1(X(d.b))+'" y1="'+y+'" y2="'+y+'" stroke="#cfe2f3" stroke-width="10" stroke-linecap="round"/>';
    if(pil){
      s+=L(X(d.a)+6,y,X(d.m)-2,y,C.mut,2,' stroke-dasharray="3 3"');
      s+='<circle cx="'+r1((X(d.a)+X(d.m))/2)+'" cy="'+(y-16)+'" r="9" fill="#0b0d12"/>'+T((X(d.a)+X(d.m))/2,y-12,'1',{a:'middle',c:'w'});
      s+=L(X(d.m),y,X(d.b)-8,y,BL,2.5,' marker-end="url(#fr)"');
    }else if(X(d.b)-X(d.a)>16){
      s+=L(X(d.a)+6,y,X(d.b)-8,y,BL,2.5,' marker-end="url(#fr)"');
    }
    s+='<circle cx="'+r1(X(d.a))+'" cy="'+y+'" r="5" fill="#fff" stroke="#0b0d12" stroke-width="1.5"/>';
    s+=L(X(d.m),y-9,X(d.m),y+9,'#0b0d12',2);
    s+='<circle cx="'+r1(X(d.b))+'" cy="'+y+'" r="7.5" fill="'+C.mi+'" stroke="#fff" stroke-width="2"/>';
    s+=T(X(d.b),y-14,f1(d.b)+'%',{a:'middle',c:'b',st:'font-size:16px'});
    s+=T(X(d.a),y+22,f1(d.a),{a:'middle',c:'m'});
    s+='<rect x="'+(W-58)+'" y="'+(y-14)+'" width="58" height="32" rx="3" fill="'+d.chip+'"/>'+T(W-29,y+8,d.k==='abitanti'?'×1':'×'+f1(d.x),{a:'middle',st:'font-size:17px;font-weight:800'});
    s+='<rect x="0" y="'+(y-40)+'" width="'+W+'" height="'+(rh-6)+'" fill="transparent"/></g>'});
  $('ch-pesi').innerHTML=s+'</svg>';
  $('ch-pesi').setAttribute('aria-label','Tre righe sullo stesso asse: quota di Milano sull’Italia per abitanti, occupati e PIL, nel 2000, nel 2008 e nel 2023');
  if(!PESI_FOCUS){PESI_FOCUS=true;
    $('ch-pesi').addEventListener('focusin',function(e){var g=e.target.closest&&e.target.closest('[data-t]');if(!g)return;var bb=g.getBoundingClientRect();showTip({pageX:bb.left+bb.width/2+window.scrollX,pageY:bb.top+window.scrollY},g)});
    $('ch-pesi').addEventListener('focusout',function(){TIP.style.display='none'})}
  $('lg-pesi').innerHTML='<span><i class="dot" style="background:#fff;border:1.5px solid #0b0d12;width:11px;height:11px"></i>2000</span><span><i style="background:#0b0d12;width:2px;height:12px;border-radius:0"></i>2008</span><span><i class="dot" style="background:'+C.mi+'"></i>Milano, 2023</span><span><i class="ln" style="background:'+BL+'"></i>la freccia va verso il 2023</span>';
  $('t-pesi').textContent='Milano ha '+il(f1(P3.abitanti))+f1(P3.abitanti)+'% degli abitanti d’Italia, ma '+il(f1(P3.occupati))+f1(P3.occupati)+'% degli occupati e '+il(f1(P3.pil))+f1(P3.pil)+'% del PIL';
  $('nn-pesi').innerHTML='Ogni occupato di Milano produce '+f0(D.per_occupato.milano/1000)+' mila euro di valore aggiunto all’anno, contro '+f0(D.per_occupato.italia/1000)+' mila in Italia ('+sg0(100*(D.per_occupato.milano/D.per_occupato.italia-1))+'%). Dal 2008 al 2023 la quota del PIL sale di '+f1(P3.pil-P8.pil)+' punti ('+f1(P8.pil)+'% → '+f1(P3.pil)+'%), quella degli abitanti di '+f1(P3.abitanti-P8.abitanti)+' ('+f1(P8.abitanti)+'% → '+f1(P3.abitanti)+'%). <b>①</b> Nel PIL, fra 2007 e 2008, la quota fa un salto ('+f1(D.quota.quota[7])+'% → '+f1(D.quota.quota[8])+'%): probabile cambio di calcolo, perciò il tratteggio non va letto come una crescita.';
  $('pp-pesi').textContent='La nota 1 del grafico sulla quota spiega il salto del PIL nel 2008. Gli occupati sono contati dove si lavora, non dove si abita: molti vengono da fuori. «Milano» è la città metropolitana (la provincia), non il solo Comune.';
  $('tab-pesi').innerHTML='<thead><tr><th>Quota sull’Italia</th><th>2000</th><th>2008</th><th>2023</th><th>2023 rispetto agli abitanti</th></tr></thead><tbody>'+R.map(function(d){return '<tr><td>'+d.n+'</td><td>'+f1(d.a)+'%</td><td>'+f1(d.m)+'%</td><td>'+f1(d.b)+'%</td><td>×'+f1(d.x)+'</td></tr>'}).join('')+'</tbody>';
}
