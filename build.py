#!/usr/bin/env python3
"""Geistreiche 2.0: independent native Scratch strategy vertical slice.

No import from the old game regie. Python is build-time only. The generated
Scratch project owns the map, game state, path search and all interactions.
"""
import hashlib, html, json, math, zipfile
from pathlib import Path
import textwrap
import fluchwerk
import erklaerbaer
from world_map import landscape, landmark
from duellarenen import ARENEN, RUNEN as DUEL_RUNES, MAX_FLUECHE, SCHRITTE as DUEL_STEPS, START as DUEL_START
from duellbanken import BANKEN
from schutzgeister import (LOGIC_KIND, LOGIC_PROMPTS, logic_rule, logic_workshop,
    logic_solution, logic_parameters_valid, logic_question,
    PATTERN_KIND, PATTERN_VALUES, PATTERN_PROMPTS, pattern_workshop, pattern_solution,
    pattern_parameters_valid, pattern_question)

ROOT = Path(__file__).resolve().parent
ASSETS = {}
def asset(name,data,ext,**kw):
    h=hashlib.md5(data).hexdigest()
    ASSETS[h+"."+ext]=data
    return dict(name=name,assetId=h,md5ext=h+"."+ext,dataFormat=ext,**kw)
def svg(w,h,body):
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">{body}</svg>'
def costume(name,w,h,body):
    return asset(name,svg(w,h,body).encode(),"svg",bitmapResolution=1,rotationCenterX=w/2,rotationCenterY=h/2)
def rect(x,y,w,h,fill,rx=0,stroke="none",sw=1):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>'
def circle(x,y,r,fill,stroke="none",sw=1):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>'
def text(x,y,s,size=14,color="#203b36",weight=500,anchor="middle"):
    return f'<text x="{x}" y="{y}" fill="{color}" font-family="sans-serif" font-size="{size}" font-weight="{weight}" text-anchor="{anchor}">{html.escape(str(s))}</text>'
def lines(x,y,s,size=15,dy=21,color="#203b36"):
    return "".join(text(x,y+i*dy,l,size,color) for i,l in enumerate(s.split("|")))
def path(d,fill="none",stroke="none",sw=1):
    return f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round"/>'
INK="#25423c"; PAPER="#f9edcb"; BLUE="#326caa"; RED="#ae5148"; GOLD="#deb65a"
# Node identity and graph are single source of truth for drawing and Scratch data.
# 28 conquerable locations on a continuous 30-node world. The river can
# be crossed only at the two outer bridges; the central flower is neutral.
NODES=[
    ('Morgenfeder', -207, 6, 'castle'),
    ('Krawallkamm', 203, 20, 'castle'),
    ('Muffinbank', -199, 68, 'muffin'),
    ('Bibliothek', -210, -46, 'book'),
    ('Runenwerk', -130, 84, 'gear'),
    ('Wortdorf', -145, -17, 'house'),
    ('Sternenturm', 125, 63, 'star'),
    ('Gansenpost', 145, -55, 'post'),
    ('Zaubergarten', 205, 78, 'leaf'),
    ('Wasserwerk', 207, -34, 'water'),
    ('Windmühle', -207, 125, 'gear'),
    ('Zifferntor', -132, 132, 'castle'),
    ('Nordwacht', -65, 115, 'castle'),
    ('Frostturm', 54, 129, 'star'),
    ('Mondwarte', 128, 120, 'star'),
    ('Glockenhof', 205, 130, 'house'),
    ('Silbenhain', -58, 57, 'book'),
    ('Rechenfels', 68, 76, 'gear'),
    ('Wortquell', -137, 32, 'book'),
    ('Rätselhöhle', -78, 3, 'gear'),
    ('Klangwald', 76, 12, 'book'),
    ('Sonnenhain', 141, 10, 'leaf'),
    ('Runenbrück', -62, -54, 'book'),
    ('Kartenwald', 60, -44, 'post'),
    ('Märcheneck', -200, -106, 'book'),
    ('Buchentor', -138, -78, 'house'),
    ('Silbermine', -67, -107, 'gear'),
    ('Kristalltor', 65, -105, 'gear'),
    ('Pilzgarten', 140, -102, 'leaf'),
    ('Quellenhof', 203, -89, 'water'),
]
EDGES=[(1, 3), (1, 4), (3, 5), (4, 6), (2, 9), (7, 9), (2, 10), (8, 10), (3, 11), (12, 13), (13, 14), (7, 15), (14, 15), (9, 16), (15, 16), (5, 17), (13, 17), (7, 18), (1, 19), (5, 19), (6, 19), (17, 20), (18, 21), (2, 22), (7, 22), (8, 22), (20, 23), (8, 24), (21, 24), (4, 25), (6, 26), (23, 27), (26, 27), (24, 28), (27, 28), (28, 29), (10, 30), (29, 30)]
assert len(NODES)==30 and len(EDGES)==38
N=len(NODES)
# Verhext uses the strongest policy and starts with curses on both banks.
# Blue starts with Morgenfeder alone, adjacent to neutral and cursed sites.
ENTGEISTERT_START=(4,8,11,12,13,14,15,16,18,21,24,25,28,29,30)
assert len(set(ENTGEISTERT_START))==15 and all(2<i<=N for i in ENTGEISTERT_START)
assert all(a not in ENTGEISTERT_START for edge in EDGES if 2 in edge for a in edge)
assert 3 not in ENTGEISTERT_START and 4 in ENTGEISTERT_START
STIEFEL=4
assert len({(x,y) for _,x,y,_ in NODES})==N
def distances(start):
    d={start:0};q=[start]
    for a in q:
        for i,j in EDGES:
            target=j if i==a else i if j==a else 0
            if target and target not in d:d[target]=d[a]+1;q.append(target)
    assert len(d)==N,"Disconnected map"
    return [d[i] for i in range(1,N+1)]
TO_BLUE=distances(1)
# One shared task bank for all players.
# prompt, three options, correct option (1-based), feedback, hint
TASKS=[
 ("12 + 15 = ?",["25","27","29"],2,"12 + 15 = 27.","12 + 10 + 5"),
 ("36 : 4 = ?",["8","9","6"],2,"36 geteilt durch 4 ist 9.","4 mal 9"),
 ("Antibald verteilt 12 Muffins gleichmäßig|auf 3 Körbe. Wie viele Muffins liegen|in jedem Korb?",["3","4","5"],2,"12 : 3 = 4, denn 3 × 4 = 12.","Verteile die 12 Muffins reihum auf 3 Körbe."),
 ("Welche Schreibweise stimmt?",["Wasser","Was ser","Waser"],1,"Wasser schreibt man mit ss.","Der kurze Vokal ist ein Hinweis."),
 ("3-mal 4 Schritte.|Wie viele Schritte?",["7","12","9"],2,"3 mal 4 = 12.","4 + 4 + 4"),
 ("Aus Maus wird Haus.|Welcher Buchstabe ändert sich?",["H","A","S"],1,"M wird durch H ersetzt.","Schau auf den Anfang."),
 ("Warum gibt es Tag und Nacht?",["Mond dreht sich","Erde dreht sich","Sonne erlischt"],2,"Die Erde dreht sich.","Denk an die Erdrotation."),
 ("Ein Felsen versperrt den geraden Weg.|Das Ziel liegt vier Felder östlich.|N=Nord, O=Ost, S=Süd. Welcher Weg passt?",["S, 4×O, N","4×O, S, N","S, 4×O, S"],1,"Nach Süden ausweichen, viermal nach Osten, dann nach Norden.","Plane die Schritte auf einem Raster. Ende wieder in der mittleren Reihe."),
 ("Was braucht eine Pflanze?|Wähle die passende Antwort.",["Licht + Wasser","Nur Steine","Kein Wasser"],1,"Pflanzen brauchen Licht und Wasser.","Pflanzen sind lebendig."),
 ("3 Liter + 500 Milliliter = ?",["350 ml","3500 ml","3005 ml"],2,"3 Liter = 3000 ml; + 500 = 3500 ml.","1 Liter = 1000 ml"),
]
# One additional task at each ordinary question site.
# Actions have their own persistent state, not a second question game.
# (base task ID, new task, independent public opponent candidate if applicable)
VARIANTS=[
 (1,("18 + 24 = ?",["42","32","44"],1,"18 + 24 = 42.","18 + 20 + 4"),42),
 (2,("48 : 6 = ?",["6","7","8"],3,"48 geteilt durch 6 ist 8.","6 mal 8"),8),
 (4,("Welche Schreibweise stimmt?",["Kaze","Katze","Kattse"],2,"Katze schreibt man mit tz.","Nach dem kurzen a kommt tz."),"Katze"),
 (5,("4-mal 6 Schritte.|Wie viele Schritte?",["10","24","20"],2,"4 mal 6 = 24.","6 + 6 + 6 + 6"),24),
 (6,("Aus Hase wird Nase.|Welcher Buchstabe ist neu?",["S","A","N"],3,"H wird durch N ersetzt.","Schau auf den Anfang."),"N"),
 (7,("Warum sehen wir den Mond?",["Er leuchtet selbst","Er spiegelt Sonnenlicht","Er ist eine Lampe"],2,"Der Mond reflektiert Sonnenlicht.","Licht von der Sonne."),"Er spiegelt Sonnenlicht"),
 (9,("Was nehmen Wurzeln auf?",["Licht","Wasser","Steine"],2,"Wurzeln nehmen Wasser auf.","Wurzeln liegen im Boden."),"Wasser"),
 (10,("2 Liter + 250 Milliliter = ?",["2250 ml","2500 ml","225 ml"],1,"2 Liter = 2000 ml; + 250 = 2250 ml.","1 Liter = 1000 ml"),"2250 ml"),
]
SITE_TASKS=list(range(1,11))
ALT_TASK=list(SITE_TASKS)
AI_VARIANTS={}
for base,task,candidate in VARIANTS:
    assert base<=10 and ALT_TASK[base-1]==base
    TASKS.append(task);ALT_TASK[base-1]=len(TASKS)
    if candidate is not None:AI_VARIANTS[len(TASKS)]=candidate
# Extra sites have authored age-appropriate questions. Content is separate
# from strategy and runtime.
def math_task(a,op,c,order):
    value=a+c if op=="+" else a*c if op=="×" else a-c
    assert value>0
    opts=[str(value-1),str(value+2)]
    opts.insert(order-1,str(value))
    return (f"{a} {op} {c} = ?",opts,order,f"{a} {op} {c} = {value}.","Rechne in kleinen Schritten."),value
def question(prompt,options,k,feedback,hint):
    return (prompt,options,k,feedback,hint)
# For independent opponent arithmetic, correct candidates are calculated by
# the same public arithmetic rule, not read from the Loesung list.
EXTRA_CONTENT=[
 ("Mahlen und rechnen","Mengen und Malaufgaben.",*math_task(7,"×",6,2)),
 ("Das Zahlentor öffnen","Rechnen, Vergleichen und Runden.",*math_task(37,"+",28,1)),
 ("Den Wachplan lesen","Zahlenmuster, Uhrzeit und Vergleiche.",question("Was folgt?|2, 4, 6, 8, ...",["9","10","12"],2,"Die Folge wächst um 2.","Addiere immer 2."),"10"),
 ("Eis erforschen","Wasser und Temperatur.",question("Was geschieht mit Eis|an einem warmen Ort?",["Es schmilzt","Es wird Holz","Es wird Salz"],1,"Eis schmilzt zu Wasser.","Eis ist gefrorenes Wasser."),"Es schmilzt"),
 ("Den Mond beobachten","Sonne, Mond und Erde.",question("Was umkreist der Mond?",["Die Erde","Den Mars","Die Sonne direkt"],1,"Der Mond umkreist die Erde.","Denk an unseren Begleiter."),"Die Erde"),
 ("Glocken zählen","Rechnen mit Gruppen.",*math_task(8,"×",5,3)),
 ("Wörter untersuchen","Silben und Wortarten.",question("Welche Silbe ergänzt LA zu LAMA?",["MO","MA","MI"],2,"LA und MA ergeben LAMA.","Lies beide Silben langsam."),"MA"),
 ("Rechensteine ordnen","Rechnen mit größeren Zahlen.",*math_task(63,"−",27,3)),
 ("Wörter verändern","Mehrzahl und Wortfamilien.",question("Aus Tanne wird Kanne.|Welcher Buchstabe ist neu?",["K","T","A"],1,"T wird durch K ersetzt.","Schau auf den Anfang."),"K"),
 ("Ein Muster entschlüsseln","Logik und Zahlenfolgen.",question("Was folgt?|3, 6, 9, 12, ...",["13","14","15"],3,"Die Folge wächst um 3.","Addiere immer 3."),"15"),
 ("Sätze bauen","Zeitformen, Mehrzahl und Reime.",question("Welches Wort hat zwei Silben?",["Baum","Lama","Elefant"],2,"La-ma hat zwei Silben.","Klatsche die Silben."),"Lama"),
 ("Pflanzen beobachten","Licht und Wachstum.",question("Welcher Pflanzenteil nimmt|meist Licht auf?",["Wurzel","Blatt","Samen"],2,"Blätter nutzen Licht.","Schau auf die grünen Teile."),"Blatt"),
 ("Runen entziffern","Großschreibung und Englisch.",question("Welches Wort ist ein Tier?",["Tanne","Nase","Hase"],3,"Ein Hase ist ein Tier.","Lies alle Wörter."),"Hase"),
 ("Den Kartenweg finden","Orientierung und Richtungen.",question("Du blickst nach Norden.|Wo liegt Osten?",["Rechts","Links","Hinter dir"],1,"Osten liegt rechts von Norden.","Denke an eine Karte."),"Rechts"),
 ("Genau lesen","Lesen und logisch schließen.",question("Welches Wort bezeichnet|eine Person?",["Fisch","Oma","Mond"],2,"Oma bezeichnet eine Person.","Lies die Wörter."),"Oma"),
 ("Buchstaben entdecken","Anlaute und Rechtschreibung.",question("Welche Schreibweise stimmt?",["Blume","Blumme","Bluhme"],1,"Blume schreibt man mit einem m.","Das u klingt lang."),"Blume"),
 ("Silberstücke zählen","Plus und Malaufgaben.",*math_task(9,"×",7,1)),
 ("Kristalle berechnen","Zahlen und Rechenwege.",*math_task(84,"−",39,2)),
 ("Pilze erforschen","Lebewesen im Wald.",question("Pilze gehören zu ...",["den Tieren","den Pflanzen","einem eigenen Reich"],3,"Pilze bilden ein eigenes Reich.","Pilze sind keine Pflanzen."),"einem eigenen Reich"),
 ("Quellen und Wasser","Wasserkreislauf.",question("Was entsteht beim Verdunsten|von Wasser?",["Wasserdampf","Sand","Salz"],1,"Wasser wird zu Wasserdampf.","Wärme hilft beim Verdunsten."),"Wasserdampf"),
]
assert len(EXTRA_CONTENT)==N-10
for title,desc,task,candidate in EXTRA_CONTENT:
    TASKS.append(task);SITE_TASKS.append(len(TASKS));AI_VARIANTS[len(TASKS)]=candidate
# Cross-use alternate challenges in matched curriculum pairs.
PAIR_EXTRA=[5,7,9,10,19,0,8,1,6,2,12,18,10,2,15,14,17,16,11,4]
for other in PAIR_EXTRA:
    ALT_TASK.append(SITE_TASKS[10+other])
from raetselwerkstatt import apply as upgrade_riddles
upgrade_riddles(TASKS, SITE_TASKS, ALT_TASK, AI_VARIANTS)
assert len(SITE_TASKS)==len(ALT_TASK)==N
# Preserve the existing variants, then rotate in the authored riddles.
# One flat native list and per-slot offsets/counts, with no second game engine.
from raetselwerkstatt import HUMOR_VARIANTS
import textwrap
def wrap_riddle(text):
    return "|".join(textwrap.wrap(text, width=40, break_long_words=False, break_on_hyphens=False))
TASK_POOLS=[[a,c] if a!=c else [a] for a,c in zip(SITE_TASKS,ALT_TASK)]
for site,prompt,options,correct,feedback,hint in HUMOR_VARIANTS:
    assert 3<=site<=N
    assert len(set(options))==3 and 1<=correct<=3 and hint and not hint.startswith("Überlege")
    TASKS.append(question(wrap_riddle(prompt),options,correct,wrap_riddle(feedback),hint))
    TASK_POOLS[site-1].append(len(TASKS))
    AI_VARIANTS[len(TASKS)]=options[correct-1]
from raetselvielfalt import expand as expand_site_riddles
expand_site_riddles(TASKS, TASK_POOLS, AI_VARIANTS, SITE_TASKS, question, wrap_riddle)
from entgeisterung import REPAIR_ENCOUNTERS, PILOT_DAMAGE
# Authored restoration tasks belong to the same bank, not a second runtime.
# Append before Logicals to preserve their contiguous suffix used in tests.
assert set(REPAIR_ENCOUNTERS)|set(PILOT_DAMAGE)=={n[0] for n in NODES[2:]}
assert not set(REPAIR_ENCOUNTERS)&set(PILOT_DAMAGE)
REPAIR_TASKS={}
for site,(name,*_) in enumerate(NODES,1):
    if name not in REPAIR_ENCOUNTERS:continue
    _,task=REPAIR_ENCOUNTERS[name]
    assert len(set(task[1]))==3 and 1<=task[2]<=3
    TASKS.append(task);REPAIR_TASKS[site]=len(TASKS)
from korrumpierung import REPAIR_LOGICALS, add_quizzes, pack_pools
REPAIR_QUIZ_IDS=add_quizzes(TASKS,question)
PACK_TASK=REPAIR_QUIZ_IDS[3]
REST_TASK=65
GOOSE_TASK=8
GOOSE_DETOUR_TASK=60
from logicals import append_tasks as append_logicals, native_condition, replace_quizzes, help_for
LOGICALS=append_logicals(TASKS, TASK_POOLS, question)
REPAIR_TASKS.update({3:3,8:8,5:next(t for t in TASK_POOLS[4] if t in LOGICALS)})
assert set(REPAIR_TASKS)==set(range(3,N+1))
# Keep legacy repair IDs stable; replacement puzzles use existing quiz IDs.
REPAIR_CARD_POOLS=[[] for _ in NODES]
REPAIR_CARD_TASKS=append_logicals(TASKS,REPAIR_CARD_POOLS,question,puzzles=REPAIR_LOGICALS)
LOGICALS.update(REPAIR_CARD_TASKS)
replace_quizzes(TASKS, TASK_POOLS, AI_VARIANTS, LOGICALS, question)
REPAIR_POOLS=pack_pools(REPAIR_TASKS,REPAIR_QUIZ_IDS,{p["site"]:k for k,(p,_) in REPAIR_CARD_TASKS.items()},N)
REPAIR_ALL={k for pool in REPAIR_POOLS for k in pool}
from raetselwerkstatt import order_pools
order_pools(TASK_POOLS)
TASK_POOL=[];TASK_OFFSETS=[];TASK_COUNTS=[]
for pool in TASK_POOLS:
    TASK_OFFSETS.append(len(TASK_POOL)+1)
    TASK_COUNTS.append(len(pool))
    TASK_POOL.extend(pool)
assert len(TASK_OFFSETS)==len(TASK_COUNTS)==N
assert all(1<=n<=len(TASKS) for n in TASK_POOL)

assert all(1<=t[2]<=len(t[1])==3 for t in TASKS)
assert all(str(c) in t[1] for i,t in enumerate(TASKS,1) if (c:=AI_VARIANTS.get(i)) is not None)

WORDS=["KARTE","KARTEN","STERN","STERNE","ERNTE","TANTE","KANTE","KANTEN","RASTE","RASTEN","RATEN","RATTE","RATTEN","NASE","NASEN","RAKETE","RAKETEN","KASSE","KASSEN","TEE","TEES","SEE","SEEN","ARTEN","ERSTE","ASTERN","TASSE","TASSEN","TASTE","TASTEN","KETTE","KETTEN"]
from flower_bank import FLOWERS, LETTERS as FLOWER_LETTERS, NAMES as FLOWER_NAMES, ALPHABET as FLOWER_ALPHABET, KEYS as FLOWER_KEYS, ALL_WORDS as FLOWER_WORDS
assert all(set(w)<=set("EKARTNS") and "E" in w and len(w)>=3 for w in WORDS)
VARS={"Phase":"Modus","Klick":0,"Aktion":0,"AktionPhase":"Modus","Spieler":1,"Hotseat":0,"Runde":1,"Zug":1,"Ziel":0,"Aufgabe":0,"Startort":0,"AktuellerOrt":0,"I":0,"Kopf":0,"Temp":0,"Andere":0,"Sieg":0,"Blau":0,"Rot":0,"BesteWahl":0,"BesterWert":-1,"Wert":0,"Antwort":0,"Richtig":0,"RouteIndex":0,"RueckPhase":"","Wort":"","Hinweis":"","Wortmeldung":"","MuffinVorrat":12,"GansX":0,"GansY":1,"GansSchritte":0,"GansFehler":0,"GansRichtung":0,"GansMeldung":"","GegnerStufe":2,"GegnerKandidat":"","GegnerLetztesZiel":0,"BasisAufgabe":0,"VersuchIndex":0,"Fehlerbild":"Falsch","Expeditionen":0,"LernCodeFertig":0,"LernCodeAbbruch":0,"LernCodeWartezeit":0,"GeistMission":0,"GeistA":0,"GeistB":0,"GeistArt":0,"GeistErwartet":0,"GeistSoll":0,"GeistAntwortZahl":0,"GeistProgramOK":0,"GeistTestRichtig":0,"GeistTestFalsch":0,"GeistFrage":"","GeistMeldung":"","GeistWahl1":0,"GeistWahl2":0,"GeistWahl3":0,"GeistRichtig":0,"GeistTextfrage":"","GeistTextloesung":"","GeistUebung":0,"GeistUebungOK":0,"GeistSpruenge":0,"GeistOben":0,"GeistPruefwert":0,"GeistPruefOK":0,"Grenze":0,"Parität":0,"Zahl":0,"Rest":0}
# Antibald's public answer candidate per task ("" = none, he then guesses).
# One native list instead of one comparison block per task.
_BASE_CANDIDATES={1:27,2:9,3:4,4:"Wasser",5:12,6:"H",7:"Erde dreht sich",8:"S, 4×O, N",9:"Licht + Wasser",10:"3500 ml"}
GEGNER_KANDIDATEN=[str(AI_VARIANTS.get(k,_BASE_CANDIDATES.get(k,""))) for k in range(1,len(TASKS)+1)]
assert all(c=="" or c in map(str,TASKS[k][1]) for k,c in enumerate(GEGNER_KANDIDATEN))
def bubble_text(text):
    # "|" marks manual line breaks on backdrops; a speech bubble wraps itself.
    return " ".join(str(text).replace("|"," ").split())
def resolution_text(t):
    answer=str(t[1][t[2]-1])
    return bubble_text("Richtig ist: „"+answer+"“"+("" if answer[-1:] in ".!?" else ".")+" "+t[3])
LISTS={"Namen":[n[0] for n in NODES],"X":[n[1] for n in NODES],"Y":[n[2] for n in NODES],
       "KanteA":[a for a,b in EDGES],"KanteB":[b for a,b in EDGES],"Besitz":[1,2]+[0]*(N-2),"Ort":[1,2],"Eltern":[0]*N,"Queue":[],"Route":[],
       "Loesung":[t[2] for t in TASKS],"GegnerKandidaten":GEGNER_KANDIDATEN,"Tipp":[t[4] for t in TASKS],"Erklaerung":[bubble_text(t[3]) for t in TASKS],"Aufloesungstext":[resolution_text(t) for t in TASKS],"Option1":[t[1][0] for t in TASKS],"Option2":[t[1][1] for t in TASKS],"Option3":[t[1][2] for t in TASKS],"Wortliste":WORDS,"Funde1":[],"Funde2":[],"Koerbe":[0,0,0],"DistanzBlau":TO_BLUE,"Aufgabenpool":TASK_POOL,"Aufgabenoffset":TASK_OFFSETS,"Aufgabenzahl":TASK_COUNTS,"Versuche":[0]*(N*2),"GeistArtAmOrt":[0]*N,"GeistAAmOrt":[0]*N,"GeistBAmOrt":[0]*N}
VARS.update({"MuffinSoll":4,"MuffinRest":0})
VARS.update({"LogikN":0,"LogikAuswahl":0,"LogikTausch":0,"LogikFehler":0,"LogikBotI":0,"LogikBotJ":0})
# Public rules, not a solution bank. One native checker handles all tasks.
LOGIK_VISUALS=[]
LOGIK_KARTEN=[]; LOGIK_START=[]; LOGIK_OFF=[]; LOGIK_COUNT=[]
LOGIK_OP=[]; LOGIK_A=[]; LOGIK_B=[]
for i in range(1,len(TASKS)+1):
    LOGIK_OFF.append(len(LOGIK_OP)+1)
    if i not in LOGICALS:
        LOGIK_KARTEN.extend([0]*4); LOGIK_START.append(""); LOGIK_COUNT.append(0)
        continue
    puzzle,start=LOGICALS[i]
    LOGIK_START.append("".join(map(str,start)))
    LOGIK_COUNT.append(len(puzzle["clues"]))
    for _,op,a,c in puzzle["clues"]:
        LOGIK_OP.append(op); LOGIK_A.append(a); LOGIK_B.append(c)
    for label in puzzle["labels"]:
        motif={"Verrückte Häuserstraße":"house","Tränke gegen Schluckauf":"potion"}.get(puzzle["title"],"plain")
        key=(label,motif)
        if key not in LOGIK_VISUALS: LOGIK_VISUALS.append(key)
        LOGIK_KARTEN.append(LOGIK_VISUALS.index(key)+1)
    LOGIK_KARTEN.extend([0]*(4-len(puzzle["labels"])))
VARS.update({n:0 for n in ("LogikRegelNr","LogikRegelIndex","LogikA","LogikB","LogikOp")})
LISTS.update({"LogikAnzahl":[len(LOGICALS[i][0]["labels"]) if i in LOGICALS else 0 for i in range(1,len(TASKS)+1)],
    "LogikReihe":[], "LogikKarten":LOGIK_KARTEN, "LogikStart":LOGIK_START,
    "LogikZahl":[int(label) if label.isdecimal() else 0 for label,_ in LOGIK_VISUALS],
    "LogikRegelOffset":LOGIK_OFF,"LogikRegelZahl":LOGIK_COUNT,
    "LogikHilfe":[help_for(LOGICALS[i][0]) if i in LOGICALS else "" for i in range(1,len(TASKS)+1)],
    "LogikRegelOp":LOGIK_OP,"LogikRegelA":LOGIK_A,"LogikRegelB":LOGIK_B})
VARS.update({"WeltWandel":"","UngeistWahl":0,"UngeistIst":0,"UngeistOK":0,"BlumenNr":1,"LernHilfeAktuell":0,"GegnerAnzeige":0})
LISTS.update({"Blumenwahl":[1,1],"BlumenBuchstaben":FLOWER_LETTERS,"BlumenWoerter":FLOWER_KEYS,
    "LernPruefungen":[0]*(2*len(TASKS)), "LernErfolge":[0]*(2*len(TASKS)),
    "LernSelbst":[0]*(2*len(TASKS)), "LernHilfen":[0]*(2*len(TASKS)),
    "ReparaturAufgabe":[REPAIR_TASKS.get(i,0) for i in range(1,N+1)],
    "ReparaturPool":[k for pool in REPAIR_POOLS for k in pool],
    "ReparaturNaechste":[0]*N,
    "LernArt":["logical" if i in LOGICALS else "muffins" if i in (3,PACK_TASK,REST_TASK) else "gansenroute" if i in (GOOSE_TASK,GOOSE_DETOUR_TASK) else "quiz" for i in range(1,len(TASKS)+1)]})
# Movement uses half points as integers in its native path search.
VARS.update({"WegeTraining":0,"WerkstattMeldung":"",
    "WegeZwischen":0,"WegeNachbar":0,"WegeKante":0,"WegeRest":0})
LISTS.update({"Ausgeruestet":[0,0]})
# Public 5x3 arenas (duellarenen.py). Each map site has one fixed arena;
# curses differ, the three runes always stand in the middle column.
# Antibald's routes are precomputed public banks per arena, role and level
# (tools/duell_analyse.py); no human plan is ever inspected.
DUEL_SITE_ARENA=[0]*30
_cycle=[a for a in range(2,len(ARENEN)+1)]+[1]
_k=0
for _site in range(1,31):
    if _site in (1,2,3,5):DUEL_SITE_ARENA[_site-1]=1   # castles and the two starting fronts: classic arena
    else:DUEL_SITE_ARENA[_site-1]=_cycle[_k%len(_cycle)];_k+=1
DUEL_BANK=[];DUEL_BANK_START=[];DUEL_BANK_COUNT=[]
DUEL_BANKS_PER_ARENA=9
for _nr in range(1,len(ARENEN)+1):
    _data=BANKEN[_nr]
    assert tuple(_data["flueche"])==tuple(ARENEN[_nr-1][1])
    _z=_data["zauber"]
    _banks=((_data["leicht"],0),                                     # 1 leicht
            (_data["schwer_verteidigung"]+_data["leicht"]*2,0),          # 2 normal, Antibald verteidigt
            (_data["schwer_angriff"]+_data["leicht"]*2,0),               # 3 normal, Antibald greift an
            (_data["schwer_verteidigung"],0),(_data["schwer_angriff"],0), # 4/5 schwer
            # 6-9 schwer mit eigenem gelernten und angelegten Schild (2) oder Stab (3)
            (_z["verteidigung_2"],2),(_z["verteidigung_3"],3),(_z["angriff_2"],2),(_z["angriff_3"],3))
    assert len(_banks)==DUEL_BANKS_PER_ARENA
    for _bank,_kind in _banks:
        DUEL_BANK_START.append(len(DUEL_BANK)+1);DUEL_BANK_COUNT.append(len(_bank))
        for _route in _bank:
            assert len(_route)==DUEL_STEPS and all(1<=c<=5 or (_kind==2 and 6<=c<=9) or (_kind==3 and 10<=c<=13) for c in _route)
            assert sum(1 for c in _route if c>5)<=1;DUEL_BANK.extend(_route)
VARS.update({"DuellAktiv":0,"DuellPlaner":1,"DuellAngreifer":0,"DuellSieger":0,
    "DuellSchritt":0,"DuellSeite":0,"DuellRichtung":5,"DuellFeld":0,"DuellNeu":0,
    "DuellX":0,"DuellY":0,"DuellBlauPunkte":0,"DuellRotPunkte":0,
    "DuellBotWahl":0,"DuellRückzug":0,"DuellDistanz":999,"DuellSuche":0,"DuellDistanzKandidat":0})
VARS.update({"DuellArena":1,"DuellBankSchlüssel":0,"DuellBotStart":0,"DuellCodeRichtung":0,"DuellCodeErste":0})
LISTS.update({"DuellPlanBlau":[],"DuellPlanRot":[],"DuellOrt":list(DUEL_START),"DuellVorschlag":list(DUEL_START),
    "DuellRunen":[0,0,0],"DuellFluchFeld":[0]*MAX_FLUECHE,
    "DuellArenaFlüche":[c for _,curses in ARENEN for c in (list(curses)+[0]*MAX_FLUECHE)[:MAX_FLUECHE]],
    "DuellOrtArena":DUEL_SITE_ARENA,"DuellBank":DUEL_BANK,"DuellBankStart":DUEL_BANK_START,
    "DuellBankAnzahl":DUEL_BANK_COUNT,
    "Kartendistanzen":[n for i in range(1,N+1) for n in distances(i)]})
# Equipment slot: 0 none, 2 shield, 3 staff; learned spells only.
VARS.update({
    "ZauberArt":2,"ZauberEingabe":0,"ZauberAntwort":0,"ZauberSoll":0,
    "ZauberFehler":0,"ZauberMeldung":"","DuellZauberWahl":0,"DuellPlanZauber":0,
    "DuellBefehl":0,"DuellSchutz":0,
    "DuellCodeFertig":0,"DuellCodeMeldung":"","DuellCodeZauber":0})
LISTS.update({"Schutzmagie":[0,0],"Runenmagie":[0,0],
    "Folge":[],"DuellMagieGenutzt":[0,0],"DuellZauberZiel":[0,0],"DuellEntwurf":[]})
# Muffin-Duell an der Muffinbank (Issue #42): open, alternating distribution
# duel with public baskets and portions. Antibald reads only the public state
# (capacities, offered/reserve portions, score and role) from a build-time bank.
from muffinduell import PORTIONEN as MUFFIN_PORTIONS, SPIELLAGEN as MUFFIN_LAYOUTS, bank as muffin_bank
MUFFIN_SITE=[n[0] for n in NODES].index("Muffinbank")+1
_mk,_ms,_mc,_mz=muffin_bank()
import ortskampf as ok
import wortbruecke as wb
assert set(ok.ORT)=={n[0] for n in NODES}
_ortarten,_ortvarianten=zip(*(ok.ORT[n[0]] for n in NODES))
_muffincodes=sorted(set(_mz))
assert len(_muffincodes)<=len(ok.ALPHABET)
_muffinchars={n:ok.ALPHABET[i] for i,n in enumerate(_muffincodes)}
_muffinrows=["".join(_muffinchars[n] for n in _mz[start-1:start-1+count]) for start,count in zip(_ms,_mc)]
assert [[_muffincodes[ok.ALPHABET.index(c)] for c in r] for r in _muffinrows]==[_mz[start-1:start-1+count] for start,count in zip(_ms,_mc)]
def intern_rows(rows):
    unique=list(dict.fromkeys(rows));index={row:i+1 for i,row in enumerate(unique)}
    refs=[index[row] for row in rows]
    assert [unique[i-1] for i in refs]==rows
    return unique,refs
_muffinunique,_muffinrefs=intern_rows(_muffinrows)
_muffinkeys=[int(k[1:]) for k in _mk]
assert len(set(_muffinkeys))==len(_mk)
VARS.update({"MuffinDuellLage":1,"MuffinDuellAmZug":1,"MuffinDuellWahl":0,"MuffinDuellKorb":0,
    "MuffinDuellLetzter":0,"MuffinDuellMeldung":"","MuffinDuellEnde":0,"MuffinDuellOK":0,
    "MuffinDuellSchlüssel":"","MuffinDuellIndex":0,
     "MuffinDuellPortion":0,"MuffinDuellI":0,"MuffinDuellJ":0,
    "MuffinDuellMax":0,"MuffinDuellMin":0,"MuffinDuellAngebot":0,"MuffinDuellVorrat":0,
    "MuffinDuellZufall":0,"MuffinDuellZuege":0})
LISTS.update({"MuffinDuellRest":[0,0,0],"MuffinDuellBesitz":[0,0,0],"MuffinDuellPortionen":[-n for n in MUFFIN_PORTIONS],
    "MuffinDuellLagen":[f for lage in MUFFIN_LAYOUTS for f in lage],
    "MuffinBankSchlüssel":_muffinkeys,"MuffinBankCodes":_muffincodes,"MuffinBankZug":_muffinunique,"MuffinBankVerweis":_muffinrefs})
# Gansenpost-Duell 3.1: one public wind per round, native flight rules.
# Antibald reads only the visible position, role, wind and remaining rounds.
import gansenduell
GANS_SITE=[n[0] for n in NODES].index("Gansenpost")+1
_gk,_gz=gansenduell.bank()
def wind_numeric_key(k):
    # Fixed physical tuple (ax,ay,dx,dy,l0,l1,l2) -> mixed-radix
    # integer. Exact bijection on its original coordinates and states.
    a,b,c,d,e,f,g=map(int,k[1:])
    return (((a+5*b)*15+c+5*d)*5+e)*25+5*f+g
_gnumeric=[wind_numeric_key(k) for k in _gk]
assert len(set(_gnumeric))==len(_gk)
_gtrim=[r.rstrip("0") for r in _gz]
_gunique,_grefs=intern_rows(_gtrim)
VARS.update({"GansDuellAmZug":1,"GansDuellRest":0,"GansDuellWind":2,"GansDuellZielFeld":0,
    "GansDuellZielX":0,"GansDuellZielY":0,"GansDuellDX":0,"GansDuellDY":0,"GansDuellLaenge":0,
    "GansDuellOK":0,"GansDuellTraegt":0,"GansDuellJ":0,
    "GansDuellMeldung":"","GansDuellLetzter":0,"GansDuellEnde":0,"GansDuellRunden":0,
    "GansDuellSchlüssel":"","GansDuellIndex":0,"GansDuellNormSeite":0,"GansDuellBankZeile":"",
    "GansDuellBankPos":0,"GansDuellMaske":0,"GansDuellAnzahl":0,"GansDuellWahl":0,"GansDuellKandidat":0,
    "OrtsduellAnzeige":1,"OrtsduellStand":0})
LISTS.update({"GansDuellPos":[0,1,4,1],"GansDuellBriefe":[0]*3,
    "GansDuellBriefFelder":[c for f in gansenduell.BRIEFE for c in f],
    "GansBankSchlüssel":_gnumeric,"GansBankZug":_gunique,"GansBankVerweis":_grefs,
    "GansBankAlphabet":list(gansenduell.ALPHABET),"GansBankBit":[1<<i for i in range(15)],
    "GansBankSpiegel":[0,2,1,4,3]})
assert [r.rstrip("0").ljust(40,"0") for r in _gz]==_gz
_ze,_zh=ok.zahl_bank()
_wk,_wh=wb.hard_bank()
_nk,_ne,_nh=ok.natur_bank()
# Store each distinct native policy row once. Reference lists are
# deterministic and reconstructed exactly at build time.
_zue,_zer=intern_rows(_ze);_zuh,_zhr=intern_rows(_zh)
_nue,_ner=intern_rows(_ne);_nuh,_nhr=intern_rows(_nh)
MINI_PHASES=("ZahlenDuell","WortDuell","NaturDuell")
ORTS_PHASES=("MuffinDuell","GansenDuell")+MINI_PHASES
VARS.update({"DuellArt":1,"DuellVariante":1,"MengenBild":1,"GansSpiegel":0,
    "MiniAmZug":1,"MiniRunde":3,"MiniEnde":0,"MiniOK":0,"MiniAktion":0,"MiniZuege":0,
    "MiniMeldung":0,"MiniGewinner":0,"MiniBankIndex":0,"MiniKandidaten":"","MiniSchwer":0,
    "MiniJ":0,"MiniPunkte":0,"MiniLetzter":0,
    "ZahlLage":1,"ZahlWert":1,"ZahlNeu":1,"ZahlRest":4,"ZahlZielBlau":1,"ZahlZielRot":1,
    "WortLayout":1,"WortAngriff":0,"WortAbwehr":0,"WortWahl":0,"WortFrei":0,
    "WortFeldA":0,"WortFeldB":0,"WortMaske":0,"WortKontaktNr":0,"WortNachbar":0,
    "NaturSonne":47,"NaturSaat":0,"NaturBlau":0,"NaturRot":0,"NaturFrei":0,"NaturNachbar":0})
LISTS.update({"DuellOrtArt":list(_ortarten),"DuellOrtVariante":list(_ortvarianten),
    "ZahlenLagen":[n for seed in ok.ZAHL_LAGEN for n in seed],
    "ZahlenLeicht":_zue,"ZahlenSchwer":_zuh,"ZahlenLeichtRef":_zer,"ZahlenSchwerRef":_zhr,
    "WortBankSchlüssel":_wk,"WortSchwer":_wh,
    "WortRunenProKante":[(m&wb.RUNES).bit_count() for m in wb.MASKS],
    "WortKantenA":[i for i,j in wb.EDGES],"WortKantenB":[j for i,j in wb.EDGES],
    "WortKantenMasken":list(wb.MASKS),
    "WortRandA":[int(bool(m&wb.HOME[0])) for m in wb.MASKS],
    "WortRandD":[int(bool(m&wb.HOME[1])) for m in wb.MASKS],
    "WortKontakt":[n for ns in wb.CONTACT for n in (*ns,*([0]*(6-len(ns))))],
    "WortGueltig":[int(e in es) for es in wb.VALID for e in range(1,23)],
    "WortPaarZuKante":list(wb.PAIR_EDGE),
    "NaturLagen":list(ok.NATUR_LAGEN),"NaturNachbarn":[n for ns in ok.NATUR_NACHBARN for n in (*ns,*([0]*(4-len(ns))))],
    "NaturBankSchlüssel":_nk,"NaturLeicht":_nue,"NaturSchwer":_nuh,"NaturLeichtRef":_ner,"NaturSchwerRef":_nhr})
# The authored works use the same guard/equipment rule authority as the old
# examples. Only source/visibility state is added; no second inventory.
VARS.update({"WerkArt":0,"WerkSeite":1,"WerkHilfe":0,"WerkMeldung":0,"WerkPlatz":0,"MagieMeldung":0,"WerkMagie":0})
LISTS.update({"GeistWerkAmOrt":[0]*N,"EigenerSchild":[0,0],"EigenesWerk":[0,0],"EigenerStab":[0,0],"JubelBereit":[0,0]})
VARS["SammlungRueck"]="Karte"
VARS.update({name: 0 for name in ("BurgStart", "BurgRunen", "BurgLetzteRune",
    "BurgTipp", "BurgBotPlan", "BurgBotRest", "BurgBotFeld", "BurgBankStufe")})
VARS["BurgSzene"] = ""
LISTS.update({
    "BurgMuster": [state for bank in fluchwerk.BANKS for state in bank],
    "BurgBankStart": [1 + sum(map(len, fluchwerk.BANKS[:i])) for i in range(len(fluchwerk.BANKS))],
    "BurgBankAnzahl": list(map(len, fluchwerk.BANKS)),
    "BurgLösungen": list(fluchwerk.SOLUTIONS),
})
VID={n:"v_"+str(i) for i,n in enumerate(VARS)}
LISTS["Gefundene Wörter"]=[]
LID={n:"l_"+str(i) for i,n in enumerate(LISTS)}
MID={n:"m_"+n for n in ("render","reise","gans_schritt","gans_programm","geist_programm","geist_pruefen","geist_textprogramm","geist_textpruefen","geist_logikprogramm","geist_uebung","geist_musterprogramm","lern_stop","held_test","held_stop","jubel_test","jubel_stop","zauber_test","duell_code_run","duell_code_stop","werk_vorbereiten","werk_test","werk_stationieren","erklaerbaer")}
SERIAL=0
# Block identities are opaque to Scratch. Compact globally unique, letter-led
# identifiers also keep the JSON object order stable in JavaScript. Keep at
# least 100 kB of online project.json headroom for learner-authored programs.
BLOCK_LETTERS="ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz"
BLOCK_DIGITS="0123456789"+BLOCK_LETTERS
def block_id(n):
    assert 0<n<len(BLOCK_LETTERS)*62*62
    return BLOCK_LETTERS[n//(62*62)]+BLOCK_DIGITS[(n//62)%62]+BLOCK_DIGITS[n%62]
class Blocks:
    def __init__(self):self.d={};self.comments={};self.parameters={};self.warps={}
    def new(self,op,inputs=None,fields=None,shadow=False):
        global SERIAL
        SERIAL+=1; k=block_id(SERIAL)
        node=dict(opcode=op,next=None,parent=None,inputs={},fields=fields or {},shadow=shadow,topLevel=False)
        self.d[k]=node
        for n,val in (inputs or {}).items():
            if isinstance(val,tuple):
                typ,ref=val
                if typ=="broadcast":node["inputs"][n]=[1,[11,ref,MID[ref]]];continue
                if typ=="rep":node["inputs"][n]=[3,ref,[10,""]]
                elif typ in ("bool","sub"):node["inputs"][n]=[2,ref]
                elif typ=="menu":node["inputs"][n]=[1,ref]
                else:raise ValueError(val)
                if ref:self.d[ref]["parent"]=k
            else:node["inputs"][n]=[1,[4,str(val)]] if isinstance(val,(int,float)) else [1,[10,str(val)]]
        return k
    def rep(self,op,**kw):return ("rep",self.new(op,kw))
    def boolean(self,op,**kw):return ("bool",self.new(op,kw))
    def menu(self,op,field,val):return ("menu",self.new(op,fields={field:[val,None]},shadow=True))
    def seq(self,*items):
        ids=[]
        for it in items:
            if isinstance(it,list):ids.extend(it)
            elif it is not None:ids.append(it)
        for a,b in zip(ids,ids[1:]):self.d[a]["next"]=b;self.d[b]["parent"]=a
        return ids[0] if ids else None
    def sub(self,*ids):return ("sub",self.seq(*ids))
    def hat(self,op,items,fields=None,x=40,y=40):
        h=self.new(op,fields=fields);self.d[h].update(topLevel=True,x=x,y=y);a=self.seq(*items)
        if a:self.d[h]["next"]=a;self.d[a]["parent"]=h
    def recv(self,n,items,y=40,x=40):self.hat("event_whenbroadcastreceived",items,{"BROADCAST_OPTION":[n,MID[n]]},x=x,y=y)
    def note(self,block,message,x,y,w=210,h=74):
        self.comments["c_"+block]=dict(blockId=block,x=x,y=y,width=w,height=h,minimized=False,text=message)
        self.d[block]["comment"]="c_"+block
    def v(self,n):return ("rep",self.new("data_variable",fields={"VARIABLE":[n,VID[n]]}))
    def set(self,n,val):return self.new("data_setvariableto",{"VALUE":val},{"VARIABLE":[n,VID[n]]})
    def change(self,n,val):return self.new("data_changevariableby",{"VALUE":val},{"VARIABLE":[n,VID[n]]})
    def item(self,n,i):return ("rep",self.new("data_itemoflist",{"INDEX":i},{"LIST":[n,LID[n]]}))
    def length(self,n):return ("rep",self.new("data_lengthoflist",fields={"LIST":[n,LID[n]]}))
    def has(self,n,val):return ("bool",self.new("data_listcontainsitem",{"ITEM":val},{"LIST":[n,LID[n]]}))
    def replace(self,n,i,val):return self.new("data_replaceitemoflist",{"INDEX":i,"ITEM":val},{"LIST":[n,LID[n]]})
    def add(self,n,val):return self.new("data_addtolist",{"ITEM":val},{"LIST":[n,LID[n]]})
    def clear(self,n):return self.new("data_deletealloflist",fields={"LIST":[n,LID[n]]})
    def eq(self,a,b):return self.boolean("operator_equals",OPERAND1=a,OPERAND2=b)
    def gt(self,a,b):return self.boolean("operator_gt",OPERAND1=a,OPERAND2=b)
    def lt(self,a,b):return self.boolean("operator_lt",OPERAND1=a,OPERAND2=b)
    def neg(self,a):return self.boolean("operator_not",OPERAND=a)
    def both(self,a,b):return self.boolean("operator_and",OPERAND1=a,OPERAND2=b)
    def either(self,a,b):return self.boolean("operator_or",OPERAND1=a,OPERAND2=b)
    def plus(self,a,b):return self.rep("operator_add",NUM1=a,NUM2=b)
    def minus(self,a,b):return self.rep("operator_subtract",NUM1=a,NUM2=b)
    def times(self,a,b):return self.rep("operator_multiply",NUM1=a,NUM2=b)
    def div(self,a,b):return self.rep("operator_divide",NUM1=a,NUM2=b)
    def join(self,a,b):return self.rep("operator_join",STRING1=a,STRING2=b)
    def rand(self,a,b):return self.rep("operator_random",FROM=a,TO=b)
    def strlen(self,a):return self.rep("operator_length",STRING=a)
    def letter(self,n,s):return self.rep("operator_letter_of",LETTER=n,STRING=s)
    def iff(self,c,yes,no=None):
        ins={"CONDITION":c,"SUBSTACK":self.sub(*yes)}
        if no is not None:ins["SUBSTACK2"]=self.sub(*no)
        return self.new("control_if" if no is None else "control_if_else",ins)
    def repeat(self,count,items):return self.new("control_repeat",{"TIMES":count,"SUBSTACK":self.sub(*items)})
    def until(self,c,items):return self.new("control_repeat_until",{"CONDITION":c,"SUBSTACK":self.sub(*items)})
    def forever(self,items):return self.new("control_forever",{"SUBSTACK":self.sub(*items)})
    def waituntil(self,c):return self.new("control_wait_until",{"CONDITION":c})
    def wait(self,s):return self.new("control_wait",{"DURATION":s})
    def send(self,n,wait=True):return self.new("event_broadcastandwait" if wait else "event_broadcast",{"BROADCAST_INPUT":("broadcast",n)})
    def back(self,n):return self.new("looks_switchbackdropto",{"BACKDROP":self.menu("looks_backdrops","BACKDROP",n) if isinstance(n,str) else n})
    def costume(self,n):return self.new("looks_switchcostumeto",{"COSTUME":self.menu("looks_costume","COSTUME",n) if isinstance(n,str) else n})
    def show(self,yes=True):return self.new("looks_show" if yes else "looks_hide")
    def go(self,x,y):return self.new("motion_gotoxy",{"X":x,"Y":y})
    def glide(self,x,y):return self.new("motion_glidesecstoxy",{"SECS":.18,"X":x,"Y":y})
    def monitor(self,n,on):return self.new("data_showvariable" if on else "data_hidevariable",fields={"VARIABLE":[n,VID[n]]})
    def say(self,s):return self.new("looks_say",{"MESSAGE":s})
    def arg(self,name,boolean=False):
        k=self.new("argument_reporter_boolean" if boolean else "argument_reporter_string_number",fields={"VALUE":[name,None]})
        return ("bool" if boolean else "rep",k)
    def procedure(self,name,items,x=40,y=40,params=(),warp=False):
        d=self.new("procedures_definition")
        proto=self.new("procedures_prototype",shadow=True)
        self.d[proto]["parent"]=d
        ids=[proto+"_arg"+str(i) for i in range(len(params))]
        assert name.count("%s")+name.count("%b")==len(params)
        self.parameters[name]=ids
        for aid,(label,boolean) in zip(ids,params):
            arg=self.new("argument_reporter_boolean" if boolean else "argument_reporter_string_number",fields={"VALUE":[label,None]},shadow=True)
            self.d[arg]["parent"]=proto
            self.d[proto]["inputs"][aid]=[1,arg]
        self.d[proto]["mutation"]={"tagName":"mutation","children":[],"proccode":name,"argumentids":json.dumps(ids),"argumentnames":json.dumps([label for label,_ in params],ensure_ascii=False),"argumentdefaults":json.dumps([False if boolean else "" for _,boolean in params]),"warp":"true" if warp else "false"}
        self.warps[name]=warp
        self.d[d]["inputs"]={"custom_block":[1,proto]}
        self.d[d].update(topLevel=True,x=x,y=y)
        first=self.seq(*items)
        if first:self.d[d]["next"]=first;self.d[first]["parent"]=d
        return d
    def call(self,name,*values):
        ids=self.parameters.get(name,[])
        assert len(ids)==len(values),(name,values)
        k=self.new("procedures_call",dict(zip(ids,values)))
        self.d[k]["mutation"]={"tagName":"mutation","children":[],"proccode":name,"argumentids":json.dumps(ids),"warp":"true" if self.warps.get(name) else "false"}
        return k
def sprite(name,blocks,cs,x=0,y=0,visible=False,sounds=None,layer=1):
    return dict(isStage=False,name=name,variables={},lists={},broadcasts={},blocks=blocks.d,comments=blocks.comments,currentCostume=0,costumes=cs,sounds=sounds or [],volume=100,layerOrder=layer,visible=visible,x=x,y=y,size=100,direction=90,draggable=False,rotationStyle="don't rotate")
def clone_group(name,count,cs,var,layer,body,x=0,y=0,note=""):
    """One editable sprite whose `count` native members share one costume set.
    The original is member 1; each clone keeps its own local number, so the
    editor loads every costume only once (same pattern as `Wachen`)."""
    b=Blocks();vid="nr_"+"".join(c if c.isalnum() else "_" for c in name)
    nr=lambda:("rep",b.new("data_variable",fields={"VARIABLE":[var,vid]}))
    body(b,nr)
    first=b.procedure("Mitglieder anlegen",[b.new("data_setvariableto",{"VALUE":count},{"VARIABLE":[var,vid]}),
        b.repeat(count-1,[b.new("control_create_clone_of",{"CLONE_OPTION":b.menu("control_create_clone_of_menu","CLONE_OPTION","_myself_")}),
            b.new("data_changevariableby",{"VALUE":-1},{"VARIABLE":[var,vid]})])],x=40,y=420,warp=True)
    b.note(first,note or f"{count} gleichartige Anzeigen teilen sich diese Kostüme: Die Figur selbst ist Nummer 1, jeder Klon merkt sich in „{var}“ seine eigene Nummer.",420,420,260,86)
    b.hat("event_whenflagclicked",[b.show(False),b.call("Mitglieder anlegen")],x=40,y=320)
    t=sprite(name,b,cs,x,y,layer=layer)
    t["variables"]={vid:[var,1]}
    return t
def phase(b,*names,internal=False):
    if len(names)>=3:
        assert all("|" not in n for n in names)
        result=b.boolean("operator_contains",STRING1="|"+"|".join(names)+"|",
            STRING2=b.join("|",b.join(b.v("Phase"),"|")))
    else:
        result=b.eq(b.v("Phase"),names[0])
        for n in names[1:]:result=b.either(result,b.eq(b.v("Phase"),n))
    if internal:return result
    # Public sprite rendering stays on the map throughout the bot's private
    # task phases, even if a nested task broadcasts render directly.
    result=b.both(b.eq(b.v("GegnerAnzeige"),0),result)
    return b.either(result,b.gt(b.v("GegnerAnzeige"),0)) if "Reise" in names else result
def ishuman(b):
    return b.either(b.eq(b.v("Hotseat"),1),b.eq(b.v("Spieler"),1))
def verhext(q):
    return q.both(q.eq(q.v("GegnerStufe"),4),q.eq(q.v("Hotseat"),0))
def ausruestungswechsel_moeglich(q):
    return q.eq(q.item("Besitz",q.item("Ort",q.v("Spieler"))),q.v("Spieler"))
def stiefel_angelegt(q,side):
    return q.eq(q.item("Ausgeruestet",side()),STIEFEL)
def own_spell_ready(q,side,kind):
    return q.both(spell_available(q,side,kind),q.eq(q.item("EigenerSchild" if kind==2 else "EigenerStab",side()),1))
def magie_noetig(q,site):
    # The existing entgeisterung predicate is the world authority. The
    # enemy castle is a distinct strategic target, not a new world state.
    return q.both(verhext(q),q.both(q.eq(q.v("Spieler"),1),
        q.either(entgeistert(q,site),q.both(q.eq(site(),2),q.eq(q.item("Besitz",site()),2)))))
def magie_reise_bereit(q):
    return q.both(verhext(q),q.both(q.eq(q.v("Spieler"),1),q.either(own_spell_ready(q,lambda:1,2),own_spell_ready(q,lambda:1,3))))
def staff_task(q):
    return q.either(q.eq(q.v("Aufgabe"),21),q.eq(q.v("Aufgabe"),163))
STAFF_HINTS=("Mein Stab: Erzeuge drei Runen ab Start, jeweils +2.",
             "Dein Stab: 10, 12, 14. Bei welchem zweiten Wechsel blinkt die Lampe?")
def conquest_cheer(q):
    # settle_body sets Richtig only for a completed conquest, after any guard.
    # Own movement and the private bot turn never qualify.
    return q.both(ishuman(q),q.both(q.eq(q.v("Richtig"),1),q.gt(q.v("Ziel"),2)))
def first_cheer(q):
    return q.both(conquest_cheer(q),q.eq(q.item("JubelBereit",q.v("Spieler")),0))
def repeat_cheer(q):
    return q.both(conquest_cheer(q),q.eq(q.item("JubelBereit",q.v("Spieler")),1))
def entgeistert(b,index):
    # No separate persistent curse flag: a non-castle site owned by Antibald
    # is cursed in solo mode, never merely because a human plays red.
    return b.both(b.eq(b.v("Hotseat"),0),b.both(b.gt(index(),2),b.eq(b.item("Besitz",index()),2)))
def button(name,label,action,x,y,phases,w=116,h=40,cond=None,duel=False,icon_path=None,phase_labels=None,conquest_label=None,first_x=None):
    b=Blocks()
    visible=phase(b,*phases)
    if cond:visible=b.both(visible,cond(b))
    move=[b.iff(first_cheer(b),[b.go(first_x,y)],[b.go(x,y)])] if first_x is not None else []
    labels=[b.iff(phase(b,ph),[b.costume(ph)]) for ph in phase_labels] if phase_labels else []
    if conquest_label:
        labels=[b.iff(b.both(ishuman(b),b.both(b.eq(b.v("DuellSieger"),b.v("Spieler")),b.neg(b.eq(b.item("Besitz",b.v("Ziel")),b.v("Spieler"))))),[
            b.iff(entgeistert(b,lambda:b.v("Ziel")),[b.costume("Befreien")],[b.costume("Erobern")])],[b.costume(name)])]
    b.recv("render",[b.iff(visible,[*move,*labels,b.show()],[b.show(False)])])
    if name in ("Geist Tanz","Geist Rechnen","Geist Muster weiter"):
        lesson_visible=b.both(phase(b,*phases),cond(b))
        b.recv("geist_uebung",[b.iff(lesson_visible,[b.show()],[b.show(False)])])
    clickable=b.both(phase(b,*phases),b.either(b.eq(b.v("Hotseat"),1),b.eq(b.v("DuellPlaner"),1)) if duel else ishuman(b))
    if cond:clickable=b.both(clickable,cond(b))
    b.hat("event_whenthisspriteclicked",[b.iff(b.both(b.eq(b.v("Klick"),0),clickable),[b.set("Klick",action)])],y=160)
    primary=name in ("Nächster Zug","Jubel gestalten","Heldenstart fertig","Jubelwerkstatt fertig","Muffin prüfen","Gans prüfen","Wort prüfen","Übergabe")
    if icon_path:
        # Compact map controls: retain a faint full-size touch target, but
        # draw only a small borderless medallion and a fine vector symbol.
        body=f'<rect x="1" y="1" width="{w-2}" height="{h-2}" rx="7" fill="{PAPER}" fill-opacity=".06"/>'
        body+=circle(w/2,h/2,9,PAPER)
        body+=f'<g transform="translate({w/2} {h/2}) scale(.6) translate(-12 -12)">'+path(icon_path,"none","#41694d" if name=="Karte prüfen" else INK,2.7)+"</g>"
    else:
        body=rect(1,1,w-2,h-2,"#41694d" if primary else PAPER,8,INK,1.5)
        difficulty={"Gegner leicht":"Zum Lernen","Gegner normal":"Für Geübte","Gegner schwer":"Für Könner","Gegner verhext":"Zauber nötig"}
        if name in difficulty:
            body+=text(w/2,15,label,14,INK,700)+text(w/2,30,difficulty[name],11.5,INK,600)
        else:body+=text(w/2,h/2+5,label,min(15,(w-10)/max(1,len(label)*.57)),"#fff9e6" if primary else INK,700)
    if phase_labels:
        cs=[costume(ph,w,h,rect(1,1,w-2,h-2,"#41694d",8,INK,1.5)+
            text(w/2,h/2+5,word,min(15,(w-10)/max(1,len(word)*.57)),"#fff9e6",700)) for ph,word in phase_labels.items()]
    else:cs=[costume(name,w,h,body)]
    if conquest_label:
        cs += [costume(key,w,h,rect(1,1,w-2,h-2,PAPER,8,INK,1.5)+text(w/2,h/2+5,word,min(15,(w-10)/max(1,len(word)*.57)),INK,700)) for key,word in (("Befreien","Stätte befreien"),("Erobern","Aufgabe lösen"))]
    return sprite(name,b,cs,x,y,layer=30)
def building(kind,color):
    # Small original vector silhouettes; site marker and flag are separate from terrain.
    if kind=="castle":
        return rect(18,16,30,31,"#ece4c0",2,INK)+rect(8,10,13,39,"#e3dbb7",2,INK)+rect(45,10,13,39,"#e3dbb7",2,INK)+path("M8 10L14 0L21 10M45 10L51 0L58 10",color,INK)+rect(27,29,12,18,INK,5)
    if kind=="muffin":
        return path("M17 25L24 45H43L50 25Z","#bd8954",INK)+circle(33,22,17,"#e7ae6a",INK)+circle(27,17,2,INK)+circle(40,22,2,INK)
    if kind=="book":
        return path("M8 10Q23 3 33 12Q44 3 58 10V42Q44 36 33 45Q23 36 8 42Z","#f8edc8",INK,2)+path("M33 12V45M14 17L26 19M40 19L52 17", "none",color,2)
    if kind=="gear":
        return "".join(rect(29,3,8,44,color,2,INK) if a==0 else f'<rect x="29" y="3" width="8" height="44" rx="2" fill="{color}" stroke="{INK}" transform="rotate({a} 33 25)"/>' for a in range(0,180,45))+circle(33,25,17,color,INK,2)+circle(33,25,7,PAPER,INK,2)
    if kind=="star":
        return path("M32 2L38 19L56 19L42 30L47 47L32 36L17 47L22 30L8 19L26 19Z","#f6d26d",INK,2)
    if kind=="leaf":
        return path("M14 39Q8 7 52 6Q57 39 26 44Z","#83ba70",INK,2)+path("M17 46L43 17","none",INK,2)
    if kind=="water":
        return path("M33 3Q10 29 18 42Q33 57 48 42Q56 28 33 3Z","#75b8d7",INK,2)
    return rect(14,22,39,26,"#f1deb0",2,INK)+path("M7 23L33 2L60 23Z",color,INK,2)+rect(27,32,12,16,INK,2)+(rect(42,29,8,8,"#a4ced9",1) if kind=="house" else path("M17 28L49 28L33 38Z","#f8efdb",INK))
def legal_destination(q,target):
    return q.gt(q.item("Eltern",target()),0)

def guard_site_valid(q,index):
    return q.both(q.gt(index(),2),q.eq(q.item("Besitz",index()),q.v("Spieler")))

def site_sprite(index,node):
    label,x,y,kind=node
    cs=[]
    for owner,color in enumerate((GOLD,BLUE,RED)):
        for reach in ((0,1,2,3) if owner==2 else (0,1,2)):
            # Neutral sites are actual landmarks, not a row of identical tokens.
            body=""
            if reach:
                body+=path("M5 26Q3 15 13 10Q19 3 34 7Q48 5 51 20L47 30H8Z","#e6d9ef" if reach==3 else "#a7dce5" if reach==2 else "#f6e5a5","#e7fcff" if reach==2 else "#fff7d4",2)
            else:
                body+='<ellipse cx="28" cy="27" rx="18" ry="5" fill="#546746" fill-opacity=".22"/>'
            body+=f'<g transform="translate(10 2) scale(.53)">{landmark(label,kind,color,building)}</g>'
            cursed=body+path("M8 24Q7 17 15 16Q12 10 23 10Q28 3 35 11Q46 9 48 18Q54 22 47 28H12Z","#746383","#483e57",.7).replace('fill="#746383"','fill="#746383" fill-opacity=".72"')+path("M25 9L30 17L26 21L33 27","none","#eed6f2",1.3)
            # The border remains visible even over the curse artwork.
            if reach:
                ring=path("M5 26Q3 15 13 10Q19 3 34 7Q48 5 51 20L47 30H8Z","none","#8b63aa" if reach==3 else "#3294b6" if reach==2 else "#d49b20",2.5)
                body+=ring
                cursed+=ring
            if reach==3:
                lock=path("M8 13V9Q8 3 14 3Q20 3 20 9V13","none","#f8efff",2.5)+rect(6,11,16,12,"#8b63aa",3,"#f8efff",1.3)+circle(14,16,1.7,"#fff9e6")
                body+=lock;cursed+=lock
            # Gold: direct; blue: multiple edges; violet lock: magic required.
            if owner:
                flag="M41 3H52V12H41Z" if owner==1 else "M41 3H52L47 7L52 12H41Z"
                flagart=path("M41 2V17","none",INK,1.4)+path(flag,color,INK,.8)
                body+=flagart;cursed+=flagart
            art=ok.ORT[label][0]
            badge=circle(49,23,6,ok.FARBEN[art],"#fff9e6",.8)+text(49,26,ok.ZEICHEN[art],8.5,"white",700)
            body+=badge;cursed+=badge
            lw=min(54,max(30,len(label)*4.7+7))
            body+=rect((56-lw)/2,29,lw,12,"#f7ecd0",3,"#a6a17b",.45)+text(28,38,label,min(9.4,(lw-4)/(.54*len(label))),INK,700)
            cs.append(costume(f"{owner}_{reach}",56,42,body))
            if owner==2 and index>2:
                cursed+=rect((56-lw)/2,29,lw,12,"#d7c9df",3,"#6e5d7c",.7)+text(28,38,label,min(9.4,(lw-4)/(.54*len(label))),INK,700)
                cs.append(costume(f"{owner}_{reach}E",56,42,cursed))
    b=Blocks()
    mark_id=f"kartenrand_{index}"
    mark=lambda:("rep",b.new("data_variable",fields={"VARIABLE":["Kartenrand",mark_id]}))
    def set_mark(value):
        return b.new("data_setvariableto",{"VALUE":value},{"VARIABLE":["Kartenrand",mark_id]})
    b.recv("render",[b.iff(phase(b,"Karte","Reise","GeistPlatz"),[
        set_mark(0),
        b.iff(b.both(phase(b,"Karte"),b.both(ishuman(b),legal_destination(b,lambda:index))),[
            b.iff(b.eq(b.item("Eltern",index),b.v("Startort")),[set_mark(1)],[set_mark(2)])]),
        b.iff(b.both(phase(b,"Karte"),b.both(ishuman(b),b.lt(b.item("Eltern",index),0))),[set_mark(3)]),
        b.iff(b.both(phase(b,"GeistPlatz"),guard_site_valid(b,lambda:index)),[set_mark(1)]),
        b.iff(entgeistert(b,lambda:index),[b.costume(b.join("2_",b.join(mark(),"E")))],
            [b.costume(b.join(b.item("Besitz",index),b.join("_",mark())))]),
        b.show()],[b.show(False)])])
    b.hat("event_whenthisspriteclicked",[b.iff(b.both(b.eq(b.v("Klick"),0),b.both(phase(b,"Karte","GeistPlatz"),ishuman(b))),[b.set("Klick",100+index)])],y=180)
    target=sprite("Ort "+str(index)+" "+label,b,cs,x,y,layer=10)
    target["variables"]={mark_id:["Kartenrand",0]}
    return target
def spirit_art(color):
    return path("M6 48V25Q6 4 28 4Q50 4 50 25V48L39 41L28 50L17 41Z",color,INK,2)+circle(20,24,3,INK)+circle(36,24,3,INK)+path("M22 33Q28 39 34 33","none",INK,2)
def spirit_markers():
    # One visible, editable Scratch program; each native clone owns its
    # local site number. No second ownership table or game state.
    b=Blocks()
    locals_={"Wachort":"wache_ort","IstWache":"wache_klon"}
    local=lambda n:("rep",b.new("data_variable",fields={"VARIABLE":[n,locals_[n]]}))
    def assign(n,value):
        return b.new("data_setvariableto",{"VALUE":value},{"VARIABLE":[n,locals_[n]]})
    def increment(n,value):
        return b.new("data_changevariableby",{"VALUE":value},{"VARIABLE":[n,locals_[n]]})
    def index():return local("Wachort")
    def clone():return b.eq(local("IstWache"),1)
    b.procedure("Wachbild aktualisieren",[
        b.iff(b.both(clone(),b.both(phase(b,"Karte","Reise","GeistPlatz"),b.gt(b.item("GeistArtAmOrt",index()),0))),[
            b.iff(entgeistert(b,index),[b.costume("Ungeist")],[b.iff(b.gt(b.item("GeistWerkAmOrt",index()),0),[b.costume("Eigen")],[b.costume(b.join("G",b.item("GeistArtAmOrt",index())))])]),b.show()
        ],[b.show(False)])],24,24)
    b.hat("event_whenflagclicked",[b.show(False),assign("IstWache",0),assign("Wachort",3),
        b.repeat(N-2,[b.new("control_create_clone_of",{"CLONE_OPTION":b.menu("control_create_clone_of_menu","CLONE_OPTION","_myself_")}),increment("Wachort",1)]),assign("Wachort",0)])
    b.hat("control_start_as_clone",[assign("IstWache",1),
        b.go(b.minus(b.item("X",index()),19),b.plus(b.item("Y",index()),15)),b.call("Wachbild aktualisieren")])
    b.recv("render",[b.call("Wachbild aktualisieren")])
    # Clicking a clone still selects exactly its own underlying site.
    b.hat("event_whenthisspriteclicked",[b.iff(b.both(clone(),b.both(b.eq(b.v("Klick"),0),
        b.both(phase(b,"Karte","GeistPlatz"),ishuman(b)))),[b.set("Klick",b.plus(100,index()))])])
    t=sprite("Wachen",b,[costume("G"+str(i),56,56,spirit_art(color)+text(28,47,glyph,17,INK,700))
        for i,(color,glyph) in enumerate([("#f5d490","+"),("#f5d490","×"),("#d7b6ea","?"),("#9ed6c7","&"),("#d9c0ef","♪")],1)]+
        [costume("Eigen",56,56,circle(28,28,25,"#fff4d2",INK,3)),costume("Ungeist",56,56,spirit_art("#87728f")+path("M15 19L25 23M41 19L31 23","none","#412c51",2)+text(28,47,"!",20,"#fff1c5",700))],0,0,layer=44)
    t["size"]=31
    t["variables"]={ident:[name,0] for name,ident in locals_.items()}
    return t
# Native, independent editable templates per side. The target order is the
# editor's lesson index; the stage uses the same names in its instructions.
LESSONS = (
    ("01 Hallo", "1 · Begrüßen", "!", "#b9d5fa"),
    ("02 Bewegung", "2 · Bewegen", "↔", "#a9dbbc"),
    ("03 Tanz", "3 · Tanzen", "♪", "#d9c0ef"),
    ("04 Rechnen", "4 · Rechnen", "+", "#f5d490"),
    ("05 Frage", "5 · Eigene Frage", "?", "#edbcd5"),
    ("06 Logik", "6 · Logikgeist", "&", "#9ed6c7"),
    ("07 Muster", "7 · Tanzmuster", "♪", "#d9c0ef"),
)
def spirit_workshop(side,lesson):
    b=Blocks()
    label,program,glyph,color=LESSONS[lesson-1]
    active=lambda:b.eq(b.v("Spieler"),side)
    P6="Antwort prüfen"
    # The first stack contains only the lesson's editable code. The receiver
    # scripts below it call that same native procedure, never a copy.
    if lesson==1:
        body=[b.say("Hallo! Ich bin dein Schutzgeist.")]
        hint="Ändere den Text. Tippe auf den Geist und lies seine neue Begrüßung."
    elif lesson==2:
        body=[b.new("motion_changexby",{"DX":40})]
        hint="Ändere 40 in 80. Teste: Er soll 80 Schritte nach rechts gehen."
    elif lesson==3:
        body=[b.repeat(3,[b.new("motion_changeyby",{"DY":25}),b.call("Oben prüfen"),b.wait(.35),
                          b.new("motion_changeyby",{"DY":-25}),b.call("Landung prüfen"),b.wait(.35)])]
        hint="Ändere die Wiederholungszahl. Ziel: fünf vollständige Sprünge."
    elif lesson==4:
        body=[b.set("GeistA",b.rand(1,3)),b.set("GeistB",b.rand(1,3)),b.set("GeistArt",1)]
        hint="Zahlenbereiche 1–9. GeistArt 1 = Plus, 2 = Mal. Teste richtige und falsche Antworten."
    elif lesson==5:
        body=[b.set("GeistTextfrage","Wer quakt?"),b.set("GeistTextloesung","Frosch")]
        hint="Erfinde Frage und eindeutige Antwort. Eigene Textfragen nur im Hotseat."
    elif lesson==6:
        rule=logic_workshop(b)
        body=[*rule[:3],b.call("Zahl finden")]
        hint="Ändere Zufallsgrenzen und die Regelparameter. Prüfe, welche Zahl beide Bedingungen erfüllt."
    else:
        body=pattern_workshop(b)
        hint="Ändere Start und Schrittweite (je 1–5). Die Schleife wiederholt den Schritt dreimal. Sage die nächste Zahl voraus."
    main=b.procedure(program,body,24,24)
    b.note(main,hint,390,24)
    if lesson==6:
        algorithm=b.procedure("Zahl finden",rule[3:],24,500)
        b.note(algorithm,"Die Schleife sucht eine Zahl, die beide Regeln erfüllt.",390,500)
    if lesson==3:
        # The editable loop calls independent observations of the actual
        # sprite position, not an unconditional counter increment.
        b.procedure("Oben prüfen",[b.set("GeistOben",0),
            b.iff(b.eq(b.rep("motion_yposition"),17),[b.set("GeistOben",1)])])
        b.procedure("Landung prüfen",[b.iff(b.both(b.eq(b.v("GeistOben"),1),
            b.eq(b.rep("motion_yposition"),-8)),[b.change("GeistSpruenge",1)]),
            b.set("GeistOben",0)])
    if lesson<=3:
        scene=("SchmiedeBeispiele","SchmiedeBewegung","SchmiedeTanz")[lesson-1]
        in_scene=lambda:phase(b,"SchmiedeBeispiele","SchmiedeHallo") if lesson==1 else phase(b,scene)
        run=[b.call(program)]
        if lesson==2:
            run=[b.go(-85,-8),b.set("GeistUebung",0),b.set("GeistUebungOK",0),*run,
                 b.iff(b.eq(b.rep("motion_xposition"),-5),[b.set("GeistUebungOK",1),b.say("80 Schritte – geschafft!")],
                       [b.say("Teste 80 Schritte.")]),b.send("geist_uebung"),b.set("GeistUebung",1)]
        else:
            run=[b.go(-85,-8),b.set("GeistUebung",0),b.set("GeistUebungOK",0),b.set("GeistSpruenge",0),b.set("GeistOben",0),*run,
                 b.iff(b.both(b.eq(b.v("GeistSpruenge"),5),b.eq(b.rep("motion_yposition"),-8)),[b.set("GeistUebungOK",1),b.say("Fünf Sprünge – geschafft!")],
                       [b.say("Teste fünf Sprünge.")]),b.send("geist_uebung"),b.set("GeistUebung",1)]
        y=400 if lesson==3 else 220
        b.hat("event_whenthisspriteclicked",[b.iff(b.both(active(),in_scene()),run)],x=24,y=y)
        b.recv("render",[b.say(""),b.iff(b.both(active(),in_scene()),[b.iff(phase(b,"SchmiedeHallo"),[b.go(-138,-12)],[b.go(0 if lesson==1 else -85,-10 if lesson==1 else -8)]),b.show()],[b.show(False)])],x=600,y=y)
    else:
        scene={4:"SchmiedeCode",5:"SchmiedeText",6:"SchmiedeLogik",7:"SchmiedeMuster"}[lesson]
        msg={4:"geist_programm",5:"geist_textprogramm",6:"geist_logikprogramm",7:"geist_musterprogramm"}[lesson]
        extra=[]
        if lesson==4:
            extra=[b.iff(b.eq(b.v("GeistArt"),1),[b.set("GeistErwartet",b.plus(b.v("GeistA"),b.v("GeistB")))],[b.set("GeistErwartet",b.times(b.v("GeistA"),b.v("GeistB")))])]
        elif lesson==5:
            extra=[b.set("GeistErwartet",b.v("GeistTextloesung"))]
        # Long logic template gets its own column, not a distant hidden region.
        check_x=650 if lesson==6 else 24
        check_y=24 if lesson==6 else 290
        check=b.procedure(P6,[b.iff(b.eq(b.v("GeistAntwortZahl"),b.v("GeistErwartet")),[b.set("GeistProgramOK",1)],[b.set("GeistProgramOK",0)])],check_x,check_y)
        b.note(check,"Erkenne sowohl die richtige als auch eine falsche Antwort.",check_x+380,check_y)
        b.recv(msg,[b.iff(b.both(phase(b,scene),active()),[b.call(program),*extra,b.set("LernCodeFertig",1)])],x=check_x,y=check_y+340)
        probe="GeistTextProbe" if lesson==5 else "GeistProbe"
        kind=b.eq(b.v("GeistArt"),{5:3,6:LOGIC_KIND,7:PATTERN_KIND}[lesson]) if lesson!=4 else b.either(b.eq(b.v("GeistArt"),1),b.eq(b.v("GeistArt"),2))
        b.recv("geist_textpruefen" if lesson==5 else "geist_pruefen",
               [b.iff(b.both(b.both(phase(b,probe),active()),kind),[b.call(P6),b.set("LernCodeFertig",1)])],x=check_x+570,y=check_y+340)
        stop=b.new("control_stop",fields={"STOP_OPTION":["other scripts in sprite",None]})
        b.d[stop]["mutation"]={"tagName":"mutation","children":[],"hasnext":"true"}
        b.recv("lern_stop",[b.iff(b.both(active(),phase(b,"SchmiedeCode","SchmiedeLogik","SchmiedeMuster","SchmiedeText","GeistProbe","GeistTextProbe")),[stop])])
    # Costume thumbnails carry the same lesson number and glyph as the editor
    # instructions. Side-specific borders distinguish independent templates.
    edge="#355fbc" if side==1 else "#ad4747"
    art=spirit_art(color)+circle(9,9,8,edge)+text(9,12,lesson,10,"white",700)+text(28,47,glyph,17,INK,700)
    t=sprite(label+(" Blau" if side==1 else " Rot"),b,[costume(label,56,56,art)],0,-10,layer=31)
    t["size"]=155
    return t
def spirit_explanations():
    values={f"{a} {op} {c} = ?":f"Richtig: {a} {op} {c} = {a+c if op=='+' else a*c}"
        for a in range(1,10) for c in range(1,10) for op in ("+","×")}
    for a in range(2,10):
        for parity,word in ((1,"gerade"),(2,"ungerade")):
            values[f"Größer als {2*a} UND {word}"]=f"Richtig: {2*a+3-parity} ist größer als {2*a} und {word}."
    for a in PATTERN_VALUES:
        for step in PATTERN_VALUES:
            values[f"Tanz: {a}, {a+step}, {a+2*step}, ?"]=f"Richtig: {a+3*step}. Immer {step} weiter."
    return values
def spirit_choices():
    cs=[costume("Z"+str(z),114,86,rect(1,1,112,84,PAPER,10,INK,2)+text(57,55,str(z),32,INK,700)) for z in range(1,84)]
    def body(b,nr):
        # Numeric cards use costumes, not monitor inputs or a new interpreter.
        # Three native clones share the 83 number costumes (one load, not three).
        visible=lambda:b.both(phase(b,"GeistProbe","GeistDuell"),ishuman(b))
        b.recv("render",[b.iff(visible(),[b.go(b.plus(-272,b.times(nr(),136)),-14),
            *[b.iff(b.eq(nr(),i),[b.costume(b.join("Z",b.v("GeistWahl"+str(i))))]) for i in (1,2,3)],b.show()],[b.show(False)])])
        b.hat("event_whenthisspriteclicked",[b.iff(visible(),[b.set("Klick",b.plus(85,nr()))])],y=180)
    return clone_group("Geist Antworten",3,cs,"Antwortnr",36,body,-136,-14,
        "Drei Antwortkarten teilen sich diese Zahlenkostüme; „Antwortnr“ ist die eigene Karte (GeistWahl1–3).")
WORK_NAMES={1:"Mein Geist",2:"Mein Schild",3:"Mein Werk",4:"Mein Stab"}
WORK_PHASES={1:"WerkGeist",2:"WerkSchild",3:"WerkFrei",4:"WerkStab"}
# Four pages per idea: immediately usable example, precise steps, test,
# then a small independent extension. The first page is drawn as blocks.
WORK_HINTS={
    1:("Plus: 3 + 4 ergibt 7.",
       "Ziehe Plus aus Meine Blöcke|unter Definiere Mein Geist.|Tippe 3, 4 und 7 in die Felder.",
       "Testen: Erscheint 3 + 4 = ?|Finde die richtige Lösung.|Mit Bewachen wählst du einen Ort.",
       "Probier eigene Zahlen aus.|Oder ziehe einen grünen Plus-Block|in das Feld Lösung.",
       "Logik: größer als 8 und gerade.",
       "Ziehe Logik unter Definiere.|Wähle Grenze 8, gerade, Lösung 10.|Für ungerade nimm 9.",
       "Testen: Welche Zahl passt?|Dein Geist bewacht eine Stätte,|wenn die Lösung stimmt.",
       "Wähle eine gerade Grenze 4–18.|Ändere die Lösung passend.|Teste noch einmal.",
       "Muster: 2, 5, 8, 11.",
       "Ziehe Muster unter Definiere.|Start 2, Schritt 3, Lösung 11.|Dreimal 3 weiter ab 2.",
       "Testen: Welche Zahl folgt?|Setze den Geist zum Bewachen ein,|wenn dein Muster stimmt.",
       "Wähle Start und Schritt von 1–5.|Berechne die Lösung.|Teste dein eigenes Muster.",
       "Frage: Wer quakt? Frosch.",
       "Ziehe Frage unter Definiere.|Schreibe Frage und Antwort|in die beiden Felder.",
       "Testen zeigt deine Frage.|Probiert sie zu zweit aus.|Textfragen bewachen keine Orte.",
       "Erfinde eine klare neue Frage.|Prüfe, ob ihr beide|dieselbe Antwort erwartet."),
    2:("Schütze wenn Gefahr > 1.",
       "Rosa Meine Blöcke:|Ziehe Schütze wenn unter|Definiere Mein Schild.|Grüne Operatoren: > einsetzen.",
       "Gefahr ist die Zahl vom Spiel.|Ziehe das rosa Feld Gefahr|aus Definiere links in >.|Schreibe rechts 1.",
       "Testen prüft vier Gefahren:|0 und 1: kein Schutz.|2 und 3: Schutz.|Wenn alles stimmt: Anlegen."),
    3:("Sage Hallo! und hüpfe.",
       "Ziehe aus Aussehen: sage Hallo!|unter Definiere Mein Werk.|Ändere den Spruch.",
       "Ziehe aus Bewegung:|ändere y um 20 darunter.|Testen zeigt, was passiert.",
       "Baue eine Wiederholung.|Erfinde Bewegungen und Sprüche.|Mitnehmen: Tippe es auf der Karte an."),
    4:("Drei Runen: Start + 2, + 4, + 6.",
       "Rosa Meine Blöcke:|Ziehe Rune unter Definiere.|Grüne Operatoren:|Ziehe + in die Rune.",
       "Start ist die Zahl vom Spiel.|Ziehe Start aus Definiere links|in +. Rechts: 2.|Baue auch Runen mit +4, +6.",
       "Testen: Start 2 → 4, 6, 8.|Start 4 → 6, 8, 10.|Zwischen Zahlen immer +2.|Wenn alles stimmt: Anlegen.")}

# This is a readable diagram of real Scratch blocks, not a second editor.
def work_recipe(kind,n,w,h):
    bg=rect(1,1,w-2,h-2,"#f4e8c5",6,"#b5ac86",.8)
    if n%4:
        title=("","2/4 · Baue nach","3/4 · Probiere aus","4/4 · Teste und ändere")[n%4]
        rows=[row for part in WORK_HINTS[kind][n].split("|") for row in textwrap.wrap(part,width=34,break_long_words=False,break_on_hyphens=False)]
        assert len(rows)<=6,(kind,n,rows)
        return bg+text(w/2,15,title,12.5,INK,700)+lines(w/2,33,"|".join(rows),12,14)
    pink="#b64069";green="#398d4b";blue="#386db9";purple="#8154bc"
    def stack(y,label,fill=pink):
        return rect(12,y,w-24,20,fill,4)+text(w/2,y+14,label,12.5,"white",700)
    def slot(x,y,width,label):
        return rect(x,y,width,15,"#fff9e6",7)+text(x+width/2,y+11.5,label,12,INK,600)
    body=bg+text(w/2,16,"1/4 · Baue dieses Beispiel",13,INK,700)
    if kind==1:
        body+=stack(23,"Definiere Mein Geist")
        if n==0:
            body+=rect(22,48,w-44,25,pink,5)+text(39,65,"Plus",12.5,"white",700)+slot(56,53,24,"3")+text(89,65,"+",13,"white",700)+slot(99,53,24,"4")+text(151,65,"Lösung",12,"white",700)+slot(178,53,25,"7")
            body+=text(w/2,94,"Ziehe Plus darunter · Testen",12.5,INK,700)
        elif n==4:
            body+=stack(48,"Logik > 8 und gerade Lösung 10")
            body+=text(w/2,107,"Teste die passende Zahl.",12,INK)
        elif n==8:
            body+=stack(48,"Muster 2 Schritt 3 Lösung 11")
            body+=text(w/2,94,"Teste: 2, 5, 8, 11.",13,INK,700)
        else:
            body+=stack(48,"Frage Wer quakt? Antwort Frosch")
            body+=text(w/2,94,"Nur Übungsfrage zu zweit.",13,INK,700)
    elif kind==2:
        body+=rect(12,23,w-24,23,pink,4)+text(89,39,"Definiere Mein Schild",12.5,"white",700)+slot(165,27,51,"Gefahr")
        body+=rect(22,52,w-44,27,pink,5)+text(72,70,"Schütze wenn",12,"white",700)
        body+=path("M114 65L124 55H203L214 65L203 75H124Z",green)+slot(127,58,47,"Gefahr")+text(182,70,">",13,"white",700)+slot(191,58,18,"1")
        body+=text(w/2,101,"Gefahr > 1 · Testen",13,INK,700)
    elif kind==4:
        body+=rect(12,22,w-24,20,pink,4)+text(88,36,"Definiere Mein Stab",12.5,"white",700)+slot(164,24,48,"Start")
        for k,offset in enumerate((2,4,6)):
            y=44+21*k
            body+=rect(23,y,w-46,19,pink,4)+text(59,y+13,"Rune",12.5,"white",700)
            body+=rect(91,y+2,112,15,green,8)+slot(95,y+2,53,"Start")+text(159,y+13,"+",13,"white",700)+slot(171,y+2,25,str(offset))
    else:
        body+=stack(23,"Definiere Mein Werk")
        body+=stack(48,"sage Hallo!",purple)
        body+=stack(70,"ändere y um 20",blue)
        body+=text(w/2,107,"Teste und erfinde weiter.",12,INK,700)
    return body

WORK_MESSAGES={0:"",1:"Test beendet. Hast du dein Werk gesehen?",
    2:"Noch kein Rätsel. Baue das Beispiel und teste.",
    3:"Dein Rätsel stimmt! Tippe auf Bewachen.",
    4:"Zu lange gelaufen. Prüfe deine Wiederholungen.",
    5:"Schild: 0/1 ohne Schutz, 2/3 mit Schutz.",
    6:"Schild angelegt! Zur Karte oder ins Burgduell.",
    7:"Erobere zuerst einen Ort für deinen Schutzgeist.",
    8:"Schild stimmt! Anlegen geht an deinem eigenen Ort.",
    9:"Alle vier Fälle stimmen. Lege deinen Schild an.",
    10:"Gefahr 2: Dein Programm schützt noch nicht.",
    12:"Gefahr 2: Dein Programm hat kein Ergebnis.",
    13:"Textfragen kannst du nur zu zweit üben.",
    14:"Beide Zahlenfolgen stimmen. Lege deinen Stab an.",
    15:"Stab: Erzeuge drei Zahlen im Abstand 2.",
    16:"Stab angelegt! Zur Karte oder ins Burgduell.",
    17:"Stab stimmt! Anlegen geht an deinem eigenen Ort.",
    19:"Deine Übungsfrage stimmt. Sie bewacht keinen Ort.",
    20:"Beispiel stimmt! Baue es in deinem eigenen Werk nach.",
    21:"Du hast dein Werkzeug abgelegt.",
    22:"Wechsle die Ausrüstung an einem eigenen Ort.",
    23:"Stiefel angelegt. Du hast 2 Bewegungspunkte.",
    **{f"5:{i+1}":f"Gefahr {i}: richtig ist "+("Schutz." if i>1 else "kein Schutz.") for i in range(4)},
    "15:2":"Start 2: Dein Stab muss 4, 6, 8 erzeugen.",
    "15:4":"Start 4: Dein Stab muss 6, 8, 10 erzeugen."}

def work_result_choice(q):
    return [q.iff(q.both(q.eq(q.v("WerkMeldung"),5),q.gt(q.v("ZauberFehler"),0)),
        [q.costume(q.join("V5:",q.v("ZauberFehler")))],
        [q.iff(q.both(q.eq(q.v("WerkMeldung"),15),q.gt(q.v("ZauberFehler"),0)),
            [q.costume(q.join("V15:",q.v("ZauberFehler")))],
            [q.costume(q.join("V",q.v("WerkMeldung")))])])]

def werk_ablegbar(q):
    side=lambda:q.v("Spieler")
    return q.either(q.both(phase(q,"WerkFrei"),q.eq(q.item("EigenesWerk",q.v("Spieler")),1)),
        q.either(q.both(phase(q,"WerkStiefel"),stiefel_angelegt(q,side)),
            q.either(q.both(phase(q,"WerkSchild"),q.eq(q.item("Ausgeruestet",side()),2)),
                     q.both(phase(q,"WerkStab"),q.eq(q.item("Ausgeruestet",side()),3)))))
def werk_actual_result():
    q=Blocks()
    visible=q.both(phase(q,"WerkSchild","WerkStab","ZauberBeispiel"),
        q.both(q.either(q.eq(q.v("WerkMeldung"),5),q.eq(q.v("WerkMeldung"),15)),
            q.neg(q.eq(q.v("ZauberMeldung"),""))))
    q.recv("render",[q.iff(visible,[q.show(),q.say(q.v("ZauberMeldung"))],[q.say(""),q.show(False)])])
    return sprite("Werk-Ist-Ergebnis",q,[costume("Ergebnis",8,8,circle(4,4,3,"#ae5148"))],-211,-83,layer=65)

def authored_work(side,kind):
    """Blank native sprite: the child's own block body, never a solved example."""
    q=Blocks()
    label=WORK_NAMES[kind];scene=WORK_PHASES[kind]
    name=label+" "+("Blau" if side==1 else "Rot")
    arg={2:"Gefahr",4:"Start"}.get(kind)
    program=label+(" %s" if arg else "")
    root=q.procedure(program,[],24,24,params=((arg,False),) if arg else ())
    first_steps={
        1:"Ziehe Plus aus Meine Blöcke direkt unter diese Definition. Trage 3, 4 und 7 ein. Teste in der Schmiede. Erfinde danach eigene Zahlen oder ein anderes Rätsel.",
        2:"Ziehe Schütze wenn aus Meine Blöcke hierher. Ziehe einen grünen >-Block in seine Lücke. Ziehe Gefahr aus der Definition in das linke Feld, rechts 1. Teste in der Schmiede.",
        3:"Ziehe sage Hallo! aus Aussehen direkt hierher. Füge aus Bewegung ändere y um 20 hinzu. Teste und erfinde weiter.",
        4:"Ziehe drei Rune-Blöcke aus Meine Blöcke hierher. In jede Rune kommt ein grüner + Block: links Start aus dieser Definition, rechts 2, 4 bzw. 6. Teste in der Schmiede."}
    q.note(root,first_steps[kind],390,24,232,115)
    if kind==1:
        for art,verb,op in ((1,"Plus","+"),(2,"Mal","×")):
            q.procedure(verb+" %s "+op+" %s Lösung %s",[
                q.set("GeistA",q.arg("Zahl 1")),q.set("GeistB",q.arg("Zahl 2")),
                q.set("GeistArt",art),q.set("GeistErwartet",q.arg("Lösung"))],
                params=(("Zahl 1",False),("Zahl 2",False),("Lösung",False)))
        # These adapters store parameters and the child's proposed result;
        # they never compute the solution for the child.
        q.procedure("Logik > %s und %s Lösung %s",[
            q.set("GeistA",q.div(q.arg("Grenze"),2)),q.set("GeistB",0),
            q.iff(q.eq(q.arg("Parität"),"gerade"),[q.set("GeistB",1)]),
            q.iff(q.eq(q.arg("Parität"),"ungerade"),[q.set("GeistB",2)]),
            q.set("GeistArt",LOGIC_KIND),q.set("GeistErwartet",q.arg("Lösung"))],
            params=(("Grenze",False),("Parität",False),("Lösung",False)))
        q.procedure("Muster %s Schritt %s Lösung %s",[
            q.set("GeistA",q.arg("Start")),q.set("GeistB",q.arg("Schritt")),
            q.set("GeistArt",PATTERN_KIND),q.set("GeistErwartet",q.arg("Lösung"))],
            params=(("Start",False),("Schritt",False),("Lösung",False)))
        q.procedure("Frage %s Antwort %s",[
            q.set("GeistArt",3),q.set("GeistTextfrage",q.arg("Frage")),
            q.set("GeistTextloesung",q.arg("Antwort"))],
            params=(("Frage",False),("Antwort",False)))
    elif kind==2:
        q.procedure("Schütze wenn %b",[q.set("ZauberAntwort",0),
            q.iff(q.arg("Gefahr erkannt",True),[q.set("ZauberAntwort",1)])],
            params=(("Gefahr erkannt",True),))
    elif kind==4:
        q.procedure("Rune %s",[q.add("Folge",q.arg("Zahl"))],params=(("Zahl",False),))
    original=lambda:q.eq(1,1)
    if kind==1:
        localid="werk_ort_"+str(side)
        loc=lambda:("rep",q.new("data_variable",fields={"VARIABLE":["Werkort",localid]}))
        def setloc(n):return q.new("data_setvariableto",{"VALUE":n},{"VARIABLE":["Werkort",localid]})
        original=lambda:q.eq(loc(),0)
    active=lambda:q.both(q.eq(q.v("Spieler"),side),ishuman(q))
    preview=lambda:q.both(phase(q,scene),active())
    requested=lambda:q.both(original(),q.both(q.eq(q.v("WerkArt"),kind),q.eq(q.v("WerkSeite"),side)))
    size=lambda n:q.new("looks_setsizeto",{"SIZE":n})
    stop=lambda:q.new("control_stop",fields={"STOP_OPTION":["other scripts in sprite",None]})
    def stop_script():
        n=stop();q.d[n]["mutation"]={"tagName":"mutation","children":[],"hasnext":"true"}
        return n
    q.recv("werk_vorbereiten",[q.iff(q.both(requested(),preview()),[
        q.say(""),size(125),q.go(-132,-8),q.show()])])
    run=[q.call(program,q.v("ZauberEingabe"))] if arg else [q.call(program)]
    q.recv("werk_test",[q.iff(requested(),[*run,q.set("LernCodeFertig",1)])])
    q.recv("lern_stop",[q.iff(requested(),[stop_script()])])
    if kind==1:
        # The actual authored costume travels with each placed native clone.
        # Site snapshot data remains the sole authority for the guard puzzle.
        def guard_visible():
            return q.both(phase(q,"Karte","Reise","GeistPlatz"),q.neg(entgeistert(q,loc)))
        def clone_render():
            return [q.iff(q.both(q.eq(q.item("GeistWerkAmOrt",loc()),side),q.gt(q.item("GeistArtAmOrt",loc()),0)),[
                q.iff(guard_visible(),[size(24),q.go(q.minus(q.item("X",loc()),19),q.plus(q.item("Y",loc()),15)),q.show()],[q.show(False)])],
                [q.new("control_delete_this_clone")])]
        q.hat("event_whenflagclicked",[setloc(0),q.show(False)])
        q.recv("werk_stationieren",[q.iff(q.both(original(),q.both(q.eq(q.v("Spieler"),side),q.eq(q.v("WerkArt"),1))),[
            setloc(q.v("WerkPlatz")),q.new("control_create_clone_of",{"CLONE_OPTION":q.menu("control_create_clone_of_menu","CLONE_OPTION","_myself_")}),setloc(0)])])
        q.hat("control_start_as_clone",clone_render())
        q.recv("render",[q.iff(original(),[q.iff(preview(),[
            q.show(),q.iff(q.both(q.eq(q.v("GeistArt"),3),q.eq(q.v("WerkMeldung"),19)),[q.say(q.v("GeistTextfrage"))])],
            [q.say(""),q.show(False)])],clone_render())])
        q.hat("event_whenthisspriteclicked",[q.iff(q.both(q.gt(loc(),0),q.both(q.eq(q.v("Klick"),0),q.both(phase(q,"Karte","GeistPlatz"),ishuman(q)))),[q.set("Klick",q.plus(100,loc()))])])
    elif kind in (2,4):
        source,gear=("EigenerSchild",2) if kind==2 else ("EigenerStab",3)
        in_duel=lambda:q.both(phase(q,"DuellAuflösung","DuellErgebnis"),
            q.both(q.eq(q.item(source,side),1),spell_available(q,lambda:side,gear)))
        cast_map=lambda:q.both(phase(q,"Karte"),q.both(active(),q.both(verhext(q),q.both(q.eq(q.v("MagieMeldung"),3),own_spell_ready(q,lambda:side,gear)))))
        q.recv("render",[q.iff(preview(),[q.show(),q.say("")],[
            q.iff(in_duel(),[q.say(""),size(54),q.go(-198 if side==1 else 198,-74),q.show()],[
                q.iff(cast_map(),[q.say(""),size(42),q.go(q.plus(q.item("X",q.item("Ort",side)),9 if side==1 else -9),q.plus(q.item("Y",q.item("Ort",side)),30)),q.show()],[q.show(False)])])])])
    else:
        map_visible=lambda:q.both(phase(q,"Karte","Reise"),q.both(q.eq(q.item("EigenesWerk",side),1),active()))
        q.recv("render",[q.iff(preview(),[q.show()],[
            q.iff(map_visible(),[q.say(""),size(22),
                q.go(q.plus(q.item("X",q.item("Ort",side)),9 if side==1 else -9),q.plus(q.item("Y",q.item("Ort",side)),22)),q.show()],[q.show(False)])])])
        q.hat("event_whenthisspriteclicked",[q.iff(q.both(map_visible(),q.eq(q.v("Klick"),0)),[q.set("Klick",338)])])
    # Deliberately blank native vector costume, not a pre-drawn creature.
    t=sprite(name,q,[costume("Leer – zeichne dein Werk",64,64,"")],-132,-8,layer=46 if kind==1 else 42)
    if kind==1:t["variables"]={localid:["Werkort",0]}
    return t

def spell_lesson(side,kind):
    q=Blocks()
    color="Blau" if side==1 else "Rot"
    shield=kind==2
    name=("09 Schild " if shield else "10 Stab ")+color
    if shield:
        lesson=q.procedure("Meine Schutzregel",[q.set("ZauberAntwort",0),
            q.iff(q.gt(q.v("ZauberEingabe"),2),[q.set("ZauberAntwort",1)])],24,24)
        q.note(lesson,"Bei Gefahr 2 und 3 muss der Schild schützen. Bei 0 und 1 nicht. Ändere die Bedingung, dann teste alle vier Fälle.",370,24,235,96)
        art=path("M8 5H56V34Q51 49 32 59Q13 49 8 34Z",BLUE if side==1 else RED,INK,2)+text(32,34,"S",24,"white",700)
    else:
        lesson=q.procedure("Meine Runenfolge",[q.set("ZauberAntwort",q.v("ZauberEingabe")),
            q.repeat(2,[q.change("ZauberAntwort",2),q.add("Folge",q.v("ZauberAntwort"))])],24,24)
        q.note(lesson,"Erzeuge drei nächste Zahlen im Abstand 2. Der Test startet bei 2 und bei 4. Ändere die Wiederholungszahl.",390,24,225,96)
        art=path("M23 58L43 9","none",INK,6)+circle(43,9,7,GOLD,INK,2)+path("M22 18L25 5L29 18L42 21L29 25L25 38L22 25L9 21Z","#d2b7e5",INK,1)
    active=lambda:q.both(phase(q,"ZauberBeispiel"),q.both(q.eq(q.v("Spieler"),side),q.eq(q.v("ZauberArt"),kind)))
    q.recv("zauber_test",[q.iff(active(),[q.call("Meine Schutzregel" if shield else "Meine Runenfolge"),q.set("LernCodeFertig",1)])],x=24,y=410)
    stop=q.new("control_stop",fields={"STOP_OPTION":["other scripts in sprite",None]})
    q.d[stop]["mutation"]={"tagName":"mutation","children":[],"hasnext":"true"}
    q.recv("lern_stop",[q.iff(active(),[stop])],x=460,y=530)
    q.recv("render",[q.iff(active(),[q.show()],[q.show(False)])],x=460,y=410)
    return sprite(name,q,[costume(name,64,64,art)],-146,-14,layer=41)
def bow_first(q,code):
    return q.plus(1,("rep",q.new("operator_mathop",{"NUM":q.div(q.minus(code(),14),4)},{"OPERATOR":["floor",None]})))
def bow_second(q,code):
    return q.plus(1,q.rep("operator_mod",NUM1=q.minus(code(),14),NUM2=4))
def bow_valid(q,code):
    return q.both(q.both(q.gt(code(),13),q.lt(code(),30)),
        q.both(q.eq(code(),q.rep("operator_round",NUM=code())),
               q.neg(q.eq(q.rep("operator_mod",NUM1=q.minus(bow_first(q,code),bow_second(q,code)),NUM2=4),2))))
def duel_lesson(side):
    """Native editable program writes a draft, not either locked private plan."""
    q=Blocks()
    color="Blau" if side==1 else "Rot"
    def append(value):
        return q.iff(q.lt(q.length("DuellEntwurf"),DUEL_STEPS+1),[q.add("DuellEntwurf",value)])
    # Readable words or the numbers 1–5; both reach the same native draft.
    words=(("hoch",1),("rechts",2),("runter",3),("links",4),("warten",5))
    def number_ok(value):
        return q.both(q.both(q.gt(value(),0),q.lt(value(),6)),q.eq(value(),q.rep("operator_round",NUM=value())))
    q.procedure("Richtung %s übersetzen",[q.set("DuellCodeRichtung",0),
        q.iff(number_ok(lambda:q.arg("Richtung")),[q.set("DuellCodeRichtung",q.arg("Richtung"))]),
        *[q.iff(q.eq(q.arg("Richtung"),word),[q.set("DuellCodeRichtung",n)]) for word,n in words]],
        24,560,params=(("Richtung",False),))
    def code():return q.v("DuellCodeRichtung")
    for name,offset,limit in (("Schritt %s",0,5),("Schild %s",5,4),("Stab %s",9,4)):
        q.procedure(name,[q.call("Richtung %s übersetzen",q.arg("Richtung")),
            q.iff(q.both(q.gt(code(),0),q.lt(code(),limit+1)),[append(q.plus(code(),offset))],[append(0)])],
            params=(("Richtung",False),))
    def first():return q.v("DuellCodeErste")
    def encoded():return q.plus(14,q.plus(q.times(q.minus(first(),1),4),q.minus(code(),1)))
    def direction_ok(d):return q.both(q.gt(d(),0),q.lt(d(),5))
    not_reverse=q.neg(q.eq(q.rep("operator_mod",NUM1=q.minus(first(),code()),NUM2=4),2))
    q.procedure("Runenbogen %s dann %s",[
        q.call("Richtung %s übersetzen",q.arg("Erste Richtung")),q.set("DuellCodeErste",code()),
        q.call("Richtung %s übersetzen",q.arg("Zweite Richtung")),
        q.iff(direction_ok(first),[
        q.iff(direction_ok(code),[q.iff(not_reverse,[append(5),append(encoded())],[append(0)])],[append(0)])],[append(0)])],
        params=(("Erste Richtung",False),("Zweite Richtung",False)))
    lesson=q.procedure("Mein Duellprogramm",[q.repeat(2,[q.call("Schritt %s","warten")])],24,24)
    q.note(lesson,"Schritt (hoch), (rechts), (runter), (links) oder (warten) – oder 1 bis 5. Schild/Stab: eine Richtung. Mein Runenbogen lädt und zaubert in zwei Schritten (nur mit gelerntem Stab). Höchstens 5 Schritte, ein Zauber. Dein Code entscheidet.",390,24,245,140)
    form=q.procedure("Mein Runenbogen",[q.call("Runenbogen %s dann %s","rechts","rechts")],24,200)
    q.note(form,"Wähle zwei Richtungen, gerade oder um eine Ecke, nicht zurück. Setze Mein Runenbogen in dein Duellprogramm ein. Beide Felder müssen frei von Flüchen und innerhalb der Arena sein.",390,200,245,120)
    def active():
        return q.both(phase(q,"DuellCode"),q.both(q.eq(q.v("DuellPlaner"),side),
            q.either(q.eq(q.v("Hotseat"),1),q.eq(side,1))))
    q.recv("duell_code_run",[q.iff(active(),[q.call("Mein Duellprogramm"),q.set("DuellCodeFertig",1)])])
    stop=q.new("control_stop",fields={"STOP_OPTION":["other scripts in sprite",None]})
    q.d[stop]["mutation"]={"tagName":"mutation","children":[],"hasnext":"true"}
    q.recv("duell_code_stop",[q.iff(active(),[stop,q.show(False)])])
    art=rect(4,4,56,56,PAPER,10,INK,2)+text(32,26,"11",17,INK,700)+text(32,46,"Code",14,BLUE if side==1 else RED,700)
    return sprite("11 Duell "+color,q,[costume("Duellprogramm",64,64,art)])

def arena_x(q,index):
    return q.plus(-128,q.times(q.rep("operator_mod",NUM1=q.minus(index,1),NUM2=5),64))
def arena_y(q,index):
    row=("rep",q.new("operator_mathop",{"NUM":q.div(q.minus(index,1),5)},{"OPERATOR":["floor",None]}))
    return q.minus(45,q.times(row,51))
def hero(side, bot=False):
    """The editable human target itself appears on the map and in the workshop."""
    b=Blocks()
    color=BLUE if side==1 else RED
    def role():
        return b.eq(b.v("Hotseat"),0 if bot else 1) if side==2 else b.eq(1,1)
    def active():
        return b.both(role(),b.eq(b.v("Spieler"),side))
    def loc(axis):return b.item(axis,b.item("Ort",side))
    def size(n):return b.new("looks_setsizeto",{"SIZE":n})
    def map_view():
        return [size(31),b.go(b.plus(loc("X"),-19 if side==1 else 19),b.plus(loc("Y"),14)),b.show()]
    if bot:
        villain=circle(15,15,14,RED,"white",2)+path("M6 26L10 15H20L24 26Z","#713b65",INK)+circle(15,11,7,"#79aa60",INK)+circle(10,6,5,"#5a8b50",INK)+circle(19,5,5,"#6b9b52",INK)+circle(15,2,4,"#7ab360",INK)+circle(12,12,1.3,INK)+circle(18,12,1.3,INK)
        cs=[costume("Antibald",64,64,f'<g transform="scale(2.1)">{villain}</g>')]
        name="Antibald"
    else:
        def art(jubel=False):
            body=path("M17 56Q20 35 32 34Q45 36 48 56Z",color,INK,2)+circle(32,27,13,"#f1d9ac",INK,2)
            body+=path("M13 20Q32 17 51 20L40 14L32 2L22 15Z",color,INK,2)
            body+=circle(27,26,1.6,INK)+circle(37,26,1.6,INK)+path("M28 32Q32 36 36 32","none",INK,1.6)
            body+=path("M21 39L9 25M43 39L55 25" if jubel else "M21 39L12 49M43 39L52 49","none",INK,4)
            body+=path("M18 57H28M36 57H46","none",INK,5)
            if jubel:body+=circle(7,12,3,GOLD)+circle(57,9,3,GOLD)
            return body
        cs=[costume("Reise",64,64,art()),costume("Jubel",64,64,art(True))]
        name="08 Held "+("Blau" if side==1 else "Rot")
        lesson=b.procedure("Mein Held",[b.say("Moin! Ich bin bereit!"),b.new("looks_nextcostume")],24,24)
        b.note(lesson,"Ändere den Spruch. Zeichne neue Kostüme im Register Kostüme. Tippe auf Testen; dein neues Kostüm bleibt auch auf der Karte.",390,24,235,105)
        cheer=b.procedure("Mein Jubel",[b.say("Juhu!"),b.new("motion_changeyby",{"DY":16}),b.wait(.25),b.new("motion_changeyby",{"DY":-16})],24,260)
        b.note(cheer,"Dein Siegesjubel! Ändere den Spruch oder baue eigene Bewegungen und Klänge ein. Teste ihn auf der Bühne.",390,260,230,96)
        # Native sprite-local snapshot; the active hero's base costume is not
        # overwritten by a costume change inside a celebration.
        jubel_id="jubel_kostuem_"+str(side)
        saved=lambda:("rep",b.new("data_variable",fields={"VARIABLE":["Jubel-Kostüm",jubel_id]}))
        def save_costume(value):
            return b.new("data_setvariableto",{"VALUE":value},{"VARIABLE":["Jubel-Kostüm",jubel_id]})
        def restore_jubel():
            return [b.iff(b.gt(saved(),0),[b.costume(saved()),save_costume(0)])]
        def stop_preview():
            node=b.new("control_stop",fields={"STOP_OPTION":["other scripts in sprite",None]})
            b.d[node]["mutation"]={"tagName":"mutation","children":[],"hasnext":"true"}
            return node
        # The child can accidentally create a forever loop. Never wait for
        # their custom script from the shared stage controller.
        b.recv("held_test",[b.iff(b.both(phase(b,"Heldenwerkstatt"),active()),[stop_preview(),b.call("Mein Held")])],y=200)
        b.recv("held_stop",[b.iff(active(),[stop_preview()])],y=330)
        def cheer_visible():
            return b.both(active(),b.either(phase(b,"Jubelwerkstatt"),b.both(phase(b,"Feedback"),repeat_cheer(b))))
        b.recv("jubel_test",[b.iff(cheer_visible(),[
            stop_preview(),*restore_jubel(),b.say(""),
            b.iff(phase(b,"Jubelwerkstatt"),[size(180),b.go(-106,-6)],[size(100),b.go(166,42)]),
            b.show(),save_costume(("rep",b.new("looks_costumenumbername",fields={"NUMBER_NAME":["number",None]}))),
            b.call("Mein Jubel")])],y=460)
        b.recv("jubel_stop",[b.iff(active(),[stop_preview(),*restore_jubel(),b.say("")])],y=590)
        b.hat("event_whenflagclicked",restore_jubel(),y=720)
        b.hat("event_whenthisspriteclicked",[b.iff(b.both(active(),b.eq(b.v("Klick"),0)),[
            b.iff(phase(b,"Karte"),[b.set("Klick",141)],[b.iff(phase(b,"Heldenwerkstatt"),[b.set("Klick",142)],[b.iff(phase(b,"Jubelwerkstatt"),[b.set("Klick",345)])])])])],y=400)
    shown=b.both(role(),phase(b,"Karte","Reise"))
    def arena():
        return b.both(role(),phase(b,"DuellPlan","DuellAuflösung","DuellErgebnis"))
    def arena_view():
        return [size(64),b.go(arena_x(b,b.item("DuellOrt",side)),arena_y(b,b.item("DuellOrt",side))),b.show()]
    def victorious():
        return b.both(role(),b.both(phase(b,"Ende"),b.eq(b.v("Sieg"),side)))
    def victory_view():
        return [size(125),b.go(0,-71),b.show()]
    if bot:
        b.recv("render",[b.iff(shown,map_view(),[b.iff(arena(),arena_view(),[b.iff(victorious(),victory_view(),[b.show(False)])])])])
    else:
        b.recv("render",[b.say(""),b.iff(shown,map_view(),[
            b.iff(arena(),arena_view(),[b.iff(b.both(phase(b,"Heldenwerkstatt","Heldenstart","Jubelwerkstatt"),active()),[size(180),b.go(-106,-6),b.show()],
                [b.iff(b.both(phase(b,"Feedback"),b.both(active(),repeat_cheer(b))),[size(100),b.go(166,42),b.show()],[b.iff(victorious(),victory_view(),[b.show(False)])])])])])])
    step=lambda:b.item("Route",b.v("RouteIndex"))
    b.recv("reise",[b.iff(active(),[
        b.glide(b.plus(b.item("X",step()),-19 if side==1 else 19),b.plus(b.item("Y",step()),14))])],y=180)
    t=sprite(name,b,cs,layer=40+side);t["size"]=31
    if not bot:t["variables"]={jubel_id:["Jubel-Kostüm",0]}
    return t

def hero_badge(side):
    # Independent team marker: custom costumes never have to carry a team colour.
    b=Blocks()
    def x(i):return b.plus(b.item("X",i),-19 if side==1 else 19)
    def y(i):return b.plus(b.item("Y",i),14)
    b.recv("render",[b.iff(phase(b,"Karte","Reise"),[
        b.go(x(b.item("Ort",side)),y(b.item("Ort",side))),b.show()],[b.show(False)])])
    step=lambda:b.item("Route",b.v("RouteIndex"))
    b.recv("reise",[b.iff(b.eq(b.v("Spieler"),side),[b.glide(x(step()),y(step()))])],y=180)
    color=BLUE if side==1 else RED
    art=circle(13,13,12,color,"white",1.5)+circle(13,13,9,"#f9edcb")+circle(13,2,2.4,color)
    return sprite("Heldenzeichen "+("Blau" if side==1 else "Rot"),b,[costume("Reich",26,26,art)],layer=38+side)
def opponent_target():
    b=Blocks()
    def active():
        return b.both(b.gt(b.v("GegnerAnzeige"),1),b.lt(b.v("GegnerAnzeige"),7))
    b.recv("render",[b.iff(active(),[
        b.go(b.item("X",b.v("Ziel")),b.item("Y",b.v("Ziel"))),
        b.iff(b.eq(b.v("GegnerAnzeige"),5),[b.costume("Abgewehrt")],
              [b.iff(b.either(b.eq(b.v("GegnerAnzeige"),4),b.eq(b.v("GegnerAnzeige"),6)),
                     [b.costume("Erreicht")],[b.costume("Ziel")])]),b.show()],[b.show(False)])])
    cs=[costume(name,62,46,rect(1,1,60,44,"none",8,color,3))
        for name,color in (("Ziel","#f1bd45"),("Erreicht","#77cb75"),("Abgewehrt","#b64349"))]
    return sprite("Gegner-Ziel",b,cs,layer=9)

def flower_graphic(w=86,h=86,letters=None):
    body=""
    for i in range(6):
        a=i*math.pi/3; x=w/2+math.sin(a)*w*.28;y=h/2-math.cos(a)*h*.28
        body+=f'<ellipse cx="{x}" cy="{y}" rx="{w*.18}" ry="{h*.21}" fill="#f3cf70" stroke="#ad863a" stroke-width="1.5"/>'
    body+=circle(w/2,h/2,w*.20,GOLD,"#a87932",2)
    body+=path(f"M{w/2-8} {h/2-4}q8 -11 16 0q-8 14 -16 0",INK)
    body+=circle(w/2-4,h/2-1,2.2,GOLD)+circle(w/2+4,h/2+3,2.2,GOLD)
    return body
def flower_button():
    b=Blocks();b.recv("render",[b.iff(phase(b,"Karte","Reise","GeistPlatz"),[b.show()],[b.show(False)])])
    # The neutral flower itself is decorative on the map. All seven petals are
    # directly interactive above it; the task overlay remains optional.
    return sprite("Zentrale Buchstabiene",b,[costume("Blume",80,80,flower_graphic(80,80))],0,0,layer=45)
def petal_art(center):
    return [costume(l,56,56,circle(28,28,26,"#eabf51" if center else "#f5d477","#a67c33",2)+text(28,38,l,29,INK,700)) for l in FLOWER_ALPHABET]+[costume("leer",56,56,"")]
def petal_body(b,i,x,y):
    """i, x, y: callables giving petal number 0–6 and its place on the flower
    (literal numbers or fresh native reporter blocks)."""
    cond=phase(b,"Blume","Karte","Reise","GeistPlatz")
    b.recv("render",[b.iff(cond,[b.costume(b.letter(b.plus(i(),1),b.item("BlumenBuchstaben",b.v("BlumenNr")))),b.iff(phase(b,"Blume"),[b.go(x(),b.plus(y(),7)),b.new("looks_setsizeto",{"SIZE":100})],[b.go(b.times(x(),.42),b.times(y(),.42)),b.new("looks_setsizeto",{"SIZE":48})]),b.show()],[b.show(False)])])
    b.hat("event_whenthisspriteclicked",[b.iff(b.both(b.eq(b.v("Klick"),0),b.both(phase(b,"Blume","Karte"),ishuman(b))),[b.set("Klick",b.plus(50,i()))])],y=160)
def petal_center():
    b=Blocks();petal_body(b,lambda:0,lambda:0,lambda:0)
    return sprite("Blütenblatt 0",b,petal_art(True),0,0,layer=46)
def petals():
    # The six outer petals are native clones (local Blattnr) sharing one
    # costume set; the centre letter keeps its own colour.
    def body(b,nr):
        angle=lambda:b.times(b.plus(nr(),-1),60)
        trig=lambda fn:b.times(("rep",b.new("operator_mathop",{"NUM":angle()},{"OPERATOR":[fn,None]})),64)
        petal_body(b,nr,lambda:trig("sin"),lambda:trig("cos"))
    return clone_group("Blütenblätter",6,petal_art(False),"Blattnr",47,body,0,64,
        "Sechs Blütenblätter teilen sich diese Buchstabenkostüme; „Blattnr“ ist das eigene Blatt (im Uhrzeigersinn ab oben).")
def hud_display(name,var,values,phases,x,y,w,h,format_value=None,when=None,places=None,hint=False,art=None,choose=None):
    """Native costume-based information display; no Scratch developer monitors."""
    b=Blocks();cs=[]
    for val in dict.fromkeys(values):
        label=format_value(val) if format_value else str(val)
        # A hint is read while the child is thinking and must not shrink to
        # tiny HUD type. Wrap before sizing, using space instead of abbreviations.
        if hint:
            size=13
            rows=[row for part in label.split("|") for row in
                  (textwrap.wrap(part,width=int((w-14)/(size*.58)),break_long_words=False,break_on_hyphens=False) or [""])]
            assert not label or len(rows)*size*1.18 <= h-5, (name,label,rows,w,h)
        else:
            rows=label.split("|") if "|" in label else textwrap.wrap(label,width=max(8,int((w-12)/6.1)),break_long_words=True)
            size=min(13, (h-6)/max(1,len(rows))/1.18, (w-12)/max(1,max((len(row)*.56 for row in rows),default=1)))
        body=rect(1,1,w-2,h-2,"#f4e8c5",6,"#b5ac86",.8) if label else ""
        for j,row in enumerate(rows):
            body+=text(w/2,h/2+(j-(len(rows)-1)/2)*size*1.18+size*.35,row,size,INK,600)
        custom=art(val,w,h) if art else None
        cs.append(costume("V"+str(val),w,h,custom if custom is not None else body))
    visible=phase(b,*phases)
    if when:visible=b.both(visible,when(b))
    if "" in values:visible=b.both(visible,b.rep("operator_not",OPERAND=b.eq(b.v(var),"")))
    # One display may serve several scenes at different places, so its text
    # costumes are loaded only once.
    moves=[b.iff(phase(b,ph),[b.go(px,py)]) for ph,px,py in places or ()]
    selection=choose(b) if choose else [b.costume(b.join("V",b.v(var)))]
    b.recv("render",[b.iff(visible,[*moves,*selection,b.show()],[b.show(False)])])
    return sprite(name,b,cs,x,y,layer=65)

def ungeist_testzahlen():
    # Three test numbers as native clones sharing one costume set (same look
    # as hud_display); "Testzahlnr" selects GeistWahl1–3.
    cs=hud_display("_","GeistWahl1",range(1,84),["Ungeist"],0,0,65,28)["costumes"]
    def body(b,nr):
        visible=b.both(phase(b,"Ungeist"),b.eq(b.v("GeistArt"),LOGIC_KIND))
        b.recv("render",[b.iff(visible,[b.go(b.plus(-150,b.times(nr(),75)),9),
            *[b.iff(b.eq(nr(),i),[b.costume(b.join("V",b.v("GeistWahl"+str(i))))]) for i in (1,2,3)],b.show()],[b.show(False)])])
    return clone_group("Ungeist Testzahlen",3,cs,"Testzahlnr",65,body,-75,9,
        "Drei Testzahlen teilen sich diese Kostüme; „Testzahlnr“ wählt GeistWahl1–3.")
def feedback_speaker():
    """Native explanation bubble; its lower edge stays above the world-change HUD."""
    # Keep the native bubble below the header and above Weltwandel;
    # the real renderer's text bounds are checked in feedback_preview.cjs.
    b=Blocks()
    scene=lambda:("rep",b.new("looks_backdropnumbername",fields={"NUMBER_NAME":["name",None]}))
    texts={"Richtig":"Erklaerung","Falsch":"Tipp","Aufloesung":"Aufloesungstext"}
    shown=[b.iff(b.eq(scene(),kind),[b.costume(kind),b.say(b.join("Tipp: ",b.item(lst,b.v("Aufgabe"))) if kind=="Falsch" else b.item(lst,b.v("Aufgabe")))]) for kind,lst in texts.items()]
    known=b.either(b.either(b.eq(scene(),"Richtig"),b.eq(scene(),"Falsch")),b.eq(scene(),"Aufloesung"))
    b.recv("render",[b.iff(b.both(phase(b,"Feedback"),known),[b.go(-200,-50),b.show(),*shown],[b.say(""),b.show(False)])])
    return sprite("Rückmeldung",b,[costume(k,56,56,art) for k,art in FEEDBACK_ICONS.items()],-200,-50,layer=60)

def map_hint():
    # The same free HUD slot is used by word feedback. Derive guidance from
    # actual play, not a second tutorial state or a blocking overlay.
    q=Blocks()
    visible=q.both(q.both(phase(q,"Karte"),ishuman(q)),q.eq(q.v("Wortmeldung"),""))
    here=lambda:q.item("Ort",q.v("Spieler"))
    unguarded=lambda:q.both(guard_site_valid(q,here),q.eq(q.item("GeistArtAmOrt",here()),0))
    guard_hint=lambda:[q.iff(unguarded(),[q.costume("Wache"),q.show()],[q.show(False)])]
    def normal_hint():
        return [q.iff(q.eq(q.v("Runde"),1),[q.costume("Weg"),q.show()],guard_hint())]
    def magie_hint():
        return [q.iff(q.eq(q.v("MagieMeldung"),3),[q.costume("MagieErfolg"),q.show()],[
            q.iff(q.eq(q.v("MagieMeldung"),2),[q.costume("MagieFehler"),q.show()],[
                q.iff(q.either(own_spell_ready(q,lambda:1,2),own_spell_ready(q,lambda:1,3)),
                    [q.costume("MagieBereit"),q.show()],
                    [q.costume("MagieWerk"),q.show()])])])]
    q.recv("render",[q.iff(visible,[
        q.iff(q.eq(q.v("MagieMeldung"),4),[q.costume("SchonHier"),q.show()],[
            q.iff(q.eq(q.v("MagieMeldung"),5),[q.costume("ZuWeit"),q.show()],[
                q.iff(q.both(verhext(q),q.gt(q.v("MagieMeldung"),0)),magie_hint(),[
                    q.iff(q.gt(q.strlen(q.v("Wort")),0),[q.costume("Blume"),q.show()],[
                        q.iff(verhext(q),magie_hint(),normal_hint())])])])])],[q.show(False)])])
    cs=[costume(name,262,22,rect(1,1,260,20,"#f4e8c5",6,"#b5ac86",.8)+text(131,15,label,12,INK,700))
        for name,label in (("Weg","Tippe leuchtenden Ort · löse Rätsel"),("Blume","Wort: ab 3 Buchstaben · Mitte muss mit"),
            ("Wache","Schmiede: Geist beschützt deinen Ort"),
            ("MagieWerk","Schloss antippen: Zauber bauen"),("MagieBereit","Leuchtendes rotes Ziel antippen"),
            ("SchonHier","Hier stehst du schon. Wähle einen Ort."),("ZuWeit","Kein erlaubter Weg in diesem Zug."),("MagieFehler","Zauber klappt nicht. Schmiede: Testen!"),("MagieErfolg","Weg frei! Jetzt das Ziel erobern."))]
    return sprite("Kartenhinweis",q,cs,0,-164,layer=65)

BEAR_ART=(circle(9,9,7,"#8a5a32",INK,1.5)+circle(31,9,7,"#8a5a32",INK,1.5)+circle(9,9,3.2,"#e7b98a")+circle(31,9,3.2,"#e7b98a")
    +circle(20,22,15,"#a8703f",INK,1.8)+f'<ellipse cx="20" cy="28" rx="8" ry="6" fill="#f0d2a8" stroke="{INK}" stroke-width="1"/>'
    +circle(14,19,2,INK)+circle(26,19,2,INK)+f'<ellipse cx="20" cy="25.5" rx="2.6" ry="1.8" fill="{INK}"/>'
    +path("M17 30Q20 33 23 30","none",INK,1.3)
    +rect(24,32,15,11,"#fff9e6",3,INK,1.2)+path("M29 35.5Q29 34 31.5 34Q34 34 34 36Q34 37.5 31.5 38V39","none",INK,1.3)+circle(31.5,41,.8,INK))
def explainer_bear():
    """Erklärbär: explains every scene in short sentences (texts in erklaerbaer.py).
    Native speech bubble only, so no text costumes and no editor load time.
    Purely explanatory: no game state, no Klick, never a move recommendation."""
    b=Blocks()
    lv={n:"bear_"+k for n,k in (("Thema","thema"),("Neues Thema","neu"),("Seite","seite"),("Anzahl","anzahl"),("Zeile","zeile"),("Treffer","treffer"),("Gezeigt","gezeigt"),("Text","text"),("Bis","bis"))}
    ll={n:"bear_l_"+k for n,k in (("Erklärbär Thema","thema"),("Erklärbär Text","text"),("Erklärbär von selbst","selbst"),("Erklärbär gesehen","gesehen"))}
    var=lambda n:("rep",b.new("data_variable",fields={"VARIABLE":[n,lv[n]]}))
    setl=lambda n,val:b.new("data_setvariableto",{"VALUE":val},{"VARIABLE":[n,lv[n]]})
    chg=lambda n,val:b.new("data_changevariableby",{"VALUE":val},{"VARIABLE":[n,lv[n]]})
    item=lambda n,i:("rep",b.new("data_itemoflist",{"INDEX":i},{"LIST":[n,ll[n]]}))
    has=lambda n,val:("bool",b.new("data_listcontainsitem",{"ITEM":val},{"LIST":[n,ll[n]]}))
    length=lambda n:("rep",b.new("data_lengthoflist",fields={"LIST":[n,ll[n]]}))
    seen_key=lambda:b.join(b.v("Spieler"),b.join(":",var("Thema")))
    # Topic: the current Phase; the Verhext map has its own first pages.
    topic=b.procedure("Thema bestimmen",[setl("Neues Thema",b.v("Phase")),
        b.iff(b.both(b.eq(b.v("Phase"),"Karte"),verhext(b)),[setl("Neues Thema","Karte Verhext")])],24,24,warp=True)
    b.note(topic,"Das Thema ist der Name der Spielszene (Variable Phase). Die Texte stehen in den Listen „Erklärbär Thema“ und „Erklärbär Text“: Zeile für Zeile eine Sprechblase. Ändere sie hier, wenn du etwas einfacher sagen möchtest.",300,24,300,110)
    # Show page `Seite` of the topic, or close the bubble after the last page.
    page=b.procedure("Seite zeigen",[setl("Anzahl",0),setl("Text",""),setl("Zeile",1),
        b.repeat(length("Erklärbär Thema"),[b.iff(b.eq(item("Erklärbär Thema",var("Zeile")),var("Thema")),[
            chg("Anzahl",1),b.iff(b.eq(var("Anzahl"),var("Seite")),[setl("Text",item("Erklärbär Text",var("Zeile")))])]),chg("Zeile",1)]),
        b.iff(b.both(b.gt(var("Seite"),0),b.neg(b.gt(var("Seite"),var("Anzahl")))),[
            b.iff(b.gt(var("Anzahl"),1),[b.say(b.join(var("Text"),b.join("   (",b.join(var("Seite"),b.join(" von ",b.join(var("Anzahl"),")"))))))],[b.say(var("Text"))]),
            b.send("erklaerbaer",wait=False)],
            [setl("Seite",0),b.say("")])],24,240,warp=True)
    b.note(page,"Zeigt die Seite Nummer „Seite“ des aktuellen Themas als Sprechblase. Nach der letzten Seite geht die Blase zu.",300,240,260,74)
    gate=b.both(b.eq(b.v("GegnerAnzeige"),0),b.either(ishuman(b),phase(b,*erklaerbaer.DUELLE,internal=True)))
    places=[b.iff(b.eq(var("Thema"),key),[b.go(x,y)]) for key,(x,y) in erklaerbaer.PLATZ.items()]
    b.recv("render",[b.call("Thema bestimmen"),
        b.iff(b.both(gate,has("Erklärbär Thema",var("Neues Thema"))),[
            b.iff(b.neg(b.eq(var("Neues Thema"),var("Thema"))),[
                setl("Thema",var("Neues Thema")),setl("Seite",0),b.say(""),b.go(*erklaerbaer.PLATZ_STANDARD),*places,b.show(),
                # First visit per player: the bear hops to invite a tap. Only listed
                # scenes speak by themselves: a bubble swallows taps on what lies below.
                b.iff(b.neg(has("Erklärbär gesehen",seen_key())),[
                    b.new("data_addtolist",{"ITEM":seen_key()},{"LIST":["Erklärbär gesehen",ll["Erklärbär gesehen"]]}),
                    b.iff(has("Erklärbär von selbst",var("Thema")),[setl("Seite",1),b.call("Seite zeigen")],[b.send("erklaerbaer",wait=False)])])],[b.show()])],
            [setl("Thema",""),setl("Seite",0),b.say(""),b.show(False)])],y=520)
    b.hat("event_whenthisspriteclicked",[chg("Seite",1),b.call("Seite zeigen")],y=860)
    # Bubble closes by itself after reading time, unless the child turned the page.
    # A tap anywhere else closes it at once: the bubble must not hide a button for long.
    mouse=lambda:("bool",b.new("sensing_mousedown"))
    touching=lambda:b.boolean("sensing_touchingobject",TOUCHINGOBJECTMENU=b.menu("sensing_touchingobjectmenu","TOUCHINGOBJECTMENU","_mouse_"))
    timer=lambda:("rep",b.new("sensing_timer"))
    hop=[b.repeat(3,[b.new("motion_changeyby",{"DY":7}),b.wait(.12),b.new("motion_changeyby",{"DY":-7}),b.wait(.12)])]
    b.recv("erklaerbaer",[b.iff(b.eq(var("Seite"),0),hop,[setl("Gezeigt",b.join(var("Thema"),var("Seite"))),
        setl("Bis",b.plus(timer(),b.plus(6,b.div(b.strlen(var("Text")),9)))),
        b.waituntil(b.either(b.neg(mouse()),b.gt(timer(),var("Bis")))),
        b.waituntil(b.either(b.both(mouse(),b.neg(touching())),b.gt(timer(),var("Bis")))),
        b.iff(b.eq(b.join(var("Thema"),var("Seite")),var("Gezeigt")),[setl("Seite",0),b.say("")])])],y=960)
    b.hat("event_whenflagclicked",[b.show(False),b.say(""),setl("Thema",""),setl("Seite",0),
        b.new("data_deletealloflist",fields={"LIST":["Erklärbär gesehen",ll["Erklärbär gesehen"]]})],y=1120)
    t=sprite("Erklärbär",b,[costume("Erklärbär",40,44,BEAR_ART)],*erklaerbaer.PLATZ_STANDARD,layer=90)
    t["size"]=90
    t["variables"]={k:[n,""] for n,k in lv.items()}
    rows=erklaerbaer.zeilen()
    t["lists"]={ll["Erklärbär Thema"]:["Erklärbär Thema",[k for k,_ in rows]],ll["Erklärbär Text"]:["Erklärbär Text",[x for _,x in rows]],
                ll["Erklärbär von selbst"]:["Erklärbär von selbst",list(erklaerbaer.VON_SELBST)],ll["Erklärbär gesehen"]:["Erklärbär gesehen",[]]}
    return t

FUNDE_MAX=99
def magic_flash():
    """Only live successful magic lights the chosen destination; no new state."""
    q=Blocks()
    target=lambda:q.v("Ziel")
    q.recv("render",[q.iff(q.both(phase(q,"Karte"),q.eq(q.v("MagieMeldung"),3)),[
        q.go(q.item("X",target()),q.item("Y",target())),
        q.new("looks_setsizeto",{"SIZE":76}),q.show(),q.wait(.15),
        q.new("looks_setsizeto",{"SIZE":94}),q.wait(.15),
        q.new("looks_setsizeto",{"SIZE":100})],[q.show(False)])])
    art=path("M8 35Q8 8 35 8Q62 8 62 35Q62 62 35 62Q8 62 8 35Z","none","#fff3a2",4)+path("M2 35H13M57 35H68M35 2V13M35 57V68M10 10L18 18M52 52L60 60M10 60L18 52M52 18L60 10","none","#e9ac36",3)
    # Open shackle, drawn outside the site name and no obscuring fill.
    art+=path("M47 13V9Q47 3 53 3Q59 3 59 9","none","#fff8df",2.5)+rect(44,13,16,12,"#d7a63d",3,"#fff8df",1.3)+circle(52,19,1.7,"#fff9e6")
    return sprite("Zauberlicht am Ziel",q,[costume("Weg geöffnet",70,70,art)],layer=64)

def repair_context():
    # The same ownership predicate used by task selection distinguishes
    # repairs from ordinary tasks even on a shared backdrop.
    q=Blocks()
    visible=q.both(q.both(phase(q,"Aufgabe","Muffins","Gans","Logical"),ishuman(q)),
        entgeistert(q,lambda:q.v("Ziel")))
    q.recv("render",[q.iff(visible,[q.show()],[q.show(False)])])
    art=rect(1,1,190,17,"#746383",7,"#fff9e6",.8)+text(96,13,"Befreien: Aufgabe lösen",11.5,"#fff9e6",700)
    return sprite("Reparaturauftrag",q,[costume("Befreien",192,19,art)],0,167,layer=65)

def flower_collection():
    q=Blocks()
    # Every text costume costs editor load time; a realistic game stays far
    # below 99 finds, so larger counts share one "99+" costume.
    cs=[costume("F"+str(n),100,29,rect(1,1,98,27,PAPER,5,INK,.8)+path("M15 5Q6 16 11 22Q15 26 19 22Q24 16 15 5Z","#e6ac37",INK,.8)+text(59,13,(str(n) if n<FUNDE_MAX else str(FUNDE_MAX)+"+")+" Honig",11.5,INK,700)+text(59,23,"Wörter ansehen",8.5,INK,500))
        for n in range(FUNDE_MAX+1)]
    def shown(name):
        return q.iff(q.gt(q.length(name),FUNDE_MAX-1),[q.costume("F"+str(FUNDE_MAX))],[q.costume(q.join("F",q.length(name)))])
    q.recv("render",[q.iff(phase(q,"Blume","Karte"),[
        q.iff(q.eq(q.v("Spieler"),1),[shown("Funde1")],[shown("Funde2")]),
        q.iff(phase(q,"Karte"),[q.go(180,-135)],[q.go(-174,55)]),q.show()],[q.show(False)])])
    q.hat("event_whenthisspriteclicked",[q.iff(q.both(q.eq(q.v("Klick"),0),q.both(phase(q,"Karte","Blume"),ishuman(q))),[q.set("Klick",385)])],y=160)
    return sprite("Wortsammlung",q,cs,-174,55,layer=65)
def word_glyphs():
    cs=[costume("V"+l,10,17,text(5,13,l,13,INK,700)) for l in ["",*FLOWER_ALPHABET]]
    def body(b,nr):
        b.recv("render",[b.iff(phase(b,"Karte","Blume"),[
            b.costume(b.join("V",b.letter(nr(),b.v("Wort")))),
            b.iff(phase(b,"Karte"),[b.go(b.times(b.minus(nr(),b.div(b.plus(b.strlen(b.v("Wort")),1),2)),10),-139)],[b.go(b.plus(-80,b.times(nr(),10)),-121)]),b.show()],[b.show(False)])])
    return clone_group("Wortzeichen",15,cs,"Zeichen",66,body)

def round_display():
    q=Blocks()
    q.recv("render",[q.iff(phase(q,"Karte","Reise"),[q.show()],[q.show(False)])])
    label=costume("Runde",70,22,rect(1,1,68,20,"#f4e8c5",6,"#b5ac86",.8)+text(35,9,"Runde",9,INK,600))
    return sprite("Rundenanzeige",q,[label],-201,167,layer=65)

def round_digits():
    # One costume per digit, independent of how many rounds the game lasts.
    cs=[costume("Z"+str(n),6,11,text(3,9,n,10,INK,700)) for n in range(10)]
    def body(q,nr):
        length=lambda:q.strlen(q.v("Runde"))
        offset=lambda:q.minus(nr(),q.div(q.plus(length(),1),2))
        resize=lambda size:q.new("looks_setsizeto",{"SIZE":size})
        q.recv("render",[q.iff(q.both(phase(q,"Karte","Reise"),q.lt(nr(),q.plus(length(),1))),[
            q.iff(q.gt(length(),10),[
                resize(q.div(1000,length())),q.go(q.plus(-201,q.times(offset(),q.div(60,length()))),162)],[
                resize(100),q.go(q.plus(-201,q.times(offset(),6)),162)]),
            q.costume(q.join("Z",q.letter(nr(),q.v("Runde")))),q.show()],[q.show(False)])])
    return clone_group("Rundenziffern",16,cs,"Zifferstelle",66,body,-201,162)

def muffin_stock():
    b=Blocks();cs=[]
    for n in range(13):
        body=rect(1,1,332,29,"#f4e8c5",7,"#b5ac86",.8)
        body+=text(56,20,"Noch "+str(n)+" Muffins",12,INK,700)
        for j in range(n):
            x=112+j*18
            body+=path(f"M{x-5} 15l2 8h7l2 -8Z","#936536",INK,.6)+circle(x,13,6,"#edb974",INK,.7)+circle(x-1,11,1,"#a26e43")
        cs.append(costume("V"+str(n),334,31,body))
    b.recv("render",[b.iff(phase(b,"Muffins"),[b.costume(b.join("V",b.v("MuffinVorrat"))),b.show()],[b.show(False)])])
    return sprite("Muffinvorrat",b,cs,34,69,layer=65)
def option_art(value):
    if value.startswith("pic:"):
        kind=value[4:]
        if kind=="mouse":
            return path("M22 51Q6 35 15 24","none","#a89c95",3)+f'<ellipse cx="46" cy="48" rx="26" ry="17" fill="#9e9993" stroke="{INK}"/>'+circle(73,40,15,"#a9a39c",INK)+circle(65,24,9,"#c9aaa7",INK)+circle(82,25,7,"#c9aaa7",INK)+circle(78,39,2,INK)+circle(88,45,3,"#a36b67")
        if kind=="llama":
            return rect(26,48,7,25,"#b58a63",2,INK)+rect(55,48,7,25,"#b58a63",2,INK)+f'<ellipse cx="42" cy="43" rx="28" ry="19" fill="#e1c49b" stroke="{INK}"/>'+rect(63,20,13,31,"#e1c49b",5,INK)+circle(72,20,12,"#e1c49b",INK)+path("M64 11L60 2L69 11M75 10L81 2L80 13","#b58a63",INK,1.3)+circle(76,18,2,INK)+path("M15 38L6 25","none","#b58a63",4)
        if kind=="fish":
            return f'<ellipse cx="54" cy="42" rx="28" ry="20" fill="#7fbcd0" stroke="{INK}"/>'+path("M80 42L103 24L103 60Z","#6395b4",INK)+circle(38,37,3,INK)+path("M50 28Q63 43 50 56","none",INK,1.4)
        if kind=="grandma":
            return circle(56,24,23,"#c3c0b9",INK)+circle(56,33,19,"#e6bc94",INK)+path("M24 78Q25 55 56 52Q87 55 88 78Z","#916b9f",INK,2)+circle(47,32,8,"none",INK,1.5)+circle(65,32,8,"none",INK,1.5)+path("M55 32H57M48 44Q56 49 64 44","none",INK,1.5)
        raise ValueError(value)
    if value.startswith("stars:") or value.startswith("muffins:"):
        typ,n=value.split(":");n=int(n);out=""
        for i in range(n):
            x=16+(i%3)*36;y=15+(i//3)*37
            if typ=="stars":out+=path(f"M{x} {y-9}l4 10 10 0 -8 6 3 10 -9 -6 -9 6 3 -10 -8 -6 10 0Z",GOLD,INK)
            else:out+=path(f"M{x-10} {y}l4 12h12l4 -12Z","#bb8b55",INK)+circle(x,y-3,11,"#efb46f",INK)
        return out
    if value.startswith("shape:"):
        s=value[6:]
        return circle(56,41,26,BLUE,INK,2) if s=="circle" else rect(30,15,52,52,BLUE,4,INK,2) if s=="square" else path("M56 12L84 68H28Z",BLUE,INK,2)
    if len(value)>12:
        parts=textwrap.wrap(value,width=12,break_long_words=False,break_on_hyphens=False)
        size=min(14, 176/max(len(p) for p in parts))
        return lines(56,44-9*(len(parts)-1),"|".join(parts),size,18)
    return text(56,47,value,25 if len(value)<6 else min(15,176/len(value)),INK,700)
def logical_cards():
    # Identical labels share one visual; selection uses native size/tint.
    cs=[]
    colors={"Grün":"#66a578","Rot":"#ce6662","Gelb":"#e7bb55","Blau":"#6c9ccc","Lila":"#a68ac8"}
    for i,(label,motif) in enumerate(LOGIK_VISUALS,1):
        body=rect(2,2,96,60,PAPER,9,INK,1.5)
        if label in colors and motif=="house":
            body+=path("M34 22L50 9L66 22Z",colors[label],INK,1.3)+rect(37,22,26,15,colors[label],1,INK,1.2)+rect(48,28,6,9,PAPER,1,INK,.7)
        elif label in colors and motif=="potion":
            body+=path("M45 10H55V20L65 32Q65 37 60 38H40Q35 37 35 32L45 20Z",colors[label],INK,1.4)+rect(44,8,12,5,"#b38b5d",1,INK,.8)
        elif label in colors:
            body+=circle(50,21,12,colors[label],INK,1.2)
        else:
            body+=path("M50 10L60 20L50 30L40 20Z","#b1c69b",INK,1)
        body+=text(50,53,label,min(16,86/max(1,len(label)*.57)),INK,700)
        cs.append(costume(f"K{i}",100,64,body))
    def body(q,nr):
        def card_name():
            return q.join("K",q.item("LogikKarten",q.plus(q.times(q.minus(q.v("Aufgabe"),1),4),q.item("LogikReihe",nr()))))
        def visible():
            return q.both(phase(q,"Logical"),q.gt(q.v("LogikN"),q.minus(nr(),1)))
        def highlight(selected):
            return [q.new("looks_setsizeto",{"SIZE":108 if selected else 100}),
                    q.new("looks_seteffectto",{"VALUE":25 if selected else 0},{"EFFECT":["COLOR",None]})]
        q.recv("render",[q.iff(visible(),[
            q.go(q.minus(q.times(q.minus(nr(),1),110),q.times(q.minus(q.v("LogikN"),1),55)),-45),
            q.costume(card_name()),
            q.iff(q.eq(q.v("LogikAuswahl"),nr()),highlight(True),highlight(False)),q.show()
        ],[q.show(False)])])
        q.hat("event_whenthisspriteclicked",[q.iff(q.both(q.eq(q.v("Klick"),0),q.both(visible(),ishuman(q))),[q.set("Klick",q.plus(200,nr()))])],y=160)
    return clone_group("Logik Karten",4,cs,"Kartennr",44,body,0,-45,
        "Bis zu vier Logikkarten teilen sich Kostüme: Die Figur selbst ist Karte 1, jeder Klon merkt sich in „Kartennr“ seinen Platz in der Reihe.")

def answer_sprite(i):
    b=Blocks();cs=[]
    for k,t in enumerate(TASKS,1):
        # Logicals never enter the answer phase; their cards have own costumes.
        if k in LOGICALS:continue
        cs.append(costume("A"+str(k),114,90,rect(1,1,112,88,"#fff3d4",11,INK,2)+option_art(t[1][i-1])))
    b.recv("render",[b.iff(phase(b,"Aufgabe"),[b.costume(b.join("A",b.v("Aufgabe"))),b.show()],[b.show(False)])])
    b.hat("event_whenthisspriteclicked",[b.iff(b.both(b.eq(b.v("Klick"),0),b.both(phase(b,"Aufgabe"),ishuman(b))),[b.set("Klick",20+i)])],y=160)
    return sprite("Antwort "+str(i),b,cs,-136+(i-1)*136,-14,layer=40)
def basket(i):
    b=Blocks();cs=[]
    for n in range(13):
        body=rect(1,1,112,96,"#f7e9c4",10,"#b7a16d",1)
        body+=text(57,18,str(n),17,INK,700)
        # Muffins are visibly stacked in three rows; wicker front and rim remain legible.
        body+=path("M12 43Q57 37 102 43L92 89Q57 97 22 89Z","#b98a53",INK,1.5)
        for j in range(n):
            x=27+(j%4)*20;y=70-(j//4)*17
            body+=path(f"M{x-7} {y}l2 8h10l2 -8Z","#936536",INK,.8)+circle(x,y-2,7,"#edb974",INK,.8)+circle(x-2,y-4,1.4,"#9f6b43")
        body+=path("M12 43Q57 52 102 43M22 84Q57 94 92 84","none","#815c37",2)
        for x in range(25,92,10):
            body+=path(f"M{x} 83l3 5","none","#e4bc83",1.3)
        cs.append(costume("K"+str(n),114,98,body))
    x=-136+(i-1)*136
    # The same basket shows the learning task and the Muffin-Duell (capacity 10).
    b.recv("render",[b.iff(phase(b,"Muffins"),[b.go(x,1),b.costume(b.join("K",b.item("Koerbe",i))),b.show()],[
        b.iff(b.both(phase(b,"MuffinDuell"),b.eq(b.v("MengenBild"),1)),[b.go(x,-20),b.costume(b.join("K",b.minus(10,b.item("MuffinDuellRest",i)))),b.show()],[b.show(False)])])])
    b.hat("event_whenthisspriteclicked",[b.iff(b.both(phase(b,"Muffins"),b.eq(b.v("Klick"),0)),[b.set("Klick",60+i)]),
        b.iff(b.both(muffin_duel_clickable(b),b.eq(b.v("Klick"),0)),[b.set("Klick",250+i)])],y=160)
    s=sprite("Korb "+str(i),b,cs,x,1,layer=35)
    s["size"]=85
    return s
def mengen_behaelter():
    cs=[]
    for theme in (2,3):
        for n in range(11):
            body=rect(1,1,112,96,"#f7e9c4",10,"#b7a16d",1)+text(57,18,str(n)+"/10",17,INK,700)
            if theme==2:
                body+=rect(12,30,90,58,"#aa9783",5,INK,2)
                for j in range(n):
                    x=23+(j%5)*16;y=75-(j//5)*23
                    body+=path(f"M{x} {y}l5 -9 9 2 3 10 -11 4Z","#c0c6c7",INK,.8)
            else:
                body+=rect(19,28,76,62,"#e3eff4",8,INK,2)
                if n:body+=rect(22,87-n*5.5,70,n*5.5,"#68aec7",3)
                for j in range(1,11):body+=path(f"M80 {87-j*5.5}h12","none","#426b81",.7)
            cs.append(costume(f"B{theme}-{n}",114,98,body))
    def body(q,nr):
        visible=q.both(phase(q,"MuffinDuell"),q.gt(q.v("MengenBild"),1))
        q.recv("render",[q.iff(visible,[q.go(q.plus(-272,q.times(nr(),136)),-20),
            q.costume(q.join("B",q.join(q.v("MengenBild"),q.join("-",q.minus(10,q.item("MuffinDuellRest",nr())))))),q.show()],[q.show(False)])])
        q.hat("event_whenthisspriteclicked",[q.iff(q.both(q.both(phase(q,"MuffinDuell"),q.gt(q.v("MengenBild"),1)),
            q.both(muffin_duel_clickable(q),q.eq(q.v("Klick"),0))),[q.set("Klick",q.plus(250,nr()))])],y=160)
    t=clone_group("Mengen Behälter",3,cs,"Behälternr",35,body,-136,-20,"Drei Mengenbehälter, gemeinsame Füllstandsregeln.")
    t["size"]=85
    return t

def muffin_duel_clickable(q):
    # Open duel: the side to move acts; in solo only the human (blue) taps.
    return q.both(phase(q,"MuffinDuell"),q.both(q.eq(q.v("MuffinDuellEnde"),0),
        q.either(q.eq(q.v("Hotseat"),1),q.eq(q.v("MuffinDuellAmZug"),1))))
def muffin_duel_owners():
    # Three owner badges share two costumes as native clones (local Korbnr).
    cs=[costume("V"+str(side),84,22,rect(1,1,82,20,color,6,INK,1)+text(42,15,name+" ✓",12,"#fff9e6",700))
        for side,name,color in ((1,"Blau",BLUE),(2,"Rot",RED))]
    def body(q,nr):
        q.recv("render",[q.iff(q.both(phase(q,"MuffinDuell"),q.gt(q.item("MuffinDuellBesitz",nr()),0)),
            [q.go(q.plus(-272,q.times(nr(),136)),-73),q.costume(q.join("V",q.item("MuffinDuellBesitz",nr()))),q.show()],[q.show(False)])])
    return clone_group("Muffinduell Korbbesitz",3,cs,"Korbnr",66,body,-136,-73,
        "Drei Besitzschilder unter den Körben teilen sich diese Kostüme; „Korbnr“ ist der eigene Korb.")
def muffin_portions():
    # One native clone per original portion. Only the two large offer buttons
    # can be selected; the small reserve tokens are public information.
    cs=[]
    for theme in (1,2,3):
      for n in sorted(set(MUFFIN_PORTIONS)):
        for chosen in (0,1):
            body=rect(1,1,58,38,"#ead18d" if chosen else PAPER,8,"#a76c2b" if chosen else INK,3 if chosen else 1.5)
            body+=text(17,26,str(n),18,INK,700)
            for j in range(n):
                body+=circle(34+(j%3)*8,12+(j//3)*12,3.4,{1:"#edb974",2:"#a6afb4",3:"#68aec7"}[theme],INK,.6)
            prefix="V" if theme==1 else f"V{theme}-"
            cs.append(costume(f"{prefix}{n}-{'true' if chosen else 'false'}",60,40,body))
        if theme==1:cs.append(costume(f"R{n}",28,18,rect(1,1,26,16,"#d9d3bb",5,"#95896a",1)+text(14,13,str(n),12,INK,700)))
    def body(q,nr):
        slot=lambda:q.item("MuffinDuellPortionen",nr())
        offered=lambda:q.gt(slot(),0)
        visible=lambda:q.both(phase(q,"MuffinDuell"),q.both(q.eq(q.v("MuffinDuellEnde"),0),q.neg(q.eq(slot(),0))))
        def rank():
            value=0
            for j in range(1,len(MUFFIN_PORTIONS)+1):
                value=q.plus(value,q.both(q.lt(j,nr()),q.gt(q.item("MuffinDuellPortionen",j),0)))
            return value
        q.recv("render",[q.iff(visible(),[
            q.iff(offered(),[q.go(q.plus(-40,q.times(rank(),80)),-127),
                q.iff(q.eq(q.v("MengenBild"),1),[q.costume(q.join("V",q.join(slot(),q.join("-",q.eq(q.v("MuffinDuellWahl"),nr())))))],
                    [q.costume(q.join("V",q.join(q.v("MengenBild"),q.join("-",q.join(slot(),q.join("-",q.eq(q.v("MuffinDuellWahl"),nr())))))))])],
                [q.go(q.plus(-97,q.times(nr(),42)),-157),q.costume(q.join("R",q.minus(0,slot())))]),q.show()],[q.show(False)])])
        q.hat("event_whenthisspriteclicked",[q.iff(q.both(q.eq(q.v("Klick"),0),q.both(q.both(visible(),offered()),muffin_duel_clickable(q))),[q.set("Klick",q.plus(240,nr()))])],y=160)
    return clone_group("Muffinportionen",len(MUFFIN_PORTIONS),cs,"Portionsnr",40,body,-40,-127,
        "Positive Portionen sind im Angebot; negative im öffentlichen Nachschub, 0 ist verbraucht oder passt nirgends. Nur Angebot anklickbar.")
GOOSE_ART=circle(20,25,15,"#fdf7df",INK,1.5)+path("M12 28Q24 35 31 24","none","#c4c6b5",2)+path("M26 26Q25 13 30 10L32 16","#fdf7df",INK,2)+circle(31,9,7,"#fdf7df",INK)+circle(33,8,1.5,INK)+path("M37 9L46 13L37 15Z","#e5a84b",INK)
# Gansenpost-Duell board: 5x3 cells of 58x45 stage pixels.
def gans_cell_x(q,x):return q.plus(-116,q.times(x,58))
def gans_cell_y(q,y):
    return q.minus(36,q.times(q.plus(q.times(q.minus(1,q.times(2,q.v("GansSpiegel"))),y),q.times(2,q.v("GansSpiegel"))),45))
def gans_duel_clickable(q):
    return q.both(phase(q,"GansenDuell"),q.both(q.eq(q.v("GansDuellEnde"),0),
        q.either(q.eq(q.v("Hotseat"),1),q.eq(q.v("GansDuellAmZug"),1))))
def gans_duel_geese():
    # Both duel geese share one sprite; "Gansnr" 1 = blue, 2 = red.
    cs=[costume("G"+str(side),48,44,GOOSE_ART+path("M14 36Q22 41 30 35","none",color,4)+circle(31,4,3.5,color,INK,.6))
        for side,color in ((1,BLUE),(2,RED))]
    def body(q,nr):
        pos=lambda axis:q.item("GansDuellPos",q.plus(q.times(q.minus(nr(),1),2),axis))
        q.recv("render",[q.iff(phase(q,"GansenDuell"),[q.go(gans_cell_x(q,pos(1)),gans_cell_y(q,pos(2))),
            q.costume(q.join("G",nr())),q.show()],[q.show(False)])])
    return clone_group("Gansenduell Gänse",2,cs,"Gansnr",45,body,-116,-9,
        "Die blaue und die rote Duellgans teilen sich diese Figur; „Gansnr“ 1 ist Blau, 2 ist Rot.")
def gans_duel_letters():
    # Three letters: lying on the board, carried by a goose or delivered at a station.
    def envelope(w,h):
        return rect(1,1,w-2,h-2,"#fff9e6",2,INK,1.2)+path(f"M2 2L{w/2} {h*.6}L{w-2} 2","none",INK,1.2)
    cs=[costume("Brief",28,20,envelope(28,20)),costume("Brief klein",18,13,envelope(18,13))]
    for variant,mark in enumerate(("K","R","?","◇","F"),2):
        for small in (0,1):
            w,h=(18,13) if small else (28,20)
            body=rect(1,1,w-2,h-2,"#f4e3a9",3,INK,1)+text(w/2,h*.75,mark,h*.67,INK,700)
            cs.append(costume(f"F{variant}-{small}",w,h,body))
    def body(q,nr):
        state=lambda:q.item("GansDuellBriefe",nr())
        field=lambda axis:q.item("GansDuellBriefFelder",q.plus(q.times(q.minus(nr(),1),2),axis))
        goose=lambda axis:q.item("GansDuellPos",q.plus(q.times(q.minus(state(),1),2),axis))
        q.recv("render",[q.iff(phase(q,"GansenDuell"),[
            q.iff(q.eq(state(),0),[q.iff(q.eq(q.v("DuellVariante"),1),[q.costume("Brief")],[q.costume(q.join("F",q.join(q.v("DuellVariante"),"-0")))]),q.go(gans_cell_x(q,field(1)),gans_cell_y(q,field(2)))],[
                q.iff(q.eq(q.v("DuellVariante"),1),[q.costume("Brief klein")],[q.costume(q.join("F",q.join(q.v("DuellVariante"),"-1")))]),
                q.iff(q.lt(state(),3),[q.go(q.plus(gans_cell_x(q,goose(1)),14),q.plus(gans_cell_y(q,goose(2)),-12))],[
                    q.go(q.plus(gans_cell_x(q,q.times(4,q.minus(state(),3))),q.times(q.minus(nr(),2),15)),q.plus(gans_cell_y(q,1),-15))])]),
            q.show()],[q.show(False)])])
    return clone_group("Gansenduell Briefe",3,cs,"Briefnr",47,body,0,0,
        "Drei Briefe teilen sich diese Kostüme; „Briefnr“ ist der eigene Brief.")
def gans_duel_cells():
    # A faint fill gives the native stage cell a tappable area even over
    # a letter or goose. No move advice is drawn, and there is no interpreter.
    body='<rect x="1" y="1" width="56" height="43" rx="3" fill="#ffffff" fill-opacity="0.08"/>'
    cs=[costume("Zielfeld",58,45,body)]
    def script(q,nr):
        x=lambda:q.rep("operator_mod",NUM1=q.minus(nr(),1),NUM2=5)
        y=lambda:("rep",q.new("operator_mathop",{"NUM":q.div(q.minus(nr(),1),5)},{"OPERATOR":["floor",None]}))
        q.recv("render",[q.iff(q.both(phase(q,"GansenDuell"),q.eq(q.v("GansDuellEnde"),0)),
            [q.go(gans_cell_x(q,x()),gans_cell_y(q,y())),q.show()],[q.show(False)])])
        q.hat("event_whenthisspriteclicked",[q.iff(q.both(q.eq(q.v("Klick"),0),gans_duel_clickable(q)),
            [q.set("Klick",q.plus(300,nr()))])],y=160)
    return clone_group("Gansenduell Felder",15,cs,"Feldnr",60,script,-116,36,
        "15 Zielfelder teilen ein Kostüm. Feldnr 1–15 ist die Zeile/Spalte; Klicks werden von der Bühnenregie geprüft.")
def gans_duel_backdrop(lage):
    felsen,briefe=gansenduell.LAGEN[0]
    spiegel=(lage-1)%2
    cell=lambda x,y:(95+58*x,122+45*(2-y if spiegel else y))
    ort=ok.GRUPPEN[ok.WIND][lage-1]
    fracht=("Briefe","Karten","Runen","Rätseltafeln","Kristalle","Fackeln")[lage-1]
    body=rect(0,0,480,360,"#dbe1ba")+rect(12,12,456,336,"#f5e9c4",18,INK,2)+text(240,34,ort+" – Windflug",20,INK,700)
    body+=text(240,51,"Tippe ein Zielfeld: geradeaus, höchstens so weit wie der Wind.",12,INK)
    body+=text(240,65,fracht+" aufnehmen und zur eigenen Station bringen.",12,INK)
    body+=text(240,79,"Felsen und Gänse sperren. 2 Lieferungen oder nach 7 Runden mehr.",12,"#6a6a55")
    body+="".join(rect(*cell(x,y),57,44,"#d4dfae" if (x+y)%2==0 else "#e1e9be",3,"#809a6c") for x in range(5) for y in range(3))
    for (x,y),color,name in ((gansenduell.STATIONEN[0],BLUE,"Blau"),(gansenduell.STATIONEN[1],RED,"Rot")):
        cx,cy=cell(x,y)
        body+=rect(cx+3,cy+3,51,38,"none",4,color,3)+text(cx+28,cy+40,"Station "+name,8,color,700)
    for x,y in felsen:
        cx,cy=cell(x,y)
        body+=path(f"M{cx+9} {cy+38}L{cx+20} {cy+10}L{cx+38} {cy+7}L{cx+49} {cy+38}Z","#929487",INK,2)
    return backdrop("GansenDuell "+str(lage),body)
def goose(side):
    b=Blocks()
    color="Blau" if side==1 else "Rot"
    active=lambda:b.both(phase(b,"Gans"),b.both(b.eq(b.v("Spieler"),side),ishuman(b)))
    def x():return b.plus(-160,b.times(b.v("GansX"),58))
    def y():return b.minus(44,b.times(b.v("GansY"),45))
    def move():return b.go(x(),y())
    b.recv("render",[b.iff(active(),[move(),b.show()],[b.show(False)])])
    dirs=[("nach Norden",0,-1),("nach Osten",1,0),("nach Süden",0,1),("nach Westen",-1,0)]
    for i,(name,dx,dy) in enumerate(dirs):
        def nx():return b.plus(b.v("GansX"),dx)
        def ny():return b.plus(b.v("GansY"),dy)
        bad=b.either(b.either(b.lt(nx(),0),b.gt(nx(),4)),b.either(b.lt(ny(),0),b.gt(ny(),2)))
        bad=b.either(bad,b.both(b.eq(nx(),2),b.eq(ny(),1)))
        # A visible extra rock closes the formerly valid northern passage in
        # cursed sites. Bot training always uses the ordinary board.
        bad=b.either(bad,b.both(b.both(phase(b,"Gans"),b.either(entgeistert(b,lambda:b.v("Ziel")),b.eq(b.v("Aufgabe"),GOOSE_DETOUR_TASK))),
            b.both(b.eq(nx(),2),b.eq(ny(),0))))
        b.procedure(name,[b.iff(b.eq(b.v("GansFehler"),0),[
            b.iff(bad,[b.set("GansFehler",1),b.set("GansMeldung","Weg gesperrt!")],
                  [b.change("GansX",dx),b.change("GansY",dy),b.change("GansSchritte",1),move(),b.wait(.15)])])],40+i*220,350)
    # Readable editable native parameter; the four direction procedures
    # remain the shared motion implementation for code and touch buttons.
    direction="Gehe %s"
    def given():return b.arg("Richtung")
    dispatch=[b.set("GansFehler",1),b.set("GansMeldung","Richtung unbekannt.")]
    for i,(name,dx,dy) in reversed(list(enumerate(dirs))):
        dispatch=[b.iff(b.eq(given(),name.removeprefix("nach ")),[b.call(name)],dispatch)]
    b.procedure(direction,[b.iff(b.eq(b.v("GansFehler"),0),dispatch)],params=(("Richtung",False),))
    b.procedure("Meine Gansenroute",[b.call(direction,n) for n in ("Osten","Osten","Osten","Osten","Osten","Süden")],24,24)
    b.recv("gans_schritt",[b.iff(active(),[
        *[b.iff(b.eq(b.v("GansRichtung"),i),[b.call(name)]) for i,(name,dx,dy) in enumerate(dirs,1)]])],y=630)
    # Optional reference: formerly valid northern route. Never switch to it
    # when the map changes; the child's personal program stays authoritative.
    b.procedure("Antibalds Gansenroute",[b.call(direction,n) for n in ("Norden","Osten","Osten","Osten","Osten","Süden")],24,420)
    b.recv("gans_programm",[b.iff(active(),[
        b.call("Meine Gansenroute"),
        b.set("LernCodeFertig",1)])],y=790)
    stop=b.new("control_stop",fields={"STOP_OPTION":["other scripts in sprite",None]})
    b.d[stop]["mutation"]={"tagName":"mutation","children":[],"hasnext":"true"}
    b.recv("lern_stop",[b.iff(active(),[stop])])
    s=sprite("12 Gans "+color,b,[costume("Gans",48,44,GOOSE_ART)],layer=42)
    s["size"]=85
    return s
def backdrop(name,body):
    return costume(name,480,360,body)
SMALL_STAGE_HINT="Stapel rechts abgeschnitten? Kleine Bühne wählen (Knopf über der Bühne)."
def save_footer():
    return text(240,310,"Datei → Auf deinem Computer speichern",14,INK,700)+text(240,329,"So behältst du deine Bilder und Programme.",12,INK)
def panel(title,subtitle=""):
    rows=[row for part in subtitle.split("|") for row in (textwrap.wrap(part, width=50, break_long_words=True, break_on_hyphens=False) or [""])]
    # At most 60 stage pixels for all subtitle lines, ahead of the interaction area.
    step=min(19,60/max(1,len(rows)-1))
    size=min(15,step/.95,422/max(1,max(len(row)*.56 for row in rows)))
    return rect(0,0,480,360,"#dbe1ba")+rect(12,12,456,336,"#f5e9c4",18,INK,2)+text(240,51,title,min(24,280/max(1,len(title)*.55)),INK,700)+"".join(text(240,78+i*step,row,size,INK) for i,row in enumerate(rows) if row)
def mengen_duel_backdrop(variant):
    ort=ok.GRUPPEN[ok.MENGE][variant-1];gut=ok.MENGEN_NAMEN[variant-1]
    name="MuffinDuell" if variant==1 else "MengenDuell "+str(variant)
    return backdrop(name,rect(0,0,480,360,"#dbe1ba")+rect(12,12,456,336,"#f5e9c4",18,INK,2)+
        text(240,40,ort+" – Mengen-Duell",20,INK,700)+text(240,62,gut+": Wähle eine Portion und einen Behälter.",13,INK)+
        text(240,80,"Genau 10: gesichert. Mehr Behälter gewinnen.",13,INK)+
        text(240,98,"Gleichstand: Der Verteidiger gewinnt.",12,"#6a6a55")+text(83,341,"Nachschub:",13,INK,700))
def kampflegende():
    body=panel("Karte und Duelle","Goldrand: direkt · Blaurand: mehrere Wege.|Dunkel: entgeistert · Schloss: Zauber bauen.")
    rows={ok.BANN:"Burg: Runen und Zauber",ok.MENGE:"Mengen: genau 10 füllen",ok.WIND:"Windflug: Fracht transportieren",
          ok.ZAHL:"Zahlen: gemeinsame Maschine",ok.WORT:"Sprache: Wortbrücken zu Runen",ok.NATUR:"Natur: passende Beete verbinden"}
    for i,art in enumerate(range(1,7)):
        x=45+225*(i%2);y=137+51*(i//2)
        body+=circle(x,y,13,ok.FARBEN[art],INK,1)+text(x,y+5,ok.ZEICHEN[art],14,"white",700)
        a,b=rows[art].split(": ",1)
        body+=text(x+21,y-2,a,13,INK,700,"start")+text(x+21,y+13,b,10,INK,500,"start")
    return backdrop("Kampfarten",body+lines(240,271,"Freie eigene Stätte: ½ Punkt · sonst: 1 Punkt.|Pro Zug 1 Punkt · mit Stiefeln 2.|Treffen: Duell. Rätsel lösen befreit dunkle Orte.",12,16))
def mini_backdrop(art,variant):
    name={ok.ZAHL:"ZahlenDuell",ok.WORT:"WortDuell",ok.NATUR:"NaturDuell"}[art]
    ort=ok.GRUPPEN[art][variant-1]
    rules={
      ok.ZAHL:("Verändere die gemeinsame Zahl. Triff dein Ziel.","Nach vier Zügen: näher am Ziel gewinnt.","Zwei Rundenpunkte gewinnen."),
      ok.NATUR:("Pflanze auf einem passenden freien Beet.","Spielpunkte: Pflanze +1, eigene Seiten-Nachbarn +1.","Drei Runden. Gleichstand: Verteidiger.")
    }[art]
    body=rect(0,0,480,360,"#dbe1ba")+rect(12,12,456,336,"#f5e9c4",18,INK,2)
    body+=text(240,33,("Pilzgarten · Waldlichtung" if art==ok.NATUR and ort=="Pilzgarten" else ort+" – "+ok.NAMEN[art]),20,INK,700)
    body+="".join(text(240,49+14*i,r,12,INK) for i,r in enumerate(rules))
    if art==ok.ZAHL:
        for x,label,col in ((92,"Blaues Ziel",BLUE),(240,"Gemeinsame Zahl",INK),(388,"Rotes Ziel",RED)):
            body+=text(x,157,label,12,col,700)
    return backdrop(name+" "+str(variant),body)

def wort_backdrop(layout):
    ort=ok.GRUPPEN[ok.WORT][(layout-1)//2]
    body=rect(0,0,480,360,"#dbe1ba")+rect(12,12,456,336,"#f5e9c4",18,INK,2)
    body+=text(240,31,ort+" · Wortbrücken",20,INK,700)
    body+=lines(240,48,"Tippe zwei freie Nachbarfelder, die ein Wort ergeben.|Schließe an deine Startseite oder eigene Brücke an.|Zwei Runen gewinnen · Gleichstand: Verteidiger.",12,14)
    body+=text(72,129,"Angriff startet hier",10,INK,700)+text(408,129,"Abwehr startet hier",10,INK,700)
    for i,word in enumerate(wb.BOARDS[layout-1]):
        x=72+84*(i%5); y=160+52*(i//5)
        body+=rect(x-40,y-24,80,48,"#f6d884" if i%5==2 else PAPER,6,"#b5ac86",1)
        if i%5==2:body+=text(x,y-7,"✦",14,"#997327",700)
        body+=text(x,y+(10 if i%5==2 else 4),word,min(15,70/max(1,len(word)*.57)),INK,700)
    return backdrop("Wortbrücke "+str(layout),body)

def arena_backdrop(title,subtitle):
    # Curses differ per arena and are separate native sprites (Duellfluch 1–4).
    return panel(title,subtitle)+"".join(
        rect(82+64*((i-1)%5),110+51*((i-1)//5),60,47,"#d2ddba",5,INK,.7) for i in range(1,16))
def duel_phase(q):
    return phase(q,"DuellPlan","DuellAuflösung","DuellErgebnis")
def arena_curse(slot):
    q=Blocks()
    cell=lambda:q.item("DuellFluchFeld",slot)
    q.recv("render",[q.iff(q.both(duel_phase(q),q.gt(cell(),0)),
        [q.go(arena_x(q,cell()),arena_y(q,cell())),q.show()],[q.show(False)])])
    art=rect(1,1,60,47,"#957487",5,INK,.7)+text(31,32,"×",25,"#fff4cd",700)
    return sprite("Duellfluch "+str(slot),q,[costume("Fluch",62,49,art)],layer=30)
def arena_rune(slot,cell):
    q=Blocks()
    q.recv("render",[q.iff(duel_phase(q),
        [q.costume(q.join("V",q.item("DuellRunen",slot))),q.show()],[q.show(False)])])
    cs=[costume("V"+str(owner),36,36,path("M18 1L35 18L18 35L1 18Z",color,INK,2)+text(18,23,"✦" if owner==0 else "✓",14,INK,700)) for owner,color in enumerate((GOLD,BLUE,RED))]
    return sprite("Duellrune "+str(slot),q,cs,-128+64*((cell-1)%5),45-51*((cell-1)//5),layer=31)
def spell_available(q,side,kind):
    return q.both(q.eq(q.item("Ausgeruestet",side()),kind),
        q.eq(q.item("Schutzmagie" if kind==2 else "Runenmagie",side()),1))
def gear_status(q,side):
    return [q.iff(q.eq(q.item("Ausgeruestet",side()),2),[
        q.iff(spell_available(q,side,2),[q.costume("Schild bereit")],[q.costume("Schild inaktiv")])],[
        q.iff(q.eq(q.item("Ausgeruestet",side()),3),[
            q.iff(spell_available(q,side,3),[q.costume("Stab bereit")],[q.costume("Stab inaktiv")])],
            [q.iff(stiefel_angelegt(q,side),[q.costume("Stiefel")],[q.costume("Ohne Ausrüstung")])])])]
def public_gear(name,context,x,y,w,h):
    q=Blocks()
    if context=="Duell":
        side=lambda:q.minus(3,q.v("DuellPlaner"))
        visible=phase(q,"DuellPlan")
    elif context=="Karte":
        side=lambda:q.minus(3,q.v("Spieler"))
        visible=phase(q,"Karte")
    else:
        side=lambda:q.v("Spieler")
        visible=phase(q,"Karte","Schmiede","WerkStiefel")
    positions=[]
    if context=="Eigen":
        positions=[q.iff(phase(q,sc),[q.go(px,py)]) for sc,px,py in (("Karte",x,y),("Schmiede",0,103),("WerkStiefel",0,52))]
    q.recv("render",[q.iff(visible,
        [*positions,*gear_status(q,side),q.show()],[q.show(False)])])
    cs=[]
    for label,short,ready in (("Ohne Ausrüstung","ohne",False),("Schild bereit","Schild",True),("Schild inaktiv","Schild",False),
        ("Stab bereit","Stab",True),("Stab inaktiv","Stab",False),("Stiefel","Stiefel",False)):
        bg="#e5e9c5" if ready else "#e8dcb9"
        body=rect(1,1,w-2,h-2,bg,4,INK,.7)
        if context!="Duell":
            body+=text(w/2,8,"Angelegt" if context=="Eigen" else "Gegner",8.5,INK,600)
            body+=text(w/2,18,short+(" ✓" if ready else ""),10.5,INK,700)
        elif context=="Duell":
            body+=text(w/2,11,"Gegner",10,INK,600)
            body+=text(w/2,22,short,11,INK,700)
            body+=text(w/2,31,"kein Zauber" if short in ("ohne","Stiefel") else "bereit" if ready else "inaktiv",9,INK,700)
        cs.append(costume(label,w,h,body))
    return sprite(name,q,cs,x,y,layer=65)
def spell_plan_button(q,kind):
    return q.both(q.both(q.eq(q.v("DuellPlanZauber"),0),q.eq(q.v("DuellZauberWahl"),0)),
        spell_available(q,lambda:q.v("DuellPlaner"),kind))
def plan_costumes(w,h,big,small):
    cs=[costume("V"+str(i) if i else "V",w,h,rect(1,1,w-2,h-2,PAPER,5,INK,.7)+text(w/2,h/2+big/3,s,big,INK,700)) for i,s in enumerate(("·","↑","→","↓","←","–","S↑","S→","S↓","S←","Z↑","Z→","Z↓","Z←"))]
    arrows="↑→↓←"
    cs += [costume("V"+str(14+4*a+c),w,h,rect(1,1,w-2,h-2,PAPER,5,INK,.7)+text(w/2,h/2+small/3,"Z"+arrows[a]+arrows[c],small,INK,700)) for a in range(4) for c in range(4) if (a-c)%4!=2]
    return cs
def arena_plan_slots():
    def body(q,nr):
        q.recv("render",[q.iff(phase(q,"DuellPlan"),[q.go(q.plus(-165,q.times(nr(),55)),-103),
            q.iff(q.eq(q.v("DuellPlaner"),1),[q.costume(q.join("V",q.item("DuellPlanBlau",nr())))],[q.costume(q.join("V",q.item("DuellPlanRot",nr())))]),
            q.show()],[q.show(False)])])
    return clone_group("Duellbefehle",DUEL_STEPS,plan_costumes(44,27,15,12),"Schritt",65,body,-110,-103)
def arena_review_slots():
    """After locking, both plans are public: compare them while the routes run."""
    def body(q,nr):
        q.recv("render",[q.iff(phase(q,"DuellAuflösung","DuellErgebnis"),[
            q.iff(q.lt(nr(),DUEL_STEPS+1),[q.go(q.plus(-238,q.times(nr(),32)),-135),q.costume(q.join("V",q.item("DuellPlanBlau",nr())))],
                [q.go(q.plus(78-32*(DUEL_STEPS+1),q.times(nr(),32)),-135),q.costume(q.join("V",q.item("DuellPlanRot",q.minus(nr(),DUEL_STEPS))))]),
            q.show()],[q.show(False)])])
    return clone_group("Duellrückblick",2*DUEL_STEPS,plan_costumes(30,22,12,8),"Feld",65,body,-206,-135,
        f"Zehn Rückblickfelder teilen sich diese Kostüme: Felder 1–{DUEL_STEPS} zeigen den blauen Plan, Felder {DUEL_STEPS+1}–{2*DUEL_STEPS} den roten.")
def terrain():
    s=landscape(NODES,EDGES)
    s+=rect(0,308,480,52,"#294b40")+rect(0,308,480,22,"#e8dcb0")
    s+=text(7,323,"Buchstabiene:",11,INK,700,"start")
    s+=rect(0,0,480,25,"#294b40")
    return s
def goose_backdrop(color,mode):
    repaired=mode=="Reparatur"
    title={"":"Paketgansenpost","Übung":"Gansenroute üben","Reparatur":"Antibalds versperrter Weg"}[mode]
    program="Meine Gansenroute"
    name="Gans "+(mode+" " if mode else "")+color
    def rock(row):
        return f'<g transform="translate(0 {-45 if row==0 else 0})">'+path("M170 200L184 168L204 165L224 200Z","#929487",INK,2)+text(196,195,"X",15,"white",700)+"</g>"
    return backdrop(name,panel(title,"Tippe Pfeile oder ändere 12 Gans "+color+" unter Code.|Neuer Felsen: ändere Meine Gansenroute. Dann Mein Code." if repaired else "Tippe Pfeile bis zum Ziel. Oder programmiere den Weg:|12 Gans "+color+" → Code → "+program+" → Mein Code.")+
        "".join(rect(51+x*58,114+y*45,57,44,"#d4dfae" if (x+y)%2==0 else "#e1e9be",3,"#809a6c") for x in range(5) for y in range(3))+
        rock(1)+(rock(0) if repaired else "")+
        path("M300 198V163L330 173L300 184Z","#e6be58",INK,2)+text(312,195,"Ziel",13,INK,700))
def burg_halle(light=False, banner="#8b537b"):
    stone, mortar = ("#704d49", "#956758") if light else ("#252940", "#3a3b54")
    return (rect(0,0,480,360,stone)
        + "".join(path(f"M0 {y}H480", "none", mortar, 2) for y in range(25, 360, 32))
        + "".join(path(f"M{x} {y}v32", "none", mortar, 2)
                  for row, y in enumerate(range(25, 360, 32)) for x in range(20+32*(row%2), 480, 64))
        + "".join(path(f"M{x} 0v86l17 15 17-15V0Z", banner, mortar, 2) for x in (24,422))
        + rect(65,13,350,68,"#161a2a",10,mortar,2))


def burg_siegel(title, subtitle):
    # The metal links lie behind the nine sprites so they read as one seal.
    lattice = "".join(path(f"M108 {y}H228","none","#a398b7",5) for y in (131,189,247))
    lattice += "".join(path(f"M{x} 131V247","none","#a398b7",5) for x in (108,168,228))
    return (burg_halle() + text(240,42,title,23,"#fff4d6",700)
        + text(240,66,subtitle,14,"#e8cdbb")
        + rect(75,101,186,176,"#191d2d",14,"#8a789b",2) + lattice
        + rect(274,105,182,162,"#171a29",12,"#8a789b",2)
        + text(365,133,"Alle neun Runen auf Gold!",13,"#ffe080",700)
        + lines(365,157,"Tippe eine Rune. Sie und|ihre Nachbarn oben, unten,|links und rechts wechseln|zwischen Gold und Violett.",12,17,"#fff4d6"))


def burg_sieg(title, subtitle, color, crown=False):
    emblem = (path("M206 212l-25-47 34 17 25-32 25 32 34-17-25 47Z",GOLD,INK,2) if crown else
        path("M240 145l9 23 24 11-24 10-9 23-10-23-23-10 23-11Z",GOLD,INK,2))
    return (burg_halle(True,color) + text(240,42,title,23,"#fff4d6",700)
        + text(240,66,subtitle,14,"#ffe7c0")
        + path("M111 279V156H95V129h29v16h26v-16h28v27h-16v123M318 279V156h-16v-27h28v16h26v-16h29v27h-16v123Z",
               "#ad8371","#f3cda5",3)
        + path("M164 279v-77a76 76 0 0 1 152 0v77Z","#f1b85c","#ffe2a0",4)
        + path("M157 280h166l32 64H125Z","#d09367","#f3cda5",2)
        + emblem
        + "".join(circle(x,y,r,"#fff0b0") for x,y,r in ((82,113,3),(126,103,4),(355,99,4),(394,113,3)))
        + rect(71,307,338,39,"#181b28",8)
        + text(240,324,"Datei → Auf deinem Computer speichern",13,"#fff4d6",700)
        + text(240,339,"So behältst du deine Bilder und Programme.",11,"#e8cdbb"))


def start_backdrop():
    return (rect(0,0,480,360,"#dbe1ba")+rect(12,12,456,336,"#f5e9c4",18,INK,2)
        +text(240,55,"Geistreiche",32,INK,700)
        +text(240,85,"– trotzt der Entgeisterung!",22,INK,700)
        +lines(240,122,"Erkunde die Geistreiche.|Löse Rätsel und erschaffe deine eigenen Geister.",15,20)
        +text(240,166,"Erobere die gegnerische Burg, um zu gewinnen.",13,INK,700)
        +text(322,242,"Um die Wissenskrone",12,INK)+
        text(240,335,"Datei → Auf deinem Computer speichern: behält deine Werke.",12,INK))

def antibald_intro():
    # Story only after selecting the Antibald opponent.
    paragraphs=(
        ("Antibald der Drölfte ist stinkwütend: Niemand",
         "respektiert, dass er mindestens drölfmal so wichtig",
         "ist wie alle anderen – zusammen. Dabei weiß er",
         "nicht einmal, wie groß drölf eigentlich ist.",
         "Oder ob es überhaupt eine Zahl ist."),
        ("Zugegeben: Antibald weiß eine ganze Menge.",
         "Nur eines weiß er nicht: dass er nichts weiß.",
         "Schade, denn genau das würde ihn sehr weise machen …",
         "Aber er hält sich ja bereits für drölfmal weiser als alle anderen!"),
        ("Wenn niemand seine drölffache Überlegenheit",
         "anerkennt, muss er alle eben zu seinem Glück zwingen.",
         "Seine völlig verdrehten Überzeugungskünste hinterlassen",
         "eine Spur der Entgeisterung im ganzen Land."),
        ("Wer kann ihn bloß aufhalten und seine Stadt – und damit",
         "seine Wurzeln – begeistern, bevor er unsere Stadt einnimmt?"),
    )
    body=rect(0,0,480,360,"#dbe1ba")+rect(12,12,456,336,"#f5e9c4",18,INK,2)+text(240,36,"Antibald der Drölfte",22,INK,700)
    y=58
    for paragraph in paragraphs:
        for row in paragraph:
            body+=text(30,y,row,13.5,INK,500,"start")
            y+=15
        y+=4
    return body+text(240,295,"Wie schwierig soll dein Gegner sein?",13.5,INK,700)

def forge_backdrop():
    body=(panel("Die Schmiede","")+
        "".join(rect(x,y,210,65,"#f9edcb",10,"#b5ac86",1) for x in (24,246) for y in (95,167)))
    body+=(text(129,149,"Bewacht deine Stätten.",13,INK)+
        text(351,149,"Schützt vor Flüchen.",13,INK)+
        text(129,221,"Zaubert Runen.",13,INK)+
        text(351,221,"Reist mit dir.",13,INK))
    body+=rect(96,239,288,69,"#f9edcb",10,"#b5ac86",1)+text(240,290,"Zwei Bewegungspunkte pro Zug.",13,INK)
    return backdrop("Schmiede",body)

BACKS=[
 backdrop("Modus",start_backdrop()),
 backdrop("Karte",terrain()),
 backdrop("GeistPlatz",terrain()+rect(0,308,480,22,"#e8dcb0")+text(240,323,"Wähle deinen Ort. Dein Geist bleibt dort.",13,INK,700)),
 backdrop("Uebergabe",panel("Spielerwechsel","Gib das Gerät an den anderen Spieler.")),
 backdrop("Blume",rect(0,0,480,360,"#dbe1ba")+rect(12,12,456,336,"#f5e9c4",18,INK,2)+text(240,42,"Buchstabiene",24,INK,700)+circle(240,173,94,"#dbe5b5","#c0c78a",2)+rect(134,290,212,23,"#f7edcf",7,"#b5ac86",1)+text(240,70,"Mindestens 3 Buchstaben · Mitte muss dabei sein.",13,INK,700)+text(240,91,"Tippe Buchstaben, dann Prüfen.",13,INK)) ,
 backdrop("Wortsammlung",panel("Deine gefundenen Wörter","Wörter dieser Blüte, die du schon gefunden hast.|Tippe Zurück: Du behältst Zug und Eingabe.")),
 backdrop("Ende",panel("Spielende","Das Spiel ist beendet.")+save_footer()),
 backdrop("Ende Antibald 1",burg_sieg("Morgenfeder gewinnt!","Das Fluchwerk bricht. Die Geistreiche atmen auf.",BLUE)),
 backdrop("Ende Antibald 2",burg_sieg("Antibald gewinnt diese Partie!","Morgenfeders Tor ist gefallen.",RED)),
 backdrop("Ende 1",burg_sieg("Morgenfeder gewinnt!","Blau gewinnt die Wissenskrone.",BLUE,crown=True)),
 backdrop("Ende 2",burg_sieg("Krawallkamm gewinnt!","Rot gewinnt die Wissenskrone.",RED,crown=True)),
 backdrop("Fluchwerk Krawallkamm",burg_siegel("Antibalds Fluchwerk","Im Herzen Krawallkamms hält das Tor den Fluch.")),
 backdrop("Fluchwerk Morgenfeder",burg_siegel("Morgenfeders Runentor","Antibald versucht, Morgenfeders Siegel zu öffnen.")),
 *[backdrop("Runensiegel "+NODES[i][0],burg_siegel("Runensiegel · "+NODES[i][0],side+" greift an. Öffne das Tor zur Wissenskrone."))
   for i,side in ((0,"Rot"),(1,"Blau"))],
 backdrop("Burg Rückzug",panel("Die Burg hält stand","Du kehrst zum Ausgangsort zurück. Dein Zug endet.")),
 backdrop("Muffins",rect(0,0,480,360,"#dbe1ba")+rect(12,12,456,336,"#f5e9c4",18,INK,2)+text(240,48,"Muffinbank · Gänsefest",20,INK,700)+text(240,70,"Verteile 12 Muffins gerecht auf drei Körbe.",15,INK)+text(240,88,"Tippe auf einen Korb oder benutze + und −.",15,INK)),
 *[mengen_duel_backdrop(i) for i in range(1,7)],
 *[gans_duel_backdrop(lage) for lage in range(1,7)],
 kampflegende(),
 *[mini_backdrop(art,i) for art in (ok.ZAHL,ok.NATUR) for i in range(1,len(ok.GRUPPEN[art])+1)],
 *[wort_backdrop(i) for i in range(1,15)],
 backdrop("Muffins Teilen",rect(0,0,480,360,"#dbe1ba")+rect(12,12,456,336,"#f5e9c4",18,INK,2)+text(240,48,"Rettet die Muffins!",20,INK,700)+text(240,70,"10 Muffins · 3 gleich volle Körbe",15,INK)+text(240,88,"Verteile möglichst viele. Der Rest bleibt im Vorrat.",14,INK)),
 backdrop("Muffins Rest",rect(0,0,480,360,"#dbe1ba")+rect(12,12,456,336,"#f5e9c4",18,INK,2)+text(240,48,"Antibalds Paket-Murks",20,INK,700)+text(240,70,"Packe 11 Muffins: je 3 in jeden Korb.",15,INK)+text(240,88,"Übrige Muffins bleiben im Vorrat. Nutze + und −.",14,INK)),
 *[goose_backdrop(color,mode) for color in ("Blau","Rot") for mode in ("","Übung","Reparatur")],
 backdrop("Gegnerwahl",antibald_intro()),
 *[backdrop("Heldenwerkstatt "+color,panel("Heldenwerkstatt","Wähle 08 Held "+color+" in der Figurenliste.|Kostüme zeichnen · Code: Mein Held · Testen")+
     rect(43,117,166,124,"#e8d9af",14,INK)+text(310,139,"Dein eigener Held",18,INK,700)+
     lines(310,165,"Zeichne ein Kostüm.|Ändere den Spruch.|Was passiert beim Test?",14,21)+
     text(240,258,"Dein Kostüm reist mit dir.",12,INK,700)) for color in ("Blau","Rot")],
 *[backdrop("Heldenstart "+color,panel("Gestalte deinen Helden · "+color,"Freiwillig: Unter der Bühne 08 Held "+color+" anklicken.|Oben auf Kostüme klicken.")+
     rect(43,117,166,124,"#e8d9af",14,INK)+
     lines(321,143,"3. Wähle den Pinsel.|Male deinen Helden um.|4. Tippe auf Spielen.",15,23)+
     text(240,263,"Spielen geht auch ohne Änderung. Speichern behält dein Bild.",12,INK,700)) for color in ("Blau","Rot")],
 *[backdrop("Jubelwerkstatt "+color,panel("Deine erste Stätte! · "+color,"1. Unter der Bühne: 08 Held "+color+" anklicken.|2. Oben auf Code klicken. Suche Mein Jubel.")+
     rect(43,117,166,124,"#e8d9af",14,INK)+
     text(318,128,"3. Klicke ins weiße Feld.",13,INK,700)+
     rect(236,139,164,26,"#8154bc",5)+text(258,157,"sage",13,"white",700)+rect(283,144,106,16,"#fff9e6",8)+text(336,156,"Juhu!",12,INK)+
     rect(236,172,164,26,"#386db9",5)+text(300,190,"ändere y um",12,"white",700)+rect(357,177,34,16,"#fff9e6",8)+text(374,189,"16",12,INK)+
     text(318,215,"4. Ändere Juhu! und 16.",13,INK,700)+
     text(240,263,"Tippe Jubel testen. Dein Jubel erscheint bei weiteren Siegen.",12,INK,700)) for color in ("Blau","Rot")],
 backdrop("Heldenstart Verhext",panel("Verhext · Gestalte deinen Helden","Freiwillig: 08 Held Blau unter der Bühne anklicken.|Kostüme → Pinsel → Held malen.")+
     rect(43,117,166,124,"#e8d9af",14,INK)+
     lines(321,130,"Du startest in Morgenfeder.|0 eigene Lernstätten.|13 Stätten sind neutral.|Antibald hat 15 Stätten|entgeistert.",14,20)+
     lines(240,257,"Tippe Spielen, auch ohne Kostümänderung.|Für rote Ziele brauchst du deinen eigenen Schild oder Stab.",12,17)),
 backdrop("Zauber Schild",panel("Schild-Beispiel","Wähle 09 Schild deiner Farbe unter der Bühne.|Code: ändere die Zahl im grünen >-Block.")+
     text(280,142,"Gefahr 0, 1: kein Schutz",14,INK,700)+text(280,175,"Gefahr 2, 3: Schutz",14,INK,700)+
     lines(280,205,"Teste deine Änderung.|Ein Beispiel wird nicht angelegt.",13,18)),
 backdrop("Zauber Stab",panel("Stab-Beispiel","Wähle 10 Stab deiner Farbe unter der Bühne.|Code: ändere die Zahl in wiederhole.")+
     text(280,142,"2 → 4, 6, 8",18,INK,700)+text(280,175,"4 → 6, 8, 10",18,INK,700)+
     lines(280,205,"Teste deine Änderung.|Ein Beispiel wird nicht angelegt.",13,18)),
 backdrop("DuellPlan",arena_backdrop("Bann-Duell","Tippe bis zu 5 Pfeile. Sammle die goldenen Runen.|Meide lila Felder und die andere Figur.")),
 *[backdrop("Duell Code "+color,panel("11 · Mein Duellprogramm","Wähle 11 Duell "+color+" in der Figurenliste.|Ändere Mein Duellprogramm, dann übernimm den Entwurf.")+
     lines(240,128,"Schritt (hoch/rechts/runter/links/warten)|Schild: durch Fluch · Stab: Rune heranziehen|Mein Runenbogen: zwei Richtungen, kostet zwei Schritte.|1 bis 5 Schritte, auch mit Wiederholungen.",13,22)+
     text(240,214,"Dein bisheriger Plan bleibt bei einem Fehler erhalten.",12,INK,600)) for color in ("Blau","Rot")],
 backdrop("DuellAuflösung",arena_backdrop("Die Zauber wirken","Beide Pläne laufen gleichzeitig.|Unten stehen beide Pläne zum Vergleichen.")),
 backdrop("DuellErgebnis",arena_backdrop("Das Duell ist entschieden","Mehr Runen gewinnen; Gleichstand: Verteidiger.|Unten: Plan Blau links, Plan Rot rechts.")),
 backdrop("DuellUebergabe",panel("Verdeckte Planung","Gib das Gerät an den anderen Spieler.|Die erste Route bleibt verborgen.")),
 forge_backdrop(),
 backdrop("MagieSchmiede",panel("Ein Zauber öffnet das Schloss","Zauber öffnet den Weg. Wissen befreit die Stätte.|Baue einen eigenen Schild oder Zauberstab.")+
     rect(24,125,210,121,"#f9edcb",10,"#b5ac86",1)+rect(246,125,210,121,"#f9edcb",10,"#b5ac86",1)+
     lines(129,180,"Schild: schützt bei Gefahr.|Eine Wenn-Regel bauen.",13,19)+
     lines(351,180,"Stab: erzeugt drei Runen.|Drei Plus-Blöcke bauen.",13,19)+
     lines(240,267,"Baue die Blöcke, teste und lege den Zauber an.|Tippe danach das leuchtende Ziel erneut an.",13,18)),
 backdrop("WerkStiefel",panel("Siebenmeilenstiefel","Mit den Stiefeln hast du 2 Bewegungspunkte.")+
     lines(240,158,"Freie eigene Stätte: ½ Punkt · sonst: 1 Punkt.|Zwischenorte müssen dir gehören und gegnerfrei sein.|Aufgabe und Schutzgeist warten am Ziel.",13,20)+
     lines(240,226,"Kostenlos. Wechsel am eigenen Ort.|Die Stiefel belegen deinen einzigen Ausrüstungsplatz.",13,20)),
 *[backdrop(scene if color=="Blau" else scene+" Rot",
     panel({1:"Schutzgeist bauen",2:"Schild bauen",3:"Begleiter bauen",4:"Zauberstab bauen"}[kind],
        "Unter der Bühne: „"+WORK_NAMES[kind]+" "+color+"“ wählen.|Kostüme: Pinsel. Code: "+("Aussehen und Bewegung." if kind==3 else "rosa Meine Blöcke."))+
     text(108,127,"Dein eigenes Bild",13,INK,700)+
     rect(27,138,162,104,"#fff9e6",8,"#9f977f",1.3)+
      (lines(347,257,"Verhext: Leuchtendes rotes Ziel antippen.|Burgduell: Fluchschutz + Pfeil.",12,15) if kind==2 else
       lines(347,257,"Verhext: Leuchtendes rotes Ziel antippen.|Burgduell: Rune ziehen + Pfeil.",12,15) if kind==4 else "")) for kind,scene in WORK_PHASES.items() for color in ("Blau","Rot")],
 backdrop("SchmiedeBeispiele",panel("Beispielprogramme","Probiere kleine Programme in Scratch aus.|Du musst keine Übungen absolvieren.")+
    rect(53,232,374,34,"#e8d9af",8,INK)+text(240,253,"Hallo sagen (freiwillig)",16,INK,700)),
 backdrop("SchmiedeHallo",panel("1 · Begrüßen","Figur 01 Hallo deiner Farbe wählen.|Oben links: Begrüßen.")+
    rect(65,114,350,38,"#9264cf",8)+text(240,138,"sage Hallo! Ich bin dein Schutzgeist.",15,"white",700)+
    text(315,206,"Ändere die Begrüßung.",16,INK,700)+text(315,234,"Zum Beispiel: Moin, ich bin Fips!",12,INK)+
    text(240,269,"Tippe danach auf deinen Geist.",14,INK)),
 backdrop("SchmiedeBewegung",panel("2 · Der Geist bewegt sich","Figur 02 Bewegung deiner Farbe wählen.|Tippe auf den Geist und teste.")+
    rect(95,245,290,36,"#4c97ff",7)+text(240,268,"ändere x um 40",17,"white",700)+text(240,302,"Ändere 40 in 80 und teste erneut.",14,INK,700)+
    path("M155 204H315","none",INK,2)+path("M305 198L315 204L305 210","none",INK,2)),
 backdrop("SchmiedeTanz",panel("3 · Der Geist tanzt","Figur 03 Tanz deiner Farbe wählen.|Tippe auf den Geist und zähle.")+
    rect(95,245,290,36,"#e8ad29",7)+text(240,268,"wiederhole 3 mal",17,"white",700)+text(240,302,"Ändere 3 in 5. Teste und zähle!",14,INK,700)),
 backdrop("SchmiedeText",panel("5 · Dein eigenes Rätsel","Figur 05 Frage deiner Farbe wählen.|Erfinde Frage und Antwort.")+
    rect(40,132,400,40,"#e58d31",7)+text(240,157,"setze GeistTextfrage auf Wer quakt?",12,"white",700)+
    rect(40,178,400,40,"#e58d31",7)+text(240,203,"setze GeistTextloesung auf Frosch",15,"white",700)+
    text(240,248,"Nur zu zweit im Hotseat.",14,INK)+text(240,270,"Übungsfrage – keine Wache.",14,INK,700)),
 backdrop("GeistTextProbe",panel("Fragegeist prüfen","Dein Geist hat eine falsche Antwort getestet.|Gib nun die richtige Antwort ein.")),
 backdrop("SchmiedeCode",panel("4 · Rechengeist","Figur 04 Rechnen deiner Farbe wählen.|1 = Plus, 2 = Mal. Ändere die Regel.")+
    rect(91,132,298,42,"#e58d31",7)+text(240,159,"setze GeistArt auf 2",17,"white",700)+
    text(240,194,"Mission: Der Geist soll multiplizieren.",16,INK,700)+
    text(240,211,"Sage das Ergebnis voraus und teste es.",14,INK)+
    text(240,229,"Oder schmiede frei mit eigenen Werten.",12,INK)+
    text(240,245,SMALL_STAGE_HINT,11,INK)),
 backdrop("SchmiedeCodeFrei",panel("4 · Rechengeist frei schmieden","Figur 04 Rechnen deiner Farbe wählen.|Wähle Plus (1) oder Mal (2).")+
    rect(91,132,298,42,"#e58d31",7)+text(240,159,"setze GeistArt auf 1 oder 2",16,"white",700)+
    text(240,194,"Erfinde eigene Zahlen und Regeln.",16,INK,700)+
    text(240,211,"Sage das Ergebnis voraus und teste es.",14,INK)+
    text(240,245,SMALL_STAGE_HINT,11,INK)),
 backdrop("SchmiedeLogik",panel("6 · Professor Wennundsonst","Figur 06 Logik deiner Farbe wählen.|Nur Zahlen mit beiden Regeln kommen durch.")+
    rect(38,135,404,58,"#e6d9af",8,INK)+text(240,158,"Größer als 8 UND gerade",19,INK,700)+text(240,180,"8 ✗    9 ✗    10 ✓",16,INK)+
    text(240,211,"Ändere die Zufallsgrenzen oder die Zahl für gerade/ungerade.",12,INK)+
    text(240,229,"Die Schleife sucht eine Zahl, die beide Regeln erfüllt.",13,INK)+
    text(240,245,SMALL_STAGE_HINT,11,INK)),
 backdrop("SchmiedeMuster",panel("7 · Tanzmuster schmieden","Figur 07 Muster deiner Farbe wählen.|Start und Schrittweite (1 bis 5) ändern.")+
    rect(60,125,360,47,"#e8ad29",8)+text(240,155,"2 → 5 → 8 → ?",23,INK,700)+
    text(240,207,"Sage voraus, welche Zahl als Nächstes kommt.",14,INK)+
    text(240,235,"Die Schleife macht drei gleiche Schritte.",14,INK)),
 backdrop("GeistProbe",panel("Geist prüfen","Teste richtige und falsche Antworten.|In deiner Figur: Antwort prüfen.")),
 backdrop("GeistProbeEinfach",panel("Dein erstes Geisterrätsel","Der Geist hat die falsche Antwort erkannt.|Findest du die richtige?")),
 backdrop("GeistDuell",panel("Ein Schutzgeist bewacht die Stätte!","Die erste Aufgabe ist gelöst.|Löse nun die zusätzliche Herausforderung.")),
 backdrop("UngeistRechnen",panel("Befreie deinen Rechengeist","Antibald hat das Rechenzeichen vertauscht.|Wähle + oder ×. Vergleiche das Testergebnis.")),
 backdrop("UngeistMuster",panel("Befreie deinen Mustergeist","Antibald lässt die Zahlen rückwärts tanzen.|Wähle die richtige Schritt-Richtung.")),
 backdrop("UngeistLogik",panel("Befreie deinen Logikgeist","Antibald hat UND durch ODER ersetzt.|Nur eine der drei Zahlen erfüllt beide Regeln.")),
 backdrop("UngeistErfolg",panel("Begeistert!","Die Stätte gehört dir.|Dein Schutzgeist ist wieder da.")+f'<g transform="translate(212 135)">{spirit_art("#9ed6c7")}</g>'),
 backdrop("UngeistAbbruch",panel("Noch entgeistert","Die Reparatur ist noch nicht gelungen.|Stätte und Ungeist bleiben unverändert.")+f'<g transform="translate(212 135)">{spirit_art("#87728f")}</g>'),
 backdrop("GeistErfolg",panel("Schutzgeist bezwungen!","Beide Aufgaben sind gelöst. Die Stätte gehört dir.")+circle(240,180,38,"#84b57f",INK,2)+path("M218 181l15 15 29 -33","none","white",8)),
 backdrop("GeistAbwehr",panel("Der Schutzgeist hält stand","Die Stätte bleibt beim bisherigen Besitzer.|Der Schutzgeist bleibt bei seiner Stätte.")+f'<g transform="translate(212 135)">{spirit_art("#dbc2ef")}</g>'),
]
for task,(puzzle,_) in LOGICALS.items():
    n=len(puzzle["labels"])
    body=rect(0,0,480,360,"#dbe1ba")+rect(12,12,456,336,"#f5e9c4",18,INK,2)
    title=("Reparatur: " if task in REPAIR_CARD_TASKS else "")+puzzle["title"]
    body+=text(198,45,title,min(21,345/max(1,len(title)*.57)),INK,700)
    for j,clue in enumerate(puzzle["clues"],1):
        label=f"{j}. {clue[0]}"
        body+=text(25,65+j*21,label,min(15,430/max(1,len(label)*.56)),INK,500,"start")
    instruction="Von links nach rechts: Tippe zwei Karten zum Tauschen." if puzzle["slots"][0].isdigit() else "Tippe zwei Karten an: Sie tauschen Plätze."
    body+=text(240,166,instruction,13,INK,700)
    for j,label in enumerate(puzzle["slots"]):
        x=240+(j-(n-1)/2)*110
        body+=text(x,188,label,min(15,100/max(1,len(label)*.59)),INK,700)
    BACKS.append(backdrop("Logical "+str(task),body))
for k,t in enumerate(TASKS,1):
    if k in LOGICALS: continue
    BACKS.append(backdrop("Aufgabe "+str(k),panel("Rätsel lösen, Stätte befreien!" if k in REPAIR_ALL and k not in (3,8) else "Rätsel lösen, Ort erobern!",t[0])))
# One generic backdrop per feedback kind. The task-specific explanation is a
# native speech bubble of the "Rückmeldung" sprite (lists Erklaerung, Tipp,
# Aufloesungstext): 624 text backdrops made up a third of the editor load time.
FEEDBACK_ICONS={"Richtig":circle(28,28,26,"#84b57f",INK,2)+path("M13 29l10 10 20 -22","none","white",6),
    "Falsch":circle(28,28,26,"#edcc76",INK,2)+text(28,38,"?",30,INK,700),
    "Aufloesung":circle(28,28,26,"#a9c7e8",INK,2)+text(28,38,"!",30,INK,700)}
BACKS.append(backdrop("Richtig",panel("Ort erobert!")))
BACKS.append(backdrop("Falsch",panel("Noch nicht gelöst","Die Stätte bleibt unverändert.")))
BACKS.append(backdrop("Aufloesung",panel("Auflösung · Stätte bleibt unverändert")))
for name,desc in [("Muffins","Alle drei Körbe sind gleich voll."),("Gans","Die Gans hat das Ziel erreicht."),("Logical","Alle Hinweise passen. Gut kombiniert!")]:
    BACKS.append(backdrop(name+" Erfolg",panel("Ort erobert!",desc)+circle(240,180,38,"#84b57f",INK,2)+path("M218 181l15 15 29 -33","none","white",8)))
    BACKS.append(backdrop(name+" Abbruch",panel("Später noch einmal","Die Stätte bleibt unverändert.|Du kannst in einem späteren Zug zurückkehren.")))
# Native stage controller
b=Blocks()
native_routines=[]
def native_routine(name,warp=False):
    """Emit a single native procedure; every caller executes the same blocks.
    warp: run without screen refresh, so no half-applied state is ever visible."""
    def decorate(fn):
        emitted=False
        def invoke():
            nonlocal emitted
            if not emitted:
                emitted=True
                root=b.procedure(name,fn(),24,24,warp=warp)
                native_routines.append(root)
            return [b.call(name)]
        return invoke
    return decorate
def v(n):return b.v(n)
def setv(n,a):return b.set(n,a)
def item(n,i):return b.item(n,i)
def p(*names):return phase(b,*names,internal=True)
def eq(n,a):return b.eq(v(n),a)
def bot_strength():
    # 1/2/3 select the existing policy; 4 uses exactly the strong policy.
    return b.minus(v("GegnerStufe"),("rep",b.new("operator_mathop",{"NUM":b.div(v("GegnerStufe"),4)},{"OPERATOR":["floor",None]})))
# Parameters are real native Scratch custom-block inputs, not shared temporary variables.
SHOW="Szene zeigen %s"
SCREEN="Phase öffnen %s mit Szene %s"
native_routines.append(b.procedure(SHOW,[
    b.iff(b.either(eq("GegnerAnzeige",0),p("Karte","Reise","Ende")),
          [b.back(b.arg("Szene")),b.send("render")])],24,24,params=(("Szene",False),)))
def show(scene):return [b.call(SHOW,scene)]
native_routines.append(b.procedure(SCREEN,[
    setv("Klick",0),setv("Phase",b.arg("Phase")),*show(b.arg("Szene"))],
    24,24,params=(("Phase",False),("Szene",False))))
def screen(phase_name,scene=None):
    return [b.call(SCREEN,phase_name,scene if scene is not None else phase_name)]
@native_routine("Besitz zählen")
def scores():
    return [setv("Blau",0),setv("Rot",0),setv("I",3),b.repeat(N-2,[
        b.iff(b.eq(item("Besitz",v("I")),1),[b.change("Blau",1)]),
        b.iff(b.eq(item("Besitz",v("I")),2),[b.change("Rot",1)]),b.change("I",1)])]
@native_routine("Antibalds eigenes Zauberprogramm")
def bot_spell_program():
    # Separate native program; never execute the editable red human lesson
    # or look up the expected output of the checker.
    return [b.iff(eq("ZauberArt",2),[
        setv("ZauberAntwort",0),
        b.iff(b.gt(v("ZauberEingabe"),1),[setv("ZauberAntwort",1)])],[
        setv("ZauberAntwort",v("ZauberEingabe")),
        b.repeat(3,[b.change("ZauberAntwort",2),b.add("Folge",v("ZauberAntwort"))])])]
def spell_test_program():
    # Both use the same verifier. Only the solo bot on its own map turn
    # may use its own program; the human workshop always sends the lesson.
    return [b.iff(b.both(p("Karte"),b.both(eq("Hotseat",0),eq("Spieler",2))),
                  bot_spell_program(),[b.iff(p("WerkSchild","WerkStab"),werk_run(),[
                    setv("LernCodeFertig",0),setv("LernCodeAbbruch",0),b.send("zauber_test",wait=False),*learner_wait(),
                    b.iff(eq("LernCodeAbbruch",1),[setv("ZauberAntwort",-1),b.clear("Folge")])])])]
@native_routine("Schutzregel prüfen")
def verify_shield():
    return [setv("ZauberEingabe",0),setv("ZauberFehler",0),setv("ZauberMeldung",""),b.repeat(4,[
        setv("ZauberAntwort",-1),setv("ZauberSoll",0),
        b.iff(b.gt(v("ZauberEingabe"),1),[setv("ZauberSoll",1)]),
        *spell_test_program(),
        b.iff(b.both(eq("ZauberFehler",0),b.neg(eq("ZauberAntwort",v("ZauberSoll")))),[
            setv("ZauberFehler",b.plus(v("ZauberEingabe"),1)),
            b.iff(eq("ZauberAntwort",0),[setv("ZauberMeldung","Dein Schild bleibt aus.")],[
                b.iff(eq("ZauberAntwort",1),[setv("ZauberMeldung","Dein Schild schützt.")],
                    [setv("ZauberMeldung","Dein Schild hat kein Ergebnis.")])])]),
        b.change("ZauberEingabe",1)])]
def staff_sequence_valid():
    return b.both(b.eq(b.length("Folge"),3),
        b.both(b.eq(item("Folge",1),b.plus(v("ZauberEingabe"),2)),
            b.both(b.eq(item("Folge",2),b.plus(v("ZauberEingabe"),4)),
                b.eq(item("Folge",3),b.plus(v("ZauberEingabe"),6)))))
@native_routine("Runenfolge prüfen")
def verify_staff():
    # Bound the learner-facing output: arbitrarily long text inside an
    # editable number input must not cover the whole stage.
    short=b.both(b.lt(b.strlen(item("Folge",1)),7),
        b.both(b.lt(b.strlen(item("Folge",2)),7),b.lt(b.strlen(item("Folge",3)),7)))
    actual=b.join("Deine Runen: ",b.join(item("Folge",1),b.join(", ",b.join(item("Folge",2),b.join(", ",item("Folge",3))))))
    return [setv("ZauberEingabe",2),setv("ZauberFehler",0),setv("ZauberMeldung",""),b.repeat(2,[
        b.clear("Folge"),setv("ZauberAntwort",-1),*spell_test_program(),
        b.iff(b.both(eq("ZauberFehler",0),b.neg(staff_sequence_valid())),[
            setv("ZauberFehler",v("ZauberEingabe")),
            b.iff(b.eq(b.length("Folge"),3),[
                b.iff(short,[setv("ZauberMeldung",actual)],[setv("ZauberMeldung","Eine deiner Runen ist zu lang.")])],
                [setv("ZauberMeldung",b.join("Deine Runen: ",b.join(b.length("Folge")," statt 3.")))])]),
        b.change("ZauberEingabe",2)])]
def grant_spell(kind):
    return [b.replace("Schutzmagie" if kind==2 else "Runenmagie",v("Spieler"),1)]
def spell_training(kind):
    return [setv("ZauberArt",kind),setv("ZauberMeldung",""),setv("ZauberFehler",0),setv("WerkMeldung",0),
        *screen("ZauberBeispiel","Zauber Schild" if kind==2 else "Zauber Stab")]
def verify_spell():
    # Example tests only teach; equipping magic requires a checked own work.
    return [setv("WerkMeldung",0),setv("ZauberMeldung",""),b.send("render"),
        b.iff(eq("ZauberArt",2),verify_shield(),verify_staff()),
        b.iff(eq("ZauberFehler",0),[setv("WerkMeldung",20)],[
            b.iff(eq("ZauberArt",2),[setv("WerkMeldung",5)],[setv("WerkMeldung",15)])]),b.send("render")]
def owned_unoccupied(node):
    return b.both(b.eq(item("Besitz",node()),v("Spieler")),
                  b.neg(b.eq(node(),item("Ort",b.minus(3,v("Spieler"))))))

WEGE_NACHBARN="Nachbarwege prüfen (Zauberweg %b)"
def check_neighbours():
    current=lambda:v("WegeZwischen")
    target=lambda:v("WegeNachbar")
    endpoint=lambda n:item(n,v("WegeKante"))
    spell=lambda:b.arg("Zauberweg",True)
    return [setv("WegeKante",1),b.repeat(len(EDGES),[
        setv("WegeNachbar",0),
        b.iff(b.eq(endpoint("KanteA"),current()),[setv("WegeNachbar",endpoint("KanteB"))],[
            b.iff(b.eq(endpoint("KanteB"),current()),[setv("WegeNachbar",endpoint("KanteA"))])]),
        b.iff(b.both(b.gt(target(),0),b.both(b.neg(b.eq(target(),v("Startort"))),
                    b.eq(item("Eltern",target()),0))),[
            b.iff(b.either(b.both(spell(),magie_noetig(b,target)),
                    b.both(b.neg(spell()),b.either(owned_unoccupied(target),b.gt(v("WegeRest"),1)))),[
                # Negative parents only flag a reachable but locked red
                # endpoint for the "own spell needed" click feedback.
                b.iff(b.both(magie_noetig(b,target),b.neg(magie_reise_bereit(b))),
                    [b.replace("Eltern",target(),b.minus(0,current()))],
                    [b.replace("Eltern",target(),current())]),
                b.iff(b.both(b.neg(spell()),b.both(owned_unoccupied(target),b.gt(v("WegeRest"),1))),
                    [b.add("Queue",target())])])]),
        b.change("WegeKante",1)])]
native_routines.append(b.procedure(WEGE_NACHBARN,check_neighbours(),24,24,
    params=(("Zauberweg",True),),warp=True))

@native_routine("Erreichbare Wege berechnen",warp=True)
def paths():
    # Every intermediate step costs one half point and enters the FIFO.
    # A two-half-point endpoint never enters the FIFO. For a given destination
    # the last edge always costs the same, so the first parent is sufficient.
    mid=lambda:v("WegeZwischen")
    return [setv("Startort",item("Ort",v("Spieler"))),setv("I",1),
        b.repeat(N,[b.replace("Eltern",v("I"),0),b.change("I",1)]),
        setv("WegeRest",2),
        b.iff(stiefel_angelegt(b,lambda:v("Spieler")),[setv("WegeRest",4)]),
        b.clear("Queue"),b.add("Queue",v("Startort")),setv("Kopf",1),
        b.repeat(v("WegeRest"),[
            b.repeat(b.plus(b.minus(b.length("Queue"),v("Kopf")),1),[
                setv("WegeZwischen",item("Queue",v("Kopf"))),
                b.call(WEGE_NACHBARN,b.eq(1,0)),b.change("Kopf",1)]),
            b.change("WegeRest",-1)]),
        # A spell may preview an attack via one free neighbour even if its
        # owner is neutral or red. Its live execution gates the actual route.
        b.iff(magie_reise_bereit(b),[setv("WegeZwischen",1),b.repeat(N,[
            b.iff(b.both(b.eq(item("Eltern",mid()),v("Startort")),b.neg(b.eq(mid(),item("Ort",2)))),
                [b.call(WEGE_NACHBARN,b.eq(1,1))]),
            b.change("WegeZwischen",1)])])]
def legal(target):
    return legal_destination(b,target)
@native_routine("Karte anzeigen")
def map_screen():
    return [setv("Klick",0),setv("MagieMeldung",0),setv("WerkMagie",0),*scores(),*paths(),
            setv("BlumenNr",item("Blumenwahl",v("Spieler"))),setv("Phase","Karte"),*show("Karte")]
def hero_workshop(scene):
    return [b.iff(eq("Spieler",1),screen(scene,scene+" Blau"),screen(scene,scene+" Rot"))]
@native_routine("Held vor dem ersten Zug gestalten")
def hero_start():
    return [b.iff(verhext(b),screen("Heldenstart","Heldenstart Verhext"),hero_workshop("Heldenstart"))]
@native_routine("Heldenstart abschließen")
def hero_start_done():
    return [b.iff(b.both(eq("Hotseat",1),eq("Spieler",1)),
        [setv("Spieler",2),*hero_start()],[setv("Spieler",1),*map_screen()])]
@native_routine("Muffins vorbereiten")
def reset_muffins():

    return [setv("MuffinSoll",4),setv("MuffinRest",0),setv("MuffinVorrat",12),*[b.replace("Koerbe",i,0) for i in range(1,4)],
        b.iff(eq("Aufgabe",REST_TASK),[setv("MuffinSoll",3),setv("MuffinRest",1),setv("MuffinVorrat",10)],[
            b.iff(eq("Aufgabe",PACK_TASK),[
                setv("MuffinSoll",3),setv("MuffinRest",2),setv("MuffinVorrat",0),b.replace("Koerbe",1,11)],
                [b.iff(entgeistert(b,lambda:v("Ziel")),[setv("MuffinVorrat",0),b.replace("Koerbe",1,12)])])])]
@native_routine("Muffinbrett anzeigen")
def muffin_task_show():
    return [b.iff(eq("Aufgabe",REST_TASK),show("Muffins Teilen"),[
        b.iff(eq("Aufgabe",PACK_TASK),show("Muffins Rest"),show("Muffins"))])]
def detour():
    return b.either(eq("Aufgabe",GOOSE_DETOUR_TASK),entgeistert(b,lambda:v("Ziel")))
@native_routine("Gans zurücksetzen")
def reset_goose():
    return [setv("GansX",0),setv("GansY",1),setv("GansSchritte",0),setv("GansFehler",0),setv("GansMeldung","")]
@native_routine("Gansenweg anzeigen")
def goose_show():
    def by_color(prefix):
        return [b.iff(eq("Spieler",1),show(prefix+" Blau"),show(prefix+" Rot"))]
    return [b.iff(eq("WegeTraining",1),by_color("Gans Übung"),[
        b.iff(detour(),by_color("Gans Reparatur"),by_color("Gans"))])]
def goose_screen():
    return [setv("Klick",0),setv("Phase","Gans"),*goose_show()]
@native_routine("Logical vorbereiten")
def logical_reset():
    return [setv("LogikN",item("LogikAnzahl",v("Aufgabe"))),setv("LogikAuswahl",0),setv("LogikFehler",0),setv("Hinweis",""),b.clear("LogikReihe"),
        setv("LogikRegelNr",1),b.repeat(v("LogikN"),[
            b.add("LogikReihe",b.plus(b.letter(v("LogikRegelNr"),item("LogikStart",v("Aufgabe"))),0)),b.change("LogikRegelNr",1)]),
        *screen("Logical",scene=b.join("Logical ",v("Aufgabe")))]
@native_routine("Aufgabenszene öffnen")
def task_scene():
    return [b.iff(b.gt(item("LogikAnzahl",v("Aufgabe")),0),logical_reset(),[
        b.iff(b.both(ishuman(b),b.either(eq("Aufgabe",3),b.either(eq("Aufgabe",PACK_TASK),eq("Aufgabe",REST_TASK)))),[*reset_muffins(),setv("Phase","Muffins"),setv("Klick",0),*muffin_task_show()],[
            b.iff(b.both(ishuman(b),b.either(eq("Aufgabe",GOOSE_TASK),eq("Aufgabe",GOOSE_DETOUR_TASK))),[*reset_goose(),*goose_screen()],[
                setv("Phase","Aufgabe"),*show(b.join("Aufgabe ",v("Aufgabe")))])])])]
@native_routine("Weg zum Ziel zusammensetzen",warp=True)
def goal_route():
    return [setv("Klick",0),b.clear("Route"),setv("WegeNachbar",v("Ziel")),
        b.until(b.eq(v("WegeNachbar"),v("Startort")),[
            b.add("Route",v("WegeNachbar")),setv("WegeNachbar",item("Eltern",v("WegeNachbar")))])]
@native_routine("Zur Stätte reisen")
def travel():
    # Follow the same parent chain the marker used, then play it forwards.
    return [*goal_route(),setv("Phase","Reise"),*show("Karte"),setv("RouteIndex",b.length("Route")),
        b.repeat(b.length("Route"),[b.send("reise"),b.change("RouteIndex",-1)]),setv("Klick",0)]
@native_routine("Eigene Stätte betreten")
def move_owned():
    return [*travel(),b.replace("Ort",v("Spieler"),v("Ziel")),
        b.iff(b.gt(v("GegnerAnzeige"),0),[setv("GegnerAnzeige",6),*show("Karte"),b.wait(.55)]),
        *next_turn()]
@native_routine("Stättenaufgabe beginnen")
def begin_task():
    return [*travel(),
        setv("BasisAufgabe",v("Ziel")),
        setv("VersuchIndex",b.plus(b.times(b.minus(v("Spieler"),1),N),v("Ziel"))),
        setv("Aufgabe",item("Aufgabenpool",b.plus(item("Aufgabenoffset",v("BasisAufgabe")),item("Versuche",v("VersuchIndex"))))),
        # The existing owner is the authoritative curse state. Repair encounters
        # are site-specific and do not consume the ordinary visit rotation.
        b.iff(entgeistert(b,lambda:v("Ziel")),
            [setv("Aufgabe",item("ReparaturAufgabe",v("Ziel"))),setv("VersuchIndex",0)],
            [b.replace("Versuche",v("VersuchIndex"),b.rep("operator_mod",NUM1=b.plus(item("Versuche",v("VersuchIndex")),1),NUM2=item("Aufgabenzahl",v("BasisAufgabe"))))]),
        setv("WeltWandel",""),
        b.iff(eq("Spieler",1),[b.change("Expeditionen",1)]),
        setv("Hinweis",""),setv("LernHilfeAktuell",0),*task_scene()]
@native_routine("Sollantwort des Geists berechnen")
def guardian_expected():
    return [b.iff(eq("GeistArt",LOGIC_KIND),[setv("GeistSoll",logic_solution(b))],[
        b.iff(eq("GeistArt",PATTERN_KIND),[setv("GeistSoll",pattern_solution(b))],[
            b.iff(eq("GeistArt",1),[setv("GeistSoll",b.plus(v("GeistA"),v("GeistB")))],[setv("GeistSoll",b.times(v("GeistA"),v("GeistB")))])])])]
def quiz_allowed():
    return eq("Hotseat",1)
def quiz_valid():
    return b.both(quiz_allowed(),b.both(
        b.both(b.gt(b.strlen(v("GeistTextfrage")),3),b.lt(b.strlen(v("GeistTextfrage")),81)),
        b.both(b.gt(b.strlen(v("GeistTextloesung")),0),b.lt(b.strlen(v("GeistTextloesung")),31))))
def guardian_valid():
    def integer(n):
        return b.both(b.both(b.gt(v(n),0),b.lt(v(n),10)),b.eq(v(n),b.rep("operator_round",NUM=v(n))))
    arithmetic=b.both(b.both(integer("GeistA"),integer("GeistB")),b.both(b.either(eq("GeistArt",1),eq("GeistArt",2)),eq("GeistErwartet",v("GeistSoll"))))
    logic=b.both(eq("GeistArt",LOGIC_KIND),b.both(logic_parameters_valid(b),eq("GeistErwartet",v("GeistSoll"))))
    pattern=b.both(eq("GeistArt",PATTERN_KIND),b.both(pattern_parameters_valid(b),eq("GeistErwartet",v("GeistSoll"))))
    return b.either(b.both(eq("GeistArt",3),quiz_valid()),b.either(arithmetic,b.either(logic,pattern)))
@native_routine("Rechenrätsel erzeugen")
def arithmetic_question():
    # Fresh answer position; distinct, bounded distractors even at 1×1.
    return [*guardian_expected(),setv("GeistFrage",b.join(b.join(b.join(v("GeistA")," + "),v("GeistB"))," = ?")),
        b.iff(eq("GeistArt",2),[setv("GeistFrage",b.join(b.join(b.join(v("GeistA")," × "),v("GeistB"))," = ?"))]),
        setv("GeistRichtig",b.rand(1,3)),
        b.iff(eq("GeistRichtig",1),[setv("GeistWahl1",v("GeistSoll")),setv("GeistWahl2",b.plus(v("GeistSoll"),1)),setv("GeistWahl3",b.plus(v("GeistSoll"),2))],[
          b.iff(eq("GeistRichtig",2),[setv("GeistWahl1",b.plus(v("GeistSoll"),1)),setv("GeistWahl2",v("GeistSoll")),setv("GeistWahl3",b.plus(v("GeistSoll"),2))],[
          setv("GeistWahl1",b.plus(v("GeistSoll"),1)),setv("GeistWahl2",b.plus(v("GeistSoll"),2)),setv("GeistWahl3",v("GeistSoll"))])])]
@native_routine("Geistaufgabe erzeugen")
def guardian_question():
    return [b.iff(eq("GeistArt",LOGIC_KIND),logic_question(b),[b.iff(eq("GeistArt",PATTERN_KIND),pattern_question(b),arithmetic_question())])]
def guardian_ready():
    return b.both(b.both(eq("GeistTestRichtig",1),eq("GeistTestFalsch",1)),guardian_valid())
def guardian_stationable():
    return b.both(guardian_ready(),b.neg(eq("GeistArt",3)))
@native_routine("Geistschmiede öffnen")
def forge_open():
    return [setv("WerkArt",0),setv("WerkMagie",0),setv("LernCodeAbbruch",0),setv("GeistMission",0),setv("GeistMeldung",""),setv("GeistTestRichtig",0),setv("GeistTestFalsch",0),
        *screen("Schmiede")]
@native_routine("Schloss: eigene Magie bauen")
def magie_forge():
    return [setv("WerkArt",0),setv("WerkMagie",1),setv("MagieMeldung",1),setv("LernCodeAbbruch",0),
        setv("WerkMeldung",0),setv("ZauberMeldung",""),*screen("MagieSchmiede")]
@native_routine("Lernprogramm zeitlich begrenzen")
def learner_wait():
    # The stage must not broadcast-and-wait on a child's editable program.
    return [setv("LernCodeWartezeit",0),
        b.until(b.either(eq("LernCodeFertig",1),b.gt(v("LernCodeWartezeit"),39)),
            [b.wait(.1),b.change("LernCodeWartezeit",1)]),
        b.send("lern_stop"),
        b.iff(eq("LernCodeFertig",0),[setv("LernCodeAbbruch",1)])]
@native_routine("Eigenes Werk ausführen")
def werk_run():
    return [setv("LernCodeFertig",0),setv("LernCodeAbbruch",0),
        b.send("werk_test",wait=False),*learner_wait(),
        b.iff(eq("LernCodeAbbruch",1),[
            b.iff(eq("WerkArt",1),[setv("GeistArt",0)]),
            b.iff(eq("WerkArt",2),[setv("ZauberAntwort",-1)]),
            b.iff(eq("WerkArt",4),[b.clear("Folge")])])]
def werk_open(kind):
    return [setv("WerkArt",kind),setv("WerkSeite",v("Spieler")),setv("WerkHilfe",0),setv("WerkMeldung",0),setv("ZauberMeldung",""),
        setv("GeistFrage",""),setv("GeistTestRichtig",0),setv("GeistTestFalsch",0),
        b.iff(eq("Spieler",1),screen(WORK_PHASES[kind]),screen(WORK_PHASES[kind],WORK_PHASES[kind]+" Rot")),b.send("werk_vorbereiten")]
@native_routine("Eigenes Geisterrätsel testen")
def werk_geist_test():
    return [setv("GeistArt",0),setv("GeistA",0),setv("GeistB",0),setv("GeistErwartet",0),
        setv("GeistFrage",""),setv("GeistTextfrage",""),setv("GeistTextloesung",""),
        setv("GeistTestRichtig",0),setv("GeistTestFalsch",0),*werk_run(),*guardian_expected(),
        b.iff(guardian_valid(),[
            b.iff(eq("GeistArt",3),[setv("GeistFrage","")],guardian_question()),
            setv("GeistTestRichtig",1),setv("GeistTestFalsch",1),b.iff(eq("GeistArt",3),[setv("WerkMeldung",19)],[setv("WerkMeldung",3)])],
            [setv("WerkMeldung",2),b.iff(b.both(eq("GeistArt",3),eq("Hotseat",0)),[setv("WerkMeldung",13)])]),
        b.iff(eq("LernCodeAbbruch",1),[setv("WerkMeldung",4)])]
def werk_geist_einsetzen():
    # The fresh authored output is independently checked immediately before
    # entering the existing placement path. The game retains the validated
    # puzzle snapshot even if the child later edits the original work.
    return [setv("WerkMeldung",0),b.send("render"),b.send("werk_vorbereiten"),*werk_geist_test(),*find_guard_place(),
        b.iff(guardian_stationable(),[b.iff(eq("Temp",1),[
            setv("GeistMeldung","Vorhandene Wache wird ersetzt."),*screen("GeistPlatz")],
            [setv("WerkMeldung",7),b.send("render")])],[b.send("render")])]
def werk_test_action():
    return [setv("WerkMeldung",0),setv("ZauberMeldung",""),b.send("render"),b.send("werk_vorbereiten"),b.iff(eq("WerkArt",1),werk_geist_test(),[
        b.iff(eq("WerkArt",2),[
            setv("ZauberArt",2),*verify_shield(),
            b.iff(eq("ZauberFehler",0),[setv("WerkMeldung",9)],[setv("WerkMeldung",5)])],
            [b.iff(eq("WerkArt",4),[
                setv("ZauberArt",3),*verify_staff(),
                b.iff(eq("ZauberFehler",0),[setv("WerkMeldung",14)],[setv("WerkMeldung",15)])],
                [*werk_run(),setv("WerkMeldung",1)])])]),
        b.iff(eq("LernCodeAbbruch",1),[setv("WerkMeldung",4)]),b.send("render")]
def werk_gegenstand_einsetzen(kind):
    gear,source,ok,away,bad=(2,"EigenerSchild",6,8,5) if kind==2 else (3,"EigenerStab",16,17,15)
    return [setv("WerkMeldung",0),setv("ZauberMeldung",""),b.send("render"),setv("ZauberArt",gear),*(verify_shield() if kind==2 else verify_staff()),
        b.iff(eq("ZauberFehler",0),[
            *grant_spell(gear),b.replace(source,v("Spieler"),1),
            b.iff(ausruestungswechsel_moeglich(b),[b.replace("Ausgeruestet",v("Spieler"),gear),setv("WerkMeldung",ok)],[setv("WerkMeldung",away)])],
            [setv("WerkMeldung",bad)]),
        b.iff(eq("LernCodeAbbruch",1),[setv("WerkMeldung",4)]),
        b.iff(b.both(eq("WerkMagie",1),eq("WerkMeldung",ok)),map_screen(),[b.send("render")])]
def forge_code(message):
    invalid=[setv("GeistProgramOK",-1),setv("GeistTestRichtig",0),setv("GeistTestFalsch",0)]
    if message in ("geist_programm","geist_musterprogramm","geist_logikprogramm"):
        invalid += [setv("GeistArt",0)]
    if message=="geist_textprogramm":
        invalid += [setv("GeistTextfrage",""),setv("GeistTextloesung","")]
    return [setv("LernCodeFertig",0),
        b.iff(eq("LernCodeAbbruch",0),[b.send(message,wait=False),*learner_wait()]),
        b.iff(eq("LernCodeFertig",0),invalid)]
def forge_timeout_feedback():
    return [b.iff(eq("LernCodeAbbruch",1),[
        setv("GeistTestRichtig",0),setv("GeistTestFalsch",0),
        setv("GeistMeldung","Programm gestoppt. Prüfe deine Schleifen."),b.send("render")])]
def forge_generate(easy=False,logic=False,pattern=False):
    return [setv("LernCodeAbbruch",0),setv("GeistA",0),setv("GeistB",0),setv("GeistArt",0),setv("GeistErwartet",0),setv("GeistTextfrage",""),setv("GeistTextloesung",""),setv("GeistTestRichtig",0),setv("GeistTestFalsch",0),
        *forge_code("geist_musterprogramm" if pattern else "geist_logikprogramm" if logic else "geist_programm"),*guardian_expected(),
        b.iff(guardian_valid(),[b.iff(b.both(eq("GeistMission",1),b.neg(eq("GeistArt",2))),[setv("GeistMeldung","Mission: Ändere GeistArt auf 2 (Mal)."),*show("SchmiedeCode")],[*guardian_question(),*([setv("Phase","GeistProbe"),*forge_test_value(b.plus(v("GeistSoll"),1),demo=True),
            b.iff(eq("GeistTestFalsch",1),[setv("GeistMeldung","Jetzt finde die richtige Zahl."),*show("GeistProbeEinfach")],
                [*show("GeistProbe")])] if easy else [setv("GeistMeldung","Probiere eine richtige und eine falsche Zahl."),*screen("GeistProbe")])])],
            [setv("GeistMeldung","Aufgabe ungültig. Prüfe Zahlen und Regel."),*([*show("SchmiedeMuster" if pattern else "SchmiedeLogik")] if pattern or logic else [b.iff(eq("GeistMission",1),show("SchmiedeCode"),show("SchmiedeCodeFrei"))])]),*forge_timeout_feedback()]
def forge_test(i):
    return [setv("LernCodeAbbruch",0),*forge_test_value(v("GeistWahl"+str(i)))]
@native_routine("Alle falschen Antworten prüfen")
def check_wrong_options():
    # The answer checker must reject BOTH displayed distractors, not merely
    # the first one the child happens to choose. Preserve the chosen input.
    return [setv("GeistPruefwert",v("GeistAntwortZahl")),setv("GeistPruefOK",1),
        *[b.iff(b.neg(b.eq(v("GeistWahl"+str(i)),v("GeistSoll"))),[
            setv("GeistAntwortZahl",v("GeistWahl"+str(i))),setv("GeistProgramOK",-1),*forge_code("geist_pruefen"),
            b.iff(b.neg(eq("GeistProgramOK",0)),[setv("GeistPruefOK",0)])
        ]) for i in range(1,4)],
        setv("GeistAntwortZahl",v("GeistPruefwert")),setv("GeistProgramOK",b.minus(1,v("GeistPruefOK")))]
TEST_ANSWER="Antwort %s prüfen (Demo %b)"
def forge_test_body():
    return [setv("GeistAntwortZahl",b.arg("Antwort")),setv("GeistProgramOK",-1),*forge_code("geist_pruefen"),
        b.iff(b.eq(v("GeistAntwortZahl"),v("GeistSoll")),
            [b.iff(eq("GeistProgramOK",1),[setv("GeistTestRichtig",1),setv("GeistMeldung","Richtige Antwort erkannt.")],[setv("GeistTestRichtig",0),setv("GeistMeldung","Prüfprogramm erkennt die richtige Antwort nicht.")])],
            [*check_wrong_options(),b.iff(eq("GeistProgramOK",0),[setv("GeistTestFalsch",1),setv("GeistMeldung","Falsche Antwort erkannt.")],[setv("GeistTestFalsch",0),setv("GeistMeldung","Prüfprogramm akzeptiert eine falsche Antwort.")])]),
        b.iff(guardian_ready(),[setv("GeistMeldung","Geschafft! Setze deinen Geist ein.")]),
        *forge_timeout_feedback(),b.iff(b.neg(b.arg("Demo",True)),[b.send("render")])]
native_routines.append(b.procedure(TEST_ANSWER,forge_test_body(),24,24,params=(("Antwort",False),("Demo",True))))
def forge_test_value(value,demo=False):return [b.call(TEST_ANSWER,value,b.eq(1,1 if demo else 0))]
@native_routine("Fragegeist herstellen")
def forge_quiz():
    return [setv("LernCodeAbbruch",0),setv("GeistArt",3),setv("GeistA",0),setv("GeistB",0),setv("GeistTextfrage",""),setv("GeistTextloesung",""),
        setv("GeistTestRichtig",0),setv("GeistTestFalsch",0),setv("GeistProgramOK",-1),*forge_code("geist_textprogramm"),
        b.iff(quiz_valid(),[
            setv("Phase","GeistTextProbe"),setv("GeistAntwortZahl",b.join(v("GeistTextloesung"),"?")),
            *forge_code("geist_textpruefen"),
            b.iff(eq("GeistProgramOK",0),[setv("GeistTestFalsch",1),setv("GeistMeldung","Falsche Antwort erkannt. Teste die richtige.")],
                [setv("GeistMeldung","Dein Programm akzeptiert die falsche Antwort.")]),
            *show("GeistTextProbe")],
            [setv("GeistMeldung","Frage und kurze Antwort prüfen."),b.send("render")]),*forge_timeout_feedback()]
@native_routine("Textantwort testen")
def quiz_probe():
    return [setv("LernCodeAbbruch",0),b.new("sensing_askandwait",{"QUESTION":v("GeistTextfrage")}),setv("GeistAntwortZahl",b.rep("sensing_answer")),
        setv("GeistProgramOK",-1),*forge_code("geist_textpruefen"),
        b.iff(b.eq(v("GeistAntwortZahl"),v("GeistTextloesung")),
            [b.iff(eq("GeistProgramOK",1),[setv("GeistTestRichtig",1),setv("GeistMeldung","Richtige Antwort erkannt.")],
                 [setv("GeistTestRichtig",0),setv("GeistMeldung","Richtige Antwort nicht erkannt.")])],
            [b.iff(eq("GeistProgramOK",0),[setv("GeistTestFalsch",1),setv("GeistMeldung","Falsche Antwort erkannt.")],
                 [setv("GeistTestFalsch",0),setv("GeistMeldung","Falsche Antwort akzeptiert.")])]),
        b.iff(guardian_ready(),[setv("GeistMeldung","Geschafft! Deine Übungsfrage funktioniert.")]),*forge_timeout_feedback(),b.send("render")]
@native_routine("Vor Stationierung erneut prüfen")
def verify_guard():
    # The editor may have changed since the manual probe. Recheck the native
    # checker on the concrete stored puzzle, not a stale success indicator.
    return [setv("LernCodeAbbruch",0),*forge_test_value(v("GeistSoll"),demo=True),*forge_test_value(b.plus(v("GeistSoll"),1),demo=True),*forge_timeout_feedback()]
@native_routine("Eigene Lernstätte suchen")
def find_guard_place():
    return [setv("I",3),setv("Temp",0),b.repeat(N-2,[
        b.iff(guard_site_valid(b,lambda:v("I")),[setv("Temp",1)]),b.change("I",1)])]
def place_guard(index):
    return [b.iff(b.both(guardian_stationable(),guard_site_valid(b,index)),
        [b.replace("GeistArtAmOrt",index(),v("GeistArt")),b.replace("GeistAAmOrt",index(),v("GeistA")),b.replace("GeistBAmOrt",index(),v("GeistB")),
         # Retire an existing authored clone via its existing render lifecycle.
         b.iff(b.gt(item("GeistWerkAmOrt",index()),0),[b.replace("GeistWerkAmOrt",index(),0),b.send("render")]),
         b.iff(eq("WerkArt",1),[b.replace("GeistWerkAmOrt",index(),v("Spieler")),
             setv("WerkPlatz",index()),b.send("werk_stationieren")]),
         setv("WerkArt",0),setv("GeistTestRichtig",0),setv("GeistTestFalsch",0),*map_screen()],
        [setv("GeistMeldung","Wähle deinen Ort. Dein Geist bleibt dort."),b.send("render")])]
@native_routine("Wache entfernen")
def clear_guard():
    return [*[b.replace(n,v("Ziel"),0) for n in ("GeistArtAmOrt","GeistAAmOrt","GeistBAmOrt","GeistWerkAmOrt")]]
@native_routine("Tanzmuster reparieren")
def pattern_repair():
    return [setv("UngeistIst",v("GeistA")),b.repeat(3,[
        b.iff(eq("UngeistWahl",1),[b.change("UngeistIst",v("GeistB"))],
            [b.change("UngeistIst",b.minus(0,v("GeistB")))])]),
        b.iff(eq("UngeistIst",v("GeistSoll")),[setv("UngeistOK",1)])]
@native_routine("Ungeist-Programm testen")
def repair_run():
    # Real native operators execute against concrete test cases. The buttons
    # choose a bounded program variant; they do not simulate editing Scratch code.
    def threshold():return b.times(v("GeistA"),2)
    def candidate_good():return logic_solution(b)
    def candidate_small():return b.minus(threshold(),b.minus(v("GeistB"),1))
    def candidate_parity():return b.plus(threshold(),v("GeistB"))
    def either_rule(n):
        return b.either(b.gt(n(),threshold()),b.eq(b.rep("operator_mod",NUM1=n(),NUM2=2),b.minus(v("GeistB"),1)))
    def eval_rule(rule):
        return [setv("UngeistIst",0),*[b.iff(rule(n),[b.change("UngeistIst",1)]) for n in (candidate_good,candidate_small,candidate_parity)],
            b.iff(b.both(eq("UngeistIst",1),rule(candidate_good)),[setv("UngeistOK",1)])]
    return [setv("UngeistOK",0),b.iff(eq("GeistArt",PATTERN_KIND),pattern_repair(),[b.iff(eq("GeistArt",LOGIC_KIND),
        [b.iff(eq("UngeistWahl",1),eval_rule(lambda n:logic_rule(b,n)),eval_rule(either_rule))],
        [b.iff(eq("UngeistWahl",1),
            [setv("UngeistIst",b.plus(2,3)),
             b.iff(b.both(eq("GeistArt",1),b.eq(b.plus(v("GeistA"),v("GeistB")),v("GeistSoll"))),[setv("UngeistOK",1)])],
            [setv("UngeistIst",b.times(2,3)),
             b.iff(b.both(eq("GeistArt",2),b.eq(b.times(v("GeistA"),v("GeistB")),v("GeistSoll"))),[setv("UngeistOK",1)])])])])]
@native_routine("Ungeist-Reparatur beginnen")
def repair_begin():
    return [*guardian_question(),setv("UngeistWahl",2),
        b.iff(eq("GeistArt",2),[setv("UngeistWahl",1)]),*repair_run(),
        b.iff(eq("GeistArt",LOGIC_KIND),screen("Ungeist",scene="UngeistLogik"),[b.iff(eq("GeistArt",PATTERN_KIND),screen("Ungeist",scene="UngeistMuster"),screen("Ungeist",scene="UngeistRechnen"))])]
@native_routine("Schutzgeist herausfordern")
def guard_challenge():
    return [setv("GeistArt",item("GeistArtAmOrt",v("Ziel"))),setv("GeistA",item("GeistAAmOrt",v("Ziel"))),setv("GeistB",item("GeistBAmOrt",v("Ziel"))),
            b.iff(entgeistert(b,lambda:v("Ziel")),repair_begin(),[*guardian_question(),*screen("GeistDuell")])]
SETTLE="Ergebnis %b Erfolgsszene %s Fehlerszene %s"
def capture_target():
    return [setv("Richtig",1),
        b.iff(b.both(eq("Hotseat",0),b.gt(v("Ziel"),2)),[
            b.iff(eq("Spieler",2),[
                # Select once, on successful capture (never on retry).
                b.replace("ReparaturAufgabe",v("Ziel"),
                    item("ReparaturPool",b.plus(b.plus(b.times(b.minus(v("Ziel"),3),3),1),item("ReparaturNaechste",v("Ziel"))))),
                b.replace("ReparaturNaechste",v("Ziel"),b.rep("operator_mod",NUM1=b.plus(item("ReparaturNaechste",v("Ziel")),1),NUM2=3)),
                setv("WeltWandel","Entgeistert")],
                [b.iff(entgeistert(b,lambda:v("Ziel")),[setv("WeltWandel","Begeistert")],clear_guard())])],
            clear_guard()),
        b.replace("Besitz",v("Ziel"),v("Spieler")),b.replace("Ort",v("Spieler"),v("Ziel"))]

def settle_body():
    return [setv("Richtig",0),
        b.iff(b.arg("Erfolg",True),capture_target()),
        *scores(),setv("Phase","Feedback"),
        b.iff(eq("Richtig",1),show(b.arg("Erfolgsszene")),show(b.arg("Fehlerszene"))),
        b.iff(repeat_cheer(b),[b.send("jubel_test",wait=False)])]
native_routines.append(b.procedure(SETTLE,settle_body(),24,24,params=(("Erfolg",True),("Erfolgsszene",False),("Fehlerszene",False))))
def settle(ok,success,failure):return [b.call(SETTLE,ok,success,failure)]
def guard_answer(i):
    return settle(eq("GeistRichtig",i),"GeistErfolg","GeistAbwehr")
def learning_index():
    return b.plus(b.times(b.minus(v("Spieler"),1),len(TASKS)),v("Aufgabe"))
def learning_inc(name):
    return b.replace(name,learning_index(),b.plus(item(name,learning_index()),1))
def learning_check(success):
    return [b.iff(ishuman(b),[
        learning_inc("LernPruefungen"),
        *([learning_inc("LernErfolge"),b.iff(b.both(b.eq(item("LernPruefungen",learning_index()),1),b.eq(item("LernHilfen",learning_index()),0)),[learning_inc("LernSelbst")])] if success else [])])]
def learning_hint():
    return [b.iff(b.both(ishuman(b),eq("LernHilfeAktuell",0)),[setv("LernHilfeAktuell",1),learning_inc("LernHilfen")])]
ANSWER="Aufgabe auswerten %b Erfolg %s Fehler %s Versuch zählen %b"
def answer_body():
    return [b.iff(b.arg("Richtig",True),[
        *learning_check(True),
        b.iff(b.gt(item("GeistArtAmOrt",v("Ziel")),0),guard_challenge(),
              settle(b.eq(1,1),b.arg("Erfolg"),b.arg("Fehler")))],
        [b.iff(b.arg("Versuch zählen",True),learning_check(False)),
         *settle(b.eq(1,0),"GeistErfolg",b.arg("Fehler"))])]
native_routines.append(b.procedure(ANSWER,answer_body(),24,24,params=(("Richtig",True),("Erfolg",False),("Fehler",False),("Versuch zählen",True))))
def retry_or_resolve():
    # Multiple-choice feedback loop for people: the first failure shows the hint
    # and keeps the same task for the next visit; a later failure shows the
    # explicit resolution and lets the ordinary rotation continue. The failure
    # count is the existing learning statistic, not a second state model.
    # Repair tasks (VersuchIndex 0) never rotate and only get the scene choice.
    failures=b.minus(item("LernPruefungen",learning_index()),item("LernErfolge",learning_index()))
    count=lambda:item("Aufgabenzahl",v("BasisAufgabe"))
    return [setv("Fehlerbild","Falsch"),
        b.iff(b.both(ishuman(b),b.neg(b.eq(v("Antwort"),item("Loesung",v("Aufgabe"))))),[
            b.iff(b.gt(failures,0),[setv("Fehlerbild","Aufloesung")],[
                b.iff(b.gt(v("VersuchIndex"),0),[b.replace("Versuche",v("VersuchIndex"),
                    b.rep("operator_mod",NUM1=b.plus(item("Versuche",v("VersuchIndex")),b.minus(count(),1)),NUM2=count()))])])])]
def answer(ok=None,action_name=None,record=True):
    plain=ok is None and not action_name
    if ok is None:ok=b.eq(v("Antwort"),item("Loesung",v("Aufgabe")))
    success=action_name+" Erfolg" if action_name else "Richtig"
    failure=action_name+" Abbruch" if action_name else (v("Fehlerbild") if plain else "Falsch")
    return [*(retry_or_resolve() if plain else []),b.call(ANSWER,ok,success,failure,b.eq(1,1 if record else 0))]

@native_routine("Eigenen Stab für Lernaufgabe ausführen")
def staff_learning():
    return [setv("WerkArt",4),setv("WerkSeite",v("Spieler")),setv("ZauberEingabe",6),
        b.iff(eq("Aufgabe",21),[setv("ZauberEingabe",8)]),
        b.clear("Folge"),*werk_run(),setv("WerkArt",0),
        b.iff(b.both(eq("LernCodeAbbruch",0),staff_sequence_valid()),[
            # 21 is every SECOND watch change, not simply the next +2.
            # The child's generator supplies the sequence, the child chooses.
            b.iff(eq("Aufgabe",21),[*learning_hint(),setv("Hinweis",STAFF_HINTS[1])],
                answer(b.eq(1,1)))],
            [*learning_check(False),setv("Hinweis",STAFF_HINTS[0])])]
@native_routine("Logical prüfen",warp=True)
def logical_check():
    b.logical_list_id=LID["LogikReihe"]
    # Rule fields are public and drawn from the same authored clues as the
    # backdrop. No precomputed correct order is consulted at runtime.
    return [setv("LogikFehler",0),setv("LogikRegelNr",1),setv("LogikRegelIndex",item("LogikRegelOffset",v("Aufgabe"))),
        b.repeat(item("LogikRegelZahl",v("Aufgabe")),[
            setv("LogikOp",item("LogikRegelOp",v("LogikRegelIndex"))),
            setv("LogikA",item("LogikRegelA",v("LogikRegelIndex"))),
            setv("LogikB",item("LogikRegelB",v("LogikRegelIndex"))),
            b.iff(eq("LogikFehler",0),[
                *[b.iff(b.both(eq("LogikOp",op),b.neg(native_condition(b,("",op,lambda:v("LogikA"),lambda:v("LogikB"))))),
                    [setv("LogikFehler",v("LogikRegelNr"))]) for op in ("at","not_at","right","not_next","before","double")]]),
            b.change("LogikRegelNr",1),b.change("LogikRegelIndex",1)])]
def logical_select(i):
    return [b.iff(b.gt(v("LogikN"),i-1),[
        b.iff(eq("LogikAuswahl",0),[setv("LogikAuswahl",i)],[
            b.iff(b.neg(eq("LogikAuswahl",i)),[
                setv("LogikTausch",item("LogikReihe",i)),
                b.replace("LogikReihe",i,item("LogikReihe",v("LogikAuswahl"))),
                b.replace("LogikReihe",v("LogikAuswahl"),v("LogikTausch"))]),
            setv("LogikAuswahl",0),setv("LogikFehler",0)]),b.send("render")])]
@native_routine("Logical abschließen")
def logical_finish():
    return [*logical_check(),b.iff(eq("LogikFehler",0),answer(eq("LogikFehler",0),"Logical"),[*learning_check(False),setv("Hinweis",item("LogikHilfe",v("Aufgabe"))),b.send("render")])]
@native_routine("Logical-Hinweis geben")
def logical_hint():
    return [*learning_hint(),*logical_check(),b.iff(eq("LogikFehler",0),[setv("LogikFehler",5),setv("Hinweis","")],[setv("Hinweis",item("LogikHilfe",v("Aufgabe")))]),b.send("render")]
@native_routine("Antibald löst Logical")
def logical_opponent():
    # The same public rules are checked on independently shuffled candidates.
    # No Loesung access or precomputed answer. Difficulty limits attempts.
    return [*logical_check(),b.repeat(b.times(bot_strength(),4),[
        b.iff(b.gt(v("LogikFehler"),0),[
            setv("LogikBotI",v("LogikN")),
            b.repeat(b.minus(v("LogikN"),1),[
                setv("LogikBotJ",b.rand(1,v("LogikBotI"))),
                setv("LogikTausch",item("LogikReihe",v("LogikBotI"))),
                b.replace("LogikReihe",v("LogikBotI"),item("LogikReihe",v("LogikBotJ"))),
                b.replace("LogikReihe",v("LogikBotJ"),v("LogikTausch")),
                b.change("LogikBotI",-1)]),
            *logical_check()])]),*answer(eq("LogikFehler",0),"Logical")]

@native_routine("Spielende prüfen")
def decide_end():
    return [setv("Sieg",0),
        b.iff(b.eq(item("Besitz",2),1),[setv("Sieg",1)],[
            b.iff(b.eq(item("Besitz",1),2),[setv("Sieg",2)])])]
@native_routine("Spielende anzeigen")
def end_game():
    return [b.iff(eq("Hotseat",1),screen("Ende",scene=b.join("Ende ",v("Sieg"))),
            screen("Ende",scene=b.join("Ende Antibald ",v("Sieg"))))]
@native_routine("Nächsten Zug beginnen")
def next_turn():
    return [setv("GegnerAnzeige",0),*decide_end(),b.iff(b.gt(v("Sieg"),0),end_game(),[
        setv("Klick",0),setv("Spieler",b.minus(3,v("Spieler"))),b.change("Zug",1),setv("Wort",""),setv("Wortmeldung",""),
        b.iff(eq("Spieler",1),[b.change("Runde",1)]),
        b.iff(eq("Hotseat",1),screen("Uebergabe"),map_screen())])]
def gans_math(op,x):return ("rep",b.new("operator_mathop",{"NUM":x},{"OPERATOR":[op,None]}))
def gans_mod(x,n):return b.rep("operator_mod",NUM1=x,NUM2=n)
def feldbit(q,mask,index):
    return q.eq(q.rep("operator_mod",NUM1=("rep",q.new("operator_mathop",{"NUM":q.div(mask,q.item("GansBankBit",index))},{"OPERATOR":["floor",None]})),NUM2=2),1)

BURG_RUNE_ACTION = 400
BURG_RESET, BURG_HINT, BURG_RETREAT = 410, 411, 412
BURG_TOGGLE = "Rune %s und ihre Kreuznachbarn wenden"

def burg_toggle_body():
    # Compute the cross using row and column arithmetic in Scratch. The
    # Python bank is used only for starts and the bot's choice of presses.
    def distance(axis):
        return gans_math("abs",b.minus(axis(v("I")),axis(b.arg("Rune"))))
    def row(cell):return gans_math("floor",b.div(b.minus(cell,1),3))
    def col(cell):return gans_mod(b.minus(cell,1),3)
    return [setv("BurgLetzteRune",b.arg("Rune")),setv("BurgTipp",0),setv("I",1),
        b.repeat(9,[
            b.iff(b.lt(b.plus(distance(row),distance(col)),2),[
                b.iff(feldbit(b,v("BurgRunen"),v("I")),
                    [b.change("BurgRunen",b.minus(0,item("GansBankBit",v("I"))))],
                    [b.change("BurgRunen",item("GansBankBit",v("I")))])]),
            b.change("I",1)])]
native_routines.append(b.procedure(BURG_TOGGLE,burg_toggle_body(),24,24,params=(("Rune",False),),warp=True))

@native_routine("Runensiegel auf Anfang stellen")
def burg_reset():
    return [setv("BurgRunen",v("BurgStart")),setv("BurgLetzteRune",0),setv("BurgTipp",0)]

@native_routine("Geöffnetes Burgtor einnehmen")
def burg_check():
    return [b.iff(eq("BurgRunen",0),[
        *screen("Burgbruch",v("BurgSzene")),b.wait(.85),
        *capture_target(),*scores(),*next_turn()],[b.send("render")])]

@native_routine("Antibald versucht das Runensiegel")
def burg_bot():
    # Keep the former castle rotation: three attempts with a chance of
    # recognizing the task, then a blind guess on the fourth. In the seal,
    # this sets the click budget. All clicks still use the public board.
    attempt_slot=N+1  # red's existing attempt counter for Morgenfeder
    attempt=lambda:item("Versuche",attempt_slot)
    return [setv("BurgBotPlan",item("BurgLösungen",b.plus(v("BurgRunen"),1))),
        setv("BurgBotRest",0),setv("BurgBotFeld",1),
        b.repeat(9,[b.iff(feldbit(b,v("BurgBotPlan"),v("BurgBotFeld")),[b.change("BurgBotRest",1)]),b.change("BurgBotFeld",1)]),
        b.iff(b.both(b.gt(b.rand(1,3),1),
            b.either(b.eq(attempt(),3),b.neg(b.lt(b.rand(1,100),b.times(bot_strength(),30))))),
            [b.change("BurgBotRest",-1)]),
        b.replace("Versuche",attempt_slot,gans_mod(b.plus(attempt(),1),4)),
        setv("BurgBotFeld",1),b.wait(.45),
        b.repeat(9,[
            b.iff(b.both(b.gt(v("BurgBotRest"),0),feldbit(b,v("BurgBotPlan"),v("BurgBotFeld"))),[
                b.call(BURG_TOGGLE,v("BurgBotFeld")),b.change("BurgBotRest",-1),b.send("render"),b.wait(.24)]),
            b.change("BurgBotFeld",1)]),
        b.iff(eq("BurgRunen",0),burg_check(),[
            *settle(b.eq(1,0),"Burg Rückzug","Burg Rückzug"),b.wait(.85),*next_turn()])]

@native_routine("Runensiegel der gegnerischen Burg öffnen")
def burg_start():
    return [*travel(),setv("GegnerAnzeige",0),setv("Richtig",0),
        setv("BurgBankStufe",v("GegnerStufe")),
        b.iff(eq("Hotseat",1),[setv("BurgBankStufe",5),setv("BurgSzene",b.join("Runensiegel ",item("Namen",v("Ziel"))))],
            [setv("BurgSzene",b.join("Fluchwerk ",item("Namen",v("Ziel"))))]),
        setv("BurgStart",item("BurgMuster",b.plus(item("BurgBankStart",v("BurgBankStufe")),
            b.rand(0,b.minus(item("BurgBankAnzahl",v("BurgBankStufe")),1))))),
        *burg_reset(),*screen("Burgsiegel",v("BurgSzene")),
        b.iff(b.neg(ishuman(b)),burg_bot())]

def human_unowned_target():
    return [b.iff(b.lt(v("Ziel"),3),burg_start(),begin_task())]

@native_routine("Antibald führt Zielaktion aus")
def opponent_attack():
    return [b.iff(b.eq(item("Besitz",v("Ziel")),2),[setv("GegnerAnzeige",2),*move_owned()],[
            b.iff(b.lt(v("Ziel"),3),burg_start(),opponent_site_attack())])]

@native_routine("Antibald versucht eine Lernstätte")
def opponent_site_attack():
    return [setv("GegnerAnzeige",3),*begin_task(),b.wait(.35),b.iff(p("Logical"),logical_opponent(),[setv("Antwort",b.rand(1,3)),
            setv("GegnerKandidat",""),
            b.iff(b.lt(b.rand(1,100),b.times(bot_strength(),30)),[
                setv("GegnerKandidat",item("GegnerKandidaten",v("Aufgabe"))),
                *[b.iff(b.eq(item("Option"+str(i),v("Aufgabe")),v("GegnerKandidat")),[setv("Antwort",i)]) for i in range(1,4)] ]),
            *answer()]),b.iff(p("GeistDuell"),[
                b.wait(.6),setv("Antwort",b.rand(1,3)),setv("GegnerKandidat",-1),
                b.iff(b.lt(b.rand(1,100),b.times(bot_strength(),30)),[
                    b.iff(eq("GeistArt",LOGIC_KIND),[
                        *[b.iff(logic_rule(b,lambda i=i:v("GeistWahl"+str(i))),[setv("Antwort",i)]) for i in range(1,4)]
                    ],[
                        b.iff(eq("GeistArt",PATTERN_KIND),[setv("GegnerKandidat",pattern_solution(b))],[b.iff(eq("GeistArt",1),[setv("GegnerKandidat",b.plus(v("GeistA"),v("GeistB")))],[setv("GegnerKandidat",b.times(v("GeistA"),v("GeistB")))])]),
                        *[b.iff(b.eq(v("GeistWahl"+str(i)),v("GegnerKandidat")),[setv("Antwort",i)]) for i in range(1,4)]])]),
                *guard_answer(v("Antwort"))]),
            b.iff(eq("Richtig",1),[setv("GegnerAnzeige",4)],[setv("GegnerAnzeige",5)]),
            setv("Phase","Reise"),*show("Karte"),b.wait(.55),*next_turn()]
def encounter():
    return b.eq(v("Ziel"),item("Ort",b.minus(3,v("Spieler"))))
@native_routine("Duellschritt berechnen")
def duel_candidate():
    # Compute from an immutable start position; invalid steps stay in place.
    return [setv("DuellX",b.rep("operator_mod",NUM1=b.minus(v("DuellFeld"),1),NUM2=5)),
        setv("DuellY",("rep",b.new("operator_mathop",{"NUM":b.div(b.minus(v("DuellFeld"),1),5)},{"OPERATOR":["floor",None]}))),
        b.iff(eq("DuellRichtung",1),[b.change("DuellY",-1)]),
        b.iff(eq("DuellRichtung",2),[b.change("DuellX",1)]),
        b.iff(eq("DuellRichtung",3),[b.change("DuellY",1)]),
        b.iff(eq("DuellRichtung",4),[b.change("DuellX",-1)]),
        setv("DuellNeu",v("DuellFeld")),
        b.iff(b.both(b.both(b.gt(v("DuellX"),-1),b.lt(v("DuellX"),5)),b.both(b.gt(v("DuellY"),-1),b.lt(v("DuellY"),3))),[
            setv("DuellNeu",b.plus(b.plus(b.times(v("DuellY"),5),v("DuellX")),1)),
            b.iff(b.both(eq("DuellSchutz",0),b.has("DuellFluchFeld",v("DuellNeu"))),[setv("DuellNeu",v("DuellFeld"))])])]
def duel_plan_name(side):
    return "DuellPlanBlau" if side==1 else "DuellPlanRot"
def bot_spell_available():
    return b.either(spell_available(b,lambda:2,2),spell_available(b,lambda:2,3))
def bot_copy_plan():
    return [setv("DuellSchritt",0),b.repeat(DUEL_STEPS,[
        b.add("DuellPlanRot",item("DuellBank",b.plus(v("DuellBotStart"),v("DuellSchritt")))),
        b.change("DuellSchritt",1)])]
@native_routine("Antibald plant unabhängig")
def duel_bot_plan():
    # Only the public arena, role, level and own learned equipment. The human
    # plan has not been entered. Banks per arena: 1 leicht, 2/3 normal, 4/5 schwer
    # (Antibald verteidigt / greift an), 6-9 schwer mit eigenem Schild/Stab,
    # precomputed equilibrium banks in duellbanken.py.
    role=lambda:b.minus(v("DuellAngreifer"),1)
    return [b.clear("DuellPlanRot"),
        setv("DuellBankSchlüssel",b.plus(b.times(b.minus(v("DuellArena"),1),DUEL_BANKS_PER_ARENA),1)),
        b.iff(eq("GegnerStufe",2),[b.change("DuellBankSchlüssel",b.plus(1,role()))]),
        b.iff(b.gt(v("GegnerStufe"),2),[
            b.iff(bot_spell_available(),
                [b.change("DuellBankSchlüssel",b.plus(b.plus(5,b.times(role(),2)),b.minus(item("Ausgeruestet",2),2)))],
                [b.change("DuellBankSchlüssel",b.plus(3,role()))])]),
        setv("DuellBotWahl",b.rand(1,item("DuellBankAnzahl",v("DuellBankSchlüssel")))),
        setv("DuellBotStart",b.plus(item("DuellBankStart",v("DuellBankSchlüssel")),b.times(b.minus(v("DuellBotWahl"),1),DUEL_STEPS))),
        *bot_copy_plan()]
def muffin_rest(i):return item("MuffinDuellRest",i)
def muffin_slot(j):return item("MuffinDuellPortionen",j)
@native_routine("Muffinduell anzeigen")
def muffin_show():
    return [setv("OrtsduellStand",b.plus(b.times(v("DuellBlauPunkte"),10),v("DuellRotPunkte"))),
        setv("OrtsduellAnzeige",v("MuffinDuellAmZug")),
        b.iff(eq("MuffinDuellEnde",1),[setv("OrtsduellAnzeige",b.plus(2,v("DuellSieger")))]),
        b.iff(eq("Hotseat",0),[b.change("OrtsduellAnzeige",4)])]
@native_routine("Muffin-Nachschub ziehen")
def muffin_refill():
    # No hidden pre-shuffled deck; every draw uses Scratch random on the
    # remaining eligible physical slots (two equal portions count twice).
    j=lambda:v("MuffinDuellJ")
    slot=lambda:muffin_slot(j())
    return [setv("MuffinDuellMax",0),
        *[b.iff(b.gt(muffin_rest(i),v("MuffinDuellMax")),[setv("MuffinDuellMax",muffin_rest(i))]) for i in range(1,4)],
        setv("MuffinDuellAngebot",0),setv("MuffinDuellVorrat",0),setv("MuffinDuellJ",1),
        b.repeat(len(MUFFIN_PORTIONS),[
            b.iff(b.either(b.gt(slot(),v("MuffinDuellMax")),b.lt(slot(),b.minus(0,v("MuffinDuellMax")))),[
                b.replace("MuffinDuellPortionen",j(),0)]),
            b.iff(b.gt(slot(),0),[b.change("MuffinDuellAngebot",1)]),
            b.iff(b.lt(slot(),0),[b.change("MuffinDuellVorrat",1)]),b.change("MuffinDuellJ",1)]),
        b.repeat(2,[b.iff(b.both(b.lt(v("MuffinDuellAngebot"),2),b.gt(v("MuffinDuellVorrat"),0)),[
            setv("MuffinDuellZufall",b.rand(1,v("MuffinDuellVorrat"))),setv("MuffinDuellJ",1),
            b.repeat(len(MUFFIN_PORTIONS),[b.iff(b.lt(slot(),0),[
                b.change("MuffinDuellZufall",-1),
                b.iff(eq("MuffinDuellZufall",0),[b.replace("MuffinDuellPortionen",j(),b.minus(0,slot())),
                    b.change("MuffinDuellAngebot",1),b.change("MuffinDuellVorrat",-1)])]),
                b.change("MuffinDuellJ",1)])])])]
@native_routine("Muffinduell Ende prüfen")
def muffin_check_end():
    # Refill first. Only publish the terminal flag after computing the winner.
    return [b.iff(eq("MuffinDuellAngebot",0),[
        setv("MuffinDuellWahl",0),setv("DuellPlaner",1),
        setv("DuellSieger",b.minus(3,v("DuellAngreifer"))),
        b.iff(b.gt(v("DuellBlauPunkte"),v("DuellRotPunkte")),[setv("DuellSieger",1)]),
        b.iff(b.gt(v("DuellRotPunkte"),v("DuellBlauPunkte")),[setv("DuellSieger",2)]),
        setv("MuffinDuellEnde",1)],[setv("MuffinDuellEnde",0)])]
@native_routine("Muffinzug prüfen und ausführen",warp=True)
def muffin_move():
    # Sole rule authority for human taps and Antibald alike. Invalid taps
    # change nothing and cost nothing (no penalty moves).
    korb=lambda:v("MuffinDuellKorb")
    return [setv("MuffinDuellOK",0),
        b.iff(eq("MuffinDuellWahl",0),[setv("MuffinDuellMeldung","Wähle zuerst eine Portion.")],[
            setv("MuffinDuellPortion",muffin_slot(v("MuffinDuellWahl"))),
            b.iff(b.both(b.gt(v("MuffinDuellPortion"),0),b.both(b.gt(muffin_rest(korb()),0),b.neg(b.gt(v("MuffinDuellPortion"),muffin_rest(korb()))))),
                [setv("MuffinDuellOK",1)],[setv("MuffinDuellMeldung","Diese Portion passt nicht in diesen Korb.")])]),
        b.iff(eq("MuffinDuellOK",1),[
            b.replace("MuffinDuellRest",korb(),b.minus(muffin_rest(korb()),v("MuffinDuellPortion"))),
            b.replace("MuffinDuellPortionen",v("MuffinDuellWahl"),0),
            setv("MuffinDuellLetzter",b.plus(b.times(korb(),10),v("MuffinDuellPortion"))),
            b.iff(b.eq(muffin_rest(korb()),0),[b.replace("MuffinDuellBesitz",korb(),v("MuffinDuellAmZug")),
                b.iff(eq("MuffinDuellAmZug",1),[b.change("DuellBlauPunkte",1)],[b.change("DuellRotPunkte",1)])]),
            setv("MuffinDuellMeldung",""),setv("MuffinDuellWahl",0),
            *muffin_refill(),setv("MuffinDuellAmZug",b.minus(3,v("MuffinDuellAmZug"))),*muffin_check_end()]),
        *muffin_show(),b.iff(eq("MuffinDuellOK",1),[b.change("MuffinDuellZuege",1)])]
@native_routine("Antibald legt Muffins")
def muffin_bot():
    lookup=("rep",b.new("data_itemnumoflist",{"ITEM":v("MuffinDuellSchlüssel")},{"LIST":["MuffinBankSchlüssel",LID["MuffinBankSchlüssel"]]}))
    floor=lambda x:("rep",b.new("operator_mathop",{"NUM":x},{"OPERATOR":["floor",None]}))
    key=lambda x:setv("MuffinDuellSchlüssel",b.join(v("MuffinDuellSchlüssel"),x))
    mid=lambda:b.minus(b.plus(b.plus(muffin_rest(1),muffin_rest(2)),muffin_rest(3)),b.plus(v("MuffinDuellMin"),v("MuffinDuellMax")))
    def digit(slots):
        return [setv("MuffinDuellI",0),*[x for j in slots for x in [
            b.iff(b.gt(muffin_slot(j),0),[b.change("MuffinDuellI",1)]),
            b.iff(b.lt(muffin_slot(j),0),[b.change("MuffinDuellI",3)])]],key(v("MuffinDuellI"))]
    return [setv("MuffinDuellMin",muffin_rest(1)),
        *[b.iff(b.lt(muffin_rest(i),v("MuffinDuellMin")),[setv("MuffinDuellMin",muffin_rest(i))]) for i in (2,3)],
        setv("MuffinDuellSchlüssel",""),key(v("MuffinDuellMin")),key(mid()),key(v("MuffinDuellMax")),
        *[x for slots in ((1,),(2,),(3,),(4,5),(6,)) for x in digit(slots)],
        b.iff(eq("DuellAngreifer",1),[key(b.plus(3,b.minus(v("DuellBlauPunkte"),v("DuellRotPunkte"))))],
            [key(b.plus(3,b.minus(v("DuellRotPunkte"),v("DuellBlauPunkte"))))]),
        b.iff(b.eq(v("MuffinDuellAmZug"),v("DuellAngreifer")),[key(1)],[key(0)]),
        setv("MuffinDuellSchlüssel",b.plus(0,v("MuffinDuellSchlüssel"))),
        setv("MuffinDuellIndex",lookup),setv("MuffinDuellKorb",0),
        b.iff(b.gt(v("MuffinDuellIndex"),0),[
            setv("MuffinDuellI",b.plus(b.times(b.minus(v("MuffinDuellIndex"),1),3),bot_strength())),
            setv("MiniKandidaten",item("MuffinBankZug",item("MuffinBankVerweis",v("MuffinDuellI")))),
            setv("MuffinDuellPortion",item("MuffinBankCodes",("rep",b.new("data_itemnumoflist",
                {"ITEM":b.letter(b.rand(1,b.strlen(v("MiniKandidaten"))),v("MiniKandidaten"))},
                {"LIST":["GansBankAlphabet",LID["GansBankAlphabet"]]})))),
            setv("MuffinDuellI",floor(b.div(v("MuffinDuellPortion"),10))),
            setv("MuffinDuellPortion",b.rep("operator_mod",NUM1=v("MuffinDuellPortion"),NUM2=10)),
            *[b.iff(b.both(eq("MuffinDuellKorb",0),b.eq(muffin_rest(i),v("MuffinDuellI"))),[setv("MuffinDuellKorb",i)]) for i in range(1,4)]]),
        b.iff(eq("MuffinDuellKorb",0),[
            # Edited game data outside the bank: only a legal offered move.
            setv("MuffinDuellJ",1),b.repeat(len(MUFFIN_PORTIONS),[
                *[b.iff(b.both(eq("MuffinDuellKorb",0),b.both(b.gt(muffin_slot(v("MuffinDuellJ")),0),b.neg(b.gt(muffin_slot(v("MuffinDuellJ")),muffin_rest(i))))),
                    [setv("MuffinDuellKorb",i),setv("MuffinDuellPortion",muffin_slot(v("MuffinDuellJ")))]) for i in range(1,4)],
                b.change("MuffinDuellJ",1)])]),
        setv("MuffinDuellWahl",0),setv("MuffinDuellJ",1),b.repeat(len(MUFFIN_PORTIONS),[
            b.iff(b.both(eq("MuffinDuellWahl",0),b.eq(muffin_slot(v("MuffinDuellJ")),v("MuffinDuellPortion"))),[setv("MuffinDuellWahl",v("MuffinDuellJ"))]),
            b.change("MuffinDuellJ",1)]),
        *muffin_move()]
@native_routine("Muffinduell fortsetzen")
def muffin_continue():
    return [b.send("render"),b.until(b.either(eq("MuffinDuellEnde",1),b.either(eq("Hotseat",1),eq("MuffinDuellAmZug",1))),[
        b.wait(.8),*muffin_bot(),b.send("render")])]
@native_routine("Muffinduell eröffnen")
def muffin_start():
    return [setv("MengenBild",1),b.iff(b.gt(v("DuellVariante"),1),[setv("MengenBild",2)]),
        b.iff(b.gt(v("DuellVariante"),4),[setv("MengenBild",3)]),
        setv("MuffinDuellLage",b.rand(1,len(MUFFIN_LAYOUTS))),
        *[b.replace("MuffinDuellRest",i,b.minus(10,item("MuffinDuellLagen",b.plus(b.times(b.minus(v("MuffinDuellLage"),1),3),i)))) for i in range(1,4)],
        *[b.replace("MuffinDuellBesitz",i,0) for i in range(1,4)],
        *[b.replace("MuffinDuellPortionen",j,-n) for j,n in enumerate(MUFFIN_PORTIONS,1)],
        setv("MuffinDuellWahl",0),setv("MuffinDuellLetzter",0),setv("MuffinDuellMeldung",""),setv("MuffinDuellEnde",0),
        setv("MuffinDuellAmZug",v("DuellAngreifer")),setv("DuellPlaner",1),setv("MuffinDuellZuege",0),
        *muffin_refill(),*muffin_check_end(),*muffin_show(),
        b.iff(eq("DuellVariante",1),screen("MuffinDuell"),screen("MuffinDuell",b.join("MengenDuell ",v("DuellVariante")))),*muffin_continue()]
assert gansenduell.STATIONEN==((0,1),(4,1)) and (gansenduell.BREITE,gansenduell.HOEHE)==(5,3)
def gans_pos(side,axis):return item("GansDuellPos",b.plus(b.times(b.minus(side,1),2),axis))
def gans_letter(j,axis):return item("GansDuellBriefFelder",b.plus(b.times(b.minus(j,1),2),axis))
def gans_field(side):return b.plus(1,b.plus(gans_pos(side(),1),b.times(5,gans_pos(side(),2))))
def gans_lookup(name,value):return ("rep",b.new("data_itemnumoflist",{"ITEM":value},{"LIST":[name,LID[name]]}))
@native_routine("Gansenduell anzeigen")
def gans_show():
    return [setv("OrtsduellStand",b.plus(b.times(v("DuellBlauPunkte"),10),v("DuellRotPunkte"))),
        setv("OrtsduellAnzeige",v("GansDuellAmZug")),
        b.iff(eq("GansDuellEnde",1),[setv("OrtsduellAnzeige",b.plus(2,v("DuellSieger")))]),
        b.iff(eq("Hotseat",0),[b.change("OrtsduellAnzeige",4)]),
        setv("GansDuellRunden",gans_math("ceiling",b.div(v("GansDuellRest"),2)))]
@native_routine("Gansenduell Ende prüfen")
def gans_check_end():
    return [b.iff(b.either(b.lt(v("GansDuellRest"),1),b.either(b.gt(v("DuellBlauPunkte"),1),b.gt(v("DuellRotPunkte"),1))),[
        setv("DuellPlaner",1),setv("DuellSieger",b.minus(3,v("DuellAngreifer"))),
        b.iff(b.gt(v("DuellBlauPunkte"),v("DuellRotPunkte")),[setv("DuellSieger",1)]),
        b.iff(b.gt(v("DuellRotPunkte"),v("DuellBlauPunkte")),[setv("DuellSieger",2)]),
        setv("GansDuellEnde",1)])]
@native_routine("Gansen-Zwischenfeld ausführen",warp=True)
def gans_step_effect():
    # Only called after the entire straight path has been validated.
    side=lambda:v("GansDuellAmZug")
    zx=lambda:v("GansDuellZielX");zy=lambda:v("GansDuellZielY")
    at=lambda x,y:b.both(b.eq(zx(),x),b.eq(zy(),y))
    j=lambda:v("GansDuellJ")
    return [setv("GansDuellZielX",b.plus(gans_pos(side(),1),v("GansDuellDX"))),
        setv("GansDuellZielY",b.plus(gans_pos(side(),2),v("GansDuellDY"))),
        b.replace("GansDuellPos",b.minus(b.times(side(),2),1),zx()),b.replace("GansDuellPos",b.times(side(),2),zy()),
        setv("GansDuellTraegt",0),setv("GansDuellJ",1),b.repeat(3,[
            b.iff(b.eq(item("GansDuellBriefe",j()),side()),[setv("GansDuellTraegt",j())]),b.change("GansDuellJ",1)]),
        b.iff(eq("GansDuellTraegt",0),[setv("GansDuellJ",1),b.repeat(3,[
            b.iff(b.both(eq("GansDuellTraegt",0),b.both(b.eq(item("GansDuellBriefe",j()),0),
                at(gans_letter(j(),1),gans_letter(j(),2)))),[
                b.replace("GansDuellBriefe",j(),side()),setv("GansDuellTraegt",j())]),
            b.change("GansDuellJ",1)])]),
        b.iff(b.both(b.gt(v("GansDuellTraegt"),0),at(b.times(4,b.minus(side(),1)),1)),[
            b.replace("GansDuellBriefe",v("GansDuellTraegt"),b.plus(side(),2)),
            b.iff(eq("GansDuellAmZug",1),[b.change("DuellBlauPunkte",1)],[b.change("DuellRotPunkte",1)])])]
@native_routine("Gansenzug prüfen und ausführen",warp=True)
def gans_move():
    # Sole native rule authority for human and bot. Validate every
    # intermediate cell first; invalid taps never partially move a goose.
    side=lambda:v("GansDuellAmZug")
    other=lambda:b.minus(3,side())
    n=lambda:v("GansDuellZielFeld")
    zx=lambda:v("GansDuellZielX");zy=lambda:v("GansDuellZielY")
    dx=lambda:v("GansDuellDX");dy=lambda:v("GansDuellDY")
    at=lambda x,y:b.both(b.eq(zx(),x),b.eq(zy(),y))
    invalid=lambda:[setv("GansDuellOK",0)]
    return [setv("GansDuellOK",1),
        b.iff(b.either(b.either(b.lt(n(),1),b.gt(n(),15)),b.neg(b.eq(gans_mod(n(),1),0))),invalid()),
        setv("GansDuellDX",b.minus(gans_mod(b.minus(n(),1),5),gans_pos(side(),1))),
        setv("GansDuellDY",b.minus(gans_math("floor",b.div(b.minus(n(),1),5)),gans_pos(side(),2))),
        setv("GansDuellLaenge",b.plus(gans_math("abs",dx()),gans_math("abs",dy()))),
        b.iff(b.either(b.both(b.neg(b.eq(dx(),0)),b.neg(b.eq(dy(),0))),b.gt(v("GansDuellLaenge"),v("GansDuellWind"))),invalid()),
        b.iff(b.gt(dx(),0),[setv("GansDuellDX",1)],[b.iff(b.lt(dx(),0),[setv("GansDuellDX",-1)])]),
        b.iff(b.gt(dy(),0),[setv("GansDuellDY",1)],[b.iff(b.lt(dy(),0),[setv("GansDuellDY",-1)])]),
        setv("GansDuellZielX",gans_pos(side(),1)),setv("GansDuellZielY",gans_pos(side(),2)),
        b.iff(eq("GansDuellOK",1),[b.repeat(v("GansDuellLaenge"),[
            b.change("GansDuellZielX",dx()),b.change("GansDuellZielY",dy()),
            b.iff(b.either(b.either(b.lt(zx(),0),b.gt(zx(),4)),b.either(b.lt(zy(),0),b.gt(zy(),2))),invalid()),
            b.iff(at(b.times(4,b.minus(2,side())),1),invalid()),
            b.iff(at(gans_pos(other(),1),gans_pos(other(),2)),invalid()),
            *[b.iff(at(x,y),invalid()) for x,y in gansenduell.FELSEN]])]),
        b.iff(eq("GansDuellOK",0),[setv("GansDuellMeldung","Dort kann die Gans nicht hin.")],[
            b.repeat(v("GansDuellLaenge"),gans_step_effect()),
            setv("GansDuellLetzter",b.plus(b.times(side(),10),v("GansDuellLaenge"))),
            setv("GansDuellMeldung",""),b.change("GansDuellRest",-1),
            setv("GansDuellAmZug",other()),*gans_check_end(),
            # One fair public wind draw per pair of moves, never in advance.
            b.iff(b.both(eq("GansDuellEnde",0),b.eq(v("GansDuellAmZug"),v("DuellAngreifer"))),[setv("GansDuellWind",b.rand(2,3))])]),
        *gans_show()]
@native_routine("Antibald wählt einen Gansenflug",warp=True)
def gans_bot():
    # Canonical attacker=blue state. For a red attacker rotate 180 degrees,
    # exchange colours and letter indices 1/2. Hard uses the current round
    # and shared wind; easy masks only use physical state and wind.
    key=lambda x:setv("GansDuellSchlüssel",b.join(v("GansDuellSchlüssel"),x))
    norm=lambda:v("GansDuellNormSeite")
    w=lambda:b.minus(v("GansDuellWind"),2)
    j=lambda:v("GansDuellJ")
    bit=lambda:gans_mod(gans_math("floor",b.div(v("GansDuellMaske"),item("GansBankBit",j()))),2)
    digit=lambda idx:b.minus(gans_lookup("GansBankAlphabet",b.letter(idx,v("GansDuellBankZeile"))),1)
    return [setv("GansDuellSchlüssel","G"),setv("GansDuellNormSeite",1),
        b.iff(eq("DuellAngreifer",1),[
            *[key(item("GansDuellPos",i)) for i in range(1,5)],
            *[key(item("GansDuellBriefe",i)) for i in range(1,4)]],[
            setv("GansDuellNormSeite",0),
            *[key(b.minus(4 if i%2 else 2,item("GansDuellPos",i))) for i in (3,4,1,2)],
            *[key(item("GansBankSpiegel",b.plus(1,item("GansDuellBriefe",i)))) for i in (2,1,3)]]),
        setv("GansDuellBankPos",b.plus(b.letter(2,v("GansDuellSchlüssel")),b.times(5,b.letter(3,v("GansDuellSchlüssel"))))),
        setv("GansDuellBankPos",b.plus(b.times(v("GansDuellBankPos"),15),b.plus(b.letter(4,v("GansDuellSchlüssel")),b.times(5,b.letter(5,v("GansDuellSchlüssel")))))),
        *[setv("GansDuellBankPos",b.plus(b.times(v("GansDuellBankPos"),5),b.letter(i,v("GansDuellSchlüssel")))) for i in (6,7,8)],
        setv("GansDuellIndex",gans_lookup("GansBankSchlüssel",v("GansDuellBankPos"))),
        setv("GansDuellZielFeld",gans_field(lambda:2)),setv("GansDuellKandidat",0),
        b.iff(b.gt(v("GansDuellIndex"),0),[
            setv("GansDuellBankZeile",item("GansBankZug",item("GansBankVerweis",v("GansDuellIndex")))),
            b.iff(b.either(b.gt(v("GegnerStufe"),2),b.both(eq("GegnerStufe",2),b.eq(b.rand(1,2),2))),[
                setv("GansDuellBankPos",b.plus(gansenduell.MASKEN_BREITE+1,
                    b.plus(b.times(2,b.plus(b.times(2,b.minus(v("GansDuellRunden"),1)),w())),norm()))),
                setv("GansDuellKandidat",digit(v("GansDuellBankPos")))],[
                setv("GansDuellBankPos",b.plus(1,b.times(3,b.plus(b.times(norm(),2),w())))),
                setv("GansDuellMaske",0),b.repeat(3,[
                    setv("GansDuellMaske",b.plus(b.times(36,v("GansDuellMaske")),digit(v("GansDuellBankPos")))),
                    b.change("GansDuellBankPos",1)]),
                setv("GansDuellAnzahl",0),setv("GansDuellJ",1),
                b.repeat(15,[b.iff(b.eq(bit(),1),[b.change("GansDuellAnzahl",1)]),b.change("GansDuellJ",1)]),
                b.iff(b.gt(v("GansDuellAnzahl"),0),[
                    setv("GansDuellWahl",b.rand(1,v("GansDuellAnzahl"))),setv("GansDuellJ",1),
                    b.repeat(15,[b.iff(b.eq(bit(),1),[b.change("GansDuellWahl",-1),
                        b.iff(eq("GansDuellWahl",0),[setv("GansDuellKandidat",j())])]),b.change("GansDuellJ",1)])])]),
            b.iff(b.both(b.gt(v("GansDuellKandidat"),0),b.lt(v("GansDuellKandidat"),16)),[
                b.iff(eq("GansDuellNormSeite",0),[setv("GansDuellZielFeld",b.minus(16,v("GansDuellKandidat")))],[setv("GansDuellZielFeld",v("GansDuellKandidat"))])])]),
        *gans_move(),
        # Only edited data outside the generated legal bank can land here.
        # Passing remains a real legal action, so the bot cannot stall.
        b.iff(eq("GansDuellOK",0),[setv("GansDuellZielFeld",gans_field(lambda:2)),*gans_move()])]
@native_routine("Gansenduell fortsetzen")
def gans_continue():
    return [b.send("render"),b.until(b.either(eq("GansDuellEnde",1),b.either(eq("Hotseat",1),eq("GansDuellAmZug",1))),[
        b.wait(.8),*gans_bot(),b.send("render")])]
@native_routine("Gansenduell eröffnen")
def gans_start():
    return [setv("GansSpiegel",gans_mod(b.minus(v("DuellVariante"),1),2)),*[b.replace("GansDuellPos",i,n) for i,n in enumerate((0,1,4,1),1)],
        *[b.replace("GansDuellBriefe",j,0) for j in range(1,4)],
        setv("GansDuellRest",2*gansenduell.ZUEGE),setv("GansDuellWind",b.rand(2,3)),
        setv("GansDuellLetzter",0),setv("GansDuellMeldung",""),setv("GansDuellEnde",0),
        setv("GansDuellAmZug",v("DuellAngreifer")),setv("DuellPlaner",1),
        *gans_show(),*screen("GansenDuell",b.join("GansenDuell ",v("DuellVariante"))),*gans_continue()]
def mini_clickable(q):
    return q.both(phase(q,*MINI_PHASES),q.both(q.eq(q.v("MiniEnde"),0),
        q.either(q.eq(q.v("Hotseat"),1),q.eq(q.v("MiniAmZug"),1))))
@native_routine("Ortskampf anzeigen")
def mini_show():
    return [setv("OrtsduellStand",b.plus(b.times(v("DuellBlauPunkte"),10),v("DuellRotPunkte"))),
        setv("OrtsduellAnzeige",v("MiniAmZug")),
        b.iff(eq("MiniEnde",1),[setv("OrtsduellAnzeige",b.plus(2,v("DuellSieger")))]),
        b.iff(eq("Hotseat",0),[b.change("OrtsduellAnzeige",4)])]
@native_routine("Ortskampf auswerten")
def mini_end():
    return [setv("DuellPlaner",1),setv("DuellSieger",b.minus(3,v("DuellAngreifer"))),
        b.iff(b.gt(v("DuellBlauPunkte"),v("DuellRotPunkte")),[setv("DuellSieger",1)]),
        b.iff(b.gt(v("DuellRotPunkte"),v("DuellBlauPunkte")),[setv("DuellSieger",2)]),setv("MiniEnde",1)]
def mini_point(side,points=1):
    return [b.iff(b.eq(side,1),[b.change("DuellBlauPunkte",points() if callable(points) else points)],
            [b.change("DuellRotPunkte",points() if callable(points) else points)])]
def zahl_lage_item(i):
    return item("ZahlenLagen",b.plus(b.times(b.minus(v("ZahlLage"),1),3),i))
@native_routine("Zahlenrunde eröffnen")
def zahl_heat():
    return [setv("ZahlLage",b.plus(b.times(b.minus(v("DuellVariante"),1),2),b.rand(1,2))),
        setv("ZahlWert",zahl_lage_item(1)),setv("ZahlRest",ok.ZAHL_ZUEGE),
        b.iff(eq("DuellAngreifer",1),[setv("ZahlZielBlau",zahl_lage_item(2)),setv("ZahlZielRot",zahl_lage_item(3))],
             [setv("ZahlZielBlau",zahl_lage_item(3)),setv("ZahlZielRot",zahl_lage_item(2))])]
@native_routine("Wortbrücke: freie Nachbarfelder und Anschluss prüfen",warp=True)
def wort_probe():
    edge=lambda:v("MiniAktion")
    a=lambda:v("WortFeldA"); d=lambda:v("WortFeldB")
    occupied=lambda:b.plus(v("WortAngriff"),v("WortAbwehr"))
    return [setv("MiniOK",0),b.iff(b.both(b.gt(edge(),0),b.lt(edge(),23)),[
        setv("WortFeldA",item("WortKantenA",edge())),setv("WortFeldB",item("WortKantenB",edge())),
        b.iff(b.both(b.eq(item("WortGueltig",b.plus(b.times(b.minus(v("WortLayout"),1),22),edge())),1),
            b.both(b.neg(feldbit(b,occupied(),a())),b.neg(feldbit(b,occupied(),d())))),[
            b.iff(b.eq(v("MiniAmZug"),v("DuellAngreifer")),[
                setv("WortMaske",v("WortAngriff")),setv("MiniOK",item("WortRandA",edge()))],[
                setv("WortMaske",v("WortAbwehr")),setv("MiniOK",item("WortRandD",edge()))]),
            setv("WortKontaktNr",1),b.repeat(6,[
                setv("WortNachbar",item("WortKontakt",b.plus(b.times(b.minus(edge(),1),6),v("WortKontaktNr")))),
                b.iff(b.gt(v("WortNachbar"),0),[
                    b.iff(feldbit(b,v("WortMaske"),v("WortNachbar")),[setv("MiniOK",1)])]),
                b.change("WortKontaktNr",1)])])])]
@native_routine("Wortbrücke: freie Züge zählen",warp=True)
def wort_count():
    return [setv("WortFrei",0),setv("MiniAktion",1),b.repeat(22,[
        *wort_probe(),b.iff(eq("MiniOK",1),[b.change("WortFrei",1)]),b.change("MiniAktion",1)])]
@native_routine("Wortbrücke eröffnen")
def wort_heat():
    return [setv("WortLayout",b.plus(b.times(b.minus(v("DuellVariante"),1),2),b.rand(1,2))),
        setv("WortAngriff",0),setv("WortAbwehr",0),setv("WortWahl",0),*wort_count()]
@native_routine("Neue Zahlen- oder Wortrunde")
def mini_heat():
    return [setv("MiniAmZug",v("DuellAngreifer")),setv("MiniMeldung",0),
        b.iff(eq("DuellArt",ok.ZAHL),zahl_heat(),wort_heat()),*mini_show()]
@native_routine("Rundenpunkt vergeben")
def mini_award():
    return [*mini_point(v("MiniGewinner")),setv("MiniMeldung",b.plus(5,v("MiniGewinner"))),
        b.change("MiniRunde",-1),
        b.iff(b.either(b.lt(v("MiniRunde"),1),b.either(b.gt(v("DuellBlauPunkte"),1),b.gt(v("DuellRotPunkte"),1))),[
            *mini_end(),*mini_show()],
            [*mini_show(),b.send("render"),b.wait(.8),*mini_heat()])]
@native_routine("Zahlenzug prüfen und ausführen")
def zahl_move():
    x=lambda:v("ZahlWert");n=lambda:v("ZahlNeu")
    da=lambda:gans_math("abs",b.minus(n(),v("ZahlZielBlau")))
    dr=lambda:gans_math("abs",b.minus(n(),v("ZahlZielRot")))
    return [setv("MiniOK",1),setv("ZahlNeu",0),
        *[b.iff(eq("MiniAktion",i),[setv("ZahlNeu",f())]) for i,f in enumerate(
            (lambda:b.plus(x(),1),lambda:b.minus(x(),1),lambda:b.plus(x(),3),lambda:b.times(x(),2),
             lambda:b.div(x(),2)),1)],
        b.iff(b.either(b.either(b.lt(n(),1),b.gt(n(),30)),b.either(b.eq(n(),x()),b.neg(b.eq(gans_mod(n(),1),0)))),[setv("MiniOK",0)]),
        b.iff(eq("MiniOK",0),[setv("MiniMeldung",1)],[
            setv("ZahlWert",n()),setv("MiniLetzter",v("MiniAktion")),setv("MiniMeldung",0),
            b.change("ZahlRest",-1),setv("MiniGewinner",0),
            b.iff(b.either(b.both(eq("MiniAmZug",1),b.eq(n(),v("ZahlZielBlau"))),
                           b.both(eq("MiniAmZug",2),b.eq(n(),v("ZahlZielRot")))),[setv("MiniGewinner",v("MiniAmZug"))]),
            b.iff(b.both(eq("MiniGewinner",0),eq("ZahlRest",0)),[
                setv("MiniGewinner",b.minus(3,v("DuellAngreifer"))),
                b.iff(b.lt(da(),dr()),[setv("MiniGewinner",1)]),
                b.iff(b.gt(da(),dr()),[setv("MiniGewinner",2)])]),
            b.iff(b.gt(v("MiniGewinner"),0),mini_award(),[
                setv("MiniAmZug",b.minus(3,v("MiniAmZug"))),*mini_show()]),b.change("MiniZuege",1)])]
@native_routine("Wortbrücke: Runen zählen",warp=True)
def wort_score():
    def count(mask):return b.plus(b.plus(feldbit(b,v(mask),3),feldbit(b,v(mask),8)),feldbit(b,v(mask),13))
    return [b.iff(eq("DuellAngreifer",1),[
        setv("DuellBlauPunkte",count("WortAngriff")),setv("DuellRotPunkte",count("WortAbwehr"))],[
        setv("DuellRotPunkte",count("WortAngriff")),setv("DuellBlauPunkte",count("WortAbwehr"))])]
@native_routine("Wortbrücke: Wort bilden und beide Felder sichern")
def wort_move():
    return [*wort_probe(),b.iff(eq("MiniOK",0),[setv("MiniMeldung",3)],[
        setv("WortWahl",0),setv("MiniMeldung",0),setv("MiniLetzter",v("MiniAktion")),
        b.iff(b.eq(v("MiniAmZug"),v("DuellAngreifer")),[
            b.change("WortAngriff",item("WortKantenMasken",v("MiniAktion")))],[
            b.change("WortAbwehr",item("WortKantenMasken",v("MiniAktion")))]),
        *wort_score(),
        b.iff(b.either(b.gt(v("DuellBlauPunkte"),1),b.gt(v("DuellRotPunkte"),1)),mini_end(),[
            setv("MiniAmZug",b.minus(3,v("MiniAmZug"))),*wort_count(),
            b.iff(eq("WortFrei",0),[
                setv("MiniAmZug",b.minus(3,v("MiniAmZug"))),*wort_count(),
                b.iff(eq("WortFrei",0),mini_end())])]),
        setv("MiniOK",1),*mini_show(),b.change("MiniZuege",1)])]
@native_routine("Wortbrücke: Feld wählen")
def wort_tap():
    i=lambda:v("MiniAktion")
    return [b.iff(feldbit(b,b.plus(v("WortAngriff"),v("WortAbwehr")),i()),[setv("MiniMeldung",4)],[
        b.iff(eq("WortWahl",0),[setv("WortWahl",i()),setv("MiniMeldung",0)],[
            b.iff(b.eq(v("WortWahl"),i()),[setv("WortWahl",0),setv("MiniMeldung",0)],[
                setv("MiniAktion",item("WortPaarZuKante",b.plus(b.times(b.minus(v("WortWahl"),1),15),i()))),
                *wort_move()])])])]
def natur_feld(index):
    return b.both(b.eq(feldbit(b,v("NaturSonne"),index()),v("NaturSaat")),
        b.both(b.neg(feldbit(b,v("NaturBlau"),index())),b.neg(feldbit(b,v("NaturRot"),index()))))
@native_routine("Passende freie Beete zählen")
def natur_count():
    return [setv("NaturFrei",0),setv("MiniJ",1),b.repeat(9,[
        b.iff(natur_feld(lambda:v("MiniJ")),[b.change("NaturFrei",1)]),b.change("MiniJ",1)])]
@native_routine("Garten eröffnen")
def natur_start():
    return [setv("NaturSonne",item("NaturLagen",v("DuellVariante"))),
        setv("NaturBlau",0),setv("NaturRot",0),setv("NaturSaat",b.rand(0,1)),*natur_count(),*mini_show()]
@native_routine("Beet prüfen und bepflanzen")
def natur_move():
    i=lambda:v("MiniAktion")
    def plant(mask):
        return [setv("MiniPunkte",1),setv("MiniJ",1),b.repeat(4,[
            setv("NaturNachbar",item("NaturNachbarn",b.plus(b.times(b.minus(i(),1),4),v("MiniJ")))),
            b.iff(b.gt(v("NaturNachbar"),0),[
                b.iff(feldbit(b,v(mask),v("NaturNachbar")),[b.change("MiniPunkte",1)])]),
            b.change("MiniJ",1)]),b.change(mask,item("GansBankBit",i()))]
    return [setv("MiniOK",0),
        b.iff(eq("MiniAktion",10),[b.iff(eq("NaturFrei",0),[setv("MiniOK",1)])],[
            b.iff(b.both(b.gt(i(),0),b.lt(i(),10)),[b.iff(natur_feld(i),[setv("MiniOK",1)])])]),
        b.iff(eq("MiniOK",0),[setv("MiniMeldung",5)],[
            setv("MiniMeldung",0),setv("MiniLetzter",i()),
            b.iff(b.lt(i(),10),[
                b.iff(eq("MiniAmZug",1),plant("NaturBlau"),plant("NaturRot")),
                *mini_point(v("MiniAmZug"),lambda:v("MiniPunkte"))]),
            setv("MiniAmZug",b.minus(3,v("MiniAmZug"))),
            b.iff(b.eq(v("MiniAmZug"),v("DuellAngreifer")),[
                b.change("MiniRunde",-1),b.iff(eq("MiniRunde",0),mini_end(),[setv("NaturSaat",b.rand(0,1))])]),
            *natur_count(),*mini_show(),b.change("MiniZuege",1)])]
def natur_key(a,d):
    # Numeric key matches the compact reference bank; attacker-normalized.
    x=b.plus(b.times(b.minus(v("DuellVariante"),1),512),a)
    x=b.plus(b.times(x,512),d)
    x=b.plus(b.times(x,3),b.minus(v("MiniRunde"),1))
    x=b.plus(b.times(x,2),v("NaturSaat"))
    return b.plus(b.times(x,2),b.neg(b.eq(v("MiniAmZug"),v("DuellAngreifer"))))
@native_routine("Wortbrücke: öffentliche Kandidaten sammeln",warp=True)
def wort_candidates():
    return [setv("MiniKandidaten",""),setv("MiniGewinner",-1),setv("MiniAktion",1),
        b.repeat(22,[*wort_probe(),b.iff(eq("MiniOK",1),[
            setv("MiniPunkte",0),b.iff(eq("MiniSchwer",0),[setv("MiniPunkte",item("WortRunenProKante",v("MiniAktion")))]),
            b.iff(b.gt(v("MiniPunkte"),v("MiniGewinner")),[setv("MiniGewinner",v("MiniPunkte")),setv("MiniKandidaten","")]),
            b.iff(b.eq(v("MiniPunkte"),v("MiniGewinner")),[setv("MiniKandidaten",b.join(v("MiniKandidaten"),item("GansBankAlphabet",b.plus(v("MiniAktion"),1))))])]),
            b.change("MiniAktion",1)])]
@native_routine("Antibald wählt Ortskampfzug")
def mini_bot():
    def row(easy,hard):
        def index(n):return item(n+"Ref",v("MiniBankIndex")) if n.startswith(("Zahlen","Natur")) else v("MiniBankIndex")
        return [b.iff(eq("MiniSchwer",1),[setv("MiniKandidaten",item(hard,index(hard)))],[setv("MiniKandidaten",item(easy,index(easy)))])]
    return [setv("MiniSchwer",0),
        b.iff(b.either(b.gt(v("GegnerStufe"),2),b.both(eq("GegnerStufe",2),b.eq(b.rand(1,2),2))),[setv("MiniSchwer",1)]),
        setv("MiniBankIndex",0),setv("MiniKandidaten",""),
        b.iff(eq("DuellArt",ok.ZAHL),[
            setv("MiniBankIndex",b.plus(b.times(b.minus(v("ZahlLage"),1),120),b.plus(b.times(b.minus(v("ZahlRest"),1),30),v("ZahlWert")))),
            *row("ZahlenLeicht","ZahlenSchwer")],[
            b.iff(eq("DuellArt",ok.WORT),[
                setv("MiniBankIndex",gans_lookup("WortBankSchlüssel",b.plus(b.times(
                    b.plus(b.times(b.plus(b.times(b.minus(v("WortLayout"),1),32768),v("WortAngriff")),32768),v("WortAbwehr")),2),
                    b.neg(b.eq(v("MiniAmZug"),v("DuellAngreifer")))))),
                b.iff(b.both(eq("MiniSchwer",1),b.gt(v("MiniBankIndex"),0)),[setv("MiniKandidaten",item("WortSchwer",v("MiniBankIndex")))],wort_candidates())],[
                b.iff(eq("DuellAngreifer",1),[setv("MiniBankIndex",gans_lookup("NaturBankSchlüssel",natur_key(v("NaturBlau"),v("NaturRot"))))],
                     [setv("MiniBankIndex",gans_lookup("NaturBankSchlüssel",natur_key(v("NaturRot"),v("NaturBlau"))))]),
                *row("NaturLeicht","NaturSchwer")])]),
        setv("MiniAktion",0),
        b.iff(b.gt(b.strlen(v("MiniKandidaten")),0),[
            setv("MiniAktion",b.minus(gans_lookup("GansBankAlphabet",b.letter(b.rand(1,b.strlen(v("MiniKandidaten"))),v("MiniKandidaten"))),1))]),
        *mini_apply(),
        # Outside the generated policy bank (edited data), use the first legal action.
        b.iff(eq("MiniOK",0),[
            b.iff(eq("DuellArt",ok.WORT),[
                setv("MiniAktion",1),*wort_probe(),
                b.until(b.either(eq("MiniOK",1),b.gt(v("MiniAktion"),22)),[
                    b.change("MiniAktion",1),*wort_probe()]),
                b.iff(eq("MiniOK",1),wort_move(),[*mini_end(),*mini_show()])],[
                b.iff(eq("DuellArt",ok.ZAHL),[setv("MiniAktion",1),b.iff(eq("ZahlWert",30),[setv("MiniAktion",2)])],[
                    setv("MiniAktion",0),setv("MiniJ",1),b.repeat(9,[
                        b.iff(b.both(eq("MiniAktion",0),natur_feld(lambda:v("MiniJ"))),[setv("MiniAktion",v("MiniJ"))]),b.change("MiniJ",1)]),
                    b.iff(eq("MiniAktion",0),[setv("MiniAktion",10)])]),*mini_apply()])])]
@native_routine("Ortskampfzug ausführen")
def mini_apply():
    return [b.iff(eq("DuellArt",ok.ZAHL),zahl_move(),[b.iff(eq("DuellArt",ok.WORT),wort_move(),natur_move())])]
@native_routine("Ortskampf fortsetzen")
def mini_continue():
    return [b.send("render"),b.until(b.either(eq("MiniEnde",1),b.either(eq("Hotseat",1),eq("MiniAmZug",1))),[
        b.wait(.7),*mini_bot(),b.send("render")])]
@native_routine("Neuen Ortskampf eröffnen")
def mini_start():
    return [setv("MiniAmZug",v("DuellAngreifer")),setv("MiniRunde",3),setv("MiniEnde",0),
        setv("MiniMeldung",0),setv("MiniZuege",0),setv("MiniLetzter",0),setv("DuellPlaner",1),
        b.iff(eq("DuellArt",ok.NATUR),[*natur_start(),*screen("NaturDuell",b.join("NaturDuell ",v("DuellVariante")))],[
            *mini_heat(),b.iff(eq("DuellArt",ok.ZAHL),screen("ZahlenDuell",b.join("ZahlenDuell ",v("DuellVariante"))),
                screen("WortDuell",b.join("Wortbrücke ",v("WortLayout"))))]),*mini_continue()]
@native_routine("Begegnungsduell eröffnen")
def duel_start():
    return [setv("GegnerAnzeige",0),setv("DuellAktiv",1),setv("DuellAngreifer",v("Spieler")),setv("DuellSieger",0),
        setv("DuellSchritt",0),setv("DuellBlauPunkte",0),setv("DuellRotPunkte",0),setv("DuellZauberWahl",0),setv("DuellPlanZauber",0),
        *[b.replace("DuellMagieGenutzt",side,0) for side in (1,2)],
        b.clear("DuellPlanBlau"),b.clear("DuellPlanRot"),
        b.replace("DuellOrt",1,DUEL_START[0]),b.replace("DuellOrt",2,DUEL_START[1]),
        b.replace("DuellVorschlag",1,DUEL_START[0]),b.replace("DuellVorschlag",2,DUEL_START[1]),
        *[b.replace("DuellRunen",i,0) for i in range(1,4)],
        setv("DuellArt",item("DuellOrtArt",v("Ziel"))),setv("DuellVariante",item("DuellOrtVariante",v("Ziel"))),
        b.iff(eq("DuellArt",ok.MENGE),muffin_start(),[b.iff(eq("DuellArt",ok.WIND),gans_start(),[
        b.iff(b.gt(v("DuellArt"),ok.WIND),mini_start(),[
        # Only the two castle sites retain the native Bann-Duell.
        setv("DuellArena",item("DuellOrtArena",v("Ziel"))),
        *[b.replace("DuellFluchFeld",i,item("DuellArenaFlüche",b.plus(b.times(b.minus(v("DuellArena"),1),MAX_FLUECHE),i))) for i in range(1,MAX_FLUECHE+1)],
        b.iff(eq("Hotseat",1),[setv("DuellPlaner",v("Spieler"))],[setv("DuellPlaner",1),*duel_bot_plan()]),
        setv("DuellSchritt",0),*screen("DuellPlan")])])])]
def duel_edit(direction):
    def append(side):
        plan=duel_plan_name(side)
        return [b.iff(b.lt(b.length(plan),DUEL_STEPS),[
            setv("DuellBefehl",direction),
            *[b.iff(b.both(b.lt(direction,5),
                    b.both(eq("DuellZauberWahl",kind),b.both(eq("DuellPlanZauber",0),
                        spell_available(b,lambda:side,kind)))),[
                setv("DuellBefehl",direction+offset),setv("DuellPlanZauber",1)])
              for kind,offset in ((2,5),(3,9))],
            b.add(plan,v("DuellBefehl")),setv("DuellZauberWahl",0)])]
    return [b.iff(eq("DuellPlaner",1),append(1),append(2)),b.send("render")]
@native_routine("Eigenes Duellprogramm übernehmen")
def duel_code_run():
    # A finite draft transaction. The learner may write a forever loop;
    # the shared stage must never wait indefinitely for that program.
    def code():return item("DuellEntwurf",v("I"))
    def valid_code():return b.either(b.both(b.both(b.gt(code(),0),b.lt(code(),14)),b.eq(code(),b.rep("operator_round",NUM=code()))),
        b.both(bow_valid(b,code),b.both(b.gt(v("I"),1),b.eq(item("DuellEntwurf",b.minus(v("I"),1)),5))))
    def copy_plan(side):
        plan=duel_plan_name(side)
        return [b.clear(plan),setv("I",1),b.repeat(b.length("DuellEntwurf"),[b.add(plan,code()),b.change("I",1)])]
    checks=[b.iff(b.neg(valid_code()),[setv("DuellCodeMeldung","Unbekannter Befehl.")],[
        b.iff(b.gt(code(),5),[
            b.change("DuellCodeZauber",1),
            b.iff(b.neg(b.both(eq("DuellCodeZauber",1),
                b.either(b.both(b.lt(code(),10),spell_available(b,lambda:v("DuellPlaner"),2)),
                         b.both(b.gt(code(),9),spell_available(b,lambda:v("DuellPlaner"),3))))),
                [setv("DuellCodeMeldung","Nur ein verfügbarer Zauber.")])])]),b.change("I",1)]
    return [b.clear("DuellEntwurf"),setv("DuellCodeFertig",0),setv("DuellCodeZauber",0),
        setv("DuellCodeMeldung","Programm läuft ..."),b.send("render"),b.send("duell_code_run",wait=False),
        b.repeat(30,[b.iff(eq("DuellCodeFertig",0),[b.wait(.1)])]),b.send("duell_code_stop"),
        setv("DuellCodeMeldung",""),
        b.iff(eq("DuellCodeFertig",0),[setv("DuellCodeMeldung","Programm nicht beendet.")],[
            b.iff(b.both(b.gt(b.length("DuellEntwurf"),0),b.lt(b.length("DuellEntwurf"),DUEL_STEPS+1)),
                [setv("I",1),b.repeat(b.length("DuellEntwurf"),checks)],
                [setv("DuellCodeMeldung","Bitte 1 bis 5 Befehle.")])]),
        b.iff(eq("DuellCodeMeldung",""),[
            b.iff(eq("DuellPlaner",1),copy_plan(1),copy_plan(2)),
            setv("DuellPlanZauber",v("DuellCodeZauber")),setv("DuellZauberWahl",0),
            b.clear("DuellEntwurf"),setv("DuellCodeFertig",0),setv("DuellCodeZauber",0),*screen("DuellPlan")],[
            b.clear("DuellEntwurf"),setv("DuellCodeFertig",0),setv("DuellCodeZauber",0),setv("Klick",0),b.send("render")])]
def duel_undo():
    def remove(side):
        plan=duel_plan_name(side)
        return [b.iff(b.gt(b.length(plan),0),[
            b.iff(b.gt(item(plan,b.length(plan)),5),[setv("DuellPlanZauber",0)]),
            b.new("data_deleteoflist",{"INDEX":b.length(plan)},{"LIST":[plan,LID[plan]]})])]
    return [setv("DuellZauberWahl",0),b.iff(eq("DuellPlaner",1),remove(1),remove(2)),b.send("render")]
@native_routine("Runen sichern")
def duel_collect():
    return [*[b.iff(b.eq(item("DuellRunen",i),0),[
        b.iff(b.eq(item("DuellOrt",1),cell),[b.replace("DuellRunen",i,1),b.change("DuellBlauPunkte",1)]),
        b.iff(b.eq(item("DuellOrt",2),cell),[b.replace("DuellRunen",i,2),b.change("DuellRotPunkte",1)])])
        for i,cell in enumerate(DUEL_RUNES,1)],
        # Physical arrival has priority. Simultaneous remote claims cancel.
        *[b.iff(b.both(b.eq(item("DuellRunen",i),0),
            b.neg(b.eq(item("DuellZauberZiel",1),item("DuellZauberZiel",2)))),[
            b.iff(b.eq(item("DuellZauberZiel",1),cell),[b.replace("DuellRunen",i,1),b.change("DuellBlauPunkte",1)]),
            b.iff(b.eq(item("DuellZauberZiel",2),cell),[b.replace("DuellRunen",i,2),b.change("DuellRotPunkte",1)])])
          for i,cell in enumerate(DUEL_RUNES,1)]]
def authored_staff_cast(side):
    return [b.iff(b.eq(item("EigenerStab",side),1),[
        setv("WerkArt",4),setv("WerkSeite",side),setv("ZauberEingabe",v("DuellFeld")),
        b.clear("Folge"),*werk_run(),setv("WerkArt",0),
        b.iff(b.neg(staff_sequence_valid()),[setv("DuellRichtung",5)])])]
def spell_step(side):
    # The stage validates the actual learned gear and once-per-duel
    # allowance independently of every edited learning script and plan button.
    result=[setv("DuellBefehl",v("DuellRichtung")),setv("DuellSchutz",0),b.replace("DuellZauberZiel",side,0)]
    for kind,lo,hi,offset in ((2,6,9,5),(3,10,13,9)):
        result.append(b.iff(b.both(b.gt(v("DuellBefehl"),lo-1),b.lt(v("DuellBefehl"),hi+1)),[
            b.iff(b.both(b.eq(item("DuellMagieGenutzt",side),0),spell_available(b,lambda:side,kind)),[
                b.replace("DuellMagieGenutzt",side,1),
                setv("DuellRichtung",b.minus(v("DuellBefehl"),offset)),setv("DuellSchutz",1 if kind==2 else 0),
                 *([b.iff(b.eq(item("EigenerSchild",side),1),[
                     # Determine the actual unblocked destination first. The
                     # authored rule receives 2 for a curse, otherwise 0.
                     *duel_candidate(),setv("ZauberEingabe",0),
                     b.iff(b.has("DuellFluchFeld",v("DuellNeu")),[setv("ZauberEingabe",2)]),
                     setv("DuellSchutz",0),setv("WerkSeite",side),setv("WerkArt",2),
                     setv("ZauberAntwort",-1),*werk_run(),
                     b.iff(b.both(eq("LernCodeAbbruch",0),b.both(eq("ZauberEingabe",2),eq("ZauberAntwort",1))),[setv("DuellSchutz",1)]),
                     setv("WerkArt",0)])] if kind==2 else authored_staff_cast(side))],
                [setv("DuellRichtung",5)])]))
    ordinary=[*result[3:],*duel_candidate(),
        b.iff(b.both(b.gt(v("DuellBefehl"),9),b.both(b.lt(v("DuellBefehl"),14),b.lt(v("DuellRichtung"),5))),[
            b.replace("DuellZauberZiel",side,v("DuellNeu")),setv("DuellNeu",v("DuellFeld"))])]
    code=lambda:v("DuellBefehl")
    bow=[setv("DuellNeu",v("DuellFeld")),
        b.iff(b.both(bow_valid(b,code),
              b.both(b.both(b.gt(v("DuellSchritt"),1),b.eq(item(duel_plan_name(side),b.minus(v("DuellSchritt"),1)),5)),
                     b.both(b.eq(item("DuellMagieGenutzt",side),0),spell_available(b,lambda:side,3)))),[
            b.replace("DuellMagieGenutzt",side,1),
            setv("DuellRichtung",bow_first(b,code)),*authored_staff_cast(side),*duel_candidate(),
            b.iff(b.neg(b.eq(v("DuellNeu"),v("DuellFeld"))),[
                setv("DuellFeld",v("DuellNeu")),setv("DuellRichtung",bow_second(b,code)),*duel_candidate(),
                b.iff(b.neg(b.eq(v("DuellNeu"),v("DuellFeld"))),[b.replace("DuellZauberZiel",side,v("DuellNeu"))])]),
            setv("DuellFeld",item("DuellOrt",side)),setv("DuellNeu",v("DuellFeld"))])]
    return [*result[:3],b.iff(b.gt(code(),13),bow,ordinary),b.replace("DuellVorschlag",side,v("DuellNeu"))]
@native_routine("Gleichzeitige Duellroute ausführen")
def duel_resolve():
    # A proposal phase and a simultaneous commit phase per step.
    steps=[]
    for side in (1,2):
        plan=duel_plan_name(side)
        steps += [setv("DuellFeld",item("DuellOrt",side)),setv("DuellRichtung",5),
            b.iff(b.gt(b.length(plan),b.minus(v("DuellSchritt"),1)),[setv("DuellRichtung",item(plan,v("DuellSchritt")))]),
            *spell_step(side)]
    steps += [b.iff(b.neg(b.either(b.eq(item("DuellVorschlag",1),item("DuellVorschlag",2)),
        b.both(b.eq(item("DuellVorschlag",1),item("DuellOrt",2)),b.eq(item("DuellVorschlag",2),item("DuellOrt",1))))),
        [b.replace("DuellOrt",1,item("DuellVorschlag",1)),b.replace("DuellOrt",2,item("DuellVorschlag",2))]),
        *duel_collect(),b.send("render"),b.wait(.45),b.change("DuellSchritt",1)]
    return [*screen("DuellAuflösung"),setv("DuellSchritt",1),b.repeat(DUEL_STEPS,steps),
        setv("DuellSieger",b.minus(3,v("DuellAngreifer"))),
        b.iff(b.gt(v("DuellBlauPunkte"),v("DuellRotPunkte")),[setv("DuellSieger",1)]),
        b.iff(b.gt(v("DuellRotPunkte"),v("DuellBlauPunkte")),[setv("DuellSieger",2)]),
        *screen("DuellErgebnis")]
def duel_lock():
    return [setv("DuellZauberWahl",0),setv("DuellPlanZauber",0),b.iff(b.both(eq("Hotseat",1),eq("DuellPlaner",v("DuellAngreifer"))),
        [setv("DuellPlaner",b.minus(3,v("DuellPlaner"))),*screen("DuellUebergabe")],duel_resolve())]
@native_routine("Unterlegenen Held zurückziehen")
def duel_retreat():
    # Prefer nearest own site, then neutral, then a non-castle fallback.
    # The defender cannot retreat onto the attacker's pending route.
    return [*goal_route(),setv("Andere",b.minus(3,v("Spieler"))),setv("DuellRückzug",0),setv("DuellDistanz",999),setv("DuellSuche",1),
        b.repeat(N,[
            b.iff(b.both(b.neg(b.has("Route",v("DuellSuche"))),b.both(b.neg(eq("DuellSuche",v("Startort"))),
                b.either(b.gt(v("DuellSuche"),2),eq("DuellSuche",v("Andere"))))),[
                setv("DuellDistanzKandidat",item("Kartendistanzen",b.plus(b.times(b.minus(v("Ziel"),1),N),v("DuellSuche")))),
                b.iff(b.neg(b.eq(item("Besitz",v("DuellSuche")),v("Andere"))),[
                    b.change("DuellDistanzKandidat",100),
                    b.iff(b.neg(b.eq(item("Besitz",v("DuellSuche")),0)),[b.change("DuellDistanzKandidat",100)])]),
                b.iff(b.lt(v("DuellDistanzKandidat"),v("DuellDistanz")),[
                    setv("DuellDistanz",v("DuellDistanzKandidat")),setv("DuellRückzug",v("DuellSuche"))])]),b.change("DuellSuche",1)]),
        b.iff(b.gt(v("DuellRückzug"),0),[b.replace("Ort",v("Andere"),v("DuellRückzug"))])]
@native_routine("Duell abschließen")
def duel_finish():
    return [setv("DuellAktiv",0),
        b.iff(eq("DuellSieger",v("Spieler")),[
            *duel_retreat(),
            b.iff(ishuman(b),[b.iff(b.eq(item("Besitz",v("Ziel")),v("Spieler")),move_owned(),human_unowned_target())],opponent_attack())],
            next_turn())]
def bot_magic(kind):
    skill="Schutzmagie" if kind==2 else "Runenmagie"
    return [setv("ZauberArt",kind),
        b.iff(b.eq(item(skill,2),0),[*(verify_shield() if kind==2 else verify_staff()),b.iff(eq("ZauberFehler",0),grant_spell(kind))]),
        b.iff(b.eq(item(skill,2),1),[b.replace("Ausgeruestet",2,kind)])]
@native_routine("Antibald bereitet Ausrüstung vor")
def bot_prepare():
    near=b.lt(item("Kartendistanzen",b.plus(b.times(b.minus(item("Ort",2),1),N),item("Ort",1))),3)
    return [b.iff(b.both(b.gt(v("GegnerStufe"),2),ausruestungswechsel_moeglich(b)),[
        b.iff(near,[
            b.iff(b.eq(item("Runenmagie",2),1),bot_magic(3),[
                b.iff(b.eq(item("Schutzmagie",2),1),bot_magic(2),[
                    b.iff(b.eq(b.rand(1,2),1),bot_magic(2),bot_magic(3))])])],[
            b.iff(b.eq(item("Ausgeruestet",2),0),[b.replace("Ausgeruestet",2,STIEFEL)])])])]
def opponent():
    # Strategy uses graph/ownership only. It never consults Loesung while choosing an answer.
    return [setv("GegnerAnzeige",1),b.send("render"),b.wait(.55),*bot_prepare(),*paths(),
        setv("BesteWahl",0),setv("BesterWert",-1000),setv("I",1),b.repeat(N,[
        b.iff(legal(lambda:v("I")),[
            setv("Wert",b.minus(20,b.times(2,item("DistanzBlau",v("I"))))),
            b.iff(b.eq(item("Besitz",v("I")),0),[b.change("Wert",2)]),
            b.iff(b.eq(item("Besitz",v("I")),1),[b.change("Wert",3)]),
            b.iff(b.eq(item("Besitz",v("I")),2),[b.change("Wert",-5)]),
            b.iff(b.both(b.neg(b.eq(item("Besitz",v("I")),2)),b.gt(item("GeistArtAmOrt",v("I")),0)),[b.change("Wert",-2)]),
            b.iff(b.eq(v("I"),v("GegnerLetztesZiel")),[b.change("Wert",-4)]),
            b.iff(b.eq(v("I"),1),[b.change("Wert",30)]),
            b.iff(b.gt(v("Wert"),v("BesterWert")),[setv("BesteWahl",v("I")),setv("BesterWert",v("Wert"))])]),
        b.change("I",1)]),
        b.iff(b.gt(v("BesteWahl"),0),[
            setv("Ziel",v("BesteWahl")),setv("GegnerLetztesZiel",v("BesteWahl")),
            b.iff(encounter(),duel_start(),opponent_attack())],
            [setv("GegnerAnzeige",7),b.send("render"),b.wait(.55),*next_turn()])]
@native_routine("Buchstabiene öffnen")
def open_flower():
    return [setv("RueckPhase",v("Phase")),
            setv("BlumenNr",item("Blumenwahl",v("Spieler"))),*screen("Blume")]
def flower_change(delta):
    return [setv("MagieMeldung",0),setv("BlumenNr",b.plus(1,b.rep("operator_mod",NUM1=b.plus(b.minus(v("BlumenNr"),1),delta+len(FLOWERS)),NUM2=len(FLOWERS)))),
        b.replace("Blumenwahl",v("Spieler"),v("BlumenNr")),setv("Wort",""),setv("Wortmeldung",""),b.send("render")]
@native_routine("Wort prüfen")
def flower_check():
    valid=b.has("BlumenWoerter",b.join(v("BlumenNr"),b.join(":",v("Wort"))))
    return [setv("MagieMeldung",0),b.iff(valid,[
        b.iff(eq("Spieler",1),[
            b.iff(b.has("Funde1",v("Wort")),[setv("Wortmeldung","Schon gefunden")],[b.add("Funde1",v("Wort")),setv("Wortmeldung","Neues Wort")])],
            [b.iff(b.has("Funde2",v("Wort")),[setv("Wortmeldung","Schon gefunden")],[b.add("Funde2",v("Wort")),setv("Wortmeldung","Neues Wort")])]),
        setv("Wort","")],
        [b.iff(b.lt(b.strlen(v("Wort")),3),[setv("Wortmeldung","Mindestens 3 Buchstaben")],[
            b.iff(b.neg(b.boolean("operator_contains",STRING1=v("Wort"),STRING2=b.letter(1,item("BlumenBuchstaben",v("BlumenNr"))))),[setv("Wortmeldung","Mittlerer Buchstabe fehlt")],[setv("Wortmeldung","Nicht in unserer Wortliste")])])]),b.send("render")]
@native_routine("Wörter der Blüte anzeigen",warp=True)
def flower_found():
    # This is a disposable view, not a second collection or source of honey.
    def selected(name):
        return [setv("I",1),b.repeat(b.length(name),[
            b.iff(b.has("BlumenWoerter",b.join(v("BlumenNr"),b.join(":",item(name,v("I"))))),[b.add("Gefundene Wörter",item(name,v("I")))]),b.change("I",1)])]
    return [b.clear("Gefundene Wörter"),b.iff(eq("Spieler",1),selected("Funde1"),selected("Funde2"))]
@native_routine("Buchstabiene schließen")
def close_flower():
    return [setv("Phase",v("RueckPhase")),
            b.iff(p("Muffins"),muffin_task_show(),[b.iff(p("Gans"),goose_show(),[b.iff(p("Karte"),show(v("Phase")),[b.iff(p("Logical"),show(b.join("Logical ",v("Aufgabe"))),show(b.join("Aufgabe ",v("Aufgabe"))))])])])]
@native_routine("Menschliche Zielhandlung ausführen")
def human_target():
    return [b.iff(encounter(),duel_start(),[b.iff(b.eq(item("Besitz",v("Ziel")),v("Spieler")),move_owned(),human_unowned_target())])]
@native_routine("Eigenmagie für Begeisterung und Burgangriff prüfen")
def magie_angriff():
    # Only existing entgeisterte sites and the enemy castle need magic
    # in Verhext. A failed cast costs no turn and
    # does not move a hero, start a duel, rotate a question or change ownership.
    return [setv("MagieMeldung",1),setv("Wortmeldung",""),setv("WerkSeite",1),
        b.iff(own_spell_ready(b,lambda:1,2),[
            setv("MagieMeldung",2),setv("WerkArt",2),setv("ZauberEingabe",2),
            b.iff(b.either(eq("Ziel",2),b.gt(item("GeistArtAmOrt",v("Ziel")),0)),[setv("ZauberEingabe",3)]),
            setv("ZauberAntwort",-1),*werk_run(),
            b.iff(b.both(eq("LernCodeAbbruch",0),eq("ZauberAntwort",1)),[setv("MagieMeldung",3)])],
            [b.iff(own_spell_ready(b,lambda:1,3),[
                setv("MagieMeldung",2),setv("WerkArt",4),setv("ZauberEingabe",v("Ziel")),
                b.clear("Folge"),*werk_run(),
                b.iff(b.both(eq("LernCodeAbbruch",0),staff_sequence_valid()),[setv("MagieMeldung",3)])])]),
        setv("WerkArt",0),b.send("render"),
        b.iff(eq("MagieMeldung",3),[b.wait(.95),setv("MagieMeldung",0),*human_target()])]
# Dispatch click exactly once; actions are globally disjoint except context-specific answers.
actions=[]
action_groups=[]
def group(name):
    if actions: action_groups[-1][1].extend(actions); actions.clear()
    action_groups.append((name,[]))
def when(c,seq):actions.append(b.iff(b.both(b.eq(v("Phase"),v("AktionPhase")),c),seq))
group("01 Spielstart und Zug")
when(b.both(eq("Aktion",3),p("Modus")),[setv("Hotseat",0),*screen("Gegnerwahl")])
for level in range(1,4):
    when(b.both(eq("Aktion",30+level),p("Gegnerwahl")),[setv("GegnerStufe",level),*hero_start()])
when(b.both(eq("Aktion",34),p("Gegnerwahl")),[
    setv("GegnerStufe",4),*[b.replace("Besitz",i,2) for i in ENTGEISTERT_START],
    *[b.replace("ReparaturNaechste",i,1) for i in ENTGEISTERT_START],*hero_start()])
when(b.both(eq("Aktion",4),p("Modus")),[setv("Hotseat",1),*hero_start()])
when(b.both(eq("Aktion",6),p("Uebergabe")),map_screen())
when(b.both(eq("Aktion",344),b.both(p("Heldenstart"),ishuman(b))),hero_start_done())
when(b.both(eq("Aktion",7),b.both(p("Feedback"),ishuman(b))),[b.send("jubel_stop"),*next_turn()])
when(b.both(eq("Aktion",384),b.both(p("Feedback"),first_cheer(b))),hero_workshop("Jubelwerkstatt"))
when(b.both(eq("Aktion",345),b.both(p("Jubelwerkstatt"),ishuman(b))),[b.send("jubel_test",wait=False)])
when(b.both(eq("Aktion",346),b.both(p("Jubelwerkstatt"),ishuman(b))),[
    b.send("jubel_stop"),b.replace("JubelBereit",v("Spieler"),1),*next_turn()])
group("02 Buchstabiene öffnen und bearbeiten")
when(b.both(eq("Aktion",8),b.both(p("Karte","Aufgabe","Muffins","Gans","Logical"),ishuman(b))),open_flower())
when(b.both(eq("Aktion",9),p("Blume")),close_flower())
when(b.both(eq("Aktion",385),b.both(p("Karte","Blume"),ishuman(b))),[setv("SammlungRueck",v("Phase")),*flower_found(),*screen("Wortsammlung")])
when(b.both(eq("Aktion",386),b.both(p("Wortsammlung"),ishuman(b))),[b.clear("Gefundene Wörter"),setv("Phase",v("SammlungRueck")),*show(v("Phase"))])
when(b.both(eq("Aktion",10),b.both(p("Blume","Karte"),ishuman(b))),flower_check())
when(b.both(eq("Aktion",11),b.both(p("Blume","Karte"),ishuman(b))),[setv("Wort",""),setv("Wortmeldung",""),setv("MagieMeldung",0)])
for action,delta in ((208,-1),(209,1)):
    when(b.both(eq("Aktion",action),b.both(p("Blume","Karte"),ishuman(b))),flower_change(delta))
when(b.both(eq("Aktion",12),b.both(p("Blume","Karte"),ishuman(b))),[b.iff(b.gt(b.strlen(v("Wort")),0),[
    setv("Temp",""),setv("I",1),b.repeat(b.minus(b.strlen(v("Wort")),1),[setv("Temp",b.join(v("Temp"),b.letter(v("I"),v("Wort")))),b.change("I",1)]),setv("Wort",v("Temp")),setv("Wortmeldung",""),setv("MagieMeldung",0)])])
group("03 Herausforderung und Hinweise")
when(b.both(eq("Aktion",16),p("Karte")),next_turn())
when(b.both(eq("Aktion",17),p("Aufgabe","Muffins","Gans")),[
    b.iff(p("Gans"),[
        setv("GansMeldung",""),*learning_hint(),
        b.iff(detour(),[setv("Hinweis","Welche Reihe führt am Felsen vorbei?")],
            [setv("Hinweis","Weiche aus. Plane bis zum Ziel.")]),b.send("render")],
        [*learning_hint(),setv("Hinweis",item("Tipp",v("Aufgabe")))])])
group("04 Muffinbank")
for i in range(1,4):
    when(b.both(eq("Aktion",60+i),p("Muffins")),[
        b.iff(b.gt(v("MuffinVorrat"),0),[b.change("MuffinVorrat",-1),b.replace("Koerbe",i,b.plus(item("Koerbe",i),1)),b.iff(b.either(eq("Hinweis","Gib jedem Korb reihum einen. Stoppe vor einer ungleichen Runde."),b.either(eq("Hinweis","Alle Körbe gleich voll? Ist der Vorrat leer?"),eq("Hinweis","Zähle je drei Muffins pro Korb. Was bleibt übrig?"))),[setv("Hinweis","")]),b.send("render")])])
    when(b.both(eq("Aktion",63+i),p("Muffins")),[
        b.iff(b.gt(item("Koerbe",i),0),[b.change("MuffinVorrat",1),b.replace("Koerbe",i,b.minus(item("Koerbe",i),1)),b.iff(b.either(eq("Hinweis","Gib jedem Korb reihum einen. Stoppe vor einer ungleichen Runde."),b.either(eq("Hinweis","Alle Körbe gleich voll? Ist der Vorrat leer?"),eq("Hinweis","Zähle je drei Muffins pro Korb. Was bleibt übrig?"))),[setv("Hinweis","")]),b.send("render")])])
def muffins_ok():
    return b.both(b.eq(v("MuffinVorrat"),v("MuffinRest")),b.both(b.eq(item("Koerbe",1),v("MuffinSoll")),b.both(b.eq(item("Koerbe",2),v("MuffinSoll")),b.eq(item("Koerbe",3),v("MuffinSoll")))))
when(b.both(eq("Aktion",67),p("Muffins")),[
    b.iff(muffins_ok(),answer(muffins_ok(),"Muffins"),[
        *learning_check(False),b.iff(eq("Aufgabe",PACK_TASK),[setv("Hinweis","Zähle je drei Muffins pro Korb. Was bleibt übrig?")],[b.iff(eq("Aufgabe",REST_TASK),[setv("Hinweis","Gib jedem Korb reihum einen. Stoppe vor einer ungleichen Runde.")],[setv("Hinweis","Alle Körbe gleich voll? Ist der Vorrat leer?")])])])])
group("05 Gansenpost")
for i in range(1,5):
    when(b.both(eq("Aktion",70+i),p("Gans")),[
        setv("GansRichtung",i),setv("GansFehler",0),setv("GansMeldung",""),b.send("gans_schritt")])
when(b.both(eq("Aktion",75),p("Gans")),[*reset_goose(),b.send("render")])
when(b.both(eq("Aktion",76),p("Gans")),[*reset_goose(),setv("LernCodeFertig",0),setv("LernCodeAbbruch",0),b.send("render"),
    b.send("gans_programm",wait=False),*learner_wait(),
    b.iff(eq("LernCodeAbbruch",1),[setv("GansFehler",1),setv("GansMeldung","Programm gestoppt. Prüfe Schleifen.")])])
def goose_ok():return b.both(b.both(eq("GansX",4),eq("GansY",1)),eq("GansFehler",0))
when(b.both(eq("Aktion",77),p("Gans")),[
    b.iff(eq("WegeTraining",1),[
        b.iff(goose_ok(),[setv("WegeTraining",0),setv("WerkstattMeldung","Gans am Ziel!"),*screen("SchmiedeBeispiele")],
            [setv("GansMeldung","Die Gans ist noch nicht am Ziel.")])],
        [b.iff(goose_ok(),answer(goose_ok(),"Gans"),[
            *learning_check(False),setv("GansMeldung","Die Gans ist noch nicht am Ziel.")])])])
when(b.both(eq("Aktion",78),p("Muffins","Gans")),[
    b.iff(eq("WegeTraining",1),[setv("WegeTraining",0),*screen("SchmiedeBeispiele")],
        [b.iff(eq("Phase","Muffins"),answer(b.eq(1,0),"Muffins",record=False),answer(b.eq(1,0),"Gans",record=False))])])
group("06 Logicals und Antworten")
for i in range(1,5):
    when(b.both(eq("Aktion",200+i),b.both(p("Logical"),ishuman(b))),logical_select(i))
when(b.both(eq("Aktion",205),b.both(p("Logical"),ishuman(b))),logical_finish())
when(b.both(eq("Aktion",206),b.both(p("Logical"),ishuman(b))),logical_hint())
when(b.both(eq("Aktion",207),b.both(p("Logical"),ishuman(b))),answer(b.eq(1,0),"Logical",record=False))
for i in range(1,4):
    when(b.both(eq("Aktion",20+i),b.both(p("Aufgabe"),ishuman(b))),[setv("Antwort",i),*answer()])
when(b.both(eq("Aktion",347),b.both(p("Aufgabe"),b.both(ishuman(b),staff_task(b)))),staff_learning())
group("07 Buchstaben auswählen")
for i,l in enumerate("EKARTNS"):
    when(b.both(eq("Aktion",50+i),b.both(p("Blume","Karte"),ishuman(b))),[
        b.iff(b.lt(b.strlen(v("Wort")),15),[setv("Wort",b.join(v("Wort"),b.letter(i+1,item("BlumenBuchstaben",v("BlumenNr"))))),setv("Wortmeldung",""),setv("MagieMeldung",0)])])
group("08 Geistschmiede")
when(b.both(eq("Aktion",79),b.both(p("Karte"),ishuman(b))),forge_open())
when(b.both(eq("Aktion",80),p("MagieSchmiede","Schmiede","SchmiedeBeispiele","SchmiedeHallo","SchmiedeBewegung","SchmiedeTanz","SchmiedeCode","SchmiedeLogik","SchmiedeText","GeistTextProbe","GeistProbe","GeistPlatz")),map_screen())
when(b.both(eq("Aktion",81),p("SchmiedeBeispiele")),[setv("GeistMission",0),setv("Phase","SchmiedeCode"),*forge_generate(easy=True)])
when(b.both(eq("Aktion",89),p("SchmiedeBeispiele")),screen("SchmiedeHallo"))
when(b.both(eq("Aktion",91),p("SchmiedeHallo")),[setv("GeistMission",1),setv("GeistMeldung",""),*screen("SchmiedeCode")])
when(b.both(eq("Aktion",92),p("SchmiedeHallo")),[setv("GeistUebung",0),setv("GeistUebungOK",0),*screen("SchmiedeBewegung")])
when(b.both(eq("Aktion",93),b.both(p("SchmiedeBewegung"),eq("GeistUebungOK",1))),[setv("GeistUebung",0),setv("GeistUebungOK",0),*screen("SchmiedeTanz")])
when(b.both(eq("Aktion",94),b.both(p("SchmiedeTanz"),eq("GeistUebungOK",1))),[setv("GeistMission",1),setv("GeistMeldung",""),*screen("SchmiedeCode")])
when(b.both(eq("Aktion",137),p("SchmiedeHallo","SchmiedeBewegung","SchmiedeTanz","SchmiedeCode","SchmiedeLogik","SchmiedeMuster","SchmiedeText","GeistProbe","GeistTextProbe")),[setv("GeistMission",0),setv("GeistMeldung",""),*screen("SchmiedeBeispiele")])
when(b.both(eq("Aktion",95),b.both(p("SchmiedeBeispiele","SchmiedeCode","GeistProbe","GeistTextProbe"),quiz_allowed())),[setv("GeistMission",0),setv("GeistMeldung",""),*screen("SchmiedeText")])
when(b.both(eq("Aktion",96),b.both(p("SchmiedeText"),quiz_allowed())),forge_quiz())
when(b.both(eq("Aktion",97),p("GeistTextProbe")),quiz_probe())
when(b.both(eq("Aktion",82),p("SchmiedeCode")),forge_generate())
when(b.both(eq("Aktion",83),p("GeistProbe")),[b.iff(eq("GeistArt",LOGIC_KIND),screen("SchmiedeLogik"),[b.iff(eq("GeistArt",PATTERN_KIND),screen("SchmiedeMuster"),[b.iff(eq("GeistMission",1),screen("SchmiedeCode"),screen("SchmiedeCode",scene="SchmiedeCodeFrei"))])])])
when(b.both(eq("Aktion",131),p("SchmiedeBeispiele")),[setv("GeistMission",0),setv("GeistMeldung",""),*screen("SchmiedeLogik")])
when(b.both(eq("Aktion",132),p("SchmiedeLogik")),forge_generate(logic=True))
when(b.both(eq("Aktion",138),b.either(p("SchmiedeBeispiele"),b.both(p("SchmiedeTanz"),eq("GeistUebungOK",1)))),[setv("GeistMission",0),setv("GeistMeldung",""),*screen("SchmiedeMuster")])
when(b.both(eq("Aktion",139),p("SchmiedeMuster")),forge_generate(pattern=True))
when(b.both(eq("Aktion",140),p("SchmiedeCode")),[setv("GeistMission",0),setv("GeistMeldung",""),*screen("SchmiedeCode",scene="SchmiedeCodeFrei")])

# New entry: three work types, one set of test/insert/help actions.
for kind in (1,2,3):
    when(b.both(eq("Aktion",329+kind),b.both(p("Schmiede","MagieSchmiede") if kind==2 else p("Schmiede"),ishuman(b))),werk_open(kind))
when(b.both(eq("Aktion",340),b.both(p("Schmiede","MagieSchmiede"),ishuman(b))),werk_open(4))
when(b.both(eq("Aktion",333),b.both(p("Schmiede"),ishuman(b))),[setv("WerkArt",0),setv("WerkstattMeldung",""),*screen("SchmiedeBeispiele")])
when(b.both(eq("Aktion",334),b.both(p(*WORK_PHASES.values()),ishuman(b))),[
    setv("WerkHilfe",b.plus(
        b.minus(v("WerkHilfe"),b.rep("operator_mod",NUM1=v("WerkHilfe"),NUM2=4)),
        b.rep("operator_mod",NUM1=b.plus(v("WerkHilfe"),1),NUM2=4))),b.send("render")])
# The recipe selector changes help only, never the child's authored code.
when(b.both(eq("Aktion",341),b.both(p("WerkGeist"),ishuman(b))),[
    b.change("WerkHilfe",b.minus(4,b.rep("operator_mod",NUM1=v("WerkHilfe"),NUM2=4))),
    b.iff(b.either(b.gt(v("WerkHilfe"),15),b.both(eq("Hotseat",0),b.gt(v("WerkHilfe"),11))),[setv("WerkHilfe",0)]),
    b.send("render")])
when(b.both(eq("Aktion",335),b.both(p(*WORK_PHASES.values()),ishuman(b))),werk_test_action())
when(b.both(eq("Aktion",336),b.both(p(*WORK_PHASES.values()),ishuman(b))),[
    b.iff(eq("WerkArt",1),werk_geist_einsetzen(),[
        b.iff(eq("WerkArt",2),werk_gegenstand_einsetzen(2),[
            b.iff(eq("WerkArt",4),werk_gegenstand_einsetzen(4),[
                b.replace("EigenesWerk",v("Spieler"),1),setv("WerkArt",0),*map_screen()])])])])
when(b.both(eq("Aktion",337),p("SchmiedeBeispiele","WerkStiefel",*WORK_PHASES.values())),[b.iff(eq("WerkMagie",1),magie_forge(),forge_open())])
when(b.both(eq("Aktion",382),b.both(p("Schmiede"),ishuman(b))),
    [setv("WerkMeldung",0),*screen("WerkStiefel")])
when(b.both(eq("Aktion",383),b.both(p("WerkStiefel"),ishuman(b))),[
    b.iff(ausruestungswechsel_moeglich(b),[
        b.replace("Ausgeruestet",v("Spieler"),STIEFEL),setv("WerkMeldung",23)],[setv("WerkMeldung",22)]),b.send("render")])
when(b.both(eq("Aktion",338),b.both(p("Karte"),b.both(ishuman(b),b.eq(item("EigenesWerk",v("Spieler")),1)))),[
    setv("WerkArt",3),setv("WerkSeite",v("Spieler")),*werk_run(),setv("WerkArt",0),b.send("render")])
when(b.both(eq("Aktion",339),b.both(werk_ablegbar(b),ishuman(b))),[
    b.iff(p("WerkFrei"),[b.replace("EigenesWerk",v("Spieler"),0),setv("WerkArt",0),*map_screen()],[
        b.iff(ausruestungswechsel_moeglich(b),[b.replace("Ausgeruestet",v("Spieler"),0),setv("WerkMeldung",21),setv("ZauberMeldung",""),b.send("render")],
            [setv("WerkMeldung",22),setv("ZauberMeldung",""),b.send("render")])])])
group("08b Heldenwerkstatt")
when(b.both(eq("Aktion",141),b.both(p("Karte","SchmiedeBeispiele"),ishuman(b))),[
    b.iff(eq("Spieler",1),screen("Heldenwerkstatt","Heldenwerkstatt Blau"),screen("Heldenwerkstatt","Heldenwerkstatt Rot"))])
when(b.both(eq("Aktion",142),b.both(p("Heldenwerkstatt"),ishuman(b))),[b.send("held_test",wait=False)])
when(b.both(eq("Aktion",143),b.both(p("Heldenwerkstatt"),ishuman(b))),[b.send("held_stop"),*map_screen()])
when(b.both(eq("Aktion",144),b.both(p("Heldenwerkstatt"),ishuman(b))),[b.send("held_stop"),*forge_open()])
when(b.both(eq("Aktion",147),b.both(p("SchmiedeBeispiele"),ishuman(b))),[
    setv("WerkstattMeldung",""),setv("WegeTraining",1),setv("Ziel",0),setv("Aufgabe",GOOSE_TASK),setv("Hinweis",""),*reset_goose(),*goose_screen()])
for kind in (2,3):
    when(b.both(eq("Aktion",153+(kind-2)*3),p("SchmiedeBeispiele")),spell_training(kind))
when(b.both(eq("Aktion",157),p("ZauberBeispiel")),verify_spell())
when(b.both(eq("Aktion",158),p("ZauberBeispiel")),[setv("WerkMeldung",0),setv("ZauberMeldung",""),*screen("SchmiedeBeispiele")])
group("08c Begegnungsduelle")
for direction in range(1,6):
    when(b.both(eq("Aktion",220+direction),p("DuellPlan")),duel_edit(direction))
when(b.both(eq("Aktion",226),p("DuellPlan")),duel_undo())
when(b.both(eq("Aktion",227),p("DuellPlan")),duel_lock())
when(b.both(eq("Aktion",228),p("DuellUebergabe")),screen("DuellPlan"))
when(b.both(eq("Aktion",229),p("DuellErgebnis")),duel_finish())
for kind in (2,3):
    when(b.both(eq("Aktion",228+kind),b.both(p("DuellPlan"),spell_plan_button(b,kind))),[setv("DuellZauberWahl",kind),b.send("render")])
when(b.both(eq("Aktion",232),p("DuellPlan")),[setv("DuellZauberWahl",0),b.send("render")])
when(b.both(eq("Aktion",233),p("DuellPlan")),[b.clear("DuellEntwurf"),setv("DuellCodeMeldung",""),
    b.iff(eq("DuellPlaner",1),screen("DuellCode","Duell Code Blau"),screen("DuellCode","Duell Code Rot"))])
when(b.both(eq("Aktion",234),p("DuellCode")),duel_code_run())
when(b.both(eq("Aktion",235),p("DuellCode")),[b.clear("DuellEntwurf"),setv("DuellCodeMeldung",""),*screen("DuellPlan")])
group("08d Muffin-Duell")
def muffin_turn_open():
    return b.both(eq("MuffinDuellEnde",0),b.either(eq("Hotseat",1),eq("MuffinDuellAmZug",1)))
for k in range(1,len(MUFFIN_PORTIONS)+1):
    when(b.both(eq("Aktion",240+k),p("MuffinDuell")),[
        b.iff(b.both(muffin_turn_open(),b.gt(muffin_slot(k),0)),[setv("MuffinDuellWahl",k),setv("MuffinDuellMeldung","")]),b.send("render")])
for i in range(1,4):
    when(b.both(eq("Aktion",250+i),p("MuffinDuell")),[
        b.iff(muffin_turn_open(),[setv("MuffinDuellKorb",i),*muffin_move(),*muffin_continue()],[b.send("render")])])
when(b.both(eq("Aktion",259),b.both(p("MuffinDuell"),eq("MuffinDuellEnde",1))),duel_finish())
group("08e Gansen-Duell")
when(b.both(p("GansenDuell"),b.both(b.gt(v("Aktion"),300),b.lt(v("Aktion"),317))),[
    b.iff(b.both(eq("GansDuellEnde",0),b.either(eq("Hotseat",1),eq("GansDuellAmZug",1))),[
        b.iff(eq("Aktion",316),[setv("GansDuellZielFeld",gans_field(lambda:v("GansDuellAmZug")))],[setv("GansDuellZielFeld",b.minus(v("Aktion"),300))]),
        *gans_move(),*gans_continue()],[b.send("render")])])
when(b.both(eq("Aktion",279),b.both(p("GansenDuell"),eq("GansDuellEnde",1))),duel_finish())
group("08f Zahlen-, Wort- und Naturduelle")
when(b.both(eq("Aktion",342),b.both(p("Karte"),ishuman(b))),screen("Kampfarten"))
when(b.both(eq("Aktion",343),p("Kampfarten")),map_screen())
when(b.both(p("ZahlenDuell"),b.both(b.gt(v("Aktion"),350),b.lt(v("Aktion"),356))),[
    b.iff(b.both(eq("MiniEnde",0),b.either(eq("Hotseat",1),eq("MiniAmZug",1))),[
        setv("MiniAktion",b.minus(v("Aktion"),350)),*zahl_move(),*mini_continue()])])
when(b.both(p("WortDuell"),b.both(b.gt(v("Aktion"),400),b.lt(v("Aktion"),416))),[
    b.iff(b.both(eq("MiniEnde",0),b.either(eq("Hotseat",1),eq("MiniAmZug",1))),[
        setv("MiniAktion",b.minus(v("Aktion"),400)),*wort_tap(),*mini_continue()])])
when(b.both(p("NaturDuell"),b.both(b.gt(v("Aktion"),370),b.lt(v("Aktion"),381))),[
    b.iff(b.both(eq("MiniEnde",0),b.either(eq("Hotseat",1),eq("MiniAmZug",1))),[
        setv("MiniAktion",b.minus(v("Aktion"),370)),*natur_move(),*mini_continue()])])
when(b.both(eq("Aktion",349),b.both(p(*MINI_PHASES),eq("MiniEnde",1))),duel_finish())
group("08g Runensiegel")
burg_human = lambda: b.both(p("Burgsiegel"),ishuman(b))
when(b.both(burg_human(),b.both(b.gt(v("Aktion"),BURG_RUNE_ACTION),b.lt(v("Aktion"),BURG_RESET))),[
    b.call(BURG_TOGGLE,b.minus(v("Aktion"),BURG_RUNE_ACTION)),*burg_check()])
when(b.both(burg_human(),eq("Aktion",BURG_RESET)),[*burg_reset(),b.send("render")])
when(b.both(burg_human(),eq("Aktion",BURG_HINT)),[
    b.iff(eq("BurgLetzteRune",0),[setv("BurgTipp",1)],[setv("BurgTipp",2)]),b.send("render")])
when(b.both(burg_human(),eq("Aktion",BURG_RETREAT)),settle(b.eq(1,0),"Burg Rückzug","Burg Rückzug"))
group("09 Ungeist reparieren")
for i in (1,2):
    when(b.both(eq("Aktion",132+i),b.both(p("Ungeist"),ishuman(b))),[setv("UngeistWahl",i),*repair_run(),b.send("render")])
when(b.both(eq("Aktion",135),b.both(p("Ungeist"),ishuman(b))),settle(eq("UngeistOK",1),"UngeistErfolg","UngeistAbbruch"))
when(b.both(eq("Aktion",136),b.both(p("Ungeist"),ishuman(b))),settle(b.eq(1,0),"UngeistErfolg","UngeistAbbruch"))
group("10 Schutzgeist prüfen und einsetzen")
when(b.both(eq("Aktion",84),p("GeistProbe")),[
    b.iff(guardian_stationable(),verify_guard()),*find_guard_place(),b.iff(guardian_stationable(),[
        b.iff(eq("Temp",1),[setv("GeistMeldung","Vorhandene Wache wird ersetzt."),*screen("GeistPlatz")],
            [setv("GeistMeldung","Erobere zuerst eine Lernstätte."),b.send("render")])], [b.send("render")])])
for i in range(1,4):
    when(b.both(eq("Aktion",85+i),p("GeistProbe")),forge_test(i))
    when(b.both(eq("Aktion",85+i),b.both(p("GeistDuell"),ishuman(b))),guard_answer(i))
group("11 Karte und Stationierung")
def clicked_site():return b.minus(v("Aktion"),100)
def site_click():return b.both(b.gt(v("Aktion"),100),b.lt(v("Aktion"),101+N))
when(b.both(site_click(),b.both(p("GeistPlatz"),ishuman(b))),place_guard(clicked_site))
when(b.both(site_click(),b.both(p("Karte"),ishuman(b))),[
    *paths(),b.iff(legal(clicked_site),[setv("Ziel",clicked_site()),
        b.iff(magie_noetig(b,lambda:v("Ziel")),magie_angriff(),human_target())],[
        setv("Wortmeldung",""),
        b.iff(b.lt(item("Eltern",clicked_site()),0),magie_forge(),[
            b.iff(b.eq(clicked_site(),v("Startort")),[setv("MagieMeldung",4)],[setv("MagieMeldung",5)])])])])
action_groups[-1][1].extend(actions); actions.clear()
# Variables remain fully editable in Scratch, but developer monitors never cover the game.
# Only this intentionally visible, disposable native list is a player view.
b.recv("render",[b.iff(p("Wortsammlung"),[b.new("data_showlist",fields={"LIST":["Gefundene Wörter",LID["Gefundene Wörter"]]})],[b.new("data_hidelist",fields={"LIST":["Gefundene Wörter",LID["Gefundene Wörter"]]})])])
b.recv("render",[*[b.monitor(n,False) for n in ("Runde","Spieler","Blau","Rot","Sieg","Wort","Wortmeldung","Hinweis","Ziel","MuffinVorrat","GansMeldung","GeistFrage","GeistMeldung")]])
def reset_list(name):
    values=LISTS[name]
    if values and all(value==values[0] for value in values):
        return [b.clear(name),b.repeat(len(values),[b.add(name,values[0])])]
    return [b.clear(name),*[b.add(name,value) for value in values]]
init=[*[setv(n,val) for n,val in VARS.items()],*[x for name in ("Besitz","Ort","Eltern","Queue","Route","Funde1","Funde2","Gefundene Wörter","Koerbe","Versuche","GeistArtAmOrt","GeistAAmOrt","GeistBAmOrt","GeistWerkAmOrt","EigenerSchild","EigenesWerk","EigenerStab","JubelBereit","LogikReihe","Blumenwahl","LernPruefungen","LernErfolge","LernSelbst","LernHilfen","ReparaturAufgabe","ReparaturNaechste","Ausgeruestet","DuellPlanBlau","DuellPlanRot","DuellOrt","DuellVorschlag","DuellRunen","Schutzmagie","Runenmagie","Folge","DuellMagieGenutzt","DuellZauberZiel","DuellEntwurf","MuffinDuellRest","MuffinDuellBesitz","MuffinDuellPortionen","GansDuellPos","GansDuellBriefe") for x in reset_list(name)],*screen("Modus")]
stage_sections=[]
stage_sections.append(b.procedure("Spiel vorbereiten",init,24,24))
stage_sections.append(b.procedure("Antibald spielt",opponent(),24,24))
for name,commands in action_groups:
    stage_sections.append(b.procedure(name,commands,24,24))
b.hat("event_whenflagclicked",[b.call("Spiel vorbereiten"),b.forever([
    b.iff(b.both(p("Karte"),b.both(eq("Hotseat",0),eq("Spieler",2))),[b.call("Antibald spielt")],[
        b.waituntil(b.gt(v("Klick"),0)),setv("Aktion",v("Klick")),setv("AktionPhase",v("Phase")),setv("Klick",0),*[b.call(name) for name,_ in action_groups],b.iff(p("Karte","Blume","Aufgabe","Muffins",*ORTS_PHASES,"Gans","SchmiedeCode","SchmiedeText","GeistProbe","GeistTextProbe"),[b.send("render")])])])],x=24,y=24)
def stack_extent(blocks, root):
    """Conservative workspace geometry estimate; real editor is the final check."""
    def measure(k):
        n=blocks[k]; op=n["opcode"]
        w=90+sum(len(str(f[0]))*7 for f in n["fields"].values())
        h=34; sub_height=0
        if "mutation" in n:
            w=max(w,85+len(n["mutation"].get("proccode",""))*8)
        for key,inp in n["inputs"].items():
            val=inp[1]
            if isinstance(val,str):
                iw,ih=measure(val)
                if key.startswith("SUBSTACK"):
                    w=max(w,iw+40); sub_height+=ih+26
                elif key=="custom_block":
                    w=max(w,iw+35)
                else:
                    w+=iw+10; h=max(h,ih+10)
            elif isinstance(val,list):
                w+=min(650,24+len(str(val[1]))*8)
        if n["next"]:
            nw,nh=measure(n["next"]); w=max(w,nw); sub_height+=nh
        return w,h+sub_height
    w,h=measure(root)
    return int(w*1.10+160),int(h*1.8+100)
def stage_layout():
    # Keep the actual flag script at the origin. Pack all other scripts into
    # a bounded number of columns based on conservative recursive extents.
    flag=next(k for k,n in b.d.items() if n["opcode"]=="event_whenflagclicked")
    renders=[k for k,n in b.d.items() if n["opcode"]=="event_whenbroadcastreceived" and n["topLevel"]]
    roots=[flag,*renders,*stage_sections,*native_routines]
    assert len(roots)==len(set(roots)) and set(roots)=={k for k,n in b.d.items() if n["topLevel"]}, "Every stage script must be packed"
    ext={k:stack_extent(b.d,k) for k in roots}
    # Keep the main entry and dispatcher in the first column. Use separate
    # width classes so a very wide technical script cannot push every other
    # routine far to the right. Native custom-block labels are the headings.
    columns=[[],[],[],[],[],[]]
    heights=[24]*len(columns)
    widths=[0]*len(columns)
    for i,k in enumerate(roots):
        w,h=ext[k]
        if i==0:c=0
        elif w>3000:c=min((4,5),key=lambda j:heights[j])
        else:c=min(range(4),key=lambda j:heights[j])
        columns[c].append((k,heights[c],w,h))
        heights[c]+=max(h,110)+80
        widths[c]=max(widths[c],w)
    x=24
    for c,column in enumerate(columns):
        for k,y,w,h in column:
            b.d[k].update(x=x,y=y)
        if column:x+=widths[c]+100
stage_layout()
stage=dict(isStage=True,name="Stage",variables={VID[n]:[n,a] for n,a in VARS.items()},lists={LID[n]:[n,a] for n,a in LISTS.items()},
           broadcasts={v:k for k,v in MID.items()},blocks=b.d,comments=b.comments,currentCostume=0,costumes=BACKS,sounds=[],volume=100,layerOrder=0,
           tempo=60,videoTransparency=50,videoState="off",textToSpeechLanguage=None)
targets=[stage,hero(1),hero(2),*[authored_work(side,kind) for side in (1,2) for kind in (1,2,4,3)],*[spirit_workshop(side,lesson) for side in (1,2) for lesson in range(1,len(LESSONS)+1)],*[spell_lesson(side,kind) for kind in (2,3) for side in (1,2)],*[duel_lesson(side) for side in (1,2)],goose(1),goose(2),*[site_sprite(i,n) for i,n in enumerate(NODES,1)],hero(2,bot=True),hero_badge(1),hero_badge(2),opponent_target(),flower_button(),spirit_markers(),spirit_choices(),feedback_speaker(),explainer_bear()]
targets += [
 button("Einzelspieler","Gegen Antibald",3,-82,-25,["Modus"],140),button("Zwei Spieler","Zu zweit",4,82,-25,["Modus"],140),
 button("Übergabe","Bereit",6,0,-85,["Uebergabe"]),
 button("Nächster Zug","Weiter",7,0,-104,["Feedback"],cond=ishuman,first_x=90),
 button("Jubel gestalten","Jubel gestalten",384,-90,-104,["Feedback"],162,40,first_cheer),
 button("Blume öffnen","Blume",8,-161,-135,["Aufgabe"],88,36,ishuman),
 button("Zurück","Zurück",9,174,-150,["Blume"],92,30),
 button("Wortsammlung zurück","Zurück",386,0,-150,["Wortsammlung"],120,34,ishuman),
 button("Wort prüfen","Prüfen",10,-55,-150,["Blume"],90,30),
 button("Wort leeren","Neu",11,55,-150,["Blume"],86,30),
 button("Blume vorher","← Blüte",208,-174,-45,["Blume"],96,32,ishuman),
 button("Blume nachher","Blüte →",209,174,-45,["Blume"],96,32,ishuman),
 button("Löschen","←",12,-165,-150,["Blume"],76,30),
 button("Passen","Passen",16,185,-164,["Karte"],85,28,ishuman),
 # Local flower controls: 18px visible discs in 28px touch targets, clear of petals and sites.
 # Owner-requested layout: change flower above; clear and check below.
 # Single-letter correction stays separate, above-left.
 button("Karte neu","×",11,-16,-57,["Karte"],28,28,ishuman,icon_path="M6 6L18 18M18 6L6 18"),
 button("Karte Blüte wechseln","↻",209,22,57,["Karte"],28,28,ishuman,icon_path="M19 7A8 8 0 1 0 20 16M19 2V8H13"),
 button("Karte löschen","←",12,-14,57,["Karte"],28,28,ishuman,icon_path="M19 12H5M11 6L5 12L11 18"),
 button("Karte prüfen","✓",10,16,-57,["Karte"],28,28,ishuman,icon_path="M4 12L9 17L20 6"),
 button("Geistschmiede","Schmiede",79,-190,-164,["Karte"],88,28,ishuman),
 button("Schmiede zurück","Zur Karte",80,-162,-150,["Schmiede","MagieSchmiede"],120,30,ishuman),
 button("Magie Schild bauen","Schild bauen",331,-111,34,["MagieSchmiede"],194,36,ishuman),
 button("Magie Stab bauen","Stab bauen",340,111,34,["MagieSchmiede"],194,36,ishuman),
 button("Werk Geist","Schutzgeist",330,-111,61,["Schmiede"],194,32,ishuman),
 button("Werk Gegenstand","Schild",331,111,61,["Schmiede"],194,32,ishuman),
 button("Werk Stab","Zauberstab",340,-111,-11,["Schmiede"],194,32,ishuman),
 button("Werk Frei","Begleiter",332,111,-11,["Schmiede"],194,32,ishuman),
 button("Werk Stiefel","Siebenmeilenstiefel",382,0,-79,["Schmiede"],222,32,ishuman),
 button("Stiefel anlegen","Stiefel anlegen",383,146,-150,["WerkStiefel"],152,30,
     lambda q:q.both(ishuman(q),q.neg(stiefel_angelegt(q,lambda:q.v("Spieler"))))),
 button("Stiefel ablegen","Stiefel ablegen",339,146,-150,["WerkStiefel"],152,30,werk_ablegbar),
 button("Schmiede Beispiele","Beispielprogramme",333,146,-150,["Schmiede"],152,30,ishuman),
 button("Beispiele zurück","Zur Schmiede",337,-162,-150,["SchmiedeBeispiele"],120,30,ishuman),
 button("Werk zurück","Zur Schmiede",337,-170,-150,["WerkStiefel",*WORK_PHASES.values()],108,30,ishuman),
 button("Werk Hilfe","Schritt weiter",334,-56,-150,list(WORK_PHASES.values()),108,30,ishuman),
 button("Werk testen","Testen",335,58,-150,list(WORK_PHASES.values()),100,30,ishuman),
 button("Werk einsetzen","Einsetzen",336,170,-150,list(WORK_PHASES.values()),104,30,ishuman,
        phase_labels={"WerkGeist":"Bewachen","WerkSchild":"Anlegen","WerkStab":"Anlegen","WerkFrei":"Mitnehmen"}),
 button("Werk ablegen","Ablegen",339,107,62,["WerkFrei","WerkSchild","WerkStab"],142,26,
    werk_ablegbar),
 button("Geist Ideen","Andere Rätselidee",341,107,62,["WerkGeist"],166,26,ishuman),
 *[hud_display("Werk-Hilfe "+str(kind),"WerkHilfe",range(len(WORK_HINTS[kind])),[scene],107,-11,232,112,lambda n,kind=kind:WORK_HINTS[kind][n],
     hint=True,art=lambda n,w,h,kind=kind:work_recipe(kind,n,w,h)) for kind,scene in WORK_PHASES.items()],
 hud_display("Werk-Rückmeldung","WerkMeldung",list(WORK_MESSAGES),[*WORK_PHASES.values(),"ZauberBeispiel","WerkStiefel"],0,-112,420,26,lambda n:WORK_MESSAGES[n],
     when=lambda q:q.gt(q.v("WerkMeldung"),0),choose=work_result_choice),
 werk_actual_result(),
 button("Heldenwerkstatt öffnen","Held gestalten",141,118,-12,["SchmiedeBeispiele"],154,36,ishuman),
 button("Heldenwerkstatt testen","Testen",142,111,-50,["Heldenwerkstatt"],140,34,ishuman),
 button("Heldenwerkstatt zurück","Zur Karte",143,0,-150,["Heldenwerkstatt"],150,36,ishuman),
 button("Heldenstart fertig","Spielen",344,0,-150,["Heldenstart"],160,36,ishuman),
 button("Jubelwerkstatt testen","Jubel testen",345,111,-50,["Jubelwerkstatt"],140,34,ishuman),
 button("Jubelwerkstatt fertig","Jubel fertig · weiter",346,0,-150,["Jubelwerkstatt"],196,36,ishuman),
 button("Heldenwerkstatt Ausrüstung","Zur Schmiede",144,110,-109,["Heldenwerkstatt"],148,32,ishuman),
 button("Wegekunde üben","Gansenroute üben",147,-118,-12,["SchmiedeBeispiele"],154,36),
 *[button(("Schild" if kind==2 else "Stab")+" lernen",("Schild" if kind==2 else "Stab")+"-Beispiel",153+(kind-2)*3,-118+(kind-2)*236,48,["SchmiedeBeispiele"],154,32) for kind in (2,3)],
 button("Zauber prüfen","Beispiel testen",157,105,-150,["ZauberBeispiel"],180,30),
 button("Zauber zurück","Zu den Beispielen",158,-105,-150,["ZauberBeispiel"],170,30),
 *[button("Duell Richtung "+str(i),label,220+i,-196+(i-1)*55,-146,["DuellPlan"],49,32,duel=True) for i,label in enumerate(("↑","→","↓","←","Warten"),1)],
 button("Duell löschen","⌫",226,78,-146,["DuellPlan"],42,32,duel=True),
 button("Duell planen","Fertig",227,166,-146,["DuellPlan"],120,32,duel=True),
 button("Duell Übergabe","Bereit",228,0,-105,["DuellUebergabe"],140,40,duel=True),
 button("Duell weiter","Weiter",229,0,-150,["DuellErgebnis"],116,36,duel=True,conquest_label=True),
 button("Duell Schild","Fluchschutz",230,198,0,["DuellPlan"],76,36,lambda q:spell_plan_button(q,2),duel=True),
 button("Duell Stab","Rune ziehen",231,198,0,["DuellPlan"],76,36,lambda q:spell_plan_button(q,3),duel=True),
 button("Duell Code","Code",233,198,49,["DuellPlan"],76,32,duel=True),
 button("Duell Code übernehmen","Plan ersetzen",234,105,-135,["DuellCode"],180,36,lambda q:q.neg(q.eq(q.v("DuellCodeMeldung"),"Programm läuft ...")),duel=True),
 button("Duell Code zurück","Zurück",235,-105,-135,["DuellCode"],170,36,lambda q:q.neg(q.eq(q.v("DuellCodeMeldung"),"Programm läuft ...")),duel=True),
 hud_display("Duell Code Meldung","DuellCodeMeldung",["","Programm läuft ...","Programm nicht beendet.","Unbekannter Befehl.","Nur ein verfügbarer Zauber.","Bitte 1 bis 5 Befehle."],["DuellCode"],0,-79,400,34),
 button("Duell Zauber abbrechen","Normal",232,198,0,["DuellPlan"],76,36,lambda q:q.gt(q.v("DuellZauberWahl"),0),duel=True),
 hud_display("Duell Zauberwahl","DuellZauberWahl",[0,2,3],["DuellPlan"],198,-41,76,37,lambda n:"Durch Fluch|Pfeil wählen" if n==2 else "Rune ziehen|Pfeil wählen" if n==3 else "",when=lambda q:q.gt(q.v("DuellZauberWahl"),0)),
 button("Zur Werkstatt","Werkstatt",137,-162,-150,["SchmiedeHallo","SchmiedeBewegung","SchmiedeTanz","SchmiedeCode","SchmiedeLogik","SchmiedeMuster","SchmiedeText","GeistTextProbe","GeistProbe"],120,30,ishuman),
 button("Geist Platz zurück","Zur Karte",80,-162,-164,["GeistPlatz"],120,30,ishuman),
 button("Schmiede weiter","Rechnen schnell",81,150,-150,["SchmiedeBeispiele"],130,30,ishuman),
 button("Geist Logik","Logikgeist",131,0,-112,["SchmiedeBeispiele"],150,30,ishuman),
 button("Geist Muster","Tanzmuster",138,150,-112,["SchmiedeBeispiele"],130,30,ishuman),
 button("Geist Muster weiter","Tanzmuster",138,0,-150,["SchmiedeTanz"],130,30,lambda q:q.eq(q.v("GeistUebungOK"),1)),
 button("Geist Muster erzeugen","Ausprobieren",139,138,-150,["SchmiedeMuster"],160,30,ishuman),
 button("Geist Logik erzeugen","Ausprobieren",132,138,-150,["SchmiedeLogik"],160,30,ishuman),
 button("Ungeist Plus","+",133,-78,-25,["Ungeist"],140,40,lambda q:q.neg(q.eq(q.v("GeistArt"),LOGIC_KIND))),
 button("Ungeist Mal","×",134,78,-25,["Ungeist"],140,40,lambda q:q.lt(q.v("GeistArt"),3)),
 button("Ungeist Minus","−",134,78,-25,["Ungeist"],140,40,lambda q:q.eq(q.v("GeistArt"),PATTERN_KIND)),
 button("Ungeist UND","UND",133,-78,-25,["Ungeist"],140,40,lambda q:q.eq(q.v("GeistArt"),LOGIC_KIND)),
 button("Ungeist ODER","ODER",134,78,-25,["Ungeist"],140,40,lambda q:q.eq(q.v("GeistArt"),LOGIC_KIND)),
 button("Ungeist prüfen","Reparatur prüfen",135,-85,-145,["Ungeist"],175,32,ishuman),
 button("Ungeist aufgeben","Aufgeben",136,105,-145,["Ungeist"],125,32,ishuman),
 button("Schmiede Code","Üben",89,-1,-150,["SchmiedeBeispiele"],138,30,ishuman),
 button("Geist Rätselcode","4 Rechnen",91,150,-150,["SchmiedeHallo"],140,30,ishuman),
 button("Geist Bewegung","2 Bewegung",92,0,-115,["SchmiedeHallo"],132,28,ishuman),
 button("Geist Tanz","3 Tanz",93,146,-150,["SchmiedeBewegung"],140,30,lambda q:q.eq(q.v("GeistUebungOK"),1)),
 button("Geist Rechnen","4 Rechnen",94,146,-150,["SchmiedeTanz"],145,30,lambda q:q.eq(q.v("GeistUebungOK"),1)),
 button("Geist eigene Frage","5 Eigene Frage",95,0,-115,["SchmiedeCode","GeistProbe"],150,28,lambda q:q.eq(q.v("Hotseat"),1)),
 button("Geist Frage direkt","Fragegeist",95,-150,-112,["SchmiedeBeispiele"],130,30,lambda q:q.eq(q.v("Hotseat"),1)),
 button("Geist frei schmieden","Frei schmieden",140,-5,-150,["SchmiedeCode"],135,30,lambda q:q.eq(q.v("GeistMission"),1)),
 button("Geist Frage erzeugen","Frage testen",96,146,-150,["SchmiedeText"],150,30,ishuman),
 button("Geist Text testen","Antwort testen",97,0,-80,["GeistTextProbe"],170,38,ishuman),
 button("Geist Text ändern","Zur Frage",95,0,-150,["GeistTextProbe"],130,30,ishuman),
 button("Geist erzeugen","Ausprobieren",82,146,-150,["SchmiedeCode"],150,30,ishuman),
 button("Geist ändern","Code ändern",83,-8,-150,["GeistProbe"],140,30,ishuman),
 button("Geist stationieren","Stationieren",84,155,-150,["GeistProbe"],140,30,lambda q:q.both(q.eq(q.v("GeistTestRichtig"),1),q.eq(q.v("GeistTestFalsch"),1))),
 button("Tipp","Tipp",17,160,-135,["Aufgabe"],112,36,ishuman),
 button("Gegner leicht","Leicht",31,-165,-140,["Gegnerwahl"],106,38),
 button("Gegner normal","Normal",32,-55,-140,["Gegnerwahl"],106,38),
 button("Gegner schwer","Knifflig",33,55,-140,["Gegnerwahl"],106,38),
 button("Gegner verhext","Verhext",34,165,-140,["Gegnerwahl"],106,38),
 button("Stab im Rätsel","Stab: +2-Folge",347,0,-135,["Aufgabe"],116,36,staff_task),
 button("Muffin prüfen","Prüfen",67,0,-146,["Muffins"],116,34),
 button("Muffin Blume","Blume",8,-161,-146,["Muffins"],88,34),
 button("Muffin Tipp","Tipp",17,163,-146,["Muffins"],111,34,ishuman),
 button("Muffin aufgeben","Aufgeben",78,-181,137,["Muffins"],84,32),
 button("Gans Norden","↑",71,-158,-135,["Gans"],50,38),
 button("Gans Osten","→",72,-100,-135,["Gans"],50,38),
 button("Gans Süden","↓",73,-42,-135,["Gans"],50,38),
 button("Gans Westen","←",74,16,-135,["Gans"],50,38),
 button("Gans Neustart","Neu",75,162,55,["Gans"],90,30),
 button("Gans Programm","Mein Code",76,162,17,["Gans"],95,32),
 button("Gans prüfen","Prüfen",77,162,-21,["Gans"],90,32),
 button("Gans aufgeben","Aufgeben",78,-181,137,["Gans"],84,32),
 button("Gans Blume","Blume",8,162,-135,["Gans"],96,32,lambda q:q.eq(q.v("WegeTraining"),0)),
 button("Gans Tipp","Tipp",17,162,-98,["Gans"],96,30,lambda q:q.eq(q.v("WegeTraining"),0))]
targets += [basket(i) for i in range(1,4)]
def zahlen_duell_tafeln():
    cs=[costume("Z"+str(n),118,40,rect(1,1,116,38,PAPER,7,INK,1)+text(59,28,str(n),24,INK,700)) for n in range(1,31)]
    def body(q,nr):
        q.recv("render",[q.iff(phase(q,"ZahlenDuell"),[
            q.go(q.times(q.minus(nr(),2),148),-12),
            q.iff(q.eq(nr(),1),[q.costume(q.join("Z",q.v("ZahlZielBlau")))],[
                q.iff(q.eq(nr(),2),[q.costume(q.join("Z",q.v("ZahlWert")))],[q.costume(q.join("Z",q.v("ZahlZielRot")))])]),q.show()],[q.show(False)])])
    return clone_group("Zahlenduell Tafeln",3,cs,"Tafelnr",65,body,-148,-12,"Ziel Blau, gemeinsame Zahl, Ziel Rot teilen die Zahlenkostüme.")
def wort_duell_karten():
    # Static readable labels on each board. Native clones paint only the
    # actual owner/selection; a transparent field keeps the whole tile tappable.
    cs=[costume("F"+str(i),80,48,
        f'<rect x="1" y="1" width="78" height="46" rx="6" fill="{PAPER}" fill-opacity=".08"/>'+
        (rect(2,2,76,44,"none",5,color,3) if i else ""))
        for i,color in enumerate((INK,BLUE,RED,"#d59622"))]
    def body(q,nr):
        x=lambda:q.plus(-168,q.times(q.rep("operator_mod",NUM1=q.minus(nr(),1),NUM2=5),84))
        y=lambda:q.minus(20,q.times(("rep",q.new("operator_mathop",{"NUM":q.div(q.minus(nr(),1),5)},{"OPERATOR":["floor",None]})),52))
        q.recv("render",[q.iff(phase(q,"WortDuell"),[
            q.go(x(),y()),q.costume("F0"),
            q.iff(feldbit(q,q.v("WortAngriff"),nr()),[q.costume(q.join("F",q.v("DuellAngreifer")))],[
                q.iff(feldbit(q,q.v("WortAbwehr"),nr()),[q.costume(q.join("F",q.minus(3,q.v("DuellAngreifer"))))],[
                    q.iff(q.eq(q.v("WortWahl"),nr()),[q.costume("F3")])])]),q.show()],[q.show(False)])])
        q.hat("event_whenthisspriteclicked",[q.iff(q.both(q.eq(q.v("Klick"),0),mini_clickable(q)),[
            q.iff(phase(q,"WortDuell"),[q.set("Klick",q.plus(400,nr()))])])],y=160)
    return clone_group("Wortduell Teile",15,cs,"Teilnr",45,body,-168,20,"Wortbrücke: zwei freie Nachbarfelder bilden ein Wort und schließen an die eigene Seite an.")
def natur_duell_felder():
    cs=[]
    for sun in (0,1):
      for owner,color in enumerate(("#a7b5a0",BLUE,RED)):
        body=rect(1,1,68,49,"#f5dfa4" if sun else "#adc8ad",6,INK,1)
        if owner:
            body+=rect(3,3,64,45,"none",5,color,3)+path("M34 42V23M34 31L24 25M34 34L43 27","none","#36764a",2)
            if sun:body+=circle(34,17,9,"#f2c147",INK,1)+circle(34,17,4,"#7f582e",INK,.6)
            else:body+=path("M34 36Q10 10 29 10Q50 9 34 36Z","#438d53",INK,1)
        else:
            body+=text(35,21,"Sonne" if sun else "Schatten",12,INK,700)+text(35,37,"frei",11,INK)
        cs.append(costume(f"N{sun}-{owner}",70,51,body))
    def body(q,nr):
        sun=lambda:q.plus(0,feldbit(q,q.v("NaturSonne"),nr()))
        own=lambda:q.plus(q.plus(0,feldbit(q,q.v("NaturBlau"),nr())),q.times(2,feldbit(q,q.v("NaturRot"),nr())))
        x=lambda:q.plus(-74,q.times(q.rep("operator_mod",NUM1=q.minus(nr(),1),NUM2=3),74))
        y=lambda:q.minus(16,q.times(("rep",q.new("operator_mathop",{"NUM":q.div(q.minus(nr(),1),3)},{"OPERATOR":["floor",None]})),55))
        q.recv("render",[q.iff(phase(q,"NaturDuell"),[q.go(x(),y()),q.costume(q.join("N",q.join(sun(),q.join("-",own())))),q.show()],[q.show(False)])])
        q.hat("event_whenthisspriteclicked",[q.iff(q.both(q.eq(q.v("Klick"),0),q.both(phase(q,"NaturDuell"),mini_clickable(q))),[
            q.set("Klick",q.plus(370,nr()))])],y=160)
    return clone_group("Naturduell Felder",9,cs,"Beetnr",45,body,-74,16,"Licht und Besitzer jedes Beets sind öffentlich. Verbundpunkte nur zwischen eigenen Nachbarbeeten.")
def burg_runen():
    cs=[]
    for lit,fill,ink in ((0,"#efb648","#432611"),(1,"#63448a","#fff1d2")):
        for marked in (0,1):
            body=path("M9 2H43L50 9V41L43 48H9L2 41V9Z",fill,"#fff4b0" if marked else "#aaa0bc",3)
            body+=path("M26 8L34 16L26 30L18 16Z M19 16H33 M26 30V36","none",ink,2.4)
            body+=circle(26,41,2,ink)
            cs.append(costume(f"Rune {lit}{marked}",52,50,body))
    def scripts(q,nr):
        x=lambda:q.plus(-132,q.times(60,q.rep("operator_mod",NUM1=q.minus(nr(),1),NUM2=3)))
        y=lambda:q.minus(49,q.times(58,("rep",q.new("operator_mathop",{"NUM":q.div(q.minus(nr(),1),3)},{"OPERATOR":["floor",None]}))))
        q.recv("render",[q.iff(phase(q,"Burgsiegel","Burgbruch"),[
            q.go(x(),y()),
            q.costume(q.plus(1,q.plus(q.times(2,feldbit(q,q.v("BurgRunen"),nr())),q.either(phase(q,"Burgbruch"),q.eq(q.v("BurgLetzteRune"),nr()))))),
            q.show()],[q.show(False)])])
        q.hat("event_whenthisspriteclicked",[q.iff(q.both(q.eq(q.v("Klick"),0),q.both(phase(q,"Burgsiegel"),ishuman(q))),[
            q.set("Klick",q.plus(BURG_RUNE_ACTION,nr()))])],y=160)
    return clone_group("Burgrunen",9,cs,"Runennummer",45,scripts,-132,49,
        "Neun Runen teilen zwei Farben. Die Bühne wendet die geklickte Rune samt Kreuznachbarn.")

targets += [
    burg_runen(),
    hud_display("Runensiegel Tipptext","BurgTipp",[1,2],["Burgsiegel"],125,-59,172,46,
        lambda n:"Die Mitte ändert fünf Runen.|Eine Ecke ändert nur drei." if n==1 else
        "Zweimal dieselbe Rune|hebt den Wechsel auf.",when=lambda q:q.gt(q.v("BurgTipp"),0)),
    hud_display("Runensiegel Toröffnung","BurgRunen",[0],["Burgbruch"],125,-55,172,38,
        lambda _: "Das Tor springt auf!"),
    button("Runensiegel Reset","Zurücksetzen",BURG_RESET,-138,-132,["Burgsiegel"],120,35,ishuman),
    button("Runensiegel Tipp","Tipp",BURG_HINT,0,-132,["Burgsiegel"],120,35,ishuman),
    button("Runensiegel Rückzug","Rückzug",BURG_RETREAT,138,-132,["Burgsiegel"],120,35,ishuman),
]
targets += [muffin_duel_owners(),muffin_portions(),mengen_behaelter()]

_who=lambda side,solo:("Blau" if side==1 else "Antibald" if solo else "Rot")
targets += [
 # Shared by the site duels (Muffinbank, Gansenpost); only the place differs.
 hud_display("Ortsduell Anzeige","OrtsduellAnzeige",range(1,9),list(ORTS_PHASES),0,58,236,24,
    lambda n:(_who(1+(n-1)%2,n>4)+(" ist am Zug" if (n-1)%4<2 else " gewinnt das Duell")),places=[("MuffinDuell",0,58),("GansenDuell",0,72),*[(ph,0,72) for ph in MINI_PHASES]]),
 hud_display("Ortsduell Rolle","DuellAngreifer",[1,2],list(ORTS_PHASES),-172,58,100,32,
    lambda n:("Blau" if n==1 else "Rot")+" greift an|Gleichstand: "+("Rot" if n==1 else "Blau"),places=[("MuffinDuell",-172,58),("GansenDuell",-172,72),*[(ph,-172,72) for ph in MINI_PHASES]]),
 hud_display("Ortsduell Stand","OrtsduellStand",[a*10+c for a in range(6) for c in range(6)],list(ORTS_PHASES),172,58,100,24,
    lambda n:f"Blau {n//10} : {n%10} Rot",places=[("MuffinDuell",172,58),("GansenDuell",172,72),*[(ph,172,72) for ph in MINI_PHASES]]),
 hud_display("Muffinduell Letzter Zug","MuffinDuellLetzter",[i*10+n for i in range(1,4) for n in sorted(set(MUFFIN_PORTIONS))],["MuffinDuell"],0,-95,300,22,
    lambda n:f"Letzter Zug: {n%10} in Korb {n//10}",when=lambda q:q.both(q.gt(q.v("MuffinDuellLetzter"),0),q.eq(q.v("MuffinDuellMeldung"),""))),
 hud_display("Muffinduell Meldung","MuffinDuellMeldung",["","Wähle zuerst eine Portion.","Diese Portion passt nicht in diesen Korb."],["MuffinDuell"],0,-95,300,22),
 button("Muffinduell weiter","Weiter",259,0,-128,["MuffinDuell"],116,36,lambda q:q.eq(q.v("MuffinDuellEnde"),1),duel=True,conquest_label=True)]
targets += [gans_duel_letters(),gans_duel_geese(),gans_duel_cells(),
 hud_display("Gansenduell Letzter Zug","GansDuellLetzter",[side*10+d for side in (1,2) for d in range(4)],["GansenDuell"],0,-93,300,22,
    lambda n:("Blau" if n//10==1 else "Rot")+(" wartet." if n%10==0 else f" fliegt {n%10} "+("Feld." if n%10==1 else "Felder.")),
    when=lambda q:q.both(q.gt(q.v("GansDuellLetzter"),0),q.eq(q.v("GansDuellMeldung"),""))),
 hud_display("Gansenduell Meldung","GansDuellMeldung",["","Querflug","Windweite","Hindernis"],["GansenDuell"],0,-93,300,22,
    lambda n:{"":"","Querflug":"Fliege geradeaus, nicht schräg.","Windweite":"Das ist weiter als die Windweite.","Hindernis":"Felsen, Gans oder fremde Station sperren."}[n],
    choose=lambda q:[q.iff(q.both(q.neg(q.eq(q.v("GansDuellDX"),0)),q.neg(q.eq(q.v("GansDuellDY"),0))),[q.costume("VQuerflug")],[q.iff(q.gt(q.v("GansDuellLaenge"),q.v("GansDuellWind")),[q.costume("VWindweite")],[q.costume("VHindernis")])])]),
 hud_display("Gansenduell Runden","GansDuellRunden",range(0,gansenduell.ZUEGE+1),["GansenDuell"],192,0,64,58,
    lambda n:"Noch|"+str(n)+"|"+("Runde" if n==1 else "Runden")),
 hud_display("Gansenduell Wind","GansDuellWind",[2,3],["GansenDuell"],-192,0,64,58,
    lambda n:"Wind:|"+str(n)+" Felder",when=lambda q:q.eq(q.v("GansDuellEnde"),0)),
 button("Gansenduell warten","Warten",316,0,-130,["GansenDuell"],116,36,gans_duel_clickable,duel=True),
 button("Gansenduell weiter","Weiter",279,0,-130,["GansenDuell"],116,36,lambda q:q.eq(q.v("GansDuellEnde"),1),duel=True,conquest_label=True)]
targets += [
 button("Kampfarten öffnen","Kartenhilfe",342,-41,167,["Karte"],68,22,ishuman),
 button("Kampfarten zurück","Zur Karte",343,0,-150,["Kampfarten"],120,34,ishuman),
 hud_display("Ortskampf Runden","MiniRunde",range(4),["ZahlenDuell","NaturDuell"],0,39,112,22,
    lambda n:"Noch "+str(n)+(" Runde" if n==1 else " Runden"),places=[("NaturDuell",169,15),("ZahlenDuell",0,39)]),
 hud_display("Ortskampf Meldung","MiniMeldung",range(8),list(MINI_PHASES),0,-132,430,23,
    lambda n:{0:"",1:"Nur ganze Zahlen von 1 bis 30.",2:"Wähle zwei Nachbarfelder.",3:"Kein Brückenwort oder kein Anschluss.",4:"Dieses Feld ist schon besetzt.",5:"Beet muss frei sein und zur Sonnensaat/Schattensaat passen.",6:"Rundenpunkt für Blau.",7:"Rundenpunkt für Rot."}[n],when=lambda q:q.gt(q.v("MiniMeldung"),0)),
 button("Ortskampf weiter","Weiter",349,0,-158,list(MINI_PHASES),116,28,lambda q:q.eq(q.v("MiniEnde"),1),duel=True,conquest_label=True),
 zahlen_duell_tafeln(),
 hud_display("Zahl Rest","ZahlRest",range(5),["ZahlenDuell"],0,-46,150,22,lambda n:"Noch "+str(n)+" Züge"),
 *[button("Zahlenzug "+str(i),op,350+i,-176+(i-1)*88,-89,["ZahlenDuell"],82,46,mini_clickable,duel=True) for i,op in enumerate(ok.ZAHL_OPS,1)],
 wort_duell_karten(),
 natur_duell_felder(),
 hud_display("Natur Saat","NaturSaat",[0,1],["NaturDuell"],-175,-20,108,66,lambda n:"Saat: Sonnenblume|Sonne" if n else "Saat: Farn|Schatten"),
 button("Natur passen","Passen",380,175,-45,["NaturDuell"],108,32,
    lambda q:q.both(mini_clickable(q),q.eq(q.v("NaturFrei"),0)),duel=True)]
targets += [button("Korb minus "+str(i),"−",63+i,-136+(i-1)*136-30,-59,["Muffins"],48,30) for i in range(1,4)]
targets += [button("Korb plus "+str(i),"+",60+i,-136+(i-1)*136+30,-59,["Muffins"],48,30) for i in range(1,4)]
targets += [answer_sprite(i) for i in range(1,4)]
targets += [logical_cards()]
targets += [
    button("Logik prüfen","Prüfen",205,-153,-151,["Logical"],96,36,ishuman),
    button("Logik Tipp","Tipp",206,-51,-151,["Logical"],96,36,ishuman),
    button("Logik Blume","Blume",8,51,-151,["Logical"],96,36,ishuman),
    button("Logik aufgeben","Aufgeben",207,153,-151,["Logical"],96,36,ishuman),
    hud_display("Logik Rückmeldung","LogikFehler",range(6),["Logical"],183,135,80,40,
        lambda n:"" if n==0 else "Alles|passt!" if n==5 else "Prüfe|Regel "+str(n)),
    hud_display("Logik Denkhilfe","Hinweis",["",*[help_for(p) for p,_ in LOGICALS.values()]],["Logical"],0,-104,420,48,hint=True)
]
targets += [
 hud_display("Gegner-Zugmeldung","GegnerAnzeige",range(1,8),["Reise"],0,-164,420,28,
    lambda n:("Antibald ist am Zug","Antibald zieht","Antibald greift an",
              "Ort erobert","Angriff abgewehrt","Stätte erreicht","Kein Zug möglich")[n-1],
    when=lambda q:q.gt(q.v("GegnerAnzeige"),0)),
 round_display(),round_digits(),
 public_gear("Eigene Ausrüstung","Eigen",30,167,68,22),
 public_gear("Gegner Ausrüstung Karte","Karte",207,167,60,22),
 public_gear("Gegner Ausrüstung Duell","Duell",-198,-25,76,34),
  *[arena_rune(i,cell) for i,cell in enumerate(DUEL_RUNES,1)],
  *[arena_curse(i) for i in range(1,MAX_FLUECHE+1)],
  arena_plan_slots(),arena_review_slots(),
  hud_display("Duell Arena","DuellArena",range(1,len(ARENEN)+1),["DuellPlan","DuellAuflösung","DuellErgebnis"],-198,40,76,34,lambda n:ARENEN[n-1][0].replace(" ","|")),
  hud_display("Duell Planer","DuellPlaner",[1,2],["DuellPlan","DuellUebergabe"],176,-103,84,25,lambda n:"Blau plant" if n==1 else "Rot plant"),
  hud_display("Duell Punkte Blau","DuellBlauPunkte",range(4),["DuellAuflösung","DuellErgebnis"],-153,-105,110,28,lambda n:"Blau: "+str(n)),
  hud_display("Duell Punkte Rot","DuellRotPunkte",range(4),["DuellAuflösung","DuellErgebnis"],153,-105,110,28,lambda n:"Rot: "+str(n)),
  hud_display("Duell Gewinner","DuellSieger",[1,2],["DuellErgebnis"],0,-105,182,28,lambda n:("Blau" if n==1 else "Rot")+" gewinnt"),
  hud_display("Werkstatt Rückmeldung","WerkstattMeldung",["","Gans am Ziel!"],["SchmiedeBeispiele"],-118,-48,150,22),
 hud_display("Zuganzeige","Spieler",[1,2],["Karte"],-120,167,84,22,lambda n:"Blau am Zug" if n==1 else "Rot am Zug"),
 hud_display("Reiseanzeige","Spieler",[1,2],["Reise"],-120,167,84,22,lambda n:"Blau zieht" if n==1 else "Rot zieht"),
 hud_display("Blauer Besitz","Blau",range(N-1),["Karte","Reise"],94,167,52,22,lambda n:"Blau "+str(n)),
 hud_display("Roter Besitz","Rot",range(N-1),["Karte","Reise"],150,167,52,22,lambda n:"Rot "+str(n)),
 hud_display("Endergebnis Blau","Blau",range(N-1),["Ende"],-85,-78,134,30,lambda n:"Blau: "+str(n)+" Orte"),
 hud_display("Endergebnis Rot","Rot",range(N-1),["Ende"],85,-78,134,30,lambda n:"Rot: "+str(n)+" Orte"),
 map_hint(),magic_flash(),repair_context(),
 hud_display("Wort-Rückmeldung","Wortmeldung",["","Schon gefunden","Neues Wort","Anderes Wort probieren","Mindestens 3 Buchstaben","Mittlerer Buchstabe fehlt","Nicht in unserer Wortliste"],["Karte"],0,-164,168,21,lambda x:"+1 Honig · neues Wort" if x=="Neues Wort" else x),
 hud_display("Blumenname","BlumenNr",range(1,len(FLOWERS)+1),["Blume"],0,111,220,34,lambda n:FLOWER_NAMES[n-1]+" · "+str(n)+"/"+str(len(FLOWERS))+"|Mitte dabei · mind. 3 Buchstaben"),
 hud_display("Blumen-Rückmeldung","Wortmeldung",["","Schon gefunden","Neues Wort","Anderes Wort probieren","Mindestens 3 Buchstaben","Mittlerer Buchstabe fehlt","Nicht in unserer Wortliste"],["Blume"],0,-98,200,22,lambda x:"+1 Honig · neues Wort" if x=="Neues Wort" else x),
 hud_display("Aufgabenhinweis","Hinweis",["","Alle Körbe gleich voll? Ist der Vorrat leer?","Zähle je drei Muffins pro Korb. Was bleibt übrig?","Gib jedem Korb reihum einen. Stoppe vor einer ungleichen Runde.",*STAFF_HINTS,*[t[4] for k,t in enumerate(TASKS,1) if k not in LOGICALS]],["Aufgabe","Muffins"],0,-91,420,39,
     places=[("Aufgabe",0,-91),("Muffins",0,-101)],hint=True),
 # Shared route hints for Gansenpost and optional training.
 hud_display("Gans-Hinweis","Hinweis",["","Weiche aus. Plane bis zum Ziel.","Welche Reihe führt am Felsen vorbei?"],["Gans"],-54,-99,300,28,when=lambda q:q.eq(q.v("GansMeldung"),""),hint=True),
 hud_display("Gans-Rückmeldung","GansMeldung",["","Die Gans ist noch nicht am Ziel.","Weg gesperrt!","Richtung unbekannt.","Programm gestoppt. Prüfe Schleifen."],["Gans"],-54,-99,300,28),
 hud_display("Weltwandel","WeltWandel",["","Entgeistert","Begeistert"],["Feedback"],0,-72,340,25,
    lambda x:("Antibald entgeistert die Stätte." if x=="Entgeistert" else "Begeistert! Die Stätte gehört dir." if x=="Begeistert" else "")),
 hud_display("Ungeist Rechenauftrag","GeistArt",[1,2],["Ungeist"],0,44,350,28,lambda n:"2 ? 3 soll "+("5" if n==1 else "6")+" ergeben.",when=lambda q:q.lt(q.v("GeistArt"),3)),
 hud_display("Ungeist Musterauftrag","GeistFrage",list(PATTERN_PROMPTS),["Ungeist"],0,44,350,28,when=lambda q:q.eq(q.v("GeistArt"),PATTERN_KIND)),
 hud_display("Ungeist Musteroperator","UngeistWahl",[1,2],["Ungeist"],0,9,180,25,lambda n:"Schritt: "+("+" if n==1 else "−"),when=lambda q:q.eq(q.v("GeistArt"),PATTERN_KIND)),
 hud_display("Ungeist Musterergebnis","UngeistIst",range(-14,21),["Ungeist"],0,-76,240,28,lambda n:"Programm endet bei "+str(n),when=lambda q:q.eq(q.v("GeistArt"),PATTERN_KIND)),
 hud_display("Ungeist Logikauftrag","GeistFrage",list(LOGIC_PROMPTS),["Ungeist"],0,44,350,28,lambda x:x.replace(" UND "," ? "),when=lambda q:q.eq(q.v("GeistArt"),LOGIC_KIND)),
 ungeist_testzahlen(),
 hud_display("Ungeist Rechenoperator","UngeistWahl",[1,2],["Ungeist"],0,9,130,26,lambda n:"Programm: "+("+" if n==1 else "×"),when=lambda q:q.lt(q.v("GeistArt"),3)),
 hud_display("Ungeist Logikoperator","UngeistWahl",[1,2],["Ungeist"],0,-63,180,25,lambda n:"Programm: "+("UND" if n==1 else "ODER"),when=lambda q:q.eq(q.v("GeistArt"),LOGIC_KIND)),
 hud_display("Ungeist Rechenergebnis","UngeistIst",[5,6],["Ungeist"],0,-76,240,28,lambda n:"Test ergibt "+str(n),when=lambda q:q.lt(q.v("GeistArt"),3)),
 hud_display("Ungeist Logikergebnis","UngeistIst",range(4),["Ungeist"],0,-96,350,28,lambda n:str(n)+" von 3 Zahlen kommen durch",when=lambda q:q.eq(q.v("GeistArt"),LOGIC_KIND)),
 hud_display("Geist-Platz-Rückmeldung","GeistMeldung",["Wähle deinen Ort. Dein Geist bleibt dort.","Vorhandene Wache wird ersetzt."],["GeistPlatz"],0,-139,460,22),
 hud_display("Geist-Lösung","GeistFrage",list(spirit_explanations()),["Feedback"],0,-54,390,27,
    format_value=lambda prompt:spirit_explanations()[prompt],
    when=lambda q:q.both(q.eq(("rep",q.new("looks_backdropnumbername",fields={"NUMBER_NAME":["name",None]})),"GeistAbwehr"),q.neg(q.eq(q.v("GeistArt"),3)))),
 hud_display("Geist-Rätsel","GeistFrage",[f"{a} {op} {c} = ?" for a in range(1,10) for c in range(1,10) for op in ("+","×")]+list(LOGIC_PROMPTS)+list(PATTERN_PROMPTS),["GeistProbe","GeistDuell","WerkGeist"],0,48,320,29,when=lambda q:q.either(q.neg(phase(q,"WerkGeist")),q.eq(q.v("WerkMeldung"),3)),places=[("GeistProbe",0,48),("GeistDuell",0,48),("WerkGeist",0,-83)]),
 hud_display("Geist-Rückmeldung","GeistMeldung",["","Jetzt finde die richtige Zahl.","Probiere eine richtige und eine falsche Zahl.","Aufgabe ungültig. Prüfe Zahlen und Regel.","Mission: Ändere GeistArt auf 2 (Mal).","Richtige Antwort erkannt.","Prüfprogramm erkennt die richtige Antwort nicht.","Falsche Antwort erkannt.","Prüfprogramm akzeptiert eine falsche Antwort.","Geschafft! Setze deinen Geist ein.","Geschafft! Deine Übungsfrage funktioniert.","Falsche Antwort erkannt. Teste die richtige.","Dein Programm akzeptiert die falsche Antwort.","Frage und kurze Antwort prüfen.","Richtige Antwort nicht erkannt.","Falsche Antwort akzeptiert.","Wähle deinen Ort. Dein Geist bleibt dort.","Wähle deinen Ort. Dein Geist bleibt dort.","Erobere zuerst eine Lernstätte.","Programm gestoppt. Prüfe deine Schleifen."],["GeistProbe"],0,-80,420,32),
 hud_display("Geist-Text-Rückmeldung","GeistMeldung",["","Jetzt finde die richtige Zahl.","Probiere eine richtige und eine falsche Zahl.","Aufgabe ungültig. Prüfe Zahlen und Regel.","Mission: Ändere GeistArt auf 2 (Mal).","Richtige Antwort erkannt.","Prüfprogramm erkennt die richtige Antwort nicht.","Falsche Antwort erkannt.","Prüfprogramm akzeptiert eine falsche Antwort.","Geschafft! Setze deinen Geist ein.","Geschafft! Deine Übungsfrage funktioniert.","Falsche Antwort erkannt. Teste die richtige.","Dein Programm akzeptiert die falsche Antwort.","Frage und kurze Antwort prüfen.","Richtige Antwort nicht erkannt.","Falsche Antwort akzeptiert.","Wähle deinen Ort. Dein Geist bleibt dort.","Wähle deinen Ort. Dein Geist bleibt dort.","Erobere zuerst eine Lernstätte.","Programm gestoppt. Prüfe deine Schleifen."],["GeistTextProbe"],0,-122,420,30),
 hud_display("Geist-Code-Rückmeldung","GeistMeldung",["","Jetzt finde die richtige Zahl.","Probiere eine richtige und eine falsche Zahl.","Aufgabe ungültig. Prüfe Zahlen und Regel.","Mission: Ändere GeistArt auf 2 (Mal).","Richtige Antwort erkannt.","Prüfprogramm erkennt die richtige Antwort nicht.","Falsche Antwort erkannt.","Prüfprogramm akzeptiert eine falsche Antwort.","Geschafft! Setze deinen Geist ein.","Geschafft! Deine Übungsfrage funktioniert.","Falsche Antwort erkannt. Teste die richtige.","Dein Programm akzeptiert die falsche Antwort.","Frage und kurze Antwort prüfen.","Richtige Antwort nicht erkannt.","Falsche Antwort akzeptiert.","Wähle deinen Ort. Dein Geist bleibt dort.","Wähle deinen Ort. Dein Geist bleibt dort.","Erobere zuerst eine Lernstätte.","Programm gestoppt. Prüfe deine Schleifen."],["SchmiedeCode","SchmiedeLogik","SchmiedeMuster"],0,-86,420,24),
 hud_display("Geist-Frage-Rückmeldung","GeistMeldung",["","Jetzt finde die richtige Zahl.","Probiere eine richtige und eine falsche Zahl.","Aufgabe ungültig. Prüfe Zahlen und Regel.","Mission: Ändere GeistArt auf 2 (Mal).","Richtige Antwort erkannt.","Prüfprogramm erkennt die richtige Antwort nicht.","Falsche Antwort erkannt.","Prüfprogramm akzeptiert eine falsche Antwort.","Geschafft! Setze deinen Geist ein.","Geschafft! Deine Übungsfrage funktioniert.","Falsche Antwort erkannt. Teste die richtige.","Dein Programm akzeptiert die falsche Antwort.","Frage und kurze Antwort prüfen.","Richtige Antwort nicht erkannt.","Falsche Antwort akzeptiert.","Wähle deinen Ort. Dein Geist bleibt dort.","Wähle deinen Ort. Dein Geist bleibt dort.","Erobere zuerst eine Lernstätte.","Programm gestoppt. Prüfe deine Schleifen."],["SchmiedeText"],0,-113,420,28),
 muffin_stock(),flower_collection(),word_glyphs()]
targets += [petal_center(),petals()]
def monitor(n,x,y):
    return dict(id=VID[n],mode="default",opcode="data_variable",params={"VARIABLE":n},spriteName=None,value=VARS[n],width=0,height=0,x=x,y=y,visible=False,sliderMin=0,sliderMax=100,isDiscrete=True)
monitors=[monitor(n,x,y) for n,x,y in [("Runde",4,29),("Spieler",100,29),("Blau",330,29),("Rot",402,29),("Sieg",165,180),("Wort",42,308),("Wortmeldung",205,308),("Hinweis",95,275),("Ziel",190,135),("MuffinVorrat",180,102),("GansMeldung",55,266),("GeistFrage",155,125),("GeistMeldung",30,280)]]
monitors.append(dict(id=LID["Gefundene Wörter"],mode="list",opcode="data_listcontents",params={"LIST":"Gefundene Wörter"},spriteName=None,value=[],width=350,height=185,x=65,y=112,visible=False))
# Compact and consistently ordered workspaces for the remaining figures.
# Lesson figures keep their teaching stack first, with the answer checker
# immediately below. The stage uses its separately packed layout.
def arrange_other_targets():
    for t in targets[1:]:
        blocks=t["blocks"]
        roots=[k for k,n in blocks.items() if isinstance(n,dict) and n["topLevel"]]
        if not roots: continue
        def name(k):
            n=blocks[k]
            if n["opcode"]=="procedures_definition":
                return blocks[n["inputs"]["custom_block"][1]]["mutation"]["proccode"]
            return ""
        if t["name"].startswith("12 Gans "):
            preferred=["Meine Gansenroute","Antibalds Gansenroute"]
            roots.sort(key=lambda k:preferred.index(name(k)) if name(k) in preferred else 2)
        if t["name"].startswith("11 Duell "):
            roots.sort(key=lambda k:0 if name(k)=="Mein Duellprogramm" else 1 if name(k)=="Mein Runenbogen" else 2)
        # Leave a clear canvas below the child's definition. Native game
        # connections live in separate columns, not in the child's build area.
        if t["name"].startswith(("Mein Geist ","Mein Schild ","Mein Stab ","Mein Werk ")):
            main=roots[0]
            assert blocks[main]["opcode"]=="procedures_definition"
            blocks[main].update(x=24,y=132)
            if cid:=blocks[main].get("comment"):
                t["comments"][cid].update(x=340,y=132)
            columns=[[],[]]
            heights=[24,24]
            widths=[0,0]
            for k in roots[1:]:
                w,h=stack_extent(blocks,k)
                c=min(range(2),key=lambda j:heights[j])
                columns[c].append((k,heights[c],w,h))
                heights[c]+=max(h,110)+40
                widths[c]=max(widths[c],w)
            x=1050
            for c,col in enumerate(columns):
                for k,y,w,h in col:
                    blocks[k].update(x=x,y=y)
                x+=widths[c]+80
            continue
        y=24
        for i,k in enumerate(roots):
            blocks[k].update(x=24,y=y)
            w,h=stack_extent(blocks,k)
            if t["name"].startswith("12 Gans ") and i<2:
                cid="c_"+k
                t["comments"][cid]=dict(blockId=k,x=24+w+24,y=y,width=210,height=80,minimized=False,
                    text="Gehe: Norden, Osten, Süden, Westen. Ändere einen Wegbefehl und teste." if i==0 else "Antibald hat den Weg verändert. Passe diese Route den Felsen an.")
                blocks[k]["comment"]=cid
            if cid:=blocks[k].get("comment"):
                # The note stays attached to its native script and cannot
                # cover its own stack. Children can open it via its icon.
                t["comments"][cid].update(x=24+w+24,y=y)
            y+=max(h,110)+40
arrange_other_targets()
project=dict(targets=targets,monitors=monitors,extensions=[],meta={"semver":"3.0.0","vm":"0.2.0","agent":"Geistreiche 2.0 native generator"})
# Validate all block references and assets before deterministic output.
for t in targets:
    ids=t["blocks"]
    for k,node in ids.items():
        for key in ("next","parent"):
            assert node[key] is None or node[key] in ids,(t["name"],k,key,node[key])
        if node["next"]:assert ids[node["next"]]["parent"]==k,(t["name"],k,"next parent")
        for inp in node["inputs"].values():
            if isinstance(inp[1],str):
                assert inp[1] in ids,(t["name"],k,inp)
                assert ids[inp[1]]["parent"]==k,(t["name"],k,"input parent",inp)
    for c in t["costumes"]+t["sounds"]:assert c["md5ext"] in ASSETS
def compact_variable_inputs(target):
    """Serialize nested variable reporters as the native SB3 primitive
    [12, name, id] – the form Scratch itself saves. Keeps project.json below
    Scratch's 5 MB online limit; the block graph is validated above first."""
    blocks=target["blocks"];removed=set()
    for parent,node in blocks.items():
        for inp in node["inputs"].values():
            ref=inp[1]
            if not isinstance(ref,str) or blocks[ref]["opcode"]!="data_variable":continue
            reporter=blocks[ref]
            assert inp[0]==3 and reporter["parent"]==parent,(target["name"],parent)
            assert not reporter["topLevel"] and reporter["next"] is None and not reporter["inputs"] and not reporter.get("comment")
            assert ref not in removed
            name,vid=reporter["fields"]["VARIABLE"]
            assert vid in target["variables"] or vid in targets[0]["variables"],(target["name"],name)
            inp[1]=[12,name,vid];removed.add(ref)
    for ref in removed:del blocks[ref]
    return len(removed)
COMPACTED=sum(compact_variable_inputs(t) for t in targets)
# SB3 permits absent input and field maps. Scratch hydrates them as empty
# maps on import. Omit only empty maps after checking the native block graph.
for target in targets:
    for block in target["blocks"].values():
        for key in ("fields", "inputs"):
            if not block[key]:
                del block[key]
outfile=ROOT/"Geistreiche.sb3"
with zipfile.ZipFile(outfile,"w",compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
    for name,data in [("project.json",json.dumps(project,ensure_ascii=False,separators=(",",":")).encode()),*sorted(ASSETS.items())]:
        zi=zipfile.ZipInfo(name,(1980,1,1,0,0,0));zi.compress_type=zipfile.ZIP_DEFLATED;zi.external_attr=0o644<<16
        z.writestr(zi,data,compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
print(f"{outfile.name}: {len(targets)} targets, {sum(len(t['blocks']) for t in targets)} native blocks (+{COMPACTED} variable inputs), {len(ASSETS)} assets, sha256={hashlib.sha256(outfile.read_bytes()).hexdigest()}")
