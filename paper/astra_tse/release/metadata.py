"""Build a citation, future deposit draft and study reader from verified local files."""
from argparse import ArgumentParser
from io import BytesIO
import json
import re
from zipfile import ZipFile

from ..distribution.packing import WORKSPACE, key, require, save_or_compare, unpack
from .source import HERE, ROOT, TEXT, OUTPUT


def details():
    meta = json.loads((TEXT/"metadata.json").read_bytes())
    authors = []
    for full in meta["authors"]:
        first, last = full.rsplit(" ",1)
        authors.append(dict(givenName=first, familyName=last))
    # Preserve the earlier project's metadata. Use only its existing names and order.
    previous = (WORKSPACE/"CITATION.cff").read_text(encoding="utf-8")
    order = re.findall(r"^  - family-names: ([^\n]+)\n    given-names: ([^\n]+)$",
                       previous, re.M)
    require(order == [(x["familyName"], x["givenName"]) for x in authors] and len(order)==3,
            "check author record against the earlier citation")
    md = (TEXT/"article.md").read_text(encoding="utf-8").split("\n\n")
    require(md[:3] == ["# "+meta["title"], ", ".join(meta["authors"]), "## Abstract"],
            "named edition does not match")
    require(100 <= len(md[3].split()) <= 200, "abstract length")
    return meta, authors, md[3]


def audit_numbers(abstract, letter, decision, journal, note, claims):
    """Read whole counts at the named endpoints. A zero can also be the suffix of 50."""
    def check(text, pattern, *keys):
        hits = re.findall(pattern, " ".join(text.split()))
        expected = tuple(str(claims[name][field]) for name, field in keys)
        require(hits == [expected], "check numeric statement for "+str(keys))
    def both(a,b):
        return ((a,"value"),(a,"denominator"),(b,"value"),(b,"denominator"))
    count = r"(?<![\w.])(\d+)(?!\w|\.\d)"
    tally = count+" of "+count
    fraction = count+"/"+count
    for text in (abstract, letter):
        check(text,r"followed all four (?:explicit )?orders at "+tally+
              " installations and made all four optimal inferences at "+tally,*both("q_pass","h_pass"))
    check(abstract,"it chose A on "+tally+" orders and "+tally+" inferences",*both("ba_order","ba_evidence"))
    check(abstract,"Across "+count+" opposing inference pairs, it reversed correctly in "+count+
          ", reversed incorrectly in "+count+" and repeated its answer in "+count,
          ("h_equal","denominator"),("h_both","value"),("h_wrong","value"),("h_equal","value"))
    check(letter,"repeated its answer in "+tally+" opposing pairs",
          ("h_equal","value"),("h_equal","denominator"))
    for text in (abstract,letter):
        check(text,tally+r" (?:comparisons|combinations of input and migration direction)",
              ("new_quarter","value"),("new_quarter","denominator"))
    check(decision,"At "+fraction+" sites all four orders succeed, versus "+fraction+
          " for inference",*both("q_pass","h_pass"))
    check(decision,"a gain in "+count+" comparisons against the mask and a loss in "+count,
          ("mask_gain","value"),("mask_loss","value"))
    check(decision,tally+r" sites\]\(\.\./results/replacements\.csv\) missed one inference",
          ("one_miss","value"),("one_miss","denominator"))
    check(decision,"Matching "+count+" complete sites would require changing at least "+count+
          " of the "+count+" visible replies",("q_pass","value"),
          ("to_match","value"),("to_match","denominator"))
    check(note,"all four explicit orders at "+fraction+
          " installations and all four optimal inferences at "+fraction,*both("q_pass","h_pass"))
    words = re.findall(count+"-word abstract",journal)
    require(words == [str(len(abstract.split()))],"journal checklist abstract count")


def cff(meta, authors):
    quote = json.dumps
    lines = ["cff-version: 1.2.0",
             'message: "Cite this study software and its evidence with the exact revision used."',
             "title: "+quote(meta["title"]), "type: software", "authors:"]
    for person in authors:
        lines.append("  - family-names: "+quote(person["familyName"]))
        lines.append("    given-names: "+quote(person["givenName"]))
    lines += ["repository-code: "+quote(meta["repository"]), "keywords:"]
    lines += ["  - "+quote(word) for word in meta["keywords"]]
    return ("\n".join(lines)+"\n").encode()


def describe(filename):
    raw = (OUTPUT/filename).read_bytes()
    files = unpack(raw)
    with ZipFile(BytesIO(raw)) as doc:
        listing = doc.infolist()
        expanded = sum(row.file_size for row in listing)
    require(len(listing) == len(files)+1, "expected one manifest")
    require(files["paper/astra_tse/output/article.pdf"] == (OUTPUT/"article.pdf").read_bytes(),
            "wrong paper")
    require(files["paper/astra_tse/output/supplement.pdf"] == (OUTPUT/"supplement.pdf").read_bytes(),
            "wrong supplement")
    require(files["paper/astra_tse/text/article.md"] == (TEXT/"article.md").read_bytes(),
            "wrong manuscript")
    require(not any(part in f for f in files for part in (
            "/author/", "/review/internal/", "/review/verification/", "/astra_tse/human/",
            "/astra_tse/future/", "/astra_tse/planning/")),
            "author notes or future study files entered the archive")
    sha = key(raw)
    sums = (OUTPUT/"SHA256SUMS").read_text(encoding="utf-8").splitlines()
    require(sha+"  "+filename in sums, "wrong external digest")
    attrs = dict(filename=filename, bytes=len(raw), members=len(listing),
                 expandedBytes=expanded, sha256=sha)
    replacements = {"BYTES": str(len(raw)), "MEMBERS": str(len(listing)),
                    "MB": f"{len(raw)/1_000_000:.3f}", "EXPANDED": f"{expanded/1_000_000:.3f}",
                    "DIGEST": sha}
    note = (HERE/"DATASET.in").read_text(encoding="utf-8")
    for name, text in replacements.items():
        slot = "@"+name+"@"
        require(note.count(slot) == 1, "template slot "+name)
        note = note.replace(slot,text)
    require("@" not in note and "Pending author confirmation" in note, "dataset note")
    return attrs, note.encode()


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    meta, authors, abstract = details()
    archive, note = describe("study.zip")
    author = ROOT/"author"
    audit_numbers(abstract, (author/"COVER-LETTER.md").read_text(encoding="utf-8"),
                  (author/"DECISION.md").read_text(encoding="utf-8"),
                  (author/"JOURNALS.md").read_text(encoding="utf-8"), note.decode("utf-8"),
                  json.loads((TEXT/"claims.json").read_bytes()))
    draft = dict(status="Local metadata proposal. No deposit or DOI. Confirm reuse terms before upload.",
                 resourceType="Research software and accompanying study records",
                 title=meta["title"], creators=authors, language="en", subjects=meta["keywords"],
                 description=abstract, repository=meta["repository"],
                 scope="The public repository may describe an earlier edition. Supply the exact deposited revision.",
                 relatedEarlierCommit=meta["snapshot"], file=archive,
                 authorReview="../author/CONFIRMATIONS.md", rightsInventory="RIGHTS.md")
    deposit = (json.dumps(draft, indent=2,ensure_ascii=False)+"\n").encode()
    for path, data in ((ROOT/"CITATION.cff",cff(meta,authors)), (HERE/"DATASET.txt",note),
                       (HERE/"deposit-draft.json",deposit)):
        save_or_compare(path,data,args.write)


if __name__ == "__main__":
    main()
