import unittest
from logicals import PUZZLES, REPLACEMENTS, validate, holds
# Include the repair catalog in the existing CI test command.
from test_korrumpierung import KorrumpierungTest

class LogicalTest(unittest.TestCase):
    def test_all_unique(self):
        for puzzle in PUZZLES + list(REPLACEMENTS.values()):
            with self.subTest(puzzle=puzzle["title"]):
                solution, start = validate(puzzle)
                self.assertTrue(all(holds(solution, c) for c in puzzle["clues"]))
                self.assertTrue(any(not holds(start, c) for c in puzzle["clues"]))

    def test_house_example(self):
        solution, _ = validate(PUZZLES[0])
        self.assertEqual(tuple(PUZZLES[0]["labels"][i-1] for i in solution),
                         ("Grün", "Rot", "Gelb", "Blau"))

    def test_direction(self):
        self.assertTrue(holds((1,2,3,4), ("", "right", 3, 2)))
        self.assertFalse(holds((1,2,3,4), ("", "right", 2, 3)))
        self.assertFalse(holds((1,2,3,4), ("", "not_next", 2, 3)))
        self.assertTrue(holds((1,2,3,4), ("", "not_next", 2, 4)))

if __name__ == "__main__":
    unittest.main()