"""A small vertical slice of the existing native Scratch game; no secondary runtime."""
VARS = """PaketAktiv PaketAktion PaketFertig PaketWahl PaketGeliefert PaketNebenort PaketStatus
PaketVorrat PaketDorf PaketWeiler PaketWegknoten PaketWegindex PaketWegvorher PaketWegschritte PaketWegfehler PaketRouteStatus
BlumenIndex BlumenPunkt BlumenFehler BlumenPuffer BlumenMeldung BlumenZeile1 BlumenZeile2""".split()
LISTS=['PaketWegpunkte']
MONITORS=[('BlumenZeile1',158,115),('BlumenZeile2',158,132),('BlumenMeldung',158,115),
          ('PaketStatus',14,42),('PaketWegfehler',327,153),('PaketWegschritte',414,179),('PaketVorrat',100,65),('PaketDorf',414,65),('PaketWeiler',414,202)]
FLOWER_PHASES=('Paketkarte','Muffinbank','Paketroute','Paketmeldung')

def art(g):
    asset,svg,rect,txt,circle=[g[k] for k in ('asset','svg','rect','txt','circle')]
    for state in range(5):
        body=rect(0,0,480,360,'#213847')+txt(14,26,'DIE VERLORENE PAKETGANS',18,'#f1d08a',700)
        body+=txt(14,79,'Boxen:',13,'#fff2d6',600)+txt(334,79,'Dorf:',13,'#fff2d6',600)
        body+=rect(8,81,138,238,'#3b5f59',12,'#b99e64')+rect(334,81,138,238,'#455b58',12,'#b99e64')
        # Paths remain visible and separate from the flower's touch area.
        for x in (77,403):
            body+=f'<path d="M{x} 119 V280" stroke="#dac49b" stroke-width="8" stroke-linecap="round"/>'
        for x,y,title,restored in [(77,119,'Muffinbank',state>=1),(77,260,'Professorin',True),
                                  (403,119,'',state in (2,4)),(403,260,'',state in (3,4))]:
            col='#83ac70' if restored else '#887e82'
            body+=circle(x,y,28,col,'#d7c58b')+txt(x,y+5,'★' if restored else '·',23,'#fff2d6',700,'middle')
            body+=txt(x,y+45,title,13,'#fff2d6',700,'middle')
        body+=txt(340,219,'Weiler:',13,'#fff2d6',600)
        if state>=2:
            body+=txt(466,346,{2:'Dorf versorgt · Weiler wartet',3:'Weiler versorgt · Dorf braucht Nachschub',4:'Dorf und Weiler versorgt!'}[state],12,'#f1d08a',700,'end')
        else:
            body+=txt(240,346,'Muffins vorbereiten · Weg wählen · Paketgans schicken',12,'#fff2d6',600,'middle')
        g['backs'].append(asset('Paketkarte '+str(state),svg(480,360,body)))
    body=rect(0,0,480,360,'#213847')+txt(14,26,'PAKETGANS · DEIN PROGRAMM',18,'#f1d08a',700)
    body+=txt(15,77,'Start 1 → Ziel 9',13,'#fff2d6',700)
    for n in range(1,10):
        x=10+45*((n-1)%3);y=210-45*((n-1)//3)
        body+=rect(x,y,43,43,'#76545c' if n==5 else '#597b64' if n in (1,9) else '#456572',6,'#d7c58b')
        body+=txt(x+21,y+26,'✕' if n==5 else str(n),17,'#fff2d6',700,'middle')
    body+=txt(11,279,'Klicke die Gans.',13,'#f1d08a',700)
    body+=txt(11,298,'Feld 5 ist gesperrt.',12,'#fff2d6',600)
    body+=txt(327,91,'Im echten Editor:',13,'#f1d08a',700)
    body+=txt(327,110,'Meine Route ändern',12,'#fff2d6',600)
    body+=txt(327,129,'und erneut testen.',12,'#fff2d6',600)
    body+=txt(327,196,'Schritte:',12,'#fff2d6',600)
    g['backs'].append(asset('Paketroute',svg(480,360,body)))

def practice(g):
    b,v,eq,gt,item,join,both,either,not_,hud,hide_dialog,note=[g[k] for k in (
        'b','v','eq','gt','item','join','both','either','not_','hud','hide_dialog','note')]
    def map_scene():
        return [b.set('Phase','Paketkarte'),b.set('PaketAktion',0),b.showvar('PaketWegfehler',False),b.showvar('PaketWegschritte',False),
                b.iff(gt('PaketDorf',2),[b.iff(gt('PaketWeiler',0),[b.back('Paketkarte 4')],[b.back('Paketkarte 2')])],
                    [b.iff(gt('PaketWeiler',0),[b.back('Paketkarte 3')],[b.dynback(join('Paketkarte ',v('PaketFertig')))])]),
                b.iff(eq('PaketFertig',0),[b.set('PaketStatus','Hilf Summse: Fülle die Muffinkörbe.')],
                    [b.iff(eq('PaketGeliefert',1),[b.set('PaketStatus','Lieferung beendet. Neue Muffins oder Ende.')],
                        [b.set('PaketStatus','Dorf: 3 Boxen · Weiler: 1 Box. Wähle einen Weg.')])]),
                b.showvar('PaketStatus'),b.showvar('PaketVorrat'),b.showvar('PaketDorf'),b.showvar('PaketWeiler')]
    return [*hud('start'),*hide_dialog(),b.set('PaketAktiv',1),b.set('PaketFertig',0),b.set('PaketGeliefert',0),
        b.set('PaketNebenort',0),b.set('PaketVorrat',0),b.set('PaketDorf',0),b.set('PaketWeiler',0),b.set('Blüte',1),b.set('Blütenlimit',len(g['FLOWERS'])),b.set('Blütenzeichen',item('Blüten',1)),
        b.set('Eingabe',''),b.set('BlumenZeile1',''),b.set('BlumenZeile2',''),b.set('BlumenMeldung',''),b.set('HainAktion',0),
        *map_scene(),b.until(eq('PaketAktion',9),[
            b.waituntil(gt('PaketAktion',0)),
            b.iff(eq('PaketAktion',1),[
                b.showvar('PaketStatus',False),b.showvar('PaketVorrat',False),b.showvar('PaketDorf',False),b.showvar('PaketWeiler',False),*g['le'].practice(g,return_to_bag=False),
                b.iff(eq('MuffinAbbruch',0),[b.set('PaketFertig',1),b.set('PaketVorrat',v('MuffinVoll')),b.set('PaketGeliefert',0)]),*map_scene()
            ]),
            b.iff(both(either(eq('PaketAktion',2),eq('PaketAktion',3)),gt('PaketVorrat',0)),[
                b.set('PaketWahl',b.minus(v('PaketAktion'),1)),b.set('PaketAktion',0),b.set('PaketRouteStatus',0),
                b.set('PaketWegfehler',''),b.set('PaketWegschritte',0),b.clear('PaketWegpunkte'),b.back('Paketroute'),
                b.iff(eq('PaketWahl',1),[b.set('PaketStatus','Brücke: Feld 3. Drei Boxen ins Dorf.')],
                    [b.set('PaketStatus','Weiler: Feld 7. Eine Box für den Weiler.')]),
                b.showvar('PaketVorrat',False),b.showvar('PaketDorf',False),b.showvar('PaketWeiler',False),b.showvar('PaketWegfehler',False),b.showvar('PaketWegschritte'),b.set('Phase','Paketroute'),
                b.waituntil(either(eq('PaketRouteStatus',2),eq('PaketAktion',4))),
                b.iff(eq('PaketRouteStatus',2),[
                    b.set('PaketGeliefert',1),b.iff(eq('PaketWahl',2),[b.set('PaketNebenort',1),b.change('PaketWeiler',1),b.change('PaketVorrat',-1)],[b.set('PaketNebenort',0)]),b.change('PaketDorf',v('PaketVorrat')),b.set('PaketVorrat',0),
                    b.set('PaketStatus','Die Paketgans ist zurück!'),b.set('Phase','Paketmeldung'),
                    b.play('Fanfare'),*g['advance']()
                ]),*map_scene()
            ])
        ]),b.set('Phase','Paketende'),b.set('PaketAktiv',0),b.showvar('Honig',False),b.set('PaketStatus',join('Gerettet! ',v('LernRichtig'),' Lernaufgaben geschafft.')),b.showvar('PaketStatus')]

def sprites(g):
    B,asset,svg,rect,txt,circle,sprite=[g[k] for k in ('B','asset','svg','rect','txt','circle','sprite')]
    FLOWERS=g['FLOWERS']
    result=[]
    def active(q):
        a=q.eq(q.var('Phase'),FLOWER_PHASES[0])
        for p in FLOWER_PHASES[1:]:a=q.either(a,q.eq(q.var('Phase'),p))
        return q.both(q.eq(q.var('PaketAktiv'),1),a)
    def allowed(q):
        return q.both(active(q),q.eq(q.var('HainAktion'),0))
    def label(name,text,w,h,col='#456572'):
        return asset(name,svg(w,h,rect(1,1,w-2,h-2,col,7,'#d7c58b')+txt(w/2,h/2+5,text,13,'#fff2d6',700,'middle')),w/2,h/2)
    q=B();panel=asset('Blume',svg(174,226,rect(1,1,172,224,'#304d40',15,'#d7c58b')+
        txt(87,16,'BUCHSTABIENE',14,'#f1d08a',700,'middle')),87,113)
    q.hat('event_whenflagclicked',[q.go(0,-27),q.visible(False),q.forever([
        q.iff(active(q),[q.visible(True),q.showvar('Honig'),
            q.iff(q.eq(q.var('BlumenMeldung'),''),[
                q.showvar('BlumenMeldung',False),*[q.iff(q.eq(q.var(n),''),[q.showvar(n,False)],[q.showvar(n)]) for n in ('BlumenZeile1','BlumenZeile2')]
            ],[q.showvar('BlumenZeile1',False),q.showvar('BlumenZeile2',False),q.showvar('BlumenMeldung')])],
            [q.visible(False),*[q.showvar(n,False) for n in ('BlumenZeile1','BlumenZeile2','BlumenMeldung')]]),
        q.wait(.05)
    ])])
    result.append(sprite('Zentrale Buchstabenblume',q,panel,layer=260))
    q=B();endcard=asset('Ankunft',svg(174,226,rect(1,1,172,224,'#304d40',15,'#d7c58b')+
        txt(87,39,'PAKETGANS',17,'#f1d08a',700,'middle')+txt(87,61,'GERETTET!',17,'#f1d08a',700,'middle')+
        circle(87,109,33,'#83ac70','#d7c58b')+txt(87,120,'★',28,'#fff2d6',700,'middle')+
        txt(87,168,'Grüne Flagge:',13,'#fff2d6',600,'middle')+txt(87,188,'neue Partie',13,'#fff2d6',600,'middle')),87,113)
    q.hat('event_whenflagclicked',[q.go(0,-27),q.forever([
        q.iff(q.eq(q.var('Phase'),'Paketende'),[q.visible(True)],[q.visible(False)]),q.wait(.05)
    ])])
    result.append(sprite('Paketgans Abschluss',q,endcard,layer=260))
    # Word validation in one native, non-waiting script. Never reads or changes task state.
    q=B();v=q.var;eq=lambda n,x:q.eq(v(n),x);gt=lambda n,x:q.gt(v(n),x)
    def verify():
        return [q.set('BlumenFehler',0),q.set('BlumenIndex',1),
            q.repeat(q.length(v('Eingabe')),[q.iff(q.neg(q.has(v('Blütenzeichen'),q.letter(v('BlumenIndex'),v('Eingabe')))),[q.set('BlumenFehler',1)]),q.change('BlumenIndex',1)]),
            q.iff(eq('BlumenFehler',1),[q.set('BlumenMeldung','Nur Blütenbuchst.')],[
                q.iff(q.lt(q.length(v('Eingabe')),3),[q.set('BlumenMeldung','Mindestens 3.')],[
                    q.iff(q.neg(q.has(v('Eingabe'),q.letter(1,v('Blütenzeichen')))),[q.set('BlumenMeldung','Mitte fehlt.')],[
                        q.iff(q.contains('Gefunden',v('Eingabe')),[q.set('BlumenMeldung','Schon gefunden.'),q.set('Eingabe','')],[
                            q.iff(q.contains('Wortliste',v('Eingabe')),[
                                q.set('BlumenPunkt',('rep',q.new('data_itemnumoflist',{'ITEM':v('Eingabe')},{'LIST':['Wortliste',g['lists']['Wortliste']]}))),
                                q.add('Gefunden',q.item('WortAnzeige',v('BlumenPunkt'))),q.change('AnzahlWörter',1),
                                q.iff(q.lt(v('Honig'),3),[q.change('Honig',1),q.set('BlumenMeldung','Neu! +1 Honig')],[q.set('BlumenMeldung','Neu! Vorrat voll.')]),
                                q.set('Eingabe','')
                            ],[q.set('BlumenMeldung','Nicht in Spielwortliste.')])
                        ])
                    ])
                ])
            ])]
    q.procedure('Prüfe ein Blütenwort',verify(),400,40,warp=True)
    # Dedicated loop runs independently from the existing game controller's current challenge.
    q.procedure('Verarbeite einen Buchstabenklick',[
        q.iff(q.neg(eq('HainAktion',10)),[q.set('BlumenMeldung','')]),
        q.iff(q.both(q.lt(v('HainAktion'),8),q.lt(q.length(v('Eingabe')),32)),[
            q.set('Eingabe',q.join(v('Eingabe'),q.letter(v('HainAktion'),v('Blütenzeichen'))))
        ]),
        q.iff(eq('HainAktion',8),[
            q.set('BlumenPuffer',''),q.set('BlumenIndex',1),
            q.repeat(q.minus(q.length(v('Eingabe')),1),[q.set('BlumenPuffer',q.join(v('BlumenPuffer'),q.letter(v('BlumenIndex'),v('Eingabe')))),q.change('BlumenIndex',1)]),
            q.set('Eingabe',v('BlumenPuffer'))
        ]),
        q.iff(eq('HainAktion',9),[q.set('Eingabe','')]),
        q.iff(eq('HainAktion',10),[q.call('Prüfe ein Blütenwort',warp=True)]),
        q.iff(eq('HainAktion',12),[q.set('Blüte',q.plus(1,q.mod(v('Blüte'),len(FLOWERS)))),q.set('Blütenzeichen',q.item('Blüten',v('Blüte'))),q.set('Eingabe','')]),
        q.set('BlumenZeile1',''),q.set('BlumenZeile2',''),q.set('BlumenIndex',1),
        q.repeat(q.length(v('Eingabe')),[
            q.iff(q.lt(v('BlumenIndex'),13),[q.set('BlumenZeile1',q.join(v('BlumenZeile1'),q.letter(v('BlumenIndex'),v('Eingabe'))))],
                [q.set('BlumenZeile2',q.join(v('BlumenZeile2'),q.letter(v('BlumenIndex'),v('Eingabe'))))]),q.change('BlumenIndex',1)
        ]),q.set('HainAktion',0)
    ],400,1000,warp=True)
    q.hat('event_whenflagclicked',[q.visible(False),q.forever([
        q.iff(q.both(active(q),gt('HainAktion',0)),[q.call('Verarbeite einen Buchstabenklick',warp=True)]),q.wait(.025)
    ])])
    result.append(sprite('Summse Wortprüfung',q,asset('Summse Regie',svg(1,1,''),0,0),layer=259))
    import math
    pos=[(0,0)]+[(round(43*math.cos(math.radians(60*i))),round(43*math.sin(math.radians(60*i)))) for i in range(6)]
    for letter in sorted(set(''.join(f[0] for f in FLOWERS))):
        q=B();positions=[(i,f[0].index(letter)+1) for i,f in enumerate(FLOWERS,1) if letter in f[0]]
        def shown():return q.both(active(q),q.has(q.var('Blütenzeichen'),letter))
        costumes=[asset(n,svg(44,44,circle(22,22,21,col,'#ac9453')+txt(22,29,letter,22,'#4d4934',700,'middle')),22,22) for n,col in [('Pflicht','#f0be4d'),('Blatt','#f3e7b6')]]
        q.hat('event_whenflagclicked',[q.visible(False),q.forever([
            q.iff(shown(),[
                *[q.iff(q.eq(q.var('Blüte'),i),[q.go(pos[n-1][0],pos[n-1][1]-22),q.costume('Pflicht' if n==1 else 'Blatt')]) for i,n in positions],q.visible(True)
            ],[q.visible(False)]),q.wait(.025)
        ])])
        q.hat('event_whenthisspriteclicked',[q.iff(q.both(shown(),allowed(q)),[
            *[q.iff(q.eq(q.var('Blüte'),i),[q.set('HainAktion',n)]) for i,n in positions]
        ])],400,40)
        result.append(sprite('Blütenblatt '+letter,q,costumes,layer=270))
    for action,name,text,x in [(8,'Letzter weg','←',-63),(9,'Leeren','×',-21),(10,'Prüfen','OK',21),(12,'Nächste Blüte','↻',63)]:
        q=B();q.hat('event_whenflagclicked',[q.go(x,-107),q.forever([q.iff(active(q),[q.visible(True)],[q.visible(False)]),q.wait(.025)])])
        q.hat('event_whenthisspriteclicked',[q.iff(allowed(q),[q.set('HainAktion',action)])],400,40)
        result.append(sprite('Blume '+name,q,label(name,text,40,38),layer=271))
    def map_active(q):return q.both(q.eq(q.var('PaketAktiv'),1),q.eq(q.var('Phase'),'Paketkarte'))
    for action,name,caption,x,y,req in [(1,'Muffinbank','Muffinbank',-163,17,False),(2,'Brücke','3 ins Dorf',163,17,True),(3,'Weiler','2 + 1 Box',163,-113,True),(9,'Ende','Ende',-163,-150,True)]:
        q=B()
        def show():return q.both(map_active(q),q.gt(q.var('PaketDorf'),0)) if action==9 else q.both(map_active(q),q.gt(q.var('PaketVorrat'),0)) if req else q.both(map_active(q),q.eq(q.var('PaketVorrat'),0))
        q.hat('event_whenflagclicked',[q.go(x,y),q.forever([q.iff(show(),[q.visible(True)],[q.visible(False)]),q.wait(.025)])])
        q.hat('event_whenthisspriteclicked',[q.iff(q.both(show(),q.eq(q.var('PaketAktion'),0)),[q.set('PaketAktion',action)])],400,40)
        result.append(sprite('Paket '+name,q,label(name,caption,126,40),layer=280))
    q=B();route=lambda:q.both(q.eq(q.var('PaketAktiv'),1),q.eq(q.var('Phase'),'Paketroute'))
    q.hat('event_whenflagclicked',[q.go(163,-115),q.forever([q.iff(q.both(route(),q.neg(q.eq(q.var('PaketRouteStatus'),1))),[q.visible(True)],[q.visible(False)]),q.wait(.025)])])
    q.hat('event_whenthisspriteclicked',[q.iff(q.both(route(),q.neg(q.eq(q.var('PaketRouteStatus'),1))),[q.set('PaketAktion',4)])],400,40)
    result.append(sprite('Paket Zurück',q,label('Zurück','Zur Karte',126,40),layer=280))
    # The route is a native Scratch custom block, editable in the real editor.
    # Wegpunkte are data, not an instruction language; validation never consumes answers.
    q=B();v=q.var
    def move(n):return [q.set('PaketWegknoten',n),q.add('PaketWegpunkte',v('PaketWegknoten'))]
    h=q.procedure('Meine Paketgansroute',[
        q.set('PaketWegknoten',1),
        q.iff(q.eq(v('PaketWahl'),1),[
            q.repeat(2,[q.change('PaketWegknoten',1),q.add('PaketWegpunkte',v('PaketWegknoten'))]),
            q.repeat(2,[q.change('PaketWegknoten',3),q.add('PaketWegpunkte',v('PaketWegknoten'))])
        ],[
            q.repeat(2,[q.change('PaketWegknoten',3),q.add('PaketWegpunkte',v('PaketWegknoten'))]),
            q.repeat(2,[q.change('PaketWegknoten',1),q.add('PaketWegpunkte',v('PaketWegknoten'))])
        ])
    ],450,40)
    q.mark(h,'Ändere echte Scratch-Blöcke: +1 nach rechts, +3 nach oben. Finde einen Weg von 1 zu 9, der über 3 (Brücke) oder 7 (Weiler) führt. Feld 5 ist gesperrt. Teste eine absichtlich falsche Route.')
    def col(n):return q.mod(q.minus(n,1),3)
    def row(n):return q.floor(q.div(q.minus(n,1),3))
    def n():return v('PaketWegknoten')
    def prev():return v('PaketWegvorher')
    def distance():return q.plus(q.mathop('abs',q.minus(col(n()),col(prev()))),q.mathop('abs',q.minus(row(n()),row(prev()))))
    def go(n):return q.go(q.plus(-208,q.times(45,col(n()))),q.plus(-52,q.times(45,row(n()))))
    h=q.procedure('Prüfe Paketgansroute',[
        q.set('PaketWegvorher',1),q.set('PaketWegindex',1),q.set('PaketWegschritte',0),q.set('PaketWegfehler',''),go(lambda:1),
        q.iff(q.gt(q.llen('PaketWegpunkte'),12),[q.set('PaketWegfehler','Zu viele Schritte')],[
            q.repeat(q.llen('PaketWegpunkte'),[q.iff(q.eq(v('PaketWegfehler'),''),[
                q.set('PaketWegknoten',q.item('PaketWegpunkte',v('PaketWegindex'))),
                q.iff(q.either(q.either(q.lt(n(),1),q.gt(n(),9)),q.neg(q.eq(n(),q.round(n())))),[q.set('PaketWegfehler','Ungültiges Feld')],[
                    q.iff(q.eq(n(),5),[q.set('PaketWegfehler','Feld 5 gesperrt')],[
                        q.iff(q.neg(q.eq(distance(),1)),[q.set('PaketWegfehler','Kein Nachbar')],[go(n),q.set('PaketWegvorher',n()),q.change('PaketWegschritte',1),q.wait(.25)])
                    ])
                ]),q.change('PaketWegindex',1)
            ])])
        ]),
        q.iff(q.eq(v('PaketWegfehler'),''),[
            q.iff(q.neg(q.eq(prev(),9)),[q.set('PaketWegfehler','Ziel fehlt')],[
                q.iff(q.neg(q.contains('PaketWegpunkte',3)),[
                    q.iff(q.eq(v('PaketWahl'),1),[q.set('PaketWegfehler','Brücke fehlt')])
                ]),
                q.iff(q.both(q.eq(v('PaketWahl'),2),q.neg(q.contains('PaketWegpunkte',7))),[q.set('PaketWegfehler','Weiler fehlt')])
            ])
        ]),
        q.iff(q.eq(v('PaketWegfehler'),''),[q.set('PaketRouteStatus',2)],[q.showvar('PaketWegfehler'),q.set('PaketRouteStatus',-1)])
    ],900,40)
    q.mark(h,'Prüft Nachbarfelder, Sperre und Ziel. Verändere zuerst Meine Paketgansroute, nicht diese Prüfung.')
    def route():return q.both(q.eq(q.var('PaketAktiv'),1),q.eq(q.var('Phase'),'Paketroute'))
    q.hat('event_whenflagclicked',[q.visible(False),q.forever([
        q.iff(route(),[q.iff(q.eq(v('PaketRouteStatus'),0),[go(lambda:1)]),q.visible(True)],[q.visible(False)]),q.wait(.025)
    ])])
    q.hat('event_whenthisspriteclicked',[q.iff(q.both(route(),q.neg(q.eq(v('PaketRouteStatus'),1))),[
        q.showvar('PaketWegfehler',False),q.set('PaketRouteStatus',1),q.clear('PaketWegpunkte'),q.call('Meine Paketgansroute'),q.call('Prüfe Paketgansroute')
    ])],40,180)
    t=sprite('Paketgansprogramm',q,g['hero_art']('Paketgans','#d0a252',3),layer=281);t['size']=90;result.append(t)
    return result

def monitors(g):
    return [dict(id=g['vars'][n],mode='large',opcode='data_variable',params={'VARIABLE':n},spriteName=None,value='',width=0,height=0,x=x,y=y,visible=False,sliderMin=0,sliderMax=100,isDiscrete=True) for n,x,y in MONITORS]
