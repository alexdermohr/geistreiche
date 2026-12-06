"""Klasse-4-Rätselwerkstatt für Geistreiche 2.0.

Nur Leser-Aufgaben; Vorlese-/Einsteigerpfad und native Lernhandlungen bleiben erhalten.
Zeilenumbrüche | entsprechen der Bühne. Gegnerkandidaten sind separat autorisiert.
"""
BASE = [
    [1,"12 Gänse tragen Kronen, 15 tragen Hüte.|Wie viele Gänse sind es zusammen?",["25","27","29"],2,"12 + 15 = 27. Addiere erst 10, dann 5.","Rechne 12 + 10, dann + 5."],
    [3,"36 Käsewürfel für 4 hungrige Geister.|Alle bekommen gleich viel. Wie viel?",["8","9","6"],2,"36 : 4 = 9, denn 4 × 9 = 36.","Welche Zahl mal 4 ergibt 36?"],
    [7,"Ein Frosch bestellt ein Glas Wasser.|Welche Schreibweise gehört aufs Schild?",["Wasser","Was ser","Waser"],1,"In Wasser folgt auf das kurze a ein ss.","Sprich das a in Wasser kurz."],
    [9,"Ein Geist tanzt 3 Runden à 4 Schritte.|Wie viele Schritte tanzt er insgesamt?",["7","12","9"],2,"4 + 4 + 4 = 12. Das ist 3 × 4.","Addiere dreimal 4."],
    [11,"Ein Geist verhext das Wort Maus.|Aus Maus wird Haus. Neuer Buchstabe?",["H","A","S"],1,"Nur der erste Buchstabe ändert sich.","Vergleiche Maus und Haus von links."],
    [13,"Brokkolbert will die Nacht abschalten.|Warum wird es wirklich Nacht?",["Mond dreht sich","Erde dreht sich","Sonne erlischt"],2,"Die Erde dreht sich um ihre Achse.|Nachts zeigt unser Ort von der Sonne weg.","Die Sonne leuchtet weiter."],
    [17,"Brokkolbert füttert Blumen mit Steinen.|Was brauchen grüne Pflanzen zum Wachsen?",["Licht + Wasser","Nur Steine","Kein Wasser"],1,"Pflanzen brauchen Licht und Wasser,|außerdem Luft und Nährstoffe.","Was fehlt einer Pflanze im Dunkeln?"],
    [19,"Die Gans mischt 3 Liter und 500 ml Saft.|Wie viele Milliliter sind das?",["350 ml","3500 ml","3005 ml"],2,"3 Liter = 3000 ml. Plus 500 sind 3500.","1 Liter = 1000 ml."],
]
ALT = [
    [1,"18 Muffins im Schrank, 24 im Hut.|Wie viele sind es zusammen?",["42","32","44"],1,"18 + 20 = 38; plus 4 ergibt 42.","Zerlege 24 in 20 und 4.",42],
    [3,"48 Socken für 6 Oktopusse, gleich viele.|Wie viele Socken bekommt jeder?",["6","7","8"],3,"48 : 6 = 8. Probe: 6 × 8 = 48.","Welche Zahl mal 6 ergibt 48?",8],
    [7,"Der Gnom schreibt das Schild für|eine Katze. Welche Schreibweise stimmt?",["Kaze","Katze","Kattse"],2,"Nach dem kurzen a steht hier tz.","Sprich Katze: Das a ist kurz.","Katze"],
    [9,"4 Geister machen je 6 Purzelbäume.|Wie viele Purzelbäume sind das?",["10","24","20"],2,"6 + 6 + 6 + 6 = 24, also 4 × 6.","Viermal 6, nicht 4 plus 6.",24],
    [11,"Ein Zauber macht aus Hase eine Nase.|Welcher Buchstabe ist neu?",["S","A","N"],3,"N ersetzt H. Der Rest bleibt gleich.","Vergleiche den ersten Buchstaben.","N"],
    [13,"Der Mond ist keine riesige Nachtlampe.|Warum sehen wir ihn?",["Eigene Lampe","Sonnenlicht","Er ist aus Feuer"],2,"Sonnenlicht wird vom Mond reflektiert.","Welche Lichtquelle beleuchtet ihn?","Sonnenlicht"],
    [17,"Eine Pflanze trägt Gummistiefel.|Welcher Stoff gelangt über ihre Wurzeln hinein?",["Licht","Wasser","Steine"],2,"Wurzeln nehmen Wasser und Nährstoffe auf.","Was saugt eine Wurzel aus feuchter Erde?","Wasser"],
    [19,"2 Liter und 250 ml Geisterlimonade.|Wie viele Milliliter sind das?",["2250 ml","2500 ml","225 ml"],1,"2000 + 250 = 2250 ml.","Wandle zuerst 2 Liter in ml um.","2250 ml"],
]
EXTRA = [
    [11,"7 Mühlen mahlen je 6 Säcke Mehl.|Wie viele Säcke bekommt die Muffinbank?",["41","42","48"],2,"7 × 6 = 42. Sieben Sechsergruppen.","Rechne 5 × 6 und 2 × 6.",42],
    [12,"37 Zwerge warten. 28 kommen dazu.|10 gehen zum Klo. Wie viele warten noch?",["55","65","75"],1,"37 + 28 = 65. 65 − 10 = 55.","Addiere zuerst die Ankommenden.",55],
    [13,"Wachcode: 2, 4, 6, 8, ...|Der Abstand bleibt gleich. Was folgt?",["9","10","12"],2,"8 + 2 = 10. Der Abstand ist immer 2.","Wie viel kommt von 4 bis 6 dazu?","10"],
    [14,"Ein Eisgeist steht in der warmen Küche.|Was passiert mit seinem Eishelm?",["Er schmilzt","Er wird Holz","Er wird Salz"],1,"Eis wird bei Wärme zu flüssigem Wasser.","Was passiert mit Eiswürfeln im Glas?","Er schmilzt"],
    [15,"Brokkolbert glaubt, der Mond umkreist ihn.|Was umkreist der Mond wirklich?",["Die Erde","Den Mars","Brokkolbert"],1,"Der Mond ist der natürliche Begleiter|der Erde und umkreist sie.","Denke an unseren Planeten.","Die Erde"],
    [16,"8 Glocken läuten je 5-mal. Der Gnom|verpasst 3 Töne. Wie viele hört er?",["37","40","43"],1,"8 × 5 = 40. 40 − 3 = 37.","Erst alle Töne zählen, dann 3 abziehen.",37],
    [17,"Der schlafende Gnom schnarcht.|Welches Wort sagt, wie der Gnom ist?",["Gnom","schlafende","schnarcht"],2,"Schlafende beschreibt den Gnom.|Es ist hier ein Adjektiv.","Wie ist der Gnom?","schlafende"],
    [18,"Ein Drache hat 63 Zähne, verliert 27.|Wie viele Zähne bleiben ihm?",["46","34","36"],3,"63 − 20 = 43; 43 − 7 = 36.","Zerlege 27 in 20 und 7.",36],
    [19,"Der Gnom hat einen Rat und ein Rad.|Welche Mehrzahl zeigt das d von Rad?",["Räder","Räte","Ratten"],1,"Rad wird zu Räder. So hörst du das d.","Verlängere das Wort.","Räder"],
    [20,"Troll-Code: 3, 5, 8, 10, ...|Immer abwechselnd +2 und +3. Was folgt?",["13","14","15"],1,"Nach +2 kommt +3: 10 + 3 = 13.","Die letzten Schritte waren +3, +2.","13"],
    [21,"Der Geist ruft: Gestern ... ich müde.|Welche Verbform gehört in die Lücke?",["bin","war","sein"],2,"Gestern war ich müde. War ist Vergangenheit.","Gestern bedeutet: in der Vergangenheit.","war"],
    [22,"Zwei gleiche Pflanzen, gleich viel Wasser.|Eine steht im Licht, eine im Dunkeln.|Welchen Einfluss prüfen wir?",["Wasser","Licht","Topfgröße"],2,"Nur das Licht wird verändert.|So prüfen wir seinen Einfluss.","Welche Bedingung ist verschieden?","Licht"],
    [23,"Ein Brief beginnt: Liebe Gans, ...|Welches Wort ist ein Nomen?",["liebe","fliegen","Gans"],3,"Gans bezeichnet ein Lebewesen.|Nomen werden großgeschrieben.","Welches Wort bezeichnet ein Tier?","Gans"],
    [24,"Blick nach Norden. Vierteldrehung links,|dann halbe Drehung. Wo schaust du hin?",["Osten","Westen","Süden"],1,"Links ist Westen. Umdrehen führt nach Osten.","Stell dir eine Windrose vor.","Osten"],
    [25,"Muffins gibt es nur in der Küche.|Gans und Fuchs sind am Tor, Gnom in der Küche.|Wer kann in der Küche Muffins holen?",["Fuchs","Gnom","Gans"],2,"Nur der Gnom ist dort, wo es Muffins gibt.","Verbinde Ort der Muffins und der Figuren.","Gnom"],
    [26,"Der Gnom will ein Blumenschild schreiben.|Welche Schreibweise ist richtig?",["Blume","Blumme","Bluhme"],1,"Blume hat ein langes u und ein m.","Sprich das u in Blume lang.","Blume"],
    [27,"Der Gnom hat 70 Gold. Er kauft 9 Käse|für je 7 Gold. Wie viel bleibt übrig?",["7","63","9"],1,"9 × 7 = 63. 70 − 63 = 7 Gold.","Erst den Preis aller Käse berechnen.",7],
    [28,"84 Kristalle: 39 sind verhext.|Die Gans heilt 10 davon. Wie viele|sind jetzt nicht verhext?",["55","45","43"],1,"84 − 39 = 45. Dazu 10 ergibt 55.","Erst die unverhexten Kristalle zählen.",55],
    [29,"Ein Pilz will in den Pflanzenclub.|Zu welcher Gruppe gehören Pilze?",["Tiere","Pflanzen","Eigenes Reich"],3,"Pilze bilden ein eigenes Reich.|Sie sind keine Pflanzen oder Tiere.","Pilze betreiben keine Fotosynthese.","Eigenes Reich"],
    [30,"Der Gnom hängt nasse Socken auf.|Was entsteht, wenn das Wasser verdunstet?",["Wasserdampf","Sand","Salz"],1,"Flüssiges Wasser wird zu Wasserdampf.|Es gelangt in die Luft.","Wasser kann gasförmig werden.","Wasserdampf"],
]

def apply(tasks, site_tasks, alt_tasks, ai_variants):
    changed = set()
    def replace(task_id, row, update_ai):
        _, prompt, options, correct, feedback, hint, *candidate = row
        assert task_id not in changed and not 21 <= task_id <= 26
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
        tasks[task_id-1] = (prompt, options, correct, feedback, hint, prompt.replace("|", " "))
        changed.add(task_id)
    for row in BASE:
        replace(row[0], row, False)
    for row in ALT:
        replace(alt_tasks[row[0]-1], row, True)
    for row in EXTRA:
        replace(site_tasks[2*(row[0]-1)], row, True)
    assert len(changed) == 36
    return changed
