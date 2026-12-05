"""Stationable arithmetic guardians, bounded data rather than imported code.
WG1 + operation + minA/maxA + minB/maxB + extra (six ASCII digits).
1 add, 2 multiply, 3 multiply then add extra. Each range contains at least
two choices, max 9, so grade-4 challenges and fresh repair tasks are bounded.
"""
PERSONAL=['WacheCode','WacheName','WacheForm']
VARS=PERSONAL+"""WacheEingabe WacheGültig WacheIndex WacheOp WacheMinA WacheMaxA WacheMinB WacheMaxB WacheExtra WacheA WacheB WacheVorA WacheVorB WacheAntwort WacheFrage WacheVersuch WacheLetzterBesuch WacheAktion WacheZiel""".split()
LISTS=['Wache am Ort','Wachname am Ort','Wachform am Ort']
def install(g):
    b,v,eq,gt,lt,item,join,both,either,not_,choose,note=[g[k] for k in ('b','v','eq','gt','lt','item','join','both','either','not_','choose','note')]
    def digit(i):return b.letter(i,v('WacheEingabe'))
    def parse():
        return [b.set('WacheGültig',1),b.iff(not_(both(b.eq(b.length(v('WacheEingabe')),9),b.eq(digit(1),'W'),b.eq(digit(2),'G'),b.eq(digit(3),'1'))),[b.set('WacheGültig',0)]),
            b.set('WacheIndex',4),b.repeat(6,[b.iff(not_(b.has('0123456789',b.letter(v('WacheIndex'),v('WacheEingabe')))),[b.set('WacheGültig',0)]),b.change('WacheIndex',1)]),
            *[b.set(n,b.plus(digit(i),0)) for i,n in enumerate(['WacheOp','WacheMinA','WacheMaxA','WacheMinB','WacheMaxB','WacheExtra'],4)],
            b.iff(not_(both(gt('WacheOp',0),lt('WacheOp',4),gt('WacheMinA',0),gt('WacheMinB',0),lt('WacheMinA',v('WacheMaxA')),lt('WacheMinB',v('WacheMaxB')),lt('WacheMaxA',10),lt('WacheMaxB',10),either(both(lt('WacheOp',3),eq('WacheExtra',0)),both(eq('WacheOp',3),gt('WacheExtra',0),lt('WacheExtra',10))))),[b.set('WacheGültig',0)])]
    b.procedure('Wächterbauplan prüfen',parse(),4100,50)
    def generate():
        return [b.set('WacheEingabe',item('Wache am Ort',v('Besuch'))),b.call('Wächterbauplan prüfen'),
            b.set('WacheA',b.rand(v('WacheMinA'),v('WacheMaxA'))),b.set('WacheB',b.rand(v('WacheMinB'),v('WacheMaxB'))),
            # Bounded deterministic fallback guarantees a distinct repair, no reroll loop.
            b.iff(both(eq('WacheA',v('WacheVorA')),eq('WacheB',v('WacheVorB'))),[
                b.iff(lt('WacheA',v('WacheMaxA')),[b.change('WacheA',1)],[b.set('WacheA',v('WacheMinA'))])]),
            b.set('WacheVorA',v('WacheA')),b.set('WacheVorB',v('WacheB')),
            b.iff(eq('WacheOp',1),[b.set('WacheFrage',join(v('WacheA'),' + ',v('WacheB'),' = ?')),b.set('Lösung',b.plus(v('WacheA'),v('WacheB')))],
                [b.iff(eq('WacheOp',2),[b.set('WacheFrage',join(v('WacheA'),' × ',v('WacheB'),' = ?')),b.set('Lösung',b.times(v('WacheA'),v('WacheB')))],
                    [b.set('WacheFrage',join(v('WacheA'),' × ',v('WacheB'),' + ',v('WacheExtra'),' = ?')),b.set('Lösung',b.plus(b.times(v('WacheA'),v('WacheB')),v('WacheExtra')))])]),
            b.set('AntwortOK',0),b.set('Phase','Wächterduell'),b.back('Eigener Wächter'),b.set('Text1',join(item('Wachname am Ort',v('Besuch')),': HALT!')),b.set('Text2',v('WacheFrage')),b.showvar('Text1'),b.showvar('Text2')]
    b.procedure('Eigener Wächter erzeugt Aufgabe',generate(),4100,1000)
    def verify():
        # One authoritative answer check, independent of how the answer was produced.
        return [b.set('AntwortOK',0),b.iff(both(eq('WacheGültig',1),not_(eq('WacheAntwort','')),b.eq(v('WacheAntwort'),v('Lösung'))),[b.set('AntwortOK',1)]),
            b.showvar('Text1',False),b.showvar('Text2',False)]
    b.procedure('Eigener Wächter prüft Antwort',verify(),4100,1850)
    def challenge():
        return [b.call('Eigener Wächter erzeugt Aufgabe'),b.set('Hinweis','Rechne zuerst mal, dann plus.'),b.set('Zusatz','Prüfe deinen Rechenweg.'),
            *g['answer_entry']('Deine Zahl (Wächteraufgabe; h = Tipp):'),b.set('WacheAntwort',v('AntwortText')),b.call('Eigener Wächter prüft Antwort'),
            b.change('LernVersuche',1),b.iff(eq('AntwortOK',1),[b.change('LernRichtig',1),b.play('Fanfare')],[b.play('Versuch')]),
            *g['feedback'](),b.ask(join(v('WacheFrage'),' Lösung: ',v('Lösung'),' · ',item('Wachname am Ort',v('Besuch')),'. Enter.')),b.set('Phase','Aufgabe')]
    def valid_place():
        return both(gt('WacheZiel',0),lt('WacheZiel',33),b.eq(item('Besitz',v('WacheZiel')),v('Partei')),b.eq(item('Typ',v('WacheZiel')),2))
    def ask_digit(prompt,low,high,n):
        return [b.ask(prompt),b.until(both(b.gt(b.ans(),low-1),b.lt(b.ans(),high+1),b.eq(b.ans(),b.round(b.ans()))),[b.ask(join('Ganze Zahl ',low,'–',high,':'))]),b.set(n,b.ans())]
    def make():
        return [*choose('Rechenregel: 1 plus, 2 mal, 3 mal und danach plus',[1,2,3]),b.set('WacheOp',b.ans()),
            *ask_digit('Erste Zahl: kleinster Wert (1–8)',1,8,'WacheMinA'),b.ask('Erste Zahl: größter Wert, größer als kleinster und höchstens 9'),
            b.until(both(b.gt(b.ans(),v('WacheMinA')),b.lt(b.ans(),10),b.eq(b.ans(),b.round(b.ans()))),[b.ask('Größer als kleinster Wert, maximal 9:')]),b.set('WacheMaxA',b.ans()),
            *ask_digit('Zweite Zahl: kleinster Wert (1–8)',1,8,'WacheMinB'),b.ask('Zweite Zahl: größter Wert, größer als kleinster und höchstens 9'),
            b.until(both(b.gt(b.ans(),v('WacheMinB')),b.lt(b.ans(),10),b.eq(b.ans(),b.round(b.ans()))),[b.ask('Größer als kleinster Wert, maximal 9:')]),b.set('WacheMaxB',b.ans()),b.set('WacheExtra',0),
            b.iff(eq('WacheOp',3),ask_digit('Zusatz: Wie viel addieren? (1–9)',1,9,'WacheExtra')),
            b.set('WacheEingabe',join('WG1',v('WacheOp'),v('WacheMinA'),v('WacheMaxA'),v('WacheMinB'),v('WacheMaxB'),v('WacheExtra')))]
    def edit():
        return [b.set('WacheEingabe',''),b.iff(eq('WacheAktion',1),make(),[b.ask('WG1-Bauplan aus Scratch eingeben (0 = abbrechen):'),b.set('WacheEingabe',b.ans())]),
            b.iff(not_(eq('WacheEingabe','0')),[b.call('Wächterbauplan prüfen'),
                b.iff(eq('WacheGültig',1),[
                    b.ask('Name deines Wächters (1–20 Zeichen):'),b.until(both(b.gt(b.length(b.ans()),0),b.lt(b.length(b.ans()),21)),[b.ask('1–20 Zeichen:')]),
                    b.set('WacheName',b.ans()),*choose('Gestalt: 1 Eule, 2 Waschbär, 3 Gans',[1,2,3]),b.set('WacheForm',b.ans()),b.set('WacheCode',v('WacheEingabe')),
                    b.ask(join('Bauplan ',v('WacheCode'),' gültig. Rechenregel und Zahlenbereiche werden zentral geprüft. Enter.'))],
                    [b.ask('Ungültiger Bauplan. Der bisherige Wächter bleibt unverändert. Enter.')])
            ])]
    def workshop():
        return [b.back('Wächterbau'),b.iff(lt('BlockStufe',5),[b.ask('Lerne zuerst CODE 1–5, dann kannst du einen eigenen Wächter einsetzen. Enter.')],[
            *choose('Wächter: 1 bauen, 2 WG1 importieren, 3 stationieren, 4 entfernen, 0 zurück',[0,1,2,3,4]),b.set('WacheAktion',b.ans()),
            b.iff(either(eq('WacheAktion',1),eq('WacheAktion',2)),edit()),
            b.iff(either(eq('WacheAktion',3),eq('WacheAktion',4)),[
                b.iff(either(eq('WacheAktion',4),b.eq(b.length(v('WacheCode')),9)),[
                    *note('Wähle jetzt eine eigene Rechenstätte: Konfettiwerk oder Muffinbank. Andere Schaltfläche = abbrechen.'),
                    *g['overview'](),b.set('Auswahl',0),b.waituntil(gt('Auswahl',0)),b.set('WacheZiel',v('Auswahl')),b.set('Phase','Menü'),
                    b.iff(valid_place(),[b.iff(eq('WacheAktion',3),[
                        b.replace('Wache am Ort',v('WacheZiel'),v('WacheCode')),b.replace('Wachname am Ort',v('WacheZiel'),v('WacheName')),b.replace('Wachform am Ort',v('WacheZiel'),v('WacheForm')),b.ask(join(v('WacheName'),' bewacht jetzt ',item('Namen',v('WacheZiel')),'. Enter.'))],
                        [*clear(g,'WacheZiel'),b.ask('Eigener Wächter entfernt. Standardwächter bleibt. Enter.')])],[b.ask('Keine eigene passende Rechenstätte gewählt. Nichts verändert. Enter.')])
                ],[b.ask('Erstelle oder importiere zuerst einen Bauplan. Enter.')])
            ])
        ]),*g['overview']()]
    return challenge,workshop

def clear(g,site):
    b,v=g['b'],g['v']
    return [b.replace(n,v(site),0) for n in LISTS]

def art(g):
    rect,txt,svg,asset=g['rect'],g['txt'],g['svg'],g['asset']
    body=rect(0,0,480,360,'#213847')+rect(12,48,456,252,'#304d58',13,'#b99e64')+txt(240,79,'EIN EIGENER WÄCHTER FORDERT DICH!',18,'#f1d08a',700,'middle')
    body+=txt(240,115,'Dieses Rätsel wurde von deinem Mitspieler entworfen.',14,'#fff2d6',600,'middle')+txt(240,272,'Rechne in deinem Tempo. Die Spielregie prüft die Lösung.',13,'#f1d08a',600,'middle')
    return [asset('Eigener Wächter',svg(480,360,body)),g['panel']('Wächterbau','Die Wächterwerkstatt',['Wähle eine eigene Rechenregel oder lade einen WG1-Code.','Setze den Wächter an einer eigenen Rechenstätte ein.','Er stellt dort eine echte wechselnde Aufgabe.','Keine zusätzlichen XP, kein zusätzlicher Zug.'])]
