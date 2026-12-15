"""Offline reader with links from semantic display IDs to evidence records."""
from html import escape
from pathlib import Path, PurePosixPath
from urllib.parse import quote
import re
from ..record import check

HERE = Path(__file__).resolve().parent


def category(row):
    return {"bounds": "bound"}.get(row["kind"], row["kind"])


def display_map(order):
    return {key: label.title()+" "+str(i)
            for label, keys in order.items() if label in ("table", "figure")
            for i, key in enumerate(keys, 1)}


def links(row):
    for source in row["evidence"]:
        path = PurePosixPath(source["output"])
        check(path.parts[:2] in (("paper","astra_next"),("paper","astra"))
              and ".." not in path.parts, "unexpected claim link")
        link = "../../" + quote("/".join(path.parts[1:]))
        short = "/".join(path.parts[2:]) if path.parts[1]=="astra_next" else "/".join(path.parts[1:])
        digest = source["sha256"]
        check(re.fullmatch("[a-f0-9]{64}", digest), "bad claim hash")
        yield (f'<li><a href="{link}">{escape(short)}</a>'
               f'<code class="path">{escape(source["key"])}</code>'
               f'<details class="digest"><summary>SHA-256 · {digest[:12]}</summary>'
               f'<code>{digest}</code></details></li>')


def entry(row, displays, number):
    name = row["id"]
    check(name.isidentifier(), "invalid id")
    kinds = category(row)
    refs = row["display"]
    tags = "".join(f'<span>{escape(displays[k])}</span>' for k in refs)
    return f"""<details class="record" id="claim-{name}" data-kind="{escape(kinds)}" data-displays="{escape(" ".join(refs))}">
<summary><span class="heading">
<span class="index">{number:02d}</span>
<span><span class="tags"><strong>{escape(kinds.title())}</strong>{tags}</span>
<span class="sentence">{escape(row["claim"])}</span>
<span class="unit"><b>{row["denominator"]:,}</b> {escape(row["unit"])}</span></span>
<span class="sign" aria-hidden="true"></span>
</span></summary>
<div class="inside">
<div class="facts">
<div><h2>Sample</h2><p>{escape(row["sample"])}</p></div>
<div><h2>What this covers</h2><p>{escape(row["scope"])}</p></div>
</div>
<div class="runner"><h2>Check from the study root</h2>
<code>{escape(row["command"])}</code>
<button type="button">Select command</button></div>
<div class="source"><div class="row"><h2>Source files and JSON keys</h2><a href="#claim-{name}">#{name}</a></div>
<ul>{"".join(links(row))}</ul></div>
</div></details>"""


def reader(rows, order):
    labels = display_map(order)
    def options(items):
        return "\n".join(f'<option value="{escape(k)}">{escape(v)}</option>' for k,v in items)
    keys = sorted({category(x) for x in rows.values()})
    first = ["main_edit", "producer_rematch", "raw_policy", "map_changes",
             "third_release", "four_reads", "outside_pair"]
    names = [k for k in first if k in rows] + [k for k in rows if k not in first]
    check(set(names)==set(rows) and len(names)==len(rows), "reader order")
    template = (HERE / "browser.in").read_text()
    replacements = {
        "@COUNT": str(len(rows)),
        "@TYPES": options((k,k.title()) for k in keys),
        "@DISPLAYS": options(labels.items()),
        "@ROWS": "\n".join(entry(rows[k], labels, i) for i,k in enumerate(names,1)),
    }
    for marker, replacement in replacements.items():
        check(template.count(marker)==1,"reader template "+marker)
        template = template.replace(marker,replacement)
    return template
