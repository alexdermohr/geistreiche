"""Fachliche Datenprüfung der Bann-Duell-Arenen und Antibalds Routenbanken.

Die erschöpfende Abdeckungsprüfung aller 3125 Pläne läuft nativ in
test_vm.cjs (duel-balance). Hier: Struktur, Symmetrie und Referenzzeugen.
"""
import random
import unittest

from duellarenen import (ARENEN, RUNEN, START, MAX_FLUECHE, simuliere, sieger, drehe,
                         naive_routen, bogen_code, alle_plaene)
from duellbanken import BANKEN


class ArenaTest(unittest.TestCase):
    def test_arenen_punktsymmetrisch_und_spielbar(self):
        self.assertEqual(len(ARENEN), len(BANKEN))
        for name, flueche in ARENEN:
            self.assertLessEqual(len(flueche), MAX_FLUECHE)
            self.assertEqual(sorted(flueche), sorted(16 - c for c in flueche), name)
            self.assertFalse(set(flueche) & set(RUNEN + START), name)

    def test_simulator_ist_farbneutral(self):
        rnd = random.Random(7)
        plaene = alle_plaene()
        for _, flueche in ARENEN:
            for _ in range(300):
                a, b = rnd.choice(plaene), rnd.choice(plaene)
                blau, rot = simuliere(a, b, flueche)
                self.assertEqual(simuliere(drehe(b), drehe(a), flueche), (rot, blau))

    def test_bekannte_zeugen_der_klassischen_arena(self):
        # Gleichzeitiger Anspruch auf die Mitte blockiert beide.
        self.assertEqual(simuliere((2, 2), (4, 4), (2, 14)), (0, 0))
        # Gewöhnlicher Plan unentschieden, ein Stabzauber gewinnt.
        self.assertEqual(simuliere((2, 2, 1, 3, 2), (4, 4, 3, 4, 4), (2, 14)), (1, 1))
        self.assertEqual(simuliere((2, 2, 11, 3, 2), (4, 4, 3, 4, 4), (2, 14), ((0, 1), (0, 0))), (2, 0))
        # Ohne gelernten Stab wird derselbe Befehl zum Warten.
        self.assertEqual(simuliere((2, 2, 11, 3, 2), (4, 4, 3, 4, 4), (2, 14)), (1, 1))
        # Geladener Runenbogen braucht ein vorheriges Warten.
        self.assertEqual(simuliere((2, 5, bogen_code(2, 1), 3, 2), (4, 4, 4, 4, 4), (2, 14), ((0, 1), (0, 0))), (2, 1))
        self.assertEqual(sieger((1, 1), 1), 2)
        self.assertEqual(sieger((1, 1), 2), 1)

    def test_banken_gueltig(self):
        for nr, (name, flueche) in enumerate(ARENEN, 1):
            daten = BANKEN[nr]
            self.assertEqual(tuple(daten["flueche"]), tuple(flueche))
            lo, hi = daten["wert"]
            self.assertTrue(0.25 <= lo <= hi <= 0.45, (name, lo, hi))
            self.assertEqual(tuple(daten["leicht"]), tuple(naive_routen(flueche)))
            for schluessel in ("leicht", "schwer_verteidigung", "schwer_angriff"):
                for route in daten[schluessel]:
                    self.assertEqual(len(route), 5)
                    self.assertTrue(all(1 <= c <= 5 for c in route))
            for schluessel, bank in daten["zauber"].items():
                # Eigene Gleichgewichtsbank mit Antibalds Zauber oder, wenn sie
                # ausnutzbarer wäre, die gewöhnliche schwere Bank derselben Rolle.
                art = int(schluessel[-1])
                basis = daten["schwer_" + schluessel.split("_")[0]]
                self.assertGreaterEqual(len(bank), 12)
                for route in bank:
                    self.assertEqual(len(route), 5)
                    zauber = [c for c in route if c > 5]
                    self.assertLessEqual(len(zauber), 1, schluessel)
                    if zauber:
                        self.assertTrue(6 <= zauber[0] <= 9 if art == 2 else 10 <= zauber[0] <= 13)
                if not any(c > 5 for r in bank for c in r):
                    self.assertEqual(tuple(bank), tuple(basis))

    def test_leichte_routen_sammeln_runen(self):
        for _, flueche in ARENEN:
            for route in naive_routen(flueche):
                self.assertGreaterEqual(simuliere((5,) * 5, route, flueche)[1], 2)


if __name__ == "__main__":
    unittest.main()
