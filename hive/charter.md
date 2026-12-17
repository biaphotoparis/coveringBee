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

A covering accepted by the judge for its task's case: its number of blocks is at least one below the record that
`bee/judge/records.tsv` holds for that case. The judge's figure is `excess_blocks`: the number of blocks less (the
record less one); 0 or less beats the record. It is an exact figure (the plug-in's `EXACT`): the same whole number at
each of the judge's repetitions, and the hive keeps the candidate's value, `value_excess_blocks`, and the tip's,
`base_excess_blocks`. Every task's goal is `value_excess_blocks` at most 0 with `sure_excess_blocks` at least 1 (the
candidate's excess below the tip's), and the project requires `value_excess_blocks` at most 0 of every acceptance
(`judge.require`), whatever a task says: a task that asks less than beating the record cannot be met. A case already
beaten here can be asked again with the same goal: the candidate must then beat the tip's covering as well as the
record. There is no floor to measure: the figure is a count, and one block fewer is a step.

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
2. When a task is done or closed after many refusals, a new case beside it (another v, or another k or t that the
   verifier takes), once a maintainer has added its record to `bee/judge/records.tsv` from the repository's copy.
3. A case already beaten, asked again for one block fewer, with the same goal.

## What counts as a worker's own work

- **The covering comes from the member's own search**: a program the member or their agent writes or runs, from random
  starts or from a structure of their own reasoning. Libraries and published methods are fine; a search is the work.
- **Never blocks copied** from the repository's pages (its covering files), from a paper's data, or from anyone else's
  file, whole or as a start: improving another person's covering by a block is their result polished, not a new one.
  A start from the project's own tip (a covering the hive accepted earlier, or the starting file) is fine.
- The search runs on the member's own machine, in any language. The project's own files run only in its sandbox
  (`AGENTS.md`).

## What is never a task

- A case whose record `bee/judge/records.tsv` does not hold: the judge refuses to judge it.
- A case whose record equals its proven lower bound (v=27 and v=28 here): it cannot be beaten.
- A case outside what the verifier takes (v up to 64, k up to 12, t up to 6, at most 5,000,000 sets of t points).
- A change to anything but the one covering file a task names.
- A goal below the record: every goal asks to beat it.

## For the cutter

- A new task names one case in its option `cover` (`v<v>k<k>t<t>`), one file `covers/v<v>k<k>t<t>.txt` that the tip
  holds (the maintainers add a valid starting covering with the record line), the goal of the published tasks word for
  word, and a context in the published tasks' words with the case's record and lower bound.
- The cutter adds no record and no file: `bee/` and the starting files are the maintainers'.
- A person reads each cut before it lands (the architect's account is not in the published branch's bypass list).
