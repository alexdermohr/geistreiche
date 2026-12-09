"""Independent invariants and exact wind balance regression."""
import unittest
from fractions import Fraction as F
import gansenduell as g


class WindTest(unittest.TestCase):
    def test_move_and_blocking(self):
        b=g.BRETT;z=b.start()
        self.assertIn(g.feld((2,1)),b.zuege(z,0,2))
        self.assertNotIn(g.feld((3,1)),b.zuege(z,0,2))
        self.assertNotIn(g.feld((0,0)),b.zuege(z,0,3))
        self.assertNotIn(g.feld((4,1)),b.zuege(z,0,3))
        self.assertNotIn(g.feld((1,0)),b.zuege(z,0,3)) # no diagonal
        q=b.schritt(z,0,3,g.feld((3,1)))
        self.assertEqual(q,((3,1),(4,1),(0,0,1))) # picked middle letter in flight
        with self.assertRaises(ValueError):b.schritt(q,0,3,g.feld((4,1)))
        q=b.schritt(q,0,3,g.feld((0,1)))
        self.assertEqual(q,((0,1),(4,1),(0,0,3)))
        self.assertEqual(b.schritt(q,0,2,g.feld(q[0])),q)

    def test_exact_balance(self):
        z=g.BRETT.start()
        vals=tuple(F(g.optimal(z,0,g.ZUEGE,w)[0][0],2**(g.ZUEGE-1)) for w in g.WINDE)
        self.assertEqual(vals,(F(1,4),F(3,4)))
        a=g.analyse()
        self.assertEqual(a["scores"],{(1,1):64,(2,1):40,(1,0):24})
        self.assertEqual(a["actions"],F(219,16))
        self.assertEqual(a["policy"][3,3],.5)
        self.assertEqual(tuple(a["best_response"][0,s] for s in g.STUFEN),(1.,.771484375,.5))
        self.assertEqual(tuple(a["best_response"][1,s] for s in g.STUFEN),(1.,.939697265625,.5))
        self.assertEqual(a["policy"][3,1],.75)
        self.assertEqual(a["policy"][1,3],.25)

    def test_native_bank(self):
        states=g.erreichbar()
        keys,rows=g.bank()
        self.assertEqual(len(states),52059)
        self.assertEqual(len(keys),6238)
        self.assertEqual(len(set(keys)),len(keys))
        self.assertTrue(all(len(r)==g.ZEILEN_BREITE for r in rows))
        lookup=dict(zip(keys,rows))
        for z,seite,r,w in states:
            legal=set(g.BRETT.zuege(z,seite,w))
            self.assertTrue(legal)
            mirrored=g.spiegeln(z)
            self.assertEqual(g.spiegeln(mirrored),z)
            self.assertEqual({16-n for n in legal},set(g.BRETT.zuege(mirrored,1-seite,w)))
            for n in legal:
                self.assertEqual(g.spiegeln(g.BRETT.schritt(z,seite,w,n)),g.BRETT.schritt(mirrored,1-seite,w,16-n))
            for s in g.STUFEN:
                codes=g.bank_decode(lookup[g.schluessel(z)],seite,r,w,s)
                self.assertTrue(codes)
                self.assertTrue(set(codes)<=legal)
                self.assertEqual(sorted(codes),sorted(g.bot_zuege(z,seite,r,w,s)))


if __name__=="__main__":unittest.main()
