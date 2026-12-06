import unittest
from flower_bank import FLOWERS, KEYS, ALL_WORDS, validate

class FlowerTest(unittest.TestCase):
    def test_all_flowers(self):
        validate()
        self.assertEqual(len(FLOWERS), 12)
        self.assertEqual(len(KEYS), len(set(KEYS)))
        self.assertGreaterEqual(len(ALL_WORDS), 400)
    def test_examples(self):
        self.assertIn("1:KARTE", KEYS)
        self.assertIn("1:ENTE", KEYS)
        self.assertIn("2:WALD", KEYS)
        self.assertNotIn("2:WELT", KEYS)
        self.assertNotIn("2:ENTE", KEYS)
    def test_same_word_can_be_in_multiple_flowers(self):
        self.assertIn("1:RATTE", KEYS)
        self.assertIn("2:RATTE", KEYS)
        self.assertIn("5:RATTE", KEYS)
        self.assertEqual(ALL_WORDS.count("RATTE"), 1)

if __name__ == "__main__":
    unittest.main()
