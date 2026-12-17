"""coveringBee's plug-in for the hive's common judge (docs/common-judge.md of Bee-ruche/hive).

A candidate is one file of data, covers/v<v>k<k>t<t>.txt: a covering design, a list of blocks of k points of 1..v. Nothing
of it runs. The common judge copies that file (SOURCES, set from the task's option « cover ») into its build container,
where the base's build script (bee/judge/build.sh) embeds its bytes, unread, into the base's harness (bee/judge/code.S, an
.incbin; bee/judge/execution.c): the harness writes those bytes back as its output, in every mode. This plug-in, read from
the base and run by the judge on the host, reads them from the frozen outputs and checks and counts them with
bee/judge/cover.py: exact whole-number arithmetic.

The figure, excess_blocks (lower is better): the covering's number of blocks less the record's less one. The record is
the size of the best known covering of the case that bee/judge/records.tsv holds. 0 or less: the covering beats the
record. The figure is exact (EXACT, docs/common-judge.md, "Exact figures"): the same whole number at every repetition,
or the judge stops; the hive keeps the candidate's value (value_excess_blocks) and the tip's (base_excess_blocks). A
task's goal is value_excess_blocks <= 0 with sure_excess_blocks >= 1 (the candidate's excess below the tip's), and the
project requires value_excess_blocks <= 0 of every acceptance whatever the task says.

What the judge refuses: a file that is not a covering of its case (cover.Bad: wrong block size, a point out of range or out
of order, a block twice, a subset of t points in no block, a file too large), with the reason in the verifier's own words.
What is a failure to judge (the tip's side): the tip's own file for the task is not a covering.
"""

import hashlib
import importlib.util
import os

from inputs import Input, perturb
from reading import JudgeError, Refusal

HERE = os.path.dirname(os.path.abspath(__file__))


def _cover():
    """cover.py, beside this file in the base (the judge reads the plug-in from the base, never from a candidate)."""
    spec = importlib.util.spec_from_file_location("covering_bee_verifier", os.path.join(HERE, "cover.py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


cover = _cover()
OUTPUT = "c"   # the harness's folder: c/<input>, the covering's bytes, for every input, in every mode


class Project:
    NAME = "cover"
    PACKAGES = []
    TOOLING = ["bee/judge"]
    BASE_HEADERS = []
    BUILD = "bee/judge/build.sh"
    PREFIXES = ("cb_",)
    ALLOWED = ()
    SIDES = ("f",)
    SCENARIOS = {"echo": "f"}
    INSTRUCTIONS = ()
    METRICS = [("excess_blocks", "lower", "blocks above the record less one (0 or less beats it)")]
    EXACT = ("excess_blocks",)   # a whole number computed from the covering's bytes alone: the same at every run
    METHOD = {"excess_blocks": ("bee/judge/cover.py on the covering's bytes as the harness gives them back: every line a block of "
                                "k increasing points of 1..v, none twice, every subset of t points in some block (checked "
                                "exactly); the figure is the number of blocks less (the record of bee/judge/records.tsv - 1)")}

    def __init__(self, options):
        case = options.pop("cover", None)
        if options:
            raise JudgeError("unknown options: " + ", ".join(sorted(options)))
        self.figures, self.verified = {}, {}
        # The plug-in always loads: the hive also loads it to make the judge's image (with the options of one task, or
        # none), and a task whose case is wrong, or has no record, must not stop the image for every task. What makes a
        # task unusable is said when it is judged (need_case, from corpus(): a failure to judge, code 2, never an
        # acceptance), never here.
        self.v = self.k = self.t = self.path = self.record = None
        self.SOURCES, self.REQUIRED_SOURCES, self.VERIFICATION = [], [], {}
        self.unusable = "the task names no case (its option cover, v<points>k<block size>t<covered size>)"
        if case is None:
            return
        try:
            self.v, self.k, self.t, self.path = cover.case_path(case)
        except cover.Bad as why:
            self.unusable = f"the task's option cover: {why}"
            return
        self.SOURCES, self.REQUIRED_SOURCES = [self.path], [self.path]
        try:
            table = cover.records(os.path.join(HERE, "records.tsv"))
        except (OSError, ValueError) as why:
            self.unusable = f"bee/judge/records.tsv: {why}"
            return
        if (self.v, self.k, self.t) not in table:
            self.unusable = f"bee/judge/records.tsv holds no record for v={self.v}, k={self.k}, t={self.t}"
            return
        self.record, self.unusable = table[(self.v, self.k, self.t)], None
        self.VERIFICATION = {"case": f"v{self.v}k{self.k}t{self.t}", "record_blocks": self.record}
        # self.figures: sha256 of a covering's bytes -> its excess (or the Bad it raised);
        # self.verified: "A", "B" -> sha256 of the bytes each gave in verification.

    def need_case(self):
        if self.unusable is not None:
            raise JudgeError(self.unusable)

    # -------------------------------------------------------------- inputs (the harness ignores what they hold)

    def corpus(self, tooling):
        self.need_case()
        return [("k000", b"cover")]

    def verification(self, rng, corpus):
        return [Input("f", name, data, len(data)) for name, data in corpus + [("k001", rng.randbytes(8))]]

    def repetition(self, rng, corpus):
        return [Input("f", name, data, len(data)) for name, data in perturb(rng, corpus)]

    def instructions(self, rng, corpus, prefix):
        return []

    # -------------------------------------------------------------- the figure

    def excess(self, data):
        """The excess of a covering's bytes, computed once per distinct bytes; cover.Bad if they are not a covering."""
        key = hashlib.sha256(data).hexdigest()
        if key not in self.figures:
            try:
                self.figures[key] = cover.excess(cover.figure(data, self.v, self.k, self.t), self.record)
            except cover.Bad as why:
                self.figures[key] = why
        value = self.figures[key]
        if isinstance(value, cover.Bad):
            raise value
        return value

    def covering_of(self, outputs, root, inputs):
        """The one covering a variant's harness gave back in a mode: the same bytes for every input."""
        found = {outputs.require("f", f"{root}{OUTPUT}/{e.name}") for e in inputs if e.side == "f"}
        if len(found) != 1:
            raise Refusal("the harness gave back different bytes for two inputs of one mode")
        return found.pop()

    def verify(self, a, b, inputs):
        data_a, data_b = self.covering_of(a, "", inputs), self.covering_of(b, "", inputs)
        try:
            self.excess(data_a)
        except cover.Bad as why:
            raise JudgeError(f"the tip's own {self.path} is not a covering of its case: {why}") from None
        try:
            self.excess(data_b)
        except cover.Bad as why:
            raise Refusal(f"{self.path} is not a covering of its case: {why}") from None
        self.verified = {"A": hashlib.sha256(data_a).hexdigest(), "B": hashlib.sha256(data_b).hexdigest()}
        return sum(1 for e in inputs if e.side == "f")

    def fixed(self, outputs, corpus):
        return {"excess_blocks": self.excess(self.covering_of(outputs, "", [Input("f", name, d, len(d)) for name, d in corpus]))}

    def scenario(self, s, a, b, inputs, measurement):
        """Each output of the timed run is the covering's bytes, the very bytes its variant gave in verification."""
        data = self.covering_of(b, f"{s}/", inputs)
        key = hashlib.sha256(data).hexdigest()
        if key not in self.verified.values():
            if key == hashlib.sha256(self.covering_of(a, f"{s}/", inputs)).hexdigest():
                raise JudgeError("the tip's harness gave back other bytes in a timed run than in verification")
            raise Refusal("the harness gave back other bytes in a timed run than in verification")
        return {"excess_blocks": self.excess(data)}, sum(1 for e in inputs if e.side == "f")
