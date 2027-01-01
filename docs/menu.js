/* Menu del sito "Milano in dati": barra in cima a ogni pagina, con il link alla home
   e l'elenco di tutte le sezioni. Nessuna dipendenza.
   Ogni pagina lo carica con:  <script src="../menu.js" defer></script>  (sulla home: menu.js).

   >>> QUANDO SI AGGIUNGE (O SI RINOMINA) UNA PAGINA: si scrive solo in docs/temi.json, poi si lancia
   >>> python -I -X utf8 strumenti/pagine.py, che riscrive TEMI e SEZIONI qui sotto e l'elenco di tutte le pagine.
   >>> Vedi strumenti/MENU_README.md.
   Versione di prova: se questo file si chiama menu-v3.js (o menu-vN.js), legge indice_ricerca-v3.json se c'è. */
(function () {
  'use strict';

  // Testo statico per chi non ha JavaScript (strumenti/statico.py): con JavaScript la pagina lo ridisegna da sola, quindi si toglie.
  Array.prototype.forEach.call(document.querySelectorAll('.statico'), function (x) { if (x.parentNode) x.parentNode.removeChild(x); });

  // Articoli davanti ai numeri che si leggono con una vocale (otto, undici, ottanta, ottocento):
  // "il 8%" -> "l'8%", "del 11" -> "dell'11". Vale anche per i testi che le pagine scrivono dopo, nei grafici.
  var RX_ART = /(^|[^A-Za-zÀ-ÿ'’])(il|Il|del|Del|al|Al|dal|Dal|nel|Nel|sul|Sul) ((?:8\d{0,2}|11)(?:\.\d{3})*(?:,\d+)?)(?![\d])/g;
  function articolo(m, pre, a, n) { return pre + (a === 'il' ? 'l’' : a === 'Il' ? 'L’' : a + 'l’') + n; }
  function sistemaArticoli(radice) {
    if (!radice || !document.createTreeWalker) return;
    var w = document.createTreeWalker(radice, NodeFilter.SHOW_TEXT, null, false), t;
    while ((t = w.nextNode())) {
      var v = t.nodeValue;
      if (v && /\d/.test(v) && /(il|el|al|ul) (8|11)/i.test(v)) {
        var nv = v.replace(RX_ART, articolo);
        if (nv !== v) t.nodeValue = nv;
      }
    }
  }
  function avviaArticoli() {
    sistemaArticoli(document.body);
    if (!window.MutationObserver) return;
    var attesa = false;
    new MutationObserver(function () {
      if (attesa) return; attesa = true;
      (window.requestAnimationFrame || setTimeout)(function () { attesa = false; sistemaArticoli(document.body); });
    }).observe(document.body, { childList: true, subtree: true, characterData: true });
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', avviaArticoli); else avviaArticoli();

  /*pagine*/
  // GENERATO da strumenti/pagine.py a partire da docs/temi.json: non modificare a mano (si riscrive da solo).
  // path = cartella della pagina, relativa a docs/ (con la barra finale); tema = id in TEMI; d = descrizione
  var TEMI = [
    { id: 'clima', nome: 'Clima e ambiente', colore: '#E30613', testo: '#fff' },
    { id: 'casa', nome: 'Casa', colore: '#F58220', testo: '#000' },
    { id: 'persone', nome: 'Persone', colore: '#00A651', testo: '#000' },
    { id: 'soldi', nome: 'Soldi e lavoro', colore: '#00A19A', testo: '#000' },
    { id: 'muoversi', nome: 'Muoversi', colore: '#FFD500', testo: '#000' },
    { id: 'servizi', nome: 'Servizi', colore: '#0072BC', testo: '#fff' },
    { id: 'sicurezza', nome: 'Sicurezza e giustizia', colore: '#E6007E', testo: '#fff' },
    { id: 'cultura', nome: 'Cultura e memoria', colore: '#7B3FA0', testo: '#fff' },
    { id: 'politica', nome: 'Politica', colore: '#8C5A32', testo: '#fff' },
    { id: 'strumenti', nome: 'Strumenti', colore: '#000000', testo: '#fff' },
    { id: 'guide', nome: 'Riepiloghi e guide', colore: '#5f6673', testo: '#fff', fuori: true }
  ];
  var SEZIONI = [
    { path: 'acqua-del-sindaco/', label: 'Acqua del sindaco', tema: 'clima', d: 'com\'è l\'acqua del rubinetto nella tua zona' },
    { path: 'fogne/', label: 'Acqua e fogne', tema: 'clima', d: 'dove va l’acqua che scarichi: depuratori, fiumi, piene del Seveso e quanto si paga' },
    { path: 'acqua-sotto/', label: 'L’acqua sotto Milano', tema: 'clima', d: 'i pozzi nella falda, quelli delle pompe di calore e che cosa c’è in quell’acqua' },
    { path: 'alberi/', label: 'Alberi della città', tema: 'clima', d: 'gli alberi del Comune quartiere per quartiere' },
    { path: 'natura/', label: 'Gli animali e le piante di Milano', tema: 'clima', d: 'le segnalazioni di animali e piante: quali specie, in che mese, in quale quartiere, chi è arrivato da fuori' },
    { path: 'aria/', label: 'Aria', tema: 'clima', d: 'le centraline di Milano, inquinante per inquinante' },
    { path: 'cielo/', label: 'Il cielo di Milano', tema: 'clima', d: 'le eclissi di Sole viste dal Duomo dal 1763 al 2100, quante stelle restano di notte e quando si vedono le costellazioni' },
    { path: 'data-center/', label: 'I data center attorno a Milano', tema: 'clima', d: 'dove sono i data center, quanta potenza hanno e quanti ne arrivano' },
    { path: 'milano-agricola/', label: 'Milano agricola', tema: 'clima', d: 'riso e vigne: i campi dentro la città, i comuni del riso, la vendemmia e il vino' },
    { path: 'europa/', label: 'Milano tra le città d’Europa', tema: 'clima', d: 'caldo, aria, CO2 e verde contro le grandi città europee' },
    { path: 'natale/', label: 'Natale a Milano', tema: 'clima', d: 'che tempo ha fatto a Milano il 25 dicembre dal 1763, e quante volte ha nevicato a Natale' },
    { path: 'neve-e-nebbia/', label: 'Neve e nebbia', tema: 'clima', d: 'quanti giorni di neve e di nebbia dagli anni Cinquanta' },
    { path: 'verde/', label: 'Parchi e verde', tema: 'clima', d: 'quanto verde pubblico ha ogni quartiere e quanto è lontano' },
    { path: 'pollini/', label: 'Pollini', tema: 'clima', d: 'le stagioni delle allergie nella pianura attorno a Milano' },
    { path: 'proverbi/', label: 'I proverbi alla prova', tema: 'clima', d: 'merla, San Martino, Natale e Pasqua contro 263 anni di temperature' },
    { path: 'consumi/', label: 'Quanta corrente, quanta acqua', tema: 'clima', d: 'la corrente di Milano giorno per giorno, il caldo e l’acqua' },
    { path: 'milano-trema/', label: 'Quante volte Milano ha tremato', tema: 'clima', d: 'i terremoti sentiti in città dal 1065 al 2016' },
    { path: 'pioggia/', label: 'Quanto piove', tema: 'clima', d: 'la pioggia a Milano dal 1858, i giorni record e i pluviometri che sbagliano' },
    { path: 'sole/', label: 'Quanto sole prende Milano', tema: 'clima', d: 'quanti giorni sereni e grigi ha Milano, e che cielo c’era il giorno che scegli' },
    { path: 'suolo/', label: 'Quanto suolo si consuma', tema: 'clima', d: 'il suolo cementato dal 2006, quartiere per quartiere e nella Città metropolitana' },
    { path: 'vibrazioni/', label: 'Il respiro di Milano', tema: 'clima', d: 'il sismografo sente il ritmo della città: la notte, il mattino, Ferragosto e il lockdown' },
    { path: 'rifiuti/', label: 'Rifiuti e differenziata', tema: 'clima', d: 'quanti rifiuti fa Milano, quanto ricicla e quanto costa, dal 2010' },
    { path: 'rumore/', label: 'Il rumore di Milano', tema: 'clima', d: 'quanti vivono con troppo rumore, di giorno e di notte, e da dove viene' },
    { path: 'caldo/', label: 'Isola di calore', tema: 'clima', d: 'di notte la città è più calda della campagna, e non tutta allo stesso modo' },
    { path: 'temperature/', label: 'Temperature', tema: 'clima', d: 'Milano Brera dal 1763 a oggi' },
    { path: 'bonifiche/', label: 'La terra da pulire', tema: 'clima', d: 'i terreni inquinati da fabbriche, distributori e rifiuti: quanti, dove, quanti già bonificati' },
    { path: 'vento/', label: 'Il vento che non c\'è', tema: 'clima', d: 'quanti giorni soffia il vento a Milano, da dove arriva e che cosa succede allo smog quando si ferma' },
    { path: 'affitti-brevi/', label: 'Affitti brevi', tema: 'casa', d: 'quante case vanno ai turisti, dove, e chi le gestisce' },
    { path: 'case-popolari/', label: 'Case popolari vuote', tema: 'casa', d: 'quante sono, quante sono vuote e perché' },
    { path: 'case-vuote/', label: 'Case senza residenti', tema: 'casa', d: 'quante case non sono abitate da residenti, e dove' },
    { path: 'storia-case/', label: 'Le case vuote', tema: 'casa', d: 'una storia in otto passi: case senza residenti, case popolari vuote, affitti brevi, sfratti, case nuove' },
    { path: 'catasto/', label: 'Il catasto', tema: 'casa', d: 'case signorili, popolari, negozi, uffici e box, e quanto valgono per il catasto' },
    { path: 'storia-centro/', label: 'Il centro cambia', tema: 'casa', d: 'una storia in nove passi: case senza residenti, affitti brevi, residenti, prezzi, scuole nei primi 2 km dal Duomo' },
    { path: 'permettersi/', label: 'Chi può permettersi dove', tema: 'casa', d: 'l\'affitto pesa più del 30% dello stipendio netto? Quartiere per quartiere, da soli o in coppia' },
    { path: 'caldaie/', label: 'Come si scalda Milano', tema: 'casa', d: 'le caldaie nel catasto regionale: condensazione, teleriscaldamento e quelle a gasolio' },
    { path: 'costruzioni/', label: 'Dove si costruisce', tema: 'casa', d: 'nuovi edifici e abitazioni dal 2014, quartiere per quartiere' },
    { path: 'palazzi/', label: 'Età dei palazzi', tema: 'casa', d: 'quando sono state costruite le case, quartiere per quartiere' },
    { path: 'eta-palazzi/', label: 'L’età di ogni palazzo', tema: 'casa', d: 'la mappa di Milano edificio per edificio, colorata per epoca di costruzione' },
    { path: 'prezzi-case/', label: 'Prezzi delle case', tema: 'casa', d: 'quanto costa comprare e affittare in ogni zona, dal 2006 a oggi' },
    { path: 'rigenerazione/', label: 'Progetti di rigenerazione', tema: 'casa', d: 'le aree in trasformazione del piano urbanistico, il suolo e i prezzi' },
    { path: 'case-energia/', label: 'Quanto consumano le case', tema: 'casa', d: 'classi energetiche delle case per epoca e quartiere' },
    { path: 'altezze/', label: 'Quanto è alta Milano', tema: 'casa', d: 'quanto sono alti i palazzi, quartiere per quartiere, e dove la città è cresciuta in altezza' },
    { path: 'sfratti/', label: 'Gli sfratti', tema: 'casa', d: 'ordini di sfratto dal 2001, Milano contro le altre città' },
    { path: 'fondi-quartieri/', label: 'Soldi per i quartieri popolari', tema: 'casa', d: 'PNRR e fondi europei per le case popolari e i quartieri: quanto, dove, a che punto' },
    { path: 'anno-covid/', label: 'L’anno del Covid', tema: 'persone', d: 'cosa ha fatto il 2020 a Milano, dai morti al metrò, e quanto ci ha messo a tornare' },
    { path: 'benessere/', label: 'Benessere ISTAT', tema: 'persone', d: 'dove la Città metropolitana va meglio e peggio, 76 indicatori' },
    { path: 'censimenti/', label: 'Censimenti', tema: 'persone', d: 'come è cambiata Milano dal 1861, quartiere per quartiere dal 1991' },
    { path: 'arrivi-partenze/', label: 'Chi arriva e chi lascia', tema: 'persone', d: 'trasferimenti di residenza dal 1972: chi entra e chi esce da Milano' },
    { path: 'come-stanno/', label: 'Come stanno i milanesi', tema: 'persone', d: 'su chi possono contare, che voto danno alla propria vita e quanti vivono da soli, contro Lombardia e Italia' },
    { path: 'comunita/', label: 'Le comunità', tema: 'persone', d: 'le cittadinanze straniere dal 1936, quartiere per quartiere dal 1999' },
    { path: 'coppie/', label: 'Le coppie di Milano', tema: 'persone', d: 'sposate o no, con figli o senza, dello stesso sesso: Milano contro le grandi città e i comuni intorno' },
    { path: 'cause-morte/', label: 'Di cosa si muore a Milano', tema: 'persone', d: 'le cause di morte dal 2010, a parità di età' },
    { path: 'eta/', label: 'Età e centenari', tema: 'persone', d: 'i quartieri più vecchi e più giovani, e i centenari' },
    { path: 'hinterland/', label: 'Hinterland', tema: 'persone', d: 'i 187 comuni intorno a Milano: abitanti, stranieri, pendolari, età, redditi, voto e metropolitana' },
    { path: 'matrimoni/', label: 'Matrimoni e separazioni', tema: 'persone', d: 'in chiesa o in Comune dal 1948, unioni civili, divorzi' },
    { path: 'felicita/', label: 'I milanesi sono felici?', tema: 'persone', d: 'il voto alla propria vita nelle 27 città più grandi, grandi città contro paesi, come si passa il tempo' },
    { path: 'dopo-il-2019/', label: 'Milano dopo il 2019', tema: 'persone', d: '32 misure messe in fila con 2019 = 100: accostamenti, non cause' },
    { path: 'chiesa/', label: 'Milano e la Chiesa', tema: 'persone', d: 'ora di religione, matrimoni, preti, offerte e altre fedi a Milano; messa e otto per mille in Lombardia' },
    { path: 'chilometri-duomo/', label: 'Milano per chilometri dal Duomo', tema: 'persone', d: 'i numeri dei quartieri letti per distanza dal Duomo' },
    { path: 'morti/', label: 'Morti giorno per giorno', tema: 'persone', d: 'dal 2011, il Covid, le ondate di caldo' },
    { path: 'nascite/', label: 'Nascite e mamme', tema: 'persone', d: 'dove nascono più bambini, quartiere per quartiere, dal 2003' },
    { path: 'oltre-il-reddito/', label: 'Oltre il reddito', tema: 'persone', d: 'Dove si vota meno si muore di più, anche a parità di reddito: cosa il reddito per CAP non vede.' },
    { path: 'divisa/', label: 'Quanto è divisa Milano', tema: 'persone', d: 'ricchi e poveri, italiani e stranieri, vecchi e giovani: quanto vivono separati, dal 1999' },
    { path: 'speranza-vita/', label: 'Quanto si vive', tema: 'persone', d: 'la speranza di vita quartiere per quartiere, stimata dai decessi' },
    { path: 'senza-dimora/', label: 'Senza dimora', tema: 'persone', d: 'quante persone sono iscritte all’anagrafe senza dimora, chi sono e come va nelle altre città' },
    { path: 'appalti/', label: 'Appalti pubblici', tema: 'soldi', d: 'cinque cose da guardare negli appalti degli enti milanesi, 2019-2025' },
    { path: 'bilancio-comune/', label: 'Bilancio del Comune', tema: 'soldi', d: 'dove vanno i soldi del Comune e da dove arrivano, dal 2015 a oggi; le multe dal 1998' },
    { path: 'infortuni/', label: 'Chi si fa male al lavoro', tema: 'soldi', d: 'infortuni sul lavoro in provincia di Milano dal 2010' },
    { path: 'centri-commerciali/', label: 'La cintura dei centri commerciali', tema: 'soldi', d: 'i grandi negozi a Milano e attorno: dove stanno, a che distanza dal Duomo, e quali dell\'elenco regionale non sono mai stati aperti' },
    { path: 'dehors/', label: 'I dehors del Covid', tema: 'soldi', d: 'i tavolini all\'aperto dati a bar e ristoranti nel 2020 e 2021, e cosa resta oggi: dove, quanti metri quadri, quanta carreggiata, quanto incassa il Comune' },
    { path: 'cinque-per-mille/', label: 'Dove va il 5 per mille', tema: 'soldi', d: 'quanto del 5 per mille va agli enti con sede a Milano, chi lo prende e come è cambiato dal 2019 al 2025' },
    { path: 'grandi-aziende/', label: 'Le grandi aziende stanno a Milano', tema: 'soldi', d: 'le sedi con 250 addetti o più, per settore e per comune, e quanto produce ogni addetto' },
    { path: 'occupazione/', label: 'Il lavoro che c’è', tema: 'soldi', d: 'chi lavora, quanto durano i contratti, donne e uomini, giovani' },
    { path: 'lavoro/', label: 'Il lavoro per quartiere', tema: 'soldi', d: 'occupati, disoccupati, pensionati e casalinghe dal 1991, quartiere per quartiere' },
    { path: 'bruxelles/', label: 'Milano a Bruxelles', tema: 'soldi', d: 'le organizzazioni milanesi nel registro delle lobby dell\'UE: peso, ricambio, temi e fondi' },
    { path: 'economia/', label: 'Milano in Italia e in Europa', tema: 'soldi', d: 'quanto pesa l’economia di Milano sull’Italia e in Europa, e il lavoro dalle fabbriche agli uffici' },
    { path: 'classifiche/', label: 'Milano nelle classifiche del mondo', tema: 'soldi', d: 'dove sta Milano nelle classifiche delle città: turismo, finanza, studenti, qualità della vita, ambiente, innovazione, con il link alla fonte di ogni posizione' },
    { path: 'imprese/', label: 'Imprese che nascono e muoiono', tema: 'soldi', d: 'iscrizioni e chiusure di imprese per settore dal 2000' },
    { path: 'negozi/', label: 'I negozi di Milano', tema: 'soldi', d: 'quanti negozi ci sono, dove e di che tipo, e i mercati' },
    { path: 'olimpiadi/', label: 'Le Olimpiadi, a cose fatte', tema: 'soldi', d: 'le 98 opere dei Giochi: quante sono finite, dove sono, quanto costano' },
    { path: 'costo-vita/', label: 'Quanto costa vivere', tema: 'soldi', d: 'caffè, biglietto, luce, benzina e affitto, dal 2005' },
    { path: 'pensioni/', label: 'Quanto prendono i pensionati', tema: 'soldi', d: 'le pensioni per fascia, uomini e donne, Milano contro le altre province, dal 2015' },
    { path: 'laurea/', label: 'Quanto vale una laurea a Milano', tema: 'soldi', d: 'la paga oraria per titolo di studio: Milano contro le 107 province' },
    { path: 'redditi/', label: 'Redditi dal 2000', tema: 'soldi', d: 'quanto dichiarano i milanesi, contro l\'Italia e le altre città' },
    { path: 'spesa-sociale/', label: 'La spesa sociale del Comune', tema: 'soldi', d: 'quanto spende il Comune per i servizi sociali, per chi e quanto pagano gli utenti, contro le altre grandi città' },
    { path: 'tasse/', label: 'Tasse', tema: 'soldi', d: 'quanto incassa il Comune, quanto paga un milanese, l’IRPEF allo Stato e cosa resta da incassare' },
    { path: 'turisti/', label: 'Turisti', tema: 'soldi', d: 'da dove arrivano, dal 2000' },
    { path: 'aeroporti/', label: 'Aeroporti', tema: 'muoversi', d: 'passeggeri e merci di Linate, Malpensa e Bergamo dal 1994' },
    { path: 'area-c/', label: 'Area C', tema: 'muoversi', d: 'quante auto entrano in centro, giorno per giorno dal 2016' },
    { path: 'auto/', label: 'Le auto dei milanesi', tema: 'muoversi', d: 'quante auto, di che tipo, quanto inquinano, dal 2007' },
    { path: 'bici-auto-mezzi/', label: 'Bici, auto o mezzi', tema: 'muoversi', d: 'chi arriva prima, da ogni punto della città' },
    { path: 'bici/', label: 'BikeMi e bici', tema: 'muoversi', d: 'bike sharing, e-bike e piste ciclabili dal 2011' },
    { path: 'voli/', label: 'Dove si vola da Milano', tema: 'muoversi', d: 'verso quali città partono i voli da Linate, Malpensa e Bergamo, e come è cambiata la mappa dal 2004' },
    { path: 'merci/', label: 'Le merci di Milano', tema: 'muoversi', d: 'i furgoni e i camion che entrano in città, che cosa scaricano e quanto pesa' },
    { path: 'metro/', label: 'Il metrò', tema: 'muoversi', d: 'la rete cresce, i passeggeri no' },
    { path: 'm4/', label: 'Milano con e senza la M4', tema: 'muoversi', d: 'scegli il quartiere: minuti e persone raggiungibili, con la metropolitana blu e senza' },
    { path: 'sharing/', label: 'Monopattini, scooter e auto in condivisione', tema: 'muoversi', d: 'quanto si usano i mezzi in condivisione, dal 2011 a oggi' },
    { path: 'incroci/', label: 'Incroci e incidenti', tema: 'muoversi', d: 'dove si concentrano gli incidenti, incrocio per incrocio, dal 2010' },
    { path: 'parcheggi/', label: 'Parcheggi', tema: 'muoversi', d: 'quanto spazio della città è dato alle auto ferme (stime)' },
    { path: 'pendolari/', label: 'Pendolari', tema: 'muoversi', d: 'chi entra ogni giorno a Milano per lavorare o studiare, dal 1991' },
    { path: 'attesa-fermata/', label: 'Quanto aspetti alla fermata', tema: 'muoversi', d: 'ogni quanto passa un mezzo, ora per ora, linea per linea e quartiere per quartiere' },
    { path: 'velocita/', label: 'Quanto vanno veloci tram e bus', tema: 'muoversi', d: 'la velocità di ogni tratto di tram, filobus e bus secondo l’orario, ora per ora' },
    { path: 'scioperi/', label: 'Scioperi dei mezzi', tema: 'muoversi', d: 'c’era sciopero quel giorno? dal 2014 i giorni che hanno toccato metro, tram e bus' },
    { path: 'taxi/', label: 'Taxi e NCC', tema: 'muoversi', d: 'quante licenze, quante elettriche o ibride, il confronto con l\'Europa, le chiamate senza risposta e le tariffe' },
    { path: 'stazioni/', label: 'I treni e le stazioni', tema: 'muoversi', d: 'chi è tornato a prendere il treno dopo il Covid, stazione per stazione' },
    { path: 'viaggio-linea/', label: 'Un viaggio in tram', tema: 'muoversi', d: 'percorri una linea fermata per fermata e guarda come cambia la città' },
    { path: 'antenne/', label: 'Antenne dei cellulari', tema: 'servizi', d: 'quante sono, dove sono, di chi sono' },
    { path: 'terzo-settore/', label: 'Associazioni e terzo settore', tema: 'servizi', d: 'quanti enti del terzo settore ci sono a Milano e di che tipo' },
    { path: 'biblioteche/', label: 'Biblioteche', tema: 'servizi', d: 'cosa prendono in prestito i milanesi, dal 2013' },
    { path: 'cani/', label: 'Cani di Milano', tema: 'servizi', d: 'le 423 aree cani, quartiere per quartiere, e quello che non si sa' },
    { path: 'anziani/', label: 'Chi si prende cura degli anziani', tema: 'servizi', d: 'quanti posti in RSA ci sono per chi ha 80 anni o più, quartiere per quartiere, nell’hinterland e nelle province lombarde' },
    { path: 'citta-15-minuti/', label: 'La città dei 15 minuti', tema: 'servizi', d: 'quanti servizi si raggiungono a piedi, quartiere per quartiere' },
    { path: 'fuori-sede/', label: 'Fuori sede', tema: 'servizi', d: 'gli studenti da fuori Lombardia negli atenei milanesi: il sorpasso dell\'estero sul Sud, gli atenei, le altre città, i posti letto' },
    { path: 'universita/', label: 'Università', tema: 'servizi', d: 'quanti studenti, da dove arrivano e cosa studiano, dal 2000 a oggi' },
    { path: 'medici-farmacie/', label: 'Medici e farmacie', tema: 'servizi', d: 'medici di famiglia, pediatri e farmacie quartiere per quartiere' },
    { path: 'sport/', label: 'Impianti sportivi', tema: 'servizi', d: 'palestre, piscine e campi: dove sono e chi li ha vicino' },
    { path: 'ivg/', label: 'Interruzioni di gravidanza', tema: 'servizi', d: 'quante sono, quanto si aspetta, con quale metodo: l\'accesso al servizio in provincia di Milano dal 2010' },
    { path: 'ospedali/', label: 'Ospedali', tema: 'servizi', d: 'posti letto, pubblici e privati, e quanto si cammina fino al pronto soccorso, e gli studi clinici sui farmaci' },
    { path: 'poverta-educativa/', label: 'Povertà educativa', tema: 'servizi', d: 'nidi, tempo pieno, mense e dispersione scolastica: Milano contro le altre città' },
    { path: 'scuole/', label: 'Scuole', tema: 'servizi', d: 'iscritti, quartieri che si svuotano, scuola per scuola' },
    { path: 'scuole-domani/', label: 'Scuole di domani', tema: 'servizi', d: 'quanti alunni ci saranno da qui al 2034, quartiere per quartiere' },
    { path: 'case-servizi-reddito/', label: 'Servizi e prezzi delle case', tema: 'servizi', d: 'i servizi sotto casa fanno il prezzo?' },
    { path: 'telefoni-pubblici/', label: 'Telefoni pubblici', tema: 'servizi', d: 'quanti telefoni pubblici restano a Milano, dove sono e la storia del progetto saltato' },
    { path: 'beni-confiscati/', label: 'Beni confiscati', tema: 'sicurezza', d: 'case, negozi e aziende tolti alla mafia, e che fine hanno fatto' },
    { path: 'carceri/', label: 'Le carceri di Milano', tema: 'sicurezza', d: 'San Vittore, Opera, Bollate e Beccaria: detenuti e posti dal 2019' },
    { path: 'tar/', label: 'Chi fa ricorso al TAR', tema: 'sicurezza', d: 'i ricorsi al tribunale amministrativo: su cosa, quanti, il salto degli insegnanti, gli appalti, Milano e gli altri TAR' },
    { path: 'omicidi/', label: 'Gli omicidi', tema: 'sicurezza', d: 'omicidi dal 1983, area milanese contro le altre città' },
    { path: 'reati/', label: 'Reati denunciati', tema: 'sicurezza', d: 'cosa dicono davvero i numeri delle denunce, dal 2004' },
    { path: 'reati-citta/', label: 'Reati e sicurezza in città', tema: 'sicurezza', d: 'violenza in famiglia, stalking e quanto ci si sente sicuri, Milano contro le altre città' },
    { path: 'tribunale/', label: 'Il tribunale di Milano', tema: 'sicurezza', d: 'quanto durano le cause, contro gli altri tribunali' },
    { path: 'violenza-donne/', label: 'Violenza contro le donne', tema: 'sicurezza', d: 'chiamate al 1522, centri antiviolenza e case rifugio' },
    { path: 'violenza-politica/', label: 'Violenza politica', tema: 'sicurezza', d: 'stragi, attentati e omicidi politici a Milano dal 1919 al 2019' },
    { path: 'bombardamenti/', label: 'Agosto 1943: la Milano bombardata', tema: 'cultura', d: 'dove caddero le bombe e quali edifici oggi non esistono più' },
    { path: 'beni-culturali/', label: 'Beni culturali', tema: 'cultura', d: 'le opere e i beni di Milano nel Catalogo generale' },
    { path: 'botteghe/', label: 'Botteghe storiche', tema: 'cultura', d: 'i negozi con più di 50 anni: dove sono e quali chiudono' },
    { path: 'cinema-spariti/', label: 'Cinema spariti', tema: 'cultura', d: 'le sale di Milano aperte e chiuse dal 1896' },
    { path: 'ristoranti/', label: 'Cosa si mangia', tema: 'cultura', d: 'ristoranti e cucine quartiere per quartiere' },
    { path: 'madonnina/', label: 'Da dove si vede la Madonnina', tema: 'cultura', d: 'da quali strade si vede ancora la Madonnina, quanto la nascondono le torri e quanto è salita Milano sopra la sua testa' },
    { path: 'derby/', label: 'Il derby', tema: 'cultura', d: 'tutti i derby Inter-Milan dal 1909' },
    { path: 'vie/', label: 'Donne nelle vie', tema: 'cultura', d: 'quante strade portano il nome di una donna' },
    { path: 'luoghi-cercati/', label: 'Luoghi più cercati', tema: 'cultura', d: 'cosa legge il mondo su Milano, da Wikipedia' },
    { path: 'milanese/', label: 'Il milanese', tema: 'cultura', d: 'le lingue di prima nei nomi dei paesi e nelle parole del lombardo' },
    { path: 'milano-1881/', label: 'Milano 1881, via per via', tema: 'cultura', d: 'chi lavorava nella tua via nel 1881: botteghe, studi e mestieri da una guida commerciale' },
    { path: 'prima-di-milano/', label: 'Milano prima di Milano', tema: 'cultura', d: 'la città dal 1783 al 2021 nei vecchi volumi di statistica: ruota degli esposti, colera, borghi fuori dalle mura, spagnola, fabbriche, auto del 1904, case di una stanza, bagno in casa' },
    { path: 'milano-raccontata/', label: 'Milano raccontata', tema: 'cultura', d: 'i luoghi della città nei film e nei libri' },
    { path: 'mura/', label: 'Le mura invisibili', tema: 'cultura', d: 'se i Bastioni dividono ancora Milano: laureati, locali, voto, prezzi, CAP' },
    { path: 'musei/', label: 'Musei', tema: 'cultura', d: 'visitatori dei musei di Milano, da Brera al Cenacolo ai civici' },
    { path: 'nomi-fermate/', label: 'Nomi delle fermate', tema: 'cultura', d: 'a chi sono intitolate le stazioni del metro' },
    { path: 'peste/', label: 'La peste del 1630', tema: 'cultura', d: 'i morti giorno per giorno e parrocchia per parrocchia, dai registri dell’epoca' },
    { path: 'targhe/', label: 'Lapidi e targhe', tema: 'cultura', d: 'chi ricordano i muri di Milano, e quante targhe i dati aperti non vedono' },
    { path: 'pietre-inciampo/', label: 'Pietre d\'inciampo', tema: 'cultura', d: 'le persone deportate che le pietre ricordano, strada per strada' },
    { path: 'scala/', label: 'La Scala', tema: 'cultura', d: 'dal 1778 a oggi, e dal 1943 serata per serata: cosa c’era quella sera' },
    { path: 'statue/', label: 'Statue e monumenti', tema: 'cultura', d: 'chi celebrano le statue e i monumenti di Milano' },
    { path: 'ambrogini/', label: 'Tutti gli Ambrogini', tema: 'cultura', d: 'chi ha ricevuto le civiche benemerenze dal 1946 a oggi: donne, enti, mestieri, sindaci' },
    { path: 'aula/', label: 'Chi c’è in aula a Palazzo Marino', tema: 'politica', d: 'presenze e voti nome per nome dei consiglieri sulle delibere dal 2021: chi c\'è, chi vota contro il gruppo, le delibere che dividono' },
    { path: 'amministratori/', label: 'Chi governa Milano', tema: 'politica', d: 'sindaci dal 1946, consiglieri e giunta: donne, età, titoli' },
    { path: 'gemellaggi/', label: 'Con chi è gemellata Milano', tema: 'politica', d: 'le città gemellate secondo il Comune: quando sono state firmate, cosa si fa davvero, l\'elenco che cambia e le città che compaiono solo su Wikidata' },
    { path: 'consiglio/', label: 'Consiglio comunale', tema: 'politica', d: 'presenze e partecipazione al voto dei consiglieri, 2016-2026' },
    { path: 'elezioni/', label: 'Elezioni', tema: 'politica', d: 'i risultati dal 1913; per zona e per sezione dal 1979, per quartiere dal 2016' },
    { path: 'voto-reddito/', label: 'Voto e reddito', tema: 'politica', d: 'come votano le zone ricche e povere di Milano, dal 2016' },
    { path: 'fonti/', label: 'Fonti e metodo', tema: 'strumenti', d: 'tutte le fonti, le licenze e i limiti delle pagine, in un posto solo' },
    { path: 'quartiere-ideale/', label: 'Il mio quartiere ideale', tema: 'strumenti', d: 'scegli cosa conta per te e scopri quali quartieri ti somigliano' },
    { path: 'indovina-quartiere/', label: 'Indovina il quartiere', tema: 'strumenti', d: 'un gioco: sei indizi dai numeri del sito per riconoscere uno degli 88 quartieri' },
    { path: 'quiz/', label: 'Quante ne sai di Milano?', tema: 'strumenti', d: 'un gioco: dieci domande con i numeri veri della città, anche sul tuo quartiere' },
    { path: 'quartieri-che-cambiano/', label: 'Quartieri che cambiano', tema: 'strumenti', d: 'dove Milano si trasforma più in fretta, con nove segnali' },
    { path: 'il-tuo-anno/', label: 'Il tuo anno', tema: 'strumenti', d: 'scrivi l’anno in cui sei nato: nati, abitanti, coetanei e sposati' },
    { path: 'il-tuo-giorno/', label: 'Il tuo giorno a Milano', tema: 'strumenti', d: 'scrivi una data e vedi che tempo faceva, cosa c’era alla Scala, chi era sindaco' },
    { path: 'quartiere/', label: 'Il tuo quartiere', tema: 'strumenti', d: 'scegli uno degli 88 quartieri e vedi tutti i suoi numeri, anche a confronto con un altro' },
    { path: 'elenco/', label: 'Elenco di tutte le pagine', tema: 'guide', d: 'tutte le pagine del sito in un elenco semplice' },
    { path: 'dati-importanti/', label: 'Milano nei dati più importanti', tema: 'guide', d: 'i numeri che contano di più, in una pagina sola' },
    { path: 'il-sito/', label: 'Il sito: numeri e autore', tema: 'guide', d: 'quante pagine, grafici, numeri e fonti ci sono, e chi ha costruito il sito' }
  ];
  /*/pagine*/

  if (document.getElementById('mid-menu')) return; // già inserito

  // Radice del sito = cartella in cui sta menu.js (funziona anche se il sito è in una sottocartella)
  var script = document.currentScript;
  if (!script) {
    var all = document.getElementsByTagName('script');
    for (var i = 0; i < all.length; i++) {
      if (/(^|\/)menu(-v\d+)?\.js(\?|#|$)/.test(all[i].getAttribute('src') || '')) { script = all[i]; break; }
    }
  }
  var rootUrl = script ? new URL('./', script.src) : new URL('./', location.href);
  // versione di prova (menu-v3.js): usa l'indice di ricerca con lo stesso suffisso, se c'è
  var SUFF = ((script && /menu(-v\d+)\.js/.exec(script.src)) || [])[1] || '';
  // Favicon (Duomo rosso nella ciambella delle linee): la aggiunge se la pagina non ce l'ha
  if (!document.querySelector('link[rel="icon"][href*="favicon.svg"]')) {
    [['icon', 'favicon.svg', 'image/svg+xml'], ['apple-touch-icon', 'apple-touch-icon.png', '']].forEach(function (f) {
      var l = document.createElement('link'); l.rel = f[0]; l.href = new URL(f[1], rootUrl).href; if (f[2]) l.type = f[2];
      document.head.appendChild(l);
    });
  }
  var rootPath = rootUrl.pathname;

  // Sezione corrente: il percorso della pagina, senza "index.html", confrontato con quello di ogni sezione
  var here = location.pathname.replace(/index\.html$/, '');
  // le anteprime (anteprima/<pagina>/) si comportano come la pagina vera: stessi capitoli, stessa voce accesa
  // anteprima/home-v1/ fa da home; anteprima/prova/<pagina>/ (copie di prova) fa da <pagina>
  if (here.indexOf(rootPath + 'anteprima/') === 0) {
    var resto = here.slice((rootPath + 'anteprima/').length), seg = resto.split('/');
    if (/^home-[^\/]*\/$/.test(resto)) resto = '';
    else if (seg.length > 2 && !SEZIONI.some(function (s) { return s.path === seg[0] + '/'; })) resto = seg.slice(1).join('/');
    here = rootPath + resto;
  }
  var current = null;
  var isHome = (here === rootPath);
  for (var j = 0; j < SEZIONI.length; j++) {
    // la pagina e' nella sezione se il suo percorso comincia con quello della sezione (vale anche per le sottopagine, es. scala/prime/)
    if (here === rootPath + SEZIONI[j].path || here.indexOf(rootPath + SEZIONI[j].path) === 0) { current = SEZIONI[j].path; break; }
  }

  var css =
    '#mid-menu{font:15px/1.4 system-ui,"Segoe UI",Arial,sans-serif;color:#000;background:#fff;' +
    'border-bottom:1px solid #000;margin:0;padding:0;box-sizing:border-box;text-align:left;' +
    'position:sticky;top:0;z-index:1500;box-shadow:0 2px 6px rgba(0,0,0,.12)}' +
    '#mid-menu *{box-sizing:border-box}' +
    '#mid-menu .mid-bar{display:flex;flex-wrap:nowrap;align-items:center;justify-content:space-between;' +
    'gap:4px 12px;max-width:1100px;margin:0 auto;padding:6px 16px}' +
    '#mid-menu .mid-b{flex:none;display:inline-flex;align-items:center;gap:5px;font:inherit;font-size:14px;line-height:1.2;' +
    'color:#000;background:#fff;border:1.5px solid #000;border-radius:18px;padding:5px 11px;margin:0;min-height:34px;' +
    'white-space:nowrap;cursor:pointer;text-decoration:none}' +
    '#mid-menu .mid-b:hover{background:#eee;text-decoration:none}' +
    '#mid-menu .mid-home{background:#000;color:#fff;font-weight:700}' +
    '#mid-menu .mid-home:hover{background:#333}' +
    '#mid-menu .mid-lnk[aria-current]{background:#ffe1d6;border-color:#ff5a36}' +
    '#mid-menu .mid-lnks{display:flex;gap:8px;flex:1 1 auto;min-width:0;overflow-x:auto;scrollbar-width:none;-webkit-overflow-scrolling:touch;' +
    '-webkit-mask-image:linear-gradient(90deg,#000 calc(100% - 18px),transparent);mask-image:linear-gradient(90deg,#000 calc(100% - 18px),transparent);padding-right:14px}' +
    '#mid-menu .mid-lnks::-webkit-scrollbar{display:none}' +
    '@media (min-width:640px){#mid-menu .mid-lnks{-webkit-mask-image:none;mask-image:none;padding-right:0}}' +
    '#mid-menu .mid-toggle{margin-left:auto}' +
    '#mid-menu .mid-toggle[aria-expanded=true]{background:#000;color:#fff}' +
    '@media (max-width:480px){#mid-menu .mid-home span{display:none}#mid-menu .mid-lnks{gap:5px}}' +
    '@media (max-width:400px){#mid-menu .mid-bar{padding:6px 10px;gap:5px}#mid-menu .mid-b{font-size:13px;padding:5px 9px}#mid-menu .mid-tx{display:none}#mid-menu .mid-toggle{padding:5px 9px}}' +
    '@media (max-width:360px){#mid-menu .mid-home span{display:none}#mid-menu .mid-b{font-size:12.5px;padding:5px 7px}}' +
    '#mid-menu .mid-panel{max-height:calc(100vh - 120px);overflow-y:auto}' +
    '#mid-menu .mid-cap{display:flex;gap:6px;overflow-x:auto;max-width:1100px;margin:0 auto;padding:6px 16px 8px;' +
    'border-top:1px solid #ddd;scrollbar-width:none;-webkit-overflow-scrolling:touch}' +
    '#mid-menu .mid-cap::-webkit-scrollbar{display:none}' +
    '#mid-menu .mid-cap a{flex:none;max-width:240px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;' +
    'font-size:13px;line-height:1.3;border:1px solid #000;border-radius:14px;padding:4px 10px;color:#000;text-decoration:none}' +
    '#mid-menu .mid-cap a:hover{text-decoration:none;background:#eee}' +
    '#mid-menu .mid-cap a.on{background:#000;color:#fff}' +
    '#mid-menu .mid-prog{height:3px;width:0;background:#ff5a36}' +
    '#mid-menu a{color:#000;text-decoration:none}' +
    '#mid-menu a:hover{text-decoration:underline}' +
    '#mid-menu a:focus-visible,#mid-menu button:focus-visible{outline:2px solid #000;outline-offset:2px}' +
    '#mid-menu .mid-panel{max-width:1100px;margin:0 auto;padding:0 16px 8px}' +
    '#mid-menu .mid-panel[hidden]{display:none}' +
    '#mid-menu ul{list-style:none;margin:0;padding:0;columns:1}' +
    '#mid-menu li{margin:0;padding:0;break-inside:avoid}' +
    '#mid-menu li a{display:block;padding:7px 0;border-top:1px solid #ddd}' +
    '#mid-menu li a[aria-current]{font-weight:700;text-decoration:underline;text-underline-offset:3px}' +
    '#mid-menu .mid-q{display:block;width:100%;font:inherit;color:#000;background:#fff;border:1px solid #000;border-radius:0;padding:6px 10px;margin:0 0 8px;min-height:36px}' +
    '#mid-menu .mid-chips{display:flex;flex-wrap:wrap;gap:6px;margin:0 0 8px;padding:0}' +
    '#mid-menu .mid-chip{font:inherit;font-size:14px;color:#000;background:#fff;border:2px solid var(--c);border-radius:0;padding:3px 10px;margin:0;cursor:pointer;min-height:32px}' +
    '#mid-menu .mid-chip[aria-pressed=true]{background:var(--c);color:var(--tc);font-weight:700}' +
    '#mid-menu .mid-chip small{font-size:12px;opacity:.8}' +
    '#mid-menu .mid-vuoto{margin:8px 0;color:#555}' +
    '#mid-menu li[hidden],#mid-menu ul[hidden]{display:none}' +
    // elenco delle pagine per tema: un blocco per tema (riga del tema + pagine in ordine alfabetico), blocchi in colonne
    '#mid-menu .mid-lista{columns:1;margin:0;padding:0}' +
    '@media (min-width:600px){#mid-menu .mid-lista{columns:2;column-gap:32px}}' +
    '@media (min-width:900px){#mid-menu .mid-lista{columns:3}}' +
    '#mid-menu .mid-gr{break-inside:avoid;margin:0 0 14px;padding:0}' +
    '#mid-menu .mid-gr[hidden]{display:none}' +
    '#mid-menu .mid-gt{display:flex;align-items:center;gap:8px;margin:0;padding:6px 0 4px;font-weight:700;font-size:15px;border-bottom:3px solid var(--c)}' +
    '#mid-menu .mid-gt i{width:12px;height:12px;flex:none;background:var(--c)}' +
    '#mid-menu .mid-gt small{font-weight:400;font-size:13px;color:#555}' +
    '#mid-menu .mid-gr li a{padding:6px 0}' +
    // sul telefono, scorrendo in giù, la riga dei bottoni sale via e restano i capitoli; torna appena si risale
    '#mid-menu{transition:transform .2s ease-out}' +
    '@media (max-width:599px){#mid-menu.mid-su{transform:translateY(calc(-1 * var(--mid-bar-h,46px)))}}' +
    '@media (prefers-reduced-motion:reduce){#mid-menu{transition:none}}' +
    // risultati della ricerca nei contenuti: una colonna sola, righe alte abbastanza per il dito
    '#mid-menu ul.mid-ris{columns:1;max-width:760px}' +
    '#mid-menu .mid-ris a{padding:9px 0;min-height:40px}' +
    '#mid-menu .mid-ris .mid-da{color:#555}' +
    // 16px: sotto, l\'iPhone ingrandisce la pagina quando si tocca la casella
    '@media (max-width:599px){#mid-menu .mid-q{font-size:16px}}' +
    '@media print{#mid-menu{display:none}}';

  var style = document.createElement('style');
  style.id = 'mid-menu-style';
  style.textContent = css;
  document.head.appendChild(style);

  var nav = document.createElement('nav');
  nav.id = 'mid-menu';
  nav.setAttribute('aria-label', 'Sezioni');

  var bar = document.createElement('div');
  bar.className = 'mid-bar';

  // Barra: Home, i due strumenti sui quartieri, Cerca (apre l'elenco di tutte le pagine con la ricerca)
  var ICO_HOME = '<svg viewBox="0 0 16 16" width="15" height="15" aria-hidden="true"><path d="M8 1.5 1 7.5h2v7h4v-4.5h2v4.5h4v-7h2z" fill="currentColor"/></svg>';
  var ICO_CERCA = '<svg viewBox="0 0 16 16" width="15" height="15" aria-hidden="true"><circle cx="6.8" cy="6.8" r="4.8" fill="none" stroke="currentColor" stroke-width="2"/><path d="m10.4 10.4 4.1 4.1" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"/></svg>';
  var home = document.createElement('a');
  home.className = 'mid-b mid-home';
  home.href = rootUrl.href;
  home.innerHTML = ICO_HOME + '<span>Home</span>';
  home.title = 'Milano in dati: la pagina iniziale';
  if (isHome) home.setAttribute('aria-current', 'page');
  bar.appendChild(home);
  // I collegamenti stanno in una fila che, sui telefoni stretti, scorre di lato (Home e Cerca restano ferme)
  var lnks = document.createElement('div');
  lnks.className = 'mid-lnks';
  [['dati-importanti/', 'Dati importanti'], ['quiz/', 'Quante ne sai?'], ['quartiere/', 'Il tuo quartiere'], ['quartiere-ideale/', 'Quartiere ideale'], ['il-sito/', 'Il sito']].forEach(function (x) {
    var a = document.createElement('a');
    a.className = 'mid-b mid-lnk';
    a.href = new URL(x[0], rootUrl).href;
    a.textContent = x[1];
    if (current === x[0]) a.setAttribute('aria-current', 'page');
    lnks.appendChild(a);
  });
  bar.appendChild(lnks);

  var btn = document.createElement('button');
  btn.type = 'button';
  btn.className = 'mid-b mid-toggle';
  btn.setAttribute('aria-expanded', 'false');
  btn.setAttribute('aria-controls', 'mid-panel');
  btn.setAttribute('aria-label', 'Cerca una pagina');
  btn.innerHTML = ICO_CERCA + '<span class="mid-tx">Cerca</span>';
  bar.appendChild(btn);

  var panel = document.createElement('div');
  panel.className = 'mid-panel';
  panel.id = 'mid-panel';
  panel.hidden = true;

  // Elenco di tutte le pagine, per tema: TEMI e SEZIONI sono già in ordine (strumenti/pagine.py)
  var elenco = document.createElement('div');
  elenco.className = 'mid-lista';
  var liDi = [], gruppi = [];
  TEMI.forEach(function (t) {
    var ps = [];
    SEZIONI.forEach(function (s, m) { if (s.tema === t.id) ps.push(m); });
    if (!ps.length) return;
    var box = document.createElement('div');
    box.className = 'mid-gr'; box.style.setProperty('--c', t.colore);
    var gt = document.createElement('p');
    gt.className = 'mid-gt';
    gt.appendChild(document.createElement('i'));
    gt.appendChild(document.createTextNode(t.nome + ' '));
    var sm0 = document.createElement('small'); sm0.textContent = ps.length; gt.appendChild(sm0);
    var gul = document.createElement('ul');
    ps.forEach(function (m) {
      var s = SEZIONI[m], li = document.createElement('li'), a = document.createElement('a');
      a.href = new URL(s.path, rootUrl).href;
      a.textContent = s.label;
      if (s.path === current) a.setAttribute('aria-current', 'page');
      li.appendChild(a); gul.appendChild(li);
      liDi[m] = li;
    });
    box.appendChild(gt); box.appendChild(gul); elenco.appendChild(box);
    gruppi.push({ box: box, ul: gul });
  });
  var ul = elenco; // nome di prima: "ul" è l'elenco delle pagine
  var q = document.createElement('input');
  q.type = 'search'; q.className = 'mid-q'; q.placeholder = 'Cerca pagine e capitoli (es. tso, affitti)'; q.setAttribute('aria-label', 'Cerca pagine e capitoli');
  q.setAttribute('autocomplete', 'off'); q.setAttribute('enterkeyhint', 'go');
  var chipBox = document.createElement('div');
  chipBox.className = 'mid-chips'; chipBox.setAttribute('role', 'group'); chipBox.setAttribute('aria-label', 'Filtra per tema'); chipBox.hidden = true;
  // risultati della ricerca nei contenuti (pagine e capitoli): al posto dell'elenco quando si scrive qualcosa
  var ris = document.createElement('ul');
  ris.className = 'mid-ris'; ris.hidden = true; ris.setAttribute('aria-label', 'Risultati della ricerca');
  var vuoto = document.createElement('p');
  vuoto.className = 'mid-vuoto'; vuoto.hidden = true; vuoto.textContent = 'Nessuna sezione corrisponde.';
  vuoto.setAttribute('aria-live', 'polite');
  panel.appendChild(q);
  panel.appendChild(chipBox);
  panel.appendChild(elenco);
  panel.appendChild(ris);
  panel.appendChild(vuoto);

  function norm(x) { return String(x || '').toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, ''); }
  // tema, descrizione e nome del tema di ogni pagina: da TEMI e SEZIONI (prima si scaricava temi.json, 41 KB, su ogni pagina)
  var temaDi = {}, descDi = {}, nomeTemaDi = {}, filtroTema = '', nomiTemi = {};
  TEMI.forEach(function (t) { nomiTemi[t.id] = t.nome; });
  SEZIONI.forEach(function (s) { temaDi[s.path] = s.tema; descDi[s.path] = s.d || ''; nomeTemaDi[s.path] = nomiTemi[s.tema] || ''; });
  // Ricerca tollerante, senza librerie: ignora maiuscole e accenti, singolare/plurale (aeroporto/aeroporti, scuola/scuole),
  // parole in qualsiasi ordine; cerca anche nella descrizione e nel nome del tema. Prima le pagine col nome che corrisponde.
  // droga/droghe, parco/parchi: la h prima della vocale finale non conta
  function radice(w) { return w.length > 3 ? w.replace(/([cg])h([ei])$/, '$1$2').replace(/[aeiou]+$/, '') : w; }
  function parole(x) { return norm(x).split(/[^a-z0-9]+/).filter(Boolean); }
  var dati = [];
  // ricerca per titolo (quella di sempre): si usa con la casella vuota, finché l'indice non è arrivato e se non arriva.
  // L'elenco resta per tema e in ordine alfabetico: si nascondono le pagine che non corrispondono e i temi rimasti vuoti.
  function filtraTitoli() {
    vuoto.textContent = 'Nessuna sezione corrisponde.';
    var w = parole(q.value), n = 0;
    for (var m = 0; m < SEZIONI.length; m++) {
      var ok = !filtroTema || SEZIONI[m].tema === filtroTema;
      if (ok && w.length) {
        if (!dati[m]) {
          var eti = parole(SEZIONI[m].label), alt = parole((descDi[SEZIONI[m].path] || '') + ' ' + (nomeTemaDi[SEZIONI[m].path] || ''));
          dati[m] = { e: eti, er: eti.map(radice), a: alt, ar: alt.map(radice) };
        }
        var d = dati[m];
        for (var k = 0; k < w.length && ok; k++) {
          var r = radice(w[k]), p = 0;
          for (var j = 0; j < d.e.length && p < 3; j++) {
            if (d.er[j] === r) p = 3; else if (d.e[j].indexOf(w[k]) === 0 || d.er[j].indexOf(r) === 0) p = Math.max(p, 2);
          }
          for (j = 0; j < d.a.length && p < 1; j++) {
            if (d.ar[j] === r || d.a[j].indexOf(w[k]) === 0 || d.ar[j].indexOf(r) === 0) p = 1;
          }
          if (!p) ok = false;
        }
      }
      if (liDi[m]) liDi[m].hidden = !ok;
      if (ok) n++;
    }
    gruppi.forEach(function (g) { g.box.hidden = !g.ul.querySelector('li:not([hidden])'); });
    vuoto.hidden = n !== 0;
    Array.prototype.forEach.call(chipBox.children, function (b) { b.setAttribute('aria-pressed', b.getAttribute('data-tema') === filtroTema ? 'true' : 'false'); });
  }
  // ---- Ricerca nei contenuti: titoli dei capitoli e dei grafici, "Parole usate", sigle (TSO, IVG, NCC...).
  // L'indice docs/indice_ricerca.json lo scrive strumenti/indice_ricerca.py e si scarica solo quando si apre "Cerca".
  // Se non arriva o è rotto, resta la ricerca per titolo. Ordine dei risultati: pagine col titolo che corrisponde,
  // pagine con la descrizione, capitoli col titolo, capitoli con le parole chiave, poi il resto. Al massimo 12.
  var MAX_RIS = 12, MAX_CAP_PAGINA = 3;
  var VUOTE_Q = {};
  'a ad al allo alla ai agli alle e ed o di del dello della dei degli delle da dal dallo dalla dai dagli dalle in nel nello nella nei negli nelle su sul sullo sulla sui per tra fra con il lo la i gli le un uno una l d che chi'
    .split(' ').forEach(function (w) { VUOTE_Q[w] = 1; });
  var idxP = null, IDX = null;
  function lista(ws) { return { w: ws, r: ws.map(radice) }; }
  function preparaIndice(T) {
    if (!T || !T.pagine || !T.pagine.length) return null;
    var out = [];
    T.pagine.forEach(function (p, i) {
      if (!p || typeof p.p !== 'string' || typeof p.t !== 'string') return;
      var pg = { cap: false, path: p.p, t: p.t, m: p.m || '', w: lista(parole(p.t)), d: lista(parole(p.d || '')), k: lista(parole(p.k || '')), tm: null, o: i * 1000 };
      out.push(pg);
      (Array.isArray(p.c) ? p.c : []).forEach(function (c, j) {
        if (!c || typeof c[1] !== 'string' || !c[1]) return;
        out.push({ cap: true, pg: pg, a: String(c[0] || ''), t: c[1], w: lista(parole(c[1])), k: lista(parole(c[2] || '')), o: i * 1000 + j + 1 });
      });
    });
    return out.length ? out : null;
  }
  function getIndice() {
    if (!idxP) {
      var leggi = function (nome) {
        return fetch(new URL(nome, rootUrl).href, { cache: 'no-cache' }).then(function (r) { return r.ok ? r.json() : null; });
      };
      idxP = (window.fetch && window.Promise ? (SUFF ? leggi('indice_ricerca' + SUFF + '.json').catch(function () { return null; })
        .then(function (T) { return T || leggi('indice_ricerca.json'); }) : leggi('indice_ricerca.json')) : Promise.resolve(null))
        .then(function (T) {
          IDX = preparaIndice(T);
          if (IDX && !panel.hidden && q.value) filtra();
        })
        .catch(function () { IDX = null; });
    }
    return idxP;
  }
  // 3 = stessa parola (anche singolare/plurale), 2 = inizio di parola, 1 = dentro una parola (solo da 5 lettere in su)
  function punteggio(w, r, L) {
    var p = 0;
    for (var i = 0; i < L.w.length && p < 3; i++) {
      var x = L.w[i];
      if (x === w) p = 3;
      else if (p < 2.9 && r.length > 2 && L.r[i] === r) p = 2.9; // stessa radice: vale come parola intera, ma "operai" non è "opere"
      else if (p < 2 && x.indexOf(w) === 0) p = 2;
      else if (p < 1 && w.length >= 5 && x.indexOf(w) > 0) p = 1;
    }
    return p;
  }
  function cercaIndice(testo) {
    var ws = parole(testo).filter(function (w) { return !VUOTE_Q[w] && (w.length > 1 || /\d/.test(w)); });
    if (!ws.length) return false; // solo paroline o lettere sparse: ricerca per titolo
    var rs = ws.map(radice), trovati = [];
    for (var n = 0; n < IDX.length; n++) {
      var it = IDX[n], pg = it.cap ? it.pg : it;
      if (filtroTema && (pg.m || temaDi[pg.path]) !== filtroTema) continue;
      if (pg.tm === null && nomeTemaDi[pg.path] != null) pg.tm = lista(parole(nomeTemaDi[pg.path]));
      var liv = 0, pt = 0, nelCap = 0, ok = true;
      for (var k = 0; k < ws.length && ok; k++) {
        var w = ws[k], r = rs[k], s;
        if (!it.cap) {
          if ((s = punteggio(w, r, it.w))) pt += 3 * s;                                     // titolo della pagina
          else if ((s = punteggio(w, r, it.d))) { pt += s; liv = Math.max(liv, s === 3 ? 1 : 3); } // descrizione (stessa parola prima dei capitoli)
          else if ((s = punteggio(w, r, it.k) || (pg.tm ? punteggio(w, r, pg.tm) : 0))) { pt += s; liv = 4; } // parole chiave, tema
          else ok = false;
        } else {
          if ((s = punteggio(w, r, it.w))) { pt += 3 * s; nelCap++; liv = Math.max(liv, 2); } // titolo del capitolo
          else if ((s = punteggio(w, r, it.k))) { pt += s; nelCap++; liv = 3; }               // grafici, sigle, parole usate
          else if ((s = punteggio(w, r, pg.w) || punteggio(w, r, pg.k))) pt += s;             // "ospedali tso": la pagina aiuta
          else ok = false;
        }
      }
      if (!ok || (it.cap && !nelCap)) continue;
      trovati.push({ it: it, liv: it.cap ? Math.max(liv, 2) : liv, pt: pt });
    }
    trovati.sort(function (a, b) { return (a.liv - b.liv) || (b.pt - a.pt) || (a.it.o - b.it.o); });
    // al massimo 3 capitoli della stessa pagina, così entrano più pagine
    var perPagina = {}, scelti = [], tot = 0;
    trovati.forEach(function (x) {
      if (x.it.cap) {
        var c = perPagina[x.it.pg.path] = (perPagina[x.it.pg.path] || 0) + 1;
        if (c > MAX_CAP_PAGINA) return;
      }
      tot++;
      if (scelti.length < MAX_RIS) scelti.push(x);
    });
    ris.innerHTML = '';
    scelti.forEach(function (x) {
      var it = x.it, pg = it.cap ? it.pg : it;
      var li = document.createElement('li'), a = document.createElement('a');
      a.href = new URL(pg.path, rootUrl).href + (it.cap && it.a ? '#' + it.a : '');
      if (it.cap) {
        var da = document.createElement('span');
        da.className = 'mid-da';
        da.textContent = pg.t + ' → ';
        a.appendChild(da);
        a.appendChild(document.createTextNode(it.t));
      } else {
        a.textContent = pg.t;
        if (pg.path === current) a.setAttribute('aria-current', 'page');
      }
      li.appendChild(a);
      ris.appendChild(li);
    });
    elenco.hidden = true;
    ris.hidden = false;
    vuoto.textContent = !scelti.length ? 'Nessuna pagina e nessun capitolo corrisponde.' :
      tot > scelti.length ? 'Altri ' + (tot - scelti.length) + ' risultati: aggiungi una parola per restringere.' : '';
    vuoto.hidden = !vuoto.textContent;
    Array.prototype.forEach.call(chipBox.children, function (b) { b.setAttribute('aria-pressed', b.getAttribute('data-tema') === filtroTema ? 'true' : 'false'); });
    return true;
  }
  function filtra() {
    try {
      if (IDX && q.value.trim() && cercaIndice(q.value)) return;
    } catch (e11) { IDX = null; /* indice rotto: da qui in poi solo titoli */ }
    ris.hidden = true;
    ris.innerHTML = '';
    elenco.hidden = false;
    filtraTitoli();
  }
  q.addEventListener('input', function () {
    try { getIndice(); } catch (e13) { /* senza indice: ricerca per titolo */ }
    filtra();
  });

  // Tastiera: freccia giù dalla casella va al primo risultato, frecce su e giù tra i risultati, Invio apre il primo
  function linkVisibili() {
    return Array.prototype.filter.call(panel.querySelectorAll('ul:not([hidden]) > li:not([hidden]) > a'), function (a) { return a.offsetParent !== null; });
  }
  q.addEventListener('keydown', function (e) {
    var ls;
    if (e.key === 'ArrowDown') {
      ls = linkVisibili();
      if (ls.length) { e.preventDefault(); ls[0].focus(); }
    } else if (e.key === 'Enter' && q.value.trim()) {
      ls = linkVisibili();
      if (ls.length) { e.preventDefault(); ls[0].click(); }
    }
  });
  panel.addEventListener('keydown', function (e) {
    if ((e.key !== 'ArrowDown' && e.key !== 'ArrowUp') || e.target === q || e.target.tagName !== 'A') return;
    var ls = linkVisibili(), i = ls.indexOf(e.target);
    if (i < 0) return;
    e.preventDefault();
    if (e.key === 'ArrowDown') { if (ls[i + 1]) ls[i + 1].focus(); }
    else if (i > 0) ls[i - 1].focus();
    else q.focus();
  });
  // un risultato nella stessa pagina (un capitolo) fa solo scorrere: il pannello si chiude
  ris.addEventListener('click', function (e) {
    var a = e.target.closest ? e.target.closest('a') : null;
    if (a && !e.ctrlKey && !e.metaKey && !e.shiftKey) setOpen(false);
  });

  // pulsanti dei temi (da TEMI, senza scaricare nulla): un clic mostra solo quel tema, un secondo clic toglie il filtro
  function costruisciTemi() {
    if (chipBox.children.length) return;
    try {
      var cont = {};
      SEZIONI.forEach(function (s) { cont[s.tema] = (cont[s.tema] || 0) + 1; });
      TEMI.forEach(function (t) {
        if (!cont[t.id]) return;
        var b = document.createElement('button');
        b.type = 'button'; b.className = 'mid-chip'; b.setAttribute('data-tema', t.id); b.setAttribute('aria-pressed', 'false');
        b.style.setProperty('--c', t.colore); b.style.setProperty('--tc', t.testo || '#fff');
        b.appendChild(document.createTextNode(t.nome + ' '));
        var sm = document.createElement('small'); sm.textContent = '(' + cont[t.id] + ')'; b.appendChild(sm);
        b.addEventListener('click', function () { filtroTema = (filtroTema === t.id ? '' : t.id); filtra(); });
        chipBox.appendChild(b);
      });
      chipBox.hidden = !chipBox.children.length;
      filtra();
    } catch (e3) { /* niente pulsanti, il menu resta com'era */ }
  }

  nav.appendChild(bar);
  nav.appendChild(panel);

  function setOpen(open) {
    panel.hidden = !open;
    if (open) nav.classList.remove('mid-su');
    btn.setAttribute('aria-expanded', open ? 'true' : 'false');
    if (open) {
      costruisciTemi();
      try { getIndice(); } catch (e12) { /* senza indice: ricerca per titolo */ }
      // la casella di ricerca pronta per scrivere (sul telefono apre la tastiera: è quello che si vuole toccando "Cerca")
      try { q.focus({ preventScroll: true }); } catch (e4) { q.focus(); }
    }
  }
  btn.addEventListener('click', function () { setOpen(panel.hidden); });
  nav.addEventListener('keydown', function (e) {
    if (e.key === 'Escape' && !panel.hidden) { setOpen(false); btn.focus(); }
  });

  document.body.insertBefore(nav, document.body.firstChild);

  // ---- Barra fissa: i capitoli della pagina (dove ce ne sono almeno 4), la linea di lettura,
  // e gli elementi della pagina che restano fermi in alto spostati sotto la barra.
  try {
    var prog = document.createElement('div');
    prog.className = 'mid-prog';
    var cap = null, capH = [];
    // capitoli di servizio in fondo alla pagina: "Limiti dei dati" sì, "Milano contro i limiti" no
    var FUORI = /^(i )?limiti\b|^fonti e limiti|come (è|e'|&egrave;) fatto|metodo|^file|scaricabil|download|^fonti|pagine collegate|pagine vicine|sullo stesso tema/i;
    var FUORI_ID = /come-(e|è)-fatto|metodo|^file|scaricabil|download|^fonti|pagine-collegate|pagine-vicine/i;
    function costruisciCapitoli() {
      if (cap || isHome || !current || current === 'elenco/' || current.indexOf('storia-') === 0) return;
      var hs = Array.prototype.filter.call(document.querySelectorAll('h2'), function (h) {
        var t = (h.textContent || '').trim();
        return t && !h.closest('#mid-menu') && !h.closest('#mid-vicine') && !h.closest('details') &&
          h.offsetParent !== null && !FUORI.test(t) && !FUORI_ID.test(h.id || '');
      });
      // data-capitolo="Nome": più titoli di fila con lo stesso nome fanno una sola voce nella barra
      var prima = [], ultimo = null;
      hs.forEach(function (h) {
        var g = h.getAttribute('data-capitolo');
        if (g && g === ultimo) return;
        ultimo = g || null;
        prima.push(h);
      });
      hs = prima;
      if (hs.length < 4) return;
      cap = document.createElement('div');
      cap.className = 'mid-cap';
      cap.setAttribute('aria-label', 'Capitoli della pagina');
      hs.forEach(function (h, i) {
        if (!h.id) h.id = 'cap-' + (i + 1);
        var a = document.createElement('a');
        a.href = '#' + h.id;
        a.textContent = h.getAttribute('data-capitolo') || h.textContent.trim().replace(/^\d+\.\s*/, '');
        a.title = a.textContent;
        cap.appendChild(a);
      });
      capH = hs;
      nav.insertBefore(cap, prog);
      aggiorna();
    }
    nav.appendChild(prog);

    var onK = -1;
    function aggiorna() {
      var navH = nav.offsetHeight;
      var max = document.documentElement.scrollHeight - window.innerHeight;
      prog.style.width = (max > 0 ? Math.min(100, 100 * window.scrollY / max) : 0) + '%';
      if (!cap) return;
      var k = -1;
      for (var i = 0; i < capH.length; i++) { if (capH[i].getBoundingClientRect().top <= navH + 24) k = i; }
      if (k === onK) return;
      onK = k;
      for (var m = 0; m < cap.children.length; m++) cap.children[m].classList.toggle('on', m === k);
      if (k >= 0) {
        var c = cap.children[k];
        cap.scrollLeft = c.offsetLeft - cap.clientWidth / 2 + c.offsetWidth / 2;
      }
    }
    // Sul telefono (sotto i 600 px), scorrendo in giù la riga dei bottoni sale via: resta una riga sola (i capitoli,
    // se ci sono, e la linea di lettura). Risalendo torna. Si sposta con transform: la pagina sotto non salta.
    var ultimoY = window.scrollY || 0, su = false;
    function mettiSu(v) {
      if (v === su) return;
      su = v;
      nav.style.setProperty('--mid-bar-h', bar.offsetHeight + 'px');
      nav.classList.toggle('mid-su', su);
      // gli elementi fermi della pagina seguono la barra
      var giu = su ? bar.offsetHeight : 0, navH = nav.offsetHeight;
      Array.prototype.forEach.call(document.querySelectorAll('[data-mid-top]'), function (e) {
        e.style.top = (parseFloat(e.getAttribute('data-mid-top')) + navH - giu) + 'px';
      });
    }
    function nascondi() {
      var y = window.scrollY || 0;
      if (window.innerWidth >= 600 || !panel.hidden || tastiera()) { mettiSu(false); ultimoY = y; return; }
      if (Math.abs(y - ultimoY) < 8) return;
      mettiSu(y > ultimoY && y > nav.offsetHeight + 60);
      ultimoY = y;
    }
    // con la tastiera dentro la barra (Tab), la barra resta giù; dopo un tocco o un clic no
    function tastiera() {
      var e = document.activeElement;
      try { return !!(e && nav.contains(e) && e.matches(':focus-visible')); } catch (eF) { return false; }
    }
    nav.addEventListener('focusin', function () { if (tastiera()) mettiSu(false); });
    var tick = false;
    window.addEventListener('scroll', function () {
      if (tick) return; tick = true;
      window.requestAnimationFrame(function () { tick = false; aggiorna(); nascondi(); });
    }, { passive: true });
    // i grafici disegnati dopo cambiano le altezze: la voce accesa si ricalcola anche a pagina caricata e al ridimensionamento
    window.addEventListener('load', function () { onK = -2; aggiorna(); setTimeout(function () { onK = -2; aggiorna(); }, 1500); });
    window.addEventListener('resize', function () { onK = -2; aggiorna(); });

    // gli elementi "sticky" della pagina con top vicino a 0 finirebbero sotto la barra: li sposto sotto
    var altezzaPrima = -1;
    function spostaSticky() {
      // se il body ha un margine interno, la barra lo copre lo stesso: altrimenti il testo che scorre si vede ai lati
      var bs = window.getComputedStyle(document.body);
      nav.style.marginLeft = (-parseFloat(bs.paddingLeft) || 0) + 'px';
      nav.style.marginRight = (-parseFloat(bs.paddingRight) || 0) + 'px';
      nav.style.marginTop = (-parseFloat(bs.paddingTop) || 0) + 'px';
      var navH = nav.offsetHeight;
      document.documentElement.style.scrollPaddingTop = (navH + 8) + 'px';
      if (navH === altezzaPrima) return;
      altezzaPrima = navH;
      var tutti = document.body.querySelectorAll('*');
      for (var i = 0; i < tutti.length; i++) {
        var e = tutti[i];
        if (e === nav || nav.contains(e)) continue;
        var cs = window.getComputedStyle(e);
        if (cs.position !== 'sticky') continue;
        if (e.getAttribute('data-mid-top') === null) {
          if (cs.top === 'auto') continue;
          var t0 = parseFloat(cs.top);
          if (!(t0 < 80)) continue;
          // se un antenato scorre per conto suo (tabelle con barra di scorrimento), lo sticky vale li' dentro: non si tocca
          var p = e.parentElement, propria = false;
          while (p && p !== document.body) {
            var o = window.getComputedStyle(p);
            if (/(auto|scroll|hidden)/.test(o.overflowY + o.overflowX)) { propria = true; break; }
            p = p.parentElement;
          }
          if (propria) continue;
          e.setAttribute('data-mid-top', String(t0));
          if (parseInt(cs.zIndex, 10) >= 1500) e.style.zIndex = '1400';
        }
        e.style.top = (parseFloat(e.getAttribute('data-mid-top')) + navH) + 'px';
      }
    }
    // alcuni titoli si completano dopo (es. "Il 2026"): i nomi dei capitoli si rileggono
    function rinomina() {
      if (!cap) return;
      for (var i = 0; i < capH.length; i++) {
        var t = capH[i].getAttribute('data-capitolo') || capH[i].textContent.trim().replace(/^\d+\.\s*/, '');
        if (t && cap.children[i].textContent !== t) { cap.children[i].textContent = t; cap.children[i].title = t; }
      }
    }
    function tutto() { costruisciCapitoli(); rinomina(); spostaSticky(); aggiorna(); }
    tutto();
    window.addEventListener('load', tutto);
    setTimeout(tutto, 2500);
    // sul telefono la barra degli indirizzi che compare e sparisce fa "resize" di continuo: si ricalcola solo se cambia la larghezza
    var rt, larg = window.innerWidth;
    window.addEventListener('resize', function () {
      clearTimeout(rt);
      rt = setTimeout(function () { if (window.innerWidth !== larg && panel.hidden) { larg = window.innerWidth; tutto(); } }, 200);
    });
  } catch (e0) { /* barra fissa senza capitoli, pagina intatta */ }

  // ---- Arrivo su un capitolo da un'altra pagina (es. un risultato della ricerca: ospedali/#psichiatria).
  // Il browser salta al capitolo subito, ma poi i grafici disegnati sopra lo spingono giù: per qualche secondo
  // la pagina torna sul capitolo, e smette appena la persona scorre, tocca o usa la tastiera.
  try {
    var bersaglio = location.hash.length > 1 ? document.getElementById(decodeURIComponent(location.hash.slice(1))) : null;
    if (bersaglio && bersaglio.scrollIntoView) {
      var mossa = false, inizio = Date.now(), fermi = 0;
      var smetti = function () { mossa = true; };
      ['wheel', 'touchstart', 'keydown', 'mousedown'].forEach(function (ev) { window.addEventListener(ev, smetti, { passive: true, once: true }); });
      var giro = setInterval(function () {
        if (mossa || Date.now() - inizio > 8000 || !document.contains(bersaglio)) { clearInterval(giro); return; }
        var dove = bersaglio.getBoundingClientRect().top - nav.offsetHeight - 8;
        if (Math.abs(dove) > 4) { fermi = 0; bersaglio.scrollIntoView({ block: 'start' }); }
        else if (++fermi > 8 && document.readyState === 'complete') clearInterval(giro); // fermo da 2 secondi: basta
      }, 250);
    }
  } catch (e14) { /* niente: resta il salto normale del browser */ }

  // ---- "Sullo stesso tema": in fondo a ogni pagina (non sulla home, non sull'elenco), una riga con tutte le altre
  // pagine del suo tema, in ordine alfabetico, e il link all'elenco. Nasce da TEMI e SEZIONI: niente da scaricare.
  // Prende il posto delle "Pagine vicine" (4 pagine con descrizione): stesso id, così il resto del codice non cambia.
  try {
    if (!isHome && current && current !== 'elenco/' && !document.getElementById('mid-vicine')) {
      var mia = null;
      SEZIONI.forEach(function (s) { if (s.path === current) mia = s; });
      var stesse = mia ? SEZIONI.filter(function (s) { return s.tema === mia.tema && s.path !== current; }) : [];
      if (stesse.length) {
        var st = document.createElement('style');
        st.id = 'mid-vicine-style';
        st.textContent =
          '#mid-vicine{font:15px/1.4 system-ui,"Segoe UI",Arial,sans-serif;color:#000;background:#fff;' +
          'border-top:1px solid #000;margin:32px 0 0;padding:0;box-sizing:border-box;text-align:left;clear:both}' +
          '#mid-vicine *{box-sizing:border-box}' +
          '#mid-vicine .mv-in{max-width:1100px;margin:0 auto;padding:12px 16px 24px}' +
          '#mid-vicine h2{display:flex;align-items:center;gap:8px;font:700 15px/1.3 system-ui,"Segoe UI",Arial,sans-serif;margin:0 0 6px;padding:0;color:#000;border:0;text-transform:none;letter-spacing:0}' +
          '#mid-vicine h2 i{width:12px;height:12px;flex:none;background:var(--c)}' +
          '#mid-vicine p{margin:0;padding:0;font-size:15px;line-height:1.9}' +
          '#mid-vicine p a{color:#000;text-decoration:underline;text-decoration-color:#999;text-underline-offset:3px;white-space:nowrap}' +
          '#mid-vicine p a:hover{text-decoration-color:#000}' +
          '#mid-vicine .mv-sep{color:#999;padding:0 6px}' +
          '#mid-vicine .mv-tutte{margin-top:6px;font-size:14px}' +
          '#mid-vicine .mv-tutte a{font-weight:700;text-decoration:none}' +
          '#mid-vicine a:focus-visible{outline:2px solid #000;outline-offset:2px}' +
          '@media (max-width:599px){#mid-vicine p a{white-space:normal}}' +
          '@media print{#mid-vicine{display:none}}';
        document.head.appendChild(st);
        var colore = '#000';
        TEMI.forEach(function (t) { if (t.id === mia.tema) colore = t.colore; });
        var box = document.createElement('aside');
        box.id = 'mid-vicine';
        box.setAttribute('aria-label', 'Sullo stesso tema');
        box.style.setProperty('--c', colore);
        var inner = document.createElement('div');
        inner.className = 'mv-in';
        var h = document.createElement('h2');
        h.appendChild(document.createElement('i'));
        h.appendChild(document.createTextNode('Sullo stesso tema · ' + (nomiTemi[mia.tema] || '')));
        var riga = document.createElement('p');
        stesse.forEach(function (s, k) {
          if (k) { var sep = document.createElement('span'); sep.className = 'mv-sep'; sep.setAttribute('aria-hidden', 'true'); sep.textContent = '·'; riga.appendChild(sep); riga.appendChild(document.createTextNode(' ')); }
          var a = document.createElement('a');
          a.href = new URL(s.path, rootUrl).href;
          a.textContent = s.label;
          if (s.d) a.title = s.d;
          riga.appendChild(a);
        });
        var tutte = document.createElement('p');
        tutte.className = 'mv-tutte';
        var at = document.createElement('a');
        at.href = new URL('elenco/', rootUrl).href;
        at.textContent = 'Tutte le pagine, dalla A alla Z →';
        tutte.appendChild(at);
        inner.appendChild(h); inner.appendChild(riga); inner.appendChild(tutte);
        box.appendChild(inner);
        document.body.appendChild(box);
      }
    }
  } catch (e1) { /* niente blocco, pagina intatta */ }

  // ---- Menu a tendina per i campi con elenco di scelte (Davide, 7/11/2026, rifatto l'8/11):
  // - elenco corto (30 scelte o meno, senza data-mid-cerca): il campo diventa un vero <select>;
  //   il campo originale resta nella pagina, nascosto, e il codice della pagina continua a leggerlo e scriverlo.
  // - elenco lungo (quartieri, comuni, vie): pannello con ricerca. Al tocco mostra TUTTE le scelte, evidenzia
  //   quella attuale e seleziona il testo; filtra solo quando si scrive. Freccia a destra.
  // Le scelte si leggono dal <datalist> ogni volta (alcune pagine lo riempiono dopo).
  try {
    var ARROW = "url(\"data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='12' height='8' viewBox='0 0 12 8'%3E%3Cpath d='M1 1l5 5 5-5' fill='none' stroke='%23000' stroke-width='2'/%3E%3C/svg%3E\")";
    var st2 = document.createElement('style');
    st2.textContent =
      '.mid-tendina{position:absolute;z-index:1600;background:#fff;border:1.5px solid #000;border-top:0;max-height:264px;overflow-y:auto;' +
      'font:15px/1.3 system-ui,"Segoe UI",Arial,sans-serif;color:#000;box-shadow:0 6px 14px rgba(0,0,0,.18);-webkit-overflow-scrolling:touch}' +
      '.mid-tendina[hidden]{display:none}' +
      '.mid-tendina button{display:block;width:100%;text-align:left;font:inherit;color:#000;background:#fff;border:0;border-top:1px solid #eee;' +
      'padding:10px 12px;margin:0;cursor:pointer;min-height:44px}' +
      '.mid-tendina button:hover,.mid-tendina button.on{background:#ffe1d6}' +
      '.mid-tendina button.cur{font-weight:700;background:#f3f3f3}' +
      '.mid-tendina button.cur.on{background:#ffe1d6}' +
      '.mid-tendina .mid-vuota{padding:10px 12px;color:#555}' +
      'input[data-mid-list]{background-image:' + ARROW + '!important;background-repeat:no-repeat!important;' +
      'background-position:right 12px center!important;background-size:12px 8px!important;padding-right:36px!important;text-overflow:ellipsis}' +
      'select.mid-sel{box-sizing:border-box;width:100%;max-width:100%;min-height:44px;-webkit-appearance:menulist;appearance:auto;cursor:pointer}';
    document.head.appendChild(st2);
    var tend = document.createElement('div');
    tend.className = 'mid-tendina';
    tend.hidden = true;
    tend.setAttribute('role', 'listbox');
    document.body.appendChild(tend);
    var attivo = null, scelte = [], evid = -1, corr = -1;
    var normT = function (x) { return String(x || '').toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, '').replace(/[’']/g, ' ').trim(); };
    var DESC = Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, 'value');
    function leggiOpzioni(dl) {
      var out = [];
      if (!dl) return out;
      Array.prototype.forEach.call(dl.querySelectorAll('option'), function (o) {
        var v = o.value || o.textContent; if (v) out.push({ v: v, t: o.label && o.label !== v ? v + ' · ' + o.label : v });
      });
      return out;
    }
    function opzioni(inp) {
      return leggiOpzioni(document.getElementById(inp.getAttribute('data-mid-list') || ''));
    }
    function posiziona() {
      if (!attivo) return;
      var r = attivo.getBoundingClientRect();
      tend.style.left = (r.left + window.scrollX) + 'px';
      tend.style.top = (r.bottom + window.scrollY) + 'px';
      tend.style.width = Math.max(200, r.width) + 'px';
    }
    // filtra=false: tutte le scelte (apertura); filtra=true: solo quelle che corrispondono a quanto scritto
    function apri(inp, filtra) {
      attivo = inp;
      // si filtra su quello che ha scritto la persona, non sul valore che la pagina può aver completato da sola
      var cur = normT(inp.value), q = filtra ? normT(inp._midTipo != null ? inp._midTipo : inp.value) : '', tutte = opzioni(inp);
      if (!tutte.length) { chiudi(); return; }
      scelte = tutte.filter(function (o) { return !q || normT(o.v).indexOf(q) !== -1 || normT(o.t).indexOf(q) !== -1; });
      // prima quelle che cominciano con quanto scritto
      if (q) scelte.sort(function (a, b) { return (normT(a.v).indexOf(q) === 0 ? 0 : 1) - (normT(b.v).indexOf(q) === 0 ? 0 : 1); });
      tend.innerHTML = '';
      evid = -1; corr = -1;
      if (!scelte.length) {
        var vv = document.createElement('div'); vv.className = 'mid-vuota'; vv.textContent = 'Nessun risultato'; tend.appendChild(vv);
      }
      scelte.slice(0, 400).forEach(function (o, i) {
        var b = document.createElement('button');
        b.type = 'button'; b.setAttribute('role', 'option'); b.textContent = o.t;
        if (!filtra && cur && normT(o.v) === cur) { b.className = 'cur'; b.setAttribute('aria-selected', 'true'); corr = i; }
        b.addEventListener('pointerdown', function (e) { e.preventDefault(); });
        b.addEventListener('click', function () { scegli(o.v); });
        tend.appendChild(b);
      });
      posiziona();
      tend.hidden = false;
      tend.scrollTop = 0;
      if (corr >= 0) {
        var bc = tend.querySelectorAll('button')[corr];
        if (bc) tend.scrollTop = Math.max(0, bc.offsetTop - tend.clientHeight / 2 + bc.offsetHeight / 2);
      }
    }
    function chiudi() { tend.hidden = true; evid = -1; }
    function scegli(v) {
      if (!attivo) return;
      var inp = attivo;
      inp.value = v;
      chiudi();
      inp.dispatchEvent(new Event('input', { bubbles: true }));
      inp.dispatchEvent(new Event('change', { bubbles: true }));
      try { inp.blur(); } catch (e5) { /* niente */ }
    }
    function agganciaPannello(inp, id) {
      inp.setAttribute('data-mid-list', id);
      inp.removeAttribute('list'); // niente doppio elenco del browser
      inp.setAttribute('autocomplete', 'off');
      var primo = false, eraAperto = false;
      inp.addEventListener('pointerdown', function () { eraAperto = !tend.hidden && attivo === inp; });
      inp.addEventListener('focus', function () {
        apri(inp, false);
        primo = true; setTimeout(function () { primo = false; }, 400);
        try { inp.select(); } catch (e7) { /* niente */ }
      });
      // il click che dà il focus non deve togliere la selezione del testo
      inp.addEventListener('mouseup', function (e) { if (primo) { e.preventDefault(); primo = false; } });
      inp.addEventListener('click', function (e) {
        var r = inp.getBoundingClientRect();
        if (e.clientX > r.right - 40) { // freccia: apre o chiude
          if (eraAperto) { chiudi(); } else if (tend.hidden || attivo !== inp) { apri(inp, false); }
        } else if (tend.hidden || attivo !== inp) { apri(inp, false); }
        eraAperto = false;
      });
      // Il testo scritto si segue in fase di cattura, prima che la pagina possa riscrivere il valore (es. completare il nome)
      var dopoPagina = null;
      inp.addEventListener('input', function (e) {
        var v = inp.value, d = (e && e.data) || '';
        if (dopoPagina !== null && inp._midTipo != null && e && e.inputType === 'insertText' && v === dopoPagina + d) inp._midTipo = inp._midTipo + d;
        else if (dopoPagina !== null && inp._midTipo != null && e && e.inputType === 'deleteContentBackward' && v === dopoPagina.slice(0, -1)) inp._midTipo = inp._midTipo.slice(0, -1);
        else inp._midTipo = v;
      }, true);
      inp.addEventListener('focus', function () { dopoPagina = null; inp._midTipo = null; });
      inp.addEventListener('input', function () {
        if (document.activeElement === inp) apri(inp, true);
        setTimeout(function () { dopoPagina = inp.value; }, 0);
      });
      inp.addEventListener('blur', function () { setTimeout(function () { if (attivo === inp) chiudi(); }, 150); });
      inp.addEventListener('keydown', function (e) {
        if (tend.hidden) {
          if (e.key === 'ArrowDown' || e.key === 'ArrowUp') { e.preventDefault(); apri(inp, false); }
          return;
        }
        var bs = tend.querySelectorAll('button');
        if (e.key === 'ArrowDown' || e.key === 'ArrowUp') {
          e.preventDefault();
          var base = evid >= 0 ? evid : (corr >= 0 ? corr : (e.key === 'ArrowDown' ? -1 : bs.length));
          evid = Math.max(0, Math.min(bs.length - 1, base + (e.key === 'ArrowDown' ? 1 : -1)));
          Array.prototype.forEach.call(bs, function (b, i) { b.classList.toggle('on', i === evid); });
          if (bs[evid]) bs[evid].scrollIntoView({ block: 'nearest' });
        } else if (e.key === 'Enter' && evid >= 0 && scelte[evid]) { e.preventDefault(); scegli(scelte[evid].v); }
        else if (e.key === 'Escape') chiudi();
      });
    }
    function agganciaSelect(inp, dl, id) {
      inp.setAttribute('data-mid-sel', id);
      var cs = window.getComputedStyle(inp);
      var sel = document.createElement('select');
      sel.className = 'mid-sel';
      var lab = inp.id ? document.querySelector('label[for="' + inp.id + '"]') : null;
      var nome = inp.getAttribute('aria-label') || (lab && lab.textContent.trim()) || inp.getAttribute('placeholder') || '';
      if (nome) sel.setAttribute('aria-label', nome);
      ['fontSize', 'fontWeight', 'fontFamily', 'color', 'backgroundColor', 'borderRadius',
       'paddingTop', 'paddingBottom', 'paddingLeft', 'lineHeight', 'marginTop', 'marginBottom'].forEach(function (p) {
        try { if (cs[p]) sel.style[p] = cs[p]; } catch (e8) { /* niente */ }
      });
      if (parseFloat(cs.borderTopWidth)) {
        sel.style.borderWidth = cs.borderTopWidth; sel.style.borderStyle = cs.borderTopStyle; sel.style.borderColor = cs.borderTopColor;
      } else { sel.style.border = '1.5px solid #000'; }
      inp.style.setProperty('display', 'none', 'important');
      inp.setAttribute('tabindex', '-1');
      inp.setAttribute('aria-hidden', 'true');
      inp.removeAttribute('list');
      inp.parentNode.insertBefore(sel, inp.nextSibling);
      function valoreVero() { return DESC.get.call(inp); }
      function sync(v) {
        if (v == null) v = valoreVero();
        var trovato = false;
        Array.prototype.forEach.call(sel.options, function (o) { if (o.value === v) trovato = true; });
        sel.value = trovato ? v : '';
      }
      function popola() {
        var op = leggiOpzioni(dl), cur = valoreVero();
        sel.innerHTML = '';
        var p = document.createElement('option'); p.value = ''; p.textContent = inp.getAttribute('placeholder') || 'Scegli…'; sel.appendChild(p);
        op.forEach(function (o) { var e = document.createElement('option'); e.value = o.v; e.textContent = o.t; sel.appendChild(e); });
        sync(cur);
      }
      // se il codice della pagina scrive input.value, il select segue
      Object.defineProperty(inp, 'value', {
        configurable: true, enumerable: true,
        get: function () { return DESC.get.call(inp); },
        set: function (v) { DESC.set.call(inp, v); sync(valoreVero()); }
      });
      sel.addEventListener('change', function () {
        DESC.set.call(inp, sel.value);
        inp.dispatchEvent(new Event('input', { bubbles: true }));
        inp.dispatchEvent(new Event('change', { bubbles: true }));
      });
      popola();
      try { new MutationObserver(popola).observe(dl, { childList: true, subtree: true, characterData: true }); } catch (e9) { /* niente */ }
    }
    function aggancia(inp) {
      if (inp.getAttribute('data-mid-list') || inp.getAttribute('data-mid-sel')) return;
      var id = inp.getAttribute('list');
      if (!id) return;
      var dl = document.getElementById(id);
      var n = leggiOpzioni(dl).length;
      if (!dl || !n) { // elenco ancora vuoto: si aspetta che la pagina lo riempia
        if (dl && !dl._midOss) {
          dl._midOss = true;
          try {
            var oss = new MutationObserver(function () { if (leggiOpzioni(dl).length) { oss.disconnect(); dl._midOss = false; aggancia(inp); } });
            oss.observe(dl, { childList: true, subtree: true });
          } catch (e10) { /* niente */ }
        }
        return;
      }
      var corto = n <= 30 && !inp.hasAttribute('data-mid-cerca') && inp.parentNode;
      if (corto) agganciaSelect(inp, dl, id); else agganciaPannello(inp, id);
    }
    function cercaCampi() { Array.prototype.forEach.call(document.querySelectorAll('input[list]'), aggancia); }
    cercaCampi();
    window.addEventListener('load', cercaCampi);
    setTimeout(cercaCampi, 2500);
    window.addEventListener('resize', posiziona);
    window.addEventListener('scroll', function () { if (!tend.hidden) posiziona(); }, { passive: true });
  } catch (e6) { /* senza tendina, i campi restano come erano */ }
})();

/* Visite: Google Analytics parte SOLO dopo "Accetto" nell'avviso cookie (stessa evidenza ai due pulsanti,
   chiudere senza scegliere = nessun conteggio). La scelta resta nel browser (localStorage 'mid-cookie').
   La pagina il-sito/#visite spiega tutto e ha il pulsante per cambiare scelta (window.midCookie()).
   Fuori da milanoindati.it (anteprime in locale, controlli automatici) Analytics non parte mai;
   con navigator.webdriver (i controlli automatici) l'avviso non si mostra, per non coprire i grafici. */
(function () {
  'use strict';
  var ID = 'G-T3DC886QPS', CHIAVE = 'mid-cookie';
  var src = (document.currentScript && document.currentScript.src) || '';
  var RADICE = src ? src.replace(/menu\.js(\?.*)?$/, '') : '/';
  var SITO = /(^|\.)milanoindati\.it$/.test(location.hostname) && !/\/anteprima\//.test(location.pathname);
  function leggi() { try { return localStorage.getItem(CHIAVE); } catch (e) { return null; } }
  function scrivi(v) { try { localStorage.setItem(CHIAVE, v); } catch (e) { /* niente */ } }
  var partito = false;
  function avvia() {
    if (partito || !SITO) return;
    partito = true;
    window.dataLayer = window.dataLayer || [];
    window.gtag = function () { window.dataLayer.push(arguments); };
    window.gtag('js', new Date());
    window.gtag('config', ID, { allow_google_signals: false, allow_ad_personalization_signals: false });
    var s = document.createElement('script');
    s.async = true;
    s.src = 'https://www.googletagmanager.com/gtag/js?id=' + ID;
    document.head.appendChild(s);
  }
  function togliCookie() {
    document.cookie.split(';').forEach(function (c) {
      var n = c.split('=')[0].trim();
      if (!/^_ga/.test(n)) return;
      ['', location.hostname, '.' + location.hostname.replace(/^www\./, '')].forEach(function (d) {
        document.cookie = n + '=; Max-Age=0; path=/' + (d ? '; domain=' + d : '');
      });
    });
  }
  var box = null;
  function chiudi() { if (box && box.parentNode) box.parentNode.removeChild(box); box = null; }
  function scegli(v) {
    var prima = leggi();
    scrivi(v);
    chiudi();
    if (v === 'si') avvia();
    else {
      // blocca subito Analytics: altrimenti Google riscrive i cookie mentre la pagina si ricarica
      window['ga-disable-' + ID] = true;
      togliCookie();
      if (prima === 'si' && partito) location.reload();
    }
  }
  function mostra() {
    if (box || !document.body) return;
    if (!document.getElementById('mid-ck-stile')) {
      var st = document.createElement('style');
      st.id = 'mid-ck-stile';
      st.textContent =
        '#mid-ck{position:fixed;left:12px;right:12px;bottom:12px;z-index:2147483000;max-width:560px;margin:0 auto;box-sizing:border-box;' +
        'background:#fff;color:#0b0d12;border:3px solid #0b0d12;border-top:6px solid #E30613;padding:14px 16px;' +
        'font:15px/1.4 system-ui,-apple-system,"Segoe UI",Roboto,Arial,sans-serif;box-shadow:0 6px 24px rgba(0,0,0,.18)}' +
        '#mid-ck p{margin:0 0 12px}' +
        '#mid-ck a{color:#0b0d12;text-decoration:underline;text-underline-offset:2px}' +
        '#mid-ck .mid-ck-b{display:flex;gap:10px}' +
        '#mid-ck button{flex:1 1 0;min-height:44px;font:inherit;font-weight:700;font-size:15px;cursor:pointer;' +
        'background:#0b0d12;color:#fff;border:2px solid #0b0d12;padding:8px 12px}' +
        '#mid-ck button:hover{background:#2f3440}' +
        '@media print{#mid-ck{display:none}}';
      document.head.appendChild(st);
    }
    box = document.createElement('div');
    box.id = 'mid-ck';
    box.setAttribute('role', 'region');
    box.setAttribute('aria-label', 'Avviso sui cookie');
    box.innerHTML =
      '<p>Questo sito conta le visite con Google Analytics, che usa dei cookie. Serve solo a sapere quali pagine vengono lette: niente pubblicità. <a href="' + RADICE + 'il-sito/#visite">Come funziona</a></p>' +
      '<div class="mid-ck-b"><button type="button" data-v="si">Accetto</button><button type="button" data-v="no">Rifiuto</button></div>';
    box.addEventListener('click', function (e) {
      var b = e.target.closest ? e.target.closest('button[data-v]') : null;
      if (b) scegli(b.getAttribute('data-v'));
    });
    document.body.appendChild(box);
  }
  window.midCookie = mostra;
  var scelta = leggi();
  if (scelta === 'si') avvia();
  else if (scelta === 'no') togliCookie(); // cookie rimasti da prima del rifiuto
  else if (!navigator.webdriver) {
    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', mostra); else mostra();
  }
})();

/* "Come citarci": riquadro in fondo a ogni pagina (dentro il <footer>, o in fondo a <main> se manca).
   Licenza scelta da Davide il 15/11/2026: CC BY-NC 4.0. Spiegazione lunga in il-sito/#citare. */
(function () {
  'use strict';
  try {
    if (document.getElementById('mid-cita')) return;
    var src = (document.currentScript && document.currentScript.src) || '';
    var RADICE = src ? src.replace(/menu\.js(\?.*)?$/, '') : '/';
    function metti() {
      if (document.getElementById('mid-cita')) return;
      var dove = document.querySelector('main footer') || document.querySelector('footer') || document.querySelector('main');
      if (!dove) return;
      var st = document.createElement('style');
      st.textContent = '#mid-cita{margin:1.2em 0;padding:12px 14px;border:3px solid #0b0d12;border-left:10px solid #E30613;background:#fff;color:#0b0d12;font-size:15px;line-height:1.45}' +
        '#mid-cita a{color:#0b0d12;text-decoration:underline;text-underline-offset:2px}#mid-cita q{font-weight:700;quotes:"«" "»"}';
      document.head.appendChild(st);
      var p = document.createElement('p');
      p.id = 'mid-cita';
      p.innerHTML = '<b>Come citarci.</b> Grafici, mappe e testi di Milano in dati si possono riusare solo per scopi non commerciali, scrivendo sempre <q>Fonte: Milano in dati, milanoindati.it</q> con il link alla pagina (licenza <a href="https://creativecommons.org/licenses/by-nc/4.0/deed.it" rel="license noopener">CC BY-NC 4.0</a>). Per usi commerciali serve il permesso: <a href="mailto:davide.caniatti@gmail.com">davide.caniatti@gmail.com</a>. I dati delle fonti restano con le loro licenze, elencate qui sopra. <a href="' + RADICE + 'il-sito/#citare">Tutte le regole</a>';
      if (dove.tagName === 'FOOTER') dove.insertBefore(p, dove.firstChild); else dove.appendChild(p);
      // rimando al profilo Instagram (aperto il 18/11/2026), subito sotto "Come citarci"
      var ig = document.createElement('p');
      ig.id = 'mid-social';
      ig.style.cssText = 'margin:0 0 1.2em;font-size:15px;line-height:1.45;color:#0b0d12';
      ig.innerHTML = '<b>Milano in dati è anche su Instagram:</b> <a href="https://www.instagram.com/milanoindati/" rel="me noopener" style="color:#0b0d12;font-weight:700;text-decoration:underline;text-underline-offset:2px">@milanoindati</a>, un dato su Milano ogni settimana.';
      p.insertAdjacentElement('afterend', ig);
    }
    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', metti); else metti();
  } catch (e) { /* senza riquadro */ }
})();
