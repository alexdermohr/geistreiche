"""Klasse-4-Rätselwerkstatt für Geistreiche 2.0.

Aufgaben für Klasse 4; native Lernhandlungen bleiben erhalten.
Redaktioneller Qualitätsstandard: RAETSELQUALITAET.md.
Zeilenumbrüche | entsprechen der Bühne. Gegnerkandidaten sind separat autorisiert.
"""
BASE = [
    [1,"Der König braucht 30 Kronen. Eine Gans|bringt 12, die andere 15. Wie viele hat er|jetzt, bevor er den Rest sucht?",["25","27","30"],2,"12 + 15 = 27. Es fehlen noch 3.","Rechne erst die beiden Funde zusammen."],
    [2,'Antibald beginnt 4 Türme mit je 8 Würfeln.|Er hat insgesamt 36 Würfel. Wie viele|Würfel hat am Ende jeder gleich hohe Turm?',["8","9","6"],2,"4 × 8 = 32. Vier bleiben: je einer mehr.","Prüfe, wie viele Würfel nach vier Achtertürmen übrig sind."],
    [4,"Das Zaubertor hat Durst! Welches Wort|für das, was aus dem Hahn kommt, öffnet es?",["Wasser","Waser","Wahser"],1,"In Wasser folgt auf das kurze a ein ss.",'Sprich das gesuchte Wort. Das a klingt kurz. Vergleiche mit Kasse und Rasse.'],
    [5,"Der Roboter macht 3 Runden zu je 4 Schritten.|In jeder Runde geht er dieselbe Strecke.|Wie viele Schritte macht er insgesamt?",["7","12","9"],2,"Drei Vierergruppen ergeben 12 Schritte.","Skizziere jede Runde mit vier Strichen. Zähle alle drei Gruppen."],
    [6,"Verwandle Maus in ein Wort für ein Gebäude.|Tausche genau den ersten Buchstaben aus.|Welche Rune brauchst du?",["H","A","S"],1,"M wird durch H ersetzt. Aus Maus wird Haus.","Lass -aus stehen. Suche ein Gebäude, in dem man wohnen kann."],
    [7,"Antibald verkauft einen Ausschaltknopf für|die Sonne. Warum wird es bei uns wirklich Nacht?",["Mond dreht sich","Erde dreht sich","Sonne erlischt"],2,"Die Erde dreht sich um ihre Achse.|Nachts zeigt unser Ort von der Sonne weg.","Leuchte mit einer Lampe auf eine Kugel. Drehe die Kugel langsam um sich selbst."],
    [9,"Zwei Zauberpflanzen welken: eine im Dunkeln,|die andere im trockenen Topf. Was brauchen|beide zum gesunden Wachsen?",["Licht + Wasser","Licht ohne Wasser","Dunkel + Wasser"],1,"Licht liefert Energie, Wasser ist nötig.|Auch Luft und Nährstoffe sind wichtig.","Vergleiche, was den beiden Pflanzen jeweils fehlt."],
    [10,"Günthers Tank fasst 3 Liter und 500 ml.|Das Display kennt nur ml. Was muss es zeigen?",["350 ml","3500 ml","3005 ml"],2,"3 Liter = 3000 ml. Plus 500 sind 3500.","Rechne erst in derselben Einheit. Ein Liter entspricht 1000 ml."],
]
ALT = [
    [1,"Im Turm liegen 18 Kronen. Auf der Brücke|liegen 6 mehr als im Turm. Wie viele|Kronen liegen an beiden Orten zusammen?",["24","36","42"],3,"18 + 6 = 24. 18 + 24 = 42.","Berechne zuerst die Menge auf der Brücke.","42"],
    [2,"Sechs Oktopusse wollen Socken tauschen.|48 Socken werden gerecht verteilt.|Wie viele bekommt jeder?",["6","7","8"],3,"48 : 6 = 8. Probe: 6 × 8 = 48.","Suche eine Zahl, die sechsmal genommen genau 48 ergibt.",8],
    [4,"Das Tor verlangt den Namen des Tiers,|das miaut. Welches Schild ist richtig?",["Kaze","Katze","Kattse"],2,"Nach dem kurzen a steht hier tz.",'Sprich das Tierwort. Das a klingt kurz. Vergleiche mit Tatze und Mütze.',"Katze"],
    [5,"Ein Roboter fährt 4 Runden zu je 6 Feldern.|Antibald zählt nur die ersten drei Runden.|Wie viele Felder fährt der Roboter wirklich?",["18","24","10"],2,"3 × 6 = 18. Eine weitere Runde ergibt 24.","Addiere zur Strecke der ersten drei Runden noch eine Runde.","24"],
    [6,"Verwandle Hase in ein Wort für ein Körperteil.|Tausche genau den ersten Buchstaben aus.|Welche Rune brauchst du?",["S","A","N"],3,"Nur der erste Laut ändert sich.","Lass -ase stehen. Mit dem gesuchten Körperteil kannst du riechen.","N"],
    [7,"Antibald will die Batterie im Mond wechseln.|Warum sehen wir den Mond eigentlich?",["Eigene Lampe","Sonnenlicht","Licht der Erde"],2,"Sonnenlicht wird vom Mond reflektiert.","Eine Kugel im Dunkeln wird sichtbar, wenn eine Lichtquelle sie anstrahlt.","Sonnenlicht"],
    [9,"Zwei gleiche Pflanzen, gleiche Töpfe.|Beide stehen am Fenster, nur A wird gegossen.|Welche Bedingung ändert sich?",["Licht","Wasser","Topfgröße"],2,"Nur die Wassermenge ist verschieden.","Vergleiche die Bedingungen der beiden Pflanzen.","Wasser"],
    [10,"Günthers Tank fasst 3 Liter. Er füllt|750 ml ein. Wie viel passt noch hinein?",["2250 ml","2750 ml","3750 ml"],1,"3000 − 750 = 2250 ml.","Wandle die Tankgröße in Milliliter um. Ziehe die Füllung ab.","2250 ml"],
]
EXTRA = [
    [11,"Sieben Mühlen liefern je sechs Mehlsäcke.|Antibald rechnet 7 × 6. Welche Zerlegung|prüft seine Rechnung?",["7 + 6 = 13","5 × 6 + 2 × 6","6 × 6 + 7"],2,"Fünf Sechsergruppen und zwei weitere|sind zusammen sieben Sechsergruppen.","Zerlege die sieben Mühlen in fünf und zwei.","5 × 6 + 2 × 6"],
    [12,"37 Zwerge warten vor dem Tor. 28 kommen dazu.|10 müssen aufs Klo. Wie viele warten noch?",["55","65","75"],1,"37 + 28 = 65. 65 − 10 = 55.","Notiere die Zahl der Ankommenden und die Zahl der Weggehenden getrennt.",55],
    [13,"Die Wache wechselt bei Minute 2, 4, 6, 8.|Die Lampe blinkt bei 4 und 8, danach weiter|bei jedem zweiten Wechsel. Wann als Nächstes?",["10","12","16"],2,"Sie blinkt bei 4, 8, 12, 16.","Markiere jeden zweiten Wechsel.","12"],
    [14,"Zwei Eiswürfel sind gleich groß. Einer|liegt im warmen, einer im kalten Raum.|Welcher schmilzt schneller?",["der im Warmen","der im Kalten","beide gleich"],1,"Im warmen Raum nimmt Eis schneller|Wärme auf und schmilzt schneller.","Vergleiche, wo mehr Wärme auf das Eis übertragen wird.","der im Warmen"],
    [15,"Antibald sieht den Mond am Tag und nachts.|Er behauptet, es seien zwei Monde.|Welche Erklärung passt?",["Derselbe Mond","Zwei Monde","Ein neuer Stern"],1,'Derselbe Mond kann am Tag und nachts am|Himmel sichtbar sein.',"Der Begleiter der Erde verschwindet tagsüber nicht.","Derselbe Mond"],
    [16,"8 Glocken schlagen je 5-mal. Der Gnom|verpasst 3 Schläge, weil er sich die Ohren|zuhält. Wie viele Schläge hört er?",["37","40","43"],1,"8 × 5 = 40. 40 − 3 = 37.","Berechne zuerst alle Schläge. Ziehe dann die verpassten ab.","37"],
    [17,"Der müde Gnom schnarcht. Der Schlafzauber|braucht das Wort, das den Gnom beschreibt.|Welches Wort ist das?",["Gnom","müde","schnarcht"],2,"„müde“ beschreibt den Gnom.|Es ist ein Adjektiv.","Welches Wort kannst du in „Der Gnom ist ...“ einsetzen?","müde"],
    [18,"Der Drache hatte 63 Zähne. Beim Zahnarzt|verliert er 27. Wie viele hat er noch?",["46","34","36"],3,"63 − 20 = 43; 43 − 7 = 36.","Zerlege 27 in 20 und 7 und ziehe die beiden Teile nacheinander ab.",36],
    [19,"Der Gnom braucht ein Rad, keinen Rat.|Welche Mehrzahl zeigt das d von Rad?",["Räder","Räte","Ratten"],1,"Rad wird zu Räder. So hörst du das d.",'Sag: ein Rad, viele ... . In der Mehrzahl hörst du den letzten Laut deutlicher.',"Räder"],
    [20,"Das Höhlentor blinkt: 3, 5, 8, 10, 13, 15.|Zwei Schritte wechseln sich ab.|Welche Zahl öffnet das Tor?",["17","18","20"],2,"Abwechselnd +2 und +3:|15 + 3 = 18.","Schreibe die beiden unterschiedlichen Abstände abwechselnd über die Zahlen.","18"],
    [21,"Die Zeitmaschine spinnt: Heute bin ich müde.|Gestern ... ich müde. Welches Wort passt?",["bin","war","sein"],2,"Gestern war ich müde. War ist Vergangenheit.",'Sprich den Satz mit gestern. Welche Form erzählt von etwas Vergangenem?',"war"],
    [22,"Zwei gleiche Pflanzen, gleich viel Wasser.|Nur eine steht im Licht. Welchen Einfluss|untersucht der Gnom mit diesem Versuch?",["Wasser","Licht","Topfgröße"],2,"Nur das Licht wird verändert.|So prüfen wir seinen Einfluss.","Für einen fairen Versuch muss alles bis auf eine Bedingung gleich bleiben.","Licht"],
    [23,"Die Gans liest einen Zauberbrief:|„Du bist eingeladen, liebe Gans!“|Welches Wort ist hier ein Nomen?",["liebe","bist","Gans"],3,"Gans bezeichnet ein Lebewesen.|Nomen werden großgeschrieben.",'Nomen sind Namen für Menschen, Tiere, Dinge und anderes. Prüfe der, die oder das.',"Gans"],
    [24,"Günther blickt nach Norden. Eine Vierteldrehung|links, dann eine halbe Runde weiter.|Wohin blickt er nun?",["Osten","Westen","Süden"],1,"Links ist Westen. Umdrehen führt nach Osten.",'Zeichne eine Windrose mit Norden oben. Drehe dich zuerst nach links, dann ganz um.',"Osten"],
    [25,"Wer hat einen Schlüssel und kommt vor 8 Uhr?|Gans: Schlüssel, 9 Uhr. Gnom: Schlüssel, 7 Uhr.|Fuchs: kein Schlüssel, 7 Uhr.",["Fuchs","Gnom","Gans"],2,"Nur der Gnom erfüllt beide Bedingungen.","Prüfe für jede Figur beide Regeln getrennt.","Gnom"],
    [26,"Das Buchentor verlangt ein Wort für etwas,|das im Garten blüht. Welches Schild stimmt?",["Blume","Blumme","Bluhme"],1,"Blume hat ein langes u und nur ein m.","Sprich das Wort und vergleiche die Länge des u mit dem u in Butter.","Blume"],
    [27,"Der Gnom hat 70 Gold. Neun Käsefallen kosten|je 7 Gold. Wie viel bleibt für ihn übrig?",["7","63","9"],1,"9 × 7 = 63. 70 − 63 = 7 Gold.","Rechne 10 × 7 minus einmal 7. Ziehe den Preis vom Geld ab.",7],
    [28,"84 Kristalle: 39 sind verhext.|Günther heilt 10 davon. Wie viele sind|jetzt unverhext?",["55","45","43"],1,"84 − 39 = 45. Dazu 10 ergibt 55.","Ermittle, wie viele anfangs unverhext sind. Füge die geheilten hinzu.",55],
    [29,"Ein Pilz wächst auf einem morschen Ast,|eine Eiche daneben. Was macht der Pilz|anders als die grüne Eiche?",["Er nutzt Licht","Er zersetzt Holz","Er jagt Mäuse"],2,'Pilze können totes Holz zersetzen.|Grüne Bäume bilden mit Licht eigenen Zucker.','Vergleiche: Was wächst auf totem Holz? Was hat grüne Blätter?',"Er zersetzt Holz"],
    [30,"Die Socken trocknen, ohne dass Wasser abtropft.|In welcher Form gelangt das Wasser in die Luft?",["Wasserdampf","Wassertropfen","Eis"],1,"Flüssiges Wasser wird zu Wasserdampf.|Es gelangt in die Luft.",'Wasser kann fest, flüssig oder ein unsichtbares Gas sein. Was geschieht beim Trocknen?',"Wasserdampf"],
]

def apply(tasks, site_tasks, alt_tasks, ai_variants):
    changed = set()
    def replace(task_id, row, update_ai):
        _, prompt, options, correct, feedback, hint, *candidate = row
        assert task_id not in changed
        assert len(set(options)) == 3 and 1 <= correct <= 3
        assert len(prompt.split("|")) <= 3 and len(feedback.split("|")) <= 3
        assert all(len(line) <= 54 for line in (prompt+"|"+feedback).split("|"))
        assert all(len(option) <= 17 for option in options)
        if update_ai:
            assert len(candidate) == 1 and str(candidate[0]) in options
            assert str(candidate[0]) == options[correct-1]
            ai_variants[task_id] = candidate[0]
        else:
            assert options[correct-1] == tasks[task_id-1][1][tasks[task_id-1][2]-1]
        tasks[task_id-1] = (prompt, options, correct, feedback, hint)
        changed.add(task_id)
    for row in BASE:
        replace(row[0], row, False)
    for row in ALT:
        replace(alt_tasks[row[0]-1], row, True)
    for row in EXTRA:
        replace(site_tasks[row[0]-1], row, True)
    assert len(changed) == 36
    return changed

# Additional authored variants from the already merged workshop 0.1.
# (site, prompt, options, correct, feedback, hint)
HUMOR_VARIANTS = [
    (6, "Der Gnom hüpft auf dem Thron. Ein Bewegungszauber braucht das Verb. Welches Wort wählt er?", ['Gnom', 'hüpft', 'der'], 2, '„Hüpft“ ist eine Verbform von „hüpfen“. Sie sagt hier, was der Gnom tut.', 'Frage: Was tut der Gnom? Sage den Satz mit ich statt der Gnom.'),
    (6, "Die freche Gans schnarcht im Rat. Welches Wort beschreibt ihren Charakter?", ['freche', 'Gans', 'schnarcht'], 1, 'Adjektive beschreiben, wie etwas ist: Die Gans ist frech.', "Prüfe: Welches Wort passt in „Die Gans ist ...“?"),
    (4, 'Ein gelb-schwarzes Insekt sammelt Nektar. Wie schreibt man seinen Namen richtig?', ['Bine', 'Biene', 'Bihne'], 2, 'Biene schreibt man mit ie. Das lange i wird oft ie geschrieben.', "Sprich das Tierwort. Bei einem langen i ist die häufigste Schreibung ie."),
    (4, 'Der Frosch ... laut ins Mikrofon. Wähle die richtige Form.', ['kwakt', 'quakt', 'quackt'], 2, 'Quakt gehört zu quaken. Den Laut kw schreibt man qu.', "Vergleiche den Anfang mit Qualle und Quelle; höre anschließend auf die Wortmitte."),
    (25,"Eine Eule startet mit Pizza um 23:50 Uhr. Ihr Flug dauert 20 Minuten. Wann landet sie?",["23:30 Uhr","0:10 Uhr","0:20 Uhr"],2,"Nach 10 Minuten ist Mitternacht; 10 weitere ergeben 0:10 Uhr.",'Wie viele Minuten fehlen bis 0 Uhr? Rechne danach die übrigen Minuten weiter.'),
    (25, "König Krümel brüllt: „Ich bin reich!“ Du findest seinen leeren Schatzkasten. Was weißt du wirklich sicher?", ['Er besitzt Gold.', 'Er ist arm.', 'Der Kasten ist leer.'], 3, 'Der leere Schatzkasten steht im Text. Ob Krümel anderswo Gold hat, wissen wir nicht.', "Unterscheide, was du selbst beobachtet hast, von dem, was jemand behauptet."),
    (9, "Der Apfelbaum hat sein Laub abgeworfen. Antibald ruft den Baumdoktor. Was ist im Herbst normal?", ['Er ist krank', 'Er macht Winterpause', 'Er ist erfroren'], 2, 'Viele Laubbäume werfen jedes Jahr im Herbst ihre Blätter ab und ruhen im Winter.', "Vergleiche Laubbäume im Sommer und im Winter. Was kehrt jedes Jahr wieder?"),
    (9, 'Frosch, Fledermaus und Amsel wollen in den Säugetierclub. Wer darf hinein?', ['Frosch', 'Fledermaus', 'Amsel'], 2, 'Fledermäuse säugen ihre Jungen mit Milch, obwohl sie fliegen können.', "Ein Säugetier säugt seine Jungen. Fliegen oder Eierlegen sind andere Merkmale."),
    (30,"Eine Wolke enthält winzige Tropfen. Einige verbinden sich zu größeren Tropfen. Was geschieht eher mit den größeren?",["Sie fallen herab","Sie gefrieren immer","Sie werden leichter"],1,"Größere Tropfen können als Regen herabfallen.","Vergleiche kleine Nebeltröpfchen mit Regentropfen."),
    (7, 'Antibald behauptet, Sterne seien kleine Lampen am Himmel. Was sind Sterne wirklich?', ['ferne Sonnen', 'Glühwürmchen', 'kleine Lampen'], 1, 'Sterne sind riesige leuchtende Sonnen, nur sehr weit weg.', "Unsere Sonne ist selbst ein Stern. In großer Ferne würde sie winzig aussehen."),
    (24, 'Auf der Karte ist Norden oben. Die Burg ist links vom Wald. In welcher Richtung liegt sie vom Wald aus?', ['Osten', 'Westen', 'Süden'], 2, 'Ist Norden oben, liegt Westen links und Osten rechts.', "Zeichne einen Kompass mit Norden oben und ordne alle Richtungen zu."),
    (24, 'Du schaust nach Osten. Dann drehst du dich eine Vierteldrehung nach rechts. Wohin schaust du?', ['Norden', 'Süden', 'Westen'], 2, 'Rechts herum, also im Uhrzeigersinn, folgt auf Osten der Süden.', "Drehe dich mit dem Finger auf einer Windrose einmal um 90 Grad nach rechts."),
    (25,'Ein Gnom untersucht eine alte Burg. Was hilft ihm am besten herauszufinden, wie die Burg damals geplant wurde?',["ein alter Bauplan","ein heutiger Plan","ein neuer Roman"],1,"Ein Bauplan aus der Bauzeit zeigt die damalige Planung. Auch Quellen können Fehler enthalten.",'Welche Unterlage stammt aus der Zeit, in der die Burg gebaut wurde?'),
    (13,"Im Gänserat stimmen 12 dafür und 8 dagegen. Wie viele wechseln von dafür zu dagegen, damit Gleichstand entsteht?",["4","2","1"],2,"Jeder Wechsel verkleinert den Abstand um zwei: 10 zu 10.","Eine Stimme wechselt die Seite. Berechne beide neuen Zahlen."),
    (5,"Eine Batterie ist mit einer Lampe verbunden, aber ein Kabelende ist frei. Welche Änderung lässt die Lampe leuchten?",["Kreis schließen","Kabel verlängern","Kabel trennen"],1,"Nur bei geschlossenem Stromkreis kann Strom fließen.",'Verfolge die Kabel von einem Ende der Batterie durch die Lampe zum anderen Ende.'),
    (5,"Der Magnetgnom will Eisen und Aluminium trennen. Beide glänzen. Was hilft ihm beim Sortieren?",["Magnet","Wasser","Lupe"],1,"Ein gewöhnlicher Magnet zieht Eisen an, Aluminium nicht.","Nicht alle Metalle werden von einem Magneten angezogen."),
    (23,"A bird says: 'I can fly and I hunt at night. I am an owl.' Wer spricht?",["eine Eule","eine Amsel","eine Ente"],1,"Owl heißt Eule. Viele Eulen jagen nachts.",'bird heißt Vogel, at night heißt nachts. Welcher Vogel jagt nachts?'),
    (23,"The fox says: 'I am hungry, not thirsty.' What does he need?",["some water","some food","a warm coat"],2,"Hungry heißt hungrig, thirsty durstig. Der Fuchs braucht Nahrung.",'hungry = hungrig, thirsty = durstig. food = Essen, water = Wasser.'),
    (23,"The goose says: 'Turn left, then turn right.' Du blickst nach Norden. Wohin blickst du danach?",["Norden","Westen","Osten"],1,"Links und danach rechts heben sich auf.",'left heißt links, right heißt rechts. Drehe dich erst nach links, dann nach rechts.'),
    (23, 'The duck has a party under the bridge. The fox is on it. Where is the duck?', ['auf der Brücke', 'unter der Brücke', 'neben der Brücke'], 2, 'Under bedeutet unter. Die Ente ist unter der Brücke.', 'under heißt unter, on heißt auf. Wo befindet sich die Ente?'),
    (8, "Die Tanzgans geht einen Schritt rechts und einen links. Antibald erwartet eine Weltreise. Wo landet sie?", ['rechts vom Start', 'links vom Start', 'am Start'], 3, 'Die Schritte heben sich auf.', "Zeichne zwei gleich lange Pfeile in entgegengesetzte Richtungen."),
    (8, 'Die Gans muss vier Felder nach Osten. Die mittlere und die obere Route sind versperrt. Welcher Umweg ist frei?', ['Norden, Ost, Süd', 'Süden, Ost, Nord', 'nur nach Osten'], 2, 'Gehe 1 Feld nach Süden, 4 nach Osten und 1 nach Norden.', "Skizziere alle drei Wege. Streiche die beiden mit den Hindernissen."),
]

# Redaktionelle Besuchsfolge: einladender Einstieg, Entdecken, Knobeln.
# IDs und Aufgabenbestand bleiben erhalten; die native Rotation wählt weiter.
POOL_ORDER = [
    [1,11,62,61],
    [2,12,63,64],
    [3,65,122,66,121],
    [4,210,67,13,41,42,68,209],
    [5,211,54,14,53,69,70,212],
    [213,72,15,39,40,71,6,214],
    [16,73,7,48,74],
    [8,60,59,75,76],
    [9,46,17,45,78,77],
    [10,79,18,80,151],
    [124,82,19,123,81],
    [125,83,84,20,126],
    [85,21,52,86,152],
    [128,22,87,88,127],
    [130,23,89,90,129],
    [91,132,131,24,92],
    [133,25,93,94,134],
    [136,26,96,135,95],
    [27,138,97,98,137],
    [99,153,216,154,28,100,215],
    [102,29,140,101,139],
    [104,142,103,141,30],
    [106,31,55,56,57,58,105],
    [217,108,49,50,107,32,218],
    [219,110,33,43,51,109,44,220],
    [111,34,112,143,144],
    [114,146,35,145,113],
    [116,148,147,36,115],
    [117,37,150,149,118],
    [119,38,155,47,120],
]

def order_pools(pools):
    assert len(pools) == len(POOL_ORDER) == 30
    for pool, authored in zip(pools, POOL_ORDER):
        assert len(pool) == len(authored) and set(pool) == set(authored), (pool, authored)
        pool[:] = authored
