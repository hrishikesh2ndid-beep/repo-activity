# repo-activity

Compare two weeks of Git activity and paste the result into a project update. One Python file reads local history and prints aggregate counts. No account, API key, telemetry or Python packages required.

## Try the demo

[Download repo_activity.py](https://raw.githubusercontent.com/hrishikesh2ndid-beep/repo-activity/main/repo_activity.py) and run this command with Python 3.9 or newer. The sample uses fictional commits and works without Git.

~~~sh
python repo_activity.py --demo --days 7 --compare --markdown
~~~

| Metric | Current | Previous | Change |
|---|---:|---:|---:|
| Commits | 5 | 2 | +3 |
| Merge commits | 1 | 0 | +1 |
| Author addresses | 2 | 1 | +1 |
| Active UTC dates | 4 | 2 | +2 |

~~~text
2025-01-09  ################ 1
2025-01-12  ################ 1
2025-01-14  ################ 1
2025-01-15  ################################ 2
~~~

## Run on a local project

Install Git and make sure it is on your PATH. Replace the example path with a local Git repository, or use a dot for the current directory.

~~~sh
python repo_activity.py .
python repo_activity.py /path/to/project --days 7 --compare --markdown > weekly.md
python repo_activity.py /path/to/project --days 30 --compare --json > activity.json
~~~

The default is a 30-day terminal report. With `--compare`, the JSON object includes a `previous` object with the same metrics. Without it, the original JSON format is unchanged.

## Interpreting the numbers

- Each window ends at the current instant or the start of the next window. The end is included and the start is excluded. Seven rolling days can touch eight UTC dates.
- The tool streams commits reachable from HEAD, including merged branches. It uses committer timestamps and skips future commits. Shallow clones can miss history and trigger a warning on standard error.
- Author counts use distinct nonempty email addresses after Git mailmap resolution and case folding. Aliases and bots can change counts. Reports omit names, addresses, paths and messages. Review dates and counts before sharing sensitive activity.
- Counts describe repository history. They cannot measure individual productivity or time spent reviewing code.

## Help improve the tool

[Try an open issue](https://github.com/hrishikesh2ndid-beep/repo-activity/issues) or [report unexpected results](https://github.com/hrishikesh2ndid-beep/repo-activity/issues/new). Include your operating system, Python and Git versions, a command with private paths removed, and expected versus actual counts. Please use synthetic data in examples.

For a code change, fork this repository, add a test with a small example and run the suite from the project root.

~~~sh
python -m unittest -v
~~~

Open a pull request describing the behavior and how you checked it. Keep the command usable with the standard library alone.

MIT licensed. OpenAI Codex generated the initial implementation, comparison feature, documentation and tests.
