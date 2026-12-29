"""Separate a matching quotation from the meaning of its row."""
from unittest import TestCase
from verify import Citation, Reading, verify

ROWS = (("Elm", "T7", "14"), ("Oak", "T8", "18"), ("Elm", "T9", "23"))
TABLE = Reading("fare-sheet", 2, "\n".join(" ".join(row) for row in ROWS))


def locate(column, label, position=None):
    hits = [(n, row) for n, row in enumerate(ROWS)
            if row[column] == label and (position is None or n == position)]
    if len(hits) != 1:
        return None
    n, row = hits[0]
    start = sum(len(" ".join(r)) + 1 for r in ROWS[:n]) + len(" ".join(row[:-1])) + 1
    return Citation(TABLE.document, TABLE.edition, start, start + len(row[-1]), row[-1])


class RowIdentity(TestCase):
    def test_station_alone_cannot_choose_between_two_fares(self):
        self.assertIsNone(locate(0, "Elm"))

    def test_two_exact_quotes_can_belong_to_different_trips(self):
        earlier, later = locate(1, "T7"), locate(1, "T9")
        for quote in (earlier, later):
            self.assertEqual(verify(TABLE, quote), "Exact match")
        self.assertEqual((earlier.words, later.words), ("14", "23"))
        self.assertNotEqual(earlier.start, later.start)

    def test_station_and_physical_row_disambiguate(self):
        self.assertEqual(locate(0, "Elm", 2), locate(1, "T9"))
        self.assertIsNone(locate(0, "Elm", 1))

    def test_edition_change_invalidates_a_previous_span(self):
        newer = Reading(TABLE.document, 3, TABLE.line)
        self.assertEqual(verify(newer, locate(1, "T9")), "Stale edition")
