import contextlib
import io
import json
import runpy
import sys
import unittest
from pathlib import Path
from unittest.mock import patch


SCRIPT = Path(__file__).resolve().parents[1] / "verify" / "sourceforge_download_stats.py"


class SourceForgeStatsTests(unittest.TestCase):
    def run_stats(self, fixture, project="bitcoin", *dates):
        with contextlib.ExitStack() as stack:
            response = stack.enter_context(io.BytesIO(json.dumps(fixture).encode("utf-8")))
            stdout = stack.enter_context(io.TextIOWrapper(io.BytesIO(), encoding="utf-8"))
            stack.enter_context(patch.object(sys, "argv", [str(SCRIPT), project, *dates]))
            stack.enter_context(contextlib.redirect_stdout(stdout))
            request = stack.enter_context(patch("urllib.request.urlopen", return_value=response))

            runpy.run_path(str(SCRIPT), run_name="__main__")

            request.assert_called_once()
            self.assertIn(f"/projects/{project}/", request.call_args.args[0].full_url)
            stdout.flush()
            return stdout.buffer.getvalue().decode("utf-8")

    def test_sourceforge_keeps_bitcoin_notes_out_of_other_projects(self):
        fixture = {"total": 7, "downloads": [["2008-12-01", 7]]}
        for project in ("bitcoin", "other-project"):
            with self.subTest(project=project):
                log = self.run_stats(fixture, project)
                self.assertIn("December 2008: 7", log)
                self.assertEqual("the whitepaper" in log, project == "bitcoin")

    def test_sourceforge_renders_daily_and_weekly_bucket_dates(self):
        for period, heading in (("daily", "day"), ("weekly", "week of")):
            with self.subTest(period=period):
                fixture = {
                    "period": period,
                    "total": 7,
                    "downloads": [["2008-12-08 00:00:00", 2], ["2008-12-15 00:00:00", 5]],
                }
                log = self.run_stats(fixture, "bitcoin", "2008-12-08", "2008-12-21")
                self.assertRegex(log, rf"{heading}\s+downloads")
                self.assertRegex(log, r"2008-12-08\s+2")
                self.assertRegex(log, r"2008-12-15\s+5")
                self.assertNotIn("December 2008:", log)

    def test_sourceforge_labels_the_effective_window_and_omits_a_partial_month_summary(self):
        fixture = {
            "period": "monthly",
            "start_date": "2008-12-01 00:00:00",
            "end_date": "2008-12-15 00:00:00",
            "total": 2,
            "downloads": [["2008-12-01", 2]],
        }
        log = self.run_stats(fixture)
        self.assertIn("2008-12-01 .. 2008-12-15", log)
        self.assertRegex(log, r"2008-12\s+2")
        self.assertNotIn("December 2008:", log)
