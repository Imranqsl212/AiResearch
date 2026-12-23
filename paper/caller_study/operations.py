"""A portability panel of paired Python 3.11 settings, one operation per module.

Only the first input is available to the model. Test inputs are enumerated,
never selected using the response or the output of a test call.
"""
from __future__ import annotations

import base64
import binascii
import calendar
import codecs
from collections import Counter
import csv
from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
import difflib
from fractions import Fraction
import html
from io import StringIO
from itertools import accumulate
import json
import math
import pprint
import re
import shlex
import statistics
import textwrap
import unicodedata
import urllib.parse
from xml.etree.ElementTree import Element, tostring


@dataclass(frozen=True)
class Operation:
    api: str
    option: str
    values: tuple
    sample: object
    tests: tuple
    run: object

    def result(self, item, i):
        return repr(self.run(item, self.values[i]))


def csv_row(items, setting):
    buf = StringIO(newline="")
    csv.writer(buf, quoting=setting, lineterminator="\n").writerow(items)
    return buf.getvalue()


def xml_text(text, setting):
    node = Element("note")
    node.text = text
    return tostring(node, encoding="unicode", short_empty_elements=setting)


OPS = (
    Operation("base64.b64encode", "altchars", (None, b"-_"), b"\xff\xfe",
              (b"", b"cat", b"\xfa", b"\xfb\xff\xfa"), lambda x, v: base64.b64encode(x, altchars=v)),
    Operation("binascii.hexlify", "bytes_per_sep", (1, 2), b"abc",
              (b"", b"X", b"12", b"ABCDE"), lambda x, v: binascii.hexlify(x, sep=b":", bytes_per_sep=v)),
    Operation("builtins.sorted", "reverse", (True, False), (2, 1, 3),
              ((), (5, 5), (8, 2), (0, 4, -1)), lambda x, v: sorted(x, reverse=v)),
    Operation("calendar.Calendar.monthdayscalendar", "firstweekday", (0, 6), (2020, 3),
              ((1999, 12), (2024, 2), (2025, 9), (2031, 5)),
              lambda x, v: calendar.Calendar(firstweekday=v).monthdayscalendar(*x)[0]),
    Operation("codecs.decode", "errors", ("ignore", "replace"), b"a\xffz",
              (b"ok", b"\xe2\x98\x83", b"\xfe", b"a\xc2"), lambda x, v: codecs.decode(x, "utf8", errors=v)),
    Operation("collections.Counter.most_common", "n", (1, 2), "abb",
              ("", "xxx", "xxxyz", "qrr"), lambda x, v: Counter(x).most_common(n=v)),
    Operation("csv.writer", "quoting", (csv.QUOTE_MINIMAL, csv.QUOTE_ALL), ("red", "green"),
              (("x,y",), ("plain",), ("a", "b,c"), ('"q"',)), csv_row),
    Operation("datetime.datetime.isoformat", "timespec", ("seconds", "milliseconds"), "03:12:25.333",
              ("01:00", "04:20:30", "00:00:00.001", "12:59:59.9999"),
              lambda x, v: datetime.fromisoformat("2024-02-29T"+x).isoformat(timespec=v)),
    Operation("decimal.Decimal.quantize", "rounding", ("ROUND_HALF_UP", "ROUND_HALF_EVEN"), "2.5",
              ("1.0", "1.5", "4.5", "-0.5"), lambda x, v: str(Decimal(x).quantize(Decimal("1"), rounding=v))),
    Operation("difflib.get_close_matches", "cutoff", (0.5, 0.9), "hat",
              ("cat", "bat", "dots", "xyz"), lambda x, v: difflib.get_close_matches(x, ["cat","dog"],cutoff=v)),
    Operation("fractions.Fraction.limit_denominator", "max_denominator", (3, 10), "0.2",
              ("0.5", "0.25", "0.125", "0.3333"), lambda x, v: str(Fraction(x).limit_denominator(max_denominator=v))),
    Operation("html.escape", "quote", (False, True), '"cat"',
              ("<tag>", "rock & roll", "don't", '"x" & y'), lambda x, v: html.escape(x, quote=v)),
    Operation("io.StringIO", "newline", (None, ""), "u\r\nv",
              ("\n", "ab", "\r", "a\r\nb\n"), lambda x, v: StringIO(x, newline=v).read()),
    Operation("itertools.accumulate", "initial", (None, 0), (2, 3),
              ((), (0,), (-2, 3), (9, 1, 1)), lambda x, v: list(accumulate(x, initial=v))),
    Operation("json.dumps", "ensure_ascii", (True, False), "é",
              ("abc", "雪", "Aλ", "\n"), lambda x, v: json.dumps(x, ensure_ascii=v)),
    Operation("math.isclose", "abs_tol", (0.01, 0.1), 0.05,
              (0.0, 0.02, -0.06, 1.0), lambda x, v: math.isclose(x, 0, abs_tol=v)),
    Operation("pprint.pformat", "sort_dicts", (False, True), "ba",
              ("a", "abc", "cba", "bac"), lambda x, v: pprint.pformat(dict.fromkeys(x,0),sort_dicts=v)),
    Operation("re.split", "maxsplit", (0, 1), "a:b:c",
              ("one", "a:b", "::", "u:v::w"), lambda x, v: re.split(":", x, maxsplit=v)),
    Operation("shlex.split", "comments", (True, False), "a # b",
              ("foo bar", "'#'", "x#y", "a #"), lambda x, v: shlex.split(x, comments=v)),
    Operation("statistics.quantiles", "method", ("exclusive", "inclusive"), (1,2,3),
              ((0,0,0), (2,3), (4,4,4,4), (0,1,5,7)), lambda x,v: statistics.quantiles(x,n=4,method=v)),
    Operation("textwrap.shorten", "placeholder", ("...", "!!!"), "dark green",
              ("red", "tea time", "one two three", "a b c d e f"), lambda x,v: textwrap.shorten(x,width=8,placeholder=v)),
    Operation("unicodedata.normalize", "form", ("NFC", "NFD"), "Ç",
              ("xy", "Ω", "élan", "a\u0301"), lambda x, v: unicodedata.normalize(v,x)),
    Operation("urllib.parse.parse_qsl", "keep_blank_values", (True,False), "x=",
              ("x=3", "x", "x=&y=4", "hello=world"), lambda x,v: urllib.parse.parse_qsl(x,keep_blank_values=v)),
    Operation("xml.etree.ElementTree.tostring", "short_empty_elements", (True, False), "",
              ("a", " ", None, "x<y"), xml_text),
)


def demonstration(op):
    return tuple(op.result(op.sample,i) for i in (0,1))


def validate():
    if len(OPS)!=24 or len({o.api.split(".")[0] for o in OPS})!=24:
        raise ValueError("profile count")
    for op in OPS:
        if len(set(demonstration(op)))!=2 or len(op.tests)!=4 or op.sample in op.tests:
            raise ValueError(op.api)


if __name__=="__main__":
    validate()
    for op in OPS:
        print(op.api, demonstration(op))
