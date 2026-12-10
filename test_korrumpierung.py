import unittest
from korrumpierung import REPAIR_LOGICALS, REPAIR_QUIZZES, validate_catalog, pack_pools, add_quizzes
from logicals import validate, holds

class KorrumpierungTest(unittest.TestCase):
    def test_catalog(self):
        validate_catalog()
        for p in REPAIR_LOGICALS:
            solution, start = validate(p)
            self.assertTrue(all(holds(solution,c,p["labels"]) for c in p["clues"]))
            self.assertFalse(all(holds(start,c,p["labels"]) for c in p["clues"]))
    def test_pools(self):
        first={i:i for i in range(3,31)}
        cards={i:i+30 for i in first}
        quizzes={i:i+60 for i in first}
        pools=pack_pools(first,quizzes,cards,30)
        self.assertEqual(pools[:2],[[],[]])
        self.assertEqual(pools[2],[3,33,63])
        self.assertEqual(pools[-1],[30,60,90])
        self.assertEqual(len(set(sum(pools,[]))),84)
    def test_quiz_ids(self):
        tasks=[]
        ids=add_quizzes(tasks,lambda *a:a)
        self.assertEqual(len(tasks),28)
        self.assertEqual(ids[3],1)
        self.assertEqual(ids[30],28)

if __name__=="__main__":
    unittest.main()
