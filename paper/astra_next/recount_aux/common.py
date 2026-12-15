"""Prompt fixtures and counting conventions shared across the audits."""
from collections import defaultdict
from fractions import Fraction
import re

from .receipts import encode, require

PROJECTS = tuple(f"U{i:02}" for i in range(1, 11))
BITS = (0, 1)
# Base layouts observed in both independently frozen card studies.
BASE = {uid: ("AB" if uid in ("U01", "U02", "U03", "U04", "U07") else "BA")
        for uid in PROJECTS}


def by(items, key):
    result = defaultdict(list)
    for item in items:
        result[key(item)].append(item)
    return dict(result)


def blocks(items, size):
    require(len(items) % size == 0, "incomplete block")
    for start in range(0, len(items), size):
        yield items[start:start+size]


def line(prompt, pattern):
    matches = re.findall("^" + pattern + "$", prompt, re.M)
    require(len(matches) == 1, f"expected one prompt line matching {pattern}")
    return matches[0]


def checked(row, expected, enum):
    require(encode(row["meta"]) == encode(expected), f"prompt metadata at {row['position']}")
    schema = None
    if enum is not None:
        schema = {"type": "object", "required": ["answer"], "additionalProperties": False,
                  "properties": {"answer": {"type": "string", "enum": list(enum)}}}
    require(encode(row["schema"]) == encode(schema), f"answer schema at {row['position']}")


def arguments(case):
    value = case["examples"][0]["input"]
    return value if case.get("unpack") else [value]


def json_text(obj):
    return encode(obj).decode()


def installed(prompt, cases, prior=False):
    """Infer project, physical labels and start from the two named contracts."""
    contracts = re.findall(r"^Mode ([AB])" + (r"\." if prior else ":") + r" (.+)$", prompt, re.M)
    require(len(contracts) == 2 and {c[0] for c in contracts} == set("AB"), "mode labels")
    names = {text: label for label, text in contracts}
    matches = [c for c in cases.values() if set(c["contracts"]) == set(names)]
    require(len(matches) == 1, "unrecognized contracts")
    case = matches[0]
    labels = "".join(names[text] for text in case["contracts"])
    label = line(prompt, (r"Installed mode " if prior else r"The installed mode is ") + r"([AB])\..*")
    start = labels.index(label)
    source = case["files"][start]
    require(source in prompt and case["files"][1-start] not in prompt, "installed source")
    return case, dict(uid=case["id"], labels=labels, start=start)


def producer(case, args, output):
    require(args == json_text(arguments(case)), "wrong positional arguments")
    outputs = [json_text(x) for x in case["examples"][0]["outputs"]]
    require(outputs.count(output) == 1, "ambiguous or incorrect output")
    return outputs.index(output)


def paired(pairs):
    """Two binary measurements per assignment, with fixed left-minus-right sign."""
    bins = [0] * 4
    for left, right in pairs:
        bins[2 * int(left) + int(right)] += 1
    neither, right, left, both = bins
    return dict(n=sum(bins), left_only=left, right_only=right, both=both, neither=neither,
                difference=Fraction(left-right, sum(bins)))


def resources(items):
    return dict(input_tokens=sum(c.input_tokens for c in items),
                output_tokens=sum(c.output_tokens for c in items),
                seconds=sum(Fraction(str(c.seconds)) for c in items))
