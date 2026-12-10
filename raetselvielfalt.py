"""Ortsgebundene Rätsel für Geistreiche 2.0, Klasse 4.

Zwei zusätzliche, individuell verfasste Aufgaben pro Kartenort.
Redaktioneller Qualitätsstandard: RAETSELQUALITAET.md.
Antworten und Gegnervorschläge bleiben explizit getrennt von der Laufzeitprüfung.
"""
RIDDLES = [
    [1,"In 4 Kisten liegen je 8 Kronen. König Krümel hat 6 plattgesessen. Wie viele Kronen sind noch heil?",["26","32","38"],1,"4 × 8 = 32. 32 − 6 = 26 Kronen.","Zeichne vier Achtergruppen. Streiche danach sechs einzelne Kronen.",26],
    [1,"Beim Fest sitzen 42 Gnome an Tischen mit je 6 Plätzen. Wie viele Tische braucht der König?",["6","7","8"],2,"42 : 6 = 7 Tische.","Zähle in Sechserschritten, bis du bei 42 ankommst.",7],
    [2,"Antibald hat 96 Goldstücke. Ein Hut mit Hupe kostet ihn 38 Goldstücke. Wie viele bleiben ihm?",["48","68","58"],3,"96 − 40 + 2 = 58 Goldstücke.","Ziehe erst 40 ab. Weil der Hut etwas weniger kostet, korrigiere dann.",58],
    [2,"Drei Wachen haben je 7 Brokkoliköpfe. Ein Troll frisst 9 davon. Wie viele bleiben übrig?",["12","21","30"],1,"3 × 7 = 21. 21 − 9 = 12.","Rechne 7 + 7 + 7. Ziehe erst danach die gefressenen Köpfe ab.",12],
    [3,"Drei Gänse teilen 10 ganze Muffins. Jede bekommt gleich viele, möglichst viele. Wie viele bleiben übrig?",["4","1","3"],2,"3 × 3 = 9. Ein Muffin bleibt übrig.","Verteile reihum. Eine weitere Runde geht nur, wenn für alle genug da ist.",1],
    [3,"Eine Box fasst 6 Muffins. Du hast 26 Muffins. Wie viele Boxen kannst du vollständig füllen?",["5","3","4"],3,"4 × 6 = 24. Zwei bleiben übrig.","Bilde Sechsergruppen. Eine angebrochene Gruppe zählt nicht als volle Box.",4],
    [4,"Der Gnom schreibt: „Der Hun_ bellt.“ Mit welchem Wort hörst du den fehlenden Buchstaben deutlich?",["Hunde","Hut","Huhn"],1,"Hund wird zu Hunde. Dann hörst du das d.","Bilde die Mehrzahl: Der Endlaut wird vor einem e deutlicher.","Hunde"],
    [4,"Einlass: Karte und pünktlich. Gnom: Karte, pünktlich. Gans: Karte, zu spät. Fuchs: keine Karte. Wer darf rein?",["Gnom","Gans","Fuchs"],1,"Nur der Gnom hat eine Karte und kommt rechtzeitig.","Prüfe beide Einlassregeln für jede Figur.","Gnom"],
    [5,"Professor Murks baut eine Klingel. Welches Material kann den Stromkreis verbinden?",["Glas","Holz","Kupfer"],3,"Kupfer leitet Strom; Glas und trockenes Holz kaum.","Metalle leiten meist Strom. Holz und Glas sind keine Metalle.","Kupfer"],
    [5,"Die Runenmaschine zeigt 5, 10, 20, 40. Welche Zahl zeigt sie als Nächstes?",["80","45","60"],1,"Jede Zahl wird verdoppelt: 40 × 2 = 80.","Prüfe, ob die Zahlen jedes Mal mit demselben Faktor wachsen.",80],
    [6,"Der Gnom trägt einen Kochtopf als Krone: Morgen ... ich König! Welches Wort passt?",["war","bin","waren"],2,"Morgen bin ich König. Das Verb passt zu ich.","Setze die drei Formen nach „ich“. Welche passt zu etwas Zukünftigem?","bin"],
    [6,"Ein Geist sagt: „Die Gänse tanzt.“ Welche Verbform ist richtig?",["tanzt","tanze","tanzen"],3,"Die Gänse tanzen. Das Verb passt zur Mehrzahl.","Setze „sie“ vor jede Verbform und sprich die Sätze laut.","tanzen"],
    [7,"Antibald behauptet: Die Sonne ist ein Planet. Was ist sie wirklich?",["Ein Stern","Ein Mond","Ein Komet"],1,"Die Sonne ist ein Stern und leuchtet selbst.","Unterscheide Himmelskörper, die selbst leuchten, von solchen, die Licht spiegeln.","Ein Stern"],
    [7,"Günther schreit im luftleeren All. Sein Funkgerät ist aus. Warum hört Antibald keinen Schall von ihm?",["Zu leise","Keine Luft","Zu dunkel"],2,"Schall braucht einen Stoff wie Luft, um sich auszubreiten.","Ein Laut braucht Teilchen, die die Schwingung weitergeben.","Keine Luft"],
    [8,"Günther startet am Tor, geht 5 Felder vor und 2 zurück. Wie viele Felder ist er vom Tor weg?",["2","7","3"],3,"5 − 2 = 3 Felder.","Zeichne eine Zahlenlinie. Beginne bei 0 und gehe in beide Richtungen.",3],
    [8,"Günther geht 2 Schritte vor und 1 zurück. Das wiederholt er insgesamt 4-mal. Wie weit ist er vom Start weg?",["4","8","12"],1,"Pro Runde kommt er 1 Schritt voran. 4 × 1 = 4 Schritte.","Rechne den Weg nach einem Durchgang aus und wiederhole ihn viermal.",4],
    [9,"Zwei gleiche Blumen stehen im Licht. Nur eine wird gegossen. Was untersucht der Versuch?",["Licht","Wasser","Erde"],2,"Nur die Wassermenge unterscheidet sich. So prüft man ihren Einfluss.","Bei einem fairen Versuch ändert man nur eine Sache und hält den Rest gleich.","Wasser"],
    [9,"Ein Igel bestellt beim Gnom Abendessen. Welche Nahrung findet er in der Natur häufig?",["Gras","Steine","Insekten"],3,"Igel fressen unter anderem Käfer und andere Insekten.","Igel suchen nachts am Boden nach kleinen Tieren, nicht nach Pflanzen.","Insekten"],
    [10,"Der Gnom füllt 4 Flaschen mit je 250 ml. Wie viel Wasser ist das zusammen?",["1000 ml","750 ml","500 ml"],1,"4 × 250 = 1000 ml, also ein Liter.","Addiere erst zwei Flaschen. Verdopple diese Menge noch einmal.","1000 ml"],
    [10,"Günther verschüttet 300 ml aus einer vollen Literflasche. Wie viel bleibt?",["300 ml","700 ml","1300 ml"],2,"1000 − 300 = 700 ml.","Wandle den vollen Liter in 1000 ml um und ziehe die verlorene Menge ab.","700 ml"],
    [11,"Die Mühle füllt stündlich 8 Säcke mit Mehl. Nach 3 Stunden platzt ein Sack. Wie viele Säcke sind noch heil?",["24","25","23"],3,"8 × 3 − 1 = 23 Säcke.","Rechne drei Achtergruppen. Ziehe dann den kaputten Sack ab.",23],
    [11,"Wind treibt eine Mühle an. Was passiert bei Windstille, wenn es keinen anderen Antrieb gibt?",["Sie wird schneller","Sie bleibt stehen","Sie mahlt mehr"],2,"Ohne Wind fehlt der Antrieb für die Mühlenflügel.","Vergleiche die Bewegung der Flügel bei Wind und bei Windstille.","Sie bleibt stehen"],
    [12,"Das Zahlentor akzeptiert nur den kleinsten Code. Welcher der drei Codes öffnet das Tor?",["3050","2999","3005"],2,"2999 ist kleiner als 3000.","Vergleiche von links: zuerst Tausender, bei Gleichstand die nächste Ziffer.",2999],
    [12,"Der Türsteher will 346 auf Hunderter runden. Welcher Wert stimmt?",["400","350","300"],3,"346 liegt näher an 300 als an 400.","Markiere die beiden benachbarten Hunderter. Auf welcher Seite der Mitte liegt 346?",300],
    [13,"Die Wache wechselt von 12 bis 13 Uhr alle 15 Minuten, erstmals um 12:15. Wie oft wird gewechselt?",["4","3","6"],1,"12:15, 12:30, 12:45 und 13:00 Uhr: 4 Wechsel.","Schreibe alle Wechselzeiten ab 12:15 auf. Zähle bis einschließlich 13 Uhr.",4],
    [13,"Der Türtroll ist allergisch gegen ungerade Zahlen. Welche gerade Zahl öffnet das Tor?",["37","54","71"],2,"54 endet auf 4 und ist durch 2 teilbar.","Gerade Zahlen lassen sich ohne Rest in zwei gleich große Gruppen teilen.",54],
    [14,"Ein Thermometer zeigt 3 °C. Nachts sinkt die Temperatur um 5 Grad. Was zeigt es morgens?",["8 °C","−2 °C","−8 °C"],2,"3 − 5 = −2 °C. Drei Schritte bis null, zwei weiter nach unten.","Gehe fünf Schritte in Richtung kälter; gehe auch über null.","−2 °C"],
    [14,"Ein Gnom streut Salz auf Eis. Warum kann es dadurch bei leichtem Frost schmelzen?",["Gefrierpunkt sinkt","Salz macht Feuer","Eis wird Stein"],1,"Salz senkt den Gefrierpunkt von Wasser.","Salzwasser kann auch unter 0 °C noch flüssig sein. Was ändert sich dadurch?","Gefrierpunkt sinkt"],
    [15,"Gans Günther springt auf dem Mond. Was sorgt dafür, dass er wieder landet?",["Wind","Schwerkraft","Sonnenlicht"],2,"Auch der Mond hat Schwerkraft.","Auch ein Himmelskörper ohne Luft kann einen Gegenstand zu sich ziehen.","Schwerkraft"],
    [15,"Antibald sagt, der Mond ändert jede Nacht seine Form. Was ändert sich für uns tatsächlich?",["Sein Material","Seine Größe","Sichtbarer Teil"],3,"Wir sehen unterschiedlich viel von seiner beleuchteten Seite.","Halte eine Kugel vor eine Lampe. Ändere deinen Blickwinkel, nicht die Kugel.","Sichtbarer Teil"],
    [16,"Zwei Glocken läuten gerade zusammen. Eine läutet alle 2, die andere alle 3 Minuten. Wann wieder gemeinsam?",["6 min","5 min","3 min"],1,"2, 4, 6 und 3, 6. Beide nach 6 Minuten.","Schreibe beide Läutereihen nebeneinander. Suche die erste gleiche Zeit.","6 min"],
    [16,"Drei Glocken läuten je 4-mal. Danach läutet eine Glocke 2-mal. Wie viele Töne sind es insgesamt?",["12","14","16"],2,"3 × 4 + 2 = 14.","Zähle erst die drei Vierergruppen. Danach kommen zwei einzelne Töne dazu.",14],
    [17,"Der Troll klatscht beim Sprechen. Welches Wort hat drei Silben?",["Burg","Muffin","Tomate"],3,"To-ma-te hat drei Silben.","Sprich jedes Wort langsam. Klatsche einmal pro Sprechsilbe.","Tomate"],
    [17,"Ein Geist schreibt: Der Riese lacht laut. Welches Wort ist ein Verb?",["lacht","Riese","laut"],1,"Lacht ist die Verbform von lachen.","Setze „ich“ vor die Tunwörter in der Grundform: Welches kannst du verändern?","lacht"],
    [18,"Der Troll hat 120 Steine. Drei Gnome nehmen je 15 Steine weg. Wie viele bleiben dem Troll?",["45","75","105"],2,"3 × 15 = 45. 120 − 45 = 75.","Bilde drei Gruppen zu 15. Ziehe ihre Summe vom Vorrat ab.",75],
    [18,"Ein Drache verteilt 72 Kekse auf 8 gleich große Haufen. Wie viele Kekse liegen auf jedem Haufen?",["8","10","9"],3,"72 : 8 = 9.","Suche eine Zahl, die achtmal genommen genau 72 ergibt.",9],
    [19,"Der Gnom schreibt: ein Baum, viele ... Welche Mehrzahl passt?",["Bäume","Beume","Baumen"],1,"Baum wird zu Bäume. Au wird zu äu.","Sprich die Mehrzahl. Prüfe, wie sich au und die Endung verändern.","Bäume"],
    [19,"Der Gnom hat Zahnschmerzen. Welches verwandte Wort erklärt das ä in Zähne?",["Zeh","Zahn","Zange"],2,"Zahn hat ein a. In Zähne wird es zu ä.","Welches Wort bezeichnet nur einen der schmerzenden Körperteile?","Zahn"],
    [20,"Drei Truhen: rot, blau, grün. Rot und Grün sind leer. Genau eine enthält Gold. Welche öffnest du?",["Rot","Grün","Blau"],3,"Nur die blaue Truhe bleibt übrig.","Streiche die ausgeschlossenen Möglichkeiten. Prüfe, was übrig bleibt.","Blau"],
    [20,"Das Runenradio sendet 2, 4, 5, 10, 11. Zwei Rechenschritte wechseln sich ab. Was sendet es danach?",["22","12","21"],1,"Abwechselnd ×2 und +1. Nach +1 folgt ×2: 11 × 2 = 22.","Schreibe über jeden Pfeil die Rechenart. Wiederhole die beiden Arten.",22],
    [21,"Der Gnom flüstert: Die Gans singt. Welche Form passt zu zwei Gänsen?",["singt","singen","singe"],2,"Die Gänse singen. Das Verb steht in der Mehrzahl.","Teste die drei Verbformen nach „wir“. Nutze die Endung auch für „sie“.","singen"],
    [21,"Der Geist will ein Reimwort zu Haus. Was reimt sich?",["Hase","Hut","Maus"],3,"Haus und Maus enden auf denselben Klang.","Sprich die Wörter. Ab dem betonten Vokal muss der Klang übereinstimmen.","Maus"],
    [22,"Zwei gleich gegossene Pflanzen stehen am Fenster bzw. im Schrank. Was wird im Versuch verändert?",["Lichtmenge","Wassermenge","Topfgröße"],1,"Am Fenster bekommt die Pflanze mehr Licht. Die Wassermenge bleibt gleich.","Bei einem Versuch veränderst du eine Bedingung; suche den Unterschied.","Lichtmenge"],
    [22,"Eine Biene besucht eine Blüte. Wie hilft sie der Pflanze bei der Fortpflanzung?",["Sie gießt sie","Sie trägt Pollen","Sie wärmt sie"],2,"Bienen können Pollen von Blüte zu Blüte tragen.","Stell dir vor, die Biene berührt nacheinander zwei Blüten. Was kann mitreisen?","Sie trägt Pollen"],
    [23,"Der Gnom schreibt: „Ich sehe den mutigen ritter.“ Welches Wort muss großgeschrieben werden?",["sehe","mutigen","ritter"],3,"Ritter ist ein Nomen und wird großgeschrieben.","Setze einen Artikel vor jedes Wort. Welches bezeichnet jemanden?","ritter"],
    [23,"Antibald streicht sein Schloss „green“ an. Welche Farbe hat das Schloss jetzt?",["grün","grau","gelb"],1,"Green bedeutet grün.","Ordne die drei englischen Wörter gedanklich Farben zu; denke an grass.","grün"],
    [24,"Du schaust nach Süden. Günther ruft: Dreh dich nach links! Wohin schaust du dann?",["Westen","Osten","Norden"],2,"Links von Süden liegt Osten.","Zeichne eine Windrose. Schau nach unten und drehe dich von dort nach links.","Osten"],
    [24,"1 cm auf der Karte entspricht 100 m. Günthers Route ist auf der Karte 4 cm lang. Wie weit fliegt er?",["40 m","4000 m","400 m"],3,"4 × 100 = 400 m.","Lege vier Strecken von je 100 Metern hintereinander.","400 m"],
    [25,"Krümel sagt: In keiner der drei Kisten liegt ein Muffin. In Kiste B findest du zwei. Welche Aussage ist sicher richtig?",["A ist leer","Krümel irrt sich","C ist voll"],2,"Schon ein Fund widerlegt die Aussage über alle drei Kisten.","Für eine Behauptung über alle Kisten reicht ein einziges Gegenbeispiel.","Krümel irrt sich"],
    [25,"Beim Gänserennen kommt die Gans vor dem Fuchs an, der Fuchs vor dem Gnom. Wer erhält Silber?",["Gans","Fuchs","Gnom"],2,"Die Reihenfolge ist Gans, Fuchs, Gnom.","Zeichne drei Plätze. Trage erst die beiden Vergleichsregeln ein.","Fuchs"],
    [26,"Der Gnom schreibt: „Im Wal_ ist es dunkel.“ Mit welchem Wort hörst du den fehlenden Buchstaben?",["Walfisch","Wälder","Welt"],2,"Wald wird zu Wälder. Dann hörst du das d deutlich.","Verlängere das gesuchte Wort, damit der letzte Laut vor einem Vokal steht.","Wälder"],
    [26,"Antibald schreibt: „der König trägt eine Krone.“ Welches Wort muss Antibald großschreiben?",["der","trägt","eine"],1,"Am Satzanfang schreibt man „Der“ mit großem D.","Prüfe zuerst die Sonderregel für das allererste Wort eines Satzes.","der"],
    [27,"Der Gnom hat 100 Goldstücke. Er kauft 4 Schaufeln für je 18 Goldstücke. Wie viele bleiben ihm?",["72","28","82"],2,"4 × 18 = 72. 100 − 72 = 28.","Rechne 4 × 20 und ziehe viermal 2 ab. Vergleiche mit dem Geldvorrat.",28],
    [27,"Ein Schatz enthält 60 Münzen. Ein Viertel ist aus Silber. Wie viele Silbermünzen sind es?",["30","20","15"],3,"Ein Viertel von 60 ist 60 : 4 = 15.","Zeichne vier gleich große Felder und verteile die Münzen darauf.",15],
    [28,"Die Gans findet 3 Beutel mit je 12 Kristallen. Die Hälfte ist blau. Wie viele sind blau?",["18","36","12"],1,"3 × 12 = 36. Die Hälfte ist 18.","Rechne erst drei Zwölfergruppen, teile das Ergebnis in zwei gleiche Teile.",18],
    [28,"Ein rechteckiger Kristallgarten ist 6 m lang und 4 m breit. Wie viele Meter Zaun braucht er rundherum?",["24 m","20 m","10 m"],2,"6 + 4 + 6 + 4 = 20 m Umfang.","Zeichne das Rechteck und beschrifte auch die gegenüberliegenden Seiten.","20 m"],
    [29,"Ein Gnom glaubt, Pilze brauchen Sonnenlicht wie Pflanzen. Was unterscheidet Pilze von grünen Pflanzen?",["Sie sind Tiere","Sie sind Steine","Keine Fotosynthese"],3,"Pilze betreiben keine Fotosynthese. Sie nehmen Nährstoffe auf.","Vergleiche, wie eine grüne Pflanze Zucker bildet und wie ein Pilz Nahrung erhält.","Keine Fotosynthese"],
    [29,"Im Wald knabbert ein Pilz unsichtbar an einem toten Ast. Was geschieht nach und nach mit dem Holz?",["Es wird abgebaut","Es wird Gold","Es friert ein"],1,"Pilze können totes Holz abbauen und Nährstoffe freisetzen.","Denke daran, was mit einem morschen Ast nach längerer Zeit passiert.","Es wird abgebaut"],
    [30,"Professor Murks sagt, ein kalter Deckel schwitzt über warmem Wasser. Woher kommen die Tropfen wirklich?",["Aus Metall","Aus Wasserdampf","Aus Salz"],2,"Wasserdampf kühlt ab und kondensiert zu Tropfen.","Warme feuchte Luft kühlt am Deckel ab. Was kann aus unsichtbarem Gas werden?","Aus Wasserdampf"],
    [30,"Am Berg sprudelt eine Quelle. Woher kommt ihr Wasser ursprünglich?",["Aus dem Meer","Aus Regenwasser","Aus den Steinen"],2,"Regen versickert im Boden und tritt an der Quelle wieder heraus.","Verfolge Wasser vom Himmel durch den Boden bis zur Austrittsstelle.","Aus Regenwasser"],
    # Zweite Ausbaustufe (Dezember 2026): je zwei weitere Aufgaben für Stätten,
    # die nur drei Antwortwahlaufgaben hatten.
    [3,"Zwei Pizzen haben je 6 gleich große Stücke. Vier Gnome teilen gerecht. Wie viele Stücke bekommt jeder?",["3","4","2"],1,"2 × 6 = 12 Stücke. 12 : 4 = 3.","Berechne die Stückzahl beider Pizzen. Teile erst dann unter den Gnomen.","3"],
    [3,"Antibald legt 30 Muffins auf Teller, auf jeden Teller genau 5. Wie viele Teller braucht er?",["5","6","25"],2,"30 : 5 = 6 Teller.","Zähle in Fünferschritten. Jeder vollständige Fünfer braucht einen Teller.","6"],
    [11,"Ein Mehlsack wiegt 5 kg. Der Esel der Mühle trägt 6 Säcke. Wie viele Kilogramm trägt er?",["11","30","35"],2,"6 × 5 kg = 30 kg.","Stelle dir sechs gleich schwere Säcke vor. Addiere sechs Fünfer.","30"],
    [11,"Für ein Brot braucht der Bäcker 500 g Mehl. Er hat 3 kg Mehl. Wie viele Brote kann er backen?",["6","3","15"],1,"3 kg = 3000 g. 3000 : 500 = 6 Brote.","Ein Kilogramm sind 1000 g. In wie viele 500-g-Portionen passt ein Kilo?","6"],
    [12,"Knacke das Zahlentor mit 7, 0, 3, 5, jede genau einmal. Welche ist die kleinste vierstellige Zahl?",["0357","3057","3075"],2,"Vorne darf keine 0 stehen. Die kleinste ist 3057.","Die erste Ziffer darf nicht null sein. Sortiere den Rest aufsteigend.","3057"],
    [12,"Der Türsteher rundet 1250 auf Tausender. Welcher Wert stimmt?",["1000","2000","1300"],1,"1250 liegt näher an 1000 als an 2000.","Zeichne die Mitte 1500 zwischen den benachbarten Tausendern ein.","1000"],
    [14,"Antibald füllt eine Glasflasche randvoll mit Wasser und legt sie ins Eisfach. Warum kann sie platzen?",["Eis dehnt sich aus","Eis ist heiß","Glas schmilzt"],1,"Wasser dehnt sich beim Gefrieren aus. Eis braucht mehr Platz.","Stell dir vor, der Inhalt braucht beim Gefrieren mehr Platz als zuvor.","Eis dehnt sich aus"],
    [14,"Das Thermometer am Frostturm zeigt −3 °C. Es wird 5 Grad wärmer. Was zeigt es dann?",["8 °C","2 °C","−8 °C"],2,"Von −3 °C bis 0 °C sind es 3 Grad, dann noch 2 Grad: 2 °C.","Gehe auf dem Thermometer fünf Schritte in Richtung wärmer, auch über null.","2 °C"],
    [15,"Wie lange braucht der Mond ungefähr, um einmal um die Erde zu kreisen?",["einen Tag","einen Monat","ein Jahr"],2,"Etwa einen Monat. Daher kommt sogar das Wort „Monat“.","Die Mondphasen wiederholen sich ungefähr alle vier Wochen.","einen Monat"],
    [15,"Plötzlich wird es am Tag dunkel! Was schiebt sich bei einer Sonnenfinsternis vor die Sonne?",["eine Wolke","die Erde","der Mond"],3,"Der Mond steht dann genau zwischen Sonne und Erde.","Zeichne die drei Körper auf einer Linie. Welcher muss in der Mitte stehen?","der Mond"],
    [16,"Der Glockentroll läutet um 1, 2, 3 und 4 Uhr jeweils so oft wie die Uhrzahl. Wie viele Schläge sind das?",["4","10","12"],2,"1 + 2 + 3 + 4 = 10 Schläge.","Notiere die Schläge für jede Uhrzeit einzeln. Addiere sie dann.","10"],
    [16,"Der Gnom hängt 24 Glöckchen in Reihen zu je 6 auf. Wie viele Reihen werden es?",["6","18","4"],3,"24 : 6 = 4 Reihen.","Teile die Glöckchen in vollständige Sechsergruppen.","4"],
    [17,"Welches Wort hat genau zwei Silben?",["Ananas","Schnecke","Wurm"],2,"Schne-cke hat zwei Silben. A-na-nas hat drei, Wurm eine.","Klatsche bei jeder Sprechsilbe. Zähle für jedes Wort getrennt.","Schnecke"],
    [17,"„Der Gnom ist schnell.“ Zu welcher Wortart gehört „schnell“?",["Nomen","Verb","Adjektiv"],3,"„schnell“ beschreibt, wie der Gnom ist. Es ist ein Adjektiv.","Das Wort beantwortet die Frage, wie jemand ist, nicht was jemand tut.","Adjektiv"],
    [18,"Der Troll stapelt 250 Steine, sein Bruder 175. Wie viele Steine sind es zusammen?",["325","425","415"],2,"250 + 100 = 350. 350 + 75 = 425.","Zerlege 175 in 100, 70 und 5 und addiere nacheinander.","425"],
    [18,"Eine Steinmauer hat 8 Reihen mit je 25 Steinen. Wie viele Steine sind das?",["200","33","175"],1,"4 × 25 = 100, also 8 × 25 = 200.","Vier Reihen bilden einen Hunderter. Verdopple die Anzahl der Reihen.","200"],
    [19,"Ein Spion tarnt sich als Mitglied der Wortfamilie „spielen“. Welches Wort ist der falsche Verwandte?",["Spielplatz","Spiegel","Mitspieler"],2,"Spiegel klingt ähnlich, hat aber nichts mit spielen zu tun.","Vergleiche Bedeutung und Wortstamm, nicht nur den ähnlichen Klang.","Spiegel"],
    [19,"Ein Haus, zwei … Welche Mehrzahl stimmt?",["Häuser","Hause","Häuse"],1,"Haus – Häuser: aus au wird äu, dazu kommt -er.","Sprich den Satz „Hier stehen viele ...“. Achte auch auf die Wortendung.","Häuser"],
    [21,"Der Gnom plant für morgen. Welcher Satz steht in der Zukunft?",["Ich spiele.","Ich spielte.","Ich werde spielen."],3,"„werde … spielen“ zeigt, dass es erst noch passiert.","Suche die Form, die mit einer Form von werden eine spätere Handlung ausdrückt.","Ich werde spielen."],
    [21,"Antibald schreibt: „Wann kommt der Zug“. Welches Satzzeichen fehlt am Ende?",["Punkt","Fragezeichen","Komma"],2,"Der Satz ist eine Frage. Fragen enden mit einem Fragezeichen.","Lies den Satz mit fragender Stimme. Welches Zeichen markiert eine Frage?","Fragezeichen"],
    [22, "Ein Apfel wird aufgeschnitten. In welchem Teil der Pflanze liegen seine Kerne?", ["Wurzel", "Frucht", "Stängel"], 2, "Die Kerne sind Samen. Sie liegen im Apfel, also in der Frucht.", "Denke daran, welcher Pflanzenteil aus der Blüte entsteht und später geerntet wird.", "Frucht"],
    [22,"Im Keller wächst eine Kartoffel mit langen, blassen Trieben. Welcher Mangel erklärt die blasse Farbe?",["Kein Licht","Zu viel Wasser","Zu warm"],1,"Ohne Licht bildet die Pflanze kaum grünen Farbstoff.","Blätter bilden bei Beleuchtung grünen Farbstoff. Vergleiche Keller und Fenster.","Kein Licht"],
    [26,"Antibald schreibt „Fogel“. Welcher Anfangsbuchstabe ist richtig?",["F","V","Ph"],2,"Vogel schreibt man mit V, obwohl man f hört. Wie Vater und viel.","Sprich das Wort. Manche Wörter mit f-Laut beginnen wie Vater oder viel.","V"],
    [26,"Antibald schreibt „Kelte“ und meint das kalte Wetter. Wie schreibt man es richtig?",["Kälte","Kellte","Kelte"],1,"Kälte kommt von kalt: aus a wird ä.","Suche das Grundwort kalt. Achte beim abgeleiteten Nomen auf den Umlaut.","Kälte"],
    [27,"Ein Zauberstab kostet 35 Silber, ein Hut 28 Silber. Der Gnom hat 60 Silber. Reicht das für beides?",["Ja, genau","Nein, 3 fehlen","Ja, 3 bleiben"],2,"35 + 28 = 63. Es fehlen 3 Silber.","Addiere die beiden Preise und vergleiche die Summe mit dem Vorrat.","Nein, 3 fehlen"],
    [27,"Der Gnom spart jede Woche 8 Silber. Nach wie vielen Wochen hat er 56 Silber?",["6","7","8"],2,"7 × 8 = 56. Nach 7 Wochen.","Notiere pro Woche acht weitere Münzen, bis du beim Ziel bist.","7"],
    [28,"Der Kristallboden ist 5 m lang und 3 m breit. Du pflasterst mit 1-m-Quadraten. Wie viele passen hinein?",["8","15","16"],2,"5 Platten je Reihe, 3 Reihen: 5 × 3 = 15.","Skizziere fünf Spalten und drei Reihen gleich großer Platten. Zähle alle.","15"],
    [28,"Ein Kristall wächst jeden Tag um 3 mm. Heute ist er 20 mm lang. Wie lang ist er in 4 Tagen?",["32 mm","24 mm","27 mm"],1,"4 × 3 mm = 12 mm. 20 + 12 = 32 mm.","Rechne zuerst den Zuwachs der vier Tage, dann addiere die heutige Länge.","32 mm"],
    [29,"Der Gnom findet im Wald einen Pilz, den er nicht kennt. Was soll er tun?",["Probieren","Stehen lassen","Roh essen"],2,"Viele Pilze sind giftig. Unbekannte Pilze nie essen, auch nicht probieren.","Du kannst giftige und essbare Pilze ohne sichere Bestimmung nicht unterscheiden.","Stehen lassen"],
    [29,"Welches Tier lebt im Waldboden und frisst abgefallene Blätter?",["Regenwurm","Adler","Hai"],1,"Regenwürmer zersetzen Laub und lockern den Boden.","Suche ein Tier, das im feuchten Boden Gänge gräbt und Pflanzenreste frisst.","Regenwurm"],
    [10,"Ein Eimer fasst 5 Liter. Günther füllt ihn mit einer 500-ml-Kanne. Wie oft muss er die Kanne ausgießen?",["5","10","50"],2,"5 Liter = 5000 ml. 5000 : 500 = 10.","Zwei halbe Liter ergeben einen Liter. Wiederhole das für fünf Liter.","10"],
    [13, "Die Nachtwache beginnt um 21:30 Uhr und dauert 2 Stunden 45 Minuten. Wann endet sie?", ["23:45 Uhr", "0:15 Uhr", "0:45 Uhr"], 2, "21:30 + 2 h = 23:30. Nach weiteren 45 min ist es 0:15 Uhr.", "Rechne erst die Stunden hinzu. Gehe mit den Minuten bis Mitternacht und dann weiter.", "0:15 Uhr"],
    [20,"Das Runentor zeigt Dreieck, Kreis, Kreis, Dreieck, Kreis, Kreis. Welche Form blinkt als Nächstes?",["Kreis","Dreieck","Quadrat"],2,"Das Muster wiederholt sich: Dreieck, Kreis, Kreis.","Markiere den kleinsten Block, der sich immer wiederholt. Beginne ihn erneut.","Dreieck"],
    [20,"Vier Figuren stehen an: Gans vorn, Fuchs direkt dahinter, Eule ganz hinten. An welcher Stelle steht der Gnom?",["Ganz vorne","An dritter Stelle","Ganz hinten"],2,"Gans, Fuchs, Gnom, Eule: Der Gnom steht an dritter Stelle.","Zeichne vier Plätze und trage alle ausdrücklich genannten Positionen ein.","An dritter Stelle"],
    [30,"Der Hahn läuft 2 Minuten mit 5 Litern pro Minute. Wie viel Wasser spart man, wenn man ihn zudreht?",["2 Liter","7 Liter","10 Liter"],3,"2 × 5 Liter = 10 Liter. Zudrehen spart diese Menge.","Rechne zwei gleich große Fünf-Liter-Mengen zusammen.","10 Liter"],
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