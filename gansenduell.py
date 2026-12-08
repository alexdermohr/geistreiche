"""Gansenpost-Duell (Issue #42, Kampfmechanik 3.0, Phase P2).

Offener, abwechselnder Transportkampf auf dem 5x3-Gansenbrett.
Regeln (öffentlich, beide Farben identisch, punktsymmetrische Lagen):
- Blaue Station links Mitte (0,1), rote Station rechts Mitte (4,1).
  Jede Gans startet auf ihrer Station; die fremde Station ist gesperrt.
- Felsen sind öffentlich und unpassierbar. Eine Gans kann nicht auf das Feld
  der anderen Gans ziehen (Kollision: der Zug ist dann nicht möglich).
- Abwechselnd, der Angreifer beginnt: ein Schritt nach Norden, Osten,
  Süden oder Westen oder Warten.
- Je Gans höchstens ein Brief. Betritt eine leere Gans ein Briefeld, nimmt sie
  den Brief auf. Betritt sie mit Brief die eigene Station, ist er zugestellt.
- Ende, wenn alle drei Briefe zugestellt sind oder jede Seite ZUEGE Züge
  gemacht hat. Mehr zugestellte Briefe gewinnen, Gleichstand: Verteidiger.

Antibald liest nur die öffentliche Lage (Positionen, Briefe). Seine Wahl hängt
nicht von Rolle oder Restzügen ab: begrenzte Negamax-Vorschau (Stufe =
Halbzüge) mit einer einfachen Bewertung (zugestellte Briefe, Weg nach Hause
mit Brief bzw. zum nächsten freien Brief). Unter gleichwertigen Zügen wählt
er zufällig. Die Wahl ist beim Build vorberechnet (Bank je Zustand).
"""
from collections import deque
from fractions import Fraction
from functools import lru_cache

BREITE, HOEHE = 5, 3
STATIONEN = ((0, 1), (4, 1))
RICHTUNGEN = ((0, -1), (1, 0), (0, 1), (-1, 0), (0, 0))   # 1 N, 2 O, 3 S, 4 W, 5 Warten
ZUEGE = 12
# Zwei öffentliche Lagen: (Felsen, Briefe). Bei perfektem Spiel gewinnt in
# Lage 1 der Angreifer, in Lage 2 der Verteidiger (siehe test_gansenduell.py).
LAGEN = (
    (((0, 0), (4, 2), (2, 0), (2, 2)), ((1, 0), (3, 2), (2, 1))),
    (((1, 1), (3, 1)), ((2, 0), (2, 2), (2, 1))),
)
STUFEN = (1, 2, 3)
# Briefzustand: 0 liegt, 1 trägt Blau, 2 trägt Rot, 3 bei Blau, 4 bei Rot.


class Brett:
    def __init__(self, lage):
        self.felsen, self.briefe = (tuple(x) for x in LAGEN[lage - 1])
        self.distanz = tuple(self._bfs(seite) for seite in (0, 1))

    def frei(self, seite, feld):
        x, y = feld
        return (0 <= x < BREITE and 0 <= y < HOEHE and feld not in self.felsen
                and feld != STATIONEN[1 - seite])

    def _bfs(self, seite):
        tabelle = {}
        for start in ((x, y) for y in range(HOEHE) for x in range(BREITE)):
            if not self.frei(seite, start):
                continue
            d, q = {start: 0}, deque([start])
            while q:
                u = q.popleft()
                for dx, dy in RICHTUNGEN[:4]:
                    v = (u[0] + dx, u[1] + dy)
                    if self.frei(seite, v) and v not in d:
                        d[v] = d[u] + 1
                        q.append(v)
            tabelle[start] = d
        return tabelle

    def start(self):
        return (STATIONEN[0], STATIONEN[1], (0,) * len(self.briefe))

    def zuege(self, z, seite):
        """Legale Züge 1..5 (5 = Warten ist immer erlaubt)."""
        pos, andere = z[seite], z[1 - seite]
        out = []
        for i, (dx, dy) in enumerate(RICHTUNGEN, 1):
            ziel = (pos[0] + dx, pos[1] + dy)
            if i < 5 and (not self.frei(seite, ziel) or ziel == andere):
                continue
            out.append(i)
        return tuple(out)

    def schritt(self, z, seite, zug):
        if zug not in self.zuege(z, seite):
            raise ValueError("Ungültiger Zug")
        dx, dy = RICHTUNGEN[zug - 1]
        pos = z[seite]
        ziel = (pos[0] + dx, pos[1] + dy)
        b = list(z[2])
        traegt = 1 + seite
        if zug < 5:
            if traegt not in b:
                for j, feld in enumerate(self.briefe):
                    if b[j] == 0 and feld == ziel:
                        b[j] = traegt
                        break
            if ziel == STATIONEN[seite] and traegt in b:
                b[b.index(traegt)] = 3 + seite
        p = [z[0], z[1]]
        p[seite] = ziel
        return (p[0], p[1], tuple(b))

    def punkte(self, z, seite):
        return sum(1 for b in z[2] if b == 3 + seite)

    def fertig(self, z):
        return all(b >= 3 for b in z[2])

    # --- Antibalds Bewertung (rollen- und restzugunabhängig) ---
    def wert_seite(self, z, seite):
        v = 20 * self.punkte(z, seite)
        if 1 + seite in z[2]:
            return v + 10 - self.distanz[seite][z[seite]][STATIONEN[seite]]
        wege = [self.distanz[seite][z[seite]].get(f, 99)
                for j, f in enumerate(self.briefe) if z[2][j] == 0]
        return v - (min(wege) if wege else 0)

    def bewertung(self, z, seite):
        if self.fertig(z):
            return 1000 * ((self.punkte(z, seite) > self.punkte(z, 1 - seite)) * 2 - 1)
        return self.wert_seite(z, seite) - self.wert_seite(z, 1 - seite)


@lru_cache(maxsize=None)
def brett(lage):
    return Brett(lage)


@lru_cache(maxsize=None)
def negamax(lage, z, seite, tiefe):
    b = brett(lage)
    if tiefe == 0 or b.fertig(z):
        return b.bewertung(z, seite)
    return max(-negamax(lage, b.schritt(z, seite, m), 1 - seite, tiefe - 1) for m in b.zuege(z, seite))


@lru_cache(maxsize=None)
def bot_zuege(lage, z, seite, stufe):
    b = brett(lage)
    werte = [(m, -negamax(lage, b.schritt(z, seite, m), 1 - seite, stufe - 1)) for m in b.zuege(z, seite)]
    best = max(w for _, w in werte)
    return tuple(m for m, w in werte if w == best)


def ende(b, z, rest):
    return rest == 0 or b.fertig(z)


def angreifer_gewinnt(b, z, angreifer):
    return b.punkte(z, angreifer) > b.punkte(z, 1 - angreifer)


@lru_cache(maxsize=None)
def perfekt(lage, z, am_zug, rest, angreifer):
    """Gewinnt der Angreifer bei perfektem Spiel? rest = verbleibende Halbzüge."""
    b = brett(lage)
    if ende(b, z, rest):
        return angreifer_gewinnt(b, z, angreifer)
    r = [perfekt(lage, b.schritt(z, am_zug, m), 1 - am_zug, rest - 1, angreifer) for m in b.zuege(z, am_zug)]
    return any(r) if am_zug == angreifer else all(r)


@lru_cache(maxsize=None)
def best_response(lage, z, am_zug, rest, mensch, angreifer, stufe):
    """Obergrenze der Siegchance des Menschen (Farbe mensch) gegen Antibald."""
    b = brett(lage)
    if ende(b, z, rest):
        return Fraction(int(angreifer_gewinnt(b, z, angreifer) == (mensch == angreifer)))
    weiter = lambda m: best_response(lage, b.schritt(z, am_zug, m), 1 - am_zug, rest - 1, mensch, angreifer, stufe)
    if am_zug == mensch:
        return max(weiter(m) for m in b.zuege(z, am_zug))
    k = bot_zuege(lage, z, am_zug, stufe)
    return sum(weiter(m) for m in k) / len(k)


@lru_cache(maxsize=None)
def gier_probe(lage, z, am_zug, rest, mensch, angreifer, stufe):
    """Mensch spielt wie Stufe 1 (zufällig unter gleich guten), Antibald wie stufe."""
    b = brett(lage)
    if ende(b, z, rest):
        return Fraction(int(angreifer_gewinnt(b, z, angreifer) == (mensch == angreifer)))
    k = bot_zuege(lage, z, am_zug, 1 if am_zug == mensch else stufe)
    return sum(gier_probe(lage, b.schritt(z, am_zug, m), 1 - am_zug, rest - 1, mensch, angreifer, stufe) for m in k) / len(k)


def erreichbar(lage, erster):
    b = brett(lage)
    gesehen, offen = set(), [(b.start(), erster, 2 * ZUEGE)]
    while offen:
        s = offen.pop()
        if s in gesehen:
            continue
        gesehen.add(s)
        z, am_zug, rest = s
        if ende(b, z, rest):
            continue
        for m in b.zuege(z, am_zug):
            offen.append((b.schritt(z, am_zug, m), 1 - am_zug, rest - 1))
    return gesehen


def schluessel(lage, z):
    (bx, by), (rx, ry), briefe = z
    return f"{lage}{bx}{by}{rx}{ry}" + "".join(str(b) for b in briefe)


def bank():
    """Antibald (Rot) am Zug: Schlüssel und je Stufe die gleichwertigen Züge als Ziffernfolge."""
    eintraege = {}
    for lage in range(1, len(LAGEN) + 1):
        for erster in (0, 1):
            for z, am_zug, rest in erreichbar(lage, erster):
                if am_zug == 1 and not ende(brett(lage), z, rest):
                    eintraege[schluessel(lage, z)] = tuple(
                        "".join(str(m) for m in bot_zuege(lage, z, 1, s)) for s in STUFEN)
    keys = sorted(eintraege)
    return keys, [[eintraege[k][s - 1] for k in keys] for s in STUFEN]


def analyse():
    out = {}
    for lage in range(1, len(LAGEN) + 1):
        b = brett(lage)
        s = b.start()
        out[lage, "perfekt"] = perfekt(lage, s, 0, 2 * ZUEGE, 0)
        for mensch in (0, 1):   # Blau greift an (zieht zuerst); Mensch Blau = Angriff
            out[lage, mensch] = tuple(best_response(lage, s, 0, 2 * ZUEGE, mensch, 0, st) for st in STUFEN)
            out[lage, mensch, "gier"] = tuple(gier_probe(lage, s, 0, 2 * ZUEGE, mensch, 0, st) for st in STUFEN)
    return out


if __name__ == "__main__":
    a = analyse()
    for lage in range(1, len(LAGEN) + 1):
        print("Lage", lage, "perfekt: Angreifer gewinnt" if a[lage, "perfekt"] else "perfekt: Verteidiger gewinnt")
        for mensch, rolle in ((0, "Angriff"), (1, "Verteidigung")):
            print("  Mensch", rolle, [str(x) for x in a[lage, mensch]], "Gierprobe", [str(x) for x in a[lage, mensch, "gier"]])
    k, z = bank()
    print("Bank:", len(k), "Zustände,", sum(len(s) for lst in z for s in lst), "Zugziffern")
