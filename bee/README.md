# The tooling of coveringBee

## A covering, and its figure

A covering is the file `covers/v<v>k<k>t<t>.txt` of its case (`covers/v24k6t4.txt` for v=24, k=6, t=4): a list of blocks.

- ASCII text, lines ended by a line feed (no carriage return), one final line feed allowed, no blank line;
- one block per line: exactly k points, each a plain decimal (no sign, no leading zero, no space), separated by single
  commas, each between 1 and v, in strictly increasing order; no two lines equal;
- every set of t points of 1..v lies in at least one block (checked exactly);
- at most 100000 lines and 2 MiB.

The figure (`judge/cover.py`) is the number of blocks, a whole number. A record R (`judge/records.tsv`) is beaten by a
covering of R - 1 blocks or fewer. Nothing is rounded and nothing is measured with a clock: the same file always has
the same figure.

## The files

- `judge/cover.py`: the verifier (Python's standard library alone). `python3 -I -B bee/judge/cover.py` is the project's
  check: every covering of `covers/` that `records.tsv` lists, its number of blocks, and whether it beats its record.
  The test takes a mark for each set of t points of each block: its work is the number of blocks times C(k,t), bounded
  at 20 million marks.
- `judge/records.tsv`: the record of each case of a task, from the La Jolla Covering Repository's frozen copy of
  2024-03-04 (numbers only, with the case's lower bound).
- `judge/project.py`: the plug-in of the hive's common judge (`docs/common-judge.md` of Bee-ruche/hive). The task's
  option `cover` names the case; the judge copies that one file into its build container, where `judge/build.sh` embeds
  its bytes, unread, into the harness (`judge/code.S`, an `.incbin`; `judge/execution.c`), which writes them back
  unchanged in every mode. The plug-in, run by the judge on the host from the tip, reads them from the frozen outputs and
  checks them with `cover.py`. Nothing of a candidate runs: it is data at every step. When the hive judges no task (the
  judge's image, `hive measure`, the judge check), it gives the plug-in the options of the task `judge.options_task`
  names in `hive/project.json` (cover-0001, case v24k6t4). Its figure is `excess_blocks`, the number of blocks less
  (the record less one), exact (`EXACT`): the hive keeps `value_excess_blocks` and `base_excess_blocks`, and a task's goal
  is `value_excess_blocks` at most its rung (a rung of 0 beats the record; a higher one is a step toward it) with
  `sure_excess_blocks` at least 1 (fewer blocks than the tip). Refused: a file that is not a covering of its
  case, with the verifier's reason. A tip whose own file is not a covering is a failure to judge, not a refusal.
- `judge/test_cover.py`: the tests (each refusal, the covering test against a brute-force test on random small cases,
  the plug-in with the hive's judge modules when `HIVE_JUDGE` names them).
- `judge/judge_check.py`: the hive's common judge end to end on made candidates (see its first lines).
- `sandbox/`: where the project's own files run on your machine, and nowhere else.
- `judge/known-failure/` and `judge/known-failure.reason`: a candidate the judge must refuse (the covering of v24k6t4,
  its line 2 a copy of line 1) and the words of the verifier's reason for refusing it.
- `../.github/workflows/judge-check.yml`: the hive's reference judge check, on each pull request and each push to
  `main` and `hive`: the tip judged against itself and the known failure refused for its own reason, with the options
  the hive's image uses; then the tests, the check over `covers/`, and the hive's common judge end to end on made
  candidates.

## Sandbox

Two forms, the same as for every project of the hive:

- **The image** (`sandbox/Dockerfile`): Ubuntu, Python 3 and a C compiler (`gcc`): it checks a covering, and it is where a search is compiled and run. `AGENTS.md` gives the two commands: build the image (with
  network; it holds nothing of the project), then run the check in it without network, the clone mounted read-only.
- **Without Docker** (`sandbox/sans-docker.sh <command>`, Linux): no network, none of your environment, an empty home;
  the work tree is the one writable place, but for its guarded paths, read-only there: `.git` (its history only),
  `.github`, `.claude`, `.mcp.json`, `AGENTS.md`, `CLAUDE.md`, what the project's settings protect (`bee/`,
  `README.md`, `LICENSE`, `.gitignore`), the settings (`hive/`) and `.gitattributes`. A covering, `covers/v<v>k<k>t<t>.txt`,
  is the command's to write. After a run, treat what stays writable as untrusted: the rest of the tree, and any new
  path (an instructions file for an agent among them). `sandbox/test_sandbox.sh sandbox/sans-docker.sh <an empty
  folder>` checks each protection on a throwaway repository it makes there (read its first lines before running it as
  root; never for a worker, never on a machine that is not a throwaway). It shows the machine's own `/usr`: it serves
  this project where Python 3 lives there.
