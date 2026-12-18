/* ---------- il tuo anno sulla curva: abitanti (sopra) e nati (sotto), stesso asse degli anni ---------- */
var YA={w:0,box:null,g:null,cur:null};
function abitanti(){
  var box=$('ch-abitanti'),W=width('ch-abitanti'),l=44,r=12,t=26,ph=150,gap=40,nh=110,b=22,H=t+ph+gap+nh+b,A1=Y1+1,y2=t+ph+gap;
  function X(a){return l+(a-Y0)/(A1-Y0)*(W-l-r)}
  function Yp(v){return t+(1-v/1.8e6)*ph}
  function Yn(v){return y2+(1-v/30000)*nh}
  var iP=0,iR=0;D.pop.forEach(function(v,i){if(v>D.pop[iP])iP=i});D.nati.forEach(function(v,i){if(v>D.nati[iR])iR=i});
  var yP=Y0+iP,yR=Y0+iR;
  if(YA.w!==W||!YA.g||!box.contains(YA.g)){
    YA.w=W;var s=svgOpen(W,H).replace(' aria-hidden="true"','');
    [0,6e5,1.2e6,1.8e6].forEach(function(v){s+=L(l,Yp(v),W-r,Yp(v),C.grid,1)+T(l-6,Yp(v)+4,v?f1(v/1e6).replace(',0','')+' mln':'0',{a:'end',c:'m'})});
    s+=T(l,t-12,'Abitanti',{c:'b'});
    var pp=D.pop.map(function(v,k){return r1(X(Y0+k))+','+r1(Yp(v))}).join(' ');
    s+='<polygon points="'+r1(X(Y0))+','+r1(Yp(0))+' '+pp+' '+r1(X(A1))+','+r1(Yp(0))+'" fill="#4f93cf" fill-opacity=".2"/>';
    s+='<polyline points="'+pp+'" fill="none" stroke="#1d64a8" stroke-width="2.6" stroke-linejoin="round"/>';
    s+='<circle cx="'+r1(X(yP))+'" cy="'+r1(Yp(D.pop[iP]))+'" r="3.5" fill="#1d64a8" stroke="#fff" stroke-width="2"/>';
    s+=T(X(yP)-8,Yp(D.pop[iP])+2,yP+', il massimo',{a:'end',c:'m h',st:'font-size:12px'});
    [0,1e4,2e4,3e4].forEach(function(v){s+=L(l,Yn(v),W-r,Yn(v),C.grid,1)+T(l-6,Yn(v)+4,v?f0(v/1000)+' mila':'0',{a:'end',c:'m'})});
    s+=T(l,y2-12,'Nati nell’anno',{c:'b'});
    var bw=Math.max(1,(W-l-r)/(A1-Y0)-.6);
    D.nati.forEach(function(v,k){s+='<rect x="'+r1(X(Y0+k)-bw/2)+'" y="'+r1(Yn(v))+'" width="'+r1(bw)+'" height="'+r1(Yn(0)-Yn(v))+'" fill="#4f93cf"/>'});
    s+='<g id="ya-r">'+T(X(yR),Yn(D.nati[iR])-6,yR+', il record',{a:'middle',c:'m h'})+'</g>';
    [1880,1920,1960,2000,2025].forEach(function(a){s+=T(X(a),H-5,a,{a:a===1880?'start':a===2025?'end':'middle',c:'m'})});
    s+='<g id="ya-g"></g>';
    s+='<rect id="ya-hit" x="'+l+'" y="'+(t-4)+'" width="'+(W-l-r)+'" height="'+(Yn(0)-t+4)+'" fill="transparent" tabindex="0" role="slider" aria-label="Anno scelto" aria-valuemin="'+Y0+'" aria-valuemax="'+Y1+'" style="touch-action:pan-y;cursor:pointer"/>';
    box.innerHTML=s+'</svg>';
    YA.g=$('ya-g');var hit=$('ya-hit');
    function daX(e){var m=hit.getBoundingClientRect();return Math.max(Y0,Math.min(Y1,Math.round(Y0+(e.clientX-m.left)/m.width*(A1-Y0))))}
    function vai(a){if(a<Y0||a>Y1||a===Y)return;var sl=$('sl');sl.value=a;sl.dispatchEvent(new Event('input',{bubbles:true}));var h2=$('ya-hit');if(h2)h2.focus({preventScroll:true})}
    hit.addEventListener('pointerdown',function(e){vai(daX(e))});
    hit.addEventListener('pointermove',function(e){if(e.pointerType==='mouse'&&e.buttons)vai(daX(e))});
    hit.addEventListener('keydown',function(e){if(e.key==='ArrowLeft'){vai(Y-1);e.preventDefault()}else if(e.key==='ArrowRight'){vai(Y+1);e.preventDefault()}});
    // tabella dei dati: una sola volta
    var tb='<thead><tr><th>Anno</th><th>Abitanti</th><th>Nati</th></tr></thead><tbody>';
    for(var k=D.pop.length-1;k>=0;k--)tb+='<tr><td>'+(Y0+k)+'</td><td>'+f0(D.pop[k])+'</td><td>'+(k<D.nati.length?f0(D.nati[k]):'–')+'</td></tr>';
    $('tab-abitanti').innerHTML=tb+'</tbody>';
  }
  // la parte che cambia con l'anno scelto: riga, pallino, colonna arancio, due numeri scritti
  var p=POP(Y),n=N(Y),x=X(Y),bw2=Math.max(4,(W-l-r)/(A1-Y0)),dx=x>W*.62?-8:8,an=x>W*.62?'end':'start',g='';
  g+='<rect x="'+r1(x-bw2/2)+'" y="'+r1(Yn(n))+'" width="'+r1(bw2)+'" height="'+r1(Yn(0)-Yn(n))+'" fill="#F58220"/>';
  g+=L(x,t-4,x,Yn(0),C.ink,1.5);
  g+='<circle cx="'+r1(x)+'" cy="'+r1(Yp(p))+'" r="5.5" fill="#F58220" stroke="#0b0d12" stroke-width="2"/>';
  g+=T(x+dx,Yp(p)+(p>1.2e6?22:-10),f0(p),{a:an,c:'b h',st:'font-size:13px'});
  g+=T(x+dx,Math.min(Yn(n)-6,Yn(0)-40),f0(n)+' nati',{a:an,c:'b h',st:'font-size:13px'});
  g+=T(x,t-8,String(Y),{a:'middle',c:'b h',st:'font-size:14px'});
  YA.g.innerHTML=g;
  var rr=$('ya-r');if(rr)rr.style.display=Math.abs(Y-yR)<12?'none':'';
  var hh=$('ya-hit');if(hh)hh.setAttribute('aria-valuenow',Y);
  var oggi=POP(A1),rec=N(yR),q=Math.round(100*n/rec),d=Math.round(100*(p/oggi-1));
  $('t-abitanti').textContent='Nel '+Y+' Milano aveva '+f0(p)+' abitanti e nacquero '+f0(n)+' bambini';
  $('nt-abitanti').innerHTML='Rispetto a oggi ('+f0(oggi)+' abitanti) Milano aveva '+(d===0?'quasi gli stessi abitanti':'il '+Math.abs(d)+'% '+(d>0?'in più':'in meno')+' di abitanti')+'. I nati del '+Y+' sono '+q+' ogni 100 dell’anno del record ('+yR+', '+f0(rec)+'); nel '+Y1+' sono stati '+f0(N(Y1))+'.';
}
