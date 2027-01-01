"""Le voci della guida, via per via, e che cosa e' oggi ogni via (testo mostrato nella pagina). Usato da prepara.py."""
import csv,json,re,collections,os
P=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/pulito/'
def leggi(f): return list(csv.DictReader(open(f,encoding='utf-8-sig',newline=''),delimiter=';'))
def voci(): return leggi(P+'savallo1881.csv')
def per_via(R):
    V=collections.OrderedDict()
    for r in R: V.setdefault(r['via'],[]).append(r)
    return V
PRE=re.compile(r'^(Neg|Porta|Gab)\.?(?:,\s*|$)')
def compatta(R):
    V=per_via(R); ms={};m={};g={}
    def ix(d,k): return d.setdefault(k,len(d))
    tot=collections.Counter(r['mestiere'] for r in R); gr={r['mestiere']:r['gruppo'] for r in R}
    for k,_ in tot.most_common(): ix(m,k)
    for k,_ in collections.Counter(r['gruppo'] for r in R).most_common(): ix(g,k)
    out=[]
    for v in sorted(V,key=chiave):
        righe=[]
        for r in V[v]:
            det=r['dettaglio']; p=PRE.match(det); pre=''
            if p: pre={'Neg':'n','Porta':'p','Gab':'g'}[p[1]]; det=det[p.end():]
            righe.append([ix(ms,r['mestiere_stampato']),m[r['mestiere']],r['nome'],r['numero'],det,pre,int(r['immagine'])])
        out.append(dict(n=v,p0=V[v][0]['pagina_stampata'],p=sorted({r['pagina_stampata'] for r in V[v]},key=lambda s:(int(re.match(r'\d+',s)[0]),s)),r=righe))
    return dict(vie=out,ms=list(ms),m=[[k,g[gr[k]],tot[k]] for k in m],g=list(g),tot=len(R))
def chiave(v):
    import unicodedata
    s=unicodedata.normalize('NFD',v.lower()); return ''.join(c for c in s if c.isalnum() or c==' ')
# --- le vie di oggi; ALIAS: grafie diverse tra i due file ---
ALIAS={'Mercato P. Ticinese':'Mercato di Porta Ticinese','Bastioni di Porta Garibaldi':'Bastione di Porta Garibaldi','Via F. Argellati':'Via Filippo Argelati','Mercato di P. Tenaglia':'Mercato di Porta Tenaglia','Piazza Porta Venezia':'Piazza di Porta Venezia','P. della Stazione Genova':'Piazza della Stazione di Porta Genova'}
VO=P+'vie_1881_oggi.csv'
def minu(s): return s[0].lower()+s[1:]
def bello(s): return ' '.join(w.capitalize() if w.isupper() and len(w)>3 else w for w in s.split())
TAGLIA=re.compile(r'posizione|sospetto|nessuna fonte|senza fonte|fonti|fonte\)|un blog|il blog|OMONIMA|wikipedia|gruppo|Quadro|nel 1906|guida|piantina|così la|fotografie|MilanoFree|schede|titolo',re.I)
# frasi scritte a mano dove la nota di lavoro e' per addetti ai lavori; il fatto e' lo stesso
MANO={'Via Giuseppe Mazzini':'Attenzione: non è la via Mazzini di oggi. Non sappiamo con certezza quale via sia oggi. Nel 1881 si chiamava così una via tra via Farini e corso Como.','Via Gozzadini':'Questa via non c’è più: era accanto a via Santa Sofia. La via Gozzadini di oggi è un’altra, a quasi 5 chilometri.','Via S. Giovanni in Conca':'Questa via non c’è più. La via San Giovanni in Conca di oggi è un’altra: il nome è stato spostato.','Via Luigi Sacco':'Attenzione: non è la via Sacco di oggi, che è a 4,5 chilometri. Non sappiamo con certezza quale via sia oggi.','Via Rossellini':'Attenzione: non è la via Rosellini né la via Rossellini di oggi. Non sappiamo con certezza quale via sia oggi.','Via Morivione':'Attenzione: la via Morivione di oggi è più a sud e ha questo nome dal 1972. Questa era la strada verso la cascina. Non sappiamo con certezza quale via sia oggi.','Via Carlo Alberto':'Oggi il tratto a sud del Duomo si chiama via Giuseppe Mazzini. I numeri da 1 a 8 erano a nord del Duomo, e non sono via Mazzini.','Via Verze':'Non sappiamo con certezza quale via sia oggi. Le fonti non vanno d’accordo.','Lazzaretto':'L’edificio non c’è più: stava tra via San Gregorio, via Lazzaretto e corso Buenos Aires.','S. Giovanni Laterano':'Questa piazzetta non c’è più: la chiesa è stata abbattuta nel 1936.','Via Pasquirolo':'Una parte oggi si chiama largo Corsia dei Servi. Il resto è stato demolito per corso Europa.','Via Mangano':'Questa via non c’è più: demolizioni del 1889 per il Cordusio. Non è via Manzano.','Via delle Capre':'Non sappiamo con certezza quale via sia oggi. Non è via Caprera.','Via S. Sepolcro':'Oggi è compresa in piazza San Sepolcro.','Via S. Fedele':'Oggi è compresa in piazza San Fedele.','Palazzo Reale':'','Via Poslaghetto':'Questa via non c’è più: era dove oggi c’è la torre Velasca.','Via Velasca':'Oggi è piazza Velasca.','Portici Meridionali':'Sono i portici sul lato sud di piazza del Duomo.','Portici Settentrionali':'Sono i portici sul lato nord di piazza del Duomo.','Via S. Damiano':'Esiste ancora solo un pezzo: il tratto lungo il Naviglio oggi è via Visconti di Modrone.','Ponte Seveso':'Oggi via Ponte Seveso è solo il tratto nord: l’inizio è via Fabio Filzi.','Via Visconti':'Questa via non c’è più: via Baracchini ne segue il percorso. Non è via Visconti di Modrone.','Via Oriani':'Non sappiamo con certezza quale via sia oggi. Non è via Alfredo Oriani né via Barnaba Oriani.','Via Leonardo da Vinci':'Non sappiamo con certezza quale via sia oggi. Non è piazza Leonardo da Vinci.'}
def vie_oggi():
    O={}
    for r in leggi(VO):
        v=ALIAS.get(r['via_1881'],r['via_1881']); c=r['classe']; o=bello(r['via_oggi']).replace('Emanuele Secondo','Emanuele II')
        pezzi=[p.strip() for p in re.split(r'[;]',r['nota']) if p.strip() and not TAGLIA.search(p)]
        coda=(' '+' '.join(p[0].upper()+p[1:]+'.' for p in pezzi)) if pezzi else ''
        K=lambda s:re.sub(r'\b(san|santa|sant|santo|s|di|del|della|delle|dei|degli|dell|porta|p|d|l)\b','',chiave(s.replace("'",' ').replace('.',' '))).replace(' ','')
        if v in MANO: t=MANO[v]
        elif c=='stessa via': t=('' if K(v)==K(o) else ('Oggi si scrive ' if len(v.split())==len(o.split()) and v.split()[0]==o.split()[0] and '.' not in v.split()[1] else 'Oggi è ')+minu(o)+'.')+coda
        elif c=='cambiata di nome': t=('Oggi, almeno per un tratto, si chiama ' if v.startswith('Viale di Porta') else 'Oggi si chiama ')+minu(o)+'.'+coda
        elif c=='sparita': t='Questa via non c’è più.'+coda
        else: t='Non sappiamo con certezza quale via sia oggi.'+coda
        O[v]=dict(c={'stessa via':'s','cambiata di nome':'c','sparita':'x','dubbia':'d'}[c],nome=o,testo=t.strip(),fonte='' if c in('stessa via','dubbia') else re.sub(r':\s*«[^»]*»( \(\d+\))?','',r['fonte']),link=r['link'].split(' ')[0] if r['link'] else '',p=[float(r['lat']),float(r['lon'])] if r['lat'] and 'centro del Quadro' not in r['nota'] else None)
    # Verziere manca nella tabella. Via Verziere esiste ancora, nello stesso posto (OpenStreetMap); «via Verziere [attuale largo Augusto]» e' in una scheda di Lombardia Beni Culturali: il cambio vale per un tratto.
    O['Verziere']=dict(c='s',nome='Via Verziere',testo='Oggi è via Verziere. Un tratto è diventato largo Augusto.',fonte='Lombardia Beni Culturali',link='',p=None)
    for v in FUORI: O[v]=dict(c='f',nome='',testo='È un luogo fuori dalle vie della città: sulla mappa non c’è.',fonte='',link='',p=None)
    return O
FUORI=['Cascina Bellinzarda','Comune di Greco Milanese','Cascine Doppie','Strada Ravana','Villa Capretti','Moncucchino']
