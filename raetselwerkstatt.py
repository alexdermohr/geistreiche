"""Klasse-4-Rätselwerkstatt für Geistreiche 2.0.

Aufgaben für Klasse 4; native Lernhandlungen bleiben erhalten.
Redaktioneller Qualitätsstandard: RAETSELQUALITAET.md.
Zeilenumbrüche | entsprechen der Bühne. Gegnerkandidaten sind separat autorisiert.
"""
BASE = [
    [1,"Eine Gans klaut 12 Kronen, die andere 15.|Wie viele muss der König zurückholen?",["25","27","29"],2,"12 + 15 = 27. Addiere erst 10, dann 5.","Rechne 12 + 10, dann + 5."],
    [2,"Vier Käsegeister bauen gleich hohe Türme|aus 36 Würfeln. Wie viele Würfel pro Turm?",["8","9","6"],2,"36 : 4 = 9, denn 4 × 9 = 36.","Welche Zahl mal 4 ergibt 36?"],
    [4,"Das Zaubertor hat Durst! Welches Wort|für das, was aus dem Hahn kommt, öffnet es?",["Wasser","Waser","Wahser"],1,"In Wasser folgt auf das kurze a ein ss.","Ist das a kurz oder lang? Nach kurzem a folgen oft zwei gleiche Buchstaben."],
    [5,"Der Runenroboter tanzt 3 Runden|mit je 4 Schritten. Wie viele Schritte sind es?",["7","12","9"],2,"4 + 4 + 4 = 12. Das ist 3 × 4.","Addiere dreimal 4."],
    [6,"Aus M-A-U-S soll per Zauber ein Gebäude|werden. Nur M darf weg. Welche Rune setzt du ein?",["H","A","S"],1,"Nur der erste Buchstabe ändert sich.","Vergleiche Maus und Haus von links."],
    [7,"Antibald verkauft einen Ausschaltknopf für|die Sonne. Warum wird es bei uns wirklich Nacht?",["Mond dreht sich","Erde dreht sich","Sonne erlischt"],2,"Die Erde dreht sich um ihre Achse.|Nachts zeigt unser Ort von der Sonne weg.","Die Sonne leuchtet weiter."],
    [9,"Das Pflanzenhotel ist voll. Welches Zimmer|bietet einer grünen Pflanze, was sie braucht?",["Licht + Wasser","Licht ohne Wasser","Dunkel + Wasser"],1,"Pflanzen brauchen Licht und Wasser,|außerdem Luft und Nährstoffe.","Was fehlt einer Pflanze im Dunkeln?"],
    [10,"Günthers Tank fasst 3 Liter und 500 ml.|Das Display kennt nur ml. Was muss es zeigen?",["350 ml","3500 ml","3005 ml"],2,"3 Liter = 3000 ml. Plus 500 sind 3500.","1 Liter = 1000 ml."],
]
ALT = [
    [1,"Zwei Gänse verstecken 18 und 24 Muffins|in Hüten. Wie viele Muffins retten wir?",["42","32","44"],1,"18 + 20 = 38; plus 4 ergibt 42.","Zerlege 24 in 20 und 4.",42],
    [2,"Sechs Oktopusse wollen Socken tauschen.|48 Socken werden gerecht verteilt.|Wie viele bekommt jeder?",["6","7","8"],3,"48 : 6 = 8. Probe: 6 × 8 = 48.","Welche Zahl mal 6 ergibt 48?",8],
    [4,"Das Tor verlangt den Namen des Tiers,|das miaut. Welches Schild ist richtig?",["Kaze","Katze","Kattse"],2,"Nach dem kurzen a steht hier tz.","Sprich das Wort langsam: Ist das a kurz oder lang?","Katze"],
    [5,"Vier Geister machen je 6 Purzelbäume.|Was zeigt der Purzelbaum-Zähler am Ende?",["10","24","20"],2,"6 + 6 + 6 + 6 = 24, also 4 × 6.","Viermal 6, nicht 4 plus 6.",24],
    [6,"Der Wortzauber soll aus Hase Nase machen.|Nur H darf weg. Welche Rune ersetzt es?",["S","A","N"],3,"N ersetzt H. Der Rest bleibt gleich.","Vergleiche den ersten Buchstaben.","N"],
    [7,"Antibald will die Batterie im Mond wechseln.|Warum sehen wir den Mond eigentlich?",["Eigene Lampe","Sonnenlicht","Licht der Erde"],2,"Sonnenlicht wird vom Mond reflektiert.","Welche Lichtquelle beleuchtet ihn?","Sonnenlicht"],
    [9,"Die Pflanze trägt Gummistiefel! Welchen Stoff|nimmt sie trotzdem aus feuchter Erde auf?",["Licht","Wasser","Steine"],2,"Wurzeln nehmen Wasser und Nährstoffe auf.","Was saugt eine Wurzel aus feuchter Erde?","Wasser"],
    [10,"Günther füllt 2 Liter und 250 ml in den Tank.|Das Display kennt nur ml. Was zeigt es?",["2250 ml","2500 ml","225 ml"],1,"2000 + 250 = 2250 ml.","Wandle zuerst 2 Liter in ml um.","2250 ml"],
]
EXTRA = [
    [11,"Sieben Mühlen liefern je sechs Mehlsäcke|für ein riesiges Muffinfest. Wie viele Säcke?",["41","42","48"],2,"7 × 6 = 42. Sieben Sechsergruppen.","Rechne 5 × 6 und 2 × 6.",42],
    [12,"37 Zwerge warten vor dem Tor. 28 kommen dazu.|10 müssen aufs Klo. Wie viele warten noch?",["55","65","75"],1,"37 + 28 = 65. 65 − 10 = 55.","Addiere zuerst die Ankommenden.",55],
    [13,"Die Wachlampen blinken bei 2, 4, 6, 8, ...|Die Abstände sind gleich. Was blinkt danach?",["9","10","12"],2,"8 + 2 = 10. Der Abstand ist immer 2.","Wie viel kommt von 4 bis 6 dazu?","10"],
    [14,"Der Eisgeist stellt seinen Eishelm auf den|warmen Herd. Was passiert mit dem Helm?",["Er schmilzt","Er gefriert","Er bleibt gleich"],1,"Eis wird bei Wärme zu flüssigem Wasser.","Was passiert mit Eiswürfeln im Glas?","Er schmilzt"],
    [15,"Antibald will den Mond als eigenen Begleiter.|Welchen Planeten umkreist er wirklich?",["Die Erde","Den Mars","Antibald"],1,"Der Mond ist der natürliche Begleiter|der Erde und umkreist sie.","Der Mond ist ein Begleiter. Wen sehen wir ihn nachts begleiten?","Die Erde"],
    [16,"8 Glocken schlagen je 5-mal. Der Gnom niest|bei 3 Schlägen. Wie viele Schläge hört er?",["37","40","43"],1,"8 × 5 = 40. 40 − 3 = 37.","Erst alle Töne zählen, dann 3 abziehen.",37],
    [17,"Der müde Gnom schnarcht. Der Schlafzauber|braucht das Wort, das den Gnom beschreibt.|Welches Wort ist das?",["Gnom","müde","schnarcht"],2,"„müde“ beschreibt den Gnom.|Es ist ein Adjektiv.","Frage: Wie ist der Gnom?","müde"],
    [18,"Der Drache hatte 63 Zähne. Beim Zahnarzt|verliert er 27. Wie viele hat er noch?",["46","34","36"],3,"63 − 20 = 43; 43 − 7 = 36.","Zerlege 27 in 20 und 7.",36],
    [19,"Der Gnom braucht ein Rad, keinen Rat.|Welche Mehrzahl zeigt das d von Rad?",["Räder","Räte","Ratten"],1,"Rad wird zu Räder. So hörst du das d.","Verlängere das Wort.","Räder"],
    [20,"Das Höhlentor blinkt: 3, 5, 8, 10, 13, 15.|Zwei Schritte wechseln sich ab.|Welche Zahl öffnet das Tor?",["17","18","20"],2,"Abwechselnd +2 und +3:|15 + 3 = 18.","Schreibe die Abstände zwischen den Zahlen auf.","18"],
    [21,"Die Zeitmaschine spinnt: Heute bin ich müde.|Gestern ... ich müde. Welches Wort passt?",["bin","war","sein"],2,"Gestern war ich müde. War ist Vergangenheit.","Gestern bedeutet: in der Vergangenheit.","war"],
    [22,"Zwei gleiche Pflanzen, gleich viel Wasser.|Nur eine steht im Licht. Welchen Einfluss|untersucht der Gnom mit diesem Versuch?",["Wasser","Licht","Topfgröße"],2,"Nur das Licht wird verändert.|So prüfen wir seinen Einfluss.","Welche Bedingung ist verschieden?","Licht"],
    [23,"Die Gans liest einen Zauberbrief:|„Du bist eingeladen, liebe Gans!“|Welches Wort ist hier ein Nomen?",["liebe","bist","Gans"],3,"Gans bezeichnet ein Lebewesen.|Nomen werden großgeschrieben.","Welches Wort bezeichnet ein Tier?","Gans"],
    [24,"Günther blickt nach Norden. Eine Vierteldrehung|links, dann eine halbe Runde weiter.|Wohin blickt er nun?",["Osten","Westen","Süden"],1,"Links ist Westen. Umdrehen führt nach Osten.","Stell dir eine Windrose vor.","Osten"],
    [25,"Muffindetektiv! Gans und Fuchs stehen am Tor,|der Gnom in der Küche. Nur dort gibt es Muffins.|Wer ist schon am Ziel?",["Fuchs","Gnom","Gans"],2,"Nur der Gnom ist dort, wo es Muffins gibt.","Verbinde Ort der Muffins und der Figuren.","Gnom"],
    [26,"Das Buchentor verlangt ein Wort für etwas,|das im Garten blüht. Welches Schild stimmt?",["Blume","Blumme","Bluhme"],1,"Blume hat ein langes u und nur ein m.","Sprich langsam: Ist das u lang oder kurz?","Blume"],
    [27,"Der Gnom hat 70 Gold. Neun Käsefallen kosten|je 7 Gold. Wie viel bleibt für ihn übrig?",["7","63","9"],1,"9 × 7 = 63. 70 − 63 = 7 Gold.","Berechne zuerst den Gesamtpreis.",7],
    [28,"84 Kristalle: 39 sind verhext.|Günther heilt 10 davon. Wie viele sind|jetzt unverhext?",["55","45","43"],1,"84 − 39 = 45. Dazu 10 ergibt 55.","Erst die unverhexten Kristalle zählen.",55],
    [29,"Ein Pilz will in den Pflanzenclub. Die Eiche|ruft: Falscher Club! Zu welcher Gruppe|gehören Pilze?",["Tiere","Pflanzen","Eigenes Reich"],3,"Pilze bilden ein eigenes Reich.|Sie sind keine Pflanzen oder Tiere.","Können Pilze laufen? Sind sie grün und brauchen Licht?","Eigenes Reich"],
    [30,"Der Gnom hängt nasse Socken auf.|Das Wasser verdunstet. In welcher Form|gelangt es in die Luft?",["Wasserdampf","Wassertropfen","Eis"],1,"Flüssiges Wasser wird zu Wasserdampf.|Es gelangt in die Luft.","Wasser kann gasförmig werden.","Wasserdampf"],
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
    (6, "Der Gnom hüpft auf dem Thron. Ein Bewegungszauber braucht das Verb. Welches Wort wählt er?", ['Gnom', 'hüpft', 'der'], 2, '„Hüpft“ ist eine Verbform von „hüpfen“. Sie sagt hier, was der Gnom tut.', 'Frage: Was tut der Gnom?'),
    (6, "Die freche Gans schnarcht im Rat. Welches Wort beschreibt ihren Charakter?", ['freche', 'Gans', 'schnarcht'], 1, 'Adjektive beschreiben, wie etwas ist: Die Gans ist frech.', 'Frage: Wie ist die Gans?'),
    (4, 'Die Biene summt um das Schild. Wie schreibt man das Tier richtig?', ['Bine', 'Biene', 'Bihne'], 2, 'Biene schreibt man mit ie. Das lange i wird oft ie geschrieben.', 'Das i ist lang. Wie schreibt man ein langes i meistens?'),
    (4, 'Der Frosch ... laut ins Mikrofon. Wähle die richtige Form.', ['kwakt', 'quakt', 'quackt'], 2, 'Quakt gehört zu quaken. Den Laut kw schreibt man qu.', 'Wie schreibt man den Anfang von Qualle?'),
    (25, "Die Eule liefert Pizza um Mitternacht. Antibald ruft „Guten Morgen!“ Welche Tageszeit ist es wirklich?", ['mittags', 'nachts', 'morgens'], 2, 'Mitternacht liegt in der Nacht.', 'Denke an den Unterschied zwischen Mittag und Mitternacht.'),
    (25, "König Krümel brüllt: „Ich bin reich!“ Du findest seinen leeren Schatzkasten. Was weißt du wirklich sicher?", ['Er besitzt Gold.', 'Er ist arm.', 'Der Kasten ist leer.'], 3, 'Der leere Schatzkasten steht im Text. Ob Krümel anderswo Gold hat, wissen wir nicht.', 'Was steht wirklich im Text, und was behauptet nur Krümel?'),
    (9, "Der Apfelbaum hat sein Laub abgeworfen. Antibald ruft den Baumdoktor. Was ist im Herbst normal?", ['Er ist krank', 'Er macht Winterpause', 'Er ist erfroren'], 2, 'Viele Laubbäume werfen jedes Jahr im Herbst ihre Blätter ab und ruhen im Winter.', 'Passiert das jedes Jahr mit vielen Bäumen?'),
    (9, 'Frosch, Fledermaus und Amsel wollen in den Säugetierclub. Wer darf hinein?', ['Frosch', 'Fledermaus', 'Amsel'], 2, 'Fledermäuse säugen ihre Jungen mit Milch, obwohl sie fliegen können.', 'Säugetiere trinken als Junge Milch bei der Mutter.'),
    (30, 'Antibald fängt eine Regenwolke im Glas. Wie kommt Wasser aus Wolken wieder auf die Erde?', ['als Regen', 'als Sand', 'als Rauch'], 1, 'Wolkentröpfchen werden größer und fallen als Regen oder Schnee.', 'Was fällt bei schlechtem Wetter vom Himmel?'),
    (7, 'Antibald behauptet, Sterne seien kleine Lampen am Himmel. Was sind Sterne wirklich?', ['ferne Sonnen', 'Glühwürmchen', 'kleine Lampen'], 1, 'Sterne sind riesige leuchtende Sonnen, nur sehr weit weg.', 'Warum sieht ein Riesenrad aus großer Ferne winzig aus?'),
    (24, 'Auf der Karte ist Norden oben. Die Burg ist links vom Wald. In welcher Richtung liegt sie vom Wald aus?', ['Osten', 'Westen', 'Süden'], 2, 'Ist Norden oben, liegt Westen links und Osten rechts.', 'Lege eine Windrose auf die Karte: Norden nach oben.'),
    (24, 'Du schaust nach Osten. Dann drehst du dich eine Vierteldrehung nach rechts. Wohin schaust du?', ['Norden', 'Süden', 'Westen'], 2, 'Rechts herum, also im Uhrzeigersinn, folgt auf Osten der Süden.', 'Gehe auf der Windrose im Uhrzeigersinn einen Schritt weiter.'),
    (25, 'Der Gnom will wissen, wie man früher lebte. Was ist eine echte Quelle aus alter Zeit?', ['ein alter Brief', 'ein Zukunftsroman', 'ein Fantasiebild'], 1, 'Ein alter Brief stammt aus der damaligen Zeit und kann davon berichten.', 'Eine Quelle stammt aus der Zeit, über die du etwas wissen willst.'),
    (13, "Im Gänserat stimmen 12 für ein Spiel und 8 dagegen. Welche Seite hat tatsächlich mehr Stimmen?", ['dagegen', 'dafür', 'Gleichstand'], 2, '12 ist größer als 8. Mehr Gänse sind dafür.', 'Vergleiche 12 und 8.'),
    (5, "Die Zwergen-Disco bleibt dunkel. Ein Kabel hängt lose. Welche Reparatur schließt den Stromkreis?", ['Kabel anschließen', 'Lampe anmalen', 'Batterie kühlen'], 1, 'Strom fließt nur in einem geschlossenen Stromkreis.', 'Strom braucht einen geschlossenen Kreis.'),
    (5, "Der Magnetgnom will seinen Magneten füttern. Welches Material kann der Magnet anziehen?", ['Eisen', 'Papier', 'Glas'], 1, 'Eisen wird von einem Magneten angezogen.', 'Magnete ziehen bestimmte Metalle an.'),
    (23, "A bird says: 'I am an owl!' Was ist das für ein Tier?", ['eine Eule', 'ein Hund', 'eine Ente'], 1, 'Owl bedeutet Eule.', 'Welches dieser Tiere ist ein Vogel, der nachts wach ist?'),
    (23, "The fox sighs: 'I am hungry.' What does he need?", ['a pencil', 'food', 'a coat'], 2, '„Hungry“ bedeutet „hungrig“. Der Fuchs braucht etwas zu essen (food).', 'Hungry klingt ähnlich wie hungrig.'),
    (23, "The goose shouts: 'Turn left!' Was bedeutet hier 'left'?", ['links', 'rechts', 'geradeaus'], 1, 'Bei „Turn left“ biegst du links ab.', 'Left und right sind die beiden Seiten.'),
    (23, 'The duck has a party under the bridge. The fox is on it. Where is the duck?', ['auf der Brücke', 'unter der Brücke', 'neben der Brücke'], 2, 'Under bedeutet unter. Die Ente ist unter der Brücke.', 'Under klingt ähnlich wie unter.'),
    (8, "Die Tanzgans geht einen Schritt rechts und einen links. Antibald erwartet eine Weltreise. Wo landet sie?", ['rechts vom Start', 'links vom Start', 'am Start'], 3, 'Die Schritte heben sich auf.', 'Zeichne die beiden Schritte auf.'),
    (8, 'Die Gans will 2 Felder nach rechts und 1 nach oben. Rechts neben ihr ist ein Felsen. Welcher Weg ist frei?', ['rechts, rechts, oben', 'oben, rechts, rechts', 'rechts, oben, rechts'], 2, 'Geh zuerst nach oben, dann zweimal nach rechts. So umgehst du den Felsen.', 'Welcher Weg beginnt nicht mit einem Schritt nach rechts?'),
]

# Redaktionelle Besuchsfolge: einladender Einstieg, Entdecken, Knobeln.
# IDs und Aufgabenbestand bleiben erhalten; die native Rotation wählt weiter.
POOL_ORDER = [
    [1,11,62,61],
    [2,12,63,64],
    [3,122,66,121,65],
    [4,13,210,41,42,68,67,209],
    [5,14,54,211,53,69,70,212],
    [6,213,15,39,40,71,72,214],
    [7,73,48,16,74],
    [8,59,75,60,76],
    [9,17,45,46,78,77],
    [10,18,79,80,151],
    [82,19,123,81,124],
    [83,84,20,126,125],
    [21,52,86,85,152],
    [22,87,88,127,128],
    [23,89,90,129,130],
    [132,131,24,91,92],
    [25,133,93,94,134],
    [26,96,135,136,95],
    [27,97,138,98,137],
    [153,99,154,216,28,100,215],
    [29,102,140,101,139],
    [142,103,141,104,30],
    [31,55,56,57,106,58,105],
    [217,49,50,107,32,108,218],
    [219,33,43,51,110,109,44,220],
    [34,112,143,144,111],
    [146,114,35,145,113],
    [148,147,36,115,116],
    [37,150,149,118,117],
    [38,155,47,120,119],
]

def order_pools(pools):
    assert len(pools) == len(POOL_ORDER) == 30
    for pool, authored in zip(pools, POOL_ORDER):
        assert len(pool) == len(authored) and set(pool) == set(authored), (pool, authored)
        pool[:] = authored