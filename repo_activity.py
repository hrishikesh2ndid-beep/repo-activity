"""Summarize local Git activity without sharing names, emails or messages."""
import argparse
import csv
import json
import subprocess
import sys
from collections import Counter
from datetime import datetime, timezone

DAY = 86400
METRICS = {"commits": "Commits", "merges": "Merge commits",
           "authors": "Author addresses", "active_days": "Active UTC dates"}


def summarize(lines, days, now, compare=False):
    windows = [(Counter(), set(), 0) for _ in range(2 if compare else 1)]
    for line in lines:
        timestamp, parents, email = line.rstrip("\n").split("\t", 2)
        index = (now - int(timestamp)) // (days * DAY)
        if 0 <= index < len(windows):
            counts, authors, merges = windows[index]
            day = datetime.fromtimestamp(int(timestamp), timezone.utc).date()
            counts[day.isoformat()] += 1
            if email.strip():
                authors.add(email.strip().casefold())
            windows[index] = counts, authors, merges + (len(parents.split()) > 1)

    def metrics(counts, authors, merges):
        return dict(days=days, commits=sum(counts.values()), merges=merges,
                    authors=len(authors), active_days=len(counts),
                    daily=dict(sorted(counts.items())))

    current = metrics(*windows[0])
    if compare:
        current["previous"] = metrics(*windows[1])
    return current


def report(path, days, compare=False):
    now = int(datetime.now(timezone.utc).timestamp())
    git = ["git", "-C", path]
    cmd = git + ["log", "--no-show-signature", "--no-notes", "--no-decorate",
                 "--format=%ct%x09%P%x09%aE", "HEAD"]
    with subprocess.Popen(cmd, stdout=subprocess.PIPE, encoding="utf8",
                          errors="replace", stderr=subprocess.DEVNULL) as process:
        data = summarize(process.stdout, days, now, compare)
    if process.returncode:
        raise ValueError("Check the path and ensure HEAD has at least one commit.")
    shallow = subprocess.run(git + ["rev-parse", "--is-shallow-repository"],
                             capture_output=True, text=True)
    if shallow.stdout.strip() == "true":
        print("Warning: shallow clone. Earlier commits may be missing.", file=sys.stderr)
    return data


def demo(days, compare):
    now = 1736942400  # 2025-01-15 12:00 UTC
    sample = [(0, "a b", "dev"), (0, "a", "sam"), (1, "", "dev"),
              (3, "b", "sam"), (6, "c", "dev"), (7, "d", "dev"),
              (11, "e", "dev"), (32, "f", "sam")]
    rows = (f"{now - age * DAY}\t{parents}\t{author}" for age, parents, author in sample)
    return summarize(rows, days, now, compare)


def render(data, markdown=False):
    previous = data.get("previous")
    title = f"Git activity | Last {data['days']} days"
    lines = [("## " if markdown else "") + title, ""]
    if markdown:
        lines += (["| Metric | Current | Previous | Change |", "|---|---:|---:|---:|"]
                  if previous else ["| Metric | Current |", "|---|---:|"])
    for key, label in METRICS.items():
        value = data[key]
        row = f"| {label} | {value} |" if markdown else f"{label:18} {value:6}"
        if previous:
            old = previous[key]
            delta = value - old
            row += (f" {old} | {delta:+} |" if markdown
                    else f"  ({delta:+} vs previous {data['days']} days)")
        lines.append(row)
    if data["daily"]:
        lines += ["", "Commits by UTC date", ""]
        if markdown:
            lines.append("```text")
        peak = max(data["daily"].values())
        for date, count in data["daily"].items():
            lines.append(f"{date}  {'#' * max(1, round(32 * count / peak))} {count}")
        if markdown:
            lines.append("```")
    return "\n".join(lines)


def write_csv(data, output):
    writer = csv.writer(output, lineterminator="\n")
    writer.writerow(["window", "date", "commits"])
    for label, window in (("current", data), ("previous", data.get("previous"))):
        if window is not None:
            writer.writerows((label, date, count) for date, count in window["daily"].items())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", nargs="?", help="Git repository (default: current directory)")
    parser.add_argument("--days", type=int, default=30, help="rolling window length (default: 30)")
    parser.add_argument("--compare", action="store_true", help="include the preceding window")
    parser.add_argument("--demo", action="store_true", help="use built-in sample data")
    formats = parser.add_mutually_exclusive_group()
    formats.add_argument("--json", action="store_true", help="emit JSON")
    formats.add_argument("--markdown", action="store_true", help="emit a Markdown report")
    formats.add_argument("--csv", action="store_true", help="emit daily commit counts as CSV")
    args = parser.parse_args()
    if args.days < 1:
        parser.error("--days must be positive")
    if args.demo and args.path:
        parser.error("omit the repository path when using --demo")
    try:
        data = (demo(args.days, args.compare) if args.demo else
                report(args.path or ".", args.days, args.compare))
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    if args.csv:
        write_csv(data, sys.stdout)
    else:
        print(json.dumps(data, indent=2) if args.json else render(data, args.markdown))


if __name__ == "__main__":
    main()
