# repo-activity

See when a Git branch was active without publishing author names, email addresses or commit messages. Generate a terminal chart for a weekly check-in or save aggregate counts as JSON.

## Run locally

Requires Python 3.9+ and Git on your PATH. No packages, network connection or API key are needed.

~~~sh
python repo_activity.py . --days 7
python repo_activity.py /path/to/project --days 30 --json > activity.json
~~~

Example chart with sample data

~~~text
Last 7 days | 5 commits (1 merges) | 2 authors | 2 active UTC dates
2026-01-05 ######## 1
2026-01-07 ################################ 4
~~~

## How to read it

- The default window covers the past 30 times 24 hours. A partial UTC date can appear at each end. Dates without commits are omitted.
- The tool reads all commits reachable from HEAD, including merged branches, and filters by committer time. Shallow clones can omit history.
- Merge commits count toward the total. Authors are distinct case-insensitive email addresses after Git applies its mailmap. Bots and aliases can affect counts.
- The report does not measure review work, issue triage, project adoption or individual productivity.

## Contributing

Run `python -m unittest -v` from the project directory. Include a minimal example and expected counts with bug reports. Replace private data with sample values.

Initial code and tests were generated with OpenAI Codex. MIT licensed.
