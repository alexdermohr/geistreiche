"""Korrumpierung 2.0: zwei zusätzliche Reparaturen je Lernstätte.
Nur Build-Zeit-Daten; die native Karten- und Logical-Regie bleibt maßgeblich.
"""
from logicals import validate

REPAIR_LOGICALS = [
    {"site":3,"title":"Die vertauschten Muffinpakete","labels":["6","12","18"],"slots":["2 Boxen","3 Boxen","1 Box"],"clues":[["Eine volle Box enthält 6 Muffins.","at",1,3],["Zwei volle Boxen enthalten 12 Muffins.","at",2,1]]},
    {"site":4,"title":"Antibalds verdrehte Bücher","labels":["Atlas","Lexikon","Märchen"],"slots":["Karten","Wörter","Fantasie"],"clues":[["Im Atlas findest du Landkarten.","at",1,1],["Das Lexikon erklärt Begriffe.","at",2,2]]},
    {"site":5,"title":"Das Runen-Fließband","labels":["Glühen","Hämmern","Kühlen","Verpacken"],"slots":["1","2","3","4"],"clues":[["Verpacken kommt ganz zum Schluss.","at",4,4],["Hämmern folgt direkt auf Glühen.","right",2,1],["Kühlen folgt direkt auf Hämmern.","right",3,2]]},
    {"site":6,"title":"Wortfamilien im Mixer","labels":["Fahrer","Spieler","Bäcker"],"slots":["fahr","back","spiel"],"clues":[["Fahrer gehört zum Wortstamm fahr.","at",1,1],["Spieler gehört nicht zum Wortstamm back.","not_at",2,2]]},
    {"site":7,"title":"Kosmische Verwechslung","labels":["Sonne","Erde","Mond"],"slots":["Stern","Planet","Begleiter"],"clues":[["Die Erde ist ein Planet.","at",2,2],["Der Mond ist kein Stern.","not_at",3,1]]},
    {"site":8,"title":"Günthers Lieferzettel","labels":["Packen","Fliegen","Abgeben","Prüfen"],"slots":["1","2","3","4"],"clues":[["Prüfen kommt vor dem Packen.","before",4,1],["Fliegen folgt direkt auf Packen.","right",2,1],["Abgeben folgt direkt auf Fliegen.","right",3,2]]},
    {"site":9,"title":"Eimer statt Sonnenhut","labels":["Licht","Wasser","Erde"],"slots":["Fenster","Gießkanne","Topf"],"clues":[["Am Fenster bekommt die Pflanze Licht.","at",1,1],["Aus der Gießkanne kommt Wasser.","at",2,2]]},
    {"site":10,"title":"Falsche Tanketiketten","labels":["500 ml","1000 ml","2000 ml"],"slots":["½ Liter","2 Liter","1 Liter"],"clues":[["Ein Liter hat 1000 Milliliter.","at",2,3],["Ein halber Liter hat 500 Milliliter.","at",1,1]]},
    {"site":11,"title":"Die Mühle schläft zu lang","labels":["Mahlen","Liefern","Abwiegen"],"slots":["8 Uhr","9 Uhr","10 Uhr"],"clues":[["Abwiegen beginnt um 8 Uhr.","at",3,1],["Liefern kommt nach dem Mahlen.","before",1,2]]},
    {"site":12,"title":"Antibalds Zahlensalat","labels":["700","40","2"],"slots":["Hunderter","Zehner","Einer"],"clues":[["Die 7 steht bei den Hundertern.","at",1,1],["Die 4 steht bei den Zehnern.","at",2,2]]},
    {"site":13,"title":"Die verdrehte Windrose","labels":["Nord","Ost","Süd","West"],"slots":["Oben","Rechts","Unten","Links"],"clues":[["Norden liegt oben auf dieser Karte.","at",1,1],["Osten liegt rechts auf dieser Karte.","at",2,2],["Süden liegt unter Norden.","at",3,3]]},
    {"site":14,"title":"Eis im Kochtopf","labels":["Eis","Wasser","Dampf"],"slots":["Fest","Flüssig","Gasförmig"],"clues":[["Eis ist festes Wasser.","at",1,1],["Wasserdampf ist gasförmig.","at",3,3]]},
    {"site":15,"title":"Die falschen Mondschilder","labels":["Neumond","Vollmond","Halbmond"],"slots":["Ganz hell","Halb hell","Dunkel"],"clues":[["Beim Vollmond sehen wir die ganze helle Seite.","at",2,1],["Beim Halbmond sehen wir eine helle Hälfte.","at",3,2]]},
    {"site":16,"title":"Das verstimmte Glockenfest","labels":["Kling","Klong","Dong","Pause"],"slots":["1","2","3","4"],"clues":[["Die Pause kommt ganz zuletzt.","at",4,4],["Klong folgt direkt auf Kling.","right",2,1],["Dong folgt direkt auf Klong.","right",3,2]]},
    {"site":17,"title":"Tomate aus drei Silben","labels":["To","ma","te"],"slots":["1","2","3"],"clues":[["To kommt vor te.","before",1,3],["ma steht direkt hinter To.","right",2,1]]},
    {"site":18,"title":"Der falsche Rechenweg","labels":["63","43","36"],"slots":["Start","Minus 20","Minus 7"],"clues":[["Beginne bei 63.","at",1,1],["63 minus 20 ergibt 43.","at",2,2]]},
    {"site":19,"title":"Verlängerungswerkstatt","labels":["Hunde","Räder","Berge"],"slots":["Hund","Rad","Berg"],"clues":[["Die Mehrzahl von Hund lautet Hunde.","at",1,1],["Die Mehrzahl von Rad lautet Räder.","at",2,2]]},
    {"site":20,"title":"Antibalds Geheimcode","labels":["6","12","24","48"],"slots":["1","2","3","4"],"clues":[["6 ist die erste Zahl.","at",1,1],["12 folgt direkt auf 6.","right",2,1],["48 folgt direkt auf 24.","right",4,3]]},
    {"site":21,"title":"Reime aus der Tonne","labels":["Maus","Tisch","Nacht"],"slots":["Haus","Fisch","Macht"],"clues":[["Maus reimt sich auf Haus.","at",1,1],["Nacht reimt sich auf Macht.","at",3,3]]},
    {"site":22,"title":"Pflanzenbauplan verkehrt","labels":["Wasser","Licht","Transport"],"slots":["Wurzel","Blatt","Stängel"],"clues":[["Die Wurzel nimmt Wasser auf.","at",1,1],["Das Blatt fängt Licht ein.","at",2,2]]},
    {"site":23,"title":"Englische Wegweiser","labels":["left","right","straight"],"slots":["Links","Rechts","Geradeaus"],"clues":[["left bedeutet links.","at",1,1],["right bedeutet nicht geradeaus.","not_at",2,3]]},
    {"site":24,"title":"Günthers falsche Route","labels":["Osten","Süden","Westen"],"slots":["1","2","3"],"clues":[["Starte nach Osten.","at",1,1],["Westen kommt direkt nach Süden.","right",3,2]]},
    {"site":25,"title":"Das Märchen rückwärts","labels":["Regen","Pfütze","Sprung"],"slots":["1","2","3"],"clues":[["Erst regnet es, dann entsteht die Pfütze.","before",1,2],["Der Sprung folgt direkt auf die Pfütze.","right",3,2]]},
    {"site":26,"title":"Satzmaschine in Einzelteilen","labels":["Die Gans","trägt","einen Hut"],"slots":["1","2","3"],"clues":[["Die Gans steht am Satzanfang.","at",1,1],["Das Verb trägt folgt direkt darauf.","right",2,1]]},
    {"site":27,"title":"Die goldenen Preisschilder","labels":["3 Gold","5 Gold","2 Gold"],"slots":["Brot","Käse","Apfel"],"clues":[["Zwei Brote kosten zusammen 6 Gold.","at",1,1],["Drei Käse kosten zusammen 15 Gold.","at",2,2]]},
    {"site":28,"title":"Die falschen Zaunlängen","labels":["12 m","16 m","20 m"],"slots":["3 m Seite","5 m Seite","4 m Seite"],"clues":[["Ein Quadrat mit Seite 3 m hat 12 m Umfang.","at",1,1],["Ein Quadrat mit Seite 5 m hat 20 m Umfang.","at",3,2]]},
    {"site":29,"title":"Der Pilz im falschen Verein","labels":["Pilz","Frosch","Eiche"],"slots":["Pilzreich","Tierreich","Pflanzen"],"clues":[["Der Frosch ist ein Tier.","at",2,2],["Die Eiche ist kein Pilz.","not_at",3,1]]},
    {"site":30,"title":"Der Wasserkreislauf rückwärts","labels":["Verdunsten","Abkühlen","Regen"],"slots":["1","2","3"],"clues":[["Wasser verdunstet zuerst.","at",1,1],["Abkühlen folgt direkt auf Verdunsten.","right",2,1]]},
]
REPAIR_QUIZZES = [
    [3,"Antibald hat 11 Muffins.|Er füllt 3 Boxen mit je 3 Muffins.|Wie viele Muffins bleiben übrig?",["3","2","4"],2,"11 = 3 × 3 + 2. Drei volle Boxen, zwei Muffins übrig.","Fülle jede Box mit drei Muffins. Zähle den Rest."],
    [4,"Antibald schreibt: Heute hustet der troll.|Welches Wort muss großgeschrieben werden?",["der","troll","hustet"],2,"Troll ist ein Nomen: der Troll.","Welches Wort bezeichnet ein Wesen?"],
    [5,"Die Runenmaschine soll immer verdoppeln.|Sie zeigt 3, 6, 12, 25, 48.|Welche Zahl ersetzt die falsche Rune?",["24","26","30"],1,"12 × 2 = 24; 24 × 2 = 48.","Vergleiche die Nachbarzahlen."],
    [6,"Auf Antibalds Schild steht „Want“.|Gemeint ist eine Seite des Schlosszimmers.|Wie reparierst du das Schild?",["Wante","Wand","Wandt"],2,"Wand – Wände: In der Mehrzahl hörst du das d.","Sag das gesuchte Wort in der Mehrzahl. Höre auf den Endlaut."],
    [7,"Antibald verwechselt Tag und Jahr.|Um welchen Himmelskörper kreist die Erde|einmal im Jahr?",["Um den Mond","Um die Sonne","Um den Nordpol"],2,"Die Erde umrundet die Sonne in etwa einem Jahr.","Was steht im Zentrum unseres Sonnensystems?"],
    [8,"Die Gans geht 3 Schritte vor und 1 zurück.|Das macht sie insgesamt viermal.|Wie weit ist sie dann vom Start entfernt?",["8","12","16"],1,"Je Runde 2 Schritte voran, also 4 × 2 = 8.","Rechne erst eine Runde."],
    [9,"Zwei Pflanzen: Nur B bekommt Dünger.|A steht im Licht, B im Dunkeln.|Was muss für einen fairen Test gleich sein?",["Düngermenge","Licht","Ergebnis"],2,"Das Licht muss gleich sein; nur der Dünger variiert.","Verändere nur die Düngermenge, nicht noch etwas anderes."],
    [10,"Ein Tank enthält 1 Liter und 250 ml.|Antibald schreibt 1025 ml aufs Schild.|Welcher Wert stimmt?",["1025 ml","125 ml","1250 ml"],3,"1000 + 250 = 1250 ml.","Ein Liter hat 1000 Milliliter."],
    [11,"Die Mühle startet um 8:40 Uhr.|Sie mahlt 35 Minuten. Antibald schreibt 9:05.|Wann ist sie wirklich fertig?",["9:15 Uhr","9:05 Uhr","9:25 Uhr"],1,"20 Minuten bis 9 Uhr, dann noch 15.","Rechne bis zur nächsten vollen Stunde."],
    [12,"Antibald verlangt die größte Zahl aus|2, 6 und 4. Jede Ziffer genau einmal.|Er schreibt 462. Repariere den Code.",["624","642","246"],2,"6 Hunderter, 4 Zehner, 2 Einer: 642.","Die größte Ziffer gehört nach links."],
    [13,"Wachwechsel um 22 Uhr, dann alle 3 Stunden.|Antibald behauptet, als Nächstes sei 25 Uhr.|Wann ist der nächste Wechsel wirklich?",["0 Uhr","2 Uhr","1 Uhr"],3,"22 + 2 = 24 Uhr, eine Stunde später ist 1 Uhr.","Nach 24 Uhr beginnt der neue Tag."],
    [14,"Antibald will Wasser einfrieren.|Die Kühltruhe steht auf +5 °C.|Welche Einstellung lässt reines Wasser gefrieren?",["−5 °C","+10 °C","+20 °C"],1,"Unter 0 °C kann Wasser gefrieren.","Suche eine Temperatur unter null."],
    [15,"Antibald malt den Mond jede Nacht größer.|Warum ändert sich seine sichtbare Form?",["Er wächst","Beleuchtung","Er schmilzt"],2,"Wir sehen unterschiedlich viel der beleuchteten Mondseite.","Der Mond bleibt ungefähr gleich groß."],
    [16,"Zwei Glocken läuten gerade gleichzeitig.|Eine läutet alle 4, die andere alle 6 Minuten.|Wann läuten sie erstmals wieder gleichzeitig?",["8 min","10 min","12 min"],3,"4, 8, 12 und 6, 12: zuerst nach 12 Minuten.","Zähle die beiden Reihen weiter."],
    [17,"Antibald klatscht bei „Rakete“ nur einmal.|Wie viele Silben hat dieses Wort?",["3","2","4"],1,"Ra-ke-te hat drei Silben.","Sprich das Wort und klatsche mit."],
    [18,"Antibald berechnet 7 × 8 als 48.|Welche Rechnung hilft dir, den Fehler zu finden?",["6 × 8 + 8 = 56","7 + 8 = 15","8 × 8 = 48"],1,"Sechs Achter plus ein weiterer Achter: 56.","Ergänze einen Achter zu 6 × 8."],
    [19,"Antibald schreibt „Kint“.|Welches verwandte Wort lässt den|letzten Buchstaben hören?",["Kinn","Kinder","Kino"],2,"Kind – Kinder: Das d wird hörbar.","Bilde die Mehrzahl."],
    [20,"Es gibt eine rote, blaue und grüne Kiste.|Der Käse liegt nicht in Rot und nicht in Grün.|In welcher Kiste liegt er?",["Grün","Rot","Blau"],3,"Nur die blaue Kiste bleibt möglich.","Streiche beide ausgeschlossenen Farben."],
    [21,"Antibald dichtet: „Der Troll ist fein,|er schläft auf einem Tisch.“|Welches Wort reimt sich auf fein?",["Stein","Buch","Baum"],1,"Fein und Stein haben denselben Endklang.","Höre auf -ein."],
    [22,"Antibald schneidet alle Wurzeln ab.|Welche Aufgabe kann die Pflanze nun|besonders schlecht erfüllen?",["Licht aufnehmen","Wasser aufnehmen","Blätter färben"],2,"Wurzeln nehmen Wasser auf und geben Halt.","Was nehmen Wurzeln aus dem Boden auf?"],
    [23,"Auf der Brücke steht „Turn right“.|Antibald malt einen Pfeil nach links.|Welche Richtung passt wirklich?",["Geradeaus","Links","Rechts"],3,"Right bedeutet rechts.","Right klingt ähnlich wie ein deutsches Richtungswort."],
    [24,"Günthers Karte: 1 cm entspricht 200 m.|Antibald schreibt bei 3 cm: 60 m.|Wie lang ist der Weg wirklich?",["600 m","60 m","6000 m"],1,"3 × 200 m = 600 m.","Addiere dreimal 200."],
    [25,"Nur die Eule besitzt den einzigen Schlüssel.|Wer kann die verschlossene Tür mit|diesem Schlüssel öffnen?",["Gnom","Eule","Beide"],2,"Nur die Eule besitzt den Schlüssel.","Lies genau: Wer hat den passenden Schlüssel?"],
    [26,"Antibald schreibt: „Die Trolle rennt.“|Wie muss das Verb bei mehreren Trollen lauten?",["rennt","renne","rennen"],3,"Die Trolle rennen. Das Verb passt zur Mehrzahl.","Ersetze „die Trolle“ durch „sie“. Wie klingt es richtig?"],
    [27,"Antibald kauft 4 Stück Käse für je 6 Gold.|Er rechnet mit 30 Gold als Gesamtpreis.|Wie viel muss er wirklich bezahlen?",["24 Gold","30 Gold","10 Gold"],1,"4 × 6 = 24 Gold.","Viermal sechs."],
    [28,"Ein rechteckiger Garten ist 6 m lang|und 4 m breit. Antibald schreibt: 24 m Zaun.|Wie lang ist der Zaun rundherum?",["24 m","20 m","10 m"],2,"6 + 4 + 6 + 4 = 20 m Umfang.","Addiere die vier Seiten, nicht die Fläche."],
    [29,"Antibald sagt: Pilze machen mit Sonnenlicht|ihre Nahrung wie grüne Pflanzen.|Was ist richtig?",["Pilze sind Pflanzen","Pilze sind Tiere","Pilze nehmen Nahrung auf"],3,"Pilze nehmen organische Nährstoffe auf; sie betreiben keine Fotosynthese.","Pilze bilden ein eigenes Reich."],
    [30,"Antibald behauptet: Wolken sind nur Gas.|Woraus bestehen sichtbare Wolken vor allem?",["Tröpfchen oder Eis","Rauch","Sand"],1,"Wolken bestehen aus kleinen Wassertröpfchen oder Eiskristallen.","Wasserdampf selbst ist unsichtbar."],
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