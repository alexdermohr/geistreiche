"""Klasse-4-Rätselwerkstatt für Geistreiche 2.0.

Aufgaben für Klasse 4; native Lernhandlungen bleiben erhalten.
Redaktioneller Qualitätsstandard: RAETSELQUALITAET.md.
Zeilenumbrüche | entsprechen der Bühne. Gegnerkandidaten sind separat autorisiert.
"""
BASE = [
    [1,"12 Gänse tragen Kronen und 15 andere Hüte.|Wie viele Gänse sind es zusammen?",["25","27","29"],2,"12 + 15 = 27. Addiere erst 10, dann 5.","Rechne 12 + 10, dann + 5."],
    [2,"Vier hungrige Geister teilen 36 Käsewürfel.|Alle bekommen gleich viele.|Wie viele Würfel bekommt jeder?",["8","9","6"],2,"36 : 4 = 9, denn 4 × 9 = 36.","Welche Zahl mal 4 ergibt 36?"],
    [4,"Ein Frosch bestellt ein Glas Wasser.|Welche Schreibweise gehört aufs Schild?",["Wasser","Was ser","Waser"],1,"In Wasser folgt auf das kurze a ein ss.","Sprich das a in Wasser kurz."],
    [5,"Ein Geist tanzt 3 Runden à 4 Schritte.|Wie viele Schritte tanzt er insgesamt?",["7","12","9"],2,"4 + 4 + 4 = 12. Das ist 3 × 4.","Addiere dreimal 4."],
    [6,"Ein Geist verhext das Wort Maus.|Aus Maus wird Haus. Welcher Buchstabe ist neu?",["H","A","S"],1,"Nur der erste Buchstabe ändert sich.","Vergleiche Maus und Haus von links."],
    [7,"Antibald will die Nacht abschalten.|Warum wird es wirklich Nacht?",["Mond dreht sich","Erde dreht sich","Sonne erlischt"],2,"Die Erde dreht sich um ihre Achse.|Nachts zeigt unser Ort von der Sonne weg.","Die Sonne leuchtet weiter."],
    [9,"Antibald füttert Blumen mit Steinen.|Was brauchen grüne Pflanzen zum Wachsen?",["Licht + Wasser","Nur Steine","Kein Wasser"],1,"Pflanzen brauchen Licht und Wasser,|außerdem Luft und Nährstoffe.","Was fehlt einer Pflanze im Dunkeln?"],
    [10,"Die Gans mischt 3 Liter und 500 ml Saft.|Wie viele Milliliter sind das?",["350 ml","3500 ml","3005 ml"],2,"3 Liter = 3000 ml. Plus 500 sind 3500.","1 Liter = 1000 ml."],
]
ALT = [
    [1,"18 Muffins im Schrank, 24 im Hut.|Wie viele sind es zusammen?",["42","32","44"],1,"18 + 20 = 38; plus 4 ergibt 42.","Zerlege 24 in 20 und 4.",42],
    [2,"Sechs Oktopusse teilen sich 48 Socken.|Alle bekommen gleich viele.|Wie viele Socken bekommt jeder?",["6","7","8"],3,"48 : 6 = 8. Probe: 6 × 8 = 48.","Welche Zahl mal 6 ergibt 48?",8],
    [4,"Der Gnom schreibt das Schild für|eine Katze. Welche Schreibweise stimmt?",["Kaze","Katze","Kattse"],2,"Nach dem kurzen a steht hier tz.","Sprich Katze: Das a ist kurz.","Katze"],
    [5,"4 Geister machen je 6 Purzelbäume.|Wie viele Purzelbäume sind das?",["10","24","20"],2,"6 + 6 + 6 + 6 = 24, also 4 × 6.","Viermal 6, nicht 4 plus 6.",24],
    [6,"Ein Zauber macht aus Hase eine Nase.|Welcher Buchstabe ist neu?",["S","A","N"],3,"N ersetzt H. Der Rest bleibt gleich.","Vergleiche den ersten Buchstaben.","N"],
    [7,"Der Mond ist keine riesige Nachtlampe.|Warum sehen wir ihn?",["Eigene Lampe","Sonnenlicht","Er ist aus Feuer"],2,"Sonnenlicht wird vom Mond reflektiert.","Welche Lichtquelle beleuchtet ihn?","Sonnenlicht"],
    [9,"Eine Pflanze trägt Gummistiefel.|Welcher Stoff gelangt über ihre Wurzeln hinein?",["Licht","Wasser","Steine"],2,"Wurzeln nehmen Wasser und Nährstoffe auf.","Was saugt eine Wurzel aus feuchter Erde?","Wasser"],
    [10,"2 Liter und 250 ml Geisterlimonade.|Wie viele Milliliter sind das?",["2250 ml","2500 ml","225 ml"],1,"2000 + 250 = 2250 ml.","Wandle zuerst 2 Liter in ml um.","2250 ml"],
]
EXTRA = [
    [11,"7 Mühlen mahlen je 6 Säcke Mehl.|Wie viele Säcke bekommt die Muffinbank?",["41","42","48"],2,"7 × 6 = 42. Sieben Sechsergruppen.","Rechne 5 × 6 und 2 × 6.",42],
    [12,"37 Zwerge warten. 28 kommen dazu.|10 gehen zum Klo. Wie viele warten noch?",["55","65","75"],1,"37 + 28 = 65. 65 − 10 = 55.","Addiere zuerst die Ankommenden.",55],
    [13,"Der Wachcode lautet: 2, 4, 6, 8, ...|Die Abstände sind gleich. Welche Zahl folgt?",["9","10","12"],2,"8 + 2 = 10. Der Abstand ist immer 2.","Wie viel kommt von 4 bis 6 dazu?","10"],
    [14,"Ein Eisgeist steht in der warmen Küche.|Was passiert mit seinem Eishelm?",["Er schmilzt","Er wird Holz","Er wird Salz"],1,"Eis wird bei Wärme zu flüssigem Wasser.","Was passiert mit Eiswürfeln im Glas?","Er schmilzt"],
    [15,"Antibald glaubt, der Mond umkreist ihn.|Was umkreist der Mond wirklich?",["Die Erde","Den Mars","Antibald"],1,"Der Mond ist der natürliche Begleiter|der Erde und umkreist sie.","Denke an unseren Planeten.","Die Erde"],
    [16,"8 Glocken läuten je 5-mal. Der Gnom|verpasst 3 Töne. Wie viele hört er?",["37","40","43"],1,"8 × 5 = 40. 40 − 3 = 37.","Erst alle Töne zählen, dann 3 abziehen.",37],
    [17,"Der schlafende Gnom schnarcht.|Welches Wort sagt, wie der Gnom ist?",["Gnom","schlafende","schnarcht"],2,"„schlafende“ beschreibt den Gnom.|Das Wort ist hier ein Adjektiv.","Wie ist der Gnom?","schlafende"],
    [18,"Ein Drache hat 63 Zähne und verliert 27.|Wie viele Zähne bleiben ihm?",["46","34","36"],3,"63 − 20 = 43; 43 − 7 = 36.","Zerlege 27 in 20 und 7.",36],
    [19,"Der Gnom hat einen Rat und ein Rad.|Welche Mehrzahl zeigt das d von Rad?",["Räder","Räte","Ratten"],1,"Rad wird zu Räder. So hörst du das d.","Verlängere das Wort.","Räder"],
    [20,"Troll-Code: 3, 5, 8, 10, ...|Immer abwechselnd +2 und +3. Was folgt?",["13","14","15"],1,"Nach +2 kommt +3: 10 + 3 = 13.","Die letzten Schritte waren +3, +2.","13"],
    [21,"Der Geist ruft: Gestern ... ich müde.|Welche Verbform gehört in die Lücke?",["bin","war","sein"],2,"Gestern war ich müde. War ist Vergangenheit.","Gestern bedeutet: in der Vergangenheit.","war"],
    [22,"Zwei gleiche Pflanzen, gleich viel Wasser.|Eine steht im Licht, eine im Dunkeln.|Welchen Einfluss prüfen wir?",["Wasser","Licht","Topfgröße"],2,"Nur das Licht wird verändert.|So prüfen wir seinen Einfluss.","Welche Bedingung ist verschieden?","Licht"],
    [23,"„Liebe Gans, du bist eingeladen!“|Welches Wort ist hier ein Nomen?",["Liebe","bist","Gans"],3,"Gans bezeichnet ein Lebewesen.|Nomen werden großgeschrieben.","Welches Wort bezeichnet ein Tier?","Gans"],
    [24,"Du schaust nach Norden. Dreh dich ein Viertel|nach links, dann eine halbe Runde weiter.|Wohin schaust du jetzt?",["Osten","Westen","Süden"],1,"Links ist Westen. Umdrehen führt nach Osten.","Stell dir eine Windrose vor.","Osten"],
    [25,"Muffins gibt es nur in der Küche.|Gans und Fuchs sind am Tor, Gnom in der Küche.|Wer ist schon dort, wo es Muffins gibt?",["Fuchs","Gnom","Gans"],2,"Nur der Gnom ist dort, wo es Muffins gibt.","Verbinde Ort der Muffins und der Figuren.","Gnom"],
    [26,"Der Gnom will ein Blumenschild schreiben.|Welche Schreibweise ist richtig?",["Blume","Blumme","Bluhme"],1,"Blume hat ein langes u und ein m.","Sprich das u in Blume lang.","Blume"],
    [27,"Der Gnom hat 70 Gold. Er kauft 9 Stück Käse|für je 7 Gold. Wie viel bleibt übrig?",["7","63","9"],1,"9 × 7 = 63. 70 − 63 = 7 Gold.","Berechne zuerst den Gesamtpreis.",7],
    [28,"Von 84 Kristallen sind 39 verhext.|Die Gans heilt 10 davon. Wie viele|sind jetzt nicht verhext?",["55","45","43"],1,"84 − 39 = 45. Dazu 10 ergibt 55.","Erst die unverhexten Kristalle zählen.",55],
    [29,"Ein Pilz will in den Pflanzenclub.|Zu welcher Gruppe gehören Pilze?",["Tiere","Pflanzen","Eigenes Reich"],3,"Pilze bilden ein eigenes Reich.|Sie sind keine Pflanzen oder Tiere.","Pilze betreiben keine Fotosynthese.","Eigenes Reich"],
    [30,"Der Gnom hängt nasse Socken auf.|Was entsteht, wenn das Wasser verdunstet?",["Wasserdampf","Sand","Salz"],1,"Flüssiges Wasser wird zu Wasserdampf.|Es gelangt in die Luft.","Wasser kann gasförmig werden.","Wasserdampf"],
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
HUMOR_VARIANTS = [
    (6, 'Der Gnom hüpft auf dem Thron. Welches Wort ist ein Verb?', ['Gnom', 'hüpft', 'der'], 2, '„Hüpft“ ist eine Verbform von „hüpfen“. Sie sagt hier, was der Gnom tut.'),
    (6, 'Die freche Gans schnarcht im Rat. Welches Wort ist ein Adjektiv?', ['freche', 'Gans', 'schnarcht'], 1, 'Adjektive beschreiben, wie etwas ist.'),
    (4, 'Der Gnom sucht seinen Wauwau. Welches Wort gehört richtig aufs Schild?', ['Hunt', 'Hund', 'Hond'], 2, 'Hund: Verlängere zu Hunde, dann hörst du d.'),
    (4, 'Der Frosch ... laut ins Mikrofon. Wähle die richtige Form.', ['kwakt', 'quakt', 'quackt'], 2, 'Quakt gehört zu quaken.'),
    (25, 'Die Eule liefert Pizza bei Mondschein. Welche Tageszeit liegt nahe?', ['mittags', 'nachts', 'morgens'], 2, 'Mondschein ist hier ein Hinweis auf die Nacht.'),
    (25, "König Krümel brüllt: 'Ich bin reich!' Sein Schatzkasten ist leer. Was ist belegt?", ['Er besitzt Gold.', 'Er ist arm.', 'Der Schatzkasten ist leer.'], 3, 'Der leere Schatzkasten steht im Text. Für eine Aussage über den ganzen Besitz fehlen weitere Belege.'),
    (9, 'Antibald will Pflanzen züchten. Was brauchen grüne Pflanzen zum Wachsen?', ['Licht und Wasser', 'nur Sand', 'nur Zucker'], 1, 'Licht und Wasser sind wichtige Voraussetzungen.'),
    (9, 'Drei Tiere wollen in den Säugetierclub. Wer darf hinein?', ['Frosch', 'Igel', 'Amsel'], 2, 'Igel säugen ihre Jungen.'),
    (30, 'Der Gnom bewacht eine Pfütze. Das Wasser verdunstet. Was entsteht?', ['Wasserdampf', 'Eis', 'Sand'], 1, 'Flüssiges Wasser wird gasförmig.'),
    (7, 'Antibald behauptet, er schalte die Nacht an. Was verursacht Tag und Nacht wirklich?', ['Wolken', 'der Mond', 'die Drehung der Erde'], 3, 'Die Erde dreht sich um ihre Achse.'),
    (24, 'Die Gans schaut nach Norden. Wo liegt die entgegengesetzte Himmelsrichtung?', ['Westen', 'Süden', 'Osten'], 2, 'Nord und Süd liegen gegenüber.'),
    (24, 'Du schaust nach Norden. Eine Vierteldrehung nach rechts zur Gans. Wohin schaust du?', ['Westen', 'Osten', 'Süden'], 2, 'Eine Vierteldrehung im Uhrzeigersinn führt von Norden nach Osten.'),
    (13, 'Eine Zeitmaschine ist kaputt. Was kann als historische Quelle helfen?', ['eine erfundene Zukunft', 'ein alter Brief', 'eine Fantasiefigur'], 2, 'Ein alter Brief kann über vergangene Zeiten berichten.'),
    (13, 'Im Gänserat: 12 Kinder sind für ein Spiel, 8 dagegen. Welche Seite hat mehr Stimmen?', ['dagegen', 'dafür', 'Gleichstand'], 2, '12 ist größer als 8. Mehr Kinder sind dafür.'),
    (5, 'Ein Zwerg baut eine Klingel. Welches Material leitet Strom gut?', ['trockenes Holz', 'Kupfer', 'Kunststoff'], 2, 'Kupfer ist ein guter elektrischer Leiter.'),
    (5, 'Der Magnetgnom will seinen Magneten füttern. Welches Material zieht der Magnet an?', ['Eisen', 'Papier', 'Glas'], 1, 'Eisen wird von einem Magneten angezogen.'),
    (20, "A bird says: 'I am an owl!' Was ist das für ein Tier?", ['eine Eule', 'ein Hund', 'eine Ente'], 1, 'Owl bedeutet Eule.'),
    (20, "The fox sighs: 'I am hungry.' What does he need?", ['a pencil', 'food', 'a coat'], 2, '„Hungry“ bedeutet „hungrig“. Der Fuchs braucht etwas zu essen (food).'),
    (23, "The goose shouts: 'Turn left!' Was bedeutet hier 'left'?", ['links', 'rechts', 'geradeaus'], 1, 'Bei „Turn left“ biegst du links ab.'),
    (23, 'The duck has a party under the bridge. The fox is on it. Where is the duck?', ['auf der Brücke', 'unter der Brücke', 'neben der Brücke'], 2, 'Under bedeutet unter. Die Ente ist unter der Brücke.'),
    (18, 'Die Tanzgans geht ein Feld rechts, dann eins links. Wo endet ihr Tanz?', ['rechts vom Start', 'links vom Start', 'am Start'], 3, 'Die Schritte heben sich auf.'),
    (18, 'Die Gans will 2 Felder nach rechts und 1 nach oben. Rechts neben ihr ist ein Felsen. Welcher Weg ist frei?', ['rechts, rechts, oben', 'oben, rechts, rechts', 'rechts, oben, rechts'], 2, 'Geh zuerst nach oben, dann zweimal nach rechts. So umgehst du den Felsen.'),
]
