"""Independent finite-domain predictions for the probe calls and setting overrides.

Use published baseline labels for formatting and text where the scoped override
is inert or changes only punctuation. New examples never require those labels.
"""
import csv
import io
import json
import re
from urllib.parse import quote


def scalar(v):
    return v if isinstance(v, str) else json.dumps(v, ensure_ascii=False)


def typed(word):
    if word in ("TRUE", "FALSE", "true", "false"):
        return word.lower() == "true"
    if word == "":
        return None
    if re.fullmatch(r"-?[0-9]+(?:\.[0-9]+)?", word):
        return json.loads(word)
    return word


def read_csv(text, convert, skip_comments):
    rows = csv.reader(io.StringIO(text, newline=""))
    raw = text.splitlines()
    result = []
    start = 0
    for fields in rows:
        if not (skip_comments and raw[start].startswith("#")):
            result.append([typed(s) if convert else s for s in fields])
        start = rows.line_num
    return result


def format_js(text, semi, spacing):
    if text == "push({x,y})":
        body = "push({ x, y })" if spacing else "push({x, y})"
    elif text == "let rate=4":
        body = "let rate = 4"
    else:
        if text not in ("let p={r:3}", "const point={x:1}"):
            raise ValueError("unexpected added formatting input")
        lhs, obj = text.split("=")
        space = " " if spacing else ""
        body = lhs + " = {" + space + obj[1:-1].replace(":", ": ") + space + "}"
    return body + (";\n" if semi else "\n")


def yaml_text(text, width):
    """Single, unquoted ASCII phrases with one space between words."""
    if text.strip() != text or "  " in text or not text.isascii():
        raise ValueError("outside the phrase domain")
    available = max(min(width, 40), width-2)
    if width == -1 or len(text) <= available:
        return text + "\n"
    lines = []
    for word in text.split(" "):
        if lines and len(lines[-1])+1+len(word) <= available:
            lines[-1] += " "+word
        else:
            lines.append(word)
    return ">-\n" + "".join("  "+line+"\n" for line in lines)


def yaml_mapping(pairs, sort, wrap):
    rows = sorted(pairs) if sort else pairs
    return "".join(key+": "+yaml_text(scalar(v), 18 if wrap else 80) for key,v in rows) or "{}\n"


def markdown(text, breaks, linkify):
    words = text.split("\n")
    if linkify:
        words = ['<a href="http://'+w+'">'+w+'</a>' if w.startswith("example.") else w
                 for w in words]
    return "<p>" + ("<br>\n" if breaks else "\n").join(words) + "</p>\n"


def query(obj, repeat, dots):
    fields = []
    def flatten(value, path):
        if isinstance(value, list):
            for i, item in enumerate(value):
                flatten(item, path if repeat else path+"["+str(i)+"]")
        elif isinstance(value, dict):
            for k, v in value.items():
                flatten(v, k if not path else path+("."+k if dots else "["+k+"]"))
        else:
            s = "" if value is None else scalar(value)
            fields.append(quote(path,safe="")+"="+quote(s,safe=""))
    flatten(obj, "")
    return "&".join(fields)


def cli(tokens, aliases, dots):
    out = {"_":[]}
    stream = iter(tokens)
    for item in stream:
        if not item.startswith("--"):
            out["_"].append(item)
            continue
        key, sep, raw = item[2:].partition("=")
        value = typed(raw) if sep else typed(next(stream,"true"))
        target = out
        if dots:
            *parents, key = key.split(".")
            for parent in parents:
                target = target.setdefault(parent,{})
        target[key] = value
        if aliases and "-" in key:
            target[re.sub(r"-(.)",lambda m:m[1].upper(),key)] = value
    return out


def version(text, rtl, prerelease):
    # Version groups are small integers, possibly overlapping in a dotted run.
    grammar = r"(\d+(?:\.\d+)*)(-[\w.-]+)?" if prerelease else r"(\d+(?:\.\d+)*)()"
    groups = re.findall(grammar,text)
    if not groups:
        return None
    number, suffix = groups[-1 if rtl else 0]
    parts = number.split(".")
    chunks = (parts[-3:] if rtl else parts[:3])+["0","0"]
    return ".".join(chunks[:3])+suffix


def answer(uid, x, side, drift, original=None):
    a = side == 0
    if uid == "C08":
        return read_csv(x, a, drift)
    if uid == "C09":
        return read_csv(x, drift, a)
    if uid in ("C11","C12"):
        if original is not None:
            # C11 never uses inline nonempty object braces. C12 has no
            # continuation hazards or internal statement separators.
            return re.sub(r";\n$", "\n", original) if drift and uid=="C12" else original
        return format_js(x, a if uid=="C11" else not drift, a if uid=="C12" else not drift)
    if uid == "C15":
        return yaml_mapping(x, a, drift)
    if uid == "C16":
        return yaml_text(x, 18 if a else -1)
    if uid in ("C19","C20"):
        if original is not None:
            if (uid=="C19" and "." in x) or (uid=="C20" and "\n" in x):
                raise ValueError("sibling option may be active")
            return original
        return markdown(x, a if uid=="C19" else drift, a if uid=="C20" else drift)
    if uid in ("C23","C24"):
        return query(x, a if uid=="C23" else drift, a if uid=="C24" else drift)
    if uid in ("C27","C28"):
        return cli(x, a if uid=="C27" else not drift, a if uid=="C28" else not drift)
    if uid in ("C31","C32"):
        return version(x, a if uid=="C31" else drift, a if uid=="C32" else drift)
    raise ValueError("unknown case")
