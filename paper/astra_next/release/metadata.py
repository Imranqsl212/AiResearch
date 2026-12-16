"""Generate local author-side metadata and a reader note for the two review files."""
import argparse
import hashlib
import json
from pathlib import Path
import zipfile


HERE = Path(__file__).resolve().parent
NEXT = HERE.parent
BASE = NEXT.parents[1]
ARTICLE = NEXT / "article"
BUNDLES = NEXT / "output" / "bundles"
CITATION = BASE / "CITATION.cff"
ORDER = (("Imran", "Zakirov"), ("Nuriya", "Iosifova"), ("Anna", "Kramich"))
REPOSITORY = "https://github.com/Imranqsl212/AiResearch"
TOPICS = ("empirical software engineering", "program repair", "code generation",
          "test oracles", "decision theory", "reproducibility")
PREFIX = "paper/astra_next/"


def check(value, message):
    if not value:
        raise ValueError(message)


def info():
    byline = ", ".join(" ".join(pair) for pair in ORDER)
    check((ARTICLE / "authors.txt").read_text().strip() == byline, "byline order")
    blocks = (ARTICLE / "study.md").read_text().split("\n\n")
    check(blocks[0].startswith("# ") and blocks[1].startswith("## ") and
          blocks[2] == byline and blocks[3] == "### Abstract", "named article opening")
    title = blocks[0][2:] + " " + blocks[1][3:]
    blind = (ARTICLE / "blind.md").read_text().split("\n\n")
    check(blind[:2] == blocks[:2] and blind[2] == "Anonymous authors" and
          blind[3:] == blocks[3:], "texts diverge")
    check(100 <= len(blocks[4].split()) <= 200, "abstract length")
    return title, blocks[4]


def citation(title):
    lines = [
        "cff-version: 1.2.0",
        'message: "Cite the research software and accompanying evidence with the exact revision used."',
        "title: " + json.dumps(title),
        "type: software",
        "authors:",
    ]
    for first, last in ORDER:
        lines.extend(["  - family-names: " + last, "    given-names: " + first])
    lines.extend(["repository-code: " + json.dumps(REPOSITORY), "keywords:"])
    lines.extend("  - " + s for s in TOPICS)
    return "\n".join(lines) + "\n"


def draft(title, abstract):
    return {
        "status": "Local draft for a future deposit. No deposit, DOI or publication date.",
        "resourceType": "Research software with accompanying study records",
        "title": title,
        "creators": [{"givenName": g, "familyName": f} for g, f in ORDER],
        "language": "en",
        "subjects": TOPICS,
        "description": abstract,
        "repository": REPOSITORY,
        "repositoryScope": "The repository may contain an earlier revision. Verify the exact archived commit.",
        "rightsReview": "paper/astra_next/distribution/README.md",
        "authorDecisions": [
            "Approve authorship, contributions and correspondence. Supply verified affiliations and identifiers.",
            "Clear the exact files for redistribution, with licenses, third-party notices and permissions.",
            "Select a repository, final version and release date. Archive a clean revision with a signed inventory.",
            "Record only assigned persistent identifiers and confirmed links to the paper and prior versions.",
        ],
    }


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def document(path, text, write):
    blob = text.encode("utf-8")
    if write:
        path.write_bytes(blob)
    check(path.read_bytes() == blob, "metadata differs at " + path.name)


def inspect(role):
    named = role == "authors"
    path = BUNDLES / (role + ".zip")
    with zipfile.ZipFile(path) as z:
        members = z.infolist()
        names = [m.filename for m in members]
        check(names == sorted(set(names)), "archive members")
        check(("CITATION.cff" in names) == named, "unexpected attribution")
        if named:
            check(z.read("CITATION.cff") == CITATION.read_bytes(), "packaged citation")
        check((PREFIX + "output/pdf/study.pdf" in names) == named, "unexpected author copy")
        for file in ("output/pdf/blind.pdf", "output/pdf/supplement.pdf", "article/blind.md",
                     "claims/README.md", "transfer/results.json", "replay.py", "demo/versions.html"):
            check(z.read(PREFIX + file) == (NEXT / file).read_bytes(), "archive is stale at " + file)
        manifest = "".join(sha(z.read(key)) + "  " + key + "\n" for key in names if key != "SHA256SUMS")
        check(z.read("SHA256SUMS") == manifest.encode(), "archive manifest")
    return path.name, len(names), path.stat().st_size, sum(m.file_size for m in members), sha(path.read_bytes())


def note(title):
    rows = [inspect(r) for r in ("anonymous", "authors")]
    check((BUNDLES / "SHA256SUMS").read_text() == "".join(
        r[-1] + "  " + r[0] + "\n" for r in rows), "archive pair")
    inventory = "\n\n".join(
        f"{name}\n{n:,} files, {size:,} bytes compressed, {total:,} bytes expanded\nSHA-256 {h}"
        for name, n, size, total, h in rows)
    return (HERE / "dataset.in").read_text().replace("@title", title).replace("@files", inventory)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="refresh local text files")
    parser.add_argument("--bundles", action="store_true", help="also verify both archives and the reader note")
    args = parser.parse_args()
    title, abstract = info()
    document(CITATION, citation(title), args.write)
    document(HERE / "deposit-draft.json",
             json.dumps(draft(title, abstract), ensure_ascii=False, indent=2) + "\n", args.write)
    if args.bundles:
        document(HERE / "DATASET.txt", note(title), args.write)
    print("Metadata agrees with both manuscripts.", title)


if __name__ == "__main__":
    main()
