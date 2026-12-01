import unittest

from main import earliest_peak


class EarliestPeakTest(unittest.TestCase):
    def test_examples(self):
        examples = [
            ([(3, 4), (1, 6), (0, 7)], 3),
            ([(4, 5), (0, 3), (1, 9), (7, 8), (2, 6)], 2),
            ([(0, 5), (0, 5), (-4, 10)], 0),
        ]
        for calls, expected in examples:
            with self.subTest(calls=calls):
                self.assertEqual(earliest_peak(calls), expected)

    def test_touching_calls_do_not_overlap(self):
        self.assertEqual(earliest_peak([(0, 3), (3, 5)]), 0)

    def test_timestamp_limits(self):
        self.assertEqual(earliest_peak([(-10_000, 10_000), (-10_000, 0)]), -10_000)

    def test_no_active_calls(self):
        self.assertEqual(earliest_peak([]), 0)
        self.assertEqual(earliest_peak([(5, 5)]), 0)
