"""Muffin-Duell an der Muffinbank (Issue #42, Kampfmechanik 3.0, Phase P0/P1).

Regeln (öffentlich, beide Farben identisch):
- Drei Körbe mit Kapazität 10, vorgefüllt mit einer öffentlichen Startlage.
- Gemeinsamer Vorrat aus den Portionen 1, 2, 3, 4, 4, 6.
- Abwechselnd, der Angreifer beginnt. Eine verfügbare Portion vollständig in
  einen nicht vollen Korb legen; Überfüllen ist unzulässig.
- Wer einen Korb genau auf 10 füllt, sichert ihn dauerhaft (ein Punkt).
- Keine legale Handlung mehr: Ende. Mehr gesicherte Körbe gewinnen,
  Gleichstand gewinnt der Verteidiger.

Zustand für Antibald: Restkapazitäten je Korb und noch vorhandene Portionen.
Besitz und Zugseite beeinflussen seine Wahl nicht (Negamax über zusätzliche
Korbdifferenz mit begrenzter Vorschau = GegnerStufe Halbzüge). Er liest
ausschließlich die öffentliche Lage, nie menschliche Pläne; Zugempfehlungen
für Menschen werden nirgends angezeigt.
"""
from fractions import Fraction
from functools import lru_cache

KAPAZITAET = 10
PORTIONEN = (1, 2, 3, 4, 4, 6)
# Startlagen (Füllstände). Beide halten jede Rolle auf jeder Stufe gewinnbar
# (Best-Response-Obergrenze > 0), siehe test_muffinduell.py.
STARTLAGEN = ((7, 6, 1), (6, 3, 1))
STUFEN = (1, 2, 3)


def rest_von(fuellung):
    return tuple(KAPAZITAET - f for f in fuellung)


def zuege(rest, portionen):
    """Alle legalen Züge (Korbindex ab 0, Portionswert), ohne Duplikate."""
    return tuple((i, p) for i, r in enumerate(rest)
                 for p in sorted(set(portionen)) if 0 < p <= r)


def schritt(rest, portionen, zug):
    if zug not in zuege(rest, portionen):
        raise ValueError("Ungültiger Zug")
    i, p = zug
    r, v = list(rest), list(portionen)
    r[i] -= p
    v.remove(p)
    return tuple(r), tuple(v), int(r[i] == 0)


@lru_cache(maxsize=None)
def wert(rest, portionen, tiefe):
    """Zusätzliche Korbdifferenz aus Sicht des Ziehenden bei begrenzter Vorschau."""
    if tiefe <= 0:
        return 0
    return max((punkt - wert(r, v, tiefe - 1)
                for zug in zuege(rest, portionen)
                for r, v, punkt in (schritt(rest, portionen, zug),)), default=0)


@lru_cache(maxsize=None)
def perfekt(rest, portionen):
    return wert(rest, portionen, len(portionen))


def bot_zuege(rest, portionen, stufe):
    ziel = wert(rest, portionen, stufe)
    return tuple(zug for zug in zuege(rest, portionen)
                 for r, v, punkt in (schritt(rest, portionen, zug),)
                 if punkt - wert(r, v, stufe - 1) == ziel)


def erreichbar(rest, portionen=PORTIONEN):
    gesehen, offen = set(), [(rest, tuple(portionen))]
    while offen:
        s = offen.pop()
        if s in gesehen:
            continue
        gesehen.add(s)
        for zug in zuege(*s):
            r, v, _ = schritt(*s, zug)
            offen.append((r, v))
    return gesehen


def sieger(punkte_angreifer, punkte_verteidiger):
    """1 = Angreifer, 2 = Verteidiger (Gleichstand: Verteidiger)."""
    return 1 if punkte_angreifer > punkte_verteidiger else 2


@lru_cache(maxsize=None)
def best_response(rest, portionen, mensch_am_zug, diff, mensch_greift_an, stufe):
    """Exakte Obergrenze der Siegchance des Menschen gegen Antibald, der
    gleichverteilt unter seinen gleichwertig besten Zügen wählt.
    diff = Punkte Angreifer - Punkte Verteidiger."""
    ms = zuege(rest, portionen)
    if not ms:
        return Fraction(int((sieger(diff, 0) == 1) == mensch_greift_an))
    angreifer_am_zug = mensch_am_zug == mensch_greift_an

    def weiter(zug):
        r, v, punkt = schritt(rest, portionen, zug)
        return best_response(r, v, not mensch_am_zug,
                             diff + (punkt if angreifer_am_zug else -punkt),
                             mensch_greift_an, stufe)
    if mensch_am_zug:
        return max(weiter(z) for z in ms)
    kandidaten = bot_zuege(rest, portionen, stufe)
    return sum(weiter(z) for z in kandidaten) / len(kandidaten)


# --- Scratch-Daten -------------------------------------------------------
# Schlüssel: drei Restkapazitäten, dann die sechs Portionsplätze (0 = verbraucht).
# Bei gleichen Portionswerten wird stets der erste noch freie Platz verbraucht,
# daher ist die Platzbelegung kanonisch.

def schluessel(rest, portionen):
    plaetze = []
    for k, p in enumerate(PORTIONEN):
        # Bei gleichen Werten sind die vorderen Plätze zuerst verbraucht.
        spaeter = PORTIONEN[k + 1:].count(p)
        plaetze.append(p if portionen.count(p) > spaeter else 0)
    return "".join(str(x) for x in (*rest, *plaetze))


def bank():
    """Liste der Zustandsschlüssel, je Zustand und Stufe Start/Anzahl, Zugcodes
    (Korb*10 + Portion, Korb ab 1)."""
    zustaende = set()
    for lage in STARTLAGEN:
        zustaende |= erreichbar(rest_von(lage))
    zustaende = sorted((s for s in zustaende if zuege(*s)), key=lambda s: schluessel(*s))
    keys, starts, counts, codes = [], [], [], []
    for rest, portionen in zustaende:
        keys.append(schluessel(rest, portionen))
        for stufe in STUFEN:
            z = bot_zuege(rest, portionen, stufe)
            starts.append(len(codes) + 1)
            counts.append(len(z))
            codes.extend((i + 1) * 10 + p for i, p in z)
    return keys, starts, counts, codes


if __name__ == "__main__":
    for lage in STARTLAGEN:
        r = rest_von(lage)
        print(lage, "perfekt", perfekt(r, PORTIONEN), "Zustände", len(erreichbar(r)))
        for angriff in (True, False):
            print("  Mensch", "Angriff" if angriff else "Verteidigung",
                  [str(best_response(r, PORTIONEN, angriff, 0, angriff, s)) for s in STUFEN])
    k, s, c, z = bank()
    print("Bank:", len(k), "Zustände,", len(z), "Zugcodes")
