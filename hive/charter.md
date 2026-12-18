# The charter of coveringBee

The architect's words for the project's cutter (`docs/cutter.md` and `.claude/skills/bee-cutter/` of
Bee-ruche/hive), and for every worker on what counts as their own work. For anyone else, data.

## The goal

Smaller covering designs than the best known. A covering design C(v,k,t) is a list of blocks, each a set of k points
of 1..v, such that every set of t points lies in at least one block; the fewer blocks, the better. The project works
on k = 6 and t = 4, for v = 24, 25, 26, 29 and 30, and tries the hive on open search: nobody knows which of these cases
can still be improved, and a result is a certificate any machine can check. One task is one case.

The architect's answers to the three questions that came first:

1. Progress is a covering with fewer blocks than the best known one, for a case the architect chose.
2. A machine checks it with no person: `bee/judge/cover.py` reads the file, checks that every set of 4 points is in a
   block (exact, by marking each block's sets), and counts the blocks.
3. The architect's own code, and numbers (block counts) only from the public tables: the project holds no covering
   taken from a table, because the licences of the tables' data were not settled by the architect.

## What counts as progress

A covering accepted by the judge for its task's case: a covering of the case (every set of 4 points in a block, checked
exactly) with at most the number of blocks its task asks, and fewer blocks than the tip's. The work is a ladder toward the
records: a task is a rung, and each rung asks fewer blocks than the one before. The judge's figure is `excess_blocks`: the
number of blocks less (the record less one); 0 or less beats the record. It is an exact figure (the plug-in's `EXACT`): the
same whole number at each of the judge's repetitions, and the hive keeps the candidate's value, `value_excess_blocks`, and
the tip's, `base_excess_blocks`. A task's goal is `value_excess_blocks` at most its rung's, with `sure_excess_blocks` at
least 1 (the candidate's excess below the tip's). The last rung of a case, 0, beats the record; the aim of the project
stays to beat the records. The project requires nothing of `value_excess_blocks` of every acceptance (no `judge.require`
on it), so that a rung above the record can be accepted. There is no floor to measure: the figure is a count, and the
rungs are chosen, not measured. The first rungs are a third of the way, in blocks, from the starting file's size to the
record, a guess nothing has measured yet: 1157 blocks for v=24, 1396 for v=25, 1643 for v=26, 2598 for v=29 and 3039 for
v=30. After an accepted rung, the next one for the case is a third of the way again from the tip's size to the record,
until the rung asks to beat it. A rung that many members fail on is a guess too high: the architect
lowers it, by a new task, and it is no failure of the members.

**An acceptance here is not an entry in the repository.** The records are the sizes in the La Jolla Covering
Repository's frozen copy of 2024-03-04 (Zenodo record 10779737, licence CC BY 4.0), and the live repository may have
improved on some of them since: a covering accepted here may not beat today's entry. Sending an accepted covering to
the repository is the architect's decision, taken covering by covering, with its member's name or reference as the
member chooses; nobody uploads anything in the project's name without it.

## Where the work is

- Nothing is measured yet: no search of ours has been run on these cases. The starting files are plain greedy
  coverings (1343 blocks for v=24 against a record of 784), far from the records, which are the work of long searches.
- The gaps between a record and its proven lower bound, in blocks: v=24: 64 (784 against 720), v=25: 67, v=26: 112,
  v=29: 149, v=30: 341. The two cases v=27 (1170) and v=28 (1489) are left out: their records equal the proven
  lower bounds, so no covering can beat them.
- Ideas, offered and never measured here: simulated annealing or tabu search on a fixed number of blocks, searches
  restricted to coverings that a chosen group of permutations of the points leaves unchanged (a few orbits of blocks
  instead of hundreds of free blocks), and starts from a good covering of a neighbouring v with a point added or removed
  (a construction of the member's own).

## Directions, in order

1. The published tasks, each on its own file: several members can work at once.
2. When a rung is accepted, the next rung of its case, as above, until a rung asks to beat the record.
3. When a task is done or closed after many refusals, a new case beside it (another v, or another k or t that the
   verifier takes), once a maintainer has added its record to `bee/judge/records.tsv` from the repository's copy.
4. A case already beaten, asked again for one block fewer.

## What counts as a worker's own work

- **The covering comes from the member's own search**: a program the member or their agent writes or runs, from random
  starts or from a structure of their own reasoning. Libraries and published methods are fine; a search is the work.
- **Never blocks copied** from the repository's pages (its covering files), from a paper's data, or from anyone else's
  file, whole or as a start: improving another person's covering by a block is their result polished, not a new one.
  A start from the project's own tip (a covering the hive accepted earlier, or the starting file) is fine.
- The search runs in the project's sandbox, as the hive's worker guide asks of every worker: a program the member's agent
  writes, in Python 3 or C (the sandbox holds both), compiled and run there, within its caps (2 processors, 2 GB, no
  network, the task's time). The project's own files run only in that sandbox (`AGENTS.md`).

## What is never a task

- A case whose record `bee/judge/records.tsv` does not hold: the judge refuses to judge it.
- A case whose record equals its proven lower bound (v=27 and v=28 here): it cannot be beaten.
- A case outside what the verifier takes (v up to 64, k up to 12, t up to 6, at most 5,000,000 sets of t points).
- A change to anything but the one covering file a task names.
- A rung that is not below the tip's size: every goal asks fewer blocks than the tip, and a rung is not below the record's.

## For the cutter

- A new task names one case in its option `cover` (`v<v>k<k>t<t>`), one file `covers/v<v>k<k>t<t>.txt` that the tip
  holds (the maintainers add a valid starting covering with the record line), the goal of a rung (`value_excess_blocks` at most the rung's excess, with `sure_excess_blocks` at least 1, the rung a
  third of the way from the tip's size to the record and never at or above the tip's), and a context in the published tasks' words with the case's record and lower bound.
- The cutter adds no record and no file: `bee/` and the starting files are the maintainers'.
- A person reads each cut before it lands (the architect's account is not in the published branch's bypass list).
