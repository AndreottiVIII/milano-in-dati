"""Titolo stampato -> mestiere (forma unica) -> gruppo. Regole in ordine: vince la prima che combacia.
Il titolo doppio («Droghieri e salumieri») va al primo nome; il secondo gruppo, se diverso, e' segnato in «anche»."""
import re,unicodedata
G={'M':'Mangiare e bere','O':'Osterie, caffè e alberghi','V':'Vestire','S':'Seta, stoffe e pelli','C':'Casa e mobili','K':'Costruire','F':'Metalli e macchine','J':'Oro, orologi e incisioni','L':'Libri, carta e giornali','A':'Arte, musica e scuola','H':'Salute','D':'Legge, denaro e affari','T':'Trasporti e cavalli','B':'Legna, tabacco e altre botteghe'}
def n(s):
    s=unicodedata.normalize('NFD',s.lower());s=''.join(c for c in s if not unicodedata.combining(c)).replace("'",' ').replace('’',' ')
    return re.sub(r'\s+',' ',re.sub(r'[^a-z0-9]+',' ',s)).strip()
REFUSI=[('droghlere','droghiere'),('solumieri','salumieri'),('macce','mace'),('tapezz','tappezz'),('tapazz','tappezz'),('tappazz','tappezz'),('galoriferi','caloriferi'),('candete','candele'),('teraglie','terraglie'),('telerle','telerie'),('maniffatture','manifatture'),('manifature','manifatture'),('pollami','pollame'),('angenzia','agenzia'),('rrocuratori','procuratori'),('avvoccato','avvocato'),('ingeneri','ingegneri'),('gotone','cotone'),('veluti','velluti'),('maccinazione','macinazione'),('arruotino','arrotino'),('parucch','parrucch'),('stalazzo','stallazzo'),('imballatt','imballat'),('imbalzam','imbalsam'),('ottomani','ottonami'),('capelli di feltro','cappelli di feltro'),('capelli e berrette','cappelli e berrette'),('meecanico','meccanico'),('bijuoterie','bijouterie'),('giojell','gioiell'),('giuocatoli','giocattoli'),('carozze','carrozze'),('turracc','turacc'),('obbiadini','ubbiadini'),('scattole','scatole'),('meettalica','metallica'),('mettalica','metallica'),('perito calligrafo','calligrafo')]
R=r'''
lavanda=Lavandaio|B
uffici di ricapito=Recapito d'affari nel Salone di piazza Mercanti|D
apparecc.*gaz|contatori|illuminaz=Apparecchi a gas|F
prodotti chim|preparati chim|laborator|colla forte|decotto=Prodotti chimici|B
ufficio d informaz=Navigazione|T
pignoratar=Prestatore su pegno|D
coreograf=Maestro di ballo|A
costruttori meccanici|torchi|elvetica|articoli per uso ind=Meccanico e macchine|F
modellista|pale da forno=Ebanista e intagliatore|C
lucido=Candele e sapone|B
imbiancheggio|macina generi|macinatori di legno|stamperia in stoffe=Tintoria e stamperia|S
manifatture metall|manifatture in ferro|lavori in ferro|bottoncini e chiodi=Ferramenta|F
argentieri di crist=Vetraio, cristalli e terraglie|C
pettini da tess=Tessitore e tessuti|S
forme di rame=Ramaio|F
tubi di pietra=Marmi e pietre|K
pompe|tubi=Pompe e tubi|F
set[ae] (e cascami )?med|set[ae] mediator=Mediatore|D
set[ae] tess=Tessitore e tessuti|S
stoffe( di| in)? seta|seterie=Stoffe di seta|S
lame tirati|filatore in oro=Filatore d'oro e d'argento|J
metalli fond=Fonderia|F
carpent=Carpentiere|K
articoli per calz=Calzolaio|V
articoli di fotogr=Fotografo|A
oggetti per ingegn=Oggetti di cancelleria|L
marocchini|fodere=Cappellaio|V
porta bigl=Sellaio e valigiaio|T
canne di corda=Cordaio|S
impresa caserm=Forniture militari e municipali|B
impresa pulit=Pulizia e igiene|B
generi diversi|fornitore per scherma|apparecchiatore in ogni=Altre botteghe|B
decorazioni=Decoratore|K
mercante di mob|mobigl=Mobili|C
quaderni=Oggetti di cancelleria|L
avvocat|studio legale=Avvocato|D
procurator=Procuratore|D
nota[ij]|studio notarile|ufficio protest=Notaio|D
ragionier|studio di contabil=Ragioniere|D
ingegner[ei] meccanic|studio tecnico meccanico=Ingegnere meccanico|K
ingegner|studio d ingegneria|studio tecnico=Ingegnere e architetto|K
architett=Architetto|K
(agente|agenti|sensale|sensali) di cambio=Agente di cambio|D
effetti pubblici=Agente di cambio|D
cambio val=Cambiavalute|D
banco lotto=Banco del lotto|B
banca|banchier|banco|credito commerc|comptoir=Banchiere|D
assicurazion|agenzia assicur|agenzia valtell=Assicurazioni|D
(agenzia|ufficio) d indizi|ufficio d informazioni|agenzia la materna|agenzia cattolica=Agenzia d'affari|D
agenzia.*(annunz|pubblicit|affiss)|agenzie di pubbl|ufficio d annunz=Pubblicità e annunci|D
agenzia.*(colloc|allogar)|ufficio di colloc=Ufficio di collocamento|D
agenzia tecnica|ufficio brevetti=Ufficio brevetti e agenzia tecnica|D
agenzi[ae] teatral|agenzia musicale|impresari teatro=Agenzia teatrale|A
agenzi[ae].*trasport|impresa.*trasport|trasporti a domicilio|impresa carico|appalto trasporti=Trasporti|T
agenzia maritt|battelli|navigaz|ufficio d informaz=Navigazione|T
agenzia enolog|stabilimento (enolog|vinicol)|studio enolog|enologico=Vini|M
agenzia giornal=Giornale|L
agenzia privata librar=Libraio ed editore|L
agenzia=Agenzia d'affari|D
ufficio traduz=Maestro di lingue|A
ufficio comm|studio di comm=Commissionario e rappresentante|D
commiss|rappresentant|commerciante in genere=Commissionario e rappresentante|D
mediator|sensal=Mediatore|D
perit[oi]|pignoratar=Perito|D
spedizion|tramway|corrier=Spedizioniere|T
# salute
medic[oi] veterinar|istrumenti veter=Veterinario|H
(medic|chirurg).*dentist|chirurgo dentist|chirurghi dentist=Dentista|H
callist|pedicure|chirurgo pedicure=Callista|H
medic[oi] |medici$|medico$|chirurg|cure magnet=Medico|H
levatric=Levatrice|H
farmac|societa farmac=Farmacia|H
ortoped|meccanic[oi] ortoped=Ortopedico|H
istrumenti (di |)chir|caoutchou e art di chir=Strumenti chirurgici|H
sanguisug=Venditore di sanguisughe|H
bagni=Bagni pubblici|H
medicinal|specialita medic|magnesia|revalenta|erbe medic|acque e polveri pollini|droghe.*medicinal=Medicinali|H
acqu[ae] (gaz|mineral|medicin|di recoaro)|acque minerali=Acque minerali e gazzose|M
# scuola e musica
profess(ore|ori|)( |$).*(lingu|ingles|tedesc|franc)|maestr[aoie]+ (di|in|d) (lingu|ingles|franc|tedesc)=Maestro di lingue|A
(maestr|profess).*(ballo|portamento)|scuola da ballo=Maestro di ballo|A
(maestr|profess).*(scherma|ginnast|equitaz)|cavallerizz=Maestro di scherma, ginnastica o equitazione|A
maestr.*calligr|profess.*calligr|calligraf|quaderni di calligr=Calligrafo|A
(maestr|profess).*disegno=Maestro di disegno|A
professore di (belle|chim|mecc)|professore( docente privato|)$|scuola infant|istituto industr=Scuola e professori|A
professori|maestr|professor|profess |arpist|istituto musical|gabinetto musical|biblioteca musical|coreograf=Maestro di musica|A
piano forti|pianofort|accordator|armonium|harmonium|organi$|organi |cembali|fisarmon=Pianoforti e organi|A
istrum matem|istrumenti matem|compassi|ottic[aoi]|barometr|istrumenti$|tecnomasio=Ottica e strumenti di precisione|F
istrument|corde armon=Strumenti musicali|A
musica |lastre per musica=Editore di musica|A
# teatro
sartori[ae] teatr=Sartoria teatrale|A
fornitore teatr|magazzeno teatr|macchinista teatr|sedili e luce|bijouterie articoli da teatro=Forniture per teatri|A
# arte
fotograf|pittore fotograf=Fotografo|A
pittore e imbianc=Imbianchino|K
pittore e decorator|pittore e decorat|pittori d appart|pittore di stanze|decorator=Decoratore|K
pittor|pittric|miniator|dipinti per ditte=Pittore|A
scultor|scultura=Scultore|A
formator|statue|modellator=Formatore in gesso|A
disegnat.*(ricam|bianch|stoff|tessit)|stampi per disegni=Disegnatore di ricami e stoffe|V
disegnator=Disegnatore|A
antiqua|antichit|mobili.*antich|quadri (antichi|e oggetti d ant)|vasi imit=Antiquario|A
quadri|stampe |oleograf|oggetti d arte|oggetti di belle arti|oggetti giapp|articoli per belle=Stampe, quadri e oggetti d'arte|A
imbalsam=Imbalsamatore|A
# carta
giornal=Giornale|L
libra[ij]|libreri|librairie|libri|editor|biblioteca|carte geogr=Libraio ed editore|L
fonderi[ae] (di |in |)caratteri|fonderia tipog|stereotip=Fonderia di caratteri|L
tipogr|tipo cromo=Tipografia|L
litogr|cromolit|studio litogr|calcogr|coloritore di carta|stamperia in rame|bigliett|cartoncini|etichett=Litografia e calcografia|L
legator=Legatore di libri|L
cartol=Cartoleria|L
oggetti di cancell|cancelleria|carta ed oggett|carta e oggett|articoli di cancell|penne|portapenne|inchiostr|ranno|ceralacc|cera lacc=Oggetti di cancelleria|L
cartonagg|scatole|bomboniere|astucc|sacchetti|bijouteria in carton=Scatole, astucci e cartonaggi|L
carte da gi=Carte da gioco|L
tappezz\w+ in carta|materie da tapp=Tappezzeria in carta|C
cart[ae] |cart[ae]$|buste|rigator=Carta e buste|L
# osterie
albergh|albergo=Albergo|O
societa del pane=Prestinaio|M
osteri=Osteria|O
trattori=Trattoria|O
caffe di cicoria=Caffè di cicoria|M
caffe|elvetica=Caffè|O
ristorant=Ristorante|O
birrari|birreri=Birreria|O
fiaschett|bottiglieri[ae]|bottiglierie=Bottiglieria e fiaschetteria|O
stallazz|noleggio di stalle=Stallaggio|T
rosticceria=Rosticceria|O
# mangiare
prestin|panatter|pale da forno=Prestinaio|M
pasticc|offell|confetter|confett|biscott|conserve=Pasticceria e confetteria|M
past[ae] |past[ae]$=Pasta|M
droghier|drogheri|droghe=Droghiere|M
colonial=Coloniali|M
cioccol=Cioccolata|M
salum|salami|galantine|lardi|carni suine=Salumiere|M
macell.*equin=Macellaio di carne equina|M
macell=Macellaio|M
tripp=Trippaio|M
formagg|stracchin|burro|latteria=Formaggi e burro|M
poll|pesce|pesciv=Pollaiolo e pescivendolo|M
frutt|erbagg|agrum|limoni|castagne=Frutta e verdura|M
farin|granagl|grani |grani$|riso|risina|pila ris|pilat|pile di|roggiolo|mugna|panello|amido|macinaz|glucos|sciroppo di gl=Granaglie, farine e riso|M
vin[io] |vin[io]$|fondi di vino|aceto=Vini|M
liquor|fernet|vermouth|bitter|acquavit|alcool|spirit[io]|distill|acquavi=Liquori|M
birr=Birra|M
oli[io]* |oli[io]*$=Olio|M
ghiaccio=Ghiaccio|M
generi aliment|derrate|prodotti aliment|mostarda|grassine=Generi alimentari|M
suini|bovin|bestiam|pecore=Bestiame|M
# vestire
sart[aei]+ |sart[aeio]+$|sarto|sartor|abit[io]|abbigliam|aux vill|corredi|confezion[ie].*mode|robes=Sarto e sarta|V
modist|mode|modes=Modista e mode|V
calzol|calzatur|stival|tacchi|forme e gamb|forme per calz|elastici per calz=Calzolaio|V
cappell|berett|bonetti|fusti per capp|forme per capp|sopracop|pelo per capp|felpe lane=Cappellaio|V
guant[aio]=Guanti|V
guant=Guanti|V
biancheri|lingeri|camici|cucitr|mendatr=Biancheria e cucito|V
bust[io] |busti$|corsett=Busti|V
cravatt|sciarp=Cravatte|V
maglier|calzett|calze=Maglieria|V
pellicc|pellicer|pellicia|pelliceria=Pellicciaio|V
ombrell|baston|fusti per ombr=Ombrelle e bastoni|V
parrucch|pettinatr|capelli per trecc=Parrucchiere|V
profum|saponi da to=Profumiere|V
pettini=Pettini|V
fiori artif|fiori e|piume|corone mort=Fiori artificiali e piume|V
bottoni |bottoni$|spill|calzoni=Bottoni e spille|V
ventagl=Ventagli|V
ricam|arredi sacr|paramenti|addobb|apparecchiator[ei] di chies=Ricami e arredi sacri|V
# oro
oref|orific|assaggiator|pulitrice in oro|oreficer|gioi|bigiott|bijou|corall|minuteria|minuterie|pietre prez|pietre dure|gioie=Orefice e gioielliere|J
battil=Battiloro|J
argent|posate sist|alpacca|galvan|bruni|bornit|nichil|doratore e (arg|nich|inarg)|doratori ed (arg|inarg)|doratore idropl|niello=Argentatura e argenterie|J
cesell|incis|smaltat=Incisore e cesellatore|J
orolog|pendole=Orologiaio|J
# trasporti
carrozz|scocche|fanali per|fabbr[oi] (da|per|ferraio di) carrozz|falegname (da|per) carr|verniciator[ei] da carr=Carrozze|T
vettur|omnibus=Vetture a nolo|T
carrador|carri |barre|veicoli|carri$=Carradore|T
sella[io]|seller|finiment|morsi|fruste|valig|articoli (da|di) viagg|portafogl|bazar da v|mantici|soffiett|tamburi e mant=Sellaio e valigiaio|T
maniscal=Maniscalco|T
cavall=Cavalli|T
veloci=Velocipedi|T
fieno|foragg|paglia|impresa foragg=Fieno e paglia|T
# casa
materass|ovat|crine|lana per mat|trapunt=Materassaio|C
tappezz=Tappezziere|C
falegn|scale ponte=Falegname|C
ebanist|intagl|intagli in|trafori|modellista|seggi=Ebanista e intagliatore|C
serrament=Falegname|C
letti |mobili (in|di) ferro=Letti e mobili di ferro|C
mobil|sedie=Mobili|C
dorator|indorator|inverniciat|verniciator[ei]$|verniciatore a fuoco|cornici|aste|specchi|luci=Doratore e verniciatore|C
tappet|stuo|tende|zerbin|trasparenti=Stuoie, tappeti e tende|C
vetra|vetri|vetrer|cristal|terragl|porcell|maiol|stovigl|argentieri di crist|caratteri e cart|bottiglie|articoli soff=Vetraio, cristalli e terraglie|C
stuf|calorif|cucine econ|franklin=Stufe e caloriferi|C
spazz|scope|pennell|crivell=Spazzole e scope|C
giocatt=Giocattoli|C
chincagl=Chincagliere|C
bigliard=Biliardi|C
rigattier=Rigattiere|C
gabbie|portafiori|canestr|uccelli|tende a grig=Canestraio|C
secchion|bottai|bottaj=Bottaio|C
pipe|ambra=Pipe|C
turacc|capsul=Turaccioli|C
lamp|attrezzi d ill=Lampade|C
casse forti=Casseforti|F
# costruire
cap[oi] mastr|costruttor[ei] (da|di) fabb|imprendit|appaltat|impresari di str=Capomastro e appaltatore|K
imbianc|stuccat=Imbianchino|K
marm|graniti|pietr|tagliap|lapid|scalpell|monument=Marmi e pietre|K
pavim|parquet|piastrell|suolin|solino|mosaic=Pavimenti|K
calce|cement|gess|matton|lateriz|fornac|tegole|asfalt|lava |lava$|leva metall|terr[ae] cott|sabbia|bitumi|materiali|pece=Calce, mattoni e cementi|K
legnam|impellic|segheria|sega leg=Legnami|K
# metalli
gaz|illuminaz|contatori=Apparecchi a gas|F
fabbr[oi]|serratur|casse forti=Fabbro|F
ferrament|ferr[oi]|ferriera|chiodi|ottonami|viti=Ferramenta|F
ramai|ramaj|ramier|rame$|rame |costruttori in rame=Ramaio|F
lattonier|canali per t=Lattoniere|F
otton|bronz|placc|rubinett=Ottonaio e bronzista|F
pelt|zinco|stagn=Peltraio|F
arrot|coltell=Arrotino e coltellinaio|F
arma[ij]uol|armi|polveri e|pallini=Armaiolo|F
fond|ghisa=Fonderia|F
tornit|torneria|tubi|pompe|torchi e cast=Tornitore|F
macchin.*cuc=Macchine da cucire|F
idraul|macchinist[ai] idraul=Idraulico e macchinista|F
bilanc=Bilance e pesi|F
campanell|apparati elet|sedili=Apparecchi elettrici|F
macch|meccan|officin|locom|molazz|stabilimento mecc|caldaie|veicoli=Meccanico e macchine|F
metall|lastre|lime|seghe|molle|lame|cernier|carpent|reti e tele|mole|macine|macinatoi=Metalli e utensili|F
# seta
seme |semi bachi|associazione bac|societa bac=Seme bachi|S
filand|filatoi|filatoj|filatore|filatur|incannat=Filandiere e filatoiere|S
seta |seta$|sete|cascam|stagionat|cardatur|seterie|stoffe di seta|oggetti set=Seta e cascami|S
tint|stampatore|stamper|apprett|lavatura|cava macch|articoli di tint=Tintoria e stamperia|S
tess|velluti|linific|lanific|coperte=Tessitore e tessuti|S
passam|nastr|spighett|frange|cordoni=Passamanterie e nastri|S
pizz|veli|merlett|tulli=Veli e pizzi|S
mercer|articoli in jais|articoli per sarte|elastici=Mercerie|S
pell[aei]|concer|conciat|vallon|corami|ritagli|prodotti estella=Pellami e concerie|S
cordami|cord[ae]=Cordaio|S
tele |tele$|tela|teleri=Telerie|S
manifatt|stoff|cotoner|laneri|lan[ae]|cotone|cotoni|filat|lino|canap|pannin|panni|drapp|draper|sciall|melange|emporio franco=Stoffe, filati e manifatture|S
# altre
legna|carbon|carboni=Legna e carbone|B
tabacca|sali e tab=Tabaccaio|B
lavanda=Lavandaio|B
stirat|piegatr=Stiratrice|B
imball|casse per=Imballatore|B
candel|sapon|cera|cere|stopp|paraf|lucido|torce=Candele e sapone|B
fiammif|zolfan=Fiammiferi|B
petrol=Petrolio|B
fuochi art|pirotec|polveri pirr=Fuochi artificiali|B
chimic|acidi|solfato|sali di s|ostie|laboratorio doc=Prodotti chimici|B
color|vernic|biacc|indaco=Colori e vernici|B
gomma|caoutch|timbri|amianto=Gomma e caucciù|B
concim|perfosf|ossa|ossam|cenci|stracci|spurgo|latrin=Cenci, ossa e concimi|B
orticol|orticul|giardin|fiorist|botanic|sement|semi|apicol=Orticoltore e fioraio|B
forn|caserm=Forniture militari e municipali|B
pulit|societa vesp=Pulizia e igiene|B
pesa privata|pesca|reti|zolfo=Altre botteghe|B
'''
REG=[]
for l in R.strip().split('\n'):
    if l.startswith('#') or not l.strip(): continue
    a,b=l.rsplit('=',1);m,g=b.split('|');REG.append((re.compile('^(?:'+a+')'),m,g))
FORZA={}   # titolo normalizzato -> (mestiere, sigla gruppo), riempito da mestieri_forza.csv
def pulisci(t):
    t=n(re.sub(r'(?<=\w)-(?=\w)',' ',t))
    for a,b in REFUSI: t=t.replace(n(a),n(b))
    return t
def regola(t):
    for r,m,g in REG:
        if r.match(t): return m,g
    return None
def mestiere(tit):
    t=pulisci(tit)
    if t in FORZA: return FORZA[t]
    return regola(t)
def anche(tit,g):
    p=re.split(r',| e | ed | con ',re.sub(r'\([^)]*\)','',tit));o=[]
    for x in p[1:]:
        r=regola(pulisci(x))
        if r and r[1]!=g and G[r[1]] not in o: o.append(G[r[1]])
    return ' + '.join(o)

# titoli dal significato incerto: il mestiere assegnato e' una scelta, non una certezza
DUBBI={'societa vespasiana':'che cosa facesse la società non è scritto','apparecchiatore in ogni genere':'non si capisce di che cosa','stampe per bottiglie e bicc':'forse stampi, non stampe','bottoncini e chiodi fabb di':'bottoni o chiodi','grassine neg di':'grassine: latticini o grassi','grassine neg in':'grassine: latticini o grassi','manifatture':'di che cosa non è scritto','articoli per uso industriale':'troppo generico','macinazione generi diversi':'di che cosa non è scritto','macinazione di generi diversi':'di che cosa non è scritto','officina filotecnica':'nome di ditta','elvetica stab mecc con fon':'nome di ditta','agenzia la materna':'nome di ditta','agenzia cattolica':'nome di ditta','aux villes d italie':'insegna di negozio, messa tra i sarti','aux ville d italie':'insegna di negozio, messa tra i sarti','articoli in jais ad uso inglese':'perline nere: messo tra le mercerie','modellista in legno':'falegname o modelli per fonderia','lame tirati canotiglie filati con assortim di generi per uso teatro comm di':'fili metallici per ricamo e teatro','disegnatore':'tecnico o artistico non si sa','disegnatori':'tecnico o artistico non si sa','istrumenti fabb d':'musicali o scientifici','generi diversi neg in':'troppo generico','pittore':'artista o decoratore non si sa','pittori':'artista o decoratore non si sa','societa farmaceutica':'società, non bottega','cure magnetiche':'messo tra i medici','ricapito':'','comptoir commerciale':'troppo generico','emporio franco italiano':'troppo generico','lastre per musica fond di':'fonderia o editoria','vetri lambert deposito':'','fornitore per scherma e ginn':'','melange fabb di':'forse filati misti','scale ponte aereo meccanico':'','veicoli ferroviari e tramway':'','sabbia neg di':'','solfato fabb di':'','molazze a vapore':'macine: macchina o mulino'}
DUBBI={k:(v or 'titolo isolato, gruppo scelto a senso') for k,v in DUBBI.items()}
