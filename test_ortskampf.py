"""Exact finite-state analysis and public world routing regression."""
import json
import unittest
import zipfile
from pathlib import Path
from fractions import Fraction as F
from itertools import product
import ortskampf as o
import wortbruecke as wb

class OrtskampfTest(unittest.TestCase):
    def test_all_sites(self):
        self.assertEqual(len(o.ORT),30)
        self.assertEqual([len(o.GRUPPEN[k]) for k in range(1,7)],[2,6,6,6,7,3])
        self.assertEqual(len(set(o.ORT)),30)

    def test_balance(self):
        for key,(p,br) in o.analysis().items():
            self.assertEqual(sum(p)/2,F(1,2),key)
            if key[0]=="Natur":self.assertTrue(all(0<x<1 for x in p),key)
            else:self.assertEqual(set(p),{0,1},key)
            for row in br:
                self.assertGreaterEqual(row[0],row[1],key)
                self.assertGreater(row[1],row[2],key)
                self.assertEqual(row[2],F(1,2),key)

    def test_word_openings_have_multiple_meaningful_choices(self):
        for l in range(1,15):
            legal=wb.moves(l,0,0,0)
            self.assertGreater(len(legal),1,l)
            if l%2==0:
                self.assertTrue(set(wb.policies(l,0,0,0)[1]) < set(legal),l)

    def test_nature_beginner_policy_and_opportunities(self):
        for i,t in enumerate(o.NATUR_LAGEN,1):
            for a,d,r,k,side in o.natur_states(i):
                legal=o.natur_moves(t,a,d,k)
                corners=tuple(m for m in legal if m in (1,3,7,9))
                self.assertEqual(o.natur_policies(t,a,d,r,k,side)[0], corners or legal)
            for human in (0,1):
                chance=o.avg([o.natur_response(t,0,0,3,k,0,human,1) for k in (0,1)])
                self.assertGreaterEqual(chance,F(7,8))

    def test_number(self):
        e,h=o.zahl_bank()
        self.assertEqual(len(e),len(o.ZAHL_LAGEN)*4*30)
        self.assertEqual(len(e),len(h))
        for l,(x,a,d) in enumerate(o.ZAHL_LAGEN):
            self.assertNotIn(a,[o.zahl_next(x,i) for i in o.zahl_moves(x)])
            self.assertNotIn(d,[o.zahl_next(x,i) for i in o.zahl_moves(x)])
            for t,y in product(range(1,5),range(1,31)):
                side=(4-t)%2;i=l*120+(t-1)*30+y-1
                for row,policy in zip((e[i],h[i]),o.zahl_policies(y,a,d,t,side)):
                    self.assertEqual(tuple(o.ALPHABET.index(c) for c in row),policy)
                    self.assertTrue(set(policy)<=set(o.zahl_moves(y)))
        for x in range(1,31):
            self.assertEqual(o.zahl_next(x,5),x//2 if x%2==0 else None)

    def test_words(self):
        keys,e,h=wb.bank()
        lookup=dict(zip(keys,zip(e,h)))
        sk,sh=wb.hard_bank();sparse=dict(zip(sk,sh))
        count=0
        for l in range(1,15):
            self.assertEqual(len(wb.BOARDS[l-1]),15)
            for a,d,side in wb.states(l):
                self.assertFalse(a&d)
                legal=wb.moves(l,a,d,side)
                if not legal:continue
                count+=1
                reconstructed=tuple(wb.ALPHABET.index(c) for c in sparse[wb.key(l,a,d,side)]) if wb.key(l,a,d,side) in sparse else legal
                self.assertEqual(reconstructed,wb.policies(l,a,d,side)[1])
                for row,p in zip(lookup[wb.key(l,a,d,side)],wb.policies(l,a,d,side)):
                    self.assertEqual(tuple(wb.ALPHABET.index(c) for c in row),p)
                    self.assertTrue(set(p)<=set(legal))
                for m in legal:
                    i,j=wb.EDGES[m-1]
                    self.assertEqual(abs((i-1)//5-(j-1)//5)+abs((i-1)%5-(j-1)%5),1)
                    self.assertIn(wb.word(l,m),wb.WORDS[(l-1)//2])
                    self.assertFalse(wb.MASKS[m-1]&(a|d))
                    aa,dd=wb.step(a,d,side,m)
                    self.assertFalse(aa&dd)
                    self.assertEqual((aa|dd).bit_count(),(a|d).bit_count()+2)
        self.assertEqual(count,len(keys))

    def test_nature(self):
        keys,e,h=o.natur_bank()
        lookup=dict(zip(keys,zip(e,h)))
        self.assertEqual(len(keys),sum(len(o.natur_states(l)) for l in range(1,4)))
        for l,t in enumerate(o.NATUR_LAGEN,1):
            for a,d,r,k,side in o.natur_states(l):
                self.assertFalse(a&d)
                legal=o.natur_moves(t,a,d,k)
                self.assertTrue(legal)
                for row,p in zip(lookup[o.natur_key(l,a,d,r,k,side)],o.natur_policies(t,a,d,r,k,side)):
                    self.assertEqual(tuple(o.ALPHABET.index(c) for c in row),p)
                    self.assertTrue(set(p)<=set(legal))
                for i in legal:
                    aa,dd=o.natur_step(a,d,side,i)
                    self.assertFalse(aa&dd)
                    if i==10:self.assertEqual(legal,(10,))
                    else:self.assertEqual(o.bit(t,i),bool(k))
                    self.assertLessEqual(o.natur_points(aa),5)
                    self.assertLessEqual(o.natur_points(dd),5)

    def test_native_mapping(self):
        with zipfile.ZipFile(Path(__file__).with_name("Geistreiche.sb3")) as z:
            p=json.loads(z.read("project.json"));stage=p["targets"][0]
            ls={v[0]:v[1] for v in stage["lists"].values()}
            sites=sorted((int(t["name"].split(" ",2)[1]),t["name"].split(" ",2)[2]) for t in p["targets"] if t["name"].startswith("Ort "))
            self.assertEqual(ls["DuellOrtArt"],[o.ORT[n][0] for _,n in sites])
            self.assertEqual(ls["DuellOrtVariante"],[o.ORT[n][1] for _,n in sites])
            self.assertEqual(len(ls["DuellOrtArt"]),30)
            self.assertEqual(ls["WortGueltig"],[int(m in moves) for moves in wb.VALID for m in range(1,23)])
            self.assertEqual(ls["WortBankSchlüssel"],wb.hard_bank()[0])
            self.assertEqual(ls["WortSchwer"],wb.hard_bank()[1])
            self.assertNotIn("WortGraphen",ls)
            self.assertEqual(sum(c["name"].startswith("Wortbrücke ") for c in stage["costumes"]),14)
if __name__=="__main__":unittest.main()
