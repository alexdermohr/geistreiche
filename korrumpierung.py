"""Korrumpierung 2.0: zwei zusätzliche Reparaturen je Lernstätte.
Nur Build-Zeit-Daten; die native Karten- und Logical-Regie bleibt maßgeblich.
"""
from logicals import validate

REPAIR_LOGICALS = [
    {"site":3,"title":"Die vertauschten Muffinpakete","labels":["6","12","18"],"slots":["Paket A","Paket B","Paket C"],"clues":[["A und B enthalten zusammen 24 Muffins.","at",2,3],["A hat nicht die größte Menge.","not_at",3,1]]},
    {"site":4,"title":"Antibalds verdrehte Bücher","labels":["Atlas","Lexikon","Märchen"],"slots":["Karten","Wörter","Fantasie"],"clues":[["Wo findest du den Weg in eine fremde Stadt?","at",1,1],["Wo schlägst du ein unbekanntes Wort nach?","at",2,2],["Wo findest du eine erfundene Geschichte?","at",3,3]]},
    {"site":5,"title":"Das Runen-Fließband","labels":["Glühen","Hämmern","Kühlen","Verpacken"],"slots":["1","2","3","4"],"clues":[["Verpacken geht erst nach dem Abkühlen.","before",3,4],['Hämmern folgt direkt auf das Glühen.',"right",2,1],['Kühlen folgt direkt auf das Hämmern.',"right",3,2]]},
    {"site":6,"title":"Wortfamilien im Mixer","labels":["Fahrer","Spieler","Bäcker"],"slots":["fahr","back","spiel"],"clues":[["Suche das Wort zu einer Fahrt.","at",1,1],["Wer macht Brot aus Mehl?","at",3,2],["Suche das Wort zu einem Spiel.","at",2,3]]},
    {"site":7,"title":"Kosmische Verwechslung","labels":["Sonne","Erde","Mond"],"slots":["Stern","Planet","Begleiter"],"clues":[["Welcher Körper leuchtet selbst?","at",1,1],["Welcher Körper trägt Städte und Meere?","at",2,2],["Welcher Körper umkreist unseren Planeten?","at",3,3]]},
    {"site":8,"title":"Günthers Lieferzettel","labels":["Packen","Fliegen","Abgeben","Prüfen"],"slots":["1","2","3","4"],"clues":[["Prüfen kommt vor dem Packen.","before",4,1],["Fliegen folgt direkt auf Packen.","right",2,1],["Abgeben folgt direkt auf Fliegen.","right",3,2]]},
    {"site":9,"title":"Eimer statt Sonnenhut","labels":["Beides","Nur Licht","Nur Wasser"],"slots":["Topf A","Topf B","Topf C"],"clues":[["A und B stehen hell; C steht unter einem Eimer.","at",3,3],["A und C werden gegossen, B bleibt trocken.","at",2,2]]},
    {"site":10,"title":"Falsche Tanketiketten","labels":["500 ml","1000 ml","2000 ml"],"slots":["½ Liter","2 Liter","1 Liter"],"clues":[["Halbiere die Milliliterzahl eines Liters.","at",1,1],["Verdopple die Milliliterzahl eines Liters.","at",3,2],["Wie viele Milliliter bilden einen Liter?","at",2,3]]},
    {"site":11,"title":"Die Mühle schläft zu lang","labels":["Mahlen","Liefern","Abwiegen"],"slots":["8 Uhr","9 Uhr","10 Uhr"],"clues":[["Abwiegen beginnt um 8 Uhr.","at",3,1],["Liefern kommt nach dem Mahlen.","before",1,2]]},
    {"site":12,"title":"Antibalds Zahlensalat","labels":["0","2","4","7"],"slots":["Tausender","Hunderter","Zehner","Einer"],"clues":[["Die Zahl liegt zwischen 2000 und 3000.","at",2,1],["Die Einerziffer ist ungerade.","at",4,4],["Die Zehnerziffer ist größer als die Hunderterziffer.","before",1,3]]},
    {"site":13,"title":"Die verdrehte Windrose","labels":["Nord","Ost","Süd","West"],"slots":["Oben","Rechts","Unten","Links"],"clues":[["Auf dieser gedrehten Karte zeigt Norden nach rechts.","at",1,2],["Die Sonne geht auf dieser Karte unten auf.","at",2,3],["Westen ist die Gegenrichtung zu Osten.","at",4,1]]},
    {"site":14,"title":"Eis im Kochtopf","labels":["Eis","Wasser","Dampf"],"slots":["Fest","Flüssig","Gasförmig"],"clues":[["Was hat eine feste Form im Gefrierfach?","at",1,1],["Was nimmt die Form eines Glases an?","at",2,2],["Was verteilt sich unsichtbar in der Luft?","at",3,3]]},
    {"site":15,"title":"Die falschen Mondschilder","labels":["Neumond","Vollmond","Halbmond"],"slots":["A","B","C"],"clues":[["A: Der Mond steht am Himmel nahe bei der Sonne.","at",1,1],['B: Wir sehen Sonne und Mond in 90 Grad Abstand.',"at",3,2],["C: Der Mond geht etwa bei Sonnenuntergang auf.","at",2,3]]},
    {"site":16,"title":"Das verstimmte Glockenfest","labels":["Kling","Klong","Dong","Pause"],"slots":["1","2","3","4"],"clues":[["Die Pause kommt ganz zuletzt.","at",4,4],["Klong folgt direkt auf Kling.","right",2,1],["Dong folgt direkt auf Klong.","right",3,2]]},
    {"site":17,"title":"Rote Frucht aus drei Silben","labels":["To","ma","te"],"slots":["1","2","3"],"clues":[["Bilde den Namen einer roten Frucht im Garten.","at",1,1],["Sprich das ganze Wort. Höre auf die Mittelsilbe.","at",2,2],["Welche Silbe hörst du am Ende des Wortes?","at",3,3]]},
    {"site":18,"title":"Der falsche Rechenweg","labels":["84","54","55"],"slots":["Start","Minus 30","Plus 1"],"clues":[["84 Steine liegen am Fels. Nimm 29 weg.","at",1,1],["Rechne erst mit dem benachbarten Zehner.","at",2,2],["Korrigiere das Ergebnis um einen Stein.","at",3,3]]},
    {"site":19,"title":"Verlängerungswerkstatt","labels":["Hunde","Räder","Berge"],"slots":["Hund","Rad","Berg"],"clues":[["Bilde die Mehrzahl: ein Hund, viele ...","at",1,1],["Bilde die Mehrzahl: ein Rad, viele ...","at",2,2],["Bilde die Mehrzahl: ein Berg, viele ...","at",3,3]]},
    {"site":20,"title":"Antibalds Geheimcode","labels":["6","12","24","48"],"slots":["1","2","3","4"],"clues":[["Vorbild: 5, 10, 20, 40. Gleiche Regel von 1 zu 2.","double",2,1],["Die Regel gilt auch von Feld 2 zu Feld 3.","double",3,2],["Und von Feld 3 zu Feld 4.","double",4,3]]},
    {"site":21,"title":"Reime aus der Tonne","labels":["Maus","Tisch","Nacht"],"slots":["Haus","Fisch","Macht"],"clues":[["Finde einen passenden Reim auf Haus.","at",1,1],["Finde einen passenden Reim auf Fisch.","at",2,2],["Finde einen passenden Reim auf Macht.","at",3,3]]},
    {"site":22,"title":"Pflanzenbauplan verkehrt","labels":["Wasser","Licht","Transport"],"slots":["Wurzel","Blatt","Stängel"],"clues":[["Was nimmt die Wurzel aus feuchter Erde auf?","at",1,1],["Was fängt das grüne Blatt oberirdisch ein?","at",2,2],["Welche Aufgabe hat der Stängel für das Wasser?","at",3,3]]},
    {"site":23,"title":"Englische Wegweiser","labels":["left","right","straight"],"slots":["1","2","3"],"clues":[["Go straight first.","at",3,1],["Do not turn right last.","not_at",2,3]]},
    {"site":24,"title":"Günthers falsche Route","labels":["Osten","Süden","Westen"],"slots":["1","2","3"],"clues":[["Starte in Richtung Sonnenaufgang.","at",1,1],["Drehe dich danach nach rechts und gehe weiter.","right",2,1],["Drehe dich nochmals nach rechts und gehe weiter.","right",3,2]]},
    {"site":25,"title":"Drei Helfer im Dunkeln","labels":["Schlüssel","Karte","Lampe"],"slots":["Gans","Gnom","Fuchs"],"clues":[["Die Gans kann den Weg nicht beleuchten.","not_at",3,1],["Der Fuchs kann den Weg auf Papier zeigen.","at",2,3],["Der Gnom kann die Tür nicht aufschließen.","not_at",1,2]]},
    {"site":26,"title":"Satzmaschine in Einzelteilen","labels":["Heute","trägt","die Gans","den Hut"],"slots":["1","2","3","4"],"clues":[["Beginne den Satz mit dem Zeitpunkt.","at",1,1],['Das Verb (Was tut die Gans?) steht an zweiter Stelle.',"at",2,2],['Wer etwas tut, steht vor dem, was getragen wird.',"before",3,4]]},
    {"site":27,"title":"Die goldenen Preisschilder","labels":["3 Gold","5 Gold","2 Gold"],"slots":["Brot","Käse","Apfel"],"clues":[["Brot und Apfel kosten zusammen 5 Gold.","at",2,2],["Brot kostet eine ungerade Zahl Gold.","not_at",3,1]]},
    {"site":28,"title":"Die falschen Zaunlängen","labels":["26 m","16 m","14 m"],"slots":["1 × 12 m","2 × 6 m","3 × 4 m"],"clues":[["Gleiche Fläche: Berechne den Zaun für 1 × 12 m.","at",1,1],["Berechne den Zaun für das Beet 2 × 6 m.","at",2,2],["Berechne den Zaun für das Beet 3 × 4 m.","at",3,3]]},
    {"site":29,"title":"Der Pilz im falschen Verein","labels":["Pilz","Frosch","Eiche"],"slots":["Pilzreich","Tierreich","Pflanzen"],"clues":[["Wer zersetzt zum Beispiel totes Holz?","at",1,1],["Wer jagt kleine Insekten?","at",2,2],["Wer bildet mit Licht Zucker in seinen Blättern?","at",3,3]]},
    {"site":30,"title":"Pfützenrennen","labels":["A","B","C"],"slots":["Schnell","Mittel","Langsam"],"clues":[['Gleiche Pfützen: A und B warm, C kalt. Zuletzt trocken?',"at",3,3],["Nur A hat Wind. Welche trocknet zuerst?","at",1,1]]},
]
REPAIR_QUIZZES = [
    [3,"Antibald hat 11 Muffins.|Er füllt 3 Boxen mit je 3 Muffins.|Wie viele Muffins bleiben übrig?",["3","2","4"],2,"11 = 3 × 3 + 2. Drei volle Boxen, zwei Muffins übrig.","Lege drei Dreiergruppen. Zähle, wie viele von den elf nicht in die Gruppen passen."],
    [4,"Antibald schreibt: Heute hustet der troll.|Welches Wort muss großgeschrieben werden?",["der","troll","hustet"],2,"Troll ist ein Nomen: der Troll.","Setze der, die oder das vor die Wörter. Welches bezeichnet ein Wesen?"],
    [5,"Die Runenmaschine soll immer verdoppeln.|Sie zeigt 3, 6, 12, 25, 48.|Welche Zahl ersetzt die falsche Rune?",["24","26","30"],1,"12 × 2 = 24; 24 × 2 = 48.","Prüfe für jede Zahl, ob sie genau doppelt so groß ist wie die davor."],
    [6,"Auf Antibalds Schild steht „Want“.|Gemeint ist eine Seite des Schlosszimmers.|Wie reparierst du das Schild?",["Wante","Wand","Wandt"],2,"Wand – Wände: In der Mehrzahl hörst du das d.","Verlängere das Wort in der Mehrzahl. Höre auf den Laut vor der Endung."],
    [7,"Antibald verwechselt Tag und Jahr.|Um welchen Himmelskörper kreist die Erde|einmal im Jahr?",["Um den Mond","Um die Sonne","Um den Nordpol"],2,"Die Erde umrundet die Sonne in etwa einem Jahr.",'Zeichne den Stern, der uns Licht spendet. Zeichne den Weg der Erde darum herum.'],
    [8,"Die Gans geht 3 Schritte vor und 1 zurück.|Das macht sie insgesamt viermal.|Wie weit ist sie dann vom Start entfernt?",["8","12","16"],1,"Je Runde 2 Schritte voran, also 4 × 2 = 8.","Berechne zuerst, wie viele Schritte dich ein Durchgang voranbringt."],
    [9,"Zwei Pflanzen: Nur B bekommt Dünger.|A steht im Licht, B im Dunkeln.|Was muss für einen fairen Test gleich sein?",["Düngermenge","Licht","Ergebnis"],2,"Das Licht muss gleich sein; nur der Dünger variiert.","Nur der Dünger soll sich unterscheiden. Was muss dann gleich bleiben?"],
    [10,"Ein Tank enthält 1 Liter und 250 ml.|Antibald schreibt 1025 ml aufs Schild.|Welcher Wert stimmt?",["1025 ml","125 ml","1250 ml"],3,"1000 + 250 = 1250 ml.","Ein Liter entspricht 1000 ml. Addiere erst nach dem Umwandeln."],
    [11,"Die Mühle startet um 8:40 Uhr.|Sie mahlt 35 Minuten. Antibald schreibt 9:05.|Wann ist sie wirklich fertig?",["9:15 Uhr","9:05 Uhr","9:25 Uhr"],1,"20 Minuten bis 9 Uhr, dann noch 15.","Gehe auf einer Uhr bis zur vollen Stunde. Wie viele Minuten bleiben danach?"],
    [12,"Antibald verlangt die größte Zahl aus|2, 6 und 4. Jede Ziffer genau einmal.|Er schreibt 462. Repariere den Code.",["624","642","246"],2,"6 Hunderter, 4 Zehner, 2 Einer: 642.","Vergleiche von links: Die größte Ziffer gehört auf die Hunderterstelle."],
    [13,"Wachwechsel um 22 Uhr, dann alle 3 Stunden.|Antibald behauptet, als Nächstes sei 25 Uhr.|Wann ist der nächste Wechsel wirklich?",["0 Uhr","2 Uhr","1 Uhr"],3,"22 + 2 = 24 Uhr, eine Stunde später ist 1 Uhr.","Nach Mitternacht beginnt die Stundenanzeige wieder bei null."],
    [14,"Antibald will Wasser einfrieren.|Die Kühltruhe steht auf +5 °C.|Welche Einstellung lässt reines Wasser gefrieren?",["−5 °C","+10 °C","+20 °C"],1,"Unter 0 °C kann Wasser gefrieren.","Markiere den Gefrierpunkt 0 °C. Welche Einstellung liegt darunter?"],
    [15,"Antibald malt den Mond jede Nacht größer.|Warum ändert sich seine sichtbare Form?",["Er wächst","Beleuchtung","Er schmilzt"],2,"Wir sehen unterschiedlich viel der beleuchteten Mondseite.",'Stell dir eine beleuchtete Kugel vor. Schau von verschiedenen Seiten auf die helle Hälfte.'],
    [16,"Zwei Glocken läuten gerade gleichzeitig.|Eine läutet alle 4, die andere alle 6 Minuten.|Wann läuten sie erstmals wieder gleichzeitig?",["8 min","10 min","12 min"],3,"4, 8, 12 und 6, 12: zuerst nach 12 Minuten.","Schreibe die beiden Läutereihen nebeneinander. Suche die erste gemeinsame Zeit."],
    [17,"Antibald klatscht bei „Rakete“ nur einmal.|Wie viele Silben hat dieses Wort?",["3","2","4"],1,"Ra-ke-te hat drei Silben.","Sprich das Wort langsam und klatsche pro Sprechsilbe einmal."],
    [18,"Antibald berechnet 7 × 8 als 48.|Welche Rechnung hilft dir, den Fehler zu finden?",["6 × 8 + 8 = 56","7 + 8 = 15","8 × 8 = 48"],1,"Sechs Achter plus ein weiterer Achter: 56.","Zerlege sieben Achtergruppen in sechs Achtergruppen und eine weitere."],
    [19,'Antibald schreibt Kint. Welches|verwandte Wort macht den letzten Laut|besser hörbar?',["Kinn","Kinder","Kino"],2,"Kind – Kinder: Das d wird hörbar.",'Sag: ein Kind, viele ... . Höre auf den Laut vor er.'],
    [20,"Eine Kiste ist rot, eine blau, eine grün.|Käse ist nicht in Rot. Grün enthält nichts.|In welcher Kiste ist der Käse?",["Grün","Rot","Blau"],3,"Rot und Grün scheiden aus, also bleibt Blau.","Streiche die beiden ausgeschlossenen Kisten. Prüfe, welche noch möglich ist."],
    [21,"Antibald dichtet: „Der Troll ist fein,|er schläft auf einem Tisch.“|Welches Wort reimt sich auf fein?",["Stein","Buch","Baum"],1,"Fein und Stein haben denselben Endklang.",'Sprich fein und jedes Antwortwort laut. Welches klingt am Ende gleich?'],
    [22,"Antibald schneidet alle Wurzeln ab.|Welche Aufgabe kann die Pflanze nun|besonders schlecht erfüllen?",["Licht aufnehmen","Wasser aufnehmen","Blätter färben"],2,"Wurzeln nehmen Wasser auf und geben Halt.","Vergleiche eine Pflanze mit Wurzeln und eine ohne: Was gelangt aus der Erde hinein?"],
    [23,"Auf der Brücke steht „Turn right“.|Antibald malt einen Pfeil nach links.|Welche Richtung passt wirklich?",["Geradeaus","Links","Rechts"],3,"Right bedeutet rechts.","Left beginnt wie links mit L. Right ist die Gegenrichtung."],
    [24,"Günthers Karte: 1 cm entspricht 200 m.|Antibald schreibt bei 3 cm: 60 m.|Wie lang ist der Weg wirklich?",["600 m","60 m","6000 m"],1,"3 × 200 m = 600 m.",'Jeder Zentimeter der Karte steht für 200 m in Wirklichkeit. Rechne drei solche Strecken.'],
    [25,"Die Eule hat den Schlüssel. Der Gnom kennt das|Passwort. Zum Öffnen braucht man beides.|Was müssen die beiden tun?",["Eule öffnet allein","Gnom öffnet allein","Zusammenarbeiten"],3,"Nur gemeinsam haben sie beide benötigten Dinge.","Prüfe für beide Figuren, ob sie beide Bedingungen allein erfüllen."],
    [26,"Antibald schreibt: „Die Trolle rennt.“|Wie muss das Verb bei mehreren Trollen lauten?",["rennt","renne","rennen"],3,"Die Trolle rennen. Das Verb passt zur Mehrzahl.","Setze „sie“ vor die Verbformen. Sprich die drei Varianten."],
    [27,"Antibald kauft 4 Stück Käse für je 6 Gold.|Er rechnet mit 30 Gold als Gesamtpreis.|Wie viel muss er wirklich bezahlen?",["24 Gold","30 Gold","10 Gold"],1,"4 × 6 = 24 Gold.","Vier gleiche Gruppen: Addiere sechs Münzen pro Gruppe."],
    [28,"Ein rechteckiger Garten ist 6 m lang|und 4 m breit. Antibald schreibt: 24 m Zaun.|Wie lang ist der Zaun rundherum?",["24 m","20 m","10 m"],2,"6 + 4 + 6 + 4 = 20 m Umfang.","Fahre mit dem Finger einmal um das Rechteck und addiere die Seitenlängen."],
    [29,"Zwei Pilze wachsen auf altem Holz,|ein junger Baum daneben. Woher beziehen|die Pilze ihre Nährstoffe?",["Aus Licht","Aus reinem Wasser","Aus altem Holz"],3,'Pilze bauen totes Holz ab und nehmen daraus Nährstoffe auf.',"Pilze gewinnen ihre Nahrung nicht aus Licht. Was umgibt sie hier?"],
    [30,"Antibald behauptet: Wolken sind nur Gas.|Woraus bestehen sichtbare Wolken vor allem?",["Tröpfchen oder Eis","Rauch","Sand"],1,"Wolken bestehen aus kleinen Wassertröpfchen oder Eiskristallen.","Wasserdampf ist unsichtbar. Was entsteht, wenn feuchte Luft abkühlt?"],
]

def validate_catalog():
    sites = set(range(3,31))
    assert len(REPAIR_LOGICALS) == len(REPAIR_QUIZZES) == 28
    assert {p["site"] for p in REPAIR_LOGICALS} == sites
    assert {r[0] for r in REPAIR_QUIZZES} == sites
    assert len({p["title"] for p in REPAIR_LOGICALS}) == 28
    for p in REPAIR_LOGICALS:
        validate(p)
        assert all(len(s)<=11 for s in p["labels"]+p["slots"])
        assert all(len(c[0])<=55 for c in p["clues"])
    # Regression: 11 Muffins abzüglich 3 volle Dreierboxen ergibt Rest 2.
    muffin = next(r for r in REPAIR_QUIZZES if r[0] == 3)
    assert muffin[2][muffin[3]-1] == str(11 - 3 * 3)
    for site,prompt,options,correct,feedback,hint in REPAIR_QUIZZES:
        assert 1 <= correct <= 3 and len(set(options)) == 3
        assert all(len(o)<=26 for o in options)
        assert prompt and feedback and hint

validate_catalog()

def add_quizzes(tasks, question):
    ids = {}
    for site,prompt,options,correct,feedback,hint in REPAIR_QUIZZES:
        tasks.append(question(prompt,options,correct,feedback,hint))
        ids[site] = len(tasks)
    return ids

def pack_pools(first, quizzes, logical_ids, n):
    # First capture uses the established repair; later captures use native
    # cards, then correction question, then cycle. Castles are never cursed.
    pools = [([] if i<3 else [first[i],logical_ids[i],quizzes[i]]) for i in range(1,n+1)]
    assert n == 30 and sum(map(len,pools)) == 84
    assert len({task for pool in pools for task in pool}) == 84
    return pools
