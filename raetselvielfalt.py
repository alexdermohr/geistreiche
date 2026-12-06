"""Ortsgebundene Rätsel für Geistreiche 2.0, Klasse 4.

Zwei zusätzliche, individuell verfasste Leser-Aufgaben pro Kartenort.
Antworten und Gegnervorschläge bleiben explizit getrennt von der Laufzeitprüfung.
"""
RIDDLES = [
    [1,"König Krümel bestellt 4 Kisten mit je 8 Kronen. 5 sind plattgesessen. Wie viele sind heil?",["27","32","37"],1,"4 × 8 = 32. 32 − 5 = 27 Kronen.","Erst alle Kronen zählen.",27],
    [1,"Beim Fest sitzen 42 Gnome an Tischen mit je 6 Plätzen. Wie viele Tische braucht der König?",["6","7","8"],2,"42 : 6 = 7 Tische.","Welche Zahl mal 6 ergibt 42?",7],
    [2,"Brokkolbert hat 96 Gold. Sein Hut mit eingebauter Hupe kostet 38 Gold. Was bleibt übrig?",["48","68","58"],3,"96 − 40 + 2 = 58 Gold.","Ziehe 40 ab und gib 2 zurück.",58],
    [2,"3 Wachen haben je 7 Brokkoli. Ein gefräßiger Troll isst 9 davon. Wie viele bleiben?",["12","21","30"],1,"3 × 7 = 21. 21 − 9 = 12.","Rechne erst alle Brokkoli aus.",12],
    [3,"17 Muffins für 4 Gänse, alle bekommen gleich viele ganze Muffins. Wie viele bleiben übrig?",["4","1","3"],2,"4 × 4 = 16. Ein Muffin bleibt übrig.","Suche das größte Vielfache von 4 bis 17.",1],
    [3,"Das Gänsegesetz erlaubt nur volle Boxen mit je 6 Muffins. Wie viele volle Boxen ergeben 26 Muffins?",["5","3","4"],3,"4 × 6 = 24. Zwei bleiben übrig.","Zähle volle Sechsergruppen.",4],
    [4,"Der Gnom schreibt: Der Hun... bellt. Mit welchem Wort prüfst du den letzten Buchstaben?",["Hunde","Hut","Huhn"],1,"Hund wird zu Hunde. Dann hörst du das d.","Verlängere das Wort.","Hunde"],
    [4,"Nur wer eine Feder trägt, darf rein. Gans: Feder. Gnom: nur Hut. Wer darf rein?",["Gnom","Gans","Beide"],2,"Nur die Gans erfüllt die Feder-Regel.","Suche das Wort nur.","Gans"],
    [5,"Professor Murks baut eine Klingel. Welches Material kann den Stromkreis verbinden?",["Glas","Holz","Kupfer"],3,"Kupfer leitet Strom; Glas und trockenes Holz kaum.","Welches davon ist ein Metall?","Kupfer"],
    [5,"Die Runenmaschine zeigt 5, 10, 20, 40. Sie verdoppelt jede Zahl. Welche kommt jetzt?",["80","45","60"],1,"40 × 2 = 80.","Verdoppeln heißt mal 2.",80],
    [6,"Der Gnom trägt einen Kochtopf als Krone: Morgen ... ich König! Welches Wort passt?",["war","bin","waren"],2,"Morgen bin ich König. Das Verb passt zu ich.","Sage den Satz laut.","bin"],
    [6,"Ein Geist sagt: Die Gänse tanzt. Welches Verb passt richtig?",["tanzt","tanze","tanzen"],3,"Die Gänse tanzen. Mehrzahl braucht tanzen.","Mehrere Gänse: wir tanzen.","tanzen"],
    [7,"Brokkolbert behauptet: Die Sonne ist ein Planet. Was ist sie wirklich?",["Ein Stern","Ein Mond","Ein Komet"],1,"Die Sonne ist ein Stern und leuchtet selbst.","Was leuchtet von selbst?","Ein Stern"],
    [7,"Die Gans ruft im luftleeren Weltall. Warum hört sie dort niemand ohne Funk?",["Zu leise","Keine Luft","Zu dunkel"],2,"Schall braucht einen Stoff wie Luft, um sich auszubreiten.","Was fehlt zwischen Gans und Ohr?","Keine Luft"],
    [8,"Günther startet am Tor, geht 5 Felder vor und 2 zurück. Wie viele Felder ist er vom Tor weg?",["2","7","3"],3,"5 − 2 = 3 Felder.","Zeichne vorwärts und rückwärts.",3],
    [8,"Günther wiederholt: 2 Schritte vor, dann 1 zurück. Er macht das 4-mal. Wie weit kommt er voran?",["4","8","12"],1,"Pro Runde 1 Feld vor. 4 × 1 = 4.","Rechne zuerst eine Wiederholung.",4],
    [9,"Zwei gleiche Blumen stehen im Licht. Eine bekommt Wasser, die andere nicht. Was wird getestet?",["Licht","Wasser","Erde"],2,"Nur das Wasser ist verschieden. So prüft man seinen Einfluss.","Welche Bedingung ändert sich?","Wasser"],
    [9,"Brokkolbert will einen Igel mit Salat füttern. Was frisst ein Igel in der Natur häufig?",["Gras","Steine","Insekten"],3,"Igel fressen unter anderem Käfer und andere Insekten.","Igel suchen kleine Tiere.","Insekten"],
    [10,"Der Gnom füllt 4 Flaschen mit je 250 ml. Wie viel Wasser ist das zusammen?",["1000 ml","750 ml","500 ml"],1,"4 × 250 = 1000 ml, also ein Liter.","Addiere vier Viertelliter.","1000 ml"],
    [10,"Günther verschüttet 300 ml aus einer vollen Literflasche. Wie viel bleibt?",["300 ml","700 ml","1300 ml"],2,"1000 − 300 = 700 ml.","Ein Liter hat 1000 ml.","700 ml"],
    [11,"Die Mühle mahlt 8 Säcke pro Stunde. Nach 3 Stunden platzt ein Sack. Wie viele bleiben heil?",["24","25","23"],3,"8 × 3 − 1 = 23 Säcke.","Erst die Menge aller Säcke.",23],
    [11,"Der Gnom pustet die Windmühle an. Was liefert einer Windmühle normalerweise die Energie?",["Wind","Mehl","Mondlicht"],1,"Die bewegte Luft treibt die Flügel an.","Was bewegt die Flügel?","Wind"],
    [12,"Das Tor öffnet sich bei der kleinsten Zahl. Welche ist kleiner als die anderen?",["3050","2999","3005"],2,"2999 ist kleiner als 3000.","Vergleiche zuerst die Tausender.",2999],
    [12,"Der Türsteher will 346 auf Hunderter runden. Welcher Wert stimmt?",["400","350","300"],3,"346 liegt näher an 300 als an 400.","Die Mitte ist 350.",300],
    [13,"Wachwechsel: Alle 15 Minuten kommt ein neuer Gnom. Wie oft in einer Stunde, ohne den Start?",["4","3","6"],1,"60 : 15 = 4 Wechsel.","Eine Stunde hat 60 Minuten.",4],
    [13,"Der Türtroll ist allergisch gegen ungerade Zahlen. Welche gerade Zahl öffnet das Tor?",["37","54","71"],2,"54 endet auf 4 und ist durch 2 teilbar.","Schau auf die Einerstelle.",54],
    [14,"Ein Eisgeist legt Wasser ins Gefrierfach. Bei welcher Temperatur gefriert reines Wasser normalerweise?",["10 °C","100 °C","0 °C"],3,"Bei normalem Luftdruck gefriert reines Wasser bei 0 °C.","Denke an den Gefrierpunkt.","0 °C"],
    [14,"Ein Gnom streut Salz auf Eis. Warum kann es dadurch bei leichtem Frost schmelzen?",["Es friert später","Salz macht Feuer","Eis wird Stein"],1,"Salz senkt den Gefrierpunkt von Wasser.","Salzwasser friert später.","Es friert später"],
    [15,"Gans Günther springt auf dem Mond. Was sorgt dafür, dass er wieder landet?",["Wind","Schwerkraft","Sonnenlicht"],2,"Auch der Mond hat Schwerkraft.","Der Mond zieht Dinge an.","Schwerkraft"],
    [15,"Brokkolbert sagt, der Mond ändert jede Nacht seine Form. Was ändert sich für uns tatsächlich?",["Sein Material","Seine Größe","Helle Fläche"],3,"Wir sehen unterschiedlich viel von seiner beleuchteten Seite.","Die Sonne beleuchtet den Mond.","Helle Fläche"],
    [16,"Glocke A klingt alle 2 Minuten, B alle 3. Beide jetzt. Wann klingeln sie wieder zusammen?",["6 min","5 min","3 min"],1,"2, 4, 6 und 3, 6. Beide nach 6 Minuten.","Liste die Vielfachen auf.","6 min"],
    [16,"Beim Gnom-Wecker klingeln 3 Glocken je 4-mal, dann eine Glocke 2-mal. Wie viele Töne?",["12","14","16"],2,"3 × 4 + 2 = 14.","Erst die drei Glocken.",14],
    [17,"Der Troll klatscht beim Sprechen. Welches Wort hat drei Silben?",["Burg","Muffin","Tomate"],3,"To-ma-te hat drei Silben.","Sprich und klatsche die Wörter.","Tomate"],
    [17,"Ein Geist schreibt: Der Riese lacht laut. Welches Wort ist ein Verb?",["lacht","Riese","laut"],1,"Lacht ist die Verbform von lachen.","Was tut der Riese?","lacht"],
    [18,"Der Troll hat 120 Steine. 3 Gnome nehmen je 15. Wie viele bleiben?",["45","75","105"],2,"3 × 15 = 45. 120 − 45 = 75.","Erst die mitgenommenen Steine.",75],
    [18,"Der Drache verteilt 72 Kekse auf 8 gleich große Haufen. Er zählt mit dem Schwanz. Wie viele je Haufen?",["8","10","9"],3,"72 : 8 = 9.","8 mal welche Zahl ergibt 72?",9],
    [19,"Der Gnom schreibt: ein Baum, viele ... Welche Mehrzahl passt?",["Bäume","Beume","Baumen"],1,"Baum wird zu Bäume. Au wird zu äu.","Schau auf das au in Baum.","Bäume"],
    [19,"Der Gnom hat Zahnschmerzen. Welches verwandte Wort erklärt das ä in Zähne?",["Zeh","Zahn","Zange"],2,"Zahn hat ein a. In Zähne wird es zu ä.","Suche die Einzahl.","Zahn"],
    [20,"Drei Truhen: rot, blau, grün. Gold ist weder rot noch grün. Welche Truhe enthält Gold?",["Rot","Grün","Blau"],3,"Nur Blau bleibt übrig.","Streiche zwei Farben.","Blau"],
    [20,"Ein Troll-Code verdoppelt und addiert abwechselnd 1: 2, 4, 5, 10, 11. Was kommt?",["22","12","21"],1,"Nach +1 folgt ×2. 11 × 2 = 22.","Schau auf die letzten zwei Schritte.",22],
    [21,"Der Gnom flüstert: Die Gans singt. Welche Form passt zu zwei Gänsen?",["singt","singen","singe"],2,"Die Gänse singen. Das Verb steht in der Mehrzahl.","Zwei Gänse: sie ...","singen"],
    [21,"Der Geist will ein Reimwort zu Haus. Was reimt sich?",["Hase","Hut","Maus"],3,"Haus und Maus enden auf denselben Klang.","Höre auf das Wortende.","Maus"],
    [22,"Der Gnom legt eine Pflanze in einen dunklen Schrank. Was fehlt ihr für die Fotosynthese?",["Licht","Steine","Musik"],1,"Pflanzen brauchen Licht für die Fotosynthese.","Was fehlt im Schrank?","Licht"],
    [22,"Eine Biene besucht eine Blüte. Wie hilft sie der Pflanze bei der Fortpflanzung?",["Sie gießt sie","Sie trägt Pollen","Sie wärmt sie"],2,"Bienen können Pollen von Blüte zu Blüte tragen.","Was bleibt an der Biene hängen?","Sie trägt Pollen"],
    [23,"Der Gnom schreibt auf einen Brief: die kleine gans. Welches Wort braucht einen großen Anfang?",["die","kleine","gans"],3,"Gans ist ein Nomen und wird großgeschrieben.","Welches Wort bezeichnet ein Tier?","gans"],
    [23,"Der Fuchs sagt: I am thirsty. Was braucht er?",["Water","Bread","Shoes"],1,"Thirsty bedeutet durstig. Water ist Wasser.","Was trinkt ein durstiger Fuchs?","Water"],
    [24,"Du schaust nach Süden. Günther ruft: Dreh dich nach links! Wohin schaust du dann?",["Westen","Osten","Norden"],2,"Links von Süden liegt Osten.","Stell dich auf eine Windrose.","Osten"],
    [24,"1 cm auf der Karte entspricht 100 m. Günthers Route ist auf der Karte 4 cm lang. Wie weit fliegt er?",["40 m","4000 m","400 m"],3,"4 × 100 = 400 m.","Multipliziere die Kartenlänge mit 100.","400 m"],
    [25,"König Krümel behauptet, alle Muffins seien weg. Im Schrank liegen zwei. Was ist sicher falsch?",["Alle sind weg","Zwei sind da","Er hat einen Hut"],1,"Wenn zwei da sind, können nicht alle weg sein.","Vergleiche die Aussage mit dem Fund.","Alle sind weg"],
    [25,"Gans kommt vor Fuchs. Fuchs kommt vor Gnom. Wer kommt als Zweites?",["Gans","Fuchs","Gnom"],2,"Die Reihenfolge ist Gans, Fuchs, Gnom.","Ordne die drei Figuren.","Fuchs"],
    [26,"Der Gnom schreibt: Ich fahre mit dem Rad. Was hilft, das d am Ende zu hören?",["Ratte","Radiergummi","Räder"],3,"Rad wird zu Räder. Das d hört man deutlich.","Bilde die Mehrzahl.","Räder"],
    [26,"Brokkolbert schreibt: der König trägt eine Krone. Welches Wort muss am Satzanfang groß werden?",["der","trägt","eine"],1,"Am Satzanfang schreibt man Der groß.","Schau auf das erste Wort.","der"],
    [27,"Der Silbergnom hat 100 Gold. 4 Schaufeln kosten je 18. Wie viel bleibt?",["72","28","82"],2,"4 × 18 = 72. 100 − 72 = 28.","Erst den Gesamtpreis.",28],
    [27,"Ein Schatz enthält 60 Münzen. Ein Viertel ist aus Silber. Wie viele Silbermünzen sind es?",["30","20","15"],3,"Ein Viertel von 60 ist 60 : 4 = 15.","Teile in vier gleich große Gruppen.",15],
    [28,"Die Gans findet 3 Beutel mit je 12 Kristallen. Die Hälfte ist blau. Wie viele sind blau?",["18","36","12"],1,"3 × 12 = 36. Die Hälfte ist 18.","Erst die Gesamtzahl, dann halbieren.",18],
    [28,"Ein Kristallgarten ist 6 m lang und 4 m breit, rechteckig. Ein Zaun soll Gnome abhalten. Wie lang ist er?",["24 m","20 m","10 m"],2,"6 + 4 + 6 + 4 = 20 m Umfang.","Addiere alle vier Seiten.","20 m"],
    [29,"Ein Gnom glaubt, Pilze brauchen Sonnenlicht wie Pflanzen. Was unterscheidet Pilze von grünen Pflanzen?",["Sie sind Tiere","Sie sind Steine","Keine Fotosynthese"],3,"Pilze betreiben keine Fotosynthese. Sie nehmen Nährstoffe auf.","Wie gewinnen grüne Pflanzen Energie?","Keine Fotosynthese"],
    [29,"Im Wald zersetzt ein Pilz einen alten Ast. Was passiert mit dem Holz?",["Es wird abgebaut","Es wird Gold","Es friert ein"],1,"Pilze können totes Holz abbauen und Nährstoffe freisetzen.","Denke an verrottendes Holz.","Es wird abgebaut"],
    [30,"Professor Murks sagt, ein kalter Deckel schwitzt über warmem Wasser. Woher kommen die Tropfen wirklich?",["Aus Metall","Aus Wasserdampf","Aus Salz"],2,"Wasserdampf kühlt ab und kondensiert zu Tropfen.","Was passiert beim Abkühlen?","Aus Wasserdampf"],
    [30,"Die Gans sieht eine Pfütze kleiner werden, ohne dass jemand daraus trinkt. Was geschieht?",["Sie wird schwer","Sie wird Stein","Wasser verdunstet"],3,"Wasser geht als Wasserdampf in die Luft.","Denke an trocknende Wäsche.","Wasser verdunstet"],
]

def expand(tasks, pools, ai_variants, site_tasks, question, wrap):
    # Extra-site alternates previously borrowed from other places. Keep existing
    # task IDs (including audio keys), but only local reader questions in pools.
    # Beginner pools remain unchanged; their visual tasks support the same access path.
    for site in range(11, 31):
        slot = 2 * (site - 1)
        borrowed = pools[slot][1]
        assert borrowed != site_tasks[slot]
        pools[slot].remove(borrowed)
    seen = set()
    for site, prompt, options, correct, feedback, hint, candidate in RIDDLES:
        assert 1 <= site <= 30
        assert prompt not in seen
        seen.add(prompt)
        assert len(set(options)) == 3 and 1 <= correct <= 3
        assert str(candidate) == options[correct-1]
        assert len(wrap(prompt).split("|")) <= 3
        assert len(wrap(feedback).split("|")) <= 3
        assert all(len(option) <= 18 for option in options)
        tasks.append(question(wrap(prompt), options, correct, wrap(feedback), hint, prompt))
        pools[2*(site-1)].append(len(tasks))
        ai_variants[len(tasks)] = candidate
    assert len(seen) == 60
    assert all(len(pools[2*i]) >= 3 for i in range(30))
    assert all(len(pools[2*i+1]) >= 2 for i in range(30))
    assert all(len(set(pool)) == len(pool) for pool in pools)
