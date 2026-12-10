"""Chiave stabile delle vie (correzione del 10/12/2026).
Il filone 7 (bici-auto-mezzi) identifica una via con una coppia (tipo, frozenset di parole), ad es. ('corso', frozenset({'aires', 'buenos'})).
Scritta come testo con str(), l'ordine delle parole dentro il frozenset cambia da un'esecuzione all'altra di Python (casualita' degli hash):
la stessa via aveva due chiavi diverse nel file degli incidenti e in quello delle lunghezze, e l'unione perdeva le vie con 2 o piu' parole.
Qui la chiave diventa un testo con le parole ORDINATE e unite da '|': 'corso|aires|buenos'. La funzione e' idempotente (una chiave gia' stabile resta uguale).
Uso: from chiave import chiave_via   (negli script: sys.path.insert(0, cartella degli script), perche' con python -I la cartella dello script non e' nel percorso)."""
import ast


def _piatta(nodo):
    """Restituisce l'elenco di pezzi: le stringhe tuple nell'ordine, i frozenset/set ordinati."""
    if isinstance(nodo, ast.Constant):
        return ['' if nodo.value is None else str(nodo.value)]
    if isinstance(nodo, ast.Tuple):
        out = []
        for e in nodo.elts:
            out += _piatta(e)
        return out
    if isinstance(nodo, ast.Set):
        return sorted(str(e.value) for e in nodo.elts)
    if isinstance(nodo, ast.Call) and getattr(nodo.func, 'id', '') == 'frozenset':
        return _piatta(nodo.args[0]) if nodo.args else []
    raise ValueError('chiave via non riconosciuta')


def _da_oggetto(k):
    if k is None:
        return []
    if isinstance(k, (set, frozenset)):
        return sorted(str(e) for e in k)
    if isinstance(k, (tuple, list)):
        out = []
        for e in k:
            out += ['' if e is None else str(e)] if not isinstance(e, (tuple, list, set, frozenset)) else _da_oggetto(e)
        return out
    return [str(k)]


def chiave_via(k):
    """k: tupla/frozenset (dal pickle) oppure testo (dai CSV). Restituisce il testo stabile; '' se manca."""
    if k is None or (isinstance(k, float) and k != k):
        return ''
    if isinstance(k, str):
        s = k.strip()
        if s in ('', 'None', 'nan'):
            return ''
        if not s.startswith('('):          # gia' stabile
            return s
        parti = _piatta(ast.parse(s, mode='eval').body)
    else:
        parti = _da_oggetto(k)
    return '|'.join(parti)
