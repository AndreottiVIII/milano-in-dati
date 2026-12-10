"""Regole per normalizzare città e nomi delle strutture negli studi di ClinicalTrials.gov.
Si importa da 03_dati.py (che gira con -I, quindi con importlib)."""
import re, unicodedata

def pulisci(s):
    s = unicodedata.normalize('NFD', s or '').encode('ascii', 'ignore').decode().lower()
    return re.sub(r'\s+', ' ', re.sub(r"[^a-z0-9' ]+", ' ', s)).strip()

# comuni attorno a Milano: nel campo «città» compaiono spesso con «Milano» accanto (Rozzano (Milano), Monza MI...): non sono il comune di Milano
AREA = ['rozzano', 'san donato', 'monza', 'garbagnate', 'cusano', 'settimo milanese', 'sesto san giovanni', 'cinisello', 'segrate', 'pieve emanuele', 'bresso', 'opera',
        'pioltello', 'vimodrone', 'legnano', 'cernusco', 'paderno', 'bollate', 'rho', 'corsico', 'binasco', 'vimercate', 'melzo', 'abbiategrasso', 'magenta', 'saronno', 'desio',
        'lodi', 'trezzano', 'lissone', 'cologno', 'san giuliano', 'peschiera', 'milanofiori', 'assago', 'carate', 'limbiate', 'senago', 'arese', 'baranzate', 'novate', 'cesano',
        'cassano', 'pavia', 'bergamo', 'brescia', 'como', 'varese', 'lecco']
CITTA = {'roma': 'Roma', 'rome': 'Roma', 'napoli': 'Napoli', 'naples': 'Napoli', 'firenze': 'Firenze', 'florence': 'Firenze', 'torino': 'Torino', 'turin': 'Torino',
         'genova': 'Genova', 'genoa': 'Genova', 'padova': 'Padova', 'padua': 'Padova', 'bologna': 'Bologna', 'venezia': 'Venezia', 'venice': 'Venezia', 'mestre': 'Venezia',
         'pisa': 'Pisa', 'verona': 'Verona', 'bari': 'Bari', 'palermo': 'Palermo', 'catania': 'Catania', 'pavia': 'Pavia', 'brescia': 'Brescia', 'bergamo': 'Bergamo',
         'modena': 'Modena', 'siena': 'Siena', 'parma': 'Parma', 'trieste': 'Trieste', 'ancona': 'Ancona', 'perugia': 'Perugia', 'udine': 'Udine', 'cagliari': 'Cagliari'}

def citta(c):
    """Nome normalizzato della città di un centro. Milano = il comune di Milano; Roma e Rome sono la stessa città, e così per Napoli, Torino ecc."""
    p = pulisci(c)
    if not p: return ''
    if re.search(r'\bmilan[o]?\b', p) and not any(re.search(r'\b' + a, p) for a in AREA): return 'Milano'
    for k, v in CITTA.items():
        if re.search(r'\b' + k + r'\b', p): return v
    return re.sub(r'\s*[\(,].*$', '', c or '').strip().title()

# nomi finti o generici che non dicono quale ospedale è
ANONIMO = re.compile(r"\bsite\b|investigat|local institution|call for information|facility #|study (center|centre)|^[a-z]{0,3}\d+$|"
                     r"^(italy|milan|milano|milan italy|milano italy|italia)$|^(hospital|centro|sede|ospedale|clinic|medical center)$")
# strutture del comune di Milano: (nome, P pubblica / R privata, schema sul nome già pulito). Si prende il primo che combacia.
STRUTTURE = [
    ('Policlinico San Donato', 'R', r'san donato'),
    ('San Raffaele', 'R', r'raffaele|rafaelle|\bhsr\b|dibit|olgettina|vita.?salute'),
    ('Istituto Nazionale dei Tumori', 'P', r'nazionale (dei |per lo studio e (la )?cura dei |per la cura e lo studio dei )?tumori|studio e (la )?cura dei tumori|cura e (lo )?studio dei tumori|national cancer institute|dei tumori|istituto tumori|\bint\b|ist nazionale'),
    ('Istituto Europeo di Oncologia', 'R', r'europ?e?an? (institute|istituto)|(istituto|instituto|lstituto|instiuto|institut|istitut)\w* (europe|eurepe|oncologic)\w*|oncologico europeo|\bieo\b|eurepeo'),
    ('Policlinico (Ca’ Granda)', 'P', r'policlinico|ca.? granda|ospedale maggiore|mangiagalli'),
    ('Niguarda', 'P', r'niguarda'),
    ('Istituto Neurologico Besta', 'P', r'besta|neurologico carlo|neurological institute'),
    ('Ospedale Sacco', 'P', r'sacco'),
    ('Fatebenefratelli e Oftalmico', 'P', r'fatebenefratelli|oftalmico|\bfbf\b'),
    ('San Paolo e San Carlo', 'P', r"\bs ?paolo|\bs ?paulo|san pa[ou]lo|\bs ?carlo|san carlo|santi paolo|carlo borromeo"),
    ('Istituto Auxologico', 'R', r'auxologico|san luca'),
    ('Centro Cardiologico Monzino', 'R', r'monzino'),
    ('Galeazzi–Sant’Ambrogio', 'R', r'galeazzi|sant.?ambrogio|san ambrogio|\bs ambrogio'),
    ('Ospedale Buzzi', 'P', r'buzzi'),
    ('Istituto Ortopedico Pini–CTO', 'P', r'\bpini\b|\bcto\b'),
    ('MultiMedica', 'R', r'multimedica'),
    ('Humanitas', 'R', r'humanitas'),
    ('Istituti Clinici Scientifici Maugeri', 'R', r'maugeri'),
    ('Centro Clinico NeMO', 'R', r'nemo|serena'),
    ('Don Gnocchi', 'R', r'gnocchi'),
    ('Istituto Mario Negri', 'R', r'mario negri|\bnegri\b'),
    ('Ospedale San Giuseppe', 'R', r'san giuseppe|\bs giuseppe'),
    ('Università degli Studi di Milano', 'P', r'universita degli studi di milano|university of milan|statale|universit[ay] ?(di|of) milan|unimi'),
    ('Università Milano-Bicocca', 'P', r'bicocca'),
    ('Politecnico di Milano', 'P', r'politecnico|polytechnic'),
    ('Istituto Nazionale di Genetica Molecolare', 'R', r'genetica molecolare|\bingm\b'),
    ('Università Cattolica, Bocconi e altre', 'R', r'bocconi|cattolica|sacred heart|iulm'),
]
def struttura(f):
    """(nome, tipo) della struttura; ('', '') se il nome è finto o generico; ('altro', '') se non è tra quelle contate"""
    p = pulisci(f)
    if not p: return ('', '')
    for nome, tipo, sc in STRUTTURE:
        if re.search(sc, p): return (nome, tipo)
    if ANONIMO.search(p): return ('', '')
    return ('altro', '')
