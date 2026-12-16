"""Build or check the single-file standard-library reproduction of both letter series."""
from argparse import ArgumentParser

from .packing import HERE, ROOT, STUDY, package, require, save_or_compare, unpack
from ..checks import headline

OUTPUT = ROOT/"output"/"headline.zip"
DOCUMENTS = ("release_expansion/cases.json", "binding/protocol.md", "binding/switch.md")
RAW = ("freeze.json", "plan.jsonl.gz", "events.jsonl.gz", "seal.json")


def members():
    entries = {"__main__.py": (ROOT/"checks"/"headline.py").read_bytes(),
               "README.md": (HERE/"QUICK.md").read_bytes()}
    names = [*DOCUMENTS, *(f"binding/runs/pickrelease_{model}/{suffix}"
                           for model in ("m", "t") for suffix in RAW)]
    for name in names:
        entries["evidence/"+name] = (STUDY/name).read_bytes()
    return entries


def verify(archive):
    data = unpack(archive)
    require(members() == data, "archive differs from source")
    read = lambda name: data["evidence/"+name]
    tables = {k: headline.reconstruct(k, read) for k in headline.PINS}
    require(len({value["sequence"] for value in tables.values()}) == 1, "order differs")
    return tables


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    raw = package(members())
    verify(raw)
    save_or_compare(OUTPUT, raw, args.write)


if __name__ == "__main__":
    main()
