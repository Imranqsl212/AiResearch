"""Assemble a private offline Tectonic cache from already available public resources."""
import argparse
from pathlib import Path
import zipfile

from ..record import check,digest

BUNDLE = "6ffe055852f8faf66c0acbe1a7fb27f87b869a90bad1204f3bf4d9683f597c7c"
MANIFEST = Path(__file__).with_name("TEX-FILES.sha256")
EXPECTED = "32712e0921e70f8b90c09d7a042cb1d530d126e92fc7dfd00e48577d687095fe"


def assemble(folder,target):
    check(digest(MANIFEST.read_bytes())==EXPECTED,"changed resource list")
    pinned = {}
    for row in MANIFEST.read_text().splitlines():
        sha,name = row.split("  ")
        check(Path(name).name==name and name not in pinned,"invalid TeX resource")
        p = (folder/name).resolve()
        check(p.is_relative_to(folder.resolve()) and p.is_file(),"missing resource "+name)
        data = p.read_bytes()
        check(digest(data)==sha,"resource version changed "+name)
        pinned[name] = data
    check(len(pinned)==400,"resource count")
    with zipfile.ZipFile(target,"x") as z:
        for name,data in pinned.items():
            z.writestr(zipfile.ZipInfo(name),data)
        z.writestr(zipfile.ZipInfo("SHA256SUM"),(EXPECTED+"\n").encode())
    print(len(pinned),"pinned resources. Private working cache only.")


if __name__=="__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("resources",type=Path,help="Flat cache directory for bundle "+BUNDLE)
    p.add_argument("destination",type=Path,help="New zip file outside the package")
    args = p.parse_args()
    assemble(args.resources,args.destination)
