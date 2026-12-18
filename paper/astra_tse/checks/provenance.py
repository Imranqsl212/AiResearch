"""Reconcile publication metadata, source notes and model manifest snapshots offline."""
from argparse import ArgumentParser
from hashlib import sha256
import json
import re

from ..text.measures import HERE, ROOT, S, load, require
from ..text.references import records

REF = ROOT / "reference"
RAW = ROOT.parent / "astra_next"
TAGS = {
    "release_t": ("Qwen3", "0edcdef34593"),
    "release_m": ("Ministral", "f04aa1c738f6"),
    "release_c": ("Qwen2.5-Coder", "dae161e27b0e"),
    "release_g": ("Granite", "89962fcc7523"),
}


def manifest_rows():
    inventory = load(S)["inventory"]
    rows = []
    for roster, (family, prefix) in TAGS.items():
        content = (REF/"models"/(roster+".json")).read_bytes()
        receipt = json.loads(content)
        digest = sha256(content).hexdigest()
        require(digest.startswith(prefix) and receipt["schemaVersion"] == 2, "manifest prefix")
        by_kind = {x["mediaType"].split(".")[-1]: x for x in receipt["layers"]}
        require(len(receipt["layers"]) == len(by_kind) and
                {"model", "template", "license"} <= by_kind.keys(), "layers")
        for layer in [receipt["config"], *receipt["layers"]]:
            require(re.fullmatch("sha256:[a-f0-9]{64}", layer["digest"]) and
                    type(layer["size"]) is int and layer["size"] > 0, "layer record")
        name = inventory[roster]["profile"]
        model, tag = name.split(":")
        rosters = [k for k in inventory if k.endswith(roster[-2:])]
        require(len(rosters) == (4 if roster[-1] in "tm" else 2), "roster coverage")
        for key in rosters:
            freeze = json.loads((RAW/"binding/runs"/key/"freeze.json").read_bytes())
            require(freeze["model"] == name == inventory[key]["profile"] and
                    freeze["manifest"] == digest == inventory[key]["manifest"], "manifest "+key)
        rows.append(dict(roster=roster, name=name, family=family, digest=digest, prefix=prefix,
            tag_url="https://ollama.com/library/"+name,
            url="https://registry.ollama.ai/v2/library/"+model+"/manifests/"+tag,
            layer=by_kind["model"]["digest"].split(":")[1], size=by_kind["model"]["size"],
            template=by_kind["template"]["digest"].split(":")[1],
            packets=sorted(rosters), received=sum(inventory[k]["responses"] for k in rosters
                                                 if "release" in k)))
    require(len({row["digest"] for row in rows}) == len(rows), "ambiguous model tag")
    return rows


def manifest_report():
    rows = manifest_rows()
    out = ["# Which model files do the logs identify?", "",
        "On 16 December 2026 we fetched the four small public registry manifests. "
        "The SHA-256 of each unmodified response body equals the complete manifest digest "
        "in every corresponding frozen plan. The public model pages also showed the same "
        "12-character prefixes and the Q4_K_M quantization. Each tag is mutable. The full "
        "digest and the included registry response identify the recorded version.", "",
        "| Model | Public Ollama tag | Manifest | Model layer bytes | Release replies |",
        "| --- | --- | --- | ---: | ---: |"]
    details = []
    for item in rows:
        f = item["roster"]+".json"
        out.append(f"| {item['family']} | [`{item['name']}`]({item['tag_url']}) "
                   f"| [`{item['prefix']}`](models/{f}) | {item['size']:,} | {item['received']} |")
        details += ["", "## "+item["family"], "",
                f"Retrieved from the [registry]({item['url']}). "
                f"Applies to {', '.join('`'+key+'`' for key in item['packets'])}.", "",
                "- Manifest SHA-256 `"+item["digest"]+"`",
                "- Model layer SHA-256 `"+item["layer"]+"`",
                "- Template layer SHA-256 `"+item["template"]+"`"]
    out += ["", "The release column excludes development. A manifest for an unstarted run "
            "describes the plan only. The comparison verifies the identity reported in the "
            "records. It cannot prove that a runtime loaded particular bytes or that a "
            "fresh call would return the same string. No weights are distributed or needed "
            "for the comparison.", "",
            "The public Granite manifest includes a model layer field named `from` with "
            "a path under the registry builder's runner account. It is present in the "
            "registry bytes themselves. Keeping this field is necessary to verify the "
            "original SHA-256. The analysis never follows that path.", "",
            "Run `python3.11 -B -S -m paper.astra_tse.checks.provenance` from the package "
            "root. The check uses the included snapshots. To compare against the live "
            "registry, retrieve the indicated manifest as bytes and compare its unmodified "
            "SHA-256. Parsing and reserializing the JSON can change the digest. A later "
            "difference may reflect a moving tag.", *details]
    return "\n".join(out)+"\n"



def bibliographic_fields(refs):
    source = json.loads((REF/"crossref.json").read_bytes())
    records = source["works"]
    require(source["checked"] == "2026-12-16", "metadata snapshot")
    require(records.keys() == {k for k, r in refs.items() if r.get("doi")}, "DOI coverage")
    # The four exceptions concern names on the paper and indexing conventions.
    exceptions = {
        ("alvim2012gain", "M'rio S.", "Alvim"): ["Mário S.", "Alvim"],
        ("cam15", "A.", "Colin Cameron"): ["A. Colin", "Cameron"],
        ("rafi2026order", "Tse-Hsun (Peter)", "Chen"): ["Tse-Hsun", "Chen"],
        ("segura16", "Antonio", "Ruiz-Cortes"): ["Antonio", "Ruiz-Cortés"],
    }
    for k, x in records.items():
        cite = refs[k]
        names = [exceptions.get((k, first, last), [first, last]) for first, last in x["authors"]]
        require(cite["authors"] == names and cite["year"] == x["year"], "attribution "+k)
        require(cite["title"].rstrip(".") == x["title"].rstrip(".") and
                cite["venue"] == x["journal_or_proceedings"] and cite["doi"].casefold() == x["DOI"].casefold(), "DOI "+k)
        require(cite.get("volume") == x.get("volume") and cite.get("number") == x.get("issue"),
                "volume or issue "+k)
        require((cite.get("pages") or cite.get("article")) == (x.get("page") or x.get("article-number")),
                "locator "+k)
    return len(records)


def source_report():
    index = json.loads((HERE/"index.json").read_bytes())
    refs = records()
    notes = json.loads((REF/"readings.json").read_bytes())
    require(refs.keys() == notes.keys() == index["names"].keys(), "missing reading")
    count = bibliographic_fields(refs)
    out = ["# What each reference supports", "",
        "Checked on 16 December 2026. This is a targeted comparison for the article, "
        "without a systematic review or a priority claim. Each entry links to a record "
        "or text, identifies the part used and limits the inference. Numbers follow "
        "the article. The source of every measured count is separate from this guide. "
        "See the [claim register](../text/claims.json) and the [tables](../text/index.json).", "",
        f"Crossref supplied bibliographic metadata for the {count} DOI records. "
        "The [snapshot](crossref.json) retains only citation fields. The check allows "
        "author spellings on the paper for Mário S. Alvim and Antonio Ruiz-Cortés, "
        "the given names A. Colin for Cameron, and omission of the parenthetical "
        "nickname of Tse-Hsun Chen. We ignore title-final periods and DOI case. The journal "
        "locator 112460 is an article number. The [editable bibliography](../text/article.bib) "
        "also includes the conference records, preprints and documentation.", "",
        "The 2026 COLM index labels its listings as pre-proceedings. The PDFs of "
        "FixedBench and The Format Tax identify themselves as conference papers. The "
        "bylines use the PDFs for Mark Müller, Ivan Yee Lee and Loris D’Antoni. "
        "The LibEvoBench project and version 2 report acceptance. The other arXiv "
        "citations without a publication venue identify the versions read. No "
        "review status is inferred from an arXiv record alone."]
    for k, number in sorted(index["names"].items(), key=lambda item: item[1]):
        item = refs[k]
        r = notes[k]
        url = r.get("detail", item["url"])
        require(url.startswith("https://") and r["where"] and r["scope"], "source note "+k)
        if item.get("preprint"):
            require(re.fullmatch(r"[0-9]{4}\.[0-9]{5}v\d+", item["preprint"]) and
                    item["url"].endswith(item["preprint"]), "unversioned preprint")
        call = list(dict.fromkeys(index["references"][k]))
        location = " · ".join(call)
        title = item["title"].rstrip(".")
        name = item.get("org") or item["authors"][0][1]
        label = "Preprint" if item.get("preprint") else item.get("short", "Documentation")
        date = " "+str(item["year"]) if item.get("year") else ""
        main = index["links"][number-1]
        source = f"[{title}]({main})."
        if main != url:
            source += f" [Additional source]({url})."
        out += ["", f"## {number}. {name} · {label}{date}", "",
                source, "", r["where"]+". "+r["scope"], "", "Used in “"+location+"”."]
    return "\n".join(out)+"\n"


def main():
    options = ArgumentParser(description=__doc__)
    options.add_argument("--write", action="store_true")
    args = options.parse_args()
    for name, text in (("MODELS.md", manifest_report()), ("READINGS.md", source_report())):
        path = REF/name
        if args.write:
            path.write_text(text, encoding="utf-8")
        require(path.read_text(encoding="utf-8") == text, "stale "+name)
    print("Matched registry snapshots to all rosters and checked DOI metadata and source coverage.")


if __name__ == "__main__":
    main()
