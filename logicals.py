"""Ein- und zweidimensionale Vorstufen zu Einsteinrätseln.
Jede Regel hat genau einen verständlichen Text und eine maschinenprüfbare Bedeutung.
Keine Lösungstabelle zur Laufzeit: Scratch prüft jede Regel direkt.
"""
from itertools import permutations

PUZZLES = [
    {"site":4,"title":"Verrückte Häuserstraße","labels":["Grün","Rot","Gelb","Blau"],"slots":["1","2","3","4"],"clues":[["Grün steht ganz links.","at",1,1],["Rot steht nicht neben Blau.","not_next",2,4],["Gelb steht unmittelbar rechts von Rot.","right",3,2]]},
    {"site":4,"title":"Wer war wo?","labels":["Küche","Turm","Markt"],"slots":["Gans","Gnom","Fuchs"],"clues":[["Der Gnom war im Turm.","at",2,2],["Die Gans war nicht auf dem Markt.","not_at",3,1]]},
    {"site":5,"title":"Roboter in der Schlange","labels":["Pieps","Rost","Klick","Bumm"],"slots":["1","2","3","4"],"clues":[["Bumm steht ganz rechts.","at",4,4],["Pieps steht direkt links von Klick.","right",3,1],["Rost steht nicht ganz links.","not_at",2,1]]},
    {"site":5,"title":"Roboter mit Zubehör","labels":["Besen","Hupe","Löffel","Hut"],"slots":["Blech","Klick","Pieps","Rost"],"clues":[["Klick hat die Hupe.","at",2,2],["Rost hat keinen Besen.","not_at",1,4],["Blech hat keinen Hut.","not_at",4,1],["Rost hat keinen Hut.","not_at",4,4]]},
    {"site":6,"title":"Monster im Schlafanzug","labels":["Müffel","Zottel","Knorz"],"slots":["1","2","3"],"clues":[["Knorz schläft direkt nach Müffel ein.","right",3,1],["Zottel schläft nicht zuerst ein.","not_at",2,1]]},
    {"site":6,"title":"Monster-Schlafkonzert","labels":["Schmatz","Pups","Brumm","Knurr"],"slots":["1","2","3","4"],"clues":[["Knurr schläft zuerst ein.","at",4,1],["Pups schläft direkt nach Brumm ein.","right",2,3],["Schmatz schläft weder direkt vor noch nach Knurr ein.","not_next",1,4]]},
    {"site":20,"title":"Tränke gegen Schluckauf","labels":["Blau","Lila","Rot","Grün"],"slots":["1","2","3","4"],"clues":[["Grün steht ganz rechts.","at",4,4],["Rot steht unmittelbar rechts von Lila.","right",3,2],["Blau steht nicht ganz links.","not_at",1,1]]},
    {"site":20,"title":"Piraten und ihre Beute","labels":["Socke","Krone","Käse","Gold"],"slots":["Käpt'n","Mops","Kralle","Bart"],"clues":[["Bart hat das Gold.","at",4,4],["Kralle hat keine Socke.","not_at",1,3],["Mops hat die Krone.","at",2,2]]},
    {"site":24,"title":"Ufo-Parkplatz","labels":["Ufo","Rakete","Toaster"],"slots":["Zorg","Blim","Mup"],"clues":[["Zorg hat keinen fliegenden Toaster.","not_at",3,1],["Blim besitzt das Ufo.","at",1,2]]},
    {"site":24,"title":"Außerirdische an der Kasse","labels":["Zorg","Mup","Blim","Fiep"],"slots":["1","2","3","4"],"clues":[["Fiep steht als Letzter ganz rechts.","at",4,4],["Blim steht direkt rechts von Mup.","right",3,2],["Zorg steht nicht an erster Stelle.","not_at",1,1]]},
    {"site":25,"title":"Geister-Kram","labels":["Hut","Käse","Socke","Bürste"],"slots":["Fips","Buhu","Murks","Spuk"],"clues":[["Fips hat keinen Hut versteckt.","not_at",1,1],["Buhu versteckt den Käse.","at",2,2],["Murks versteckt die Bürste.","at",4,3]]},
    {"site":25,"title":"Geister in der Warteschlange","labels":["Fips","Buhu","Spuk","Murks"],"slots":["1","2","3","4"],"clues":[["Buhu steht ganz links.","at",2,1],["Fips steht direkt rechts von Spuk.","right",1,3],["Murks steht nicht neben Buhu.","not_next",4,2]]},
]

def holds(order, clue, labels=None):
    _, op, a, b = clue
    if op == "double":
        # a and b are slot indices; test the actual numbers on the cards.
        return int(labels[order[a-1]-1]) == 2 * int(labels[order[b-1]-1])
    x = order.index(a) + 1
    if op == "at": return x == b
    if op == "not_at": return x != b
    y = order.index(b) + 1
    if op == "right": return x == y + 1
    if op == "not_next": return abs(x-y) != 1
    if op == "before": return x < y
    raise ValueError(op)

def validate(puzzle):
    n = len(puzzle["labels"])
    assert n in (3, 4)
    assert len(set(puzzle["labels"])) == len(set(puzzle["slots"])) == n
    assert 2 <= len(puzzle["clues"]) <= 4
    for clue in puzzle["clues"]:
        assert 1 <= clue[2] <= n and 1 <= clue[3] <= n
        if clue[1] == "double":
            assert all(label.isdecimal() and int(label) > 0 for label in puzzle["labels"])
    orders = list(permutations(range(1, n+1)))
    solutions = [p for p in orders if all(holds(p, c, puzzle["labels"]) for c in puzzle["clues"])]
    assert len(solutions) == 1, (puzzle["title"], solutions)
    assert all(sum(holds(p, c, puzzle["labels"]) for p in orders) > 1 for c in puzzle["clues"])
    # Avoid starting with an already completed puzzle.
    start = tuple(range(n, 0, -1))
    if start == solutions[0]:
        start = tuple(range(1, n+1))
    return solutions[0], start

def append_tasks(tasks, pools, question, puzzles=PUZZLES):
    logicals = {}
    for puzzle in puzzles:
        _, start = validate(puzzle)
        site = puzzle["site"]
        assert 3 <= site <= 30
        task_id = len(tasks)+1
        # Placeholder options are never presented; no answer key is used.
        tasks.append(question(puzzle["title"], ["A","B","C"], 1,
                              "Alle Hinweise passen.", "Prüfe die Hinweise."))
        logicals[task_id] = (puzzle, start)
        pools[site-1].append(task_id)
    return logicals

def native_condition(b, clue):
    _, op, a, c = clue
    def val(i): return i() if callable(i) else i
    if op == "double":
        def number_at(i):
            card = b.item("LogikReihe", val(i))
            visual = b.item("LogikKarten", b.plus(b.times(b.minus(b.v("Aufgabe"), 1), 4), card))
            return b.item("LogikZahl", visual)
        return b.eq(number_at(a), b.times(2, number_at(c)))
    def pos(i):
        return ("rep", b.new("data_itemnumoflist", {"ITEM": val(i)}, {"LIST": ["LogikReihe", b.logical_list_id]}))
    if op == "at": return b.eq(pos(a), val(c))
    if op == "not_at": return b.neg(b.eq(pos(a), val(c)))
    if op == "right": return b.eq(pos(a), b.plus(pos(c), 1))
    if op == "not_next":
        return b.neg(b.either(b.eq(pos(a), b.plus(pos(c), 1)), b.eq(pos(c), b.plus(pos(a), 1))))
    if op == "before": return b.lt(pos(a), pos(c))
    raise ValueError(op)

# Eine Zuordnung verlangt mehrere selbstständige Lösungen auf derselben Bühne.
# Die Hinweise beschreiben die Aufgabe, nicht die richtige Kartenposition.
def matching(site, title, labels, slots, clues):
    assert len(labels) == len(slots) == len(clues)
    return dict(site=site, title=title, labels=labels, slots=slots,
                clues=[[text, "at", i, i] for i, text in enumerate(clues, 1)])

# Bestehende Quizplätze werden ersetzt, nicht zusätzlich abgefragt. Stabile IDs
# halten Rotation, Lernstatistik und Reparaturaufgaben kompatibel.
REPLACEMENTS = {
    61: matching(1, "Die Kronen-Rettung", ["32","6","26"], ["Vorrat","Platt","Gerettet"], [
        "Vier Kisten mit je acht Kronen stehen bereit.",
        "Krümel hat sechs Kronen zerdrückt.",
        "Rette alle heil gebliebenen Kronen."]),
    64: matching(2, "Brokkoli-Raubzug", ["21","9","12"], ["Vorrat","Gefressen","Gerettet"], [
        "Drei Wachen bringen je sieben Köpfe Brokkoli.",
        "Der Troll frisst neun davon.",
        "Rette den übrigen Brokkoli."]),
    67: matching(4, "Schilder im Wortlabor", ["d","g","b"], ["Hun_","Ber_","Kor_"], [
        "Sprich Hunde: Welcher Laut steht vor dem e?",
        "Sprich Berge: Welcher Laut steht vor dem e?",
        "Sprich Körbe: Welcher Laut steht vor dem e?"]),
    70: matching(5, "Runenautomat: Start 5", ["10","20","40","80"], ["1","2","3","4"], [
        "Feld 1: Verdopple die Startzahl 5.",
        "Feld 2: Verdopple den Wert von Feld 1.",
        "Feld 3: Verdopple den Wert von Feld 2.",
        "Feld 4: Verdopple den Wert von Feld 3."]),
    72: matching(6, "Das Geisterkonzert", ["tanze","tanzt","tanzen"], ["Ich","Du","Die Gänse"], [
        "Ergänze: Ich ... heute auf dem Thron.",
        "Ergänze: Du ... heute mit dem Troll.",
        "Ergänze: Die Gänse ... heute im Kreis."]),
    16: {"site":7,"title":"Lichtreise zum Mond","labels":["Sonne","Mond","Auge"],"slots":["1","2","3"],"clues":[['Ohne die erste Lichtquelle bleibt der Mond dunkel.',"at",1,1],['Am Ende sieht jemand das Licht: kein Himmelskörper.',"at",3,3]]},
    46: {"site":9,"title":"Tierhotel in Aufruhr","labels":["Igel","Fledermaus","Amsel"],"slots":["Stacheln","Milch","Federn"],"clues":[["Welches Tier schützt sich durch Einrollen?","at",1,1],["Welches fliegende Tier ist ein Säugetier?","at",2,2],["Welches Tier besitzt Federn statt Fell?","at",3,3]]},
    79: {"site":10,"title":"Die Limo-Tankstelle","labels":["250 ml","500 ml","1000 ml"],"slots":["1 Flasche","2 Flaschen","4 Flaschen"],"clues":[["Eine Flasche fasst einen Viertelliter.","at",1,1],["Wie viel füllen zwei gleich große Flaschen?","at",2,2],["Wie viel Limo passt in vier Flaschen?","at",3,3]]},
    124: matching(11,"Rettet das Brot-Fest",["2","4","6"],["1 kg","2 kg","3 kg"],[
        "Ein Brot braucht 500 g Mehl. Wie viele aus 1 kg?",
        "Wie viele ganze Brote kann man aus 2 kg backen?",
        "Wie viele ganze Brote kann man aus 3 kg backen?"]),
    125: dict(site=12,title="Knack das Zifferntor",labels=["3","0","5","7"],slots=["1","2","3","4"],
        clues=[['Vorne steht die kleinste Ziffer, die nicht 0 ist.',"at",1,1],
               ["Setze danach die kleinste übrige Ziffer.","at",2,2],
               ["Die letzten beiden Ziffern steigen an.","before",3,4]]),
    85: matching(13,"Wachwechsel um Mittag",["12:15","12:30","12:45","13:00"],["1","2","3","4"],[
        "Der erste Wechsel ist 15 Minuten nach 12 Uhr.",
        "Die zweite Wache kommt 15 Minuten später.",
        "Die dritte Wache kommt wieder 15 Minuten später.",
        "Die letzte Wache kommt nach weiteren 15 Minuten."]),
    128: matching(14,"Die Frosttreppe",["−3 °C","0 °C","2 °C"],["Start","+3 Grad","+2 Grad"],[
        "Drei Grad unter null zeigt das Thermometer zuerst.",
        "Die Temperatur steigt danach um drei Grad.",
        "Anschließend wird es noch zwei Grad wärmer."]),
    130: {"site":15,"title":"Schatten am Himmel","labels":["Sonne","Mond","Erde"],"slots":["Lichtquelle","verdeckt","Standort"],"clues":[["Welcher Stern strahlt bei einer Sonnenfinsternis?","at",1,1],['Welcher Himmelskörper schiebt sich vor die Sonne?',"at",2,2],['Wo stehen wir bei einer Sonnenfinsternis?',"at",3,3]]},
    91: matching(16,"Das Glockenkonzert",["2 min","3 min","6 min","12 min"],["A zuerst","B zuerst","1. beide","2. beide"],[
        'Beide läuten jetzt. A läutet wieder nach 2 Minuten.',
        'B läutet wieder nach 3 Minuten.',
        "Wann läuten sie erstmals wieder gleichzeitig?",
        "Wann läuten sie zum zweiten Mal gleichzeitig?"]),
    133: matching(17,"Silben-Schlagzeug",["Wurm","Schnecke","Ananas"],["1 Klatscher","2 Klatscher","3 Klatscher"],[
        "Klatsche die Wörter: hier genau eine Silbe.",
        "Hier kommen zwei Silben ins Schlagzeug.",
        "Hier kommen drei Silben ins Schlagzeug."]),
    136: matching(18,"Die Riesen-Steinmauer",["25","100","200","400"],["1 Reihe","4 Reihen","8 Reihen","16 Reihen"],[
        "In jeder Reihe liegen 25 Steine.",
        "Baue vier Reihen. Wie viele Steine?",
        "Verdopple die Zahl der Reihen.",
        "Verdopple die Zahl der Reihen noch einmal."]),
    138: matching(19,"Die Vermehrungsmaschine",["Häuser","Bäume","Mäuse"],["Haus","Baum","Maus"],[
        "Mache aus einem Haus viele. Achte auf au und äu.",
        "Mache aus einem Baum viele. Achte auf au und äu.",
        "Mache aus einer Maus viele. Achte auf au und äu."]),
    99: dict(site=20,title="Der Truhen-Detektiv",labels=["Rot","Blau","Grün","Gelb"],slots=["Gold","Käse","Socke","Leer"],
        clues=[["Die rote Truhe ist leer.","at",1,4],
               ["Die gelbe Truhe riecht nach Käse.","at",4,2],
               ["In der grünen Truhe liegt kein Gold.","not_at",3,1]]),
    102: matching(21,"Reim-DJ",["Maus","Hut","Stern"],["Haus","Mut","gern"],[
        "Finde einen Reim auf Haus.",
        "Finde einen Reim auf Mut.",
        "Finde einen Reim auf gern."]),
    104: {"site":22,"title":"Pollenpost der Biene","labels":["Mohn A","Biene","Mohn B"],"slots":["Quelle","Transport","Ziel"],"clues":[['An Blüte A bleibt Blütenstaub (Pollen) am Tier hängen.',"at",1,1],["Wer kann fliegen und Pollen mitnehmen?","at",2,2],["Wohin kann der Pollen von Blüte A gelangen?","at",3,3]]},
    106: {"site":23,"title":"Der englische Farbcode","labels":["Grün","Rot","Gelb","Blau"],"slots":["duck","fox","frog","owl"],"clues":[["The fox has a red hat.","at",2,2],["The owl has a blue hat.","at",4,4],["The frog has no yellow hat.","not_at",3,3]]},
    108: matching(24,"Günthers Flugkarte",["100 m","200 m","400 m"],["1 cm","2 cm","4 cm"],[
        "Maßstab: 1 cm auf der Karte entspricht 100 m.",
        "Wie weit fliegt Günther bei 2 cm auf der Karte?",
        "Wie weit fliegt er bei 4 cm auf der Karte?"]),
    110: dict(site=25,title="Gänserennen: Siegerehrung",labels=["Gans","Fuchs","Gnom","Eule"],slots=["1","2","3","4"],
        clues=[["Der Fuchs gewinnt das Rennen nicht.","not_at",2,1],
               ["Die Gans kommt direkt nach dem Fuchs ins Ziel.","right",1,2],
               ["Der Gnom ist schneller als die Eule.","before",3,4],
               ["Die Eule kommt nicht als Letzte ins Ziel.","not_at",4,4]]),
    111: {"site":26,"title":"Die drei kaputten Schilder","labels":["d","t","g"],"slots":["Wal_","Mu_","Ta_"],"clues":[["Viele große Baumgebiete: Sprich die Mehrzahl.","at",1,1],["Wie ist jemand, der Mu_ hat? Verlängere das Wort.","at",2,2],["Die Woche hat sieben ... Sprich die Mehrzahl.","at",3,3]]},
    114: matching(27,"Die Schatzteilung",["15","30","45","60"],["Viertel","Hälfte","3 Viertel","Ganz"],[
        "Der Schatz enthält 60 Münzen; teile durch 4.",
        "Wie viele Münzen sind die Hälfte des Schatzes?",
        "Wie viele Münzen sind drei Viertel des Schatzes?",
        "Wie viele Münzen sind der gesamte Schatz?"]),
    116: matching(28,"Zaunbau für Kristallgärten",["10 m","12 m","20 m","24 m"],["2 × 3 m","3 × 3 m","6 × 4 m","6 × 6 m"],[
        "Die Gärten sind rechteckig: zähle alle 4 Seiten.",
        "Welche Zaunlänge braucht das kleine Quadrat?",
        "Welche Zaunlänge braucht der Garten 6 m × 4 m?",
        "Welche Zaunlänge braucht das große Quadrat?"]),
    117: matching(29,"Nahrungsdetektive im Wald",["Pilz","Eiche","Fuchs"],["Zersetzer","Lichtnutzer","Jäger"],[
        "Nutzt zum Beispiel Nährstoffe aus totem Holz.",
        "Bildet mit Licht eigenen Zucker in den Blättern.",
        "Jagt und frisst andere Tiere."]),
    119: matching(30,"Professor Murks und die Wolke",["Wasser","Dampf","Tropfen"],["Topf","Luft","Deckel"],[
        "Im Topf wird flüssiges Wasser erwärmt.",
        "Welche Form steigt gasförmig nach oben?",
        "Am kalten Deckel kühlt es ab. Was entsteht?"]),
}

def replace_quizzes(tasks, pools, ai_variants, logicals, question):
    for task, puzzle in REPLACEMENTS.items():
        assert task not in logicals and task in pools[puzzle["site"]-1], (task, puzzle)
        solution, _ = validate(puzzle)
        assert all(len(s)<=11 for s in puzzle["labels"]+puzzle["slots"])
        assert all(len(c[0])<=55 for c in puzzle["clues"])
        # Unsolved and fully misplaced, but not a predictable reversal.
        starts = [p for p in permutations(range(1, len(solution)+1))
                  if all(a != b for a,b in zip(p,solution))]
        start = starts[task % len(starts)]
        tasks[task-1] = question(puzzle["title"], ["A","B","C"], 1,
                                 "Alle Hinweise passen.", "Prüfe die Hinweise.")
        ai_variants.pop(task, None)
        logicals[task] = (puzzle, start)

# Eine freiwillige Denkstrategie pro sichtbarem Kartenrätsel, getrennt von den Prüfregeln.
LOGICAL_HELP = {
    "Verrückte Häuserstraße": "Setze zuerst das feste Haus. Rot und Gelb bilden ein Paar; verschiebe beide gemeinsam.",
    "Wer war wo?": "Setze zuerst den sicheren Ort. Für die übrigen Tiere streiche verbotene Orte.",
    "Roboter in der Schlange": "Behandle Pieps und Klick wie einen zusammenhängenden Zweierblock.",
    "Roboter mit Zubehör": "Ordne erst die sichere Karte zu. Streiche dann Rosts zwei verbotene Dinge.",
    "Monster im Schlafanzug": "Verschiebe Müffel und Knorz als festes Paar. Prüfe, wer zuerst schläft.",
    "Monster-Schlafkonzert": "Setze zuerst Knurr. Prüfe, wo ein Zweierblock Brumm–Pups noch Platz hat.",
    "Tränke gegen Schluckauf": "Setze das feste rechte Feld. Verschiebe Lila–Rot gemeinsam.",
    "Piraten und ihre Beute": "Verteile zuerst die sicher zugeordneten Schätze. Prüfe die letzte verbotene Beute.",
    "Ufo-Parkplatz": "Setze zuerst Blims Fahrzeug. Prüfe dann, welches Zorg nicht haben darf.",
    "Außerirdische an der Kasse": "Setze Fiep ans Ende. Prüfe, an welchen Stellen Mup–Blim gemeinsam passen.",
    "Geister-Kram": "Setze erst die sicheren Gegenstände. Prüfe danach, was Fips nicht hat.",
    "Geister in der Warteschlange": "Buhu steht fest. Verschiebe das Paar Spuk–Fips und prüfe den Abstand zu Murks.",
    "Die Kronen-Rettung": "Rechne zuerst die Gesamtzahl aus. Ziehe dann die kaputten Kronen ab.",
    "Brokkoli-Raubzug": "Rechne drei Siebenergruppen. Ziehe die gefressenen Köpfe ab.",
    "Schilder im Wortlabor": "Sprich die verlängerten Wörter. Höre auf den Laut direkt vor der Endung.",
    "Runenautomat: Start 5": "Berechne jede Verdopplung erst, wenn der Wert davor feststeht.",
    "Das Geisterkonzert": "Sprich jeden Satz mit seiner Person. Achte auf die Endung des Verbs.",
    "Lichtreise zum Mond": 'Verfolge das Licht: Es kommt von einer Lichtquelle, trifft etwas und gelangt dann in dein Auge.',
    "Tierhotel in Aufruhr": 'Milch: Säugetiere säugen ihre Jungen. Suche das Tier, das fliegt, aber keine Federn hat.',
    "Die Limo-Tankstelle": '1 Liter sind 1000 ml. Teile durch vier für eine Flasche. Verdopple für zwei Flaschen.',
    "Rettet das Brot-Fest": "Ein Kilogramm sind 1000 g. Berechne, wie viele 500-g-Portionen hineinpassen.",
    "Knack das Zifferntor": '0 darf bei einer vierstelligen Zahl nicht vorne stehen. Sortiere die übrigen Ziffern.',
    "Wachwechsel um Mittag": "Gehe auf dem Zifferblatt in gleich großen Viertelstunden weiter.",
    "Die Frosttreppe": "Zeichne eine Temperaturskala. Gehe von unten nach oben in den angegebenen Schritten.",
    "Schatten am Himmel": 'Bei einer Sonnenfinsternis steht ein Himmelskörper zwischen Sonne und uns. Zeichne diese drei.',
    "Das Glockenkonzert": 'Schreibe 2, 4, 6 ... und 3, 6, 9 ... nebeneinander. Welche Zeiten stehen in beiden Reihen?',
    "Silben-Schlagzeug": "Sprich jedes Wort getrennt. Klatsche einmal pro Sprechsilbe.",
    "Die Riesen-Steinmauer": "Verdopple die Steinzahl immer dann, wenn sich die Zahl der Reihen verdoppelt.",
    "Die Vermehrungsmaschine": "Sprich die Mehrzahl jedes Wortes. Prüfe Umlaut und Wortstamm.",
    "Der Truhen-Detektiv": "Ordne erst die zwei sicheren Truhen zu. Nutze den Ausschluss für die anderen.",
    "Reim-DJ": "Vergleiche die Wortklänge ab dem betonten Vokal; nicht den ersten Laut.",
    "Pollenpost der Biene": 'Pollen heißt Blütenstaub. Verfolge ihn von der ersten zur zweiten Blüte. Wer trägt ihn?',
    "Der englische Farbcode": "Übersetze die Farben und das Wort no. Streiche den verbotenen Hut.",
    "Günthers Flugkarte": '1 cm auf der Karte steht für 100 m in Wirklichkeit. Rechne für jeden Zentimeter 100 m.',
    "Gänserennen: Siegerehrung": "Behandle Fuchs und Gans als Zweierblock. Prüfe, wo Gnom und Eule Platz haben.",
    "Die drei kaputten Schilder": 'Sag Wälder, mutig und Tage. Höre jeweils auf den Laut vor der neuen Endung.',
    "Die Schatzteilung": "Teile den Vorrat in vier gleiche Teile. Zähle für jeden Anteil passende Teile.",
    "Zaunbau für Kristallgärten": "Skizziere jedes Rechteck. Die beiden gegenüberliegenden Seiten sind gleich lang.",
    "Nahrungsdetektive im Wald": 'Pilze bauen totes Holz ab. Grüne Pflanzen bilden mit Licht Zucker. Was frisst der Fuchs?',
    "Professor Murks und die Wolke": 'Wasser wird beim Erhitzen zu Dampf. Am kalten Deckel wird Dampf wieder zu kleinen Tropfen.',
    "Die vertauschten Muffinpakete": "Suche zwei Paketgrößen, die zusammen 24 ergeben. Vergleiche dann die beiden Mengen.",
    "Antibalds verdrehte Bücher": "Vergleiche, ob du eine Karte, eine Worterklärung oder eine Geschichte brauchst.",
    "Das Runen-Fließband": 'Glühen, Hämmern und Kühlen gehören direkt zusammen. Was passiert nach dem Kühlen?',
    "Wortfamilien im Mixer": 'fahr gehört zu fahren, spiel zu spielen, back zu backen. Beim Bäcker wird aus a ein ä.',
    "Kosmische Verwechslung": "Unterscheide selbst leuchtende Sterne, umkreisende Planeten und ihre Begleiter.",
    "Günthers Lieferzettel": "Packen, Fliegen und Abgeben bilden einen Dreierblock. Prüfe die übrige Handlung.",
    "Eimer statt Sonnenhut": "Prüfe für jeden Topf Licht und Wasser getrennt. Nur ein Topf hat beides.",
    "Falsche Tanketiketten": "Wandle erst einen Liter in Milliliter um. Halbiere oder verdopple danach.",
    "Die Mühle schläft zu lang": "Setze zuerst die feste Uhrzeit. Prüfe die Reihenfolge der beiden übrigen Handlungen.",
    "Antibalds Zahlensalat": "Beginne mit Tausender und Einer. Vergleiche dann die zwei übrigen Ziffern.",
    "Die verdrehte Windrose": "Drehe eine gezeichnete Windrose so, dass Nord nach rechts zeigt. Alle Richtungen drehen sich mit.",
    "Eis im Kochtopf": "Vergleiche einen Eiswürfel, ein Glas Wasser und Wasserdampf.",
    "Die falschen Mondschilder": 'Denk an eine Lampe als Sonne und eine Kugel als Mond. Wie viel von der hellen Seite sehen wir?',
    "Das verstimmte Glockenfest": "Kling–Klong–Dong ist ein zusammenhängender Block. Die Pause hat einen festen Platz.",
    "Rote Frucht aus drei Silben": "Sprich das Wort für die rote Frucht langsam und klatsche jede Silbe.",
    "Der falsche Rechenweg": "30 sind einer mehr als 29. Ziehe zuerst 30 ab und mache den einen zu viel abgezogenen Stein rückgängig.",
    "Verlängerungswerkstatt": "Sprich jedes Wort in der Mehrzahl. Höre auf den Endlaut vor der neuen Endung.",
    "Antibalds Geheimcode": "Vergleiche bei der Vorlage nicht nur die Abstände. Was passiert mit der Zahl selbst?",
    "Reime aus der Tonne": "Sprich je zwei Wörter. Vergleiche den Klang ab dem betonten Vokal.",
    "Pflanzenbauplan verkehrt": "Überlege, wo die Pflanze Wasser aufnimmt und wie es zum Blatt gelangt.",
    "Englische Wegweiser": "First heißt zuerst, last zuletzt. Beachte das Wort not.",
    "Günthers falsche Route": "Zeichne eine Windrose und führe beide Rechtsdrehungen nacheinander aus.",
    "Drei Helfer im Dunkeln": "Streiche für jede Figur die Gegenstände, die ihre Aussage ausschließt.",
    "Satzmaschine in Einzelteilen": 'Suche zuerst die Zeit und das Verb. Frage dann: Wer trägt was?',
    "Die goldenen Preisschilder": "Prüfe die möglichen Paare für fünf Gold. Welche Zahl ist dabei ungerade?",
    "Die falschen Zaunlängen": "Alle Beete haben 12 Quadratmeter. Zeichne die Rechtecke und addiere je vier Seiten.",
    "Der Pilz im falschen Verein": "Vergleiche die drei Gruppen anhand ihrer Ernährung und Lebensweise.",
    "Pfützenrennen": 'Vergleiche erst warme und kalte Pfützen. Vergleiche dann Wind und Windstille.'
}


def help_for(puzzle):
    return LOGICAL_HELP[puzzle["title"]]
