"""Summarize local Git history in UTC, without exposing contributor identities."""
import argparse
import json
import subprocess
from collections import Counter
from datetime import datetime, timezone


def summarize(lines, days, now):
    counts = Counter()
    authors = set()
    merges = 0
    for line in lines:
        timestamp, parents, email = line.rstrip("\n").split("\t", 2)
        age = now - int(timestamp)
        if 0 <= age < days * 86400:
            day = datetime.fromtimestamp(int(timestamp), timezone.utc).date()
            counts[day.isoformat()] += 1
            authors.add(email.strip().casefold())
            merges += len(parents.split()) > 1
    return dict(days=days, commits=sum(counts.values()), merges=merges,
                authors=len(authors), active_days=len(counts),
                daily=dict(sorted(counts.items())))


def report(path, days):
    now = int(datetime.now(timezone.utc).timestamp())
    cmd = ["git", "-C", path, "log", "--no-show-signature", "--no-notes",
           "--format=%ct%x09%P%x09%aE", "HEAD"]
    result = subprocess.run(cmd, capture_output=True, encoding="utf8", errors="replace")
    if result.returncode:
        raise ValueError("Choose a Git repository with at least one commit on HEAD.")
    return summarize(result.stdout.splitlines(), days, now)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", nargs="?", default=".")
    parser.add_argument("--days", type=int, default=30)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    if args.days < 1:
        parser.error("--days must be positive")
    try:
        data = report(args.path, args.days)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    if args.json:
        print(json.dumps(data, indent=2))
        return
    print("Last {days} days | {commits} commits ({merges} merges) | "
          "{authors} authors | {active_days} active UTC dates".format(**data))
    peak = max(data["daily"].values(), default=1)
    for day, count in data["daily"].items():
        print(day, "#" * max(1, round(32 * count / peak)), count)


if __name__ == "__main__":
    main()
