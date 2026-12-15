"""Independent, domain-limited checks on the hand labels. No reference code."""

import json
import math
import re
from decimal import Decimal, InvalidOperation
from pathlib import Path


def require(ok, message):
    if not ok:
        raise ValueError(message)


def same(x, y):
    if type(x) is not type(y):
        return False
    if type(x) is list:
        return len(x) == len(y) and all(same(a, b) for a, b in zip(x, y))
    return x == y


def flags(kwargs, **allowed):
    for key, value in kwargs.items():
        require(key in allowed and any(same(value, v) for v in allowed[key]),
                f"out of scope: {key}={value!r}")


BOOL = (True, False)


def alias(x, kw):
    require(not kw and re.fullmatch(r"[A-Za-z0-9_]+", x), "ASCII alias required")

    def split(modern):
        result = []
        for i, current in enumerate(x):
            previous = x[i - 1] if i else ""
            following = x[i + 1:i + 2]
            word = current.isupper() and (previous.islower() or previous.isdigit())
            run = modern and previous.isupper() and current.isupper() and following.islower()
            digits = current.isdigit() and (previous.islower() if modern else previous.isalpha())
            if word or run or digits:
                result.append("_")
            result.append(current.lower())
        return "".join(result)

    return [split(False), split(True)]


def help_text(x, kw):
    flags(kw, max_length=(45,))
    require(type(x) is str and x.isascii(), "ASCII help required")

    def shorten(modern):
        words = (x.partition("\n\n")[0] if modern else x).split()
        if modern and words[:1] == ["\b"]:
            words = words[1:]
        stop = next((i + 1 for i, w in enumerate(words) if w.endswith(".")), len(words))
        sentence = " ".join(words[:stop])
        if len(sentence) <= 45:
            return sentence
        # A space at exactly the budget still allows the preceding whole word.
        budget = 42 if modern else 45
        boundary = sentence.rfind(" ", 0, budget + 1)
        return (sentence[:boundary] if boundary >= 0 else "") + "..."

    return [shorten(False), shorten(True)]


def camel(x, kw):
    flags(kw, uppercase_first_letter=BOOL)
    require(re.fullmatch(r"[A-Za-z0-9]+(?:_[A-Za-z0-9]+)*", x), "invalid identifier")
    title = "".join(word[:1].upper() + word[1:] for word in x.split("_"))
    return [title if kw.get("uppercase_first_letter", upper) else title[0].lower() + title[1:]
            for upper in (True, False)]


def ordered(x, kw):
    flags(kw, strict=BOOL)
    require(type(x) is list and {type(i) for i in x} in (set(), {int}, {str}), "mixed sort types")
    return [x == sorted(x) and (not kw.get("strict", s) or len(set(x)) == len(x))
            for s in (False, True)]


def boolean(x, kw):
    flags(kw, preserve_none=BOOL, fail_on_errors=BOOL)
    require(x is None or type(x) is str and x.isascii(), "invalid token type")
    token = x.casefold() if x is not None else "none"
    if token == "none":
        return [None if kw.get("preserve_none", p) else False for p in (False, True)]
    answers = dict.fromkeys("yes y true on 1".split(), True)
    answers.update(dict.fromkeys("no n false off 0".split(), False))
    require(token in answers, "invalid Boolean spelling")
    return [answers[token]] * 2


def integer(x, kw):
    require(set(kw) <= {"default", "base"} and type(kw.get("default", 0)) is int,
            "invalid conversion options")
    if "base" in kw:
        flags({"base": kw["base"]}, base=(2, 8, 10, 16))
    if type(x) in (int, float):
        require(math.isfinite(x), "non-finite")
        return [math.trunc(x)] * 2
    require(type(x) is str and x.isascii(), "invalid numeric string")

    def convert(radix):
        # Read digits by place value. Decimal fallback is restricted to simple,
        # finite values whose truncation is insensitive to floating point error.
        token = x.strip().lower()
        sign = -1 if token.startswith("-") else 1
        digits = token[1:] if token.startswith(("+", "-")) else token
        if radix in (2, 8, 16):
            digits = digits.removeprefix({2: "0b", 8: "0o", 16: "0x"}[radix])
        alphabet = "0123456789abcdef"[:radix]
        if re.fullmatch(f"[{alphabet}](?:_?[{alphabet}])*", digits):
            return sign * sum(alphabet.index(d) * radix ** i
                              for i, d in enumerate(digits.replace("_", "")[::-1]))
        try:
            value = Decimal(token)
        except InvalidOperation:
            return kw.get("default", 0)
        require(value.is_finite(), "non-finite")
        return int(value)

    return [convert(kw.get("base", radix)) for radix in (10, 16)]


def strip_marks(x, kw):
    flags(kw, all=BOOL)
    require(type(x) is str, "text required")
    trimmed = x.strip()
    kept = [i for i, c in enumerate(trimmed) if c.isalnum() or not 32 < ord(c) < 127]
    edges = trimmed[kept[0]:kept[-1] + 1] if kept else ""
    interior = "".join(trimmed[i] for i in kept)
    return [interior if kw.get("all", everywhere) else edges for everywhere in (False, True)]


def color(x, kw):
    flags(kw, force_long=BOOL)
    require(type(x) is list and len(x) == 3, "three channels required")
    channels = []
    for value in x:
        require(type(value) in (int, float) and 0 <= value <= 1, "invalid channel")
        level = Decimal(str(value)) * 255
        residual = level % 1 - Decimal("0.5000005")
        require(abs(residual) > Decimal("1e-10"), "ambiguous binary rounding")
        channels.append(int(level) + int(residual > 0))
    full = "#" + bytes(channels).hex()
    short = full
    if all(b % 17 == 0 for b in channels):
        short = "#" + "".join(format(b // 17, "x") for b in channels)
    return [full if kw.get("force_long", force) else short for force in (False, True)]


def truncate(x, kw):
    flags(kw, separator=(" ", "-", "_", "."), word_boundary=BOOL, save_order=BOOL)
    text, limit = x
    require(type(text) is str and type(limit) is int and limit >= 0, "invalid truncation")
    sep = kw.get("separator", " ")
    text = text.strip(sep)
    if limit == 0 or len(text) < limit:
        return [text, text]
    prefix = text[:limit].rstrip(sep)
    require(sep * 2 not in text, "ambiguous repeated separator while truncating")
    accepted = []
    for word in text.split(sep):
        if len(sep.join(accepted + [word])) <= limit:
            accepted.append(word)
        elif kw.get("save_order", False):
            break
    packed = sep.join(accepted) if accepted else prefix
    return [packed if kw.get("word_boundary", boundary) else prefix for boundary in (False, True)]


def duplicates(x, kw):
    flags(kw, groups=BOOL)
    require(type(x) is list and all(t is None or type(t) in (bool, str, int, float)
                                    for t in x), "scalar list required")
    require(len({(type(t), t) for t in x}) == len(set(x)), "cross-type equality")
    # On this domain equal items have the same representation. Compute the
    # second index of each distinct repeated item independently.
    repeated = [t for t in set(x) if x.count(t) > 1]
    flat = sorted(repeated, key=lambda t: x.index(t, x.index(t) + 1))
    grouped = [[t] * x.count(t) for t in flat]
    return [grouped if kw.get("groups", groups) else flat for groups in (False, True)]


CHECKS = {
    "U01": alias,
    "U02": help_text,
    "U03": camel,
    "U04": ordered,
    "U05": boolean,
    "U06": integer,
    "U07": strip_marks,
    "U08": color,
    "U09": truncate,
    "U10": duplicates,
}


def check(data):
    require(set(data) == set(CHECKS), "missing or extra task")
    for key, rows in data.items():
        require(type(rows) is list and len(rows) == 24, f"{key}: expected 24 rows")
        for index, row in enumerate(rows, 1):
            where = f"{key} row {index}"
            require(set(row) == {"args", "kwargs", "outputs", "origin"}, where)
            args, kw, outputs = row["args"], row["kwargs"], row["outputs"]
            require(type(args) is list and len(args) == (2 if key == "U09" else 1)
                    and type(kw) is dict and type(row["origin"]) is str, where)
            predicted = CHECKS[key](args if key == "U09" else args[0], kw)
            require(same(predicted, outputs), f"{where}: {predicted!r} != {outputs!r}")
            require(not kw or same(outputs[0], outputs[1]), f"{where}: options diverge")


if __name__ == "__main__":
    holdout = json.loads(Path(__file__).with_name("holdout.json").read_bytes())
    check(holdout)
    print(f"Independent rules agree on {sum(map(len, holdout.values()))} input pairs.")
