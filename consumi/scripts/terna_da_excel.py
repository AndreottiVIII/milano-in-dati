# Legge le esportazioni Excel scaricate a mano da Davide dal centro download Terna
# (dati.terna.it, "Consumi di energia elettrica per settore", filtro Lombardia + provincia)
# e scrive raw/terna/settori_aggregati.csv (anno, provincia, settore, gwh) per prepara.py.
# Sostituisce scarica_terna.py, che usava il percorso /api/ vietato dal robots.txt di Terna.
# Uso: python -I scripts/terna_da_excel.py [file_di_uscita] [anno_massimo]
import csv, os, re, sys
import openpyxl

QUI = os.path.dirname(os.path.abspath(__file__))
CARTELLA = os.path.join(QUI, '..', 'raw', 'terna_manuale_2026-12-01')
FILE = {'Milano': 'Consumo_GWh_1.xlsx', 'Monza e della Brianza': 'Consumo_GWh_monza.xlsx'}

def leggi(nome, provincia):
    ws = openpyxl.load_workbook(os.path.join(CARTELLA, nome)).worksheets[0]
    righe = list(ws.iter_rows(values_only=True))
    filtro = righe[0][0] or ''
    if provincia not in filtro:
        sys.exit(f'{nome}: il filtro "{filtro}" non riguarda {provincia}')
    i = next(k for k, r in enumerate(righe) if r and r[0] == 'Anno')
    for r in righe[i + 1:]:
        if r and isinstance(r[0], int):
            yield r[0], provincia, r[1], float(r[2])

def main():
    uscita = sys.argv[1] if len(sys.argv) > 1 else os.path.join(QUI, '..', 'raw', 'terna', 'settori_aggregati.csv')
    massimo = int(sys.argv[2]) if len(sys.argv) > 2 else 9999
    somme = {}
    for prov, nome in FILE.items():
        for anno, p, settore, gwh in leggi(nome, prov):
            if anno <= massimo:
                somme[(anno, p, settore)] = somme.get((anno, p, settore), 0) + gwh
    ordine = ['Agricoltura', 'Domestico', 'Industria', 'Servizi']
    with open(uscita, 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f)
        w.writerow(['anno', 'provincia', 'settore', 'gwh'])
        for k in sorted(somme, key=lambda k: (k[0], k[1], ordine.index(k[2]) if k[2] in ordine else 9)):
            w.writerow([k[0], k[1], k[2], round(somme[k], 3)])
    print('Scritto', uscita, len(somme), 'righe')

if __name__ == '__main__':
    main()
