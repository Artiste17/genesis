"""Standalone proposal test; no files, network or repository modifications."""
import re
import unittest

HEX = frozenset(b"0123456789abcdefABCDEF")
DELIMITERS = frozenset(b"()<>[]{}/%#")

def old_display(raw):
    return re.sub(rb"[\x00-\x20\x7f-\xff]", lambda m: b"#%02X" % m[0][0], raw).decode("ascii")

def canonical_name(raw):
    """Decode a valid PDF name token once, then render unambiguously."""
    decoded = bytearray()
    i = 0
    while i < len(raw):
        b = raw[i]
        if b == 35:
            pair = raw[i+1:i+3]
            if len(pair) != 2 or any(c not in HEX for c in pair):
                raise ValueError("Malformed PDF name escape")
            b = int(pair, 16)
            i += 3
        else:
            if b in DELIMITERS or b in (0, 9, 10, 12, 13, 32):
                raise ValueError("Unexpected raw delimiter or whitespace")
            i += 1
        if b == 0:
            raise ValueError("NUL is forbidden in PDF names")
        decoded.append(b)
    return "".join(chr(b) if 33 <= b <= 126 and b not in DELIMITERS else f"#{b:02X}" for b in decoded)

class PdfNameProposal(unittest.TestCase):
    def test_existing_behavior_shows_problem(self):
        self.assertNotEqual(old_display(b"A#2CB"), old_display(b"A,B"))

    def test_equivalent_comma(self):
        self.assertEqual(canonical_name(b"A#2CB"), canonical_name(b"A,B"))
        self.assertEqual(canonical_name(b"A#2cB"), "A,B")

    def test_distinct_typography(self):
        self.assertNotEqual(canonical_name(b"A,Bold"), canonical_name(b"A,Italic"))
        self.assertNotEqual(canonical_name(b"A,B"), canonical_name(b"a,B"))

    def test_literal_hash_is_not_decoded_twice(self):
        self.assertEqual(canonical_name(b"A#232CB"), "A#232CB")
        self.assertNotEqual(canonical_name(b"A#232CB"), canonical_name(b"A#2CB"))

    def test_delimiter_rendering(self):
        self.assertEqual(canonical_name(b"A#2fB"), "A#2FB")
        self.assertEqual(canonical_name(b"A#20B"), "A#20B")

    def test_high_byte(self):
        self.assertEqual(canonical_name(b"A#e9"), canonical_name(b"A\xe9"))

    def test_invalid_is_not_silently_normalized(self):
        for bad in (b"A#", b"A#G0", b"A#0", b"A#00B"):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                canonical_name(bad)

if __name__ == "__main__":
    unittest.main(verbosity=2)
