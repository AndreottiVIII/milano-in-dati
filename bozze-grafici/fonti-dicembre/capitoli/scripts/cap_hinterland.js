/* ---------- sei mappe in un solo blu, con la fila dei comuni sotto ---------- */
var ORD=['str','red','cd22','o65','cr','q'],SS=[];
function qcuts(vals){var s=vals.slice().sort(function(a,b){return a-b}),n=s.length;return [.25,.5,.75].map(function(p){return s[Math.floor(n*p)]})}
function mappe(){
  var W=300,H=GEO.H,h='';SS=[];
  ORD.forEach(function(k){
    var d=IND.filter(function(x){return x.k===k})[0],vals=HINT.map(function(c){return c[k]}).filter(function(v){return v!=null}),n=vals.length;
    d.cut=qcuts(vals);
    function cls(v){return v<d.cut[0]?0:v<d.cut[1]?1:v<d.cut[2]?2:3}
    d.cls=cls;
    var mv=MI[k],sotto=mv==null?0:vals.filter(function(v){return v<mv}).length,sopra=mv==null?0:vals.filter(function(v){return v>mv}).length;
    d.conti={n:n,sotto:sotto,sopra:sopra};
    var s='<svg viewBox="0 0 '+W+' '+H+'" role="img" aria-label="Mappa dei comuni colorata per: '+d.tit+'">',sM='';
    GEO.features.forEach(function(f){var c=BY[f.properties.i];if(!c)return;var isM=c.g==='MILANO',v=c[k],fill=isM?C.mi:(v==null?'#e6e8ec':RB[cls(v)]);
      var t='<b>'+esc(c.nome)+'</b><br>'+(v==null?(isM?'Milano':'dato non disponibile'):d.tit+': '+d.fmt(v))+'<br>'+f0(c.pop)+' abitanti'+(c.ins&&k==='cd22'?'<br>voto insieme a Bollate':'');
      var el='<path d="'+PD[c.cod]+'" fill="'+fill+'" stroke="#fff" stroke-width="'+(isM?1.2:0.5)+'" data-c="'+c.cod+'"'+tip(t)+'/>';
      if(isM)sM=el;else s+=el});
    s+=sM+'<path class="hi" data-k="'+k+'" d="" fill="none" stroke="#0b0d12" stroke-width="2.4" stroke-linejoin="round" style="pointer-events:none"/></svg>';
    var pos;
    if(mv==null)pos='Milano non ha un valore';
    else{var alto=sopra<=sotto,m=alto?sotto:sopra;pos=(alto?'Sopra ':'Sotto ')+(m===n?'tutti i '+n+' comuni':m+' comuni su '+n)}
    var mn=Math.min.apply(null,vals),mx=Math.max.apply(null,vals);
    d.rng=k==='q'?f0(mn)+' – '+f0(mx)+' su 100':d.fmt(mn)+' – '+d.fmt(mx);
    h+='<div class="mp" id="'+d.id+'"><h4>'+d.tit+'</h4><p class="ms">'+d.sub+'</p>'+s+
      '<svg class="strip" id="sp-'+k+'" width="100%" height="48" role="img" aria-label="Fila dei '+n+' comuni dal valore più basso al più alto: '+d.tit+'. '+pos+'."></svg>'+
      '<p class="mn">'+pos+'<br><span>da '+d.rng+'</span></p></div>';
    SS.push({d:d,vals:vals});
  });
  $('mapgrid').innerHTML=h;
  HI=[].slice.call(document.querySelectorAll('#mapgrid path.hi'));
  var cs=IND.filter(function(x){return x.k==='str'})[0].conti,cr=IND.filter(function(x){return x.k==='red'})[0].conti,cd=IND.filter(function(x){return x.k==='cd22'})[0].conti;
  $('t-mappe').textContent='Tra i '+HINT.length+' comuni intorno, Milano ha più stranieri di '+cs.sotto+', più reddito di '+cr.sotto+' e meno voti a destra di '+(cd.sopra===cd.n?'tutti':cd.sopra);
  strisce();
}
function strisce(){
  if(!SS.length)return;
  SS.forEach(function(o){
    var d=o.d,k=d.k,st=$('sp-'+k);if(!st)return;
    var bw=Math.max(120,Math.floor(st.parentNode.clientWidth)),mn=Math.min.apply(null,o.vals),mx=Math.max.apply(null,o.vals);
    function X(v){return 2+(v-mn)/(mx-mn)*(bw-4)}
    var s='';
    o.vals.forEach(function(v){s+='<line x1="'+r1(X(v))+'" x2="'+r1(X(v))+'" y1="8" y2="22" stroke="'+RB[d.cls(v)]+'" stroke-width="1.5"/>'});
    if(SEL&&SEL.g!=='MILANO'&&SEL[k]!=null)s+='<line x1="'+r1(X(SEL[k]))+'" x2="'+r1(X(SEL[k]))+'" y1="4" y2="26" stroke="'+C.ink+'" stroke-width="2.6"/>';
    var mv=MI[k];
    if(mv!=null){
      var xm=X(Math.max(mn,Math.min(mx,mv))),lab='Milano '+d.fmt(mv),left=xm<bw/2;
      s+='<line x1="'+r1(xm)+'" x2="'+r1(xm)+'" y1="2" y2="28" stroke="'+C.mi+'" stroke-width="3.2"/>';
      var tx=left?Math.max(1,xm-4):Math.min(bw-1,xm+4);
      s+='<text x="'+r1(tx)+'" y="44" text-anchor="'+(left?'start':'end')+'">'+esc(lab)+'</text>';
    }
    st.setAttribute('viewBox','0 0 '+bw+' 48');st.innerHTML=s;
  });
}
