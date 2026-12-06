"""Stationable arithmetic guardians, bounded data rather than imported code.
WG1 + operation + minA/maxA + minB/maxB + extra (six ASCII digits).
1 add, 2 multiply, 3 multiply then add extra. Each range contains at least
two choices, max 9, so grade-4 challenges and fresh repair tasks are bounded.
"""
PERSONAL=['WacheCode','WacheName','WacheForm']
VARS=PERSONAL+"""WacheEingabe WacheGültig WacheIndex WacheOp WacheMinA WacheMaxA WacheMinB WacheMaxB WacheExtra WacheA WacheB WacheVorA WacheVorB WacheAntwort WacheFrage WacheVersuch WacheLetzterBesuch WacheAktion WacheZiel WacheQuiz WacheFach WacheTeil WacheZeichen WacheVariante WacheFeld WachePrüfung""".split()
LISTS=['Wache am Ort','Wachname am Ort','Wachform am Ort']
SCRATCH_LISTS=['Quizteile']
def install(g):
    b,v,eq,gt,lt,item,join,both,either,not_,menu,note=[g[k] for k in ('b','v','eq','gt','lt','item','join','both','either','not_','menu','note')]
    def digit(i):return b.letter(i,v('WacheEingabe'))
    def parse_math():
        return [b.set('WacheGültig',1),b.iff(not_(both(b.eq(b.length(v('WacheEingabe')),9),b.eq(digit(1),'W'),b.eq(digit(2),'G'),b.eq(digit(3),'1'))),[b.set('WacheGültig',0)]),
            b.set('WacheIndex',4),b.repeat(6,[b.iff(not_(b.has('0123456789',b.letter(v('WacheIndex'),v('WacheEingabe')))),[b.set('WacheGültig',0)]),b.change('WacheIndex',1)]),
            *[b.set(n,b.plus(digit(i),0)) for i,n in enumerate(['WacheOp','WacheMinA','WacheMaxA','WacheMinB','WacheMaxB','WacheExtra'],4)],
            b.iff(not_(both(gt('WacheOp',0),lt('WacheOp',4),gt('WacheMinA',0),gt('WacheMinB',0),lt('WacheMinA',v('WacheMaxA')),lt('WacheMinB',v('WacheMaxB')),lt('WacheMaxA',10),lt('WacheMaxB',10),either(both(lt('WacheOp',3),eq('WacheExtra',0)),both(eq('WacheOp',3),gt('WacheExtra',0),lt('WacheExtra',10))))),[b.set('WacheGültig',0)])]
    def qpart(i):return item('Quizteile',i)
    def parse_quiz():
        # Four different short-answer questions: one initial and up to three repairs.
        # Structural validation is not a claim of factual correctness.
        return [b.set('WacheGültig',1),b.clear('Quizteile'),b.set('WacheTeil',''),b.set('WacheIndex',1),
            b.iff(either(b.lt(b.length(v('WacheEingabe')),20),b.gt(b.length(v('WacheEingabe')),650)),[b.set('WacheGültig',0)],[
                b.repeat(b.length(v('WacheEingabe')),[
                    b.set('WacheZeichen',b.letter(v('WacheIndex'),v('WacheEingabe'))),
                    b.iff(eq('WacheZeichen','|'),[b.add('Quizteile',v('WacheTeil')),b.set('WacheTeil','')],[b.set('WacheTeil',join(v('WacheTeil'),v('WacheZeichen')))]),
                    b.change('WacheIndex',1)]),b.add('Quizteile',v('WacheTeil'))]),
            b.set('WacheFach',b.plus(qpart(2),0)),
            b.iff(not_(both(b.eq(b.llen('Quizteile'),10),b.eq(qpart(1),'WQ1'),gt('WacheFach',5),lt('WacheFach',16),b.eq(v('WacheFach'),b.round(v('WacheFach'))))),[b.set('WacheGültig',0)]),
            *[b.iff(not_(both(b.gt(b.length(qpart(i)),2),b.lt(b.length(qpart(i)),121),b.gt(b.length(qpart(i+1)),0),b.lt(b.length(qpart(i+1)),33),not_(b.eq(qpart(i+1),'h')),not_(b.eq(b.letter(1,qpart(i+1)),' ')),not_(b.eq(b.letter(b.length(qpart(i+1)),qpart(i+1)),' ')),not_(b.eq(b.letter(1,qpart(i)),' ')),*[not_(b.eq(qpart(i),qpart(j))) for j in range(3,i,2)])),[b.set('WacheGültig',0)]) for i in (3,5,7,9)]]
    def parse():
        return [b.set('WacheQuiz',0),b.set('WacheFach',2),
            b.iff(both(b.eq(digit(1),'W'),b.eq(digit(2),'Q')),[b.set('WacheQuiz',1),*parse_quiz()],[*parse_math()])]
    b.procedure('Wächterbauplan prüfen',parse(),4100,50)
    def generate_math():
        return [b.set('WacheA',b.rand(v('WacheMinA'),v('WacheMaxA'))),b.set('WacheB',b.rand(v('WacheMinB'),v('WacheMaxB'))),
            # Bounded deterministic fallback guarantees a distinct repair, no reroll loop.
            b.iff(both(eq('WacheA',v('WacheVorA')),eq('WacheB',v('WacheVorB'))),[
                b.iff(lt('WacheA',v('WacheMaxA')),[b.change('WacheA',1)],[b.set('WacheA',v('WacheMinA'))])]),
            b.set('WacheVorA',v('WacheA')),b.set('WacheVorB',v('WacheB')),
            b.iff(eq('WacheOp',1),[b.set('WacheFrage',join(v('WacheA'),' + ',v('WacheB'),' = ?')),b.set('Lösung',b.plus(v('WacheA'),v('WacheB')))],
                [b.iff(eq('WacheOp',2),[b.set('WacheFrage',join(v('WacheA'),' × ',v('WacheB'),' = ?')),b.set('Lösung',b.times(v('WacheA'),v('WacheB')))],
                    [b.set('WacheFrage',join(v('WacheA'),' × ',v('WacheB'),' + ',v('WacheExtra'),' = ?')),b.set('Lösung',b.plus(b.times(v('WacheA'),v('WacheB')),v('WacheExtra')))])]),
            ]
    def generate():
        return [b.set('WacheEingabe',item('Wache am Ort',v('Besuch'))),b.call('Wächterbauplan prüfen'),
            b.iff(eq('WacheQuiz',1),[b.set('WacheFeld',b.plus(3,b.times(2,b.mod(b.plus(v('WacheVariante'),v('Reparatur')),4)))),b.set('WacheFrage',qpart(v('WacheFeld'))),b.set('Lösung',qpart(b.plus(v('WacheFeld'),1)))],generate_math()),
            b.set('AntwortOK',0),b.set('Phase','Wächterduell'),b.back('Eigener Wächter'),b.set('Text1',join(item('Wachname am Ort',v('Besuch')),': HALT!')),b.set('Text2',v('WacheFrage')),b.showvar('Text1'),b.showvar('Text2')]
    b.procedure('Eigener Wächter erzeugt Aufgabe',generate(),4100,1000)
    def verify():
        # One authoritative answer check, independent of how the answer was produced.
        return [b.set('AntwortOK',0),b.iff(both(eq('WacheGültig',1),not_(eq('WacheAntwort','')),b.eq(v('WacheAntwort'),v('Lösung'))),[b.set('AntwortOK',1)]),
            b.showvar('Text1',False),b.showvar('Text2',False)]
    b.procedure('Eigener Wächter prüft Antwort',verify(),4100,1850)
    def challenge():
        return [b.call('Eigener Wächter erzeugt Aufgabe'),*g['question_art'](),
            b.iff(eq('WacheQuiz',1),[b.set('Hinweis','Überlege, welcher Fachbegriff zur Frage passt.'),b.set('Zusatz','Erinnere dich an ein Beispiel aus dem Unterricht.'),*g['answer_entry']('Wort, Zahl oder Ziffernfolge (Wächteraufgabe; h = Tipp):')],
                [b.iff(eq('WacheOp',3),[b.set('Hinweis','Rechne zuerst mal, dann plus.')],[b.set('Hinweis','Berechne die angezeigte Rechenaufgabe.')]),b.set('Zusatz','Prüfe deinen Rechenweg.'),*g['answer_entry']('Deine Zahl (Wächteraufgabe; h = Tipp):')]),
            b.set('WacheAntwort',v('AntwortText')),b.call('Eigener Wächter prüft Antwort'),*g['hide_dialog'](),
            b.change('LernVersuche',1),b.iff(eq('AntwortOK',1),[b.change('LernRichtig',1),b.play('Fanfare')],[b.play('Versuch')]),
            b.set('Erklärung',''),*g['feedback'](custom=True),b.set('Phase','Aufgabe')]
    def valid_place():
        return both(gt('WacheZiel',0),lt('WacheZiel',33),b.eq(item('Besitz',v('WacheZiel')),v('Partei')),either(both(eq('WacheAktion',4),b.gt(b.length(item('Wache am Ort',v('WacheZiel'))),3)),both(eq('WacheAktion',3),eq('WacheGültig',1),b.eq(item('Typ',v('WacheZiel')),v('WacheFach')))))
    def ask_digit(prompt,low,high,n):
        return [b.ask(prompt),b.until(both(b.gt(b.ans(),low-1),b.lt(b.ans(),high+1),b.eq(b.ans(),b.round(b.ans()))),[b.ask(join('Ganze Zahl ',low,'–',high,':'))]),b.set(n,b.ans())]
    def make():
        return [*menu('Wachregel'),b.set('WacheOp',v('MenüWahl')),
            *ask_digit('Erste Zahl: kleinster Wert (1–8)',1,8,'WacheMinA'),b.ask('Erste Zahl: größter Wert, größer als kleinster und höchstens 9'),
            b.until(both(b.gt(b.ans(),v('WacheMinA')),b.lt(b.ans(),10),b.eq(b.ans(),b.round(b.ans()))),[b.ask('Größer als kleinster Wert, maximal 9:')]),b.set('WacheMaxA',b.ans()),
            *ask_digit('Zweite Zahl: kleinster Wert (1–8)',1,8,'WacheMinB'),b.ask('Zweite Zahl: größter Wert, größer als kleinster und höchstens 9'),
            b.until(both(b.gt(b.ans(),v('WacheMinB')),b.lt(b.ans(),10),b.eq(b.ans(),b.round(b.ans()))),[b.ask('Größer als kleinster Wert, maximal 9:')]),b.set('WacheMaxB',b.ans()),b.set('WacheExtra',0),
            b.iff(eq('WacheOp',3),ask_digit('Zusatz: Wie viel addieren? (1–9)',1,9,'WacheExtra')),
            b.set('WacheEingabe',join('WG1',v('WacheOp'),v('WacheMinA'),v('WacheMaxA'),v('WacheMinB'),v('WacheMaxB'),v('WacheExtra')))]
    def make_quiz():
        seq=[*menu('Wachfach'),b.set('WacheEingabe',join('WQ1|',v('MenüWahl')))]
        for i in range(1,5):
            for desc,lo,hi in [('Frage',3,120),('eindeutige Kurzantwort',1,32)]:
                seq += [b.ask(f'{i}. {desc} (kein |):'),
                    b.until(both(b.gt(b.length(b.ans()),lo-1),b.lt(b.length(b.ans()),hi+1),not_(b.has(b.ans(),'|'))),[b.ask('Bitte kurze gültige Eingabe ohne |:')]),
                    b.set('WacheEingabe',join(v('WacheEingabe'),'|',b.ans()))]
        return seq
    def review():
        # A third person explicitly reviews the content, not just the code structure.
        return [b.iff(eq('WacheQuiz',1),[
            b.iff(eq('Hotseat',0),[b.set('WacheGültig',0),*note('Quizwächter gibt es im Zweispielermodus.')],[
                *note('Gebt das Gerät einer Lehrkraft oder dritten Person. Prüft die Fragen und andere mögliche richtige Antworten.'),
                *[b.iff(eq('WacheGültig',1),[
                    *g['dialog_lines'](qpart(i)),*menu('QuizPrüfen',f'Frage {(i-1)//2} von 4',join('Lösung: ',qpart(i+1))),*g['hide_dialog'](),
                    b.iff(eq('MenüWahl',2),[b.set('WacheGültig',0)])
                ]) for i in (3,5,7,9)],
                *note('Gebt das Gerät zurück zum Ersteller.')
            ])
        ])]
    def edit():
        return [b.set('WacheEingabe',''),b.iff(eq('WacheAktion',1),make(),[b.iff(eq('WacheAktion',5),make_quiz(),[b.ask('WG1-Bauplan oder WQ1-Quizcode aus Scratch eingeben (0 = abbrechen):'),b.set('WacheEingabe',b.ans())])]),
            b.iff(not_(eq('WacheEingabe','0')),[b.call('Wächterbauplan prüfen'),b.iff(eq('WacheGültig',1),review()),
                b.iff(eq('WacheGültig',1),[
                    b.ask('Name deines Wächters (1–20 Zeichen):'),b.until(both(b.gt(b.length(b.ans()),0),b.lt(b.length(b.ans()),21)),[b.ask('1–20 Zeichen:')]),
                    b.set('WacheName',b.ans()),*menu('Wachform'),b.set('WacheForm',v('MenüWahl')),b.set('WacheCode',v('WacheEingabe')),
                    *note('Bauplan gespeichert.')],
                    note('Ungültiger Bauplan. Bisheriger Wächter bleibt.'))
            ])]
    def workshop():
        return [*g['hud']('start'),b.iff(lt('BlockStufe',5),note('Lerne zuerst CODE 1–5 für deinen eigenen Wächter.'),[
            b.set('MenüErlaubt','|0|1|2|3|4|'),b.iff(eq('Hotseat',1),[b.set('MenüErlaubt','|0|1|2|3|4|5|')]),*menu('Wächterbau',allowed=False),b.set('WacheAktion',v('MenüWahl')),
            b.iff(either(eq('WacheAktion',1),eq('WacheAktion',2),eq('WacheAktion',5)),edit()),
            b.iff(either(eq('WacheAktion',3),eq('WacheAktion',4)),[
                b.set('WacheEingabe',v('WacheCode')),b.call('Wächterbauplan prüfen'),
                b.iff(either(eq('WacheAktion',4),both(eq('WacheGültig',1),either(eq('WacheQuiz',0),eq('Hotseat',1)))),[
                    *note('Wähle jetzt eine eigene passende Lernstätte. Andere Schaltfläche = abbrechen.'),
                    *g['overview'](),b.set('Auswahl',0),b.waituntil(gt('Auswahl',0)),b.set('WacheZiel',v('Auswahl')),b.set('Phase','Menü'),
                    b.iff(valid_place(),[b.iff(eq('WacheAktion',3),[
                        b.replace('Wache am Ort',v('WacheZiel'),v('WacheCode')),b.replace('Wachname am Ort',v('WacheZiel'),v('WacheName')),b.replace('Wachform am Ort',v('WacheZiel'),v('WacheForm')),*note(join(v('WacheName'),' bewacht jetzt ',item('Namen',v('WacheZiel')),'.'))],
                        [*clear(g,'WacheZiel'),*note('Eigener Wächter entfernt.')])],note('Keine eigene passende Lernstätte gewählt.'))
                ],note('Erstelle oder lade zuerst einen Bauplan.'))
            ])
        ]),*g['overview']()]
    return challenge,workshop

def clear(g,site):
    b,v=g['b'],g['v']
    return [b.replace(n,v(site),0) for n in LISTS]

def art(g):
    rect,txt,svg,asset=g['rect'],g['txt'],g['svg'],g['asset']
    body=rect(0,0,480,360,'#213847')+rect(12,48,456,252,'#304d58',13,'#b99e64')+txt(25,79,'Wächterduell',21,'#f1d08a',700)
    return [asset('Eigener Wächter',svg(480,360,body)),g['panel']('Wächterbau','Die Wächterwerkstatt',['Baue eine Rechenregel (WG1) oder ein Quiz (WQ1).','Setze den Wächter an einer passenden eigenen Stätte ein.','Er stellt dort eine echte wechselnde Aufgabe.','Keine zusätzlichen XP, kein zusätzlicher Zug.'])]
