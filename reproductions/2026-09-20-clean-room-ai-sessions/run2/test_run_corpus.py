"""Regression tests for the corpus runner. Run with unittest discover -s run2."""
import io
import unittest
from contextlib import redirect_stdout, redirect_stderr
from unittest.mock import patch

import run_corpus as runner


class CorpusTests(unittest.TestCase):
    def run_report(self):
        output = io.StringIO()
        with redirect_stdout(output), redirect_stderr(output):
            status = runner.main()
        return status, output.getvalue()

    def test_baseline(self):
        status, report = self.run_report()
        self.assertEqual(status, 0, report)

    def test_wrong_block_diagnostics(self):
        original = runner.load
        for field in ("stage", "reason"):
            def altered(name):
                data = original(name)
                if name == "blocks.json":
                    block = next(v for v in data["vectors"] if v["expect"] == "reject")
                    block[field] = "incorrect"
                return data

            with self.subTest(field=field), patch.object(runner, "load", altered):
                status, report = self.run_report()
                self.assertEqual(status, 1)
                self.assertIn("Unexpected result: blocks", report)
                self.assertIn("incorrect", report)

    def test_changed_known_difference(self):
        with patch.object(runner, "PB", runner.P1):
            status, report = self.run_report()
        self.assertEqual(status, 1)
        self.assertIn("Missing expected exception: evalscript JAN09-B bignum_add", report)

    def test_script_failure_and_internal_error(self):
        self.assertFalse(runner.V.eval_script(b"\\x75", [], runner.PB, checker=None))
        with patch.object(runner.V, "get_op", side_effect=IndexError("internal")):
            with self.assertRaisesRegex(IndexError, "internal"):
                runner.run_evalscript()
