"""Independent labels for a finite fixture collection. No project code is loaded."""
from decimal import Decimal
import re


# Hand transcription of the compatibility mappings needed by the ASCII cases.
# 3.1 and 3.2 share the same normalization on this domain.
ASCII = {
    "²": "2", "É": "E", "é": "e", "Ç": "C", "ñ": "n", "Å": "A", "í": "i",
    "ö": "o", "Ｃ": "C", "ａ": "a", "ｆ": "f", "ｅ": "e", "　": " ", "Ü": "U",
    **dict.fromkeys("Ł山—·𐐀Ø\u0301甲乙\u0308µø×Ω", ""),
}
UNICODE = str.maketrans({"８": "8", "µ": "μ", "\xa0": " ", "＆": "&", "º": "o"})


def normalized(value, allow_unicode):
    if allow_unicode:
        return value.translate(UNICODE).replace("e\u0301", "é")
    return "".join(c if c.isascii() else ASCII[c] for c in value)


def slug(value, allow_unicode=False):
    """Represent each run of spaces and dashes by a single separator."""
    letters = normalized(value, allow_unicode).lower()
    tokens = [" " if c.isspace() else c for c in letters
              if c.isalnum() or c.isspace() or c in "-_"]
    result = []
    for c in "".join(tokens).strip(" "):
        if c in "- ":
            if result[-1:] != ["-"]:
                result.append("-")
        else:
            result.append(c)
    # 3.2 retains only the interval between the first and last alphanumerics.
    positions = [j for j, c in enumerate(result) if c.isalnum()]
    newer = result[positions[0]:positions[-1]+1] if positions else []
    return ["".join(result), "".join(newer)]


def platform(value):
    return ["".join("_" if c in marks else c for c in value) for marks in (".-", ".- ")]


def markup(value):
    return [value.translate(str.maketrans({"[": "[[", "]": "]]"})),
            value.translate(str.maketrans({"[": "\\["}))]


DIGITS = r"\d(?:_?\d)*"
SIGNIFICAND = rf"(?:{DIGITS}(?:\.(?:{DIGITS})?)?|\.{DIGITS})"
NUMBER = re.compile(rf"[+-]?{SIGNIFICAND}(?:[Ee][+-]?{DIGITS})?")
SPECIAL = re.compile(r"[+-]?(?:NaN|Inf(?:inity)?)", re.IGNORECASE | re.ASCII)


def numeric(value):
    """Recognize the tested Python decimal spellings without calling float()."""
    grouped = "," in value
    digits = "".join(c for c in value if c != ",").strip()
    if SPECIAL.fullmatch(digits):
        valid = grouped or value.lower() in {"inf", "-inf", "nan"}
    elif NUMBER.fullmatch(digits):
        absolute = Decimal(digits).copy_abs()
        # The corpus avoids the narrow binary64 overflow boundary.
        if Decimal("1e308") < absolute < Decimal("1e310"):
            raise ValueError("outside the checked magnitude domain")
        valid = grouped or absolute <= Decimal("1e308")
    else:
        valid = False
    return [valid, valid and not grouped]


RULES = {"M01": slug, "M02": platform, "M03": markup, "M04": numeric}
FAMILIES = {
    "M01": {"edges", "ascii", "unicode"},
    "M02": {"space", "spacing", "stable"},
    "M03": {"unpaired", "pairs", "backslash", "stable"},
    "M04": {"group", "loose", "accept", "reject"},
}
