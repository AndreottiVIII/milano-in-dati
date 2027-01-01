"""Regola dichiarata: una voce e' «di donna» se dopo la prima parola (il cognome) c'e' un nome femminile dell'elenco, oppure «vedova/ved.», oppure «Sorelle»."""
import re
NOMI=set('''Maria Luigia Teresa Carolina Rosa Giuseppina Angela Virginia Marietta Emilia Amalia Maddalena Giulia Giovannina Marianna Giuditta Antonietta Enrichetta Caterina Margherita Rachele Adele Francesca Angiola Carlotta Lucia Paolina Elisa Anna Regina Giuseppa Santina Annetta Clotilde Clementina Antonia Annunciata Savina Ernesta Paola Orsola Gaetana Cesira Agnese Vittoria Beatrice Giovanna Clelia Teodolinda Carlina Giulietta Erminia Martina Stella Angiolina Bianca Adelina Tecla Claudina Augusta Elena Eugenia Camilla Catterina Cleofe Filomena Giacomina Faustina Cecilia Sofia Lauretta Serafina Elvira Leopoldina Irene Felicita Giustiniana Laura Elzira Corinna Letizia Costanza Itala Giusseppina Giacinta Ernestina Cristina Celestina Elisabetta Dina Natalina Alessandra Adalgisa Fulvia Daria Romola Isoletta Alessandrina Gesuina Graziosa Isabella Eolalia Michelina Bersabea Veronica Rosina Clarina Petronilla Carmela Serena Ambrosina Girolama Cosmina Rosalia Giudita Crescenza Adriana Orsolina Ambrogia Bambina Leopolda Guiditta Palmira Adelaide Bice Louise Justine Josephine Prassede Semiramide Toniotta Donina Marie Geltrude Matilde'''.split())
UOMO=re.compile(r'^(Giov|Giovanni|Gio|Gius|Giuseppe|Carlo|Angelo|Antonio|Ant|Franc|Francesco|Luigi|Pietro|Paolo|Andrea|Giacomo|G|Gaetano|Felice|Ambrogio|Santo|Stefano|Gaspare|Vincenzo|Domenico|Dom)\.?$')
FUORI=re.compile(r'fu Rosa|Gazzettino|Rosa Bianca|Croce Bianca|Reggio Emilia|Della Carlina')
def donna(nome):
    if FUORI.search(nome): return ''
    s=re.split(r'\bsucc|\bgià\b|\bal servizio',nome)[0]
    if re.search(r'(?<![-\w])(vedova|ved\.?)(?![\w])',s,re.I) and not re.search(r'alla vedova',nome): return 'vedova'
    if re.search(r'\bSorelle\b',s): return 'sorelle'
    t=re.findall(r"[\wÀ-ÿ']+\.?",s)
    for i in range(1,len(t)):
        if t[i] in NOMI and not (t[i]=='Maria' and i>1 and UOMO.match(t[i-1])) and t[i-1] not in('Santa','S.','Porta','via','di') : return 'nome'
        if t[i] in NOMI and t[i-1]=='di': return 'nome'
    return ''
