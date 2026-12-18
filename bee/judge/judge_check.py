"""The hive's own common judge on coveringBee, end to end: the question it asks of the tip itself, and made candidates,
each judged as a run of the hive judges it (hive.py's common_judge, then its goal_met).

  python3 -I -B bee/judge/judge_check.py <hive clone> <tip, written out without .git> <empty work folder>

Run by .github/workflows/judge-check.yml after the judge's image is made (judge.py --image-only). Needs Docker, and
root or sudo for mount, as the judge does. For one case (CASE), this file makes a covering of N blocks of its own (a
seeded greedy, each block covering a subset of t points no earlier block does, so that dropping its last block leaves a
subset uncovered), whatever the tip's own file for the case holds by then. The made candidates are that covering with
extra blocks, the extras random distinct blocks drawn here (seeded), never a covering of the public tables. In a copy of
the tip whose file and records.tsv are set to them, with a TEST record between them:
  - the tip (N + 30 blocks, the covering plus 30 extras, under the test record N + 1) against itself: judged correct,
    its goal not met (not better than the tip);
  - the covering of N blocks (excess 0 under that record): correct, sure, its goal (a rung of excess 10) and the project's requirements met;
  - the covering plus 20 extras (better than the tip, above the rung): correct, its goal not met;
  - the covering without its last block: refused (code 1), a subset of t points in no block;
  - under a record the tip already beats (the tip: N + 10 blocks, test record N + 21, so its excess is -10): a covering of
    N + 20 blocks beats the record but not the tip, refused by sure_excess_blocks alone; the covering of N blocks beats
    both, accepted.
Exit 0 when every answer is the one expected."""

import importlib.util
import itertools
import json
import math
import os
import random
import shutil
import sys

CASE = "v24k6t4"
RUNG = 10   # a test rung: the made covering of N blocks (excess 0) meets it, N + 20 blocks (excess 20) does not


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def start_covering(cover, v, k, t, rng):
    """A covering of the case made block by block: each block holds a subset of t points no earlier block covers."""
    binom = cover.rank_table(v, t)
    total = math.comb(v, t)
    covered, left = bytearray(total), total
    unc = list(range(total))
    rng.shuffle(unc)
    blocks = []

    def rank(sub):
        return sum(binom[c][i] for i, c in enumerate(sub, 1))

    while left:
        while covered[unc[-1]]:
            unc.pop()
        block = set(cover.unrank(unc[-1], v, t, binom))
        while len(block) < k:
            block.add(rng.randint(1, v))
        block = tuple(sorted(block))
        for sub in itertools.combinations([p - 1 for p in block], t):
            r = rank(sub)
            if not covered[r]:
                covered[r] = 1
                left -= 1
        blocks.append(block)
    return blocks


def extras(rng, blocks, v, k, count):
    """`count` random blocks of the case, distinct from `blocks` and from each other, as lines."""
    have = {tuple(b) for b in blocks}
    out = []
    while len(out) < count:
        block = tuple(sorted(rng.sample(range(1, v + 1), k)))
        if block not in have:
            have.add(block)
            out.append(block)
    return out


def text(blocks):
    return ("\n".join(",".join(map(str, b)) for b in blocks) + "\n").encode()


def main(hive_root, tip, work):
    cover = load("cover_check", os.path.join(tip, "bee", "judge", "cover.py"))
    hive = load("hive_check", os.path.join(hive_root, "tools", "hive", "hive.py"))
    v, k, t, path = cover.case_path(CASE)
    with open(os.path.join(tip, "hive", "project.json"), encoding="utf-8") as f:
        settings = json.load(f)["judge"]
    with open(os.path.join(tip, "hive", "tasks.jsonl"), encoding="utf-8") as f:
        task = next(t_ for t_ in map(json.loads, f) if (t_.get("options") or {}).get("cover") == CASE)
    # The goal as the published tasks have it: a rung (value_excess_blocks at most RUNG), better than the tip. The made
    # candidates are judged under test records, so the rung here is a test one, between the covering's excess (0) and
    # the worse covering's (20).
    task = dict(task, goal={"kind": "metric", "name": "value_excess_blocks", "max": RUNG,
                            "and": [{"name": "sure_excess_blocks", "min": 1}]})
    rng = random.Random("coveringBee judge check")
    start = start_covering(cover, v, k, t, rng)
    n = len(start)
    cover.check(start, v, k, t)
    short = start[:-1]
    try:
        cover.check(short, v, k, t)
        sys.exit("the made covering has a redundant last block: this check's own start is wrong")
    except cover.Bad:
        pass

    more = extras(rng, start, v, k, 30)
    tip_blocks = start + more                    # N + 30 blocks
    good = start                                 # N blocks
    worse = start + more[:20]                    # N + 20 blocks
    solved = start + more[:10]                   # N + 10 blocks
    behind = start + more[:20]                   # N + 20 blocks, judged under a tip of N + 10
    record = n + 1                               # good's excess is 0
    solved_record = n + 21                       # solved's excess is -10, behind's is 0

    def base_with(name, blocks, value):
        tree = os.path.join(work, name)
        shutil.copytree(tip, tree, symlinks=True)
        with open(os.path.join(tree, path), "wb") as f:
            f.write(text(blocks))
        records = os.path.join(tree, "bee", "judge", "records.tsv")
        with open(records, encoding="ascii") as f:
            lines = [line for line in f if not line.startswith(f"{v}\t{k}\t{t}\t")]
        lines.append(f"{v}\t{k}\t{t}\t{value}\ttest record of judge_check.py\n")
        with open(records, "w", encoding="ascii") as f:
            f.writelines(lines)
        return tree

    base, held = base_with("base", tip_blocks, record), base_with("solved", solved, solved_record)

    def candidate(name, data, under):
        tree = os.path.join(work, name)
        shutil.copytree(under, tree, symlinks=True)
        with open(os.path.join(tree, path), "wb") as f:
            f.write(data)
        return tree

    cases = [("the tip itself", base, base, 0, False),
             ("a better covering", base, candidate("good", text(good), base), 0, True),
             ("a worse covering", base, candidate("worse", text(worse), base), 0, False),
             ("not a covering", base, candidate("short", text(short), base), 1, None),
             ("behind a tip that beats its record", held, candidate("behind", text(behind), held), 0, False),
             ("ahead of a tip that beats its record", held, candidate("ahead", text(good), held), 0, True)]
    judge = hive.common_judge(hive_root, options=(settings.get("options") or {}).items(),
                              repetitions=settings.get("repetitions", 10), workdir=None,
                              timeout=settings.get("timeout_seconds", 3600))
    failed = []
    for label, under, tree, code, met in cases:
        answer = judge(under, tree, task, "0" * 40, "1" * 40)
        report = answer.get("report") or {}
        # As the run accepts: the task's goal and every requirement of the project (judge.require).
        goal = (hive.goal_met(task, report) and all(hive.requirement_met(c, report) for c in settings.get("require") or ())) \
            if answer.get("code") == 0 else None
        print(f"{label}: code {answer.get('code')}, figures {json.dumps(report, sort_keys=True)}, goal met: {goal}", flush=True)
        if answer.get("code") != code or goal is not met:
            failed.append(label)
    print(f"start {n} blocks, test record {record}, tip {len(tip_blocks)}, better {len(good)}, worse {len(worse)}")
    if failed:
        sys.exit("the judge check failed: " + "; ".join(failed))
    return 0


if __name__ == "__main__":
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    sys.exit(main(*sys.argv[1:]))
