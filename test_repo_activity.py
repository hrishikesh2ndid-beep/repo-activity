import json
import subprocess
import tempfile
import unittest

from repo_activity import report, summarize


class HistoryTests(unittest.TestCase):
    def test_window_and_merge(self):
        rows = ["0\t\told", "1\ta\tdev", "86400\ta b\tDEV", "86401\tb\tfuture"]
        self.assertEqual(summarize(rows, 1, 86400), dict(
            days=1, commits=2, merges=1, authors=1, active_days=2,
            daily={"1970-01-01": 1, "1970-01-02": 1}))

    def test_quiet_window(self):
        self.assertEqual(summarize([], 7, 100)["daily"], {})

    def test_local_git(self):
        with tempfile.TemporaryDirectory() as path:
            git = ["git", "-C", path]
            subprocess.run(git + ["init", "-q"], check=True)
            with self.assertRaises(ValueError):
                report(path, 1)
            subprocess.run(git + ["-c", "user.name=Example", "-c",
                           "user.email=test@example.org", "commit", "--no-gpg-sign",
                           "-qm", "example", "--allow-empty"], check=True)
            data = report(path, 1)
            self.assertEqual(data["commits"], 1)
            self.assertNotIn("example.org", json.dumps(data))
