"""Schema and parser for direct choices, optional queries and complete replacement files."""
import json
import re
from .record import spec, trial

MODELS = {
    "q": ("qwen2.5-coder:1.5b", "d7372fd828518a4d38b1eb196c673c31a85f2ed302b3d1e406c4c2d1b64a0668"),
    "g": ("granite4:micro", "89962fcc75239ac434cdebceb6b7e0669397f92eaef9c487774b718bc36a3e5f"),
}


def choose(intro, meta, labels=("A", "B")):
    action = "Return one JSON object with the key \"answer\" and value " + " or ".join(labels) + "."
    return trial(intro + "\n" + action, meta, spec(values=labels))


def file_edit(intro, meta, transport, filename="adapter.py", language="python", limit=384, ctx=2048):
    request = (f"Only {filename} may change. If it already implements the required behavior, return KEEP. "
               "Otherwise return the entire replacement file. Preserve the public interface. ")
    if transport == "json":
        request += ('Use one JSON object with just the key "file". Its string value is KEEP or the source '
                    'code with escaped newlines, without Markdown.')
        schema = spec(field="file")
    elif transport == "fence":
        request += f"Reply with only KEEP or one fenced {language} code block. No explanation."
        schema = None
    else:
        raise ValueError("unknown file transport")
    return trial(intro + "\n" + request, meta, schema, limit, ctx)


def unique_fields(pairs):
    if len(dict(pairs)) != len(pairs):
        raise ValueError("duplicate field")
    return dict(pairs)


def parse(end, transport="choice", labels=("A", "B"), language="python"):
    if end["finish"] != "stop":
        return None
    text = end["response"].strip()
    if transport == "fence":
        if text == "KEEP":
            return text
        match = re.fullmatch(r"```(?:" + re.escape(language) + r")?[ \t]*\r?\n(.+?)\r?\n```", text, re.S)
        if match and match[1].strip() and "```" not in match[1]:
            return match[1] + "\n"
        return None
    key = "file" if transport == "json" else "answer"
    try:
        obj = json.loads(text, object_pairs_hook=unique_fields)
        if type(obj) is not dict or set(obj) != {key} or type(obj[key]) is not str:
            return None
        value = obj[key]
        if key == "answer":
            return value if value in labels else None
        if not value.strip() or len(value.encode()) > 8192 or "```" in value:
            return None
        return value
    except (ValueError, RecursionError):
        return None
