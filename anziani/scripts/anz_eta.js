/* ---------- badanti e colf: età (tavole INPS per classe di età) ---------- */
function etaS(g,ix,i){return ix.reduce(function(p,k){return p+DE.gruppi[g][DE.classi[k]][i]},0)}
function etaTot(g,i){return DE.gruppi[g].Totale[i]}
function etaQ(g,ix,i){return 100*etaS(g,ix,i)/etaTot(g,i)}
var I60=[9,10],I35=[0,1,2,3],I3549=[4,5,6],I5059=[7,8];
function badEta(){
  var cl=DE.classi,n=cl.length,k=DE.anni.length-1,box=$('ch-badanti-eta'),W=width('ch-badanti-eta');
  var rh=30,m={l:2,r:2,t:46,b:6},cw=W<420?68:84,sw=(W-m.l-m.r-cw)/2,H=m.t+m.b+n*rh,xm=15000,lab=46;
  var xL=m.l+sw,xR=m.l+sw+cw,sc=(sw-lab)/xm,bh=20,s=svgOpen(W,H);
  var t0=etaTot('totale',0),t1=etaTot('totale',k);
  s+=T(xL,16,String(DE.anni[0]),{a:'end',c:'b',st:'font-size:15px'})+T(xL,31,f0(t0)+' lavoratori',{a:'end',c:'m'});
  s+=T(xR,16,String(DE.anni[k]),{c:'b',st:'font-size:15px'})+T(xR,31,f0(t1)+' lavoratori',{c:'m'});
  for(var r=0;r<n;r++){
    var c=n-1-r,y=m.t+r*rh,v0=DE.gruppi.totale[cl[c]][0],v1=DE.gruppi.totale[cl[c]][k],hi=c>=9;
    if(hi)s+='<rect x="0" y="'+y+'" width="'+W+'" height="'+rh+'" fill="#f1eaf6"/>';
    var nome=c===0?'fino a 19':(c===n-1?'65 e oltre':cl[c]);
    var tt='<b>'+nome+' anni</b><br>'+DE.anni[0]+': '+f0(v0)+' ('+f1(100*v0/t0)+'% del totale)<br>'+DE.anni[k]+': '+f0(v1)+' ('+f1(100*v1/t1)+'% del totale)';
    s+=T((xL+xR)/2,y+rh/2+4,nome,{a:'middle',c:hi?'k':'m',st:'font-size:12px'});
    s+='<rect x="'+r1(xL-v0*sc)+'" y="'+(y+(rh-bh)/2)+'" width="'+r1(v0*sc)+'" height="'+bh+'" fill="'+C.gry+'"'+tip(tt)+'/>';
    s+='<rect x="'+r1(xR)+'" y="'+(y+(rh-bh)/2)+'" width="'+r1(v1*sc)+'" height="'+bh+'" fill="'+C.teal+'"'+tip(tt)+'/>';
    s+=T(xL-v0*sc-4,y+rh/2+4,f0(v0),{a:'end',c:'k'})+T(xR+v1*sc+4,y+rh/2+4,f0(v1),{c:'k'});
  }
  box.innerHTML=s+'</svg>';
  var o0=etaS('totale',I60,0),o1=etaS('totale',I60,k),a65=DE.gruppi.totale['65 e oltre'];
  $('t-badanti-eta').textContent='Chi fa questo lavoro invecchia: nel '+DE.anni[k]+' '+f0(etaQ('totale',I60,k))+'% dei lavoratori domestici in regola ha 60 anni o più ('+f0(o1)+' persone), nel '+DE.anni[0]+' era il '+f0(etaQ('totale',I60,0))+'% ('+f0(o0)+')';
  $('s-badanti-eta').textContent='Ogni riga è una classe di età: a sinistra i lavoratori del '+DE.anni[0]+', a destra quelli del '+DE.anni[k]+'. Le due righe colorate in alto sono i 60 anni o più; chi ha 65 anni o più è passato da '+f0(a65[0])+' a '+f0(a65[k])+'. Tocca una barra per i numeri.';
}
function badFasce(){
  var A=DE.anni,n=A.length-1,box=$('ch-badanti-fasce'),W=width('ch-badanti-fasce'),H=330,m={l:46,r:72,t:40,b:30},pw=W-m.l-m.r,ph=H-m.t-m.b,hi=40000;
  function X(i){return m.l+i/n*pw}function Y(v){return m.t+ph-v/hi*ph}
  var S=[
    {k:'3549',nome:'35-49',ix:I3549,col:'#b5bac3',tx:'#5f6673',w:2.6,dir:-1},
    {k:'5059',nome:'50-59',ix:I5059,col:'#8a919b',tx:'#5f6673',w:2.6,dir:1},
    {k:'35',nome:'fino a 34',ix:I35,col:C.teal,tx:'#00716C',w:3.8,dir:-1},
    {k:'60',nome:'60 e più',ix:I60,col:C.m5,tx:C.m5,w:3.8,dir:1}];
  S.forEach(function(g){g.v=A.map(function(a,i){return etaS('totale',g.ix,i)})});
  var s=svgOpen(W,H);
  [0,10000,20000,30000,40000].forEach(function(v){s+=L(m.l,Y(v),m.l+pw,Y(v),C.grid)+T(m.l-6,Y(v)+4,f0(v),{a:'end',c:'m'})});
  A.forEach(function(a,i){if(i===0||a===2019||a===2022||a===2025)s+=L(X(i),Y(0),X(i),Y(0)+5,C.axis)+T(X(i),H-10,a,{a:i===0?'start':i===n?'end':'middle',c:'m'})});
  var i20=A.indexOf(2020);
  s+=L(X(i20),m.t-8,X(i20),Y(0),C.ink,1.2,' stroke-dasharray="3 4"');
  s+='<circle cx="'+r1(X(i20))+'" cy="'+r1(m.t-18)+'" r="9" fill="#0b0d12"/>'+T(X(i20),m.t-14,'1',{a:'middle',c:'w'});
  S.forEach(function(g){
    var d='';g.v.forEach(function(v,i){d+=(i?'L':'M')+r1(X(i))+' '+r1(Y(v))});
    s+='<path d="'+d+'" fill="none" stroke="'+g.col+'" stroke-width="'+g.w+'" stroke-linejoin="round" stroke-linecap="round"/>';
    g.v.forEach(function(v,i){s+='<circle cx="'+r1(X(i))+'" cy="'+r1(Y(v))+'" r="'+(i===0||i===n?5:3.6)+'" fill="'+g.col+'" stroke="#fff" stroke-width="1.5"'+tip('<b>'+A[i]+'</b><br>'+g.nome+' anni: '+f0(v)+' ('+f1(100*v/etaTot('totale',i))+'% del totale)')+'/>'});
    s+=T(X(0),Y(g.v[0])+(g.dir<0?-10:18),f0(g.v[0]),{c:'k',st:'font-size:13px;fill:'+g.tx});
  });
  /* etichette di fine riga: nome e valore, distanziate */
  var E=S.map(function(g){return {g:g,y:Y(g.v[n])}}).sort(function(a,b){return a.y-b.y}),gap=29;
  for(var j=1;j<E.length;j++)if(E[j].y-E[j-1].y<gap)E[j].y=E[j-1].y+gap;
  var over=E[E.length-1].y-(m.t+ph);if(over>0)E.forEach(function(e){e.y-=over});
  E.forEach(function(e){s+=T(X(n)+9,e.y-2,e.g.nome,{c:'k',st:'font-size:12px;fill:'+e.g.tx})+T(X(n)+9,e.y+11,f0(e.g.v[n]),{c:'k',st:'font-size:13px;fill:'+e.g.tx})});
  box.innerHTML=s+'</svg>';
  var y0=S[2].v[0],o0=S[3].v[0],cross=-1;
  for(var i=0;i<=n;i++)if(S[2].v[i]>=S[3].v[i])cross=i+1;
  $('t-badanti-fasce').textContent='Nel '+A[0]+' i lavoratori fino a 34 anni erano più di quelli con 60 anni o più ('+f0(y0)+' contro '+f0(o0)+'); dal '+A[cross]+' è sempre il contrario, e nel '+A[n]+' sono '+f0(S[2].v[n])+' contro '+f0(S[3].v[n]);
  var T0=etaTot('totale',3),T1=etaTot('totale',4),g3=S[2].v[3],g4=S[2].v[4],s3=etaS('stranieri',I35,3),s4=etaS('stranieri',I35,4);
  $('n-badanti-fasce').innerHTML='Nel 2020 i lavoratori domestici in regola salgono di '+f0(T1-T0)+' (da '+f0(T0)+' a '+f0(T1)+') e crescono soprattutto i più giovani: quelli fino a 34 anni passano da '+f0(g3)+' a '+f0(g4)+', e i soli stranieri di quella età da '+f0(s3)+' a '+f0(s4)+'. Nello stesso anno c’è stata la procedura di emersione dei rapporti di lavoro irregolari prevista dal decreto-legge 34/2020 (domande dal 1° giugno al 15 agosto 2020), che può spiegarne una parte. Questi dati però non dicono quanti dei nuovi rapporti vengano da lì.';
}
function badGruppi(){
  var A=DE.anni,k=A.length-1,box=$('ch-badanti-gruppi'),W=width('ch-badanti-gruppi');
  var rows=[['Tutti','totale'],['Italiani','italiani'],['Stranieri','stranieri'],['Badanti','badanti'],['Colf e altri','colf']].map(function(r){
    return {n:r[0],g:r[1],a:etaQ(r[1],I60,0),b:etaQ(r[1],I60,k),t:etaTot(r[1],k),t0:etaTot(r[1],0)}});
  var rh=52,m={l:2,r:16,t:8,b:30},lw=Math.min(104,Math.floor(W*0.3)),xm=40,H=m.t+m.b+rows.length*rh,pw=W-m.l-lw-m.r;
  function X(v){return m.l+lw+v/xm*pw}
  var s=svgOpen(W,H);
  [0,10,20,30,40].forEach(function(v){s+=L(X(v),m.t,X(v),m.t+rows.length*rh,C.grid)+T(X(v),H-10,v+'%',{a:'middle',c:'m'})});
  rows.forEach(function(r,i){
    var y=m.t+i*rh+rh/2,all=r.g==='totale';
    s+=T(m.l,y-1,r.n,{c:'k',st:'font-size:13px'})+T(m.l,y+13,f0(r.t)+' nel '+A[k],{c:'m',st:'font-size:12px'});
    s+=L(X(r.a),y,X(r.b),y,all?C.ink:'#c3c8d0',all?4:3);
    var t=tip('<b>'+r.n+'</b><br>Con 60 anni o più nel '+A[0]+': '+f1(r.a)+'% ('+f0(r.t0)+' lavoratori in tutto)<br>Con 60 anni o più nel '+A[k]+': '+f1(r.b)+'% ('+f0(r.t)+' lavoratori in tutto)');
    s+='<circle cx="'+r1(X(r.a))+'" cy="'+r1(y)+'" r="7" fill="'+C.gry+'" stroke="#fff" stroke-width="2"'+t+'/>';
    s+='<circle cx="'+r1(X(r.b))+'" cy="'+r1(y)+'" r="7" fill="'+C.m5+'" stroke="#fff" stroke-width="2"'+t+'/>';
    s+=T(X(r.a)-11,y+4,f1(r.a)+'%',{a:'end',c:'k',st:'font-size:13px;fill:#5f6673'})+T(X(r.b)+11,y+4,f1(r.b)+'%',{c:'k',st:'font-size:13px;fill:'+C.m5});
    s+=T((X(r.a)+X(r.b))/2,y-12,'+'+f1(r.b-r.a)+' punti',{a:'middle',c:'m',st:'font-size:12px'});
  });
  box.innerHTML=s+'</svg>';
  var I=rows[1],S=rows[2];
  $('t-badanti-gruppi').textContent='In ogni gruppo cresce la quota di lavoratori con 60 anni o più: tra gli stranieri dal '+f1(S.a)+'% al '+f1(S.b)+'%, tra gli italiani dal '+f1(I.a)+'% al '+f1(I.b)+'%';
}
