import contextlib
import io
import runpy
import sys
import unittest
from pathlib import Path
from unittest.mock import patch


SCRIPT = Path(__file__).resolve().parents[1] / "verify" / "sourceforge_download_stats.py"


class SourceForgeStatsTests(unittest.TestCase):
    def test_sourceforge_keeps_bitcoin_notes_out_of_other_projects(self):
        for project in ("bitcoin", "other-project"):
            with self.subTest(project=project), contextlib.ExitStack() as stack:
                response = stack.enter_context(io.BytesIO(
                    b'{"total":7,"downloads":[["2008-12-01",7]]}',
                ))
                stdout = stack.enter_context(io.TextIOWrapper(io.BytesIO(), encoding="utf-8"))
                stack.enter_context(patch.object(sys, "argv", [str(SCRIPT), project]))
                stack.enter_context(contextlib.redirect_stdout(stdout))
                request = stack.enter_context(patch("urllib.request.urlopen", return_value=response))

                runpy.run_path(str(SCRIPT), run_name="__main__")

                request.assert_called_once()
                self.assertIn(f"/projects/{project}/", request.call_args.args[0].full_url)
                stdout.flush()
                log = stdout.buffer.getvalue().decode("utf-8")
                self.assertIn("December 2008: 7", log)
                self.assertEqual("the whitepaper" in log, project == "bitcoin")
