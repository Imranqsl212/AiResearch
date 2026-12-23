"""Check the frozen files and optionally a directory of recomputed tables."""
from pathlib import Path
import argparse
import hashlib


def sha(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("recomputed",type=Path,nargs="?")
    args=p.parse_args()
    folder=Path(__file__).resolve().parent
    entries={}
    for line in (folder/"SHA256SUMS").read_text().splitlines():
        key,name=line.split("  ",1)
        if Path(name).is_absolute() or ".." in Path(name).parts or name in entries:
            raise ValueError("unexpected inventory entry")
        entries[name]=key
    for name,expected in entries.items():
        path=folder/name
        if path.is_symlink() or sha(path)!=expected:
            raise ValueError("check failed "+name)
    print("Original files verified",len(entries))
    if args.recomputed:
        expected={Path(k).name:v for k,v in entries.items()
                  if k.startswith("results/") and not k.endswith("/audit_commits.csv")}
        actual={x.name:sha(x) for x in args.recomputed.iterdir()
                if x.is_file() and x.name!="audit_commits.csv"}
        if actual!=expected:
            raise ValueError("table mismatch "+str([k for k in sorted(actual.keys()|expected.keys())
                                          if actual.get(k)!=expected.get(k)]))
        print("Tables reproduced",len(expected))


if __name__=="__main__":
    main()
