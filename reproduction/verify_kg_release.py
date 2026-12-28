"""Verify the two distinct, UNFILED GitHub plans from a committed local checkout.

macOS only. No external data, services, changes to the OSF draft or output artifacts.
The public replays receive only the six relevant ZIPs and an independent index pin.
A successful run gives no permission to file, collect or start model or project runs.
"""
import argparse
from hashlib import sha256
from io import BytesIO
import json
import os
from pathlib import Path, PurePosixPath
import re
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory, TemporaryFile
from zipfile import ZipFile

sys.path.insert(0, str(Path(__file__).resolve().parent))
from verify_xq6eu_release import ROOT, SUMS, digest, export, git, macos, require
sys.path.pop(0)

PROTOCOL = "paper/caller_study/revision/github_sample/PROTOCOL.md"
HISTORY = "c93cc05e80b1d27d531a5b148c0fff949f3dcbd8"
KG = "OSF-A-v2-KG"
SCOPE = "OSF-A-KG-Scope-PROPOSAL"
PINS = {
    KG: ("b8fa029db6e26819dd671698266e9c95cf61509b5c126f34bcf9cba6455d1ab8",
         "e11c9355297eb0fa20d5dcc8fb79ca86c0dabc01cab53a661bb496491b550585", 52),
    SCOPE: ("c3c628a82b6b68428cb783fbe3a519548f166872fbead3dec64443ad365bc871",
            "26fc3260e8cca4cdeef4ed0f9a0067fb1a710a3f1924f24a8afd3ae0e590ee62", 53)
}
PYTHON = [sys.executable, "-ISB"]
REVIEW = "research_review/v2/"
POWER = "research_review/power/"
PUBLIC_TEST = """
from pathlib import Path
import sys, unittest
path = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(path.parent))
module = __import__(path.stem)
if Path(module.__file__).resolve() != path:
    raise ValueError("wrong public module")
suite = unittest.defaultTestLoader.loadTestsFromModule(module)
run = unittest.TextTestRunner(verbosity=0).run(suite)
if not run.wasSuccessful() or run.skipped or run.testsRun != int(sys.argv[2]):
    raise ValueError("public suite incomplete")
"""


def expected_names(kit):
    require(kit in PINS, "unsupported edition")
    variant = kit == SCOPE
    return {"KGS_V201_Design.zip" if variant else "KG_V201_Design.zip",
            "KG_V202_Sources.zip", "V203_Displays.zip",
            "KGS_V204_Measurement.zip" if variant else "V204_Measurement.zip",
            "KG_V205_Indices.zip", "V206_Analysis.zip"}


def check_tree(root, expected):
    found = {}
    for p in root.rglob("*"):
        require(not p.is_symlink(), "unexpected link")
        if p.is_dir():
            continue
        require(p.is_file(), "non-regular file")
        found[p.relative_to(root).as_posix()] = digest(p)
    require(found == expected, "tree contains extra, missing or altered files")


def directories(work):
    for name in ("temporary", "home", "Проверка KG"):
        (work/name).mkdir()
    folder = work/"Проверка KG"
    # Verify that the original checkout is unavailable inside the subprocess.
    notice = ("import sys,os\ntry: os.stat(sys.argv[1])\n"
              "except PermissionError: pass\nelse: raise ValueError('original readable')\n")
    require((ROOT/SUMS).is_file(), "missing checkout probe")
    macos(work, folder, PYTHON+["-c", notice, str(ROOT/SUMS)])
    return folder


def sources(root, revision):
    """Add the methodological notes and scripts to the XQ6EU evidence subset."""
    entries = export(root, revision)
    listing = git("ls-tree", "-rlz", revision, "--", "author_review", "research_review", PROTOCOL)
    seen = {k.casefold() for k in entries}
    for raw in listing.rstrip(b"\0").split(b"\0"):
        stat, name = raw.decode("ascii").split("\t", 1)
        mode, kind, oid, size = stat.split()
        require(mode == "100644" and kind == "blob" and
                re.fullmatch("[a-f0-9]{40}(?:[a-f0-9]{24})?", oid) and
                size.isdecimal() and int(size) < 2**20 and
                (name == PROTOCOL or re.fullmatch(r"(?:research|author)_review/[a-zA-Z0-9_/.-]+", name))
                and name == PurePosixPath(name).as_posix() and
                all(not x.startswith(".") for x in name.split("/")) and
                name.casefold() not in seen, "unexpected source entry")
        seen.add(name.casefold())
        blob = git("cat-file", "blob", oid)
        require(len(blob) == int(size), "incomplete content")
        dest = root/name
        dest.parent.mkdir(parents=True, exist_ok=True)
        with dest.open("xb") as writer:
            writer.write(blob)
        entries[name] = sha256(blob).hexdigest()
    require(PROTOCOL in entries, "missing historical protocol")
    check_tree(root, entries)
    print(len(entries), "committed inputs, no untracked files or local output tree.", flush=True)
    return entries


def prior_snapshot(work, folder):
    """Give only the full author suite its required immutable Git snapshot.

    prior_inventory.inventory calls ls-tree -rl, so even objects outside its
    text suffixes must be present for size checks. Use a fresh local repo with
    no checkout, remote, link to the original, or unrelated revision history.
    """
    listing = git("ls-tree", "-rltz", HISTORY)
    ids = {HISTORY.encode("ascii"), git("rev-parse", HISTORY+"^{tree}").strip()}
    for row in listing.rstrip(b"\0").split(b"\0"):
        attr, _ = row.split(b"\t", 1)
        _, kind, oid, _ = attr.split()
        require(kind in (b"blob", b"tree") and re.fullmatch(b"[a-f0-9]{40}", oid), "object type")
        ids.add(oid)
    require(len(ids) == 15682, "historical inventory changed")
    require(not (folder/".git").exists(), "must be a fresh temporary folder")
    subprocess.run(["git", "init", "--quiet", "--template=", "--initial-branch=offline"],
                   cwd=folder, check=True)
    # Stream straight to the temporary object store, without an unpacked tree.
    with TemporaryFile(dir=work) as request:
        request.writelines(oid+b"\n" for oid in sorted(ids))
        request.seek(0)
        with subprocess.Popen(["git", "pack-objects", "--stdout", "--window=0", "--threads=1"],
                              cwd=ROOT, stdin=request, stdout=subprocess.PIPE) as sender:
            try:
                subprocess.run(["git", "index-pack", "--stdin"], cwd=folder, stdin=sender.stdout,
                               stdout=subprocess.PIPE, check=True, timeout=180)
                require(sender.wait(timeout=20) == 0, "historical pack failed")
            finally:
                if sender.poll() is None:
                    sender.kill()
    (folder/".git/shallow").write_text(HISTORY+"\n", encoding="ascii")
    contents = macos(work, folder, ["git", "ls-tree", "-rltz", HISTORY], quiet=True)
    require(contents == listing, "historical tree differs")
    print("Author suite only, verified historical objects", len(ids), HISTORY, flush=True)


def attachments(raw, kit):
    """Transfer only the six public files from the pinned local author archive."""
    require(sha256(raw).hexdigest() == PINS[kit][0], "author ZIP differs")
    prefix = kit+"/UPLOAD_ONLY/"
    with ZipFile(BytesIO(raw)) as z:
        require(z.testzip() is None and len(z.namelist()) == len(set(z.namelist())), "author ZIP structure")
        members = {k[len(prefix):]: z.read(k) for k in z.namelist() if k.startswith(prefix)}
        blank = json.loads(z.read(kit+"/approval-blank.json"))["evidence"]
        require(len(blank) == 11 and all(v is None for v in blank.values()), "unverified author decision")
    require(set(members) == expected_names(kit), "attachment inventory")
    return members


def build(work, revision, full):
    folder = directories(work)
    entries = sources(folder, revision)
    if full:
        prior_snapshot(work, folder)
        macos(work, folder, PYTHON+["research_review/verify.py"])
        # Move this temporary author snapshot out of the tree before packaging.
        require(folder.is_relative_to(work) and not work.is_relative_to(ROOT)
                and folder == work/"Проверка KG", "temporary build isolation")
        (folder/".git").rename(work/"finished-snapshot")
    macos(work, folder, PYTHON+["research_review/kg/check_saved_review.py", "--from-source"])
    macos(work, folder, PYTHON+["research_review/kg/build_kg.py", "--out", str(work/KG)])
    macos(work, folder, PYTHON+["research_review/scope_proposal/proposal.py", "--export-parent", str(work)])
    check_tree(folder, entries)
    sets = {k: attachments((work/(k+".zip")).read_bytes(), k) for k in PINS}
    require(len(set(sets[KG].items()) & set(sets[SCOPE].items())) == 4, "expected four common ZIPs")
    return sets


def public_members(archives, kit):
    """Validate the index and *all* files before running any extracted script."""
    require(set(archives) == expected_names(kit), "edition or upload names")
    _, pin, count = PINS[kit]
    members, seen = {}, set()
    for raw in archives.values():
        with ZipFile(BytesIO(raw)) as z:
            for f in z.infolist():
                key = f.filename
                require(key == f.orig_filename and key == PurePosixPath(key).as_posix() and
                        re.fullmatch(r"(?:INDEX\.json|research_review/[A-Za-z0-9_/.-]+)", key) and
                        all(not x.startswith(".") for x in key.split("/")) and
                        key.casefold() not in seen and f.external_attr >> 16 == 0o100644 and
                        f.compress_type == 0 and f.file_size < 500000, "unexpected member")
                seen.add(key.casefold())
                members[key] = z.read(f)
    index = members.pop("INDEX.json")
    checks = {k: sha256(v).hexdigest() for k, v in members.items()}
    require(len(archives) == 6 and len(checks) == count and sha256(index).hexdigest() == pin and
            index == json.dumps(checks, sort_keys=True, separators=(",", ":")).encode(), "public index")
    checks["INDEX.json"] = pin
    return checks


def public_replay(work, kit, data):
    folder = directories(work)
    print("UNFILED, separate public check", kit, PINS[kit][1], flush=True)
    checks = public_members(data, kit)
    with TemporaryDirectory(dir=work) as tmp:
        transport = Path(tmp)
        for name, raw in data.items():
            path = transport/name
            with path.open("xb") as f:
                f.write(raw)
            macos(work, folder, ["/usr/bin/unzip", "-q", str(path)])
        check_tree(folder, checks)
        macos(work, folder, PYTHON+[REVIEW+"check_public.py", str(transport), PINS[kit][1]])
    require(not transport.exists(), "transport retained")
    check_tree(folder, checks)
    macos(work, folder, PYTHON+["-c", PUBLIC_TEST, REVIEW+"test_public.py", "89"])
    if kit == SCOPE:
        macos(work, folder, PYTHON+["-c", PUBLIC_TEST, REVIEW+"test_bindings.py", "5"])
    data = macos(work, folder, PYTHON+[REVIEW+"synthetic.py"], quiet=True)
    require(data == (folder/REVIEW/"SYNTHETIC_DATA.json").read_bytes(), "different synthetic outcomes")
    macos(work, folder, PYTHON+["-c", PUBLIC_TEST, POWER+"test_power.py", "7"])
    macos(work, folder, PYTHON+[POWER+"study.py", "--verify", "--workers", "2"])
    macos(work, folder, PYTHON+[POWER+"enumerate_reference.py"])
    check_tree(folder, checks)
    print(kit, len(checks), "files including index, preserved after synthetic replay.", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--full", action="store_true", help="also run research_review/verify.py in the build")
    args = parser.parse_args()
    require(sys.platform == "darwin" and Path("/usr/bin/sandbox-exec").is_file(),
            "macOS with sandbox-exec required")
    require(sys.implementation.name == "cpython" and sys.version_info[:3] == (3, 11, 18)
            and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
            "use CPython 3.11.18 -ISB")
    require(not any(os.environ.get(k) for k in ("GIT_DIR","GIT_WORK_TREE","GIT_INDEX_FILE",
                "GIT_OBJECT_DIRECTORY","GIT_ALTERNATE_OBJECT_DIRECTORIES","GIT_COMMON_DIR")),
            "run in an ordinary checkout without Git path overrides")
    os.environ.update(GIT_NO_LAZY_FETCH="1", GIT_ALLOW_PROTOCOL="", GIT_NO_REPLACE_OBJECTS="1")
    revision = git("rev-parse", "--verify", "HEAD").decode().strip()
    print("Committed revision", revision, flush=True)
    with TemporaryDirectory(prefix="kg-builder-") as source:
        work = Path(source).resolve()
        reserve = (1024 if args.full else 512)*2**20
        require(not work.is_relative_to(ROOT) and shutil.disk_usage(work).free >= reserve,
                "use a separate temporary directory with space for a disposable build")
        sets = build(work, revision, args.full)
    require(not work.exists(), "build retained")
    for kit, data in sets.items():
        with TemporaryDirectory(prefix="kg-public-") as destination:
            replay = Path(destination).resolve()
            public_replay(replay, kit, data)
        require(not replay.exists(), "replay retained")
    print("Both separate six-ZIP replays verified. Temporary copies removed. No filing or authority.")


if __name__ == "__main__":
    main()
