"""Native Scratch figures and route programs, without a teaching interpreter."""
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
        body+=txt(240,44,'Im Scratch-Editor: Figur wählen · Code ändern · testen',12,'#fff2d6',600,'middle')
        rows=[('1 Günther','Ereignis + Reihenfolge'),('2 Paketgans','Bewegung'),('3 Muffins','Wiederholung'),('4 Lampe','Falls / sonst'),('5 Drachen','Variablen'),('6 Schutzgeist','B: Rechnen · Q: Quiz')]
        for i,(title,desc) in enumerate(rows):
            x=8+(i%3)*157;y=55+(i//3)*145
            body+=rect(x,y,150,137,'#304d58',8,'#b99e64')+txt(x+75,y+20,title,15,'#f1d08a',700,'middle')+txt(x+75,y+36,desc,11,'#fff2d6',500,'middle')
        body+=rect(0,337,480,23,'#213847')
        backdrop=asset('Werkstatt',svg(480,360,body))
        route_body=rect(0,0,480,360,'#213847')+txt(240,25,'WEGFINDER · ROUTENLABOR',20,'#f1d08a',700,'middle')
        route_body+=txt(240,43,'Wähle Figur 7 im Editor · ändere „Meine Route“.',12,'#fff2d6',500,'middle')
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
