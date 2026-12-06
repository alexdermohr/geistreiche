"""Small bounded teaching interpreter. Only the game controller owns progression.
Commands are readable list items, not native executable Scratch scripts. The
companion workshop uses actual Scratch scripts. No arbitrary code execution.
"""
COMMANDS={
1:'Sage „Hallo!“',2:'Ändere x um 30',3:'Ändere x um -30',
4:'Ändere y um 30',5:'Ändere y um -30',6:'Wiederhole 2 mal',
7:'Wiederhole 3 mal',8:'Wiederhole 4 mal',9:'Falls Schalter an, sonst',
10:'Setze Zähler auf 0',11:'Ändere Zähler um 1',12:'Backe 4 Muffins',
13:'Wechsle zu Lampe an',14:'Wechsle zu Lampe aus'}
PALETTES={1:[1,2,3],2:[2,3,4,5],3:[6,7,8,12],4:[9,13,14],5:[10,11,6,7,8],6:[10,7,11,9,13,14]}
TITLES=['Günther erwacht','Die Paketgans','Die Muffinfabrik','Das Glühbirnenlabor','Die Drachenzählerei','Schutzgeistprüfung']
# (target x, target y, target count) for two teaching probes and two field transfers.
GOALS={1:[(60,0,0),(-30,0,0),(90,0,0),(-60,0,0)],2:[(90,60,0),(-90,60,0),(60,60,0),(-60,30,0)],3:[(0,0,12),(0,0,16),(0,0,8),(0,0,28)],4:[(0,0,0),(0,0,1),(0,0,0),(0,0,1)],5:[(0,0,3),(0,0,4),(0,0,5),(0,0,7)],6:[(0,0,3)]}
EXAMPLES=[
(['Die Flagge startet die Befehle von oben nach unten.','Ändere x um 30: Günther geht nach rechts.','Sage Hallo: Günther spricht an seiner Position.','Was passiert bei Sage Hallo vor der Bewegung?'],'1 Er spricht zuerst, 2 Er geht zuerst',1,'Richtig ist 1: Reihenfolge bestimmt, was zuerst passiert.'),
(['Scratch: x wächst nach rechts, y nach oben.','Negative Zahlen bewegen in die Gegenrichtung.','Start: (0,0). Ändere x um 30, dann y um 30.','Wo steht die Gans?'],'1 (0,30), 2 (30,30)',2,'Richtig ist 2: Beide Koordinaten ändern sich getrennt.'),
(['Ein Wiederholungsblock führt seinen Inhalt mehrfach aus.','Wiederhole 2 mal: Backe 4 Muffins.','Backe ist hier ein vorbereiteter Spielbefehl.','Wie viele Muffins entstehen?'],'1 8, 2 6',1,'Richtig ist 1: 2 mal 4 = 8. Wiederholung spart Blöcke.'),
(['Falls Schalter an: Lampe an. Sonst: Lampe aus.','Eine Bedingung ist entweder wahr oder falsch.','Die Werkbank nimmt zwei Folgeblöcke: dann, sonst.','Was passiert bei offenem Schalter?'],'1 Lampe an, 2 Lampe aus',2,'Richtig ist 2: Der sonst-Zweig läuft, wenn die Bedingung falsch ist.'),
(['Eine Variable merkt sich eine Zahl.','Setze Zähler auf 0, dann ändere ihn um 1.','Wiederhole die Änderung dreimal insgesamt.','Wie lautet der Zähler danach?'],'1 0, 2 3',2,'Richtig ist 2: 0 + 1 + 1 + 1 = 3.')]
VARS="""BlockStufe BlockLektion BlockProbe BlockAktion BlockKommando BlockIndex BlockPC BlockWieder BlockCode BlockX BlockY BlockZähler BlockGruß BlockLampe BlockSchalter BlockFehler BlockErfolg BlockTest BlockModus BlockSchritt BlockZielX BlockZielY BlockZielZahl BlockSchleife BlockText BlockStatus BlockDuell BlockFach BlockSchutzgeistbonus BlockLetzteProbe BlockAbschluss""".split()
LISTS=['Dein Programm']
def art(g):
    rect,txt,svg,asset=g['rect'],g['txt'],g['svg'],g['asset']
    scenes=[]
    for n,title in enumerate(TITLES,1):
        if n<=5:scenes.append(g['panel'](f'Blockbeispiel {n}',title+' · Entdecken',EXAMPLES[n-1][0]))
        else:scenes.append(g['panel']('Blockbeispiel 6','Deine Schutzgeistprüfung',['Kombiniere Zähler, Wiederholung und Falls / sonst.','Beide Besucherarten werden getestet.','Der Lohn nutzt die vorhandene Schutzgeistverstärkung.']))
        for probe in range(1,len(GOALS[n])+1):
            gx,gy,count=GOALS[n][probe-1]
            goals={
                1:f'Gehe zu x = {gx}. Sage erst dort Hallo!',
                2:f'Bringe die Gans von (0,0) nach ({gx},{gy}).',
                3:f'Backe {count} Muffins mit mindestens einer Wiederholung.',
                4:'Schalter an: Lampe an. Schalter aus: Lampe aus.' if count==0 else 'Warnlampe: Schalter aus = Lampe an. Und umgekehrt.',
                5:f'Setze den Zähler auf 0. Zähle {count} Drachen.',6:'Zähle 3 Besucher. Bei Gegner (Schalter 1): Lampe an.'}
            hints={1:'Befehle laufen von oben nach unten. Flagge startet.',2:'x: rechts/links · y: oben/unten. Rote Felder meiden.',3:'Eine Wiederholung gilt für den nächsten Block.',4:'Nach Falls stehen genau zwei Aktionen: dann, sonst.',5:'Der Zähler startet bei 7. Erst zurücksetzen!',6:'Freund (0): Lampe aus. Nutze eine Wiederholung.'}
            body=rect(0,0,480,360,'#213847')+txt(12,48,f'BLOCKMAGIE {n}/5 · {title}' if n<=5 else 'BLOCKMAGIE · SCHUTZGEISTPRÜFUNG',19,'#f1d08a',700)
            body+=txt(12,70,goals[n],13)+txt(12,87,hints[n],12,'#e8d39e')
            body+=rect(8,94,226,171,'#304d58',6,'#ac9564')+rect(242,94,230,171,'#304d58',6,'#ac9564')
            body+=txt(15,107,'Wenn die grüne Flagge angeklickt wird',10,'#f4cf67',700)
            for i,op in enumerate(PALETTES[n]):
                y=103+i*26
                color='#4c97ff' if op in (2,3,4,5) else '#e5a02c' if op in (6,7,8,9) else '#9966ff' if op in (1,13,14) else '#e58b30'
                body+=rect(249,y,216,23,color,5)+txt(257,y+16,COMMANDS[op],13,'#fff',700)
            body+=txt(10,281,'Testen verändert nur die Übungswelt, nie die Karte.',12,'#e8d39e')
            scenes.append(asset(f'Block {n}-{probe}',svg(480,360,body)))
            # Separate result scene; large model and actual program state.
            body=rect(0,0,480,360,'#213847')+txt(14,48,title+' · Testlauf',20,'#f1d08a',700)
            body+=txt(14,68,goals[n],13)
            if n==2:
                for y in range(3):
                    for x in range(-3,4):
                        wall=abs(x)==1 and y==1
                        body+=rect(135+(x+3)*30,114+(2-y)*30,29,29,'#9b7770' if wall else '#a7bc8a',3,'#6b8673')
                body+=rect(135+(gx//30+3)*30,114+(2-gy//30)*30,29,29,'#d7ad60',3)
                body+=txt(240,219,'x / y: ein Feld = 30 Schritte',13,'#e8d39e',600,'middle')
            elif n==1:
                body+=rect(125,110,230,96,'#a4b993',6)+txt(240,219,'Günther begrüßt den Helden am Ziel.',13,'#e8d39e',600,'middle')
                body+=rect(240+gx-12,174,24,30,'#d7ad60',4)
            elif n in (4,6):
                body+=rect(142,110,196,110,'#304d58',8,'#b99e64')+txt(240,235,'Schalter und Lampe werden getrennt angezeigt.',13,'#e8d39e',600,'middle')
            else:
                body+=rect(120,110,240,100,'#304d58',8,'#b99e64')+txt(240,235,'Beobachte den Zähler bei jedem Befehl.',13,'#e8d39e',600,'middle')
            body+=txt(12,284,'Einzelschritt oder automatisch ausführen. Kein Zeitlimit.',12,'#e8d39e')
            scenes.append(asset(f'Blocktest {n}-{probe}',svg(480,360,body)))
    return scenes

def install(g):
    b,v,item,eq,gt,lt,not_,both,either,join,menu,note=[g[k] for k in ('b','v','item','eq','gt','lt','not_','both','either','join','menu','note')]
    P='Dein Programm'
    def cmd(i):return item(P,i)
    def allowed():
        return either(*[both(eq('BlockLektion',n),either(*[eq('BlockKommando',COMMANDS[o]) for o in ops])) for n,ops in PALETTES.items()])
    def primitive():
        # One simple action; bounds and semantic checks are enforced at every step.
        return [
            b.iff(eq('BlockKommando',COMMANDS[1]),[b.set('BlockGruß',v('BlockX'))]),
            *[b.iff(eq('BlockKommando',COMMANDS[o]),[b.change(axis,delta)]) for o,axis,delta in [(2,'BlockX',30),(3,'BlockX',-30),(4,'BlockY',30),(5,'BlockY',-30)]],
            b.iff(eq('BlockKommando',COMMANDS[10]),[b.set('BlockZähler',0)]),
            b.iff(eq('BlockKommando',COMMANDS[11]),[b.change('BlockZähler',1)]),
            b.iff(eq('BlockKommando',COMMANDS[12]),[b.change('BlockZähler',4)]),
            b.iff(eq('BlockKommando',COMMANDS[13]),[b.set('BlockLampe',1)]),
            b.iff(eq('BlockKommando',COMMANDS[14]),[b.set('BlockLampe',0)]),
            b.iff(either(gt('BlockX',90),lt('BlockX',-90),gt('BlockY',60),lt('BlockY',0),both(eq('BlockLektion',2),eq('BlockY',30),either(eq('BlockX',30),eq('BlockX',-30)))),[b.set('BlockFehler',1),b.set('BlockStatus','Kollision / Spielfeld verlassen')])]
    def simple():
        return either(*[eq('BlockKommando',COMMANDS[i]) for i in (1,2,3,4,5,10,11,12,13,14)])
    def execute():
        return [b.set('BlockKommando',cmd(v('BlockPC'))),b.set('BlockText',v('BlockKommando')),
            b.iff(allowed(),[
                b.iff(either(*[eq('BlockKommando',COMMANDS[i]) for i in (6,7,8)]),[
                    b.set('BlockWieder',2),b.iff(eq('BlockKommando',COMMANDS[7]),[b.set('BlockWieder',3)]),b.iff(eq('BlockKommando',COMMANDS[8]),[b.set('BlockWieder',4)]),
                    b.change('BlockPC',1),b.set('BlockKommando',cmd(v('BlockPC'))),
                    b.iff(both(allowed(),simple()),[b.set('BlockSchleife',1),b.repeat(v('BlockWieder'),[b.iff(eq('BlockFehler',0),[b.call('Blockmagie: Aktion ausführen'),b.wait(.22)])])],[b.set('BlockFehler',1),b.set('BlockStatus','Nach Wiederhole fehlt ein einfacher Block.')])
                ],[b.iff(eq('BlockKommando',COMMANDS[9]),[
                    b.change('BlockPC',1),b.set('BlockKommando',cmd(v('BlockPC'))),
                    b.iff(both(allowed(),simple()),[b.iff(eq('BlockSchalter',1),[b.call('Blockmagie: Aktion ausführen')])],[b.set('BlockFehler',1)]),
                    b.change('BlockPC',1),b.set('BlockKommando',cmd(v('BlockPC'))),
                    b.iff(both(allowed(),simple()),[b.iff(eq('BlockSchalter',0),[b.call('Blockmagie: Aktion ausführen')])],[b.set('BlockFehler',1)]),
                    b.iff(eq('BlockFehler',1),[b.set('BlockStatus','Falls braucht zwei einfache Aktionen.')])
                ],[b.call('Blockmagie: Aktion ausführen')])])
            ],[b.set('BlockFehler',1),b.set('BlockStatus','Unbekannter oder noch nicht gelernter Block.')]),
            b.change('BlockPC',1)]
    def hide():
        return [b.showlist(P,False),*[b.showvar(n,False) for n in ('BlockText','BlockStatus','BlockStufe','BlockX','BlockY','BlockZähler','BlockSchalter','BlockLampe')]]
    def reset_test():
        return [b.set('BlockPC',1),b.set('BlockX',0),b.set('BlockY',0),b.set('BlockZähler',0),b.set('BlockGruß',999),b.set('BlockLampe',-1),b.set('BlockSchleife',0),b.set('BlockFehler',0),
            b.iff(either(eq('BlockLektion',5),eq('BlockLektion',6)),[b.set('BlockZähler',7)])]
    def goal():
        return either(
            both(eq('BlockLektion',1),eq('BlockX',v('BlockZielX')),eq('BlockGruß',v('BlockZielX'))),
            both(eq('BlockLektion',2),eq('BlockX',v('BlockZielX')),eq('BlockY',v('BlockZielY'))),
            both(eq('BlockLektion',3),eq('BlockZähler',v('BlockZielZahl')),eq('BlockSchleife',1)),
            both(eq('BlockLektion',4),either(both(eq('BlockZielZahl',0),eq('BlockLampe',v('BlockSchalter'))),both(eq('BlockZielZahl',1),eq('BlockLampe',b.minus(1,v('BlockSchalter')))))),
            both(eq('BlockLektion',5),eq('BlockZähler',v('BlockZielZahl'))),
            both(eq('BlockLektion',6),eq('BlockZähler',3),eq('BlockSchleife',1),eq('BlockLampe',v('BlockSchalter'))))
    def run():
        return [b.set('BlockErfolg',1),b.set('BlockTest',0),b.set('BlockStatus','Test läuft'),b.showlist(P,False),b.showvar('BlockStufe',False),b.dynback(join('Blocktest ',v('BlockLektion'),'-',v('BlockProbe'))),
            b.showvar('BlockText'),b.iff(either(eq('BlockLektion',1),eq('BlockLektion',2)),[b.showvar('BlockX'),b.showvar('BlockY')]),
            b.iff(either(eq('BlockLektion',3),eq('BlockLektion',5),eq('BlockLektion',6)),[b.showvar('BlockZähler')]),b.iff(either(eq('BlockLektion',4),eq('BlockLektion',6)),[b.showvar('BlockSchalter'),b.showvar('BlockLampe')]),
            b.repeat(2,[
                b.iff(both(eq('BlockSchritt',0),either(eq('BlockTest',0),eq('BlockLektion',4),eq('BlockLektion',6))),[
                    *reset_test(),b.set('BlockSchalter',v('BlockTest')),
                    b.until(either(gt('BlockPC',b.llen(P)),gt('BlockPC',16),eq('BlockFehler',1)),[
                        b.set('BlockAktion',0),b.set('Phase','Blocklauf'),b.iff(eq('BlockModus',2),[b.waituntil(either(eq('BlockAktion',22),eq('BlockAktion',24)))]),
                        b.iff(eq('BlockAktion',24),[b.set('BlockFehler',1),b.set('BlockSchritt',1),b.set('BlockStatus','Test abgebrochen')],[b.call('Blockmagie: nächsten Block ausführen'),b.wait(.3)])
                    ]),b.iff(not_(both(eq('BlockFehler',0),goal())),[b.set('BlockErfolg',0)]),
                    b.iff(either(eq('BlockLektion',4),eq('BlockLektion',6)),[b.wait(.6)])
                ]),b.change('BlockTest',1)
            ]),b.iff(eq('BlockErfolg',1),[b.set('BlockStatus','Programm funktioniert!'),b.play('Fanfare')],[b.iff(eq('BlockFehler',0),[b.set('BlockStatus','Ziel noch nicht erreicht. Prüfe dein Programm.')]),b.play('Versuch')]),
            b.iff(eq('BlockSchritt',0),[b.set('BlockAktion',0),b.set('Phase','BlockErgebnis'),b.waituntil(either(eq('BlockAktion',22),eq('BlockAktion',24))),b.iff(eq('BlockAktion',24),[b.set('BlockErfolg',0),b.set('BlockSchritt',1)])]),
            *hide()]
    def edit():
        # The list remains visible; select a line, then a small bounded edit.
        return [b.set('Phase','BlockBearbeiten'),b.set('MenüErlaubt','|0|'),b.set('BlockIndex',1),
            b.repeat(b.llen(P),[b.set('MenüErlaubt',join(v('MenüErlaubt'),v('BlockIndex'),'|')),b.change('BlockIndex',1)]),
            *menu('BlockZeile',allowed=False),b.set('BlockIndex',v('MenüWahl')),
            b.iff(both(gt('BlockIndex',0),b.lt(v('BlockIndex'),b.plus(b.llen(P),1)),b.eq(v('BlockIndex'),b.round(v('BlockIndex')))),[
                b.set('MenüErlaubt','|0|1|'),b.iff(gt('BlockIndex',1),[b.set('MenüErlaubt',join(v('MenüErlaubt'),'2|'))]),b.iff(b.lt(v('BlockIndex'),b.llen(P)),[b.set('MenüErlaubt',join(v('MenüErlaubt'),'3|'))]),
                *menu('BlockEdit',join('Zeile ',v('BlockIndex')),allowed=False),b.set('BlockCode',v('MenüWahl')),
                b.iff(eq('BlockCode',1),[b.delete(P,v('BlockIndex'))]),
                b.iff(both(eq('BlockCode',2),gt('BlockIndex',1)),[
                    b.set('BlockKommando',cmd(v('BlockIndex'))),b.replace(P,v('BlockIndex'),cmd(b.minus(v('BlockIndex'),1))),b.replace(P,b.minus(v('BlockIndex'),1),v('BlockKommando'))]),
                b.iff(both(eq('BlockCode',3),b.lt(v('BlockIndex'),b.llen(P))),[
                    b.set('BlockKommando',cmd(v('BlockIndex'))),b.replace(P,v('BlockIndex'),cmd(b.plus(v('BlockIndex'),1))),b.replace(P,b.plus(v('BlockIndex'),1),v('BlockKommando'))])
            ])]
    def probe():
        return [b.clear(P),b.set('BlockErfolg',0),b.set('BlockSchritt',0),b.set('BlockStatus','Baue dein Programm.'),
            *[b.iff(eq('BlockLektion',n),[b.iff(eq('BlockProbe',p),[b.set('BlockZielX',x),b.set('BlockZielY',y),b.set('BlockZielZahl',z)]) for p,(x,y,z) in enumerate(goals,1)]) for n,goals in GOALS.items()],
            b.until(either(eq('BlockErfolg',1),eq('BlockSchritt',1)),[
                b.dynback(join('Block ',v('BlockLektion'),'-',v('BlockProbe'))),b.showlist(P),b.showvar('BlockStatus'),b.showvar('BlockStufe',False),b.set('BlockAktion',0),b.set('Phase','Blockwerkbank'),b.waituntil(gt('BlockAktion',0)),
                b.iff(lt('BlockAktion',20),[
                    *[b.iff(eq('BlockAktion',i),[b.set('BlockKommando',name)]) for i,name in COMMANDS.items()],
                    b.iff(both(allowed(),b.lt(b.llen(P),12)),[b.add(P,v('BlockKommando'))],[b.set('BlockStatus','Maximal 12 Blöcke; nicht alle sind schon gelernt.')])
                ],[
                    b.iff(eq('BlockAktion',20),[b.iff(b.gt(b.llen(P),0),[b.delete(P,'last')])]),
                    b.iff(eq('BlockAktion',21),[b.clear(P)]),b.iff(eq('BlockAktion',25),edit()),
                    b.iff(either(eq('BlockAktion',22),eq('BlockAktion',23)),[b.iff(both(b.gt(b.llen(P),0),b.lt(b.llen(P),13)),[b.set('BlockModus',1),b.iff(eq('BlockAktion',23),[b.set('BlockModus',2)]),b.call('Blockmagie: Programm testen')],[b.set('BlockStatus','Füge 1 bis 12 Blöcke ein.')])]),
                    b.iff(eq('BlockAktion',24),[b.set('BlockSchritt',1)])
                ])
            ]),*hide(),b.clear(P)]
    def academy():
        return [b.set('Phase','Blockbuch'),b.set('MenüErlaubt','|0|'),
            *[b.iff(b.gt(b.plus(v('BlockStufe'),2),n),[b.set('MenüErlaubt',join(v('MenüErlaubt'),str(n)+'|'))]) for n in range(1,7)],
            *menu('Zauberbuch',join('Gelernt: ',v('BlockStufe'),'/5'),allowed=False),b.set('BlockLektion',v('MenüWahl')),
            b.iff(gt('BlockLektion',0),[
                b.iff(b.gt(v('BlockLektion'),b.plus(v('BlockStufe'),1)),note('Lerne zuerst die vorherige Lektion.'),[
                    b.showvar('BlockStufe',False),b.dynback(join('Blockbeispiel ',v('BlockLektion'))),
                    *[b.iff(eq('BlockLektion',n),[*menu('Vorhersage '+str(n)),*note(explanation)]) for n,(_,question,answer,explanation) in enumerate(EXAMPLES,1)],
                    b.set('BlockProbe',1),b.call('Blockmagie: baue ein Programm'),
                    b.iff(eq('BlockErfolg',1),[b.iff(eq('BlockLektion',6),[b.set('BlockAbschluss',1),*note('Schutzgeistprüfung bestanden! Einmal pro Karte darfst du einen Schutzgeist gratis verstärken.')],[b.set('BlockProbe',2),b.call('Blockmagie: baue ein Programm'),
                        b.iff(both(eq('BlockErfolg',1),b.eq(v('BlockLektion'),b.plus(v('BlockStufe'),1))),[b.change('BlockStufe',1),*note('Neue Blockmagie gelernt!')])])])
                ])
            ]),*hide()]
    b.procedure('Blockmagie: Aktion ausführen',primitive(),1600,4400)
    b.procedure('Blockmagie: nächsten Block ausführen',execute(),1600,5100)
    b.procedure('Blockmagie: Programm testen',run(),2200,4400)
    b.procedure('Blockmagie: baue ein Programm',probe(),2200,5700)
    b.procedure('Blockmagie: Zauberbuch',academy(),2800,4400)
    return lambda:[b.call('Blockmagie: Zauberbuch')]

def sprites(g):
    B,sprite,asset,svg,rect,txt,hero_art=g['B'],g['sprite'],g['asset'],g['svg'],g['rect'],g['txt'],g['hero_art']
    result=[]
    # Transparent hit areas match the visible palette on each lesson's backdrop.
    for slot in range(6):
        q=B();conditions=[]
        for n,ops in PALETTES.items():
            if slot<len(ops):conditions.append((n,ops[slot]))
        def vis():
            checks=[q.eq(q.var('BlockLektion'),n) for n,_ in conditions]
            c=checks[0]
            for d in checks[1:]:c=q.either(c,d)
            return q.both(q.eq(q.var('Phase'),'Blockwerkbank'),c)
        q.hat('event_whenflagclicked',[q.go(117,180-(114.5+slot*26)),q.forever([q.iff(vis(),[q.visible(True)],[q.visible(False)]),q.wait(.025)])])
        q.hat('event_whenthisspriteclicked',[q.iff(q.both(vis(),q.eq(q.var('BlockAktion'),0)),[q.iff(q.eq(q.var('BlockLektion'),n),[q.set('BlockAktion',op)]) for n,op in conditions])],400,40)
        result.append(sprite('Blockpalette '+str(slot+1),q,asset('Klick',svg(216,23,'<rect x="1" y="1" width="214" height="21" rx="4" fill="#ffffff" fill-opacity="0.06" stroke="#e7d49e"/>'),108,11.5),layer=130+slot))
    for op,label,x in [(20,'Letzten weg',-198),(21,'Leeren',-119),(25,'Ändern',-40),(22,'Test / Weiter',39),(23,'Einzelschritt',118),(24,'Zurück',197)]:
        q=B()
        def vis():
            edit=q.eq(q.var('Phase'),'Blockwerkbank')
            if op==22:return q.either(edit,q.either(q.eq(q.var('Phase'),'BlockErgebnis'),q.both(q.eq(q.var('Phase'),'Blocklauf'),q.eq(q.var('BlockModus'),2))))
            if op==24:return q.either(edit,q.either(q.eq(q.var('Phase'),'BlockErgebnis'),q.both(q.eq(q.var('Phase'),'Blocklauf'),q.eq(q.var('BlockModus'),2))))
            return edit
        q.hat('event_whenflagclicked',[q.go(x,-145),q.forever([q.iff(vis(),[q.visible(True)],[q.visible(False)]),q.wait(.025)])])
        q.hat('event_whenthisspriteclicked',[q.iff(q.both(vis(),q.eq(q.var('BlockAktion'),0)),[q.set('BlockAktion',op)])],400,40)
        result.append(sprite('Block '+label,q,asset(label,svg(76,33,rect(1,1,74,31,'#587b78',6,'#dfc47f')+txt(38,20,label,9,'#fff4d8',700,'middle')),38,16.5),layer=140+op))
    q=B();active=lambda:q.either(q.eq(q.var('Phase'),'Blocklauf'),q.eq(q.var('Phase'),'BlockErgebnis'))
    q.hat('event_whenflagclicked',[q.forever([q.iff(q.both(active(),q.either(q.eq(q.var('BlockLektion'),1),q.eq(q.var('BlockLektion'),2))),[
        q.go(q.var('BlockX'),q.plus(-8,q.var('BlockY'))),q.iff(q.eq(q.var('BlockLektion'),1),[q.costume('Günther')],[q.costume('Postgans')]),q.new('looks_setsizeto',{'SIZE':65}),q.visible(True)],[q.visible(False)]),q.wait(.025)])])
    golem=asset('Günther',svg(58,58,'<rect x="11" y="7" width="36" height="30" rx="6" fill="#9ea99b" stroke="#60756b" stroke-width="2"/><rect x="15" y="37" width="28" height="16" rx="5" fill="#859489"/><rect x="18" y="15" width="8" height="8" fill="#e1edb9"/><rect x="33" y="15" width="8" height="8" fill="#e1edb9"/><path d="M20 30h18" stroke="#4f6158" stroke-width="3"/><path d="M16 7q5-7 12 0t13 0" fill="none" stroke="#7fab69" stroke-width="5"/>'),29,29)
    result.append(sprite('Blockfigur',q,[golem,hero_art('Postgans','#d0a252',3)],layer=160))
    q=B()
    lamp=[asset(str(i),svg(80,80,'<circle cx="40" cy="40" r="32" fill="'+('#f5d477' if i==1 else '#75868b')+'" stroke="#bca56f" stroke-width="3"/><path d="M25 25L55 55M55 25L25 55" stroke="#fff1cd" stroke-width="4"/>'),40,40) for i in (0,1)]
    q.hat('event_whenflagclicked',[q.go(0,0),q.forever([q.iff(q.both(q.either(q.eq(q.var('Phase'),'Blocklauf'),q.eq(q.var('Phase'),'BlockErgebnis')),q.either(q.eq(q.var('BlockLektion'),4),q.eq(q.var('BlockLektion'),6))),[
        q.iff(q.eq(q.var('BlockLampe'),1),[q.costume('1')],[q.costume('0')]),q.visible(True)],[q.visible(False)]),q.wait(.025)])])
    result.append(sprite('Blocklampe',q,lamp,layer=161))
    return result

def workshop_project(g):
    """Native Scratch examples, independent from the game's teaching interpreter."""
    import json,zipfile,hashlib
    B,sprite,asset,svg,rect,txt,hero_art=[g[k] for k in ('B','sprite','asset','svg','rect','txt','hero_art')]
    root=g['ROOT'];assets=g['assets'];global_vars=g['vars']
    local_vars={n:'w'+str(i) for i,n in enumerate(['Muffins','Schalter','Drachen','Geistpunkte','Regel','A klein','A groß','B klein','B groß','Zusatz','Geistcode','Geist A','Geist B','Geistlösung','Quizfach','Quiznummer']+[f'{typ} {i}' for i in range(1,5) for typ in ('Frage','Lösung')]+['Wegknoten','Wegindex','Wegvorher','Wegfehler','Wegschritte','Wegziel'])}
    global_vars.update(local_vars)
    local_lists={'Wegpunkte':'wroute','Geistbauplan':'wplan'}
    local_messages={'Rechengeist testen':'wrechnen','Quizgeist testen':'wquiz'}
    g['lists'].update(local_lists);g['messages'].update(local_messages)
    try:
        # Stage header and six clearly distinguished learning stations.
        body=rect(0,0,480,360,'#213847')+txt(240,27,'GEISTREICHE · GEISTSCHMIEDE',20,'#f1d08a',700,'middle')
        body+=txt(240,44,'Grüne Flagge · Figur anklicken · im Code verändern',12,'#fff2d6',600,'middle')
        rows=[('1 Günther','Ereignis + Reihenfolge'),('2 Paketgans','Bewegung'),('3 Muffins','Wiederholung'),('4 Lampe','Falls / sonst'),('5 Drachen','Variablen'),('6 Schutzgeist','B: Rechnen · Q: Quiz')]
        for i,(title,desc) in enumerate(rows):
            x=8+(i%3)*157;y=55+(i//3)*145
            body+=rect(x,y,150,137,'#304d58',8,'#b99e64')+txt(x+75,y+20,title,15,'#f1d08a',700,'middle')+txt(x+75,y+36,desc,11,'#fff2d6',500,'middle')
        body+=rect(0,337,480,23,'#213847')
        backdrop=asset('Werkstatt',svg(480,360,body))
        route_body=rect(0,0,480,360,'#213847')+txt(240,25,'WEGFINDER · ROUTENLABOR',20,'#f1d08a',700,'middle')
        route_body+=txt(240,43,'Klicke den Wegfinder. Verändere dann „Meine Route“ im Code.',12,'#fff2d6',500,'middle')
        for n in range(1,10):
            x=90+90*((n-1)%3);y=270-90*((n-1)//3)
            fill={1:'#457357',5:'#773c4c',9:'#8c702c'}.get(n,'#304d58')
            route_body+=rect(x-43,y-43,86,86,fill,8,'#b99e64')+txt(x-33,y-25,str(n),18,'#fff2d6',700)
            if n in (1,5,9):
                route_body+=txt(x,y+24,{1:'START',5:'GESPERRT',9:'ZIEL'}[n],12,'#fff2d6',700,'middle')
        route_body+=txt(390,72,'Deine Wegpunkte',13,'#f1d08a',700,'middle')
        route_body+=txt(390,242,'Nur benachbarte Felder.',12,'#fff2d6',500,'middle')
        route_body+=txt(390,259,'Keine Diagonalen.',12,'#fff2d6',500,'middle')
        route_body+=txt(390,276,'Feld 5 ist gesperrt.',12,'#fff2d6',500,'middle')
        route_body+=txt(390,293,'Finde zwei Lösungen!',12,'#fff2d6',500,'middle')
        route_back=asset('Routenlabor',svg(480,360,route_body))
        stage=dict(isStage=True,name='Stage',variables={i:[n,0] for n,i in local_vars.items()},lists={i:[n,[]] for n,i in local_lists.items()},broadcasts={i:n for n,i in local_messages.items()},blocks={},comments={},currentCostume=0,costumes=[backdrop,route_back],sounds=[],volume=80,layerOrder=0,tempo=60,videoTransparency=50,videoState='off',textToSpeechLanguage=None)
        ts=[stage]
        def tile(name,shape,col='#d8bd82'):
            return asset(name,svg(66,66,rect(1,1,64,64,'#294350',12,'#b9a16d')+shape),33,33)
        golem=tile('Günther','<rect x="14" y="12" width="38" height="31" rx="6" fill="#9ea99b" stroke="#60756b" stroke-width="2"/><rect x="18" y="43" width="30" height="15" rx="5" fill="#859489"/><rect x="20" y="19" width="8" height="8" fill="#e1edb9"/><rect x="38" y="19" width="8" height="8" fill="#e1edb9"/><path d="M22 35h22" stroke="#4f6158" stroke-width="3"/><path d="M19 11q5-7 12 0t13 0" fill="none" stroke="#7fab69" stroke-width="5"/>')
        muffin=tile('Muffin','<path d="M16 33H50L45 56H21Z" fill="#d9a763" stroke="#a57d4f" stroke-width="2"/><path d="M13 34Q8 25 20 21Q19 8 33 12Q46 8 48 21Q60 25 53 34Z" fill="#d88e82" stroke="#a2695f" stroke-width="2"/><circle cx="33" cy="12" r="4" fill="#b85e69"/>')
        lamps=[tile(n,'<circle cx="33" cy="28" r="19" fill="'+col+'" stroke="#bca56f" stroke-width="2"/><path d="M26 46h14v10H26Z" fill="#9d9c8b"/><path d="M25 25l16 16m0-16L25 41" stroke="#fff1cd" stroke-width="2"/>') for n,col in [('aus','#778a8c'),('an','#f7d775')]]
        dragon=tile('Drache','<path d="M13 46Q13 17 36 14L47 4L48 23L58 29L48 34Q48 52 28 54L9 60L17 48Z" fill="#9bb97e" stroke="#668b63" stroke-width="2"/><path d="M24 33L8 16L13 43Z" fill="#c6a378" stroke="#977956"/><circle cx="40" cy="25" r="4" fill="#f3e5b7"/><circle cx="41" cy="25" r="1.5" fill="#425345"/>')
        guardian=tile('Schutzgeist','<path d="M12 35L33 8L54 35V55H12Z" fill="#b29aca" stroke="#8874a0" stroke-width="2"/><circle cx="24" cy="34" r="5" fill="#f2e7ca"/><circle cx="42" cy="34" r="5" fill="#f2e7ca"/><path d="M24 47q9 7 18 0" fill="none" stroke="#5b506b" stroke-width="3"/>')
        def on_back(q,name,items,y):
            return q.hat('event_whenbackdropswitchesto',items,40,y,{'BACKDROP':[name,None]})
        def current_back(q):
            return ('rep',q.new('looks_backdropnumbername',fields={'NUMBER_NAME':['name',None]}))
        def target(name,q,costumes,x,y,mode='Werkstatt',size=100):
            if mode:
                on_back(q,mode,[q.visible(True)],730)
                on_back(q,'Routenlabor' if mode=='Werkstatt' else 'Werkstatt',[q.visible(False)],830)
            t=sprite(name,q,costumes,layer=len(ts));t.update(x=x,y=y,visible=mode!='Routenlabor',size=size);ts.append(t)
        def pos(q,x,y):return q.go(x,y)
        q=B();h=q.hat('event_whenflagclicked',[pos(q,-164,48),q.new('motion_changexby',{'DX':30}),q.say('Hallo! Ich bin Günther.',2)])
        q.mark(h,'Lektion 1: Vorhersagen, Flagge drücken, beobachten. Vertausche Gehe/Ändere x und Sage. Ändere 30 zu 60. Die Reihenfolge verändert das Ergebnis.')
        q.hat('event_whenthisspriteclicked',[q.say('Starte mein Programm mit der grünen Flagge!',2)],40,330)
        target('1 Günther',q,golem,-134,48)
        q=B();q.hat('event_whenflagclicked',[pos(q,-27,33)])
        h=q.hat('event_whenthisspriteclicked',[pos(q,-27,33),q.new('motion_changexby',{'DX':30}),q.wait(.3),q.new('motion_changeyby',{'DY':30}),q.wait(.3),q.say('Paket da!',1.5)],40,190)
        q.mark(h,'Lektion 2: Ändere x und y um 30. Füge eine Rückfahrt hinzu. Was passiert bei -30? Teste und erkläre die Koordinaten.')
        target('2 Paketgans',q,hero_art('Postgans','#d0a252',3),-27,33)
        q=B();q.hat('event_whenflagclicked',[q.set('Muffins',0),q.say('')])
        h=q.hat('event_whenthisspriteclicked',[q.set('Muffins',0),q.repeat(3,[q.change('Muffins',4),q.say(q.join('Muffins: ',q.var('Muffins')),.4)]),q.say('Alle Muffins fertig!',1.5)],40,180)
        q.mark(h,'Lektion 3: Sage vor dem Start, wie viele Muffins entstehen. Ändere Wiederhole 3 mal zu 6 mal. Finde zwei Programme für 24 Muffins. Die Variable ist vorgegeben.')
        target('3 Muffins',q,muffin,157,48)
        q=B();q.hat('event_whenflagclicked',[q.set('Schalter',0),q.costume('aus')])
        h=q.hat('event_whenthisspriteclicked',[q.iff(q.eq(q.var('Schalter'),0),[q.set('Schalter',1)],[q.set('Schalter',0)]),q.iff(q.eq(q.var('Schalter'),1),[q.costume('an'),q.say('An!',1)],[q.costume('aus'),q.say('Aus!',1)])],40,180)
        q.mark(h,'Lektion 4: Der erste Falls-Block kippt den Schalter. Der zweite entscheidet über das Kostüm. Teste beide Fälle, dann baue eine Warnlampe: bei 0 an, bei 1 aus.')
        target('4 Glühbirne',q,lamps,-157,-97)
        q=B();q.hat('event_whenflagclicked',[q.set('Drachen',0),q.say('')])
        h=q.hat('event_whenthisspriteclicked',[q.change('Drachen',1),q.say(q.join('Drache Nummer ',q.var('Drachen')),1)],40,180)
        q.mark(h,'Lektion 5: Klicke dreimal. Setze mit der Flagge zurück. Lege eine eigene Variable an (z. B. Dracheneier), ändere sie pro Klick um 2 und erkläre die Startwerte.')
        target('5 Drachen',q,dragon,0,-97)
        q=B();q.hat('event_whenflagclicked',[q.set('Geistpunkte',0),q.set('Geistcode',''),q.showvar('Geistcode',False),q.clear('Geistbauplan'),q.showlist('Geistbauplan',False),q.say('')])
        h=q.hat('event_whenthisspriteclicked',[q.say('Ich bewache die Marmeladenschlucht.',1),q.ask('Wie viel ist 6 mal 4?'),q.iff(q.eq(q.ans(),24),[q.change('Geistpunkte',1),q.say('Richtig! Passiere die Schlucht!',2)],[q.say('6 Gruppen mit je 4 ergeben 24. Versuch es erneut!',3)])],40,180)
        q.mark(h,'Abschluss: Gestalte mich selbst. Erfinde ein eigenes Schulrätsel, ändere Frage, Antwort und Erklärung zusammen. Prüfe richtige UND falsche Antwort. Ergänze eine Animation oder ein Kostüm. Dein eigenes Spiel!')
        # A compact native, editable program generates the code and a sample task.
        # Only the supported rule and ranges are transferred, never executable code.
        def cat(*parts):
            x=parts[0]
            for part in parts[1:]:x=q.join(x,part)
            return x
        h=q.procedure('Rechengeist testen',[
            q.set('Regel',3),q.set('A klein',3),q.set('A groß',7),q.set('B klein',2),q.set('B groß',9),q.set('Zusatz',2),
            q.set('Geistcode',cat('WG1',*[q.var(n) for n in ('Regel','A klein','A groß','B klein','B groß','Zusatz')])),q.clear('Geistbauplan'),q.add('Geistbauplan',q.var('Geistcode')),q.showlist('Geistbauplan',False),q.showvar('Geistcode'),
            q.set('Geist A',q.rand(q.var('A klein'),q.var('A groß'))),q.set('Geist B',q.rand(q.var('B klein'),q.var('B groß'))),
            q.iff(q.eq(q.var('Regel'),1),[
                q.set('Geistlösung',q.plus(q.var('Geist A'),q.var('Geist B'))),q.ask(cat(q.var('Geist A'),' + ',q.var('Geist B'),' = ?'))],
                [q.iff(q.eq(q.var('Regel'),2),[
                    q.set('Geistlösung',q.times(q.var('Geist A'),q.var('Geist B'))),q.ask(cat(q.var('Geist A'),' × ',q.var('Geist B'),' = ?'))],
                    [q.set('Geistlösung',q.plus(q.times(q.var('Geist A'),q.var('Geist B')),q.var('Zusatz'))),q.ask(cat(q.var('Geist A'),' × ',q.var('Geist B'),' + ',q.var('Zusatz'),' = ?'))])]),
            q.iff(q.eq(q.ans(),q.var('Geistlösung')),[q.say('Richtig! Bauplan ins Hauptspiel übertragen.',2)],[q.say(cat('Lösung: ',q.var('Geistlösung'),'. Teste erneut.'),3)])
        ],450,40)
        q.hat('event_whenkeypressed',[q.iff(q.eq(current_back(q),'Werkstatt'),[q.call('Rechengeist testen')])],450,720,{'KEY_OPTION':['b',None]})
        q.hat('event_whenbroadcastreceived',[q.call('Rechengeist testen')],450,840,{'BROADCAST_OPTION':['Rechengeist testen',local_messages['Rechengeist testen']]})
        q.mark(h,'Schutzgeisttransfer: B drücken. Ändere die sechs Setze-Blöcke: Regel 1 plus, 2 mal (Zusatz 0), 3 mal und danach plus (Zusatz 1–9). Zahlenbereiche 1–9, klein < groß. Teste mehrfach richtig und falsch. Notiere WG1-Code und importiere ihn über GEIST im Hauptspiel. Das Hauptspiel prüft Regel und Zahlenbereiche selbst.')
        examples=[('Wie nennt man Tiere, die Pflanzen fressen? Gesucht: ein Wort mit -fresser.','Pflanzenfresser'),('Welches Nagetier ist für seine Dämme bekannt?','Biber'),('Welche Flüssigkeit nehmen Pflanzen mit den Wurzeln auf?','Wasser'),('Wie heißt ein junger Frosch vor der Umwandlung?','Kaulquappe')]
        # Native Scratch program: editing the Setze blocks changes actual exported questions.
        parts=['WQ1|',q.var('Quizfach')]
        for i in range(1,5):parts+=['|',q.var(f'Frage {i}'),'|',q.var(f'Lösung {i}')]
        h=q.procedure('Quizgeist testen',[
            q.set('Quizfach',9),*[block for i,(question,answer) in enumerate(examples,1) for block in (q.set(f'Frage {i}',question),q.set(f'Lösung {i}',answer))],
            q.set('Geistcode',cat(*parts)),q.clear('Geistbauplan'),q.add('Geistbauplan',q.var('Geistcode')),q.showvar('Geistcode',False),q.showlist('Geistbauplan'),q.set('Quiznummer',q.rand(1,4)),
            *[q.iff(q.eq(q.var('Quiznummer'),i),[q.ask(q.var(f'Frage {i}')),q.iff(q.eq(q.ans(),q.var(f'Lösung {i}')),[q.say('Richtig!',2)],[q.say(cat('Lösung: ',q.var(f'Lösung {i}')),3)])]) for i in range(1,5)]
        ],900,40)
        q.hat('event_whenkeypressed',[q.iff(q.eq(current_back(q),'Werkstatt'),[q.call('Quizgeist testen')])],900,720,{'KEY_OPTION':['q',None]})
        q.hat('event_whenbroadcastreceived',[q.call('Quizgeist testen')],900,840,{'BROADCAST_OPTION':['Quizgeist testen',local_messages['Quizgeist testen']]})
        q.mark(h,'Quizgeist: Q drücken oder Schaltfläche anklicken. Bauplan als Liste exportierbar. Ändere das Quizfach (6–15) und vier Frage-/Lösungs-Paare. Teste richtige und falsche Antworten. Keine | Zeichen. WQ1-Code über GEIST importieren. Eine Lehrkraft oder Mitspieler prüft die fachliche Richtigkeit. Nur Hotseat.')
        target('6 Dein Schutzgeist',q,guardian,157,-97)
        # Native Scratch scene switching and click controls: no parallel editor.
        def button(label):
            return asset(label,svg(146,21,rect(1,1,144,19,'#405f69',5,'#b99e64')+txt(73,15,label,12,'#fff2d6',700,'middle')),73,10)
        for label,msg,x in [('Rechengeist (B)','Rechengeist testen',-157),('Quizgeist (Q)','Quizgeist testen',0)]:
            q=B();q.hat('event_whenthisspriteclicked',[q.send(msg)])
            target(label,q,button(label),x,-168)
        q=B();q.hat('event_whenflagclicked',[q.costume('Wegfinder-Labor')])
        q.hat('event_whenthisspriteclicked',[q.iff(q.eq(current_back(q),'Werkstatt'),[q.back('Routenlabor')],[q.back('Werkstatt')])],40,180)
        on_back(q,'Routenlabor',[q.costume('Zurück')],330)
        on_back(q,'Werkstatt',[q.costume('Wegfinder-Labor')],430)
        target('Labor wechseln',q,[button('Wegfinder-Labor'),button('Zurück')],157,-168,mode=None)
        q=B()
        q.hat('event_whenflagclicked',[q.back('Werkstatt'),q.clear('Wegpunkte'),q.set('Wegziel',0),q.set('Wegschritte',0),q.set('Wegfehler',''),q.showlist('Wegpunkte',False)])
        on_back(q,'Routenlabor',[*[q.showvar(n,False) for n in ('Muffins','Schalter','Drachen','Geistpunkte','Geistcode')],q.showlist('Geistbauplan',False),q.showlist('Wegpunkte')],220)
        on_back(q,'Werkstatt',[*[q.showvar(n) for n in ('Muffins','Schalter','Drachen','Geistpunkte')],q.showlist('Wegpunkte',False)],400)
        stage.update(blocks=q.d,comments=q.comments)
        # The child generates a list of visited fields in a real Scratch custom block.
        # This is data, not a bytecode language. A separate native checker animates it.
        q=B()
        q.hat('event_whenflagclicked',[q.visible(False),q.go(-150,-90)])
        on_back(q,'Routenlabor',[q.go(-150,-90),q.say('Klicke mich!')],570)
        h=q.procedure('Meine Route',[
            q.set('Wegknoten',1),
            q.repeat(2,[q.change('Wegknoten',1),q.add('Wegpunkte',q.var('Wegknoten'))])
        ],450,40)
        q.mark(h,'Deine Erfindung: Diese Route bleibt bei 3 stehen. Erweitere sie mit nativen Blöcken. +1 geht nach rechts, +3 nach oben; Liste Wegpunkte enthält die besuchten Felder. Finde zwei Wege zum Ziel 9 ohne Feld 5. Verwende Schleifen oder eine andere eigene Lösung. Erkläre und teste einen absichtlichen Fehler.')
        def col(n):return q.mod(q.minus(n,1),3)
        def row(n):return q.floor(q.div(q.minus(n,1),3))
        def node():return q.var('Wegknoten')
        def prev():return q.var('Wegvorher')
        def distance():
            return q.plus(q.mathop('abs',q.minus(col(node()),col(prev()))),q.mathop('abs',q.minus(row(node()),row(prev()))))
        move=[q.go(q.plus(-150,q.times(90,col(node()))),q.plus(-90,q.times(90,row(node())))),q.set('Wegvorher',node()),q.change('Wegschritte',1),q.wait(.45)]
        invalid=q.either(q.either(q.lt(node(),1),q.gt(node(),9)),q.neg(q.eq(node(),q.round(node()))))
        step=q.iff(invalid,[q.set('Wegfehler','Ungültiges Feld')],[
            q.iff(q.eq(node(),5),[q.set('Wegfehler','Feld 5 gesperrt')],[
                q.iff(q.neg(q.eq(distance(),1)),[q.set('Wegfehler','Kein Nachbarfeld')],move)
            ])
        ])
        h=q.procedure('Route prüfen',[
            q.set('Wegvorher',1),q.set('Wegindex',1),q.set('Wegschritte',0),q.set('Wegfehler',''),q.set('Wegziel',0),q.go(-150,-90),
            q.iff(q.gt(q.llen('Wegpunkte'),12),[q.set('Wegfehler','Zu viele Schritte')],[
                q.repeat(q.llen('Wegpunkte'),[q.iff(q.eq(q.var('Wegfehler'),''),[
                    q.set('Wegknoten',q.item('Wegpunkte',q.var('Wegindex'))),step,q.change('Wegindex',1)
                ])])
            ]),
            q.iff(q.eq(q.var('Wegfehler'),''),[
                q.iff(q.eq(prev(),9),[q.set('Wegziel',1),q.say(q.join('Ziel erreicht! Schritte: ',q.var('Wegschritte')))],[
                    q.set('Wegfehler','Ziel fehlt'),q.say('Noch nicht am Ziel. Verbessere Meine Route.')
                ])
            ],[q.say(q.join('Stopp: ',q.var('Wegfehler')))])
        ],900,40)
        q.mark(h,'Prüfprogramm: kontrolliert jedes Feld, Nachbarschaft und Sperre. Nur eine vollständige gültige Route erreicht das Ziel. Vergleiche die Schrittzahl deiner Lösungen. Verändere zuerst Meine Route, nicht den Prüfer.')
        q.hat('event_whenthisspriteclicked',[q.say(''),q.clear('Wegpunkte'),q.call('Meine Route'),q.call('Route prüfen')],40,190)
        target('7 Wegfinder',q,hero_art('Postgans','#d0a252',3),-150,-90,mode='Routenlabor',size=45)
        monitors=[]
        for n,x,y in [('Muffins',324,174),('Schalter',9,319),('Drachen',165,319),('Geistpunkte',323,319)]:
            monitors.append(dict(id=local_vars[n],mode='default',opcode='data_variable',params={'VARIABLE':n},spriteName=None,value=0,width=0,height=0,x=x,y=y,visible=True,sliderMin=0,sliderMax=100,isDiscrete=True))
        monitors.append(dict(id=local_vars['Geistcode'],mode='default',opcode='data_variable',params={'VARIABLE':'Geistcode'},spriteName=None,value='',width=0,height=0,x=15,y=48,visible=False,sliderMin=0,sliderMax=100,isDiscrete=True))
        monitors.append(dict(id=local_lists['Wegpunkte'],mode='list',opcode='data_listcontents',params={'LIST':'Wegpunkte'},spriteName=None,value=[],width=150,height=145,x=314,y=80,visible=False,sliderMin=0,sliderMax=100,isDiscrete=True))
        monitors.append(dict(id=local_lists['Geistbauplan'],mode='list',opcode='data_listcontents',params={'LIST':'Geistbauplan'},spriteName=None,value=[],width=452,height=110,x=14,y=52,visible=False,sliderMin=0,sliderMax=100,isDiscrete=True))
        project=dict(targets=ts,monitors=monitors,extensions=[],meta=dict(semver='3.0.0',vm='0.2.0',agent='Geistreiche native Scratch workshop'))
        names={a['md5ext'] for t in ts for a in t['costumes']+t['sounds']}
        out=root/'Geistreiche_Geistschmiede.sb3'
        with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED) as z:
            def put(name,data):
                info=zipfile.ZipInfo(name,date_time=(2026,1,1,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED
                z.writestr(info,data)
            put('project.json',json.dumps(project,ensure_ascii=False,separators=(',',':')))
            for name in sorted(names):put(name,assets[name])
        print('Native Geistschmiede',out.stat().st_size,'bytes',sum(len(t['blocks']) for t in ts),'blocks',hashlib.sha256(out.read_bytes()).hexdigest())
    finally:
        for n in local_vars:del global_vars[n]
        for n in local_lists:del g['lists'][n]
        for n in local_messages:del g['messages'][n]
