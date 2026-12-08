"""Gansenpost-Duell (Issue #42, P2): Regeln, Balance-Kennzahlen, Bank."""
import unittest
from fractions import Fraction as F

import gansenduell as g


class Regeln(unittest.TestCase):
    def setUp(self):
        self.b = g.brett(1)   # Felsen (0,0),(4,2),(2,0),(2,2); Briefe (1,0),(3,2),(2,1)

    def test_start_und_sperren(self):
        z = self.b.start()
        self.assertEqual(z, ((0, 1), (4, 1), (0, 0, 0)))
        # Blau: Norden Fels, Westen Rand; Süden, Osten, Warten frei.
        self.assertEqual(self.b.zuege(z, 0), (2, 3, 5))
        # Fremde Station ist gesperrt, eigene nicht.
        self.assertFalse(self.b.frei(0, (4, 1)))
        self.assertTrue(self.b.frei(1, (4, 1)))
        # Die andere Gans sperrt das Feld; Warten geht immer.
        z = ((2, 1), (3, 1), (0, 0, 0))
        self.assertNotIn(4, self.b.zuege(z, 1))
        self.assertIn(5, self.b.zuege(z, 1))
        with self.assertRaises(ValueError):
            self.b.schritt(z, 1, 4)

    def test_aufnehmen_tragen_zustellen(self):
        z = self.b.start()
        z = self.b.schritt(z, 0, 2)                 # Blau (1,1)
        z = self.b.schritt(z, 0, 1)                 # Blau (1,0): Brief 1
        self.assertEqual(z[2], (1, 0, 0))
        z = self.b.schritt(z, 0, 3)                 # zurück (1,1)
        z = ((3, 1), z[1], z[2])                    # Stellung gesetzt: rechts neben Brief 3
        z = self.b.schritt(z, 0, 4)                 # auf Brief 3, trägt aber schon einen
        self.assertEqual(z[2], (1, 0, 0), "höchstens ein Brief je Gans")
        z = self.b.schritt(self.b.schritt(z, 0, 4), 0, 4)   # über (1,1) zur eigenen Station (0,1)
        self.assertEqual(z[2], (3, 0, 0))
        self.assertEqual(self.b.punkte(z, 0), 1)
        # Warten nimmt nichts auf.
        w = ((2, 1), (4, 1), (0, 0, 0))
        self.assertEqual(self.b.schritt(w, 0, 5), w)

    def test_symmetrie(self):
        # Beide Lagen sind punktsymmetrisch: keine Farbe ist bevorzugt.
        spiegel = lambda f: (g.BREITE - 1 - f[0], g.HOEHE - 1 - f[1])
        for felsen, briefe in g.LAGEN:
            self.assertEqual(set(map(spiegel, felsen)), set(felsen))
            self.assertEqual(set(map(spiegel, briefe)), set(briefe))


class Balance(unittest.TestCase):
    """Eigene Nachrechnung; Mensch Blau, Blau greift an bzw. verteidigt."""

    @classmethod
    def setUpClass(cls):
        cls.a = g.analyse()

    def test_perfektes_spiel(self):
        self.assertTrue(self.a[1, "perfekt"], "Lage 1: Angreifer gewinnt")
        self.assertFalse(self.a[2, "perfekt"], "Lage 2: Verteidiger gewinnt")

    def test_obergrenzen_gegen_antibald(self):
        # Beste Antwort des Menschen gegen Leicht/Normal/Schwer.
        self.assertEqual(self.a[1, 0], (1, 1, 1))
        self.assertEqual(self.a[1, 1], (1, F(27, 32), F(97, 128)))
        self.assertEqual(self.a[2, 0], (F(1, 2), F(1, 2), F(1, 2)))
        self.assertEqual(self.a[2, 1], (1, 1, 1))

    def test_gierprobe(self):
        # Ein Mensch, der nur zum nächsten Brief und heim läuft.
        self.assertEqual(self.a[1, 0, "gier"], (F(3, 4),) * 3)
        self.assertEqual(self.a[2, 1, "gier"], (F(1, 2), F(185, 256), F(217, 256)))


class Bank(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.keys, cls.zuege = g.bank()

    def test_deckt_jeden_erreichbaren_zug_von_antibald(self):
        index = {k: i for i, k in enumerate(self.keys)}
        self.assertEqual(len(index), len(self.keys))
        for lage in (1, 2):
            b = g.brett(lage)
            for erster in (0, 1):
                for z, am_zug, rest in g.erreichbar(lage, erster):
                    if am_zug == 1 and not g.ende(b, z, rest):
                        i = index[g.schluessel(lage, z)]
                        for s in g.STUFEN:
                            ziffern = self.zuege[s - 1][i]
                            self.assertTrue(ziffern)
                            self.assertTrue(set(map(int, ziffern)) <= set(b.zuege(z, 1)))

    def test_schluessel_wie_in_scratch(self):
        # Lage, dann Blau x y, Rot x y, dann die drei Briefzustände.
        self.assertEqual(g.schluessel(2, ((0, 1), (4, 1), (0, 2, 3))), "20141023")
        self.assertEqual(len(self.keys), 6833)


if __name__ == "__main__":
    unittest.main()
