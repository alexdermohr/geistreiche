"""Klasse-4-Rätselwerkstatt für Geistreiche 2.0.

Aufgaben für Klasse 4; native Lernhandlungen bleiben erhalten.
Redaktioneller Qualitätsstandard: RAETSELQUALITAET.md.
Zeilenumbrüche | entsprechen der Bühne. Gegnerkandidaten sind separat autorisiert.
"""
BASE = [
    [1,"Eine Gans klaut 12 Kronen, die andere 15.|Wie viele muss der König zurückholen?",["25","27","29"],2,"12 + 15 = 27. Addiere erst 10, dann 5.","Zerlege die zweite Menge in Zehner und Einer und addiere nacheinander."],
    [2,"Vier Käsegeister bauen gleich hohe Türme|aus 36 Würfeln. Wie viele Würfel pro Turm?",["8","9","6"],2,"36 : 4 = 9, denn 4 × 9 = 36.","Verteile die Würfel reihum. Jeder Turm muss nachher gleich hoch sein."],
    [4,"Das Zaubertor hat Durst! Welches Wort|für das, was aus dem Hahn kommt, öffnet es?",["Wasser","Waser","Wahser"],1,"In Wasser folgt auf das kurze a ein ss.","Sprich das Wort. Achte auf den kurzen Vokal und die s-Schreibweisen."],
    [5,"Der Roboter macht 3 Runden zu je 4 Schritten.|In jeder Runde geht er dieselbe Strecke.|Wie viele Schritte macht er insgesamt?",["7","12","9"],2,"Drei Vierergruppen ergeben 12 Schritte.","Skizziere jede Runde mit vier Strichen. Zähle alle drei Gruppen."],
    [6,"Verwandle Maus in ein Wort für ein Gebäude.|Tausche genau den ersten Buchstaben aus.|Welche Rune brauchst du?",["H","A","S"],1,"M wird durch H ersetzt. Aus Maus wird Haus.","Sprich die Wörter für das Tier und das Gebäude. Welcher Anfangslaut ändert sich?"],
    [7,"Antibald verkauft einen Ausschaltknopf für|die Sonne. Warum wird es bei uns wirklich Nacht?",["Mond dreht sich","Erde dreht sich","Sonne erlischt"],2,"Die Erde dreht sich um ihre Achse.|Nachts zeigt unser Ort von der Sonne weg.","Leuchte mit einer Lampe auf eine Kugel. Drehe die Kugel langsam um sich selbst."],
    [9,"Das Pflanzenhotel ist voll. Welches Zimmer|bietet einer grünen Pflanze, was sie braucht?",["Licht + Wasser","Licht ohne Wasser","Dunkel + Wasser"],1,"Pflanzen brauchen Licht und Wasser,|außerdem Luft und Nährstoffe.","Prüfe zwei Bedürfnisse getrennt: Kann die Pflanze Wasser und Energie aufnehmen?"],
    [10,"Günthers Tank fasst 3 Liter und 500 ml.|Das Display kennt nur ml. Was muss es zeigen?",["350 ml","3500 ml","3005 ml"],2,"3 Liter = 3000 ml. Plus 500 sind 3500.","Rechne erst in derselben Einheit. Ein Liter entspricht 1000 ml."],
]
ALT = [
    [1,"Zwei Gänse verstecken 18 und 24 Muffins|in Hüten. Wie viele Muffins retten wir?",["42","32","44"],1,"18 + 20 = 38; plus 4 ergibt 42.","Addiere erst die Zehner der zweiten Menge, danach die Einer.",42],
    [2,"Sechs Oktopusse wollen Socken tauschen.|48 Socken werden gerecht verteilt.|Wie viele bekommt jeder?",["6","7","8"],3,"48 : 6 = 8. Probe: 6 × 8 = 48.","Suche eine Zahl, die sechsmal genommen genau 48 ergibt.",8],
    [4,"Das Tor verlangt den Namen des Tiers,|das miaut. Welches Schild ist richtig?",["Kaze","Katze","Kattse"],2,"Nach dem kurzen a steht hier tz.","Nach einem kurzen betonten Vokal schreibt man den z-Laut oft mit tz.","Katze"],
    [5,"Vier Geister machen je 6 Purzelbäume.|Was zeigt der Purzelbaum-Zähler am Ende?",["10","24","20"],2,"6 + 6 + 6 + 6 = 24, also 4 × 6.","Vier gleiche Gruppen: Zeichne sechs Striche pro Gruppe.",24],
    [6,"Verwandle Hase in ein Wort für ein Körperteil.|Tausche genau den ersten Buchstaben aus.|Welche Rune brauchst du?",["S","A","N"],3,"Nur der erste Laut ändert sich.","Sprich beide Wörter und tausche nur den ersten Laut aus.","N"],
    [7,"Antibald will die Batterie im Mond wechseln.|Warum sehen wir den Mond eigentlich?",["Eigene Lampe","Sonnenlicht","Licht der Erde"],2,"Sonnenlicht wird vom Mond reflektiert.","Eine Kugel im Dunkeln wird sichtbar, wenn eine Lichtquelle sie anstrahlt.","Sonnenlicht"],
    [9,"Ein trockener und ein feuchter Topf stehen|nebeneinander. Was kann die Pflanze im|feuchten Topf über die Wurzeln aufnehmen?",["Licht","Wasser","Steine"],2,"Wurzeln nehmen Wasser und gelöste Nährstoffe auf.","Stell dir ein trockenes und ein feuchtes Beet vor. Was können Wurzeln aufnehmen?","Wasser"],
    [10,"Günther füllt 2 Liter und 250 ml in den Tank.|Das Display kennt nur ml. Was zeigt es?",["2250 ml","2500 ml","225 ml"],1,"2000 + 250 = 2250 ml.","Ein Liter entspricht 1000 ml. Addiere erst nach dem Umwandeln.","2250 ml"],
]
EXTRA = [
    [11,"Sieben Mühlen liefern je sechs Mehlsäcke|für ein riesiges Muffinfest. Wie viele Säcke?",["41","42","48"],2,"7 × 6 = 42. Sieben Sechsergruppen.","Zerlege die sieben Mühlen in fünf und zwei. Addiere die beiden Mengen.",42],
    [12,"37 Zwerge warten vor dem Tor. 28 kommen dazu.|10 müssen aufs Klo. Wie viele warten noch?",["55","65","75"],1,"37 + 28 = 65. 65 − 10 = 55.","Notiere die Zahl der Ankommenden und die Zahl der Weggehenden getrennt.",55],
    [13,"Die Wachlampen blinken bei 2, 4, 6, 8, ...|Die Abstände sind gleich. Was blinkt danach?",["9","10","12"],2,"8 + 2 = 10. Der Abstand ist immer 2.","Notiere die Differenzen zwischen benachbarten Zahlen. Nutze dieselbe weiter.","10"],
    [14,"Der Eisgeist stellt seinen Eishelm auf den|warmen Herd. Was passiert mit dem Helm?",["Er schmilzt","Er gefriert","Er bleibt gleich"],1,"Eis wird bei Wärme zu flüssigem Wasser.","Denke an einen Eiswürfel bei Zimmertemperatur. Vergleiche seine Form vorher und nachher.","Er schmilzt"],
    [15,"Antibald will den Mond als eigenen Begleiter.|Welchen Planeten umkreist er wirklich?",["Die Erde","Den Mars","Antibald"],1,"Der Mond ist der natürliche Begleiter|der Erde und umkreist sie.","Zeichne unseren Planeten und seinen Begleiter. Welcher Körper ist in der Mitte?","Die Erde"],
    [16,"8 Glocken schlagen je 5-mal. Der Gnom niest|bei 3 Schlägen. Wie viele Schläge hört er?",["37","40","43"],1,"8 × 5 = 40. 40 − 3 = 37.","Berechne die acht Fünfergruppen. Ziehe die drei nicht gehörten Schläge ab.",37],
    [17,"Der müde Gnom schnarcht. Der Schlafzauber|braucht das Wort, das den Gnom beschreibt.|Welches Wort ist das?",["Gnom","müde","schnarcht"],2,"„müde“ beschreibt den Gnom.|Es ist ein Adjektiv.","Prüfe, welches Wort du steigern könntest: ...er, am ...sten.","müde"],
    [18,"Der Drache hatte 63 Zähne. Beim Zahnarzt|verliert er 27. Wie viele hat er noch?",["46","34","36"],3,"63 − 20 = 43; 43 − 7 = 36.","Zerlege 27 in 20 und 7 und ziehe die beiden Teile nacheinander ab.",36],
    [19,"Der Gnom braucht ein Rad, keinen Rat.|Welche Mehrzahl zeigt das d von Rad?",["Räder","Räte","Ratten"],1,"Rad wird zu Räder. So hörst du das d.","Bilde die Mehrzahl: Der Endlaut wird vor einem Vokal leichter hörbar.","Räder"],
    [20,"Das Höhlentor blinkt: 3, 5, 8, 10, 13, 15.|Zwei Schritte wechseln sich ab.|Welche Zahl öffnet das Tor?",["17","18","20"],2,"Abwechselnd +2 und +3:|15 + 3 = 18.","Schreibe die beiden unterschiedlichen Abstände abwechselnd über die Zahlen.","18"],
    [21,"Die Zeitmaschine spinnt: Heute bin ich müde.|Gestern ... ich müde. Welches Wort passt?",["bin","war","sein"],2,"Gestern war ich müde. War ist Vergangenheit.","Sprich den Satz mit „gestern“. Welche Form drückt etwas Vergangenes aus?","war"],
    [22,"Zwei gleiche Pflanzen, gleich viel Wasser.|Nur eine steht im Licht. Welchen Einfluss|untersucht der Gnom mit diesem Versuch?",["Wasser","Licht","Topfgröße"],2,"Nur das Licht wird verändert.|So prüfen wir seinen Einfluss.","Für einen fairen Versuch muss alles bis auf eine Bedingung gleich bleiben.","Licht"],
    [23,"Die Gans liest einen Zauberbrief:|„Du bist eingeladen, liebe Gans!“|Welches Wort ist hier ein Nomen?",["liebe","bist","Gans"],3,"Gans bezeichnet ein Lebewesen.|Nomen werden großgeschrieben.","Setze vor die gesuchten Wörter einen Artikel und prüfe ihre Bedeutung.","Gans"],
    [24,"Günther blickt nach Norden. Eine Vierteldrehung|links, dann eine halbe Runde weiter.|Wohin blickt er nun?",["Osten","Westen","Süden"],1,"Links ist Westen. Umdrehen führt nach Osten.","Zeichne eine Windrose. Markiere zuerst links von Norden, drehe dann um.","Osten"],
    [25,"Einlass: Schlüssel und vor 8 Uhr. Wer darf hinein?|Gans: Schlüssel, 9 Uhr. Fuchs: kein Schlüssel, 7 Uhr.|Gnom: Schlüssel, 7 Uhr.",["Fuchs","Gnom","Gans"],2,"Nur der Gnom erfüllt beide Bedingungen.","Prüfe für jede Figur beide Regeln getrennt.","Gnom"],
    [26,"Das Buchentor verlangt ein Wort für etwas,|das im Garten blüht. Welches Schild stimmt?",["Blume","Blumme","Bluhme"],1,"Blume hat ein langes u und nur ein m.","Sprich das Wort und vergleiche die Länge des u mit dem u in Butter.","Blume"],
    [27,"Der Gnom hat 70 Gold. Neun Käsefallen kosten|je 7 Gold. Wie viel bleibt für ihn übrig?",["7","63","9"],1,"9 × 7 = 63. 70 − 63 = 7 Gold.","Rechne 10 × 7 minus einmal 7. Ziehe den Preis vom Geld ab.",7],
    [28,"84 Kristalle: 39 sind verhext.|Günther heilt 10 davon. Wie viele sind|jetzt unverhext?",["55","45","43"],1,"84 − 39 = 45. Dazu 10 ergibt 55.","Ermittle, wie viele anfangs unverhext sind. Füge die geheilten hinzu.",55],
    [29,"Ein Pilz wächst auf einem morschen Ast,|eine Eiche daneben. Was macht der Pilz|anders als die grüne Eiche?",["Er nutzt Licht","Er zersetzt Holz","Er jagt Mäuse"],2,"Pilze nehmen Nährstoffe aus organischem Material auf.","Vergleiche, wie beide Lebewesen ihre Nahrung erhalten.","Er zersetzt Holz"],
    [30,"Der Gnom hängt nasse Socken auf.|Das Wasser verdunstet. In welcher Form|gelangt es in die Luft?",["Wasserdampf","Wassertropfen","Eis"],1,"Flüssiges Wasser wird zu Wasserdampf.|Es gelangt in die Luft.","Denke an eine Pfütze, die ohne sichtbaren Abfluss immer kleiner wird.","Wasserdampf"],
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
# Additional authored variants from the already merged workshop 0.1.
# (site, prompt, options, correct, feedback, hint)
HUMOR_VARIANTS = [
    (6, "Der Gnom hüpft auf dem Thron. Ein Bewegungszauber braucht das Verb. Welches Wort wählt er?", ['Gnom', 'hüpft', 'der'], 2, '„Hüpft“ ist eine Verbform von „hüpfen“. Sie sagt hier, was der Gnom tut.', "Setze „ich“ vor die Grundform der möglichen Tunwörter. Welche Form lässt sich beugen?"),
    (6, "Die freche Gans schnarcht im Rat. Welches Wort beschreibt ihren Charakter?", ['freche', 'Gans', 'schnarcht'], 1, 'Adjektive beschreiben, wie etwas ist: Die Gans ist frech.', "Welche Wörter lassen sich steigern: ...er, am ...sten?"),
    (4, 'Die Biene summt um das Schild. Wie schreibt man das Tier richtig?', ['Bine', 'Biene', 'Bihne'], 2, 'Biene schreibt man mit ie. Das lange i wird oft ie geschrieben.', "Sprich das Tierwort. Bei einem langen i ist die häufigste Schreibung ie."),
    (4, 'Der Frosch ... laut ins Mikrofon. Wähle die richtige Form.', ['kwakt', 'quakt', 'quackt'], 2, 'Quakt gehört zu quaken. Den Laut kw schreibt man qu.', "Vergleiche den Anfang mit Qualle und Quelle; höre anschließend auf die Wortmitte."),
    (25, "Die Eule liefert Pizza um Mitternacht. Antibald ruft „Guten Morgen!“ Welche Tageszeit ist es wirklich?", ['mittags', 'nachts', 'morgens'], 2, 'Mitternacht liegt in der Nacht.', "Teile einen Tag in 24 Stunden ein. Mitternacht ist der Übergang zum nächsten Tag."),
    (25, "König Krümel brüllt: „Ich bin reich!“ Du findest seinen leeren Schatzkasten. Was weißt du wirklich sicher?", ['Er besitzt Gold.', 'Er ist arm.', 'Der Kasten ist leer.'], 3, 'Der leere Schatzkasten steht im Text. Ob Krümel anderswo Gold hat, wissen wir nicht.', "Unterscheide, was du selbst beobachtet hast, von dem, was jemand behauptet."),
    (9, "Der Apfelbaum hat sein Laub abgeworfen. Antibald ruft den Baumdoktor. Was ist im Herbst normal?", ['Er ist krank', 'Er macht Winterpause', 'Er ist erfroren'], 2, 'Viele Laubbäume werfen jedes Jahr im Herbst ihre Blätter ab und ruhen im Winter.', "Vergleiche Laubbäume im Sommer und im Winter. Was kehrt jedes Jahr wieder?"),
    (9, 'Frosch, Fledermaus und Amsel wollen in den Säugetierclub. Wer darf hinein?', ['Frosch', 'Fledermaus', 'Amsel'], 2, 'Fledermäuse säugen ihre Jungen mit Milch, obwohl sie fliegen können.', "Ein Säugetier säugt seine Jungen. Fliegen oder Eierlegen sind andere Merkmale."),
    (30, 'Antibald fängt eine Regenwolke im Glas. Wie kommt Wasser aus Wolken wieder auf die Erde?', ['als Regen', 'als Sand', 'als Rauch'], 1, 'Wolkentröpfchen werden größer und fallen als Regen oder Schnee.', "Denke an Wolkentröpfchen, die schwerer werden und schließlich herunterfallen."),
    (7, 'Antibald behauptet, Sterne seien kleine Lampen am Himmel. Was sind Sterne wirklich?', ['ferne Sonnen', 'Glühwürmchen', 'kleine Lampen'], 1, 'Sterne sind riesige leuchtende Sonnen, nur sehr weit weg.', "Entfernte Dinge wirken kleiner. Sterne liegen sehr weit außerhalb unseres Sonnensystems."),
    (24, 'Auf der Karte ist Norden oben. Die Burg ist links vom Wald. In welcher Richtung liegt sie vom Wald aus?', ['Osten', 'Westen', 'Süden'], 2, 'Ist Norden oben, liegt Westen links und Osten rechts.', "Zeichne einen Kompass mit Norden oben und ordne alle Richtungen zu."),
    (24, 'Du schaust nach Osten. Dann drehst du dich eine Vierteldrehung nach rechts. Wohin schaust du?', ['Norden', 'Süden', 'Westen'], 2, 'Rechts herum, also im Uhrzeigersinn, folgt auf Osten der Süden.', "Drehe dich mit dem Finger auf einer Windrose einmal um 90 Grad nach rechts."),
    (25, 'Der Gnom will wissen, wie man früher lebte. Was ist eine echte Quelle aus alter Zeit?', ['ein alter Brief', 'ein Zukunftsroman', 'ein Fantasiebild'], 1, 'Ein alter Brief stammt aus der damaligen Zeit und kann davon berichten.', "Unterscheide eine damalige Spur von einer später erfundenen Geschichte."),
    (13, "Im Gänserat stimmen 12 für ein Spiel und 8 dagegen. Wie viele Stimmen Unterschied gibt es?", ['4', '8', '20'], 1, '12 − 8 = 4 Stimmen Unterschied.', "Ordne acht Stimmen beider Seiten paarweise zu. Zähle den Überschuss."),
    (5, "Die Zwergen-Disco bleibt dunkel. Ein Kabel hängt lose. Welche Reparatur schließt den Stromkreis?", ['Kabel anschließen', 'Lampe anmalen', 'Batterie kühlen'], 1, 'Strom fließt nur in einem geschlossenen Stromkreis.', "Verfolge den Weg vom einen Pol der Batterie zur Lampe und wieder zurück."),
    (5, "Der Magnetgnom will seinen Magneten füttern. Welches Material kann der Magnet anziehen?", ['Eisen', 'Papier', 'Glas'], 1, 'Eisen wird von einem Magneten angezogen.', "Ein Magnet zieht bestimmte Metalle an. Ordne die drei Stoffe nach Material."),
    (23, "A bird says: 'I am an owl!' Was ist das für ein Tier?", ['eine Eule', 'ein Hund', 'eine Ente'], 1, 'Owl bedeutet Eule.', "Ein owl ist ein nachtaktiver Vogel. Vergleiche die Tierarten."),
    (23, "The fox sighs: 'I am hungry.' What does he need?", ['a pencil', 'food', 'a coat'], 2, '„Hungry“ bedeutet „hungrig“. Der Fuchs braucht etwas zu essen (food).', "„Hungry“ klingt ähnlich wie hungrig. Überlege, was Hunger stillt."),
    (23, "The goose shouts: 'Turn left!' Was bedeutet hier 'left'?", ['links', 'rechts', 'geradeaus'], 1, 'Bei „Turn left“ biegst du links ab.', "„Turn“ bedeutet abbiegen. Das Gegenstück zu left ist right."),
    (23, 'The duck has a party under the bridge. The fox is on it. Where is the duck?', ['auf der Brücke', 'unter der Brücke', 'neben der Brücke'], 2, 'Under bedeutet unter. Die Ente ist unter der Brücke.', "Zeichne eine Brücke und markiere „on“ und „under“ an verschiedenen Orten."),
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