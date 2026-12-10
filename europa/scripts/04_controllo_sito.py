"""Passo 4. Lancia il controllo standard del sito (strumenti/controllo.py: parole vietate, ancore, testi piccoli,
scorrimento, forme radiali...) sull'anteprima, usando il server locale sulla porta 8825 invece della 8796.
Uso: python -I -X utf8 04_controllo_sito.py"""
import os, sys
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(R, 'strumenti'))
import sito
sito.LOCALE = 'http://127.0.0.1:8825/'
import controllo
sys.argv = ['controllo.py', '--tutto', 'anteprima/europa']
sys.exit(controllo.main())
