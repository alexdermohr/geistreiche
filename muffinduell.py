"""Muffin-Duell 3.1: offener Vorrat, zufälliger Nachschub, native Zugbank.

Nur beim Build ausgeführt. Restkapazitäten, angebotene Portionen und Vorrat
sind Multimengen; gleich große Körbe sind für die KI austauschbar. Punktedifferenz
ist Angreifer minus Verteidiger, Gleichstand gewinnt der Verteidiger.
"""
from collections import Counter
from fractions import Fraction as F
from functools import lru_cache
from itertools import permutations

PORTIONEN = (1, 2, 3, 4, 4, 6)
STARTLAGEN = ((1, 4, 8), (1, 3, 6), (1, 3, 7), (2, 4, 6), (2, 4, 5), (4, 5, 7))
SPIELLAGEN = tuple(p for lage in STARTLAGEN for p in permutations(lage))
STUFEN = (1, 2, 3)
WERTE = tuple(sorted(set(PORTIONEN)))


def rest_von(lage):
    return tuple(sorted(10 - n for n in lage))


def ohne(t, x):
    l = list(t)
    l.remove(x)
    return tuple(l)


@lru_cache(None)
def nachschub(rest, angebot, vorrat):
    """Alle möglichen öffentlichen Angebote mit exakten Ziehungswahrscheinlichkeiten."""
    maximum = max(rest)
    angebot = tuple(x for x in angebot if x <= maximum)
    vorrat = tuple(x for x in vorrat if x <= maximum)
    if len(angebot) >= 2 or not vorrat:
        return ((angebot, vorrat, F(1)),)
    result = Counter()
    for p, n in Counter(vorrat).items():
        for a, v, w in nachschub(rest, tuple(sorted((*angebot, p))), ohne(vorrat, p)):
            result[a, v] += F(n, len(vorrat)) * w
    return tuple((a, v, w) for (a, v), w in sorted(result.items()))


def zuege(rest, angebot):
    """Kapazität (nicht Korbposition), Portionswert. Symmetrien ohne Duplikate."""
    return tuple((r, p) for r in sorted(set(rest)) for p in sorted(set(angebot)) if 0 < p <= r)


def schritt(rest, angebot, zug):
    if zug not in zuege(rest, angebot):
        raise ValueError("Ungültiger Zug")
    r, p = zug
    return tuple(sorted((*ohne(rest, r), r - p))), ohne(angebot, p), int(r == p)


def folgezustaende(state, zug):
    rest, angebot, vorrat, diff, angreifer = state
    r, a, punkt = schritt(rest, angebot, zug)
    for aa, v, w in nachschub(r, a, vorrat):
        yield (r, aa, v, diff + punkt * (1 if angreifer else -1), not angreifer), w


@lru_cache(None)
def perfekt(state):
    """Siegwahrscheinlichkeit des Angreifers bei optimalem Spiel beider Rollen."""
    rest, angebot, _, diff, angreifer = state
    legal = zuege(rest, angebot)
    if not legal:
        return F(diff > 0)
    return (max if angreifer else min)(sum(w * perfekt(s) for s, w in folgezustaende(state, z)) for z in legal)


@lru_cache(None)
def bot_zuege(state, stufe):
    rest, angebot, _, _, angreifer = state
    legal = zuege(rest, angebot)
    if not legal:
        return ()
    def score(z):
        punkt = int(z[0] == z[1])
        if stufe == 1:
            return punkt
        if stufe == 2:
            return punkt - sum(w * int(any(r == p for r, p in zuege(s[0], s[1])))
                               for s, w in folgezustaende(state, z))
        return (1 if angreifer else -1) * sum(w * perfekt(s) for s, w in folgezustaende(state, z))
    scored = [(score(z), z) for z in legal]
    best = max(v for v, _ in scored)
    return tuple(z for v, z in scored if v == best)


def startzustaende(lage):
    r = rest_von(lage)
    return tuple(((r, a, v, 0, True), w) for a, v, w in nachschub(r, (), PORTIONEN))


@lru_cache(None)
def strategie(state, a_stufe, v_stufe):
    rest, angebot, _, diff, angreifer = state
    legal = bot_zuege(state, a_stufe if angreifer else v_stufe)
    if not legal:
        return F(diff > 0)
    return sum(sum(w * strategie(s, a_stufe, v_stufe) for s, w in folgezustaende(state, z))
               for z in legal) / len(legal)


def erreichbar():
    offen = [s for lage in STARTLAGEN for s, _ in startzustaende(lage)]
    gesehen = set()
    while offen:
        s = offen.pop()
        if s in gesehen:
            continue
        gesehen.add(s)
        for z in zuege(*s[:2]):
            offen.extend(t for t, _ in folgezustaende(s, z))
    return gesehen


def schluessel(state):
    rest, angebot, vorrat, diff, angreifer = state
    # Fünf Ziffern für die Mengen: angebotene Anzahl + 3 * Vorratsanzahl.
    # Präfix verhindert numerische Gleichheit bei führenden Nullen in Scratch.
    return ("M" + "".join(map(str, rest)) +
            "".join(str(angebot.count(p) + 3 * vorrat.count(p)) for p in WERTE) +
            str(diff + 3) + str(int(angreifer)))


def bank():
    """Kanonische Schlüssel, Start/Anzahl pro Stufe, Codes Restkapazität*10+Portion."""
    keys, starts, counts, codes = [], [], [], []
    for state in sorted((s for s in erreichbar() if zuege(*s[:2])), key=schluessel):
        keys.append(schluessel(state))
        for stufe in STUFEN:
            z = bot_zuege(state, stufe)
            starts.append(len(codes) + 1)
            counts.append(len(z))
            codes.extend(r * 10 + p for r, p in z)
    return keys, starts, counts, codes


if __name__ == "__main__":
    for lage in STARTLAGEN:
        print(lage, sum(w * perfekt(s) for s, w in startzustaende(lage)))
    keys, _, _, codes = bank()
    print("Bank:", len(keys), "Zustände,", len(codes), "Zugcodes")
