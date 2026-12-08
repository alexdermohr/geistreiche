"""Fachliche Datenprüfung des Muffin-Duells (Issue #42) und seiner Antibald-Bank.

Die native Regel- und Bankauswertung prüft test_vm.cjs (muffin-duel, muffin-duel-solo).
"""
import unittest
from fractions import Fraction as F

from muffinduell import (PORTIONEN, STARTLAGEN, STUFEN, bank, best_response, bot_zuege,
                         erreichbar, perfekt, rest_von, schluessel, schritt, sieger, zuege)


class RegelTest(unittest.TestCase):
    def test_ueberfuellen_und_verbrauch(self):
        rest = rest_von((7, 6, 1))
        self.assertNotIn((0, 4), zuege(rest, PORTIONEN))          # 4 > Rest 3
        with self.assertRaises(ValueError):
            schritt(rest, PORTIONEN, (0, 6))
        r, v, punkt = schritt(rest, PORTIONEN, (0, 3))
        self.assertEqual((r, v, punkt), ((0, 4, 9), (1, 2, 4, 4, 6), 1))
        self.assertNotIn(0, {i for i, _ in zuege(r, v)}, "gesicherter Korb ist voll")
        r, v, _ = schritt(r, v, (2, 4))
        self.assertEqual(v, (1, 2, 4, 6), "genau eine von zwei gleichen Portionen")

    def test_gleichstand_verteidiger(self):
        self.assertEqual(sieger(1, 1), 2)
        self.assertEqual(sieger(0, 0), 2)
        self.assertEqual(sieger(2, 1), 1)

    def test_referenzwerte_issue_42(self):
        # Unabhängig nachgerechnet: (6,3,4) Remis, (2,5,7) +1 mit genau zwei Gewinneröffnungen.
        self.assertEqual(perfekt(rest_von((6, 3, 4)), PORTIONEN), 0)
        r = rest_von((2, 5, 7))
        self.assertEqual(perfekt(r, PORTIONEN), 1)
        self.assertEqual(len(zuege(r, PORTIONEN)), 12)
        gewinn = [z for z in zuege(r, PORTIONEN)
                  for rr, v, p in (schritt(r, PORTIONEN, z),) if p - perfekt(rr, v) > 0]
        self.assertEqual(gewinn, [(0, 6), (2, 3)])
        self.assertEqual(len(erreichbar(r)), 222)
        self.assertEqual(len(erreichbar(rest_von((6, 3, 4)))), 332)
        # Alte Lage: Mensch als Verteidiger gegen Schwer chancenlos.
        self.assertEqual(best_response(r, PORTIONEN, False, 0, False, 3), 0)

    def test_startlagen_beide_rollen_gewinnbar(self):
        erwartet = {((7, 6, 1), True): (1, 1, 1), ((7, 6, 1), False): (F(3, 4), F(3, 4), F(2, 3)),
                    ((6, 3, 1), True): (F(9, 10), F(3, 4), F(1, 3)), ((6, 3, 1), False): (1, 1, 1)}
        for lage in STARTLAGEN:
            for angriff in (True, False):
                werte = tuple(best_response(rest_von(lage), PORTIONEN, angriff, 0, angriff, s) for s in STUFEN)
                self.assertEqual(werte, erwartet[lage, angriff])
                self.assertTrue(all(w > 0 for w in werte), (lage, angriff))
                self.assertEqual(werte, tuple(sorted(werte, reverse=True)), "stärkere Stufe nicht leichter")


class BankTest(unittest.TestCase):
    def test_bank_deckt_alle_erreichbaren_zustaende(self):
        keys, starts, counts, codes = bank()
        self.assertEqual(len(keys), len(set(keys)))
        self.assertTrue(all(len(k) == 9 for k in keys))
        self.assertEqual(len(starts), 3 * len(keys))
        index = {k: i for i, k in enumerate(keys)}
        for lage in STARTLAGEN:
            for rest, portionen in erreichbar(rest_von(lage)):
                if not zuege(rest, portionen):
                    continue
                i = index[schluessel(rest, portionen)]
                for stufe in STUFEN:
                    j = 3 * i + stufe - 1
                    auswahl = codes[starts[j] - 1:starts[j] - 1 + counts[j]]
                    self.assertGreater(len(auswahl), 0)
                    erwartet = {(z // 10 - 1, z % 10) for z in auswahl}
                    self.assertEqual(erwartet, set(bot_zuege(rest, portionen, stufe)))
                    self.assertTrue(erwartet <= set(zuege(rest, portionen)))

    def test_schluessel_kanonisch(self):
        # Gleiche Portionen: der vordere Platz gilt zuerst als verbraucht (wie in Scratch).
        self.assertEqual(schluessel((3, 4, 9), PORTIONEN), "349123446")
        self.assertEqual(schluessel((3, 4, 5), (1, 2, 3, 4, 6)), "345123046")
        self.assertEqual(schluessel((3, 0, 5), (1, 2, 3, 6)), "305123006")


if __name__ == "__main__":
    unittest.main()
