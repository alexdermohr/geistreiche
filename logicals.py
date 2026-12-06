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
    {"site":24,"title":"Außerirdische an der Kasse","labels":["Zorg","Mup","Blim","Fiep"],"slots":["1","2","3","4"],"clues":[["Fiep steht ganz hinten (rechts).","at",4,4],["Blim steht direkt rechts von Mup.","right",3,2],["Zorg steht nicht ganz vorne (links).","not_at",1,1]]},
    {"site":25,"title":"Geister-Kram","labels":["Hut","Käse","Socke","Bürste"],"slots":["Fips","Buhu","Murks","Spuk"],"clues":[["Fips hat keinen Hut versteckt.","not_at",1,1],["Buhu versteckt den Käse.","at",2,2],["Murks versteckt die Bürste.","at",4,3]]},
    {"site":25,"title":"Geister in der Warteschlange","labels":["Fips","Buhu","Spuk","Murks"],"slots":["1","2","3","4"],"clues":[["Buhu steht ganz links.","at",2,1],["Fips steht direkt rechts von Spuk.","right",1,3],["Murks steht nicht neben Buhu.","not_next",4,2]]},
]

def holds(order, clue):
    _, op, a, b = clue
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
    orders = list(permutations(range(1, n+1)))
    solutions = [p for p in orders if all(holds(p, c) for c in puzzle["clues"])]
    assert len(solutions) == 1, (puzzle["title"], solutions)
    assert all(sum(holds(p, c) for p in orders) > 1 for c in puzzle["clues"])
    # Avoid starting with an already completed puzzle.
    start = tuple(range(n, 0, -1))
    if start == solutions[0]:
        start = tuple(range(1, n+1))
    return solutions[0], start

def append_tasks(tasks, pools, question):
    logicals = {}
    for puzzle in PUZZLES:
        _, start = validate(puzzle)
        site = puzzle["site"]
        assert 3 <= site <= 30
        task_id = len(tasks)+1
        instruction = ("Ordne von links nach rechts. " if puzzle["slots"][0].isdigit() else
                       "Jede Figur bekommt genau eine Karte. ")
        spoken = puzzle["title"] + ". " + instruction + "Tippe zwei Karten an, um sie zu tauschen. " + " ".join(c[0] for c in puzzle["clues"])
        # Uniform task IDs and audio keys for the existing rotation. These
        # placeholder options are never presented; no answer key is used.
        tasks.append(question(puzzle["title"], ["A","B","C"], 1,
                              "Alle Hinweise passen.", "Prüfe die Hinweise.", spoken))
        logicals[task_id] = (puzzle, start)
        pools[2*(site-1)].append(task_id)
    return logicals

def native_condition(b, clue):
    _, op, a, c = clue
    def pos(i):
        return ("rep", b.new("data_itemnumoflist", {"ITEM": i}, {"LIST": ["LogikReihe", b.logical_list_id]}))
    if op == "at": return b.eq(pos(a), c)
    if op == "not_at": return b.neg(b.eq(pos(a), c))
    if op == "right": return b.eq(pos(a), b.plus(pos(c), 1))
    if op == "not_next":
        return b.neg(b.either(b.eq(pos(a), b.plus(pos(c), 1)), b.eq(pos(c), b.plus(pos(a), 1))))
    if op == "before": return b.lt(pos(a), pos(c))
    raise ValueError(op)
