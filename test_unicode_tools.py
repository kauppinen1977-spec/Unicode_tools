import math
import unittest

from unicode_tools import (
    count_graphemes,
    iter_chunks,
    normalize_text,
    parse_float,
    safe_ratio,
    strip_leading_characters,
)


class TestUnicodeTools(unittest.TestCase):
    def test_strip_leading_characters(self) -> None:
        text = "***¡¡¡mañana!!!"
        out = strip_leading_characters(text, chars="*!¡")
        self.assertEqual(out, "mañana!!!")

    def test_normalize_text_keeps_multilingual(self) -> None:
        text = "Helsinki – mañana – 中文 – 😀 – naïve"
        out = normalize_text(text, form="NFC")
        self.assertIn("mañana", out)
        self.assertIn("中文", out)
        self.assertIn("😀", out)

    def test_normalize_text_strip_diacritics(self) -> None:
        text = "naïve café mañana Ångström"
        out = normalize_text(text, strip_diacritics=True)
        self.assertEqual(out, "naive cafe manana Angstrom")

    def test_count_graphemes_combining(self) -> None:
        # "e" + combining acute accent should count as one grapheme.
        text = "e\u0301"
        self.assertEqual(count_graphemes(text), 1)

    def test_count_graphemes_emoji(self) -> None:
        text = "😀😀😀"
        self.assertEqual(count_graphemes(text), 3)

    def test_iter_chunks_long_string(self) -> None:
        text = "ä" * 5000
        chunks = list(iter_chunks(text, chunk_size=1024))
        self.assertEqual("".join(chunks), text)
        self.assertTrue(all(len(c) <= 1024 for c in chunks))

    def test_parse_float_infinities(self) -> None:
        pos = parse_float(" +Infinity ")
        neg = parse_float("-inf")
        self.assertTrue(pos.is_infinite)
        self.assertTrue(neg.is_infinite)
        self.assertEqual(pos.sign, 1)
        self.assertEqual(neg.sign, -1)
        self.assertTrue(math.isinf(pos.value))
        self.assertTrue(math.isinf(neg.value))
        self.assertGreater(pos.value, 0)
        self.assertLess(neg.value, 0)

    def test_safe_ratio_cases(self) -> None:
        self.assertTrue(math.isinf(safe_ratio(1.0, 0.0)))
        self.assertTrue(math.isnan(safe_ratio(math.inf, math.inf)))
        self.assertEqual(safe_ratio(1.0, math.inf), 0.0)
        self.assertTrue(math.isinf(safe_ratio(math.inf, 2.0)))


if __name__ == "__main__":
    unittest.main()
