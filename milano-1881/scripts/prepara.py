"""Dati della pagina «Milano 1881, via per via»: legge milano-1881/pulito/ e scrive docs/milano-1881/data/.
Uso: python -X utf8 milano-1881/scripts/prepara.py"""
import csv,json,re,collections,os
import vie as V1,mappa
from donne import donna
R0=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))));OUT=R0+'/docs/milano-1881/data/';os.makedirs(OUT,exist_ok=True)
R=V1.voci();D=V1.compatta(R);O=V1.vie_oggi();N=len(R)
# --- nomi scritti per esteso: S. Gottardo -> San Gottardo
SANTE={'Cristina','Croce','Margherita','Maria','Marta','Radegonda','Sofia','Caterina'}
def esteso(v):
    def f(m):
        n=m[1]
        if n=='Pietro' and 'e Lino' in v: return 'Santi Pietro'
        if n[0] in 'AEIOU': return "Sant'"+n
        if n in SANTE: return 'Santa '+n
        return ('Santo ' if n in('Stefano','Spirito') else 'San ')+n
    return re.sub(r'\bS\. (\w+)',f,v).replace("'",'’')
NOMI={v['n']:esteso(v['n']) for v in D['vie']};assert len(set(NOMI.values()))==443
IND={v['n']:i for i,v in enumerate(D['vie'])}
def minu(s): return s[0].lower()+s[1:]
# --- dettagli: via le note di lavorazione, restano gli angoli e le scale
def dettaglio(d):
    d=re.sub(r'\[sic\]|ristampata a p\..*$|^\*|\bgraffa\b|\b\d+ accanto al mestiere|V\. Quadro \d+|,? ?V\. pag\. \d+','',d).strip(' ,;');return d.replace("'",'’')
def nome(s): return re.sub(r'-?\s*\[\.\.\.\]$','…',s).replace("'",'’')
PEZZO=900;voci_=[];k=[];c=0
for i,v in enumerate(D['vie']):
    if c>=PEZZO: voci_.append(k);k=[];c=0
    k.append(i);c+=len(v['r'])
voci_.append(k);dove={i:n for n,k in enumerate(voci_) for i in k}
def scrivi(f,x): open(OUT+f,'w',encoding='utf-8').write(json.dumps(x,ensure_ascii=False,separators=(',',':')))
for n,k in enumerate(voci_):
    scrivi('voci-%02d.json'%n,{str(i):[[D['ms'][r[0]].replace("'",'’'),r[1],nome(r[2]),r[3],dettaglio(r[4]),r[5]] for r in D['vie'][i]['r']] for i in k})
# --- vie
pag=collections.defaultdict(dict)
for r in R: pag[r['via']].setdefault(int(r['immagine']),r['pagina_stampata'].replace('*','').replace('bis',' bis').replace('ter',' ter').strip())
ALTRI={'Via Monte Napoleone':'Montenapoleone','Via Melchiore Gioja':'Melchiorre Gioia','Via Fate-bene-fratelli':'Fatebenefratelli','Via Alzaja (Naviglio Grande)':'Alzaia Naviglio Grande','Via Alzaja (Naviglio Pavese)':'Alzaia Naviglio Pavese','Via Spiga':'via della Spiga','Via Cernaja':'via Cernaia','Via Vivajo':'via Vivaio'}
vie=[]
for i,v in enumerate(D['vie']):
    o=O[v['n']];n=NOMI[v['n']];t=o['testo'].replace("'",'’')
    if o['c']=='s' and not t: t='Esiste ancora, con lo stesso nome.'
    alt=ALTRI.get(v['n'],'')
    if o['c']=='c' and o.get('nome'): alt=minu(o['nome'])
    vie.append([n,len(v['r']),dove[i],[[p,q] for q,p in sorted(pag[v['n']].items())],o['c'],t,o.get('fonte',''),o.get('link','') if o.get('fonte') else '',alt.replace("'",'’')])
mest=[[m[0].replace("'",'’'),D['g'][m[1]],m[2]] for m in D['m']]
per=collections.defaultdict(collections.Counter)
for i,v in enumerate(D['vie']):
    for r in v['r']: per[r[1]][i]+=1
scrivi('vie.json',dict(vie=vie,m=mest))
scrivi('mestieri.json',[[x for a,b in per[j].most_common() for x in(a,b)] for j in range(len(mest))])
# --- mappa
D=mappa.trasforma(D)
# oltre alla linea: sparite e dubbie sono un quadratino; i = posizione incerta
scrivi('mappa.json',dict(base=D['base'],lu=D['lu'],v=[[v.get('l',''),v.get('c'),0 if 'l' in v else 1] if 'c' in v else None for v in D['vie']]))
# --- fatti
tot=collections.Counter(r['mestiere'] for r in R);nv=collections.Counter(r['via'] for r in R);F=dict(tot=N,vie=len(nv),mestieri=len([m for m in tot if m]),titoli=len({r['mestiere_stampato'] for r in R if r['mestiere_stampato']}),senza_numero=sum(not r['numero'] for r in R))
c=collections.Counter((r['via'],r['mestiere']) for r in R)
def ordine(s):
    m=re.match(r'\d+',s);return (0,int(m[0]),s) if m else (1,0,s)
S=[]
for (v,m),q in c.items():
    z=q/nv[v]/(tot[m]/N)
    if v!='Piazza Mercanti' and q>=9 and q/nv[v]>=.25 and z>=10:
        L=sorted([r for r in R if r['via']==v],key=lambda r:ordine(r['numero']));S.append([IND[v],m,q,nv[v],round(z),''.join('1' if r['mestiere']==m else '0' for r in L)])
S.sort(key=lambda x:-x[2]);F['strisce']=S
F['top']=[]
for m,q in tot.most_common(20):
    w=collections.Counter(r['via'] for r in R if r['mestiere']==m);mx=max(w.values());F['top'].append([m.replace("'",'’'),[x for x in R if x['mestiere']==m][0]['gruppo'],q,[NOMI[a] for a,b in w.items() if b==mx],mx])
d=collections.Counter(r['mestiere'] for r in R if donna(r['nome']));F['donne']=sum(d.values())
F['piu']=[[m.replace("'",'’'),d[m],tot[m]] for m in sorted([m for m in tot if tot[m]>=25 and d[m]],key=lambda m:-d[m]/tot[m])[:10]]
F['zero']=[[m,tot[m]] for m in sorted(['Ingegnere e architetto','Ragioniere','Avvocato','Medico','Notaio','Agente di cambio'],key=lambda m:-tot[m])];assert all(d[m]==0 for m,_ in F['zero'])
F['lontani']={k:tot[k] for k in('Venditore di sanguisughe','Seme bachi','Battiloro','Carradore','Velocipedi')}
F['classi']=dict(collections.Counter(O[v]['c'] for v in nv));F['mappa']=[sum('l' in v for v in D['vie']),sum('s' in v for v in D['vie']),sum('c' not in v for v in D['vie'])]
scrivi('fatti.json',F)
# --- file da scaricare
NC={'s':'stessa via','c':'cambiata di nome','x':'sparita','d':'non certa','f':'fuori dalle vie della città'}
def tab(f,t,L):
    with open(OUT+f,'w',encoding='utf-8-sig',newline='') as h: w=csv.writer(h,delimiter=';');w.writerow(t);w.writerows(L)
tab('vie.csv',['via_nella_guida','nome_per_esteso','voci','pagine','oggi','nota','fonte','link'],[[a['n'],b[0],b[1],', '.join(p for p,_ in b[3]),NC[b[4]],b[5],b[6],b[7]] for a,b in zip(D['vie'],vie)])
tab('mestieri.csv',['mestiere','gruppo','voci','vie','via_con_piu_voci','voci_in_quella_via'],[[m[0],m[1],m[2],len(per[j]),vie[per[j].most_common(1)[0][0]][0],per[j].most_common(1)[0][1]] for j,m in enumerate(mest) if m[0]])
PV=V1.per_via(R)
tab('voci.csv',['via','numero','tipo_numero','mestiere_stampato','mestiere','gruppo','nome','dettaglio','pagina'],[[r['via'],r['numero'],{'n':'negozio','p':'porta','g':'gabinetto'}.get(x[5],''),r['mestiere_stampato'],r['mestiere'],r['gruppo'],r['nome'],dettaglio(x[4]),r['pagina_stampata'].replace('*','')] for v in D['vie'] for r,x in zip(PV[v['n']],v['r'])])
# --- ritaglio di pagina 11 (immagine n26 di Internet Archive), terza colonna: dai salumieri alle sarte
if os.path.exists(V1.P+'n026.jpg'):
    from PIL import Image
    im=Image.open(V1.P+'n026.jpg').convert('L');w,h=im.size;im=im.crop((int(w*.5),int(h*.3885),int(w*.7265),int(h*.5045)));im=im.resize((660,round(660*im.size[1]/im.size[0])),Image.LANCZOS)
    im.point(lambda v:max(0,min(255,round((v-40)*255/165)))).save(OUT+'sanguisughe.webp',quality=72,method=6)
for f in sorted(os.listdir(OUT)): print(f,os.path.getsize(OUT+f)//1000,'kB')
