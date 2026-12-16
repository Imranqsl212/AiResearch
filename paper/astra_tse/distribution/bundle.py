"""Assemble standalone research packages from explicit file lists and pinned rosters."""
from argparse import ArgumentParser
import json
from pathlib import Path, PurePosixPath
import posixpath
import re
from urllib.parse import unquote

from .packing import (HERE, ROOT, STUDY, WORKSPACE, MANIFEST, key, package, require,
                      safe, save_or_compare, unpack)
from ..checks.history import paths

NEW = "paper/astra_tse/"
OLD = "paper/astra_next/"
EARLIER = "paper/astra/"
OUTPUT = ROOT/"output"
PUBLIC_FILES = ("article.pdf","review.pdf","supplement.pdf","supplement-review.pdf",
                "headline.zip","study.zip","study-review.zip")
# These unpinned historical guides cross-reference earlier projects outside the package.
# Keep their text and identify each such path explicitly instead of leaving a broken link.
OUTSIDE = {
    OLD+"release_expansion/README.md": {"../migration_scout/README.md","../upstream/README.md"},
    OLD+"release_defaults/DESIGN.md": {"../migration_scout/README.md","../mechanical/README.md"}}
HREF = re.compile(r"(!?\[([^\]\n]+)\])\(([^)\s]+)\)")


def listed(file):
    seen = set()
    for line in (HERE/file).read_text(encoding="utf-8").splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        folder,*names = line.split()
        require(names,"empty line in list")
        for basename in names:
            name = safe(str(PurePosixPath(folder)/basename))
            require(name not in seen,"listed twice "+name)
            seen.add(name)
            yield name


def roster(blind):
    names = {NEW+name for name in listed("contents.txt")}
    names.update(OLD+name for name in listed("earlier.txt"))
    names.update(OLD+name for group in paths().values() for name in group)
    names.update(EARLIER+name for name in ("audit.json","stat.json","lab/pilot.md","lab/results.json"))
    edition = "review" if blind else "article"
    names.update(NEW+"text/"+edition+"."+ext for ext in ("tex","md"))
    names.add(NEW+"output/"+edition+".pdf")
    names.add(NEW+"output/"+("supplement-review.pdf" if blind else "supplement.pdf"))
    return names


def start(meta,blind):
    text = (HERE/"START.md.in").read_text(encoding="utf-8")
    edition = "review" if blind else "article"
    guide = "supplement-review" if blind else "supplement"
    note = ("This copy omits the byline and project URL. The design, date, titles, public "
            "dataset and commit identifiers can still identify related work. It provides no "
            "guarantee of anonymity." if blind else
            "The contributor order follows the software citation record. A file with a byline "
            "is a draft for author review. Approval and publication are separate decisions.")
    values = dict(TITLE=meta["title"],EDITION=note,
                  ARTICLE=f"[Article](paper/astra_tse/output/{edition}.pdf)",
                  GUIDE=f"[Supplement](paper/astra_tse/output/{guide}.pdf)")
    for label,value in values.items():
        text = text.replace("@"+label+"@",value)
    require(not re.search(r"@[A-Z]+@",text),"unresolved cover text")
    return text.encode("utf-8")


def external_paths(name,data):
    seen = set()
    def replace(m):
        target = m[3]
        if target not in OUTSIDE[name]:
            return m[0]
        seen.add(target)
        return m[2]+" (full checkout, "+chr(96)+target+chr(96)+")"
    text = HREF.sub(replace,data.decode("utf-8"))
    require(seen == OUTSIDE[name],"historical pointers "+name)
    return text.encode("utf-8")


def local_links(entries):
    n = 0
    for name,content in entries.items():
        if not name.endswith(".md"):
            continue
        code = False
        for line in content.decode("utf-8").splitlines():
            if line.startswith(("~~~",chr(96)*3)):
                code = not code
                continue
            if code:
                continue
            for match in HREF.finditer(line):
                target = match[3]
                if target.startswith(("https://","http://","mailto:")):
                    continue
                path,_,dest = unquote(target).partition("#")
                full = posixpath.normpath(posixpath.join(posixpath.dirname(name),path)) if path else name
                require(full in entries or full==MANIFEST,(name,"broken link",target))
                if dest and full==NEW+"supplement/guide.md":
                    require((f'id="{dest}"').encode() in entries[full],"supplement anchor "+target)
                n += 1
        require(not code,"open code block "+name)
    return n


def materials(blind):
    files = {}
    for name in sorted(roster(blind)):
        path = WORKSPACE/safe(name)
        require(not path.is_symlink() and path.resolve().is_relative_to(WORKSPACE),
                "path outside checkout")
        files[name] = path.read_bytes()
    meta_id = NEW+"text/metadata.json"
    meta = json.loads(files[meta_id])
    require(meta["authors"] and meta["repository"] and "distributed_edition" not in meta,
            "assemble from the named checkout")
    files["README.md"] = start(meta,blind)
    for name in OUTSIDE:
        files[name] = external_paths(name,files[name])
    if blind:
        notes = NEW+"analysis/decisions.md"
        addr = meta["repository"]+"/tree/"+meta["snapshot"]+"/paper/astra_next"
        label = meta["snapshot"][:8]
        token = f"[{label}]({addr})".encode("utf-8")
        require(files[notes].count(token)==1,"original archive link")
        files[notes] = files[notes].replace(token, label.encode("ascii"))
        meta = dict(meta,authors=[],repository="")
    meta["distributed_edition"] = "review" if blind else "article"
    meta["member_list_sha256"] = key("".join(s+"\n" for s in sorted(files)).encode("utf-8"))
    files[meta_id] = (json.dumps(meta,ensure_ascii=False,indent=2)+"\n").encode()
    return files


def identity_terms(meta):
    people = {p for person in meta["authors"] for p in (person, person.split()[-1])}
    account,project = meta["repository"].rstrip("/").split("/")[-2:]
    return {s.casefold() for s in (*people,account,project)}


# One public registry response contains a model layer path from its build account.
PUBLIC = {NEW+"reference/models/release_g.json":
          "89962fcc75239ac434cdebceb6b7e0669397f92eaef9c487774b718bc36a3e5f"}
HOME = re.compile(r"(?i)/(users|home)/[^/\s]+/|[A-Z]:\\Users\\[^\\]+\\|/private/(tmp|var/folders)/")
CONTACT = re.compile(r"(?<![\w.+-])[\w.+-]{1,64}@[\w-]{1,63}\.[\w.-]{1,192}")
HIDDEN = {".git",".cache","__pycache__",".research-state",".ds_store","__macosx"}


def scan_text(name,text,terms,*,binary=False):
    lowered = text.casefold()
    hits = sorted(token for token in terms if token in lowered)
    require(not hits,(name,"author identifiers",hits))
    if name in PUBLIC:
        require(key(text.encode("utf-8"))==PUBLIC[name],"public registry digest")
        require([m[0] for m in HOME.finditer(text)]==["/Users/runner/"] and "/Users/runner/.ollama/" in text,
                "model metadata exception")
    elif any(prefix in lowered for prefix in ("/users/", "/home/", "/private/", ":\\users\\")):
        require(not HOME.search(text),(name,"workstation path"))
    if not binary and "@" in text:
        require(not CONTACT.search(text),(name,"review contact information"))


def scan(files,terms,depth=0):
    from collections import Counter
    import gzip
    report = Counter()
    require(depth < 3,"unexpected nesting")
    for name,data in files.items():
        require(not set(PurePosixPath(name.lower()).parts) & HIDDEN,(name,"local state"))
        scan_text("member path",name,terms)
        if data.startswith(b"PK\x03\x04"):
            require(name == NEW+"output/headline.zip" and not depth,"unexpected ZIP")
            report["zip"] += 1
            report.update(scan(unpack(data),terms,depth+1))
        elif data.startswith(b"\x1f\x8b"):
            require(name.endswith(".gz"),"compressed file with different suffix")
            scan_text(name,gzip.decompress(data).decode("utf-8"),terms)
            report["gzip"] += 1
        elif data.startswith((b"%PDF", b"\x89PNG\r\n\x1a\n")):
            # The optional media audit renders metadata and extracts printable text as well.
            require(name.endswith((".pdf",".png")),"media extension")
            scan_text(name,data.decode("latin-1"),terms,binary=True)
            report["media"] += 1
        else:
            scan_text(name,data.decode("utf-8"),terms)
            report["plain"] += 1
    return report


def check_shared(a,b):
    """Prohibit differences between editions outside bylines, links and rendered copies."""
    permitted = {"README.md",NEW+"text/metadata.json",NEW+"analysis/decisions.md"}
    require({k for k in a.keys() & b.keys() if a[k]!=b[k]}==permitted,"unexplained content change")
    for group,expected in ((a.keys()-b.keys(),("article","supplement")),
                           (b.keys()-a.keys(),("review","supplement-review"))):
        text,guide = expected
        need = {NEW+"text/"+text+x for x in (".md",".tex")}
        need.update(NEW+"output/"+k+".pdf" for k in (text,guide))
        require(group==need, "unexpected file differences")
    print(len(a.keys() & b.keys())-len(permitted),"byte-identical shared files.")


def export(base, files):
    require(not base.exists(), "choose a new directory for the clean copy")
    base.mkdir(parents=True)
    for name,binary in files.items():
        dest = base/safe(name)
        dest.parent.mkdir(parents=True,exist_ok=True)
        with dest.open("xb") as f:
            f.write(binary)


def main():
    from .packing import inventory
    p = ArgumentParser(description=__doc__)
    p.add_argument("--write",action="store_true")
    p.add_argument("--extract",type=Path,help="create two new directories for independent checks")
    args = p.parse_args()
    editions = [materials(False),materials(True)]
    check_shared(*editions)
    terms = identity_terms(json.loads(editions[0][NEW+"text/metadata.json"]))
    for blind,entries in enumerate(editions):
        name = "study-review" if blind else "study"
        print(name,local_links(entries),"local links,",dict(scan(entries,terms if blind else set())))
        raw = package(entries)
        require(unpack(raw)==entries,"wrong delivery record")
        save_or_compare(OUTPUT/(name+".zip"),raw,args.write)
        if args.extract:
            export(args.extract/name,{**entries,MANIFEST:inventory(entries)})
    # Keep the two archive digests external to their manifests.
    fingerprints = inventory({name:(OUTPUT/name).read_bytes() for name in PUBLIC_FILES})
    save_or_compare(OUTPUT/MANIFEST,fingerprints,args.write)


if __name__=="__main__":
    main()
