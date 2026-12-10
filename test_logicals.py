import unittest
from logicals import PUZZLES, REPLACEMENTS, validate, holds
# Include the repair catalog in the existing CI test command.
from test_korrumpierung import KorrumpierungTest

class LogicalTest(unittest.TestCase):
    def test_all_unique(self):
        for puzzle in PUZZLES + list(REPLACEMENTS.values()):
            with self.subTest(puzzle=puzzle["title"]):
                solution, start = validate(puzzle)
                self.assertTrue(all(holds(solution, c, puzzle["labels"]) for c in puzzle["clues"]))
                self.assertTrue(any(not holds(start, c, puzzle["labels"]) for c in puzzle["clues"]))

    def test_double_checks_numeric_values_not_card_indices(self):
        labels = ["24", "6", "48", "12"]
        self.assertTrue(holds((2,4,1,3), ("", "double", 2, 1), labels))
        self.assertFalse(holds((1,2,3,4), ("", "double", 2, 1), labels))
        self.assertTrue(holds((2,4,1,3), ("", "double", 4, 3), labels))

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
