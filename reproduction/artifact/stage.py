"""Stage the pinned XQ6EU author-review assets locally. No network or Git writes."""

import argparse
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from verify_xq6eu_release import ARCHIVE, DIR, ROOT, SUMS, digest, export, require

REVISION = "03adc1b70e659af8d021fbc867b15e65f39dd5f8"
CATALOG = "2b6bf8509ac012a56ae27af4f11f11c8d1471e4a99cf4b6834ca22ca3159e898"
RECEIPT = "54ca9d8b37cc863d3dcc33bf80a5d3e55ef3df9ab6c2b9dd08c79e55267de0fa"
OUTPUT = Path(DIR) / "output"
PDFS = ("manuscript.pdf", "appendix.pdf")
LOCAL = ROOT / OUTPUT / "review" / ARCHIVE


def verify(folder, pins):
    require(folder.is_dir() and not folder.is_symlink(), "invalid release folder")
    require({p.name for p in folder.iterdir()} == set(pins), "unexpected asset list")
    for name, expected in pins.items():
        path = folder / name
        require(path.is_file() and not path.is_symlink() and digest(path) == expected,
                "changed or linked asset " + name)


def stage(rebuild):
    receipt = HERE / "SHA256SUMS"
    require(not receipt.is_symlink() and digest(receipt) == RECEIPT, "release checksums changed")
    pins = {name: h for h, name in (row.split("  ") for row in receipt.read_text("ascii").splitlines())}
    require(set(pins) == {ARCHIVE, *PDFS}, "unexpected release checksums")
    pins[receipt.name] = RECEIPT
    dest = HERE / "dist"
    with TemporaryDirectory(dir=HERE, prefix="stage-") as tmp:
        tree = Path(tmp) / "tree"
        tree.mkdir()
        entries = export(tree, REVISION)
        require(len(entries) == 466 and entries[SUMS] == CATALOG, "unexpected paper inventory")
        archive = LOCAL
        if rebuild or not LOCAL.exists():
            subprocess.run([sys.executable, "-ISB", DIR + "/bundle.py", "--pack"],
                           cwd=tree, check=True)
            archive = tree / OUTPUT / "review" / ARCHIVE
        require(not archive.is_symlink() and digest(archive) == pins[ARCHIVE], "ZIP differs")
        with ZipFile(archive) as z:
            for name in PDFS:
                rel = OUTPUT / "pdf" / name
                require(entries[rel.as_posix()] == pins[name] and
                        z.read(archive.stem + "/" + rel.as_posix()) == (tree / rel).read_bytes(),
                        "PDF differs from committed copy " + name)
        if not dest.exists() and not dest.is_symlink():
            package = Path(tmp) / "assets"
            package.mkdir()
            for name in PDFS:
                (tree / OUTPUT / "pdf" / name).rename(package / name)
            if archive != LOCAL:
                archive.rename(package / ARCHIVE)
            elif sys.platform == "darwin":
                # Prefer a copy-on-write APFS clone. No shared writable hard links.
                subprocess.run(["/bin/cp", "-c", str(archive), str(package / ARCHIVE)], check=True)
            else:
                shutil.copyfile(archive, package / ARCHIVE)
            shutil.copyfile(receipt, package / receipt.name)
            verify(package, pins)
            package.rename(dest)
        verify(dest, pins)
    print("Verified four local assets in", dest, "against", REVISION)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rebuild", action="store_true", help="also rebuild the ZIP from Git")
    stage(parser.parse_args().rebuild)
