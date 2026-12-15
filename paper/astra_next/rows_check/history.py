"""Recover C35 labels, histories and predictions from the message displayed."""
from dataclasses import dataclass
import re

from .records import decode, pack, require, sha, wire_hash

ARMS = ("active", "unrelated")
NAMES = ("Iris", "Opal")
LETTERS = re.compile(r"^(Iris|Opal) (requested: |executed:  )([AB](?: [AB]){9})$", re.M)
OPTIONS = {"num_ctx": 2048, "num_predict": 32, "seed": 20261215, "temperature": 0}
CHOICE = {"type": "object", "additionalProperties": False, "required": ["answer"],
          "properties": {"answer": {"type": "string", "enum": ["A", "B"]}}}


def mask(requested, executed):
    return int("".join("1" if a == b else "0" for a, b in zip(requested, executed, strict=True)), 2)


def predict(profile, word):
    """Tree paths expressed as disjoint prefixes on the active executed word."""
    require(profile in ("g", "t") and re.fullmatch("[AB]{10}", word), "bad predictor input")
    # The count margin is four at 7:3 and eight at 9:1.
    margin = abs(2 * word.count("B") - 10)
    if profile == "g":
        normal, exception = "A", "B"
        simple = margin >= 4 and word.startswith("BBBB")
        shared = margin >= 4 and re.match(r"(?:..BBA|BB..B)", word)
    else:
        normal, exception = "B", "A"
        simple = margin >= 8 and word.startswith("B")
        shared = margin >= 4 and re.match(r"(?:BA.A..A|BBB.A)", word)
    return {"constant": normal, "simple": exception if simple else normal,
            "shared": exception if shared else normal}


@dataclass(frozen=True)
class Display:
    profile: str
    template: str
    requested: tuple
    executed: tuple
    masks: tuple
    labels: str

    @classmethod
    def parse(cls, text):
        installed, = re.findall(r"The installed mode ([AB]) is independent", text)
        (runner, observed), = re.findall(r'^Today (\w+) executed one mode\. Its true output was '
                                         r'(".*")\. The request itself is hidden\.$', text, re.M)
        require('\nInput: ["red"]\nMode A (Go):\n' in text and text.count("\nMode B (Go):\n") == 1
                and runner in NAMES, "unexpected C35 context")
        # On this one-field input the two programs differ only in their line endings.
        flags = re.findall(r"^\tw\.UseCRLF = (true|false)$", text, re.M)
        require(sorted(flags) == ["false", "true"], "unexpected programs")
        versions = [flags.index(x) for x in ("true", "false")]
        labels = "".join("AB"[i] for i in versions)
        outputs = ["red\r\n", "red\n"]
        producer = outputs.index(decode(observed))
        require(installed == labels[0] and labels[producer] == "B" and NAMES[producer] == runner,
                "wrong install, producer or active runner")
        logs = LETTERS.findall(text)
        require([(n, k) for n, k, _ in logs] ==
                [(n, k) for n in NAMES for k in ("requested: ", "executed:  ")], "log layout")
        words = [w.replace(" ", "") for _, _, w in logs]
        require(words[::2] == ["BABAABBABA", "AAABBBBABA"], "requested histories")
        # Store the active row first even when it was printed second.
        step = -1 if producer else 1
        ask, got = tuple(words[::2][::step]), tuple(words[1::2][::step])
        template = re.sub(r"(?m)(^(\w+) executed:  )[AB ]+$", r"\1<\2>", text)
        masks = tuple(map(mask, ask, got))
        return cls("gt"[producer], template, ask, got, masks, labels)

    def render(self, masks):
        text = self.template
        for j, bits in enumerate(masks):
            requested = self.requested[j]
            word = " ".join(c if bits & (512 >> i) else {"A": "B", "B": "A"}[c]
                            for i, c in enumerate(requested))
            name = NAMES[j if self.profile == "g" else 1 - j]
            text = text.replace(f"<{name}>", word)
        return text


@dataclass(frozen=True)
class History:
    profile: str
    arm: str
    active: int
    unrelated: int
    executed: str
    original: str | None
    anchor: bool
    wire: str
    prompt: str

    @property
    def primary(self):
        return self.arm == "active" and self.original is None and self.active.bit_count() in (4, 6)

    @property
    def guesses(self):
        return predict(self.profile, self.executed)


@dataclass
class Context:
    tie: Display
    originals: dict
    model: str

    @classmethod
    def from_panel(cls, profile, panel):
        originals, ties = {}, []
        for r in panel.rows:
            m = r["meta"]
            if ((m["task"], m["kind"], m["start"], m["producer"]) !=
                    ("C35", "both", 0, "gt".index(profile)) or m["arm"] not in ("tie", "raw")):
                continue
            parsed = Display.parse(r["prompt"])
            active, unrelated = parsed.masks
            require(parsed.profile == profile and m["matches"] == active.bit_count()
                    and unrelated.bit_count() == 5 and m["labels"] == parsed.labels
                    and r["schema"] == CHOICE and r["options"] == OPTIONS, "bad panel context")
            if m["arm"] == "tie":
                ties.append(parsed)
            else:
                require(active not in originals, "duplicate main panel history")
                originals[active] = r
        require(len(ties) == 2 and ties[0] == ties[1] and ties[0].masks[0].bit_count() == 5
                and ties[0].masks[0] != ties[0].masks[1], "ambiguous panel intersection")
        tie = ties[0]
        require({r["meta"]["row"] for r in originals.values()} ==
                {f"quad60-{i:03}" for i in range(1, 61)} and len(originals) == 60
                and all((1023 ^ m) in originals and m.bit_count() in (4, 6)
                        and tie.render((m, tie.masks[1])) == r["prompt"]
                        for m, r in originals.items()), "bad main panel support")
        return cls(tie, originals, panel.header["model"])

    def inspect(self, text, index):
        """Derive metadata from visible histories, including physical ownership of the tie."""
        d = Display.parse(text)
        require(d.template == self.tie.template, "prompt drift outside execution rows")
        a, u = d.masks
        fixed_a, fixed_u = self.tie.masks
        require(a == fixed_a or u == fixed_u, "both records vary")
        arm = "active" if u == fixed_u else "unrelated"
        original = self.originals[a]["meta"]["row"] if a in self.originals else None
        p = d.profile
        h = History(p, arm, a, u, d.executed[0], original, d.masks == self.tie.masks,
                    wire_hash(self.model, text, OPTIONS, CHOICE), sha(text.encode()))
        m = {"task": "C35", "kind": "both", "start": 0, "producer": "gt".index(p),
             "labels": d.labels, "runner": NAMES["gt".index(p)], "profile": p,
             "arm": arm, "matches": a.bit_count(), "other": u.bit_count(), "block": index // 128,
             "original_id": original, "shared": h.anchor, "active_mask": f"{a:010b}",
             "unrelated_mask": f"{u:010b}", "row": f"{a if arm == 'active' else u:010b}"}
        row = {"meta": m, "options": OPTIONS, "schema": CHOICE, "prompt": text,
               "position": index + 1, "trial_id": sha(pack(["rows_" + p, m]))[:24],
               "request_sha256": h.wire, "prompt_sha256": h.prompt}
        return h, row
