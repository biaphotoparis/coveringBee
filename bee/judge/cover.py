"""coveringBee's verifier: reads a covering design as text, and gives its figure, a count, with exact integer arithmetic.

The judge's plug-in (bee/judge/project.py) and the project's own check (python3 -I -B bee/judge/cover.py) both use this
file, and nothing of a candidate runs: a covering is data, read here and never executed. Python's standard library
alone.

A covering design C(v,k,t) is a list of blocks: k-subsets of the points 1..v such that every t-subset of the points
lies inside at least one block. Its size is the number of blocks; fewer is better. The file of a case is
covers/v<v>k<k>t<t>.txt (for v=24, k=6, t=4: covers/v24k6t4.txt), one block per line:

  - ASCII only; lines end with a line feed (no carriage return); one final line feed allowed, no blank line;
  - each line exactly k points, written as plain decimals (no sign, no leading zero, no space), separated by single
    commas, each between 1 and v, in strictly increasing order (so no point twice in a block);
  - no two lines equal (a block listed twice is refused, not counted once);
  - every t-subset of 1..v is contained in at least one block (checked exactly: every block's t-subsets are marked,
    and no t-subset may stay unmarked);
  - at most MAX_LINES lines and MAX_BYTES bytes.

The figure is the number of lines. A record R (a whole number of blocks, bee/judge/records.tsv) is beaten by a covering
of R - 1 blocks or fewer. The judge's measure is the excess: the figure less (R - 1); 0 or less beats the record.
"""

import itertools
import math
import re
import sys

MAX_BYTES = 2 * 1024 * 1024       # a covering's file, whole
MAX_LINES = 100000                # blocks
MAX_V, MAX_K, MAX_T = 64, 12, 6   # the cases this verifier takes (the public tables go to v < 100, k <= 25, t <= 8)
MAX_SUBSETS = 5000000             # C(v, t): the marks the check holds
MAX_WORK = 20000000               # blocks times C(k, t): the marks the check makes
CASE = re.compile(r"v([1-9][0-9]?)k([1-9][0-9]?)t([1-9])")   # a task's case, as its option names it: v<v>k<k>t<t>
POINT = re.compile(r"[1-9][0-9]{0,2}")


class Bad(Exception):
    """The covering is not one: why, in fixed words and numbers of the verifier's own (never the file's bytes)."""


def case_path(case):
    """(v, k, t, path) for a task's option « cover » (v24k6t4 → covers/v24k6t4.txt), or Bad."""
    m = CASE.fullmatch(case) if isinstance(case, str) else None
    if not m:
        raise Bad("the option cover is v<points>k<block size>t<covered size>, as v24k6t4")
    v, k, t = (int(g) for g in m.groups())
    if not (1 <= t <= k < v <= MAX_V and k <= MAX_K and t <= MAX_T and math.comb(v, t) <= MAX_SUBSETS):
        raise Bad(f"not a case this verifier takes: v={v}, k={k}, t={t} (1 <= t <= k < v <= {MAX_V}, k <= {MAX_K}, "
                  f"t <= {MAX_T}, at most {MAX_SUBSETS} subsets of t points)")
    return v, k, t, f"covers/v{v}k{k}t{t}.txt"


def parse(data, v, k):
    """The blocks of a file's bytes, as tuples of whole numbers in increasing order, or Bad."""
    if not isinstance(data, (bytes, bytearray)):
        raise Bad("not bytes")
    if len(data) > MAX_BYTES:
        raise Bad(f"the file holds {len(data)} bytes, more than {MAX_BYTES}")
    if any(b > 0x7E or (b < 0x20 and b != 0x0A) for b in data):
        raise Bad("the file holds a byte that is neither printable ASCII nor a line feed")
    text = data.decode("ascii")
    if text.endswith("\n"):
        text = text[:-1]
    lines = text.split("\n") if text else []
    if not lines:
        raise Bad("the file holds no block")
    if len(lines) > MAX_LINES:
        raise Bad(f"{len(lines)} lines, more than {MAX_LINES} blocks")
    blocks, seen = [], set()
    for number, line in enumerate(lines, 1):
        fields = line.split(",")
        if len(fields) != k:
            raise Bad(f"line {number}: {len(fields)} points, where a block has {k} (one block per line, no blank line)")
        block = []
        for field in fields:
            if not POINT.fullmatch(field):
                raise Bad(f"line {number}: a point that is not a plain decimal without sign or leading zero")
            block.append(int(field))
        if block[0] < 1 or block[-1] > v or any(a >= b for a, b in zip(block, block[1:])):
            raise Bad(f"line {number}: the points are not strictly increasing within 1 to {v}")
        if line in seen:
            raise Bad(f"line {number}: the same block as an earlier line")
        seen.add(line)
        blocks.append(tuple(block))
    return blocks


def rank_table(v, t):
    """binom[c][i]: the number of ways to choose i from c, for the combinatorial rank of a t-subset."""
    return [[math.comb(c, i) for i in range(t + 1)] for c in range(v + 1)]


def unrank(rank, v, t, binom):
    """The t-subset (points 1..v, increasing) whose combinatorial rank is `rank`."""
    out = []
    for i in range(t, 0, -1):
        c = i - 1
        while binom[c + 1][i] <= rank:
            c += 1
        rank -= binom[c][i]
        out.append(c + 1)
    return tuple(reversed(out))


def check(blocks, v, k, t):
    """Raise Bad unless every t-subset of 1..v lies in a block. The rank of a subset c_1 < ... < c_t (points 0-based) is
    the sum of C(c_i, i): a whole number below C(v, t), different for each subset."""
    total = math.comb(v, t)
    if len(blocks) * math.comb(k, t) > MAX_WORK:
        raise Bad(f"{len(blocks)} blocks of {k} points are more than this check takes for t = {t}")
    binom = rank_table(v, t)
    marked = bytearray(total)
    for block in blocks:
        zero = [p - 1 for p in block]
        for sub in itertools.combinations(zero, t):
            marked[sum(binom[c][i] for i, c in enumerate(sub, 1))] = 1
    missing = total - sum(marked)
    if missing:
        first = unrank(marked.index(0), v, t, binom)
        raise Bad(f"{missing} of the {total} subsets of {t} points are in no block; the first of them is "
                  + ",".join(map(str, first)))


def figure(data, v, k, t):
    """The covering's size, the number of blocks: Bad if the bytes are not a covering of the case."""
    blocks = parse(data, v, k)
    check(blocks, v, k, t)
    return len(blocks)


def records(path):
    """{(v, k, t): record, a whole number of blocks} from a records file (bee/judge/records.tsv): lines
    « v k t record text » separated by tabs, # starting a comment."""
    table = {}
    with open(path, encoding="ascii") as f:
        for line in f:
            if not line.strip() or line.startswith("#"):
                continue
            v, k, t, value, text = line.rstrip("\n").split("\t")[:5]
            key = (int(v), int(k), int(t))
            if key in table or not 0 < int(value) <= MAX_LINES:
                raise ValueError(f"records: bad or repeated line for {v} {k} {t}")
            table[key] = int(value)
    return table


def excess(blocks, record):
    """How far a size is from beating a record: 0 or less beats it (the size is record - 1 or less)."""
    return blocks - (record - 1)


def main(argv):
    """The project's own check: every covering under covers/ that bee/judge/records.tsv lists, read and counted.
    Usage: python3 -I -B bee/judge/cover.py [<repository root>]   (exit 1 when a file is not a covering)."""
    import os
    root = argv[1] if len(argv) > 1 else "."
    table = records(os.path.join(root, "bee", "judge", "records.tsv"))
    bad = 0
    for (v, k, t), record in sorted(table.items()):
        name = f"covers/v{v}k{k}t{t}.txt"
        path = os.path.join(root, name)
        if not os.path.isfile(path):
            continue
        with open(path, "rb") as f:
            data = f.read(MAX_BYTES + 1)
        try:
            size = figure(data, v, k, t)
        except Bad as why:
            print(f"{name}: NOT A COVERING: {why}")
            bad += 1
            continue
        e = excess(size, record)
        verdict = "BEATS the record" if e <= 0 else f"{e} blocks above the record's {record - 1} that would beat it"
        print(f"{name}: {size} blocks, record {record}: {verdict}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
