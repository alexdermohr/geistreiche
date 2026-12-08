"""Exakte Regel-, Balance- und Bankprüfung für das Muffin-Duell 3.1."""
import unittest
from fractions import Fraction as F
from muffinduell import (PORTIONEN, STARTLAGEN, SPIELLAGEN, STUFEN, bank, bot_zuege,
                         erreichbar, folgezustaende, nachschub, perfekt, schluessel,
                         schritt, startzustaende, strategie, zuege)


class RegelTest(unittest.TestCase):
    def test_illegal_und_doppelte_portion(self):
        r, a = (2, 6, 9), (4, 4)
        with self.assertRaises(ValueError):
            schritt(r, a, (2, 4))
        self.assertEqual(schritt(r, a, (6, 4)), ((2, 2, 9), (4,), 0))
        self.assertEqual(schritt((2, 4, 9), a, (4, 4)), ((0, 2, 9), (4,), 1))
        self.assertEqual(nachschub((0, 1, 2), (4,), (1, 2, 3, 6)), (((1, 2), (), F(1)),))

    def test_alle_uebergaenge(self):
        for s in erreichbar():
            r, a, v, diff, att = s
            self.assertLessEqual(len(a), 2)
            self.assertTrue(all(0 < p <= max(r) for p in (*a, *v)))
            self.assertTrue(len(a) == 2 or not v)
            self.assertLessEqual(abs(diff), r.count(0))
            for z in zuege(r, a):
                folgen = tuple(folgezustaende(s, z))
                self.assertEqual(sum(w for _, w in folgen), 1)
                for t, w in folgen:
                    self.assertGreater(w, 0)
                    self.assertEqual(sum(t[0]), sum(r) - z[1])
                    self.assertLess(len(t[1]) + len(t[2]), len(a) + len(v))
                    self.assertEqual(t[3], diff + int(z[0] == z[1]) * (1 if att else -1))
                    self.assertEqual(t[4], not att)

    def test_startlagen_und_strategie(self):
        expected = (F(179,360), F(35,72), F(31,60), F(17,36), F(9,20), F(17,30))
        self.assertEqual(len(set(SPIELLAGEN)), 36)
        for lage, ziel in zip(STARTLAGEN, expected):
            ss = startzustaende(lage)
            self.assertEqual(sum(w for _, w in ss), 1)
            self.assertEqual(sum(w * perfekt(s) for s, w in ss), ziel)
            self.assertTrue(all(0 < perfekt(s) < 1 for s, _ in ss))
        def mittel(a, v):
            return sum(w * strategie(s, a, v) for l in STARTLAGEN for s, w in startzustaende(l)) / len(STARTLAGEN)
        optimal = mittel(3,3)
        self.assertEqual(optimal, sum(expected)/len(expected))
        self.assertTrue(F(45,100) <= optimal <= F(55,100))
        self.assertGreater(mittel(3,1), mittel(3,2))
        self.assertGreater(mittel(3,2), optimal)
        self.assertLess(mittel(1,3), mittel(2,3))
        self.assertLess(mittel(2,3), optimal)

    def test_terminal_gleichstand(self):
        self.assertEqual(perfekt(((0,0,1), (), (), 0, False)), 0)
        self.assertEqual(perfekt(((0,0,1), (), (), 1, False)), 1)


class BankTest(unittest.TestCase):
    def test_bank(self):
        keys, starts, counts, codes = bank()
        self.assertEqual(len(keys), 4088)
        self.assertEqual(len(keys), len(set(keys)))
        self.assertEqual(len(starts), 3 * len(keys))
        self.assertEqual(len(codes), 21026)
        index = {k: i for i, k in enumerate(keys)}
        for s in erreichbar():
            if not zuege(*s[:2]):
                continue
            i = index[schluessel(s)]
            for stufe in STUFEN:
                j = 3*i+stufe-1
                actual = codes[starts[j]-1:starts[j]-1+counts[j]]
                self.assertGreater(len(actual), 0)
                self.assertEqual({(z//10,z%10) for z in actual}, set(bot_zuege(s,stufe)))
                self.assertTrue(set(bot_zuege(s,stufe)) <= set(zuege(*s[:2])))


if __name__ == "__main__":
    unittest.main()
