"""
03_sindaci.py
FONTE: Wikipedia it "Sindaci di Milano" (CC BY-SA 4.0), https://it.wikipedia.org/wiki/Sindaci_di_Milano
  scaricata il 1/12/2026 in raw/wp_sindaci_milano.txt. Date di inizio/fine mandato lette dalla
  tabella "Repubblica Italiana (dal 1946)" e dalla linea temporale.
METODO: la tabella e' trascritta a mano qui sotto (poche righe) e il programma assegna a ogni anno
  il sindaco in carica il 7 dicembre. Casi di transizione annotati.
USCITA: dati/sindaci.csv (anno, sindaco, partito, nota, fonte)
"""
import csv, os
from datetime import date
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# (nome, partito, inizio, fine)  (fine = giorno in cui cessa)
M = [
 ("Antonio Greppi", "PSI", date(1945,4,27), date(1951,6,25)),
 ("Virgilio Ferrari", "PSDI", date(1951,6,25), date(1961,1,21)),
 ("Gino Cassinis", "PSDI", date(1961,1,21), date(1964,1,13)),
 ("Pietro Bucalossi", "PSDI", date(1964,2,17), date(1967,11,16)),
 ("Aldo Aniasi", "PSI", date(1967,11,16), date(1976,5,12)),
 ("Carlo Tognoli", "PSI", date(1976,5,12), date(1986,12,21)),
 ("Paolo Pillitteri", "PSI", date(1986,12,21), date(1992,1,18)),
 ("Giampiero Borghini", "PSI", date(1992,1,18), date(1993,3,11)),
 ("Marco Formentini", "Lega Nord", date(1993,6,21), date(1997,5,12)),
 ("Gabriele Albertini", "Forza Italia", date(1997,5,12), date(2006,5,30)),
 ("Letizia Moratti", "indipendente/PdL", date(2006,5,30), date(2011,6,1)),
 ("Giuliano Pisapia", "indipendente", date(2011,6,1), date(2016,6,21)),
 ("Giuseppe Sala", "indipendente", date(2016,6,21), date(2030,1,1)),
]
NOTE = {
 1967: "Bucalossi dimesso il 16/11/1967; Aniasi eletto il 13/12/1967 (Wikipedia riporta 16/11 nella linea temporale e 13/12 nella tabella). Il 7/12 era in carica solo la giunta dimissionaria: assegnato a Bucalossi.",
 1964: "Cassinis morto il 13/1/1964; Bucalossi dal 17/2/1964.",
 1986: "Tognoli sfiduciato il 19/12/1986, in carica il 7/12.",
 1987: "Pillitteri dimessosi il 15/12/1987, in carica il 7/12.",
 1991: "Pillitteri dimessosi il 2/1/1992, in carica il 7/12/1991.",
 1992: "Borghini (giunta sfiduciata nel 1993).",
 2026: "Sala 'in carica' nella fonte; mandato in scadenza 2026-27.",
}
rows = []
for y in range(1946, 2027):
    d = date(y, 12, 7)
    c = [m for m in M if m[2] <= d < m[3]]
    assert len(c) == 1, (y, c)
    if y == 1967:
        c = [m for m in M if m[0] == "Pietro Bucalossi"]
    rows.append([y, c[0][0], c[0][1], NOTE.get(y, ""), "https://it.wikipedia.org/wiki/Sindaci_di_Milano"])
os.makedirs(os.path.join(BASE, "dati"), exist_ok=True)
with open(os.path.join(BASE, "dati", "sindaci.csv"), "w", encoding="utf-8", newline="") as f:
    w = csv.writer(f); w.writerow(["anno","sindaco","partito","nota","fonte"]); w.writerows(rows)
print(len(rows), "anni")
