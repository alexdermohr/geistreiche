"""Stationable arithmetic guardians, bounded data rather than imported code.
WG1 + operation + minA/maxA + minB/maxB + extra (six ASCII digits).
1 add, 2 multiply, 3 multiply then add extra. Each range contains at least
two choices, max 9, so grade-4 challenges and fresh repair tasks are bounded.
"""
PERSONAL=['GeistCode','GeistName','GeistForm']
VARS=PERSONAL+"""GeistEingabe GeistGültig GeistIndex GeistOp GeistMinA GeistMaxA GeistMinB GeistMaxB GeistExtra GeistA GeistB GeistVorA GeistVorB GeistAntwort GeistFrage GeistVersuch GeistLetzterBesuch GeistAktion GeistZiel GeistQuiz GeistFach GeistTeil GeistZeichen GeistVariante GeistFeld GeistPrüfung""".split()
LISTS=['Geist am Ort','Geistname am Ort','Geistform am Ort']
SCRATCH_LISTS=['Quizteile']
def install(g):
    b,v,eq,gt,lt,item,join,both,either,not_,menu,note=[g[k] for k in ('b','v','eq','gt','lt','item','join','both','either','not_','menu','note')]
    def digit(i):return b.letter(i,v('GeistEingabe'))
    def parse_math():
        return [b.set('GeistGültig',1),b.iff(not_(both(b.eq(b.length(v('GeistEingabe')),9),b.eq(digit(1),'W'),b.eq(digit(2),'G'),b.eq(digit(3),'1'))),[b.set('GeistGültig',0)]),
            b.set('GeistIndex',4),b.repeat(6,[b.iff(not_(b.has('0123456789',b.letter(v('GeistIndex'),v('GeistEingabe')))),[b.set('GeistGültig',0)]),b.change('GeistIndex',1)]),
            *[b.set(n,b.plus(digit(i),0)) for i,n in enumerate(['GeistOp','GeistMinA','GeistMaxA','GeistMinB','GeistMaxB','GeistExtra'],4)],
            b.iff(not_(both(gt('GeistOp',0),lt('GeistOp',4),gt('GeistMinA',0),gt('GeistMinB',0),lt('GeistMinA',v('GeistMaxA')),lt('GeistMinB',v('GeistMaxB')),lt('GeistMaxA',10),lt('GeistMaxB',10),either(both(lt('GeistOp',3),eq('GeistExtra',0)),both(eq('GeistOp',3),gt('GeistExtra',0),lt('GeistExtra',10))))),[b.set('GeistGültig',0)])]
    def qpart(i):return item('Quizteile',i)
    def parse_quiz():
        # Four different short-answer questions: one initial and up to three repairs.
        # Structural validation is not a claim of factual correctness.
        return [b.set('GeistGültig',1),b.clear('Quizteile'),b.set('GeistTeil',''),b.set('GeistIndex',1),
            b.iff(either(b.lt(b.length(v('GeistEingabe')),20),b.gt(b.length(v('GeistEingabe')),650)),[b.set('GeistGültig',0)],[
                b.repeat(b.length(v('GeistEingabe')),[
                    b.set('GeistZeichen',b.letter(v('GeistIndex'),v('GeistEingabe'))),
                    b.iff(eq('GeistZeichen','|'),[b.add('Quizteile',v('GeistTeil')),b.set('GeistTeil','')],[b.set('GeistTeil',join(v('GeistTeil'),v('GeistZeichen')))]),
                    b.change('GeistIndex',1)]),b.add('Quizteile',v('GeistTeil'))]),
            b.set('GeistFach',b.plus(qpart(2),0)),
            b.iff(not_(both(b.eq(b.llen('Quizteile'),10),b.eq(qpart(1),'WQ1'),gt('GeistFach',5),lt('GeistFach',16),b.eq(v('GeistFach'),b.round(v('GeistFach'))))),[b.set('GeistGültig',0)]),
            *[b.iff(not_(both(b.gt(b.length(qpart(i)),2),b.lt(b.length(qpart(i)),121),b.gt(b.length(qpart(i+1)),0),b.lt(b.length(qpart(i+1)),33),not_(b.eq(qpart(i+1),'h')),not_(b.eq(b.letter(1,qpart(i+1)),' ')),not_(b.eq(b.letter(b.length(qpart(i+1)),qpart(i+1)),' ')),not_(b.eq(b.letter(1,qpart(i)),' ')),*[not_(b.eq(qpart(i),qpart(j))) for j in range(3,i,2)])),[b.set('GeistGültig',0)]) for i in (3,5,7,9)]]
    def parse():
        return [b.set('GeistQuiz',0),b.set('GeistFach',2),
            b.iff(both(b.eq(digit(1),'W'),b.eq(digit(2),'Q')),[b.set('GeistQuiz',1),*parse_quiz()],[*parse_math()])]
    b.procedure('Geistbauplan prüfen',parse(),4100,50)
    def generate_math():
        return [b.set('GeistA',b.rand(v('GeistMinA'),v('GeistMaxA'))),b.set('GeistB',b.rand(v('GeistMinB'),v('GeistMaxB'))),
            # Bounded deterministic fallback guarantees a distinct repair, no reroll loop.
            b.iff(both(eq('GeistA',v('GeistVorA')),eq('GeistB',v('GeistVorB'))),[
                b.iff(lt('GeistA',v('GeistMaxA')),[b.change('GeistA',1)],[b.set('GeistA',v('GeistMinA'))])]),
            b.set('GeistVorA',v('GeistA')),b.set('GeistVorB',v('GeistB')),
            b.iff(eq('GeistOp',1),[b.set('GeistFrage',join(v('GeistA'),' + ',v('GeistB'),' = ?')),b.set('Lösung',b.plus(v('GeistA'),v('GeistB')))],
                [b.iff(eq('GeistOp',2),[b.set('GeistFrage',join(v('GeistA'),' × ',v('GeistB'),' = ?')),b.set('Lösung',b.times(v('GeistA'),v('GeistB')))],
                    [b.set('GeistFrage',join(v('GeistA'),' × ',v('GeistB'),' + ',v('GeistExtra'),' = ?')),b.set('Lösung',b.plus(b.times(v('GeistA'),v('GeistB')),v('GeistExtra')))])]),
            ]
    def generate():
        return [b.set('GeistEingabe',item('Geist am Ort',v('Besuch'))),b.call('Geistbauplan prüfen'),
            b.iff(eq('GeistQuiz',1),[b.set('GeistFeld',b.plus(3,b.times(2,b.mod(b.plus(v('GeistVariante'),v('Reparatur')),4)))),b.set('GeistFrage',qpart(v('GeistFeld'))),b.set('Lösung',qpart(b.plus(v('GeistFeld'),1)))],generate_math()),
            b.set('AntwortOK',0),b.set('Phase','Schutzgeistduell'),b.back('Eigener Schutzgeist'),b.set('Text1',join(item('Geistname am Ort',v('Besuch')),': HALT!')),b.set('Text2',v('GeistFrage')),b.showvar('Text1'),b.showvar('Text2')]
    b.procedure('Eigener Schutzgeist erzeugt Aufgabe',generate(),4100,1000)
    def verify():
        # One authoritative answer check, independent of how the answer was produced.
        return [b.set('AntwortOK',0),b.iff(both(eq('GeistGültig',1),not_(eq('GeistAntwort','')),b.eq(v('GeistAntwort'),v('Lösung'))),[b.set('AntwortOK',1)]),
            b.showvar('Text1',False),b.showvar('Text2',False)]
    b.procedure('Eigener Schutzgeist prüft Antwort',verify(),4100,1850)
    def challenge():
        return [b.call('Eigener Schutzgeist erzeugt Aufgabe'),*g['question_art'](),
            b.iff(eq('GeistQuiz',1),[b.set('Hinweis','Überlege, welcher Fachbegriff zur Frage passt.'),b.set('Zusatz','Erinnere dich an ein Beispiel aus dem Unterricht.'),*g['answer_entry']('Wort, Zahl oder Ziffernfolge (Schutzgeistaufgabe; h = Tipp):')],
                [b.iff(eq('GeistOp',3),[b.set('Hinweis','Rechne zuerst mal, dann plus.')],[b.set('Hinweis','Berechne die angezeigte Rechenaufgabe.')]),b.set('Zusatz','Prüfe deinen Rechenweg.'),*g['answer_entry']('Deine Zahl (Schutzgeistaufgabe; h = Tipp):')]),
            b.set('GeistAntwort',v('AntwortText')),b.call('Eigener Schutzgeist prüft Antwort'),*g['hide_dialog'](),
            b.change('LernVersuche',1),b.iff(eq('AntwortOK',1),[b.change('LernRichtig',1),b.play('Fanfare')],[b.play('Versuch')]),
            b.set('Erklärung',''),*g['feedback'](custom=True),b.set('Phase','Aufgabe')]
    def valid_place():
        return both(gt('GeistZiel',0),lt('GeistZiel',33),b.eq(item('Besitz',v('GeistZiel')),v('Partei')),either(both(eq('GeistAktion',4),b.gt(b.length(item('Geist am Ort',v('GeistZiel'))),3)),both(eq('GeistAktion',3),eq('GeistGültig',1),b.eq(item('Typ',v('GeistZiel')),v('GeistFach')))))
    def ask_digit(prompt,low,high,n):
        return [b.ask(prompt),b.until(both(b.gt(b.ans(),low-1),b.lt(b.ans(),high+1),b.eq(b.ans(),b.round(b.ans()))),[b.ask(join('Ganze Zahl ',low,'–',high,':'))]),b.set(n,b.ans())]
    def make():
        return [*menu('Geistregel'),b.set('GeistOp',v('MenüWahl')),
            *ask_digit('Erste Zahl: kleinster Wert (1–8)',1,8,'GeistMinA'),b.ask('Erste Zahl: größter Wert, größer als kleinster und höchstens 9'),
            b.until(both(b.gt(b.ans(),v('GeistMinA')),b.lt(b.ans(),10),b.eq(b.ans(),b.round(b.ans()))),[b.ask('Größer als kleinster Wert, maximal 9:')]),b.set('GeistMaxA',b.ans()),
            *ask_digit('Zweite Zahl: kleinster Wert (1–8)',1,8,'GeistMinB'),b.ask('Zweite Zahl: größter Wert, größer als kleinster und höchstens 9'),
            b.until(both(b.gt(b.ans(),v('GeistMinB')),b.lt(b.ans(),10),b.eq(b.ans(),b.round(b.ans()))),[b.ask('Größer als kleinster Wert, maximal 9:')]),b.set('GeistMaxB',b.ans()),b.set('GeistExtra',0),
            b.iff(eq('GeistOp',3),ask_digit('Zusatz: Wie viel addieren? (1–9)',1,9,'GeistExtra')),
            b.set('GeistEingabe',join('WG1',v('GeistOp'),v('GeistMinA'),v('GeistMaxA'),v('GeistMinB'),v('GeistMaxB'),v('GeistExtra')))]
    def make_quiz():
        seq=[*menu('Geistfach'),b.set('GeistEingabe',join('WQ1|',v('MenüWahl')))]
        for i in range(1,5):
            for desc,lo,hi in [('Frage',3,120),('eindeutige Kurzantwort',1,32)]:
                seq += [b.ask(f'{i}. {desc} (kein |):'),
                    b.until(both(b.gt(b.length(b.ans()),lo-1),b.lt(b.length(b.ans()),hi+1),not_(b.has(b.ans(),'|'))),[b.ask('Bitte kurze gültige Eingabe ohne |:')]),
                    b.set('GeistEingabe',join(v('GeistEingabe'),'|',b.ans()))]
        return seq
    def review():
        # A third person explicitly reviews the content, not just the code structure.
        return [b.iff(eq('GeistQuiz',1),[
            b.iff(eq('Hotseat',0),[b.set('GeistGültig',0),*note('Quizgeister gibt es im Zweispielermodus.')],[
                *note('Gebt das Gerät einer Lehrkraft oder dritten Person. Prüft die Fragen und andere mögliche richtige Antworten.'),
                *[b.iff(eq('GeistGültig',1),[
                    *g['dialog_lines'](qpart(i)),*menu('QuizPrüfen',f'Frage {(i-1)//2} von 4',join('Lösung: ',qpart(i+1))),*g['hide_dialog'](),
                    b.iff(eq('MenüWahl',2),[b.set('GeistGültig',0)])
                ]) for i in (3,5,7,9)],
                *note('Gebt das Gerät zurück zum Ersteller.')
            ])
        ])]
    def edit():
        return [b.set('GeistEingabe',''),b.iff(eq('GeistAktion',1),make(),[b.iff(eq('GeistAktion',5),make_quiz(),[b.ask('WG1-Bauplan oder WQ1-Quizcode aus Scratch eingeben (0 = abbrechen):'),b.set('GeistEingabe',b.ans())])]),
            b.iff(not_(eq('GeistEingabe','0')),[b.call('Geistbauplan prüfen'),b.iff(eq('GeistGültig',1),review()),
                b.iff(eq('GeistGültig',1),[
                    b.ask('Name deines Schutzgeistes (1–20 Zeichen):'),b.until(both(b.gt(b.length(b.ans()),0),b.lt(b.length(b.ans()),21)),[b.ask('1–20 Zeichen:')]),
                    b.set('GeistName',b.ans()),*menu('Geistform'),b.set('GeistForm',v('MenüWahl')),b.set('GeistCode',v('GeistEingabe')),
                    *note('Bauplan gespeichert.')],
                    note('Ungültiger Bauplan. Bisheriger Schutzgeist bleibt.'))
            ])]
    def workshop():
        return [*g['hud']('start'),b.iff(lt('BlockStufe',5),note('Lerne zuerst CODE 1–5 für deinen eigenen Schutzgeist.'),[
            b.set('MenüErlaubt','|0|1|2|3|4|'),b.iff(eq('Hotseat',1),[b.set('MenüErlaubt','|0|1|2|3|4|5|')]),*menu('Geistschmiede',allowed=False),b.set('GeistAktion',v('MenüWahl')),
            b.iff(either(eq('GeistAktion',1),eq('GeistAktion',2),eq('GeistAktion',5)),edit()),
            b.iff(either(eq('GeistAktion',3),eq('GeistAktion',4)),[
                b.set('GeistEingabe',v('GeistCode')),b.call('Geistbauplan prüfen'),
                b.iff(either(eq('GeistAktion',4),both(eq('GeistGültig',1),either(eq('GeistQuiz',0),eq('Hotseat',1)))),[
                    *note('Wähle jetzt eine eigene passende Lernstätte. Andere Schaltfläche = abbrechen.'),
                    *g['overview'](),b.set('Auswahl',0),b.waituntil(gt('Auswahl',0)),b.set('GeistZiel',v('Auswahl')),b.set('Phase','Menü'),
                    b.iff(valid_place(),[b.iff(eq('GeistAktion',3),[
                        b.replace('Geist am Ort',v('GeistZiel'),v('GeistCode')),b.replace('Geistname am Ort',v('GeistZiel'),v('GeistName')),b.replace('Geistform am Ort',v('GeistZiel'),v('GeistForm')),*note(join(v('GeistName'),' bewacht jetzt ',item('Namen',v('GeistZiel')),'.'))],
                        [*clear(g,'GeistZiel'),*note('Eigener Schutzgeist entfernt.')])],note('Keine eigene passende Lernstätte gewählt.'))
                ],note('Erstelle oder lade zuerst einen Bauplan.'))
            ])
        ]),*g['overview']()]
    return challenge,workshop

def clear(g,site):
    b,v=g['b'],g['v']
    return [b.replace(n,v(site),0) for n in LISTS]

def art(g):
    rect,txt,svg,asset=g['rect'],g['txt'],g['svg'],g['asset']
    body=rect(0,0,480,360,'#213847')+rect(12,48,456,252,'#304d58',13,'#b99e64')+txt(25,79,'Schutzgeistduell',21,'#f1d08a',700)
    return [asset('Eigener Schutzgeist',svg(480,360,body)),g['panel']('Geistschmiede','Die Geistschmiede',['Baue eine Rechenregel (WG1) oder ein Quiz (WQ1).','Setze den Schutzgeist an einer passenden eigenen Stätte ein.','Er stellt dort eine echte wechselnde Aufgabe.','Keine zusätzlichen XP, kein zusätzlicher Zug.'])]
