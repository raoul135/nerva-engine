from dataclasses import replace
from unittest import TestCase

from verify import Citation, Reading, example, verify


class SpanTests(TestCase):
    def setUp(self):
        self.record, self.quote = example()

    def check(self, expected, **change):
        self.assertEqual(verify(self.record, replace(self.quote, **change)), expected)

    def test_exact(self):
        self.check("Exact match")

    def test_transposed_digits(self):
        self.check("Text differs", words="81 litres")

    def test_another_document_even_with_same_content(self):
        self.check("Wrong document", document="cistern-08")

    def test_moved_span(self):
        self.check("Text differs", start=28, stop=37)

    def test_stale_even_when_line_unchanged(self):
        self.check("Stale edition", edition=2)

    def test_second_occurrence_is_valid_at_its_own_position(self):
        record = Reading("log", 1, "18 litres / 18 litres")
        second = Citation("log", 1, 12, 21, "18 litres")
        self.assertEqual(verify(record, second), "Exact match")
        self.assertEqual(verify(record, replace(second, start=11, stop=20)), "Text differs")

    def test_unicode_prefix_changes_byte_position(self):
        line = "💧e\u0301 18 litres"
        record = Reading("log", 1, line)
        claim = Citation("log", 1, 4, 13, "18 litres")
        self.assertEqual(verify(record, claim), "Exact match")
        self.assertNotEqual(len(line[:4].encode("utf-8")), claim.start)

    def test_invalid_span_cannot_be_silently_truncated(self):
        for a, b in [(-1, 8), (0, 0), (12, 2), (0, 500), (True, 7), (0.0, 4)]:
            with self.subTest(a=a, b=b):
                self.check("Invalid span", start=a, stop=b)

    def test_whitespace_is_not_a_quote(self):
        self.check("Text differs", start=4, stop=5, words=" ")
