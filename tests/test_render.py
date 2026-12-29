from dataclasses import replace
from unittest import TestCase
from unittest.mock import patch

from render import cases, page
from verify import example


class RenderTests(TestCase):
    def test_selected_span_drives_heading_highlight_and_verdict(self):
        rows = list(cases())
        expected = [
            ("81 litres", "[29, 38)", "18 litres", "Text differs"),
            ("18 litres", "[29, 38)", "18 litres", "Exact match"),
            ("Moved span", "[28, 37)", "␠18 litre", "Text differs"),
            ("Old revision", "[29, 38)", "18 litres", "Stale edition"),
            ("Wrong source", "[29, 38)", "18 litres", "Wrong document"),
        ]
        self.assertEqual(len(rows), len(expected))
        for row, (label, span, selected, status) in zip(rows, expected):
            button, heading, body, verdict, detail, _ = row
            with self.subTest(case=label):
                self.assertEqual(button, label)
                self.assertEqual(heading, f"cistern-07 · v3 · {span}")
                self.assertIn(f"<mark>{selected}</mark>", body)
                self.assertEqual(verdict, status)
                self.assertIn(span, detail)

    def test_generated_panel_pairs_the_moved_span_with_its_proposed_quote(self):
        panel = page().split('<section id="case-2"', 1)[1].split('</section>', 1)[0]
        self.assertIn('Trusted source', panel)
        self.assertEqual(panel.count('cistern-07 · v3 · [28, 37)'), 2)
        self.assertIn('recorded<mark>␠18 litre</mark>s after rain.', panel)
        self.assertIn('Proposed quote', panel)
        self.assertIn('<blockquote>“18 litres”</blockquote>', panel)
        self.assertIn('<h2>Text differs</h2>', panel)

    def test_the_source_is_escaped_before_and_inside_the_mark(self):
        record, quote = example()
        line = "💧<>& rain & <4> end <tag>"
        start = line.index("& <4>")
        with patch("render.example", return_value=(
            replace(record, line=line),
            replace(quote, start=start, stop=start + 5, words="& <4>"),
        )):
            _, _, body, verdict, _, _ = list(cases())[1]
        self.assertEqual(verdict, "Exact match")
        self.assertEqual(body, "💧&lt;&gt;&amp; rain <mark>&amp; &lt;4&gt;</mark> end &lt;tag&gt;")

    def test_escaped_quote_and_document_in_the_actual_page(self):
        record, quote = example()
        with patch("render.example", return_value=(
            replace(record, document="<source>"),
            replace(quote, document="<draft>", words='</blockquote><script>'),
        )):
            html = page()
        self.assertIn("&lt;source&gt;", html)
        self.assertIn("&lt;draft&gt;", html)
        self.assertIn("&lt;/blockquote&gt;&lt;script&gt;", html)
        self.assertNotIn("</blockquote><script>", html)

    def test_shifted_span_keeps_the_final_s_outside_the_mark(self):
        _, _, body, _, _, _ = list(cases())[2]
        self.assertIn("recorded<mark>␠18 litre</mark>s after rain.", body)
