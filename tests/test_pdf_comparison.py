import os
import struct
import subprocess
import sys
import tempfile
import unittest
import zlib
from itertools import permutations
from pathlib import Path


VERIFY = Path(__file__).resolve().parents[1] / "verify"


def pdf_object(number, body):
    return f"{number} 0 obj\n".encode("ascii") + body + b"\nendobj\n"


def flate_stream(payload, extra=b"", *, closing_eol=b"\n"):
    compressed = zlib.compress(payload)
    length = str(len(compressed)).encode("ascii")
    return (
        b"<< /Filter /FlateDecode /Length " + length + b" " + extra
        + b" >>\nstream\n" + compressed + closing_eol + b"endstream"
    )


def font_program(glyph, head_padding=0):
    header = struct.pack(">IHHHH", 0x00010000, 2, 32, 1, 0)
    directory = struct.pack(
        ">4sIII4sIII", b"head", 0, 44 + head_padding, 54, b"glyf", 0, 100 + head_padding, len(glyph),
    )
    return header + directory + bytes(56 + head_padding) + glyph


def font_pdf(glyph, head_padding=0):
    return b"%PDF-1.5\n" + b"".join([
        pdf_object(1, b"<< /BaseFont /ABCDEF+Body /FontDescriptor 2 0 R >>"),
        pdf_object(2, b"<< /FontFile2 3 0 R >>"),
        pdf_object(3, flate_stream(font_program(glyph, head_padding))),
        pdf_object(4, b"<< /BaseFont /GHIJKL+Title /FontDescriptor 5 0 R >>"),
        pdf_object(5, b"<< /FontFile2 6 0 R >>"),
        pdf_object(6, flate_stream(font_program(b"same"))),
    ]) + b"%%EOF\n"


class PdfComparisonTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)

    def run_script(self, name, *args):
        result = subprocess.run(
            [sys.executable, str(VERIFY / name), *(str(arg) for arg in args)],
            cwd=self.root, capture_output=True, encoding="utf-8", timeout=15,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        return result.stdout

    def test_basic_text_decodes_hex_tj_with_the_current_font(self):
        sample = self.root / "hex-tj.pdf"
        output = self.root / "hex-tj.txt"
        sample.write_bytes(b"%PDF-1.5\n" + b"".join([
            pdf_object(1, b"<< /Type /Font /Subtype /Type1 /ToUnicode 4 0 R >>"),
            pdf_object(2, b"<< /Type /Font /Subtype /Type1 /ToUnicode 5 0 R >>"),
            pdf_object(3, b"<< /Font << /F1 1 0 R /F2 2 0 R >> >>"),
            pdf_object(4, flate_stream(b"1 beginbfrange\n<01> <02> <0041>\nendbfrange")),
            pdf_object(5, flate_stream(b"1 beginbfchar\n<01> <0058>\nendbfchar")),
            pdf_object(6, flate_stream(b"BT /F1 12 Tf <0102> Tj /F2 12 Tf [<01>] TJ <01> Tj ET")),
        ]) + b"%%EOF\n")

        self.run_script("pdf_text.py", sample, output)
        self.assertEqual(output.read_text(encoding="utf-8"), "AB X X")

    def test_basic_text_ignores_pdf_whitespace_and_pads_odd_hex_strings(self):
        sample = self.root / "hex-whitespace.pdf"
        output = self.root / "hex-whitespace.txt"
        cmap = (
            b"1 beginbfrange\n<01> <02> <0041>\nendbfrange\n"
            b"1 beginbfchar\n<20> <0043>\nendbfchar"
        )
        content = b"BT /F1 12 Tf <0 1\n0 2> Tj [<0\x002> -200 <0\r1>] TJ <2> Tj ET"
        sample.write_bytes(b"%PDF-1.5\n" + b"".join([
            pdf_object(1, b"<< /Type /Font /Subtype /Type1 /ToUnicode 3 0 R >>"),
            pdf_object(2, b"<< /Font << /F1 1 0 R >> >>"),
            pdf_object(3, flate_stream(cmap)),
            pdf_object(4, flate_stream(content)),
        ]) + b"%%EOF\n")

        self.run_script("pdf_text.py", sample, output)
        self.assertEqual(output.read_text(encoding="utf-8"), "AB B A C")

    def test_basic_text_reads_two_byte_codes_from_the_cmap_codespace(self):
        sample = self.root / "two-byte.pdf"
        output = self.root / "two-byte.txt"
        two_byte = (b"1 begincodespacerange\n<0000> <FFFF>\nendcodespacerange\n"
                    b"1 beginbfrange\n<0000> <00FF> <0000>\nendbfrange")
        sample.write_bytes(b"%PDF-1.5\n" + b"".join([
            pdf_object(1, b"<< /Type /Font /Subtype /Type0 /ToUnicode 4 0 R >>"),
            pdf_object(2, b"<< /Type /Font /Subtype /Type1 /ToUnicode 5 0 R >>"),
            pdf_object(3, b"<< /Font << /F1 1 0 R /F2 2 0 R >> >>"),
            pdf_object(4, flate_stream(two_byte)),
            pdf_object(5, flate_stream(b"1 beginbfchar\n<41> <0058>\nendbfchar")),
            pdf_object(6, flate_stream(b"BT /F1 12 Tf <00410042> Tj /F2 12 Tf <41> Tj ET")),
        ]) + b"%%EOF\n")

        self.run_script("pdf_text.py", sample, output)
        self.assertEqual(output.read_text(encoding="utf-8"), "AB X")

    def test_text_extractors_ignore_whitespace_in_cmap_hex_strings(self):
        sample = self.root / "cmap-whitespace.pdf"
        output = self.root / "cmap-whitespace.txt"
        cmap = (
            b"1 begincodespacerange\n<01 00> <01 ff>\nendcodespacerange\n"
            b"1 beginbfchar\n<01 01> <00 41>\nendbfchar\n"
            b"2 beginbfrange\n<01 02> <01 03> <00 42>\n"
            b"<01 04> <01 05> [<00\n44> <00\t45>]\nendbfrange"
        )
        sample.write_bytes(b"%PDF-1.5\n" + b"".join([
            pdf_object(1, b"<< /Type /Font /Subtype /Type0 /ToUnicode 3 0 R >>"),
            pdf_object(2, b"<< /Font << /F1 1 0 R >> >>"),
            pdf_object(3, flate_stream(cmap)),
            pdf_object(4, flate_stream(b"BT /F1 12 Tf <01010102010301040105> Tj ET")),
        ]) + b"%%EOF\n")

        self.run_script("pdf_text.py", sample, output)
        self.assertEqual(output.read_text(encoding="utf-8"), "ABCDE")

        deep_output = self.root / "cmap-whitespace-deep.txt"
        self.run_script("pdf_text_deep.py", sample, "--out", deep_output)
        self.assertEqual(deep_output.read_text(encoding="utf-8"), "ABCDE")

    def test_basic_text_reads_streams_ending_with_carriage_return(self):
        sample = self.root / "cr-stream-end.pdf"
        output = self.root / "cr-stream-end.txt"
        cmap = b"1 beginbfrange\n<01> <04> <0041>\nendbfrange"
        content = b"BT /F1 12 Tf [<01020304>] TJ ET"
        sample.write_bytes(b"%PDF-1.5\n" + b"".join([
            pdf_object(1, b"<< /Type /Font /Subtype /Type1 /ToUnicode 3 0 R >>"),
            pdf_object(2, b"<< /Font << /F1 1 0 R >> >>"),
            pdf_object(3, flate_stream(cmap, closing_eol=b"\r")),
            pdf_object(4, flate_stream(content, closing_eol=b"\r")),
        ]) + b"%%EOF\n")

        self.run_script("pdf_text.py", sample, output)
        self.assertEqual(output.read_text(encoding="utf-8"), "ABCD")

    def test_basic_text_preserves_flate_stream_bytes_and_utf16_mappings(self):
        content = b"BT /F1 12 Tf [<01020304>] TJ ET"
        # With an LF separator, this CR is the last compressed byte.
        self.assertEqual(zlib.compress(content)[-1:], b"\r")
        unicode_cmap = (
            b"4 beginbfchar\n<01> <D834DD1E>\n<02> <00660069>\n"
            b"<03> <0041>\n<04> <E9>\nendbfchar"
        )
        ranged_unicode_cmap = (
            b"2 beginbfrange\n<01> <02> <D834DD1E>\n"
            b"<03> <04> <00660069>\nendbfrange"
        )
        array_cmap = (
            b"2 beginbfrange\n<01> <03> [<D834DD1E> <00660069>\n"
            b"<0042>]\n<04> <04> <0043>\nendbfrange"
        )
        for name, cmap, stream, expected in (
            ("utf16-range", ranged_unicode_cmap, content, "\U0001d11e\U0001d11ffifj"),
            ("range-array", array_cmap, content, "\U0001d11efiBC"),
            ("flate-cr", b"1 beginbfrange\n<01> <04> <0041>\nendbfrange", content, "ABCD"),
            ("utf16", unicode_cmap, content + b"\n", "\U0001d11efiA\u00e9"),
        ):
            with self.subTest(name=name):
                sample = self.root / f"{name}.pdf"
                output = self.root / f"{name}.txt"
                sample.write_bytes(b"%PDF-1.5\n" + b"".join([
                    pdf_object(1, b"<< /Type /Font /Subtype /Type1 /ToUnicode 3 0 R >>"),
                    pdf_object(2, b"<< /Font << /F1 1 0 R >> >>"),
                    pdf_object(3, flate_stream(cmap)),
                    pdf_object(4, flate_stream(stream)),
                ]) + b"%%EOF\n")

                self.run_script("pdf_text.py", sample, output)
                self.assertEqual(output.read_text(encoding="utf-8"), expected)

    def test_mail_comparisons_stop_if_the_current_pdf_cannot_be_read(self):
        sample = self.root / "paper.pdf"
        missing = self.root / "missing.pdf"
        mbox = self.root / "mbox"
        scratch = self.root / "scratch"
        mbox.mkdir()
        scratch.mkdir()
        paper = b"a purely peer to peer version what happened while they were gone"
        content = b"BT /F1 12 Tf <" + paper.hex().encode("ascii") + b"> Tj ET"
        sample.write_bytes(b"%PDF-1.5\n" + b"".join([
            pdf_object(1, b"<< /Type /Font /Subtype /Type1 /ToUnicode 3 0 R >>"),
            pdf_object(2, b"<< /Font << /F1 1 0 R >> >>"),
            pdf_object(3, flate_stream(b"1 beginbfrange\n<20> <7E> <0020>\nendbfrange")),
            pdf_object(4, flate_stream(content)),
        ]) + b"%%EOF\n")

        temp = str(scratch)
        env = dict(os.environ, TMPDIR=temp, TEMP=temp, TMP=temp)
        for script in ("whitepaper_body_in_mail.py", "whitepaper_quoted_passages.py"):
            with self.subTest(script=script):
                command = [sys.executable, str(VERIFY / script), str(mbox)]
                valid = subprocess.run(
                    [*command, str(sample)], cwd=self.root, env=env,
                    capture_output=True, encoding="utf-8", timeout=15,
                )
                self.assertEqual(valid.returncode, 0, valid.stdout + valid.stderr)

                failed = subprocess.run(
                    [*command, str(missing)], cwd=self.root, env=env,
                    capture_output=True, encoding="utf-8", timeout=15,
                )
                self.assertNotEqual(failed.returncode, 0, failed.stdout)
                self.assertIn("missing.pdf", failed.stderr)
                self.assertEqual(failed.stdout, "")
                self.assertEqual(list(scratch.iterdir()), [])

    def test_font_reports_distinguish_base_font_names_with_punctuation(self):
        normal = self.root / "normal.pdf"
        bold = self.root / "bold.pdf"
        source = font_pdf(b"same").replace(b"GHIJKL+Title", b"GHIJKL+Title_Serif")
        normal.write_bytes(source.replace(b"ABCDEF+Body", b"ABCDEF+Body,Regular"))
        bold.write_bytes(source.replace(b"ABCDEF+Body", b"ABCDEF+Body,Bold"))

        for script in ("pdf_structure.py", "pdf_fonts.py"):
            with self.subTest(script=script):
                report = self.run_script(script, normal, bold)
                self.assertIn("ABCDEF+Body,Regular", report)
                self.assertIn("ABCDEF+Body,Bold", report)
                self.assertIn("GHIJKL+Title_Serif", report)
                if script == "pdf_structure.py":
                    self.assertIn("identical font set AND order across all inputs: False", report)
                else:
                    self.assertIn("byte-identical font programs: 1/3", report)

    def test_font_reports_normalize_pdf_name_escapes_once(self):
        source = font_pdf(b"same")
        plain = self.root / "plain.pdf"
        escaped = self.root / "escaped.pdf"
        literal_hash = self.root / "literal-hash.pdf"
        different_program = self.root / "different-program.pdf"
        plain.write_bytes(source.replace(b"ABCDEF+Body", b"ABCDEF+Body,Bold"))
        escaped.write_bytes(source.replace(b"ABCDEF+Body", b"ABCDEF+Body#2cBold"))
        literal_hash.write_bytes(source.replace(b"ABCDEF+Body", b"ABCDEF+Body#232cBold"))
        different_program.write_bytes(font_pdf(b"different").replace(b"ABCDEF+Body", b"ABCDEF+Body#2CBold"))

        for script in ("pdf_structure.py", "pdf_fonts.py"):
            with self.subTest(script=script):
                report = self.run_script(script, plain, escaped)
                self.assertIn("ABCDEF+Body,Bold", report)
                if script == "pdf_structure.py":
                    self.assertIn("identical font set AND order across all inputs: True", report)
                    self.assertIn("identical font set AND order across all inputs: False",
                                  self.run_script(script, plain, literal_hash))
                else:
                    self.assertIn("byte-identical font programs: 2/2", report)
                    self.assertIn("byte-identical font programs: 1/3",
                                  self.run_script(script, plain, literal_hash))
                    self.assertIn("byte-identical font programs: 1/2",
                                  self.run_script(script, plain, different_program))

    def test_font_comparison_rejects_conflicting_programs_for_name_aliases(self):
        sample = self.root / "conflicting.pdf"
        sample.write_bytes(font_pdf(b"different").replace(b"ABCDEF+Body", b"A#2CB")
                           .replace(b"GHIJKL+Title", b"A,B"))
        result = subprocess.run(
            [sys.executable, str(VERIFY / "pdf_fonts.py"), str(sample), str(sample)],
            cwd=self.root, capture_output=True, encoding="utf-8", timeout=15,
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("conflicting embedded font programs", result.stderr)
        self.assertEqual(result.stdout, "")

    def test_font_comparison_rejects_alias_conflicts_in_every_order(self):
        sample = self.root / "ordered-aliases.pdf"
        streams = b"".join([
            pdf_object(2, b"<< /FontFile2 3 0 R >>"),
            pdf_object(3, flate_stream(font_program(b"first"))),
            pdf_object(5, b"<< /FontFile2 6 0 R >>"),
            pdf_object(6, flate_stream(font_program(b"other"))),
        ])
        bindings = (b"A,B /FontDescriptor 2", b"A#2CB /FontDescriptor 2", b"A#2CB /FontDescriptor 5")
        for order in permutations(bindings):
            with self.subTest(order=order):
                fonts = b"".join(
                    pdf_object(number, b"<< /BaseFont /" + binding + b" 0 R >>")
                    for number, binding in enumerate(order, 7)
                )
                sample.write_bytes(b"%PDF-1.5\n" + fonts + streams + b"%%EOF\n")
                result = subprocess.run(
                    [sys.executable, str(VERIFY / "pdf_fonts.py"), str(sample), str(sample)],
                    cwd=self.root, capture_output=True, encoding="utf-8", timeout=15,
                )
                self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
                self.assertIn("conflicting embedded font programs for PDF name A,B", result.stderr)
                self.assertEqual(result.stdout, "")

    def test_font_comparison_keeps_the_last_program_for_one_spelling(self):
        repeated = self.root / "same-spelling.pdf"
        expected = self.root / "last-binding.pdf"
        repeated.write_bytes(
            font_pdf(b"first").replace(b"ABCDEF+Body", b"A,B").replace(b"GHIJKL+Title", b"A,B")
        )
        expected.write_bytes(
            font_pdf(b"same").replace(b"ABCDEF+Body", b"A,B").replace(b"GHIJKL+Title", b"A,B")
        )
        report = self.run_script("pdf_fonts.py", repeated, expected)
        self.assertIn("byte-identical font programs: 1/1", report)

    def test_font_reports_reject_invalid_pdf_name_escapes(self):
        for raw in (b"ABCDEF+Body#G0", b"ABCDEF+Body#00"):
            bad = self.root / "bad.pdf"
            bad.write_bytes(font_pdf(b"same").replace(b"ABCDEF+Body", raw))
            for script in ("pdf_structure.py", "pdf_fonts.py"):
                with self.subTest(script=script, raw=raw):
                    result = subprocess.run(
                        [sys.executable, str(VERIFY / script), str(bad), str(bad)],
                        cwd=self.root, capture_output=True, encoding="utf-8", timeout=15,
                    )
                    self.assertNotEqual(result.returncode, 0)
                    self.assertIn("invalid PDF name escape", result.stderr)
                    self.assertEqual(result.stdout, "")

    def test_structure_reports_the_latest_file_id_pair(self):
        prefix = b"%PDF-1.5\n"
        initial = prefix + b"trailer << /ID [<abcd><abcd>] >>\n%%EOF\n"
        files = {
            "initial.pdf": initial,
            "updated.pdf": initial + b"trailer << /Prev 9 /ID [<abcd><abce>] >>\n%%EOF\n",
            "hex-case.pdf": prefix + b"trailer << /ID [<abcd><ABCD>] >>\n%%EOF\n",
            "no-id.pdf": prefix + b"trailer << /Size 1 >>\n%%EOF\n",
        }
        for name, data in files.items():
            (self.root / name).write_bytes(data)

        output = self.run_script("pdf_structure.py", *files)
        self.assertRegex(output, r"(?m)^\s*ID\[0\]==ID\[1\][ \t]+yes[ \t]+no[ \t]+yes[ \t]+absent$")

    def test_structure_compares_decoded_hex_file_ids(self):
        prefix = b"%PDF-1.5\n"
        initial = prefix + b"trailer << /ID [<abcd><abcd>] >>\n%%EOF\n"
        files = {
            "wrapped.pdf": prefix + b"trailer << /ID\x00[<AB C\tD><ab\ncd>] >>\n%%EOF\n",
            "updated.pdf": initial + b"trailer << /Prev 9 /ID [<ab cd><ab\fce>] >>\n%%EOF\n",
            "odd-digit.pdf": prefix + b"trailer << /ID [<abc><ABC0>] >>\n%%EOF\n",
        }
        for name, data in files.items():
            (self.root / name).write_bytes(data)

        output = self.run_script("pdf_structure.py", *files)
        self.assertRegex(output, r"(?m)^\s*ID\[0\]==ID\[1\][ \t]+yes[ \t]+no[ \t]+yes$")

    def test_structure_keeps_pdfs_with_the_same_basename(self):
        first = Path("draft") / "bitcoin.pdf"
        second = Path("canonical") / "bitcoin.pdf"
        for path, glyph, font in [(first, b"test", b"Title"), (second, b"tent", b"Other")]:
            (self.root / path).parent.mkdir()
            (self.root / path).write_bytes(font_pdf(glyph).replace(b"GHIJKL+Title", b"GHIJKL+" + font))

        output = self.run_script("pdf_structure.py", first, second)
        self.assertIn(str(first), output)
        self.assertIn(str(second), output)
        self.assertRegex(output, r"(?m)^\s*version\s+%PDF-1\.5\s+%PDF-1\.5$")
        self.assertIn("identical font set AND order across all inputs: False", output)

    def test_font_comparison_uses_the_declared_stream_length(self):
        program = font_program(b"test")
        length = str(len(program)).encode("ascii")
        raw_stream = b"<< /Length " + length + b" /Length1 " + length + b" >>\nstream\n"
        referenced = b"<< /Length 4 2 R /Length1 " + length + b" >>\nstream\n"
        streams = (
            ("lf.pdf", raw_stream + program + b"\nendstream", b""),
            ("crlf.pdf", raw_stream + program + b"\r\nendstream", b""),
            ("flate.pdf", flate_stream(program), b""),
            ("indirect.pdf", referenced + program + b"\r\nendstream", b"4 2 obj\n" + length + b"\nendobj\n"),
        )
        for name, stream, length_object in streams:
            (self.root / name).write_bytes(b"%PDF-1.5\n" + b"".join([
                pdf_object(1, b"<< /BaseFont /ABCDEF+Body /FontDescriptor 2 0 R >>"),
                pdf_object(2, b"<< /FontFile2 3 0 R >>"),
                pdf_object(3, stream),
                length_object,
            ]) + b"%%EOF\n")

        output = self.run_script("pdf_fonts.py", *(name for name, _, _ in streams))
        self.assertIn("byte-identical font programs: 1/1", output)

    def test_font_comparison_keeps_pdfs_with_the_same_basename(self):
        first = Path("draft") / "bitcoin.pdf"
        second = Path("canonical") / "bitcoin.pdf"
        for path, glyph in [(first, b"test"), (second, b"tent")]:
            (self.root / path).parent.mkdir()
            (self.root / path).write_bytes(font_pdf(glyph))

        output = self.run_script("pdf_fonts.py", first, second)
        self.assertIn(str(first), output)
        self.assertIn(str(second), output)
        self.assertIn("byte-identical font programs: 1/2", output)
        self.assertIn("ABCDEF+Body ([1] bitcoin.pdf vs [2] bitcoin.pdf): 104 vs 104 bytes, 1 differing", output)

    def test_font_comparison_reports_every_differing_pair(self):
        samples = ["first.pdf", "second.pdf", "third.pdf", "fourth.pdf"]
        for name, glyph in zip(samples, [b"test", b"test", b"tent", b"west"]):
            (self.root / name).write_bytes(font_pdf(glyph))

        for count, expected in [
            (3, [("first", "third", 1), ("second", "third", 1)]),
            (4, [("first", "third", 1), ("first", "fourth", 1), ("second", "third", 1),
                 ("second", "fourth", 1), ("third", "fourth", 2)]),
        ]:
            with self.subTest(count=count):
                output = self.run_script("pdf_fonts.py", *samples[:count])
                self.assertIn("byte-identical font programs: 1/2", output)
                self.assertEqual(output.count("ABCDEF+Body ("), len(expected))
                for left, right, differences in expected:
                    self.assertRegex(
                        output,
                        rf"ABCDEF\+Body \({left}\.pdf vs {right}\.pdf\): 104 vs 104 bytes, {differences} differing\n"
                        rf"\s*glyf\s+len=4\s+differing: {differences}",
                    )

    def test_font_comparison_reports_pairs_when_another_pdf_lacks_the_font(self):
        (self.root / "first.pdf").write_bytes(font_pdf(b"test"))
        (self.root / "second.pdf").write_bytes(font_pdf(b"test").replace(b"ABCDEF+Body", b"ABCDEF+Other"))
        (self.root / "third.pdf").write_bytes(font_pdf(b"tent"))

        output = self.run_script("pdf_fonts.py", "first.pdf", "second.pdf", "third.pdf")
        self.assertIn("ABCDEF+Body (first.pdf vs third.pdf): 104 vs 104 bytes, 1 differing", output)

    def test_font_comparison_counts_table_differences_at_each_fonts_offsets(self):
        (self.root / "first.pdf").write_bytes(font_pdf(b"test"))
        (self.root / "second.pdf").write_bytes(font_pdf(b"test!", head_padding=4))

        output = self.run_script("pdf_fonts.py", "first.pdf", "second.pdf")
        self.assertRegex(output, r"glyf\s+len=4/5\s+differing: 1")
        self.assertRegex(output, r"head\s+len=54\s+differing: 0")

    def test_deep_text_preserves_pdf_literal_string_bytes(self):
        sample = self.root / "literal-escapes.pdf"
        output = self.root / "literal-escapes.txt"
        # Give LF and CR distinct glyphs so newline translation cannot hide a mismatch.
        cmap = b"2 beginbfchar\n<0A> <004C>\n<0D> <0052>\nendbfchar"
        for separator, expected in (
            (b"\\\n", "AB"),
            (b"\\\r", "AB"),
            (b"\\\r\n", "AB"),
            (b"\n", "ALB"),
            (b"\r", "ALB"),
            (b"\r\n", "ALB"),
            (b"\\Z", "AZB"),
            (b"\\r", "ARB"),
            (b"\\050", "A(B"),
        ):
            with self.subTest(separator=separator):
                content = b"BT /F1 12 Tf (A" + separator + b"B) Tj ET"
                sample.write_bytes(b"%PDF-1.5\n" + b"".join([
                    pdf_object(1, b"<< /Type /Font /Subtype /Type1 /ToUnicode 3 0 R >>"),
                    pdf_object(2, b"<< /Font << /F1 1 0 R >> >>"),
                    pdf_object(3, flate_stream(cmap)),
                    pdf_object(4, flate_stream(content)),
                ]) + b"%%EOF\n")
                self.run_script("pdf_text_deep.py", sample, "--out", output)
                self.assertEqual(output.read_text(encoding="utf-8"), expected)

    def test_deep_text_ignores_embedded_font_programs(self):
        sample = self.root / "font-program-text.pdf"
        output = self.root / "font-program-text.txt"
        for key in (b"FontFile", b"FontFile2", b"FontFile3"):
            with self.subTest(key=key):
                sample.write_bytes(b"%PDF-1.5\n" + b"".join([
                    pdf_object(1, b"<< /Type /Font /FontDescriptor 5 0 R >>"),
                    pdf_object(2, b"<< /Type /Page /Contents 3 0 R "
                               b"/Resources << /Font << /F1 1 0 R >> >> >>"),
                    pdf_object(3, flate_stream(b"BT /F1 12 Tf (Visible text) Tj ET")),
                    pdf_object(4, flate_stream(b"\x00\x01\x00\x00BT (Font program bytes) Tj ET")),
                    pdf_object(5, b"<< /Type/FontDescriptor/" + key + b" 4 0 R >>"),
                ]) + b"%%EOF\n")
                self.run_script("pdf_text_deep.py", sample, "--out", output)
                self.assertEqual(output.read_text(encoding="utf-8"), "Visible text")

    def test_deep_text_does_not_reuse_the_map_of_the_previous_font(self):
        sample = self.root / "font-switch.pdf"
        output = self.root / "font-switch.txt"
        sample.write_bytes(b"%PDF-1.5\n" + b"".join([
            pdf_object(1, b"<< /Type /Font /Subtype /Type1 /ToUnicode 4 0 R >>"),
            pdf_object(2, b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>"),
            pdf_object(3, b"<< /Font << /F1 1 0 R /F2 2 0 R >> >>"),
            pdf_object(4, flate_stream(b"1 beginbfchar\n<41> <0058>\nendbfchar")),
            pdf_object(5, flate_stream(b"BT /F1 12 Tf <41> Tj /F2 12 Tf (A) Tj /F1 12 Tf <41> Tj ET")),
        ]) + b"%%EOF\n")

        self.run_script("pdf_text_deep.py", sample, "--out", output)
        self.assertEqual(output.read_text(encoding="utf-8"), "XAX")

    def test_deep_text_drops_control_codes_from_unmapped_fonts(self):
        sample = self.root / "control-codes.pdf"
        output = self.root / "control-codes.txt"
        sample.write_bytes(b"%PDF-1.5\n" + b"".join([
            pdf_object(1, b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>"),
            pdf_object(2, b"<< /Font << /F1 1 0 R >> >>"),
            pdf_object(3, flate_stream(b"BT /F1 12 Tf <41004209431F447F45> Tj (\\000F\\351) Tj ET")),
        ]) + b"%%EOF\n")

        self.run_script("pdf_text_deep.py", sample, "--out", output)
        self.assertEqual(output.read_text(encoding="utf-8"), "AB\tCDEF\u00e9")

    def test_deep_text_keeps_line_breaks_from_t_star(self):
        sample = self.root / "lines.pdf"
        output = self.root / "lines.txt"
        content = (
            b"/T* BMC\nBT /F1 12 Tf 14 TL (one) Tj T* (two) Tj "
            b"T*\n(three) Tj T*(four) Tj ET\nEMC"
        )
        sample.write_bytes(b"%PDF-1.5\n" + b"".join([
            pdf_object(1, b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>"),
            pdf_object(2, b"<< /Font << /F1 1 0 R >> >>"),
            pdf_object(3, flate_stream(content)),
        ]) + b"%%EOF\n")

        self.run_script("pdf_text_deep.py", sample, "--out", output)
        self.assertEqual(output.read_text(encoding="utf-8"), "one\ntwo\nthree\nfour")

    def test_deep_text_decodes_utf16_sequences_from_incrementing_ranges(self):
        sample = self.root / "ranges.pdf"
        output = self.root / "ranges.txt"
        # Within a byte; past 0xFF, carried into the byte before (as pdf.js does); no carry left.
        for start, tail in [(b"00FE", "\u00fe\u00ff"), (b"00FF", "\u00ff\u0100"), (b"FFFF", "\uffff")]:
            with self.subTest(start=start):
                cmap = (
                    b"3 beginbfrange\n"
                    b"<0001> <0002> <D83DDE00>\n"
                    b"<0003> <0004> <00660069>\n"
                    b"<0005> <0006> <" + start + b">\nendbfrange"
                )
                sample.write_bytes(b"%PDF-1.5\n" + b"".join([
                    pdf_object(1, b"<< /Type /Font /Subtype /Type0 /Encoding /Identity-H /ToUnicode 4 0 R >>"),
                    pdf_object(2, b"<< /Font << /F1 1 0 R >> >>"),
                    pdf_object(3, flate_stream(b"BT /F1 12 Tf <000100020003000400050006> Tj ET")),
                    pdf_object(4, flate_stream(cmap)),
                ]) + b"%%EOF\n")

                self.run_script("pdf_text_deep.py", sample, "--out", output)
                self.assertEqual(output.read_text(encoding="utf-8"), "\U0001f600\U0001f601fifj" + tail)

    def test_deep_text_does_not_read_array_values_as_source_codes(self):
        sample = self.root / "array-range.pdf"
        output = self.root / "array-range.txt"
        cmap = (
            b"2 beginbfrange\n"
            b"<0001> <0003> [<0041> <0042> <0043>]\n"
            b"<0004> <0005> <0058>\n"
            b"endbfrange"
        )
        sample.write_bytes(b"%PDF-1.5\n" + b"".join([
            pdf_object(1, b"<< /Type /Font /Subtype /Type0 /Encoding /Identity-H /ToUnicode 4 0 R >>"),
            pdf_object(2, b"<< /Font << /F1 1 0 R >> >>"),
            pdf_object(3, flate_stream(b"BT /F1 12 Tf <000100020003004100040005> Tj ET")),
            pdf_object(4, flate_stream(cmap)),
        ]) + b"%%EOF\n")

        self.run_script("pdf_text_deep.py", sample, "--out", output)
        self.assertEqual(output.read_text(encoding="utf-8"), "ABCXY")

    def test_structure_counts_only_complete_pdf_page_type_names(self):
        other_types = self.root / "other-types.pdf"
        actual_pages = self.root / "page-types.pdf"
        other_types.write_bytes(b"%PDF-1.5\n" + b"".join([
            pdf_object(1, b"<< /Type /Pages /Count 0 >>"),
            pdf_object(2, b"<< /Type /PageLabel >>"),
            pdf_object(3, b"<< /Type /Page#20 >>"),
        ]) + b"%%EOF\n")
        actual_pages.write_bytes(b"%PDF-1.5\n" + b"".join([
            pdf_object(1, b"<< /Type/Page>>"),
            pdf_object(2, b"<< /Type\x00/Page/Parent 4 0 R >>"),
            pdf_object(3, b"<< /Type% page dictionary\r\n/Page /Parent 4 0 R >>"),
            pdf_object(4, b"<< /Type /Pages /Count 3 >>"),
        ]) + b"%%EOF\n")

        report = self.run_script("pdf_structure.py", other_types, actual_pages)
        self.assertRegex(report, r"(?m)^[ \t]*pages[ \t]+0[ \t]+3$")

    def test_structure_counts_indirect_object_headers(self):
        object_body = pdf_object(1, b"<<>>")
        samples = {
            "lf": object_body,
            "cr": object_body.replace(b"\n", b"\r"),
            "crlf": object_body.replace(b"\n", b"\r\n"),
            "spacing": b"  1\t0  obj<<>>\nendobj\n",
            "generation": b"1 2 obj\n<<>>\nendobj\n",
            "comment": b"1% object number\r0 obj\n<<>>\nendobj\n",
            "literal": pdf_object(1, b"(\n2 0 object\n)"),
        }
        paths = []
        for name, body in samples.items():
            path = self.root / f"{name}.pdf"
            eol = {"cr": b"\r", "crlf": b"\r\n"}.get(name, b"\n")
            path.write_bytes(b"%PDF-1.5" + eol + body + b"%%EOF" + eol)
            paths.append(path)

        report = self.run_script("pdf_structure.py", *paths)
        self.assertRegex(report, r"(?m)^[ \t]*objects(?:[ \t]+1){7}$")
