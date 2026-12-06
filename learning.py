"""Native learning actions. The existing game controller owns every state mutation."""
VARS = """Lernprofil Aufgabenstufe MuffinRunde MuffinAktion MuffinAbbruch MuffinAuftrag MuffinInfo MuffinMeldung MuffinGruppen MuffinJe MuffinKorbzahl MuffinGesamt MuffinTeiler MuffinSoll MuffinRestSoll MuffinIndex MuffinSumme MuffinFehler MuffinPassform MuffinVoll""".split()
LISTS = ['MuffinKörbe', 'Lernprofilnamen']
MONITORS = [('MuffinAuftrag',12,34), ('MuffinInfo',12,53), ('MuffinMeldung',12,72)]
def initial_data():
    return {'MuffinKörbe':[], 'Lernprofilnamen':['Einsteiger','Klasse 4','Knobler']}

def tier(g):
    b,v,eq,gt = [g[k] for k in ('b','v','eq','gt')]
    # Opponent retains its existing strategy; player profile does not set combat strength.
    return [b.set('Aufgabenstufe',0), b.iff(eq('Phase','Gegnerprüfung'),[
        b.iff(gt('Schutzgeist',0),[b.set('Aufgabenstufe',1)])
    ],[b.iff(eq('Lernprofil',3),[b.set('Aufgabenstufe',1)],
        [b.iff(eq('Lernprofil',2),[b.set('Aufgabenstufe',b.mod(v('EndeIndex'),2))])])])]

def art(g):
    asset,svg,rect,txt=[g[k] for k in ('asset','svg','rect','txt')]
    body=rect(0,0,480,360,'#213847')+rect(12,9,456,342,'#304d58',13,'#b99e64')
    body+=txt(14,25,'MUFFINBANK',19,'#f1d08a',700)
    body+=txt(12,278,'Vorrat / Rest:',12,'#f1d08a',700)
    g['backs'].append(asset('Muffinbank',svg(480,360,body)))
    g['register_menu']('Lernprofil','Deine Lernaufgaben',g['menu_rows']([
        (1,'Einsteiger',False),(2,'Klasse 4',True),(3,'Knobler',False),(0,'Zurück',False)
    ],1,137,49,height=40))

def profile_menu(g):
    b,v,gt,item,join,menu=[g[k] for k in ('b','v','gt','item','join','menu')]
    return [*menu('Lernprofil',join('Aktuell: ',item('Lernprofilnamen',v('Lernprofil')))),
        b.iff(gt('MenüWahl',0),[b.set('Lernprofil',v('MenüWahl'))])]

def muffin_hint(g, level):
    """Render a controller-authorized hint for the current actual task.

    The caller owns honey, progression and whether a level is available.
    No extra hint state or charging here. Basic error feedback remains free.
    """
    if level not in (1, 2, 3):
        raise ValueError('hint level must be 1..3')
    b, v, eq, join = [g[k] for k in ('b', 'v', 'eq', 'join')]
    if level == 1:
        ordinary = join('Vergleiche ', v('MuffinKorbzahl'), ' Körbe. Was ist gleich?')
        packing = 'Wie viele Muffins passen in eine volle Box?'
    elif level == 2:
        ordinary = 'Gib jedem Korb einen Muffin. Wiederhole die Verteilrunde.'
        packing = join('Fülle jede Box mit genau ', v('MuffinTeiler'), ' Muffins.')
    else:
        ordinary = join('Eine Verteilrunde braucht ', v('MuffinKorbzahl'), ' Muffins. Lege eine Runde.')
        packing = join('Fülle eine Box mit ', v('MuffinTeiler'), '. Prüfe, ob genug für die nächste bleibt.')
    return [b.iff(eq('MuffinRunde', 4), [b.set('MuffinMeldung', packing)],
                  [b.set('MuffinMeldung', ordinary)])]

def practice(g, first_round=1, last_round=4, return_to_bag=True):
    """Run one or several native task families in the existing controller.

    The default is the independent four-round practice. For a school mission
    use first_round=last_round=1 (or another family) and return_to_bag=False.
    AntwortOK, MuffinSumme and the actual quantity variables are retained for
    the caller; no strategic award or extra turn is generated here.
    """
    if not 1 <= first_round <= last_round <= 4:
        raise ValueError('invalid Muffinbank round range')
    b,v,eq,gt,lt,item,join,both,either,not_,hud,advance,hide_dialog,note=[g[k] for k in (
        'b','v','eq','gt','lt','item','join','both','either','not_','hud','advance','hide_dialog','note')]
    def count(i): return item('MuffinKörbe',i)
    def remaining(): return count(5)
    def valid_count(index):
        return both(not_(b.lt(count(index()),0)),not_(b.gt(count(index()),24)),b.eq(count(index()),b.round(count(index()))))
    def transfer(i,delta):
        src,dst=(5,i) if delta==1 else (i,5)
        return b.iff(both(not_(lt('MuffinKorbzahl',i)),b.gt(count(src),0)),[
            b.replace('MuffinKörbe',src,b.minus(count(src),1)),
            b.replace('MuffinKörbe',dst,b.plus(count(dst),1)),
            b.set('MuffinMeldung','')
        ])
    # Check actual allocation from the single list, including inactive baskets and reserve.
    check=[b.set('AntwortOK',0),b.set('MuffinSumme',0),b.set('MuffinFehler',0),
        b.set('MuffinPassform',1),b.set('MuffinVoll',0),b.set('MuffinIndex',1),
        b.iff(not_(b.eq(b.llen('MuffinKörbe'),5)),[b.set('MuffinFehler',1)]),
        b.repeat(4,[
            b.iff(not_(valid_count(lambda:v('MuffinIndex'))),[b.set('MuffinFehler',1)]),
            b.change('MuffinSumme',count(v('MuffinIndex'))),
            b.iff(b.gt(v('MuffinIndex'),v('MuffinKorbzahl')),[
                b.iff(not_(b.eq(count(v('MuffinIndex')),0)),[b.set('MuffinFehler',1)])
            ],[b.iff(eq('MuffinRunde',4),[
                b.iff(b.eq(count(v('MuffinIndex')),v('MuffinTeiler')),[b.change('MuffinVoll',1)],
                    [b.iff(not_(b.eq(count(v('MuffinIndex')),0)),[b.set('MuffinPassform',0)])])
            ],[b.iff(not_(b.eq(count(v('MuffinIndex')),v('MuffinSoll'))),[b.set('MuffinPassform',0)])])]),
            b.change('MuffinIndex',1)
        ]),
        b.iff(not_(valid_count(lambda:5)),[b.set('MuffinFehler',1)]),
        b.iff(not_(b.eq(b.plus(v('MuffinSumme'),remaining()),v('MuffinGesamt'))),[b.set('MuffinFehler',1)]),
        b.iff(both(eq('MuffinRunde',4),not_(eq('MuffinVoll',v('MuffinSoll')))),[b.set('MuffinPassform',0)]),
        b.change('LernVersuche',1),
        b.iff(eq('MuffinFehler',1),[b.set('MuffinMeldung','Prüfe die Gesamtmenge.')],[
            b.iff(b.gt(remaining(),v('MuffinRestSoll')),[b.set('MuffinMeldung','Noch zu viel im Vorrat. Gänse warten!')],[
                b.iff(b.lt(remaining(),v('MuffinRestSoll')),[b.set('MuffinMeldung','Lege den Rest zurück. Nicht stopfen!')],[
                    b.iff(eq('MuffinPassform',0),[
                        b.iff(eq('MuffinRunde',4),[b.set('MuffinMeldung','Nur volle Packungen zählen.')],
                            [b.set('MuffinMeldung','Vergleiche die Körbe. Gänse zählen nach!')])
                    ],[b.set('AntwortOK',1),b.change('LernRichtig',1),
                        b.set('MuffinMeldung',join(v('MuffinGesamt'),' = ',v('MuffinTeiler'),' × ',v('MuffinSoll'),' + ',v('MuffinRestSoll')))])
                ])
            ])
        ])
    ]
    # Four editable round templates; school chooses its own story, material and numbers.
    return [*hud('start'),*hide_dialog(),b.showvar('Meldung',False),b.showvar('Ortsinfo',False),
        b.set('MuffinAbbruch',0),b.set('MuffinRunde',first_round),b.set('MuffinGruppen',3),b.set('MuffinJe',4),
        b.iff(eq('Lernprofil',1),[b.set('MuffinGruppen',2),b.set('MuffinJe',3)]),
        b.iff(eq('Lernprofil',3),[b.set('MuffinGruppen',4),b.set('MuffinJe',5)]),
        b.until(either(gt('MuffinRunde',last_round),eq('MuffinAbbruch',1)),[
            b.set('AntwortOK',0),b.set('MuffinAktion',0),b.set('MuffinMeldung',''),b.set('TippStufe',0),
            b.set('MuffinKorbzahl',v('MuffinGruppen')),b.set('MuffinTeiler',v('MuffinGruppen')),
            b.set('MuffinGesamt',b.times(v('MuffinGruppen'),v('MuffinJe'))),
            b.iff(eq('MuffinRunde',1),[
                b.set('MuffinAuftrag',join('1/4 Gänsefest: ',v('MuffinGruppen'),' Körbe mit je ',v('MuffinJe'),'.')),
                b.set('MuffinInfo','Gänse zählen nach: alle Körbe gleich!')
            ]),
            b.iff(eq('MuffinRunde',2),[
                b.set('MuffinAuftrag',join('2/4 Gänsealarm: Verteile ',v('MuffinGesamt'),' fair.')),
                b.set('MuffinInfo',join('Auf ',v('MuffinGruppen'),' Körbe. Keine Gans kriegt mehr!'))
            ]),
            b.iff(eq('MuffinRunde',3),[
                b.change('MuffinGesamt',b.minus(v('MuffinGruppen'),1)),
                b.set('MuffinAuftrag',join('3/4 Muffin-Murks: Verteile ',v('MuffinGesamt'),' fair.')),
                b.set('MuffinInfo','Ganze Muffins! Was bleibt im Vorrat?')
            ]),
            b.iff(eq('MuffinRunde',4),[
                b.set('MuffinKorbzahl',4),b.set('MuffinTeiler',v('MuffinJe')),
                b.set('MuffinGesamt',b.plus(b.times(3,v('MuffinJe')),b.minus(v('MuffinGruppen'),1))),
                b.set('MuffinAuftrag',join('4/4 Gänsepost: Packe je ',v('MuffinTeiler'),' pro Box.')),
                b.set('MuffinInfo',join(v('MuffinGesamt'),' Muffins. Wie viele volle Boxen?'))
            ]),
            b.set('MuffinSoll',b.floor(b.div(v('MuffinGesamt'),v('MuffinTeiler')))),
            b.set('MuffinRestSoll',b.mod(v('MuffinGesamt'),v('MuffinTeiler'))),
            b.clear('MuffinKörbe'),b.repeat(4,[b.add('MuffinKörbe',0)]),b.add('MuffinKörbe',v('MuffinGesamt')),
            b.back('Muffinbank'),b.set('Phase','Muffinbank'),
            b.showvar('MuffinAuftrag'),b.showvar('MuffinInfo'),b.showvar('MuffinMeldung',False),
            b.until(either(eq('AntwortOK',1),eq('MuffinAbbruch',1)),[
                b.waituntil(not_(eq('MuffinAktion',0))),
                *[b.iff(eq('MuffinAktion',i),[transfer(i,1)]) for i in range(1,5)],
                *[b.iff(eq('MuffinAktion',i+4),[transfer(i,-1)]) for i in range(1,5)],
                b.iff(eq('MuffinAktion',9),check),
                b.iff(eq('MuffinAktion',10),[
                    b.set('MuffinMeldung',v('MuffinInfo'))
                ]),
                *[b.iff(eq('MuffinAktion',11+k),[
                    b.iff(both(eq('TippStufe',k-1),gt('Honig',0)),[b.change('Honig',-1),b.set('TippStufe',k)]),
                    b.iff(not_(lt('TippStufe',k)),[
                        *muffin_hint(g,k)
                    ],[b.set('MuffinMeldung','Honig oder vorige Hilfe fehlt.')])
                ]) for k in range(1,4)],
                b.iff(eq('MuffinAktion',11),[b.set('MuffinAbbruch',1)]),
                b.iff(eq('MuffinMeldung',''),[b.showvar('MuffinMeldung',False)],[b.showvar('MuffinMeldung')]),b.set('MuffinAktion',0)
            ]),
            b.iff(eq('AntwortOK',1),[*advance(),b.change('MuffinRunde',1)])
        ]),
        b.set('Phase','Inventar'),b.clear('MuffinKörbe'),*[b.showvar(n,False) for n,_,_ in MONITORS],
        *([b.iff(eq('MuffinAbbruch',0),note('Erkläre die Probe. Wo findest du so eine Aufgabe außerhalb der Muffinbank?')),*hud('bag')] if return_to_bag else [])]

def sprites(g):
    B,asset,svg,rect,txt,circle,sprite=[g[k] for k in ('B','asset','svg','rect','txt','circle','sprite')]
    def active(q,i=0):
        phase=q.eq(q.var('Phase'),'Muffinbank')
        return q.both(phase,q.gt(q.var('MuffinKorbzahl'),i-1)) if i else phase
    def clickable(q,i=0):
        return q.both(active(q,i),q.both(q.eq(q.var('AntwortOK'),0),q.eq(q.var('MuffinAktion'),0)))
    def label(name,label,w,h,primary=False):
        col='#e5c27a' if primary else '#456572'
        ink='#203744' if primary else '#fff2d6'
        return asset(name,svg(w,h,rect(1,1,w-2,h-2,col,7,'#c6a864')+txt(w/2,h/2+5,label,15,ink,700,'middle')),w/2,h/2)
    result=[]
    # Shared 25 count costumes. A unit appears/disappears in precisely one basket and reserve.
    baskets=[]
    for n in range(25):
        body=rect(1,1,100,92,'#657c63',8,'#d7c58b')
        for j in range(n):
            x=12+(j%6)*15;y=12+(j//6)*14
            body+=rect(x-4,y+1,8,7,'#a8794a',2)+circle(x,y,5,'#edc589')
        body+=txt(51,85,str(n),20,'#fff2d6',700,'middle')
        baskets.append(asset('Korb '+str(n),svg(102,94,body),51,47))
    for i,(x,y) in enumerate(((47,141),(47,231),(370,141),(370,231)),1):
        q=B();q.hat('event_whenflagclicked',[q.go(x-240,180-y),q.new('looks_setsizeto',{'SIZE':78}),q.forever([
            q.iff(active(q,i),[q.dynco(q.join('Korb ',q.item('MuffinKörbe',i))),q.visible(True)],[q.visible(False)]),q.wait(.025)
        ])])
        q.hat('event_whenthisspriteclicked',[q.iff(clickable(q,i),[q.set('MuffinAktion',i)])],400,40)
        result.append(sprite('Muffin Korb '+str(i),q,baskets,layer=220+i))
        q=B();q.hat('event_whenflagclicked',[q.go(x+60-240,180-y),q.forever([
            q.iff(q.both(active(q,i),q.eq(q.var('AntwortOK'),0)),[q.visible(True)],[q.visible(False)]),q.wait(.025)
        ])])
        q.hat('event_whenthisspriteclicked',[q.iff(clickable(q,i),[q.set('MuffinAktion',i+4)])],400,40)
        result.append(sprite('Muffin zurück '+str(i),q,label('Zurück','−1',38,38),layer=230+i))
    q=B();reserve=[label('Vorrat '+str(n),str(n)+' Stück',105,28) for n in range(25)]
    q.hat('event_whenflagclicked',[q.go(-177,-115),q.forever([
        q.iff(active(q),[q.dynco(q.join('Vorrat ',q.item('MuffinKörbe',5))),q.visible(True)],[q.visible(False)]),q.wait(.025)
    ])])
    result.append(sprite('Muffin Vorrat',q,reserve,layer=235))
    for n,title,x,w in [(9,'Prüfen',390,100),(10,'Tipp',65,100),(11,'Zurück',390,100)]:
        q=B();q.hat('event_whenflagclicked',[q.go(x-240,-108 if n==9 else -153),q.forever([
            q.iff(q.both(active(q),q.eq(q.var('AntwortOK'),0)),[q.visible(True)],[q.visible(False)]),q.wait(.025)
        ])])
        q.hat('event_whenthisspriteclicked',[q.iff(clickable(q),[q.set('MuffinAktion',n)])],400,40)
        result.append(sprite('Muffin '+title,q,label(title,'Auftrag' if n==10 else title,w,38,n==9),layer=240+n))
    for k in range(1,4):
        q=B();q.hat('event_whenflagclicked',[q.go(-50+50*(k-1),-154),q.forever([
            q.iff(q.both(active(q),q.eq(q.var('AntwortOK'),0)),[q.iff(q.lt(q.var('TippStufe'),k),[q.iff(q.both(q.eq(q.var('TippStufe'),k-1),q.gt(q.var('Honig'),0)),[q.costume('Kaufen')],[q.costume('Gesperrt')])],[q.costume('Offen')]),q.visible(True)],[q.visible(False)]),q.wait(.025)
        ])])
        q.hat('event_whenthisspriteclicked',[q.iff(clickable(q),[q.set('MuffinAktion',11+k)])],400,40)
        result.append(sprite('Muffin Hilfe '+str(k),q,[label('Kaufen','? '+str(k),46,34,True),label('Gesperrt','· '+str(k),46,34),label('Offen','✓ '+str(k),46,34)],layer=249))
    return result

def monitors(g):
    return [dict(id=g['vars'][n],mode='large',opcode='data_variable',params={'VARIABLE':n},spriteName=None,value='',width=0,height=0,x=x,y=y,visible=False,sliderMin=0,sliderMax=100,isDiscrete=True)
            for n,x,y in MONITORS]

