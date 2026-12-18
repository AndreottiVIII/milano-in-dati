/* ---------- 1. la regola 10-20-30 messa alla prova, quartiere per quartiere (k02) ---------- */
var RG_FOC=false;
function regolaDati(){
  var MIN=300,rows=RN.filter(function(r){return +r.alberi_2025>=MIN});
  var totG=GEN.reduce(function(a,g){return a+ +g.alberi},0),totS=SP.reduce(function(a,g){return a+ +g.alberi},0);
  var fam={};GEN.forEach(function(g){fam[g.famiglia]=(fam[g.famiglia]||0)+ +g.alberi});
  var fk=Object.keys(fam).sort(function(a,b){return fam[b]-fam[a]})[0],gm=GEN.slice().sort(function(a,b){return +b.alberi-+a.alberi})[0],sm=SP.slice().sort(function(a,b){return +b.alberi-+a.alberi})[0];
  var gname={},sname={};GEN.forEach(function(g){gname[g.genere]=g.nome});SP.forEach(function(s){sname[s.specie]=s.nome_comune});
  var FAM={Sapindaceae:'Sapindaceae (aceri e affini)',Platanaceae:'Platanaceae (platani)'};
  var st=[{k:'specie',lim:10,mi:100*sm.alberi/totS,nm:sm.nome_comune,tn:function(t){return sname[t]||t}},
          {k:'genere',lim:20,mi:100*gm.alberi/totG,nm:gm.nome,tn:function(t){return gname[t]||t}},
          {k:'famiglia',lim:30,mi:100*fam[fk]/totG,nm:fk,tn:function(t){return FAM[t]||t}}];
  st.forEach(function(s){s.p=rows.map(function(r){return{id:+r.id_nil,n:r.nil,t:r[s.k+'_piu_frequente'],v:+r[s.k+'_piu_frequente_pct'],a:+r.alberi_2025}});s.sopra=s.p.filter(function(p){return p.v>s.lim}).length});
  return{st:st,n:rows.length,esclusi:RN.length-rows.length};
}
function cento(){
  var G=regolaDati(),st=G.st,W=width('ch-100'),mob=W<500,l=6,rr=10,sh=mob?192:174,top=8,H=top+3*sh+22,MID=mob?104:88,Rd=mob?3.3:4.2;
  function X(v){return l+v/50*(W-l-rr)}
  var s=svgOpen(W,H),sc=[],namesel=null;
  st.forEach(function(S,i){
    var y0=top+i*sh,cy=y0+MID,base=cy+MID-46;
    s+='<rect x="'+r1(l)+'" y="'+(y0+40)+'" width="'+r1(X(S.lim)-l)+'" height="'+(base-y0-40)+'" fill="#e8f1fa"/><rect x="'+r1(X(S.lim))+'" y="'+(y0+40)+'" width="'+r1(X(50)-X(S.lim))+'" height="'+(base-y0-40)+'" fill="#fff3e6"/>';
    s+=T(0,y0+14,['Stessa specie','Stesso genere','Stessa famiglia'][i]+': limite '+S.lim+'%',{c:'b',st:'font-size:15px'});
    s+=T(0,y0+32,S.sopra+' quartieri su '+S.p.length+' oltre il limite',{c:'m',st:'font-size:13px'});
    s+=L(l,base,W-rr,base,C.grid);
    var pts=S.p.slice().sort(function(a,b){return a.v-b.v}),fatti=[];
    pts.forEach(function(p){var x=X(p.v),k=0,y=cy;for(;;){var dy=(k%2?1:-1)*Math.ceil(k/2)*(Rd*2+.8);y=cy+dy;if(!fatti.some(function(q){return Math.hypot(q.x-x,q.y-y)<Rd*2+.6}))break;k++}fatti.push({x:x,y:y,p:p})});
    s+=L(X(S.lim),y0+42,X(S.lim),base,C.ink2,1.5,' stroke-dasharray="6 4"');
    fatti.forEach(function(f){
      var over=f.p.v>S.lim,mine=sel!=null&&f.p.id===sel;
      s+='<g tabindex="0" role="img" aria-label="'+esc(f.p.n)+': '+f1(f.p.v)+'% '+esc(S.tn(f.p.t))+'"'+tip('<b>'+esc(f.p.n)+'</b><br>'+f1(f.p.v)+'% '+esc(S.tn(f.p.t))+'<br>'+f0(f.p.a)+' alberi nel quartiere')+'>';
      s+='<circle cx="'+r1(f.x)+'" cy="'+r1(f.y)+'" r="'+(mine?Rd+2.5:Rd)+'" fill="'+(over?'#F58220':'#1d64a8')+'" stroke="'+(mine?'#0b0d12':'#fff')+'" stroke-width="'+(mine?2.5:1.5)+'"/><circle cx="'+r1(f.x)+'" cy="'+r1(f.y)+'" r="9" fill="transparent"/></g>';
      if(mine)namesel={x:f.x,y:f.y,n:f.p.n,v:f.p.v,i:i};
    });
    var xm=X(S.mi);
    s+=L(xm,y0+44,xm,base-2,C.mi,3);
    s+=T(xm+5,y0+54,'Milano '+f1(S.mi)+'%',{c:'h',st:'font-weight:700;font-size:12px'});
    var t1=fatti.reduce(function(a,b){return b.p.v>a.p.v?b:a});
    s+=T(t1.x,t1.y-13,esc(t1.p.n)+' '+f1(t1.p.v)+'%',{a:'end',c:'h',st:'font-size:12px'});
    if(namesel&&namesel.i===i&&namesel.n!==t1.p.n)s+=T(namesel.x,namesel.y+Rd+16,'Il tuo: '+esc(namesel.n)+' '+f1(namesel.v)+'%',{a:namesel.x>W*.7?'end':'middle',c:'h',st:'font-weight:700;font-size:12px'});
    [0,10,20,30,40,50].forEach(function(v){s+=T(X(v),base+14,v+'%',{a:v===0?'start':v===50?'end':'middle',c:'m'})});
  });
  $('ch-100').innerHTML=s+'</svg>';
  if(!RG_FOC){RG_FOC=true;var bx=$('ch-100');
    bx.addEventListener('focusin',function(e){var el=e.target.closest&&e.target.closest('[data-t]');if(!el)return;var r=el.getBoundingClientRect();showTip({pageX:r.left+window.scrollX+r.width/2,pageY:r.top+window.scrollY},el)});
    bx.addEventListener('focusout',function(){TIP.style.display='none'})}
  /* titolo e note, dai dati */
  var tot=GEN.reduce(function(a,g){return a+ +g.alberi},0),farini=st[1].p.slice().sort(function(a,b){return b.v-a.v})[0];
  $('t-100').textContent='Milano rispetta la regola dei botanici. In '+st[0].sopra+' quartieri su '+G.n+', però, una sola specie supera il 10% degli alberi';
  $('s-100').textContent='La regola 10-20-30: non più del 10% di alberi della stessa specie, del 20% dello stesso genere, del 30% della stessa famiglia, perché una malattia non si porti via mezzo quartiere. Un pallino per quartiere (almeno 300 alberi): quanto pesa il tipo più frequente. Tocca un pallino.';
  $('lg-100').innerHTML='<span><i class="dot" style="background:#1d64a8"></i>dentro il limite</span><span><i class="dot" style="background:#F58220"></i>oltre il limite</span><span><i style="background:'+C.mi+';width:3px;height:14px;border-radius:0"></i>tutta Milano</span><span><i class="ln" style="background:repeating-linear-gradient(90deg,#2f3440 0 5px,transparent 5px 8px)"></i>limite della regola</span>';
  $('nn-100').innerHTML='In tutta la città l’albero più comune, il '+esc(st[0].nm.toLowerCase())+', è il '+f1(st[0].mi)+'% del totale, e nessun genere arriva al 20% ('+esc(st[1].nm.toLowerCase())+' all’'+f0(st[1].mi)+'%). Ma nei quartieri la varietà si perde: a <b>'+esc(farini.n)+'</b> il '+f1(farini.v)+'% degli alberi è dello stesso genere ('+esc(st[1].tn(farini.t).toLowerCase())+'). Più si sale (specie → genere → famiglia), più la regola è larga e meno quartieri la superano: '+st[0].sopra+', poi '+st[1].sopra+', poi '+st[2].sopra+'.'+(sel!=null&&namesel?'':'');
  $('pp-100').innerHTML='La regola 10-20-30: non più del 10% di alberi della stessa specie, del 20% dello stesso genere, del 30% della stessa famiglia. Serve a non perdere quasi tutti gli alberi se arriva una malattia che colpisce un solo tipo. Sono esclusi '+G.esclusi+' quartieri con meno di 300 alberi, dove una quota alta può venire da pochi alberi. Se scegli il tuo quartiere più in basso, il suo pallino diventa più grande e con il bordo nero.';
  var tb='<div class="sc"><table><caption>Il tipo più frequente in ogni quartiere con almeno 300 alberi, in percentuale. Tutta Milano: '+esc(st[0].nm.toLowerCase())+' '+f1(st[0].mi)+'%, '+esc(st[1].nm.toLowerCase())+' '+f1(st[1].mi)+'%, '+esc(st[2].nm)+' '+f1(st[2].mi)+'%.</caption><tr><th>Quartiere</th><th>Alberi</th><th>Specie</th><th>Genere</th><th>Famiglia</th></tr>';
  st[1].p.map(function(p,j){return j}).sort(function(a,b){return st[1].p[b].v-st[1].p[a].v}).forEach(function(j){tb+='<tr><td>'+esc(st[0].p[j].n)+'</td><td>'+f0(st[0].p[j].a)+'</td>'+st.map(function(S){return '<td>'+esc(S.tn(S.p[j].t))+' '+f1(S.p[j].v)+'</td>'}).join('')+'</tr>'});
  $('tb-100').innerHTML=tb+'</table></div>';
}

