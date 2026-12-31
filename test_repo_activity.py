import io
import json
import subprocess
import sys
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

    def test_adjacent_windows(self):
        rows = ["0\t\told", "1\t\tdev", "86400\ta b\tDEV", "86401\tb\tnew"]
        data = summarize(iter(rows), 1, 172800, True)
        self.assertEqual(data["commits"], 1)
        self.assertEqual(data["previous"]["commits"], 2)
        self.assertEqual(data["previous"]["authors"], 1)
        self.assertEqual(data["previous"]["merges"], 1)

    def test_demo_markdown(self):
        from repo_activity import demo, render
        result = render(demo(7, True), True)
        self.assertIn("| Commits | 5 | 2 | +3 |", result)
        self.assertNotIn("sam", result)

    def test_quiet_comparison(self):
        from repo_activity import render
        data = summarize(["1\t\tdev"], 1, 86401, True)
        self.assertIn("| Commits | 0 | 1 | -1 |", render(data, True))

    def test_demo_csv(self):
        cmd = [sys.executable, "repo_activity.py", "--demo", "--days", "7", "--csv"]
        current = ["window,date,commits", "current,2025-01-09,1", "current,2025-01-12,1",
                   "current,2025-01-14,1", "current,2025-01-15,2"]
        previous = ["previous,2025-01-04,1", "previous,2025-01-08,1"]
        for extra, expected in [([], current), (["--compare"], current + previous)]:
            with self.subTest(extra=extra):
                result = subprocess.run(cmd + extra, capture_output=True, text=True, check=True)
                self.assertEqual(result.stdout.splitlines(), expected)
        for other in ("--json", "--markdown"):
            self.assertEqual(subprocess.run(cmd + [other], capture_output=True).returncode, 2)

    def test_quiet_csv(self):
        from repo_activity import write_csv
        output = io.StringIO()
        write_csv(summarize([], 7, 100, True), output)
        self.assertEqual(output.getvalue(), "window,date,commits\n")

    def test_cli(self):
        cmd = [sys.executable, "repo_activity.py", "--demo", "--json"]
        result = subprocess.run(cmd, capture_output=True, text=True, check=True)
        self.assertEqual(json.loads(result.stdout)["commits"], 7)
        for invalid in (["--days", "0"], ["--markdown"], ["."]):
            self.assertEqual(subprocess.run(cmd + invalid, capture_output=True).returncode, 2)
