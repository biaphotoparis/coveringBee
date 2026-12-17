"""Tests of coveringBee's verifier (cover.py) and of its plug-in (project.py) for the hive's common judge.

  python3 -I bee/judge/test_cover.py                       the verifier alone (Python's standard library)
  HIVE_JUDGE=<hive>/tools/judge python3 -I bee/judge/test_cover.py   the plug-in too, with the judge's own modules

Each refusal the verifier owes has its case here, so that a verifier that lets one through fails a test: a wrong number
of points in a block, a point out of range or out of order, a leading zero or a sign, a block twice, a blank line, a
carriage return, a file too large, a subset of t points in no block. The covering test is checked against a brute-force
test on random small cases, and the rounding is not an issue (the figure is a whole number of blocks): a covering of
exactly the record's size is refused by the goal, one block fewer is accepted."""

import importlib.util
import itertools
import math
import os
import random
import shutil
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


cover = load("cover_under_test", os.path.join(HERE, "cover.py"))

FANO = [(1, 2, 4), (2, 3, 5), (3, 4, 6), (4, 5, 7), (1, 5, 6), (2, 6, 7), (1, 3, 7)]   # C(7,3,2) = 7


def text(blocks):
    return ("\n".join(",".join(map(str, b)) for b in blocks) + "\n").encode()


def brute_covers(blocks, v, t):
    sets = [set(b) for b in blocks]
    return all(any(set(s) <= b for b in sets) for s in itertools.combinations(range(1, v + 1), t))


class TheVerifier(unittest.TestCase):
    def test_case_path(self):
        self.assertEqual(cover.case_path("v24k6t4"), (24, 6, 4, "covers/v24k6t4.txt"))
        for bad in ("v24k6", "24k6t4", "v24k6t0", "v6k6t4", "v24k4t6", "v65k6t4", "v30k13t4", "v30k8t7", "V24k6t4", "v024k6t4", 24, None):
            with self.assertRaises(cover.Bad, msg=str(bad)):
                cover.case_path(bad)

    def test_a_covering_is_accepted_and_counted(self):
        self.assertEqual(cover.figure(text(FANO), 7, 3, 2), 7)
        self.assertEqual(cover.figure(text(FANO)[:-1], 7, 3, 2), 7)                       # no final line feed
        self.assertEqual(cover.figure(text(list(reversed(FANO))), 7, 3, 2), 7)           # any order of the lines
        every = list(itertools.combinations(range(1, 6), 3))
        self.assertEqual(cover.figure(text(every), 5, 3, 2), 10)                          # all the blocks cover too

    def test_refusals_of_the_form(self):
        good = text(FANO)
        cases = {
            "no block": b"",
            "an empty line": b"\n",
            "a blank line": good.replace(b"\n", b"\n\n", 1),
            "too few points": good.replace(b"1,2,4", b"1,2", 1),
            "too many points": good.replace(b"1,2,4", b"1,2,4,5", 1),
            "a point twice": good.replace(b"1,2,4", b"1,2,2", 1),
            "not increasing": good.replace(b"1,2,4", b"1,4,2", 1),
            "a point out of range": good.replace(b"1,2,4", b"1,2,8", 1),
            "a point at zero": good.replace(b"1,2,4", b"0,2,4", 1),
            "a leading zero": good.replace(b"1,2,4", b"1,2,04", 1),
            "a plus sign": good.replace(b"1,2,4", b"1,2,+4", 1),
            "a space": good.replace(b"1,2,4", b"1, 2,4", 1),
            "a carriage return": good.replace(b"\n", b"\r\n"),
            "a tab": good.replace(b"1,2,4", b"1\t2,4", 1),
            "a bracket": good.replace(b"1,2,4", b"[1,2,4]", 1),
            "a non-ASCII byte": good.replace(b"1,2,4", b"1,2,\xc3\xa94", 1),
            "a block twice": good + b"1,2,4\n",
            "a trailing comma": good.replace(b"1,2,4", b"1,2,4,", 1),
            "a number of four digits": good.replace(b"1,2,4", b"1,2,1000", 1),
        }
        for name, data in cases.items():
            with self.assertRaises(cover.Bad, msg=name):
                cover.figure(data, 7, 3, 2)

    def test_refusal_of_a_gap(self):
        for drop in range(7):
            data = text(FANO[:drop] + FANO[drop + 1:])
            with self.assertRaises(cover.Bad) as caught:
                cover.figure(data, 7, 3, 2)
            self.assertIn("are in no block", str(caught.exception))
        # The message names the first subset left out, in the verifier's own words and numbers.
        with self.assertRaises(cover.Bad) as caught:
            cover.figure(text(FANO[1:]), 7, 3, 2)
        self.assertEqual(str(caught.exception), "3 of the 21 subsets of 2 points are in no block; the first of them is 1,2")

    def test_sizes(self):
        with self.assertRaises(cover.Bad):
            cover.parse(b"1,2,3\n" * 1 + b"x" * (cover.MAX_BYTES + 1), 7, 3)
        lines = "\n".join(f"1,2,{3 + i % 4}" for i in range(cover.MAX_LINES + 1)).encode()
        with self.assertRaises(cover.Bad):
            cover.parse(lines, 7, 3)
        many = [(1, 2, 3)] * 2
        with self.assertRaises(cover.Bad):
            cover.parse(text(many), 7, 3)   # a block twice is refused, not counted once

    def test_against_a_brute_force_check(self):
        rng = random.Random(7)
        for v, k, t in ((7, 3, 2), (8, 4, 3), (9, 4, 2), (10, 5, 3), (9, 3, 3)):
            every = list(itertools.combinations(range(1, v + 1), k))
            for _ in range(60):
                blocks = rng.sample(every, rng.randint(1, len(every)))
                expected = brute_covers(blocks, v, t)
                try:
                    cover.check(blocks, v, k, t)
                    got = True
                except cover.Bad:
                    got = False
                self.assertEqual(got, expected, (v, k, t, blocks))

    def test_ranks_are_a_bijection(self):
        for v, t in ((9, 3), (12, 4), (30, 4)):
            binom = cover.rank_table(v, t)
            seen = set()
            for sub in itertools.islice(itertools.combinations(range(v), t), 40000):
                r = sum(binom[c][i] for i, c in enumerate(sub, 1))
                self.assertNotIn(r, seen)
                seen.add(r)
                self.assertEqual(cover.unrank(r, v, t, binom), tuple(c + 1 for c in sub))
            self.assertLess(max(seen), math.comb(v, t))

    def test_excess_and_the_edge(self):
        record = 7
        self.assertEqual(cover.excess(7, record), 1)    # a covering of the record's size does not beat it
        self.assertEqual(cover.excess(6, record), 0)    # one block fewer does
        self.assertEqual(cover.excess(10, record), 4)

    def test_records(self):
        folder = tempfile.mkdtemp()
        try:
            path = os.path.join(folder, "records.tsv")
            with open(path, "w", encoding="ascii") as f:
                f.write("# a comment\n\n24\t6\t4\t784\tC(24,6,4)\n25\t6\t4\t992\ttext\n")
            self.assertEqual(cover.records(path), {(24, 6, 4): 784, (25, 6, 4): 992})
            for bad in ("24\t6\t4\t784\ta\n24\t6\t4\t780\tb\n", "24\t6\t4\t0\ta\n", "24\t6\t4\tx\ta\n", "24\t6\t4\t784\n"):
                with open(path, "w", encoding="ascii") as f:
                    f.write(bad)
                with self.assertRaises(ValueError):
                    cover.records(path)
        finally:
            shutil.rmtree(folder)

    def test_the_projects_own_files(self):
        root = os.path.dirname(os.path.dirname(HERE))
        table = cover.records(os.path.join(HERE, "records.tsv"))
        self.assertTrue(table)
        for (v, k, t), record in table.items():
            name = os.path.join(root, "covers", f"v{v}k{k}t{t}.txt")
            self.assertTrue(os.path.isfile(name), name)
            with open(name, "rb") as f:
                self.assertGreater(cover.figure(f.read(), v, k, t), 0)


JUDGE = os.environ.get("HIVE_JUDGE")


class Outputs:
    """A stand-in for the judge's reading.Outputs: {path: bytes}."""

    def __init__(self, files):
        self.files = files

    def require(self, side, path):
        return self.files[path]


@unittest.skipUnless(JUDGE, "HIVE_JUDGE names the hive's tools/judge folder")
class ThePlugin(unittest.TestCase):
    def setUp(self):
        sys.path.insert(0, JUDGE)
        self.folder = tempfile.mkdtemp()
        for name in ("project.py", "cover.py"):
            shutil.copy(os.path.join(HERE, name), self.folder)
        with open(os.path.join(self.folder, "records.tsv"), "w", encoding="ascii") as f:
            f.write("# test\n7\t3\t2\t8\tFano plane and one more\n")
        self.module = load("plugin_under_test", os.path.join(self.folder, "project.py"))
        import reading
        self.reading = reading
        from inputs import Input
        self.inputs = [Input("f", "k000", b"x", 1), Input("f", "k001", b"y", 1)]

    def tearDown(self):
        shutil.rmtree(self.folder)
        sys.path.remove(JUDGE)

    def outputs(self, data, root=""):
        return Outputs({f"{root}c/k000": data, f"{root}c/k001": data})

    def test_options(self):
        p = self.module.Project({"cover": "v7k3t2"})
        self.assertEqual((p.SOURCES, p.record), (["covers/v7k3t2.txt"], 8))
        self.assertEqual(p.EXACT, ("excess_blocks",))   # the figure the hive keeps as value_ and base_
        self.assertEqual([m[:2] for m in p.METRICS], [("excess_blocks", "lower")])
        empty = self.module.Project({})   # the image is made with no option: the plug-in loads, and judges nothing
        self.assertEqual((empty.SOURCES, empty.REQUIRED_SOURCES), ([], []))
        with self.assertRaises(self.reading.JudgeError):
            empty.corpus("unused")
        self.assertEqual(len(p.corpus("unused")), 1)
        with self.assertRaises(self.reading.JudgeError):
            self.module.Project({"cover": "v7k3t2", "other": "1"})
        # A task whose case is wrong, or has no record, still lets the plug-in load (the image is made for every task),
        # and fails when it is judged, at corpus(), before any figure.
        for case, sources in (("v8k3t2", ["covers/v8k3t2.txt"]), ("x", []), ("v7k3t0", [])):
            broken = self.module.Project({"cover": case})
            self.assertEqual((broken.SOURCES, broken.record), (sources, None), case)
            with self.assertRaises(self.reading.JudgeError):
                broken.corpus("unused")

    def test_verify_and_figures(self):
        p = self.module.Project({"cover": "v7k3t2"})
        good = text(FANO)
        tip = text(FANO + [(1, 2, 3), (4, 5, 6)])
        self.assertEqual(p.verify(self.outputs(tip), self.outputs(good), self.inputs), 2)
        self.assertEqual(p.fixed(self.outputs(good), [("k000", b"x")]), {"excess_blocks": 0})   # 7 - (8 - 1)
        values, n = p.scenario("echo", self.outputs(tip, "echo/"), self.outputs(good, "echo/"), self.inputs, {})
        self.assertEqual((values, n), ({"excess_blocks": 0}, 2))
        a, _ = p.scenario("echo", self.outputs(tip, "echo/"), self.outputs(tip, "echo/"), self.inputs, {})
        self.assertEqual(a["excess_blocks"], 2)

    def test_refusals_and_tip_faults(self):
        p = self.module.Project({"cover": "v7k3t2"})
        good = text(FANO)
        with self.assertRaises(self.reading.Refusal):
            p.verify(self.outputs(good), self.outputs(text(FANO[1:])), self.inputs)
        with self.assertRaises(self.reading.JudgeError) as caught:
            p.verify(self.outputs(text(FANO[1:])), self.outputs(good), self.inputs)
        self.assertNotIsInstance(caught.exception, self.reading.Refusal)
        with self.assertRaises(self.reading.Refusal):   # two inputs, two different files: the harness is not the base's
            p.verify(self.outputs(good), Outputs({"c/k000": good, "c/k001": good + b"1,2,3\n"}), self.inputs)


if __name__ == "__main__":
    unittest.main()
