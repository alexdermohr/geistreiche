"""Ortsgebundene Rätsel für Geistreiche 2.0, Klasse 4.

Zwei zusätzliche, individuell verfasste Aufgaben pro Kartenort.
Redaktioneller Qualitätsstandard: RAETSELQUALITAET.md.
Antworten und Gegnervorschläge bleiben explizit getrennt von der Laufzeitprüfung.
"""
RIDDLES = [
    [1,"In 4 Kisten liegen je 8 Kronen. König Krümel hat 6 plattgesessen. Wie viele Kronen sind noch heil?",["26","32","38"],1,"4 × 8 = 32. 32 − 6 = 26 Kronen.","Berechne zuerst die Gesamtzahl der Kronen.",26],
    [1,"Beim Fest sitzen 42 Gnome an Tischen mit je 6 Plätzen. Wie viele Tische braucht der König?",["6","7","8"],2,"42 : 6 = 7 Tische.","Welche Zahl mal 6 ergibt 42?",7],
    [2,"Antibald hat 96 Goldstücke. Ein Hut mit Hupe kostet ihn 38 Goldstücke. Wie viele bleiben ihm?",["48","68","58"],3,"96 − 40 + 2 = 58 Goldstücke.","Ziehe 40 ab und gib 2 zurück.",58],
    [2,"Drei Wachen haben je 7 Brokkoliköpfe. Ein Troll frisst 9 davon. Wie viele bleiben übrig?",["12","21","30"],1,"3 × 7 = 21. 21 − 9 = 12.","Berechne zuerst die Gesamtzahl.",12],
    [3,"Vier Gänse teilen 17 ganze Muffins. Jede bekommt gleich viele, möglichst viele. Wie viele bleiben übrig?",["4","1","3"],2,"4 × 4 = 16. Ein Muffin bleibt übrig.","Wie viele ganze Muffins bekommt jede Gans höchstens?",1],
    [3,"Eine Box fasst 6 Muffins. Du hast 26 Muffins. Wie viele Boxen kannst du vollständig füllen?",["5","3","4"],3,"4 × 6 = 24. Zwei bleiben übrig.","Zähle volle Sechsergruppen.",4],
    [4,"Der Gnom schreibt: „Der Hun_ bellt.“ Mit welchem Wort hörst du den fehlenden Buchstaben deutlich?",["Hunde","Hut","Huhn"],1,"Hund wird zu Hunde. Dann hörst du das d.","Verlängere das Wort.","Hunde"],
    [4,"Der Bibliothekstroll lässt nur Besucher mit Feder hinein. Gans hat Federn, Gnom einen Hut. Wer darf hinein?",["Gnom","Gans","Beide"],2,"Die Gans trägt Federn, der Gnom nicht.","Lies genau: Wer trägt was?","Gans"],
    [5,"Professor Murks baut eine Klingel. Welches Material kann den Stromkreis verbinden?",["Glas","Holz","Kupfer"],3,"Kupfer leitet Strom; Glas und trockenes Holz kaum.","Welches davon ist ein Metall?","Kupfer"],
    [5,"Die Runenmaschine zeigt 5, 10, 20, 40. Welche Zahl zeigt sie als Nächstes?",["80","45","60"],1,"Jede Zahl wird verdoppelt: 40 × 2 = 80.","Vergleiche jede Zahl mit der davor.",80],
    [6,"Der Gnom trägt einen Kochtopf als Krone: Morgen ... ich König! Welches Wort passt?",["war","bin","waren"],2,"Morgen bin ich König. Das Verb passt zu ich.","Achte auf „Morgen“ und auf „ich“.","bin"],
    [6,"Ein Geist sagt: „Die Gänse tanzt.“ Welche Verbform ist richtig?",["tanzt","tanze","tanzen"],3,"Die Gänse tanzen. Das Verb passt zur Mehrzahl.","Ersetze „die Gänse“ durch „sie“. Wie klingt es richtig?","tanzen"],
    [7,"Antibald behauptet: Die Sonne ist ein Planet. Was ist sie wirklich?",["Ein Stern","Ein Mond","Ein Komet"],1,"Die Sonne ist ein Stern und leuchtet selbst.","Was leuchtet von selbst?","Ein Stern"],
    [7,"Günther schreit im luftleeren All. Sein Funkgerät ist aus. Warum hört Antibald keinen Schall von ihm?",["Zu leise","Keine Luft","Zu dunkel"],2,"Schall braucht einen Stoff wie Luft, um sich auszubreiten.","Was fehlt zwischen Gans und Ohr?","Keine Luft"],
    [8,"Günther startet am Tor, geht 5 Felder vor und 2 zurück. Wie viele Felder ist er vom Tor weg?",["2","7","3"],3,"5 − 2 = 3 Felder.","Zeichne vorwärts und rückwärts.",3],
    [8,"Günther geht 2 Schritte vor und 1 zurück. Das wiederholt er insgesamt 4-mal. Wie weit ist er vom Start weg?",["4","8","12"],1,"Pro Runde kommt er 1 Schritt voran. 4 × 1 = 4 Schritte.","Rechne zuerst eine Wiederholung.",4],
    [9,"Du bist Pflanzenforscher: Zwei gleiche Blumen im Licht. Nur eine wird gegossen. Was prüfst du?",["Licht","Wasser","Erde"],2,"Nur das Wasser ist verschieden. So prüft man seinen Einfluss.","Welche Bedingung ändert sich?","Wasser"],
    [9,"Ein Igel bestellt beim Gnom Abendessen. Welche Nahrung findet er in der Natur häufig?",["Gras","Steine","Insekten"],3,"Igel fressen unter anderem Käfer und andere Insekten.","Igel suchen kleine Tiere.","Insekten"],
    [10,"Der Gnom füllt 4 Flaschen mit je 250 ml. Wie viel Wasser ist das zusammen?",["1000 ml","750 ml","500 ml"],1,"4 × 250 = 1000 ml, also ein Liter.","Wie viele Milliliter hat ein Liter?","1000 ml"],
    [10,"Günther verschüttet 300 ml aus einer vollen Literflasche. Wie viel bleibt?",["300 ml","700 ml","1300 ml"],2,"1000 − 300 = 700 ml.","Ein Liter hat 1000 ml.","700 ml"],
    [11,"Die Mühle füllt stündlich 8 Säcke mit Mehl. Nach 3 Stunden platzt ein Sack. Wie viele Säcke sind noch heil?",["24","25","23"],3,"8 × 3 − 1 = 23 Säcke.","Berechne zuerst die Zahl aller gefüllten Säcke.",23],
    [11,"Der Gnom pustet die Windmühle an. Was liefert einer Windmühle normalerweise die Energie?",["Wind","Mehl","Mondlicht"],1,"Die bewegte Luft treibt die Flügel an.","Was bewegt die Flügel?","Wind"],
    [12,"Das Zahlentor akzeptiert nur den kleinsten Code. Welcher der drei Codes öffnet das Tor?",["3050","2999","3005"],2,"2999 ist kleiner als 3000.","Vergleiche zuerst die Tausender.",2999],
    [12,"Der Türsteher will 346 auf Hunderter runden. Welcher Wert stimmt?",["400","350","300"],3,"346 liegt näher an 300 als an 400.","Die Mitte ist 350.",300],
    [13,"Die Wache wechselt von 12 bis 13 Uhr alle 15 Minuten, erstmals um 12:15. Wie oft wird gewechselt?",["4","3","6"],1,"12:15, 12:30, 12:45 und 13:00 Uhr: 4 Wechsel.","Eine Stunde hat 60 Minuten.",4],
    [13,"Der Türtroll ist allergisch gegen ungerade Zahlen. Welche gerade Zahl öffnet das Tor?",["37","54","71"],2,"54 endet auf 4 und ist durch 2 teilbar.","Schau auf die Einerstelle.",54],
    [14,"Ein Eisgeist legt Wasser ins Gefrierfach. Bei welcher Temperatur gefriert reines Wasser normalerweise?",["10 °C","100 °C","0 °C"],3,"Bei normalem Luftdruck gefriert reines Wasser bei 0 °C.","Bei welcher Temperatur beginnt Wasser zu Eis zu werden?","0 °C"],
    [14,"Ein Gnom streut Salz auf Eis. Warum kann es dadurch bei leichtem Frost schmelzen?",["Gefrierpunkt sinkt","Salz macht Feuer","Eis wird Stein"],1,"Salz senkt den Gefrierpunkt von Wasser.","Salzwasser kann auch unter 0 °C noch flüssig sein.","Gefrierpunkt sinkt"],
    [15,"Gans Günther springt auf dem Mond. Was sorgt dafür, dass er wieder landet?",["Wind","Schwerkraft","Sonnenlicht"],2,"Auch der Mond hat Schwerkraft.","Der Mond zieht Dinge an.","Schwerkraft"],
    [15,"Antibald sagt, der Mond ändert jede Nacht seine Form. Was ändert sich für uns tatsächlich?",["Sein Material","Seine Größe","Sichtbarer Teil"],3,"Wir sehen unterschiedlich viel von seiner beleuchteten Seite.","Von der Erde aus siehst du die beleuchtete Seite aus verschiedenen Blickwinkeln.","Sichtbarer Teil"],
    [16,"Zwei Glocken läuten gerade zusammen. Eine läutet alle 2, die andere alle 3 Minuten. Wann wieder gemeinsam?",["6 min","5 min","3 min"],1,"2, 4, 6 und 3, 6. Beide nach 6 Minuten.","Liste die Vielfachen auf.","6 min"],
    [16,"Drei Glocken läuten je 4-mal. Danach läutet eine Glocke 2-mal. Wie viele Töne sind es insgesamt?",["12","14","16"],2,"3 × 4 + 2 = 14.","Berechne zuerst die Töne der drei Glocken.",14],
    [17,"Der Troll klatscht beim Sprechen. Welches Wort hat drei Silben?",["Burg","Muffin","Tomate"],3,"To-ma-te hat drei Silben.","Sprich und klatsche die Wörter.","Tomate"],
    [17,"Ein Geist schreibt: Der Riese lacht laut. Welches Wort ist ein Verb?",["lacht","Riese","laut"],1,"Lacht ist die Verbform von lachen.","Was tut der Riese?","lacht"],
    [18,"Der Troll hat 120 Steine. Drei Gnome nehmen je 15 Steine weg. Wie viele bleiben dem Troll?",["45","75","105"],2,"3 × 15 = 45. 120 − 45 = 75.","Wie viele Steine nehmen die Gnome insgesamt?",75],
    [18,"Ein Drache verteilt 72 Kekse auf 8 gleich große Haufen. Wie viele Kekse liegen auf jedem Haufen?",["8","10","9"],3,"72 : 8 = 9.","8 mal welche Zahl ergibt 72?",9],
    [19,"Der Gnom schreibt: ein Baum, viele ... Welche Mehrzahl passt?",["Bäume","Beume","Baumen"],1,"Baum wird zu Bäume. Au wird zu äu.","Schau auf das au in Baum.","Bäume"],
    [19,"Der Gnom hat Zahnschmerzen. Welches verwandte Wort erklärt das ä in Zähne?",["Zeh","Zahn","Zange"],2,"Zahn hat ein a. In Zähne wird es zu ä.","Suche die Einzahl.","Zahn"],
    [20,"Drei Truhen: rot, blau, grün. Rot und Grün sind leer. Genau eine enthält Gold. Welche öffnest du?",["Rot","Grün","Blau"],3,"Nur die blaue Truhe bleibt übrig.","Streiche zwei Farben.","Blau"],
    [20,"Das Runenradio sendet 2, 4, 5, 10, 11. Zwei Rechenschritte wechseln sich ab. Was sendet es danach?",["22","12","21"],1,"Abwechselnd ×2 und +1. Nach +1 folgt ×2: 11 × 2 = 22.","Was passiert von 2 zu 4, was von 4 zu 5?",22],
    [21,"Der Gnom flüstert: Die Gans singt. Welche Form passt zu zwei Gänsen?",["singt","singen","singe"],2,"Die Gänse singen. Das Verb steht in der Mehrzahl.","Zwei Gänse: sie ...","singen"],
    [21,"Der Geist will ein Reimwort zu Haus. Was reimt sich?",["Hase","Hut","Maus"],3,"Haus und Maus enden auf denselben Klang.","Höre auf das Wortende.","Maus"],
    [22,"Der Gnom legt eine Pflanze in einen dunklen Schrank. Was fehlt ihr für die Fotosynthese?",["Licht","Steine","Musik"],1,"Pflanzen brauchen Licht für die Fotosynthese.","Was fehlt im Schrank?","Licht"],
    [22,"Eine Biene besucht eine Blüte. Wie hilft sie der Pflanze bei der Fortpflanzung?",["Sie gießt sie","Sie trägt Pollen","Sie wärmt sie"],2,"Bienen können Pollen von Blüte zu Blüte tragen.","Was bleibt an der Biene hängen?","Sie trägt Pollen"],
    [23,"Der Gnom schreibt: „Ich sehe den mutigen ritter.“ Welches Wort muss großgeschrieben werden?",["sehe","mutigen","ritter"],3,"Ritter ist ein Nomen und wird großgeschrieben.","Welches Wort bezeichnet eine Person?","ritter"],
    [23,"Antibald streicht sein Schloss „green“ an. Welche Farbe hat das Schloss jetzt?",["grün","grau","gelb"],1,"Green bedeutet grün.","Green klingt ähnlich wie ein deutsches Farbwort.","grün"],
    [24,"Du schaust nach Süden. Günther ruft: Dreh dich nach links! Wohin schaust du dann?",["Westen","Osten","Norden"],2,"Links von Süden liegt Osten.","Stell dich auf eine Windrose.","Osten"],
    [24,"1 cm auf der Karte entspricht 100 m. Günthers Route ist auf der Karte 4 cm lang. Wie weit fliegt er?",["40 m","4000 m","400 m"],3,"4 × 100 = 400 m.","Multipliziere die Kartenlänge mit 100.","400 m"],
    [25,"Krümel behauptet, alle Muffins seien weg. Du findest zwei im Schrank. Welche Behauptung ist falsch?",["Alle sind weg","Zwei sind da","Er hat einen Hut"],1,"Wenn zwei da sind, können nicht alle weg sein.","Vergleiche die Aussage mit dem Fund.","Alle sind weg"],
    [25,"Beim Gänserennen kommt die Gans vor dem Fuchs an, der Fuchs vor dem Gnom. Wer erhält Silber?",["Gans","Fuchs","Gnom"],2,"Die Reihenfolge ist Gans, Fuchs, Gnom.","Ordne die drei Figuren.","Fuchs"],
    [26,"Der Gnom schreibt: „Im Wal_ ist es dunkel.“ Mit welchem Wort hörst du den fehlenden Buchstaben?",["Walfisch","Wälder","Welt"],2,"Wald wird zu Wälder. Dann hörst du das d deutlich.","Bilde die Mehrzahl.","Wälder"],
    [26,"Antibald schreibt: „der König trägt eine Krone.“ Welches Wort muss Antibald großschreiben?",["der","trägt","eine"],1,"Am Satzanfang schreibt man „Der“ mit großem D.","Wie beginnt jeder Satz?","der"],
    [27,"Der Gnom hat 100 Goldstücke. Er kauft 4 Schaufeln für je 18 Goldstücke. Wie viele bleiben ihm?",["72","28","82"],2,"4 × 18 = 72. 100 − 72 = 28.","Berechne zuerst den Preis aller vier Schaufeln.",28],
    [27,"Ein Schatz enthält 60 Münzen. Ein Viertel ist aus Silber. Wie viele Silbermünzen sind es?",["30","20","15"],3,"Ein Viertel von 60 ist 60 : 4 = 15.","Teile in vier gleich große Gruppen.",15],
    [28,"Die Gans findet 3 Beutel mit je 12 Kristallen. Die Hälfte ist blau. Wie viele sind blau?",["18","36","12"],1,"3 × 12 = 36. Die Hälfte ist 18.","Erst die Gesamtzahl, dann halbieren.",18],
    [28,"Ein rechteckiger Kristallgarten ist 6 m lang und 4 m breit. Wie viele Meter Zaun braucht er rundherum?",["24 m","20 m","10 m"],2,"6 + 4 + 6 + 4 = 20 m Umfang.","Addiere alle vier Seiten.","20 m"],
    [29,"Ein Gnom glaubt, Pilze brauchen Sonnenlicht wie Pflanzen. Was unterscheidet Pilze von grünen Pflanzen?",["Sie sind Tiere","Sie sind Steine","Keine Fotosynthese"],3,"Pilze betreiben keine Fotosynthese. Sie nehmen Nährstoffe auf.","Wie gewinnen grüne Pflanzen Energie?","Keine Fotosynthese"],
    [29,"Im Wald knabbert ein Pilz unsichtbar an einem toten Ast. Was geschieht nach und nach mit dem Holz?",["Es wird abgebaut","Es wird Gold","Es friert ein"],1,"Pilze können totes Holz abbauen und Nährstoffe freisetzen.","Denke an verrottendes Holz.","Es wird abgebaut"],
    [30,"Professor Murks sagt, ein kalter Deckel schwitzt über warmem Wasser. Woher kommen die Tropfen wirklich?",["Aus Metall","Aus Wasserdampf","Aus Salz"],2,"Wasserdampf kühlt ab und kondensiert zu Tropfen.","Was passiert beim Abkühlen?","Aus Wasserdampf"],
    [30,"Am Berg sprudelt eine Quelle. Woher kommt ihr Wasser ursprünglich?",["Aus dem Meer","Aus Regenwasser","Aus den Steinen"],2,"Regen versickert im Boden und tritt an der Quelle wieder heraus.","Wohin verschwindet Regen auf einer Wiese?","Aus Regenwasser"],
    # Zweite Ausbaustufe (Dezember 2026): je zwei weitere Aufgaben für Stätten,
    # die nur drei Antwortwahlaufgaben hatten.
    [3,"Zwei Pizzen werden in je 6 gleiche Stücke geschnitten. Vier Gnome teilen gerecht. Wie viele Stücke bekommt jeder?",["3","4","2"],1,"2 × 6 = 12 Stücke. 12 : 4 = 3.","Wie viele Stücke gibt es insgesamt?","3"],
    [3,"Antibald legt 30 Muffins auf Teller, auf jeden Teller genau 5. Wie viele Teller braucht er?",["5","6","25"],2,"30 : 5 = 6 Teller.","Wie oft passt 5 in 30?","6"],
    [11,"Ein Mehlsack wiegt 5 kg. Der Esel der Mühle trägt 6 Säcke. Wie viele Kilogramm trägt er?",["11","30","35"],2,"6 × 5 kg = 30 kg.","Wie viel wiegen 2 Säcke? Und dann 6?","30"],
    [11,"Für ein Brot braucht der Bäcker 500 g Mehl. Er hat 3 kg Mehl. Wie viele Brote kann er backen?",["6","3","15"],1,"3 kg = 3000 g. 3000 : 500 = 6 Brote.","1 kg = 1000 g. Wie viele 500-g-Portionen passen in 1 kg?","6"],
    [12,"Knacke das Zahlentor mit 7, 0, 3, 5, jede genau einmal. Welche ist die kleinste vierstellige Zahl?",["0357","3057","3075"],2,"Vorne darf keine 0 stehen. Die kleinste ist 3057.","Welche Ziffer darf nicht an erster Stelle stehen?","3057"],
    [12,"Der Türsteher rundet 1250 auf Tausender. Welcher Wert stimmt?",["1000","2000","1300"],1,"1250 liegt näher an 1000 als an 2000.","Liegt 1250 vor oder hinter der Mitte 1500?","1000"],
    [14,"Antibald füllt eine Glasflasche randvoll mit Wasser und legt sie ins Eisfach. Warum kann sie platzen?",["Eis dehnt sich aus","Eis ist heiß","Glas schmilzt"],1,"Wasser dehnt sich beim Gefrieren aus. Eis braucht mehr Platz.","Ist ein Eiswürfel größer als das Wasser, aus dem er entstand?","Eis dehnt sich aus"],
    [14,"Das Thermometer am Frostturm zeigt −3 °C. Es wird 5 Grad wärmer. Was zeigt es dann?",["8 °C","2 °C","−8 °C"],2,"Von −3 °C bis 0 °C sind es 3 Grad, dann noch 2 Grad: 2 °C.","Zähle zuerst bis 0 °C.","2 °C"],
    [15,"Wie lange braucht der Mond ungefähr, um einmal um die Erde zu kreisen?",["einen Tag","einen Monat","ein Jahr"],2,"Etwa einen Monat. Daher kommt sogar das Wort „Monat“.","Welches Wort für eine Zeitspanne klingt ähnlich wie Mond?","einen Monat"],
    [15,"Plötzlich wird es am Tag dunkel! Was schiebt sich bei einer Sonnenfinsternis vor die Sonne?",["eine Wolke","die Erde","der Mond"],3,"Der Mond steht dann genau zwischen Sonne und Erde.","Die Erde kann es nicht sein: Wir stehen ja auf ihr.","der Mond"],
    [16,"Der Glockentroll läutet um 1, 2, 3 und 4 Uhr jeweils so oft wie die Uhrzahl. Wie viele Schläge sind das?",["4","10","12"],2,"1 + 2 + 3 + 4 = 10 Schläge.","Schreibe für jede Uhrzeit die Zahl der Schläge auf.","10"],
    [16,"Der Gnom hängt 24 Glöckchen in Reihen zu je 6 auf. Wie viele Reihen werden es?",["6","18","4"],3,"24 : 6 = 4 Reihen.","Wie oft passt 6 in 24?","4"],
    [17,"Welches Wort hat genau zwei Silben?",["Ananas","Schnecke","Wurm"],2,"Schne-cke hat zwei Silben. A-na-nas hat drei, Wurm eine.","Sprich und klatsche jedes Wort.","Schnecke"],
    [17,"„Der Gnom ist schnell.“ Zu welcher Wortart gehört „schnell“?",["Nomen","Verb","Adjektiv"],3,"„schnell“ beschreibt, wie der Gnom ist. Es ist ein Adjektiv.","Frage: Wie ist der Gnom?","Adjektiv"],
    [18,"Der Troll stapelt 250 Steine, sein Bruder 175. Wie viele Steine sind es zusammen?",["325","425","415"],2,"250 + 100 = 350. 350 + 75 = 425.","Rechne erst 250 + 100, dann den Rest.","425"],
    [18,"Eine Steinmauer hat 8 Reihen mit je 25 Steinen. Wie viele Steine sind das?",["200","33","175"],1,"4 × 25 = 100, also 8 × 25 = 200.","Wie viel sind 4 × 25?","200"],
    [19,"Ein Spion tarnt sich als Mitglied der Wortfamilie „spielen“. Welches Wort ist der falsche Verwandte?",["Spielplatz","Spiegel","Mitspieler"],2,"Spiegel klingt ähnlich, hat aber nichts mit spielen zu tun.","Suche in jedem Wort den Wortstamm „spiel“.","Spiegel"],
    [19,"Ein Haus, zwei … Welche Mehrzahl stimmt?",["Häuser","Hause","Häuse"],1,"Haus – Häuser: aus au wird äu, dazu kommt -er.","Sage: In unserer Straße stehen viele …","Häuser"],
    [21,"Der Gnom plant für morgen. Welcher Satz steht in der Zukunft?",["Ich spiele.","Ich spielte.","Ich werde spielen."],3,"„werde … spielen“ zeigt, dass es erst noch passiert.","Welcher Satz passt zu „morgen“?","Ich werde spielen."],
    [21,"Antibald schreibt: „Wann kommt der Zug“. Welches Satzzeichen fehlt am Ende?",["Punkt","Fragezeichen","Komma"],2,"Der Satz ist eine Frage. Fragen enden mit einem Fragezeichen.","Beginnt der Satz mit einem Fragewort?","Fragezeichen"],
    [22,"In welchem Teil einer Pflanze stecken die Samen meistens?",["Wurzel","Frucht","Stängel"],2,"In Früchten wie Äpfeln oder Kirschen stecken die Samen.","Was findest du im Inneren eines Apfels?","Frucht"],
    [22,"Im Keller wächst eine Kartoffel mit langen, blassen Trieben. Welcher Mangel erklärt die blasse Farbe?",["Kein Licht","Zu viel Wasser","Zu warm"],1,"Ohne Licht bildet die Pflanze kaum grünen Farbstoff.","Was fehlt im Keller?","Kein Licht"],
    [26,"Antibald schreibt „Fogel“. Welcher Anfangsbuchstabe ist richtig?",["F","V","Ph"],2,"Vogel schreibt man mit V, obwohl man f hört. Wie Vater und viel.","Manche Wörter spricht man mit f, schreibt sie aber anders.","V"],
    [26,"Antibald schreibt „Kelte“ und meint das kalte Wetter. Wie schreibt man es richtig?",["Kälte","Kellte","Kelte"],1,"Kälte kommt von kalt: aus a wird ä.","Suche ein verwandtes Wort mit a.","Kälte"],
    [27,"Ein Zauberstab kostet 35 Silber, ein Hut 28 Silber. Der Gnom hat 60 Silber. Reicht das für beides?",["Ja, genau","Nein, 3 fehlen","Ja, 3 bleiben"],2,"35 + 28 = 63. Es fehlen 3 Silber.","Rechne zuerst den Gesamtpreis.","Nein, 3 fehlen"],
    [27,"Der Gnom spart jede Woche 8 Silber. Nach wie vielen Wochen hat er 56 Silber?",["6","7","8"],2,"7 × 8 = 56. Nach 7 Wochen.","Zähle in Achterschritten: 8, 16, 24 …","7"],
    [28,"Der Kristallboden ist 5 m lang und 3 m breit. Du pflasterst mit 1-m-Quadraten. Wie viele passen hinein?",["8","15","16"],2,"5 Platten je Reihe, 3 Reihen: 5 × 3 = 15.","Wie viele Platten passen in eine Reihe? Wie viele Reihen?","15"],
    [28,"Ein Kristall wächst jeden Tag um 3 mm. Heute ist er 20 mm lang. Wie lang ist er in 4 Tagen?",["32 mm","24 mm","27 mm"],1,"4 × 3 mm = 12 mm. 20 + 12 = 32 mm.","Wie viel wächst er in 4 Tagen zusammen?","32 mm"],
    [29,"Der Gnom findet im Wald einen Pilz, den er nicht kennt. Was soll er tun?",["Probieren","Stehen lassen","Roh essen"],2,"Viele Pilze sind giftig. Unbekannte Pilze nie essen, auch nicht probieren.","Wäre ein falscher Versuch gefährlich?","Stehen lassen"],
    [29,"Welches Tier lebt im Waldboden und frisst abgefallene Blätter?",["Regenwurm","Adler","Hai"],1,"Regenwürmer zersetzen Laub und lockern den Boden.","Welches Tier findest du beim Graben in feuchter Erde?","Regenwurm"],
    [10,"Ein Eimer fasst 5 Liter. Günther füllt ihn mit einer 500-ml-Kanne. Wie oft muss er die Kanne ausgießen?",["5","10","50"],2,"5 Liter = 5000 ml. 5000 : 500 = 10.","Wie viele 500-ml-Kannen ergeben einen Liter?","10"],
    [13,"Die Nachtwache beginnt um 21:30 Uhr und dauert 2 Stunden und 45 Minuten. Wann endet sie?",["23:75 Uhr","0:15 Uhr","23:15 Uhr"],2,"21:30 + 2 Stunden = 23:30. Noch 30 Minuten bis 0:00, dann 15: 0:15 Uhr.","Rechne zuerst die vollen Stunden.","0:15 Uhr"],
    [20,"Das Runentor zeigt Dreieck, Kreis, Kreis, Dreieck, Kreis, Kreis. Welche Form blinkt als Nächstes?",["Kreis","Dreieck","Quadrat"],2,"Das Muster wiederholt sich: Dreieck, Kreis, Kreis.","Suche den Teil, der sich wiederholt.","Dreieck"],
    [20,"Vier Figuren stehen an: Gans vorn, Fuchs direkt dahinter, Eule ganz hinten. An welcher Stelle steht der Gnom?",["Ganz vorne","An dritter Stelle","Ganz hinten"],2,"Gans, Fuchs, Gnom, Eule: Der Gnom steht an dritter Stelle.","Zeichne vier Plätze und trage ein, was sicher ist.","An dritter Stelle"],
    [30,"Der Gnom putzt Zähne. Antibald lässt den Hahn laufen. Warum ist es besser, ihn zuzudrehen?",["Wasser sparen","Hahn kühlen","Zahnpasta sparen"],1,"Sauberes Trinkwasser ist wertvoll. Laufen lassen verschwendet es.","Wohin fließt das Wasser sonst die ganze Zeit?","Wasser sparen"],
]

def expand(tasks, pools, ai_variants, site_tasks, question, wrap):
    # Extra-site alternates previously borrowed from other places. Keep existing
    # task IDs, but only local questions in pools.
    for site in range(11, 31):
        slot = site - 1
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
        tasks.append(question(wrap(prompt), options, correct, wrap(feedback), hint))
        pools[site-1].append(len(tasks))
        ai_variants[len(tasks)] = candidate
    assert len(seen) == len(RIDDLES) == 95
    assert all(len(pools[i]) >= 3 for i in range(30))
    assert all(len(set(pool)) == len(pool) for pool in pools)