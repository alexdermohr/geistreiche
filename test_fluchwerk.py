"""Exhaustive independent check of the authored 3×3 start-pattern bank."""
import unittest

from fluchwerk import BANKS, SOLUTIONS


class FluchwerkTest(unittest.TestCase):
    def test_all_click_masks_and_states(self):
        # Row-major cross masks, written independently from the generator.
        crosses = (0x00b, 0x017, 0x026, 0x059, 0x0ba, 0x134, 0x0c8, 0x1d0, 0x1a0)
        reached = {}
        for clicks in range(512):
            state = 0
            for cell, cross in enumerate(crosses):
                if clicks & (1 << cell):
                    state ^= cross
            self.assertNotIn(state, reached)
            reached[state] = clicks
        self.assertEqual(set(reached), set(range(512)))
        # Every state has exactly one parity mask. Any longer sequence
        # repeats a cell an even number of times, so cannot beat its weight.
        self.assertEqual(SOLUTIONS, tuple(reached[state] for state in range(512)))
        for bank, (low, high) in zip(BANKS, ((1, 2), (2, 3), (3, 4), (4, 5), (2, 3)), strict=True):
            self.assertGreater(len(bank), 1)
            self.assertNotIn(0, bank)
            self.assertEqual(set(bank), {state for state, mask in reached.items() if low <= mask.bit_count() <= high})
