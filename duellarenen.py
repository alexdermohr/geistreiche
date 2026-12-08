"""Bann-Duell: öffentliche Arenen und unabhängiger Referenzsimulator.

Der Simulator bildet die native Regie in build.py Schritt für Schritt nach
(Duellschritt berechnen, Runen sichern, Gleichzeitige Duellroute ausführen).
Er dient ausschließlich Build-Zeit-Analyse und Tests; im Spiel entscheidet
allein die native Scratch-Regie.

Befehle: 1 hoch, 2 rechts, 3 runter, 4 links, 5 warten; 6–9 Schild + Richtung,
10–13 Stab + Richtung, 14–29 Runenbogen (zwei Richtungen, nach einem Warten).
"""
from itertools import permutations

BREITE, HOEHE = 5, 3
START = (6, 10)  # Blau links, Rot rechts – unabhängig von der Angreiferrolle
SCHRITTE = 5

# Alle Arenen sind punktsymmetrisch (Feld c <-> 16-c), damit keine Farbe
# bevorzugt wird. Die Runen stehen immer in der Mittelspalte: Die vollständige
# Analyse aller punktsymmetrischen Aufstellungen ergab nur dort einen echten
# Angriffswert (ca. 1/3 im Gleichgewicht); sonst hält der Verteidiger fast
# sicher. Abwechslung entsteht durch die Fluchfelder.
RUNEN = (3, 8, 13)
ARENEN = (
    # (Name, Fluchfelder)
    ("Klassische Arena", (2, 14)),
    ("Spiegelarena", (4, 12)),
    ("Eckenfluch", (1, 15)),
    ("Offene Arena", ()),
    ("Torarena", (5, 11)),
    ("Doppelfluch", (1, 15, 4, 12)),
)
MAX_FLUECHE = 4


def richtung(d):
    return {1: (0, -1), 2: (1, 0), 3: (0, 1), 4: (-1, 0)}.get(d, (0, 0))


def kandidat(feld, d, flueche, schutz=False):
    """Duellschritt berechnen: Rand und Fluch lassen die Figur stehen."""
    dx, dy = richtung(d)
    x, y = (feld - 1) % BREITE + dx, (feld - 1) // BREITE + dy
    if not (0 <= x < BREITE and 0 <= y < HOEHE):
        return feld
    neu = y * BREITE + x + 1
    if not schutz and neu in flueche:
        return feld
    return neu


def bogen_gueltig(code):
    if not (14 <= code <= 29) or code != int(code):
        return False
    a, b = 1 + (code - 14) // 4, 1 + (code - 14) % 4
    return (a - b) % 4 != 2


def bogen_code(a, b):
    return 14 + 4 * (a - 1) + b - 1


def drehe(plan):
    """Punktspiegelung eines Plans (Blau-Sicht <-> Rot-Sicht)."""
    m = {1: 3, 3: 1, 2: 4, 4: 2, 5: 5}
    out = []
    for c in plan:
        if c <= 5:
            out.append(m[c])
        elif c <= 9:
            out.append(5 + m[c - 5])
        elif c <= 13:
            out.append(9 + m[c - 9])
        else:
            a, b = 1 + (c - 14) // 4, 1 + (c - 14) % 4
            out.append(bogen_code(m[a], m[b]))
    return tuple(out)


def simuliere(plan_blau, plan_rot, flueche, magie=((0, 0), (0, 0)), runen=RUNEN, verlauf=False):
    """Gibt (Punkte Blau, Punkte Rot) zurück.

    magie[seite] = (Schild verfügbar, Stab verfügbar) – angelegt UND gelernt.
    """
    ort = list(START)
    besitzer = [0] * len(runen)
    genutzt = [0, 0]
    plaene = (tuple(plan_blau), tuple(plan_rot))
    schritte = []
    for s in range(SCHRITTE):
        vorschlag, ziel = [0, 0], [0, 0]
        for seite in (0, 1):
            plan = plaene[seite]
            feld = ort[seite]
            befehl = plan[s] if len(plan) > s else 5
            r, schutz = befehl, False
            schild, stab = magie[seite]
            if 6 <= befehl <= 9:
                if not genutzt[seite] and schild:
                    genutzt[seite] = 1
                    r, schutz = befehl - 5, True
                else:
                    r = 5
            if 10 <= befehl <= 13:
                if not genutzt[seite] and stab:
                    genutzt[seite] = 1
                    r = befehl - 9
                else:
                    r = 5
            if befehl > 13:
                neu = feld
                if (bogen_gueltig(befehl) and s > 0 and plan[s - 1] == 5
                        and not genutzt[seite] and stab):
                    genutzt[seite] = 1
                    a, b = 1 + (befehl - 14) // 4, 1 + (befehl - 14) % 4
                    m = kandidat(feld, a, flueche)
                    if m != feld:
                        z = kandidat(m, b, flueche)
                        if z != m:
                            ziel[seite] = z
            else:
                neu = kandidat(feld, r, flueche, schutz)
                if 10 <= befehl <= 13 and r < 5:
                    ziel[seite], neu = neu, feld
            vorschlag[seite] = neu
        if not (vorschlag[0] == vorschlag[1] or
                (vorschlag[0] == ort[1] and vorschlag[1] == ort[0])):
            ort = vorschlag
        for i, zelle in enumerate(runen):
            if besitzer[i] == 0:
                if ort[0] == zelle:
                    besitzer[i] = 1
                if ort[1] == zelle:
                    besitzer[i] = 2
        for i, zelle in enumerate(runen):
            if besitzer[i] == 0 and ziel[0] != ziel[1]:
                if ziel[0] == zelle:
                    besitzer[i] = 1
                if ziel[1] == zelle:
                    besitzer[i] = 2
        schritte.append((tuple(ort), tuple(besitzer)))
    punkte = (besitzer.count(1), besitzer.count(2))
    return (punkte, schritte) if verlauf else punkte


def sieger(punkte, angreifer):
    if punkte[0] > punkte[1]:
        return 1
    if punkte[1] > punkte[0]:
        return 2
    return 3 - angreifer


def alle_plaene():
    out = [()]
    for _ in range(SCHRITTE):
        out = [p + (d,) for p in out for d in range(1, 6)]
    return out


def kuerzester_weg(start, ziel, flueche):
    """Breitensuche; liefert eine Befehlsfolge (deterministisch hoch, rechts, runter, links)."""
    vorher = {start: None}
    q = [start]
    for a in q:
        if a == ziel:
            break
        for d in (1, 2, 3, 4):
            n = kandidat(a, d, flueche)
            if n != a and n not in vorher:
                vorher[n] = (a, d)
                q.append(n)
    if ziel not in vorher:
        return None
    weg, c = [], ziel
    while vorher[c]:
        c, d = vorher[c]
        weg.append(d)
    return weg[::-1]


def naive_routen(flueche, start=START[1]):
    """Antibalds leichte Routen: kürzeste Wege zu den Runen in fester Reihenfolge."""
    routen = []
    for reihenfolge in permutations(RUNEN):
        feld, plan = start, []
        for rune in reihenfolge:
            weg = kuerzester_weg(feld, rune, flueche)
            if weg is None:
                break
            plan += weg
            feld = rune
        plan = tuple((plan + [5] * SCHRITTE)[:SCHRITTE])
        if plan not in routen:
            routen.append(plan)
    return routen
