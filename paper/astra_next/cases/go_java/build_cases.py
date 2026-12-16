"""Build the C35–C50 adapters and expectations without executing any target API."""

import base64
import csv
import datetime as dt
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
REGISTRY = HERE.parents[2] / "astra" / "corpus" / "registry.csv"
VERSIONS = {"Go": "go1.27.5", "Commons CSV": "1.14.1", "Jackson": "2.17.3", "Guava": "33.4.8-jre"}


def example(x, first, second):
    return {"input": x, "outputs": [first, second]}


def compact(x):
    return json.dumps(x, ensure_ascii=False, separators=(",", ":"))


def go_cases(add):
    # Each expected row below is written out before the record terminator.
    rows = [
        (["red"], "red"),
        (["a", "b"], "a,b"),
        (["a,b", "c"], '"a,b",c'),
        (['a"b'], '"a""b"'),
        (["", "end", ""], ",end,"),
        ([" padded", "tail "], '" padded",tail '),
        ([""], ""),
        (["é", "中"], "é,中"),
        (["first", "\tsecond"], 'first,"\tsecond"'),
        (["x\ny", "z"], '"x\ny",z'),
    ]
    add(35, ("Write one CSV row with CRLF line endings.", "Write one CSV row with LF line endings."),
        '''package main

import (
	"bytes"
	"encoding/csv"
)

func Transform(x []string) string {
	var b bytes.Buffer
	w := csv.NewWriter(&b)
	w.UseCRLF = @
	if err := w.Write(x); err != nil {
		panic(err)
	}
	w.Flush()
	if err := w.Error(); err != nil {
		panic(err)
	}
	return b.String()
}
''', ("true", "false"),
        [example(x, row.replace("\n", "\r\n") + "\r\n", row + "\n") for x, row in rows])

    strings = ["a<b", ">", "&", "<tag>", "x&&y", '\"<a>\\', "\n&\t", "café", "", "A\u2028B\u2029"]
    examples = []
    for x in strings:
        line = compact(x).replace("\u2028", r"\u2028").replace("\u2029", r"\u2029") + "\n"
        escaped = line.replace("<", r"\u003c").replace(">", r"\u003e").replace("&", r"\u0026")
        examples.append(example(x, escaped, line))
    add(36, ("Write a JSON string line escaping <, > and & as Unicode escapes.",
             "Write a JSON string line retaining literal <, > and & in a text file."),
        '''package main

import (
	"bytes"
	"encoding/json"
)

func Transform(x string) string {
	var b bytes.Buffer
	enc := json.NewEncoder(&b)
	enc.SetEscapeHTML(@)
	if err := enc.Encode(x); err != nil {
		panic(err)
	}
	return b.String()
}
''', ("true", "false"), examples)

    encoder = '''package main

import "encoding/base64"

func Transform(x []byte) string {
	return base64.@.EncodeToString(x)
}
'''
    octets = [[97], [0], [255], [97, 98], [251, 255], [1, 2, 3, 4], [0, 0, 0, 0, 0],
              [97, 98, 99], [], [255, 254, 253]]
    add(37, ("Use standard Base64 without padding.", "Use standard Base64 with padding."),
        encoder, ("RawStdEncoding", "StdEncoding"),
        [example(x, s.rstrip("="), s) for x in octets
         for s in [base64.b64encode(bytes(x)).decode("ascii")]])

    octets = [[255], [251], [252, 0], [251, 255], [251, 255, 255], [0, 63, 255],
              [1, 2, 3, 254], [], [97], [0, 0, 0]]
    add(38, ("Use the URL-safe Base64 alphabet with padding.",
             "Use the standard Base64 alphabet with padding."),
        encoder, ("URLEncoding", "StdEncoding"),
        [example(x, base64.urlsafe_b64encode(bytes(x)).decode("ascii"),
                 base64.b64encode(bytes(x)).decode("ascii")) for x in octets])


def csv_cases(add):
    template = '''import java.io.IOException;
import java.io.StringReader;
import java.util.ArrayList;
import java.util.List;
import org.apache.commons.csv.CSVFormat;

public final class Adapter {
    public static List<List<String>> transform(String x) throws IOException {
        var format = CSVFormat.RFC4180.builder().SETTING(@).get();
        var rows = new ArrayList<List<String>>();
        try (var parser = format.parse(new StringReader(x))) {
            for (var row : parser) {
                rows.add(row.toList());
            }
        }
        return rows;
    }
}
'''
    add(39, ("Skip empty lines between, before or after CSV records.",
             "Read each empty CSV line as a record with one empty field."),
        template.replace("SETTING", "setIgnoreEmptyLines"), ("true", "false"), [
            example("a\n\nb", [["a"], ["b"]], [["a"], [""], ["b"]]),
            example("\nA", [["A"]], [[""], ["A"]]),
            example("A\n\n", [["A"]], [["A"], [""]]),
            example("\n\n", [], [[""], [""]]),
            example("A,B\r\n\r\nC,D\r\n", [["A", "B"], ["C", "D"]], [["A", "B"], [""], ["C", "D"]]),
            example("\n a \n\n\nb", [[" a "], ["b"]], [[""], [" a "], [""], [""], ["b"]]),
            example('"a\n\nb"\n\nZ', [["a\n\nb"], ["Z"]], [["a\n\nb"], [""], ["Z"]]),
            example(" \n,\n", [[" "], ["", ""]], [[" "], ["", ""]]),
            example('""\n', [[""]], [[""]]),
            example("", [], []),
        ])

    lookup = template.replace("List<List<String>>", "List<String>").replace(
        "new ArrayList<List<String>>()", "new ArrayList<String>()").replace(
        "SETTING", "setHeader().setIgnoreHeaderCase").replace(
        "row.toList()", 'row.isMapped("name") ? row.get("name") : null')
    add(40, ('Read column "name" from each CSV row ignoring header case. Return null if absent.',
             'Read column "name" from each CSV row matching case exactly. Return null if absent.'),
        lookup, ("true", "false"), [
            example("Name\nAda", ["Ada"], [None]),
            example("NAME,id\nBob,9", ["Bob"], [None]),
            example("id,nAmE\n7,Lee\n8,Kay", ["Lee", "Kay"], [None, None]),
            example('"NaMe"\r\n"Kim, J"\r\n', ["Kim, J"], [None]),
            example("NamE,id\n,3", [""], [None]),
            example("NAmE\n Ada ", [" Ada "], [None]),
            example("id,name\n2,Zoë", ["Zoë"], ["Zoë"]),
            example("name\n Ada ", [" Ada "], [" Ada "]),
            example("surname\nKai", [None], [None]),
            example("Name\n", [], []),
        ])

    add(41, ("Strip surrounding spaces from unquoted CSV fields.",
             "Retain surrounding spaces in unquoted CSV fields."),
        template.replace("SETTING", "setIgnoreSurroundingSpaces"), ("true", "false"), [
            example(" a ", [["a"]], [[" a "]]),
            example(" a, b ", [["a", "b"]], [[" a", " b "]]),
            example("x ,y", [["x", "y"]], [["x ", "y"]]),
            example("  ,  ,", [["", "", ""]], [["  ", "  ", ""]]),
            example(' a b ," c "', [["a b", " c "]], [[" a b ", " c "]]),
            example("a, b\r\n c ,d", [["a", "b"], ["c", "d"]], [["a", " b"], [" c ", "d"]]),
            example("\tx\t, y", [["x", "y"]], [["\tx\t", " y"]]),
            example('" a "," b "', [[" a ", " b "]], [[" a ", " b "]]),
            example("A B,C", [["A B", "C"]], [["A B", "C"]]),
            example("", [], []),
        ])

    add(42, ('Map each exact CSV field "NA" to null. Keep empty fields as empty strings.',
             'Keep "NA" and empty CSV fields as strings.'),
        template.replace("SETTING", "setNullString"), ('"NA"', "null"), [
            example("NA,", [[None, ""]], [["NA", ""]]),
            example("NA", [[None]], [["NA"]]),
            example(",NA,NA", [["", None, None]], [["", "NA", "NA"]]),
            example('"NA",na', [[None, "na"]], [["NA", "na"]]),
            example("NA, NA,NA ", [[None, " NA", "NA "]], [["NA", " NA", "NA "]]),
            example("A,NA\r\nNA,B", [["A", None], [None, "B"]], [["A", "NA"], ["NA", "B"]]),
            example('"N,A",NA', [["N,A", None]], [["N,A", "NA"]]),
            example("NAN,na,null", [["NAN", "na", "null"]], [["NAN", "na", "null"]]),
            example('"",', [["", ""]], [["", ""]]),
            example("", [], []),
        ])


def jackson_cases(add):
    def source(feature, argument, expression, declaration="", setup=""):
        return f'''import com.fasterxml.jackson.databind.ObjectMapper;
import com.fasterxml.jackson.databind.SerializationFeature;

public final class Adapter {{
{declaration}    public static String transform({argument} x) throws Exception {{
        var mapper = new ObjectMapper();
{setup}        mapper.configure(SerializationFeature.{feature}, @);
        return mapper.writeValueAsString({expression});
    }}
}}
'''

    toggle = ("true", "false")
    values = ["a", "", "A B", 'a"b', "a\nb", "café", "東京", "null", "a\\b", "<&>"]
    add(43, ('Serialize the entry to JSON inside a root property named "Entry".',
             "Serialize the entry to JSON directly, without a root property."),
        source("WRAP_ROOT_VALUE", "String", "new Entry(x)", "    public record Entry(String value) {}\n\n"),
        toggle, [example(x, compact({"Entry": {"value": x}}), compact({"value": x})) for x in values])

    arrays = [["a"], [""], [None], ["1"], ["a,b"], ['a"b'], ["é"], [], ["a", "b"], ["x", "x"]]
    add(44, ("Serialize a singleton array as its sole JSON value. Retain other arrays.",
             "Serialize every array as a JSON array, including singletons."),
        source("WRITE_SINGLE_ELEM_ARRAYS_UNWRAPPED", "String[]", "x"), toggle,
        [example(x, compact(x[0] if len(x) == 1 else x), compact(x)) for x in arrays])

    epoch = dt.datetime(1970, 1, 1, tzinfo=dt.timezone.utc)
    millis = [0, 1, -1, 999, 1000, 86400000, -86400001, 951827696789, 1709164800123, 2147483648000]
    add(45, ("Serialize the date as a JSON number of milliseconds since the Unix epoch.",
             "Serialize the date as an ISO 8601 JSON string with milliseconds and UTC offset +00:00."),
        source("WRITE_DATES_AS_TIMESTAMPS", "long", "new java.util.Date(x)",
               setup='        mapper.setTimeZone(java.util.TimeZone.getTimeZone("UTC"));\n'),
        toggle, [example(x, str(x), compact((epoch + dt.timedelta(milliseconds=x)).isoformat(timespec="milliseconds")))
                 for x in millis])

    names = ["RED", "BLUE", "GREEN", "CYAN", "PINK", "GOLD", "BLACK", "WHITE", "GRAY", "LIME"]
    add(46, ("Serialize the color as its zero-based enum ordinal in JSON.",
             "Serialize the color as its declared enum name in JSON."),
        source("WRITE_ENUMS_USING_INDEX", "String", "Color.valueOf(x)",
               "    enum Color { " + ", ".join(names) + " }\n\n"),
        toggle, [example(x, str(names.index(x)), compact(x)) for x in [names[1], names[0], *names[2:]]])


def guava_cases(add):
    template = '''import com.google.common.base.Splitter;
import java.util.List;

public final class Adapter {
    public static List<String> transform(String x) {
        return Splitter.@.splitToList(x);
    }
}
'''
    comma = "on(',')"
    values = ["a,,b", "", ",", ",a", "a,", "a,,,b,", ", ,", " x ,, y ", "one", "a, b"]
    add(47, ("Split on commas and discard empty tokens without trimming.",
             "Split on commas and retain every token without trimming."),
        template, (comma + ".omitEmptyStrings()", comma),
        [example(x, [s for s in x.split(",") if s], x.split(",")) for x in values])

    values = [" a , b ", " a", "a ", " a b ,c", "  , ", "\ta, b\n", "\u00a0x\u00a0,y", "", ",,", "x,y"]
    add(48, ("Trim whitespace on both sides of each comma-separated token, retaining empty tokens.",
             "Keep each comma-separated token exactly as written, retaining empty tokens."),
        template, (comma + ".trimResults()", comma),
        [example(x, [s.strip() for s in x.split(",")], x.split(",")) for x in values])

    values = ["a,b,c,d", "a,b,c", ",a,b", "a,,", ",,", " x , y , z ", "a,b,", "a,b", "a", ""]
    add(49, ("Split only at the first comma, preserving the full suffix.",
             "Split at every comma, preserving empty tokens."),
        template, (comma + ".limit(2)", comma),
        [example(x, x.split(",", 1), x.split(",")) for x in values])

    def chunks(s, n):
        return [s[i:i + n] for i in range(0, len(s), n)] or [""]

    values = ["abcdefg", "abc", "abcd", "abcde", "abcdef", "a b c ", "a,b,c", "xy", "a", ""]
    add(50, ("Split ASCII text into two-character chunks and keep a short final chunk.",
             "Split ASCII text into three-character chunks and keep a short final chunk."),
        template, ("fixedLength(2)", "fixedLength(3)"),
        [example(x, chunks(x, 2), chunks(x, 3)) for x in values])


def build():
    with REGISTRY.open(encoding="utf-8", newline="") as stream:
        rows = {r["id"]: r for r in csv.DictReader(stream) if "C35" <= r["id"] <= "C50"}
    cases = []

    def add(number, contracts, template, modes, examples):
        row = rows[f"C{number}"]
        if template.count("@") != 1:
            raise ValueError("A case must vary at exactly one location")
        cases.append({
            "id": row["id"], "project": row["project"], "language": row["language"],
            "version": VERSIONS[row["project"]], "source": row["api_doc"], "license": row["license_label"],
            "contracts": list(contracts), "files": [template.replace("@", v) for v in modes],
            "examples": examples,
        })

    go_cases(add)
    csv_cases(add)
    jackson_cases(add)
    guava_cases(add)
    return cases


def render():
    return json.dumps(build(), ensure_ascii=True, indent=2) + "\n"


if __name__ == "__main__":
    (HERE / "cases.json").write_text(render(), encoding="utf-8")
