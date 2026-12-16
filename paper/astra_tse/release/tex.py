"""Build or check a private working bundle for the two article PDFs."""
from argparse import ArgumentParser
from pathlib import Path
from zipfile import ZipFile

from paper.astra_next.article.bundle import assemble, MANIFEST, EXPECTED
from ..distribution.packing import require, key, safe

EXTRA = Path(__file__).with_name("TEX-EXTRA.sha256")
ADDED = "d75ffbf0218af9df922173bbe3e62297012a262dd523298b4945cfbe6b4cc21c"
FINGERPRINT = "4587ccc091e3e62fe37d6c0ab9c792816ca747394c0b50b16c170f1d40cdfc51"


def pins():
    first = MANIFEST.read_bytes()
    extra = EXTRA.read_bytes()
    require(key(first) == EXPECTED and key(extra) == ADDED, "typesetting manifests")
    require(key(first+extra) == FINGERPRINT, "combined typesetting fingerprint")
    pairs = [line.split("  ",1) for line in (first+extra).decode().splitlines()]
    out = {safe(name):sha for sha,name in pairs}
    require(len(out) == len(pairs) == 403 and all("/" not in p for p in out), "TeX resource names")
    return out


def check(path):
    expected = pins()
    with ZipFile(path) as doc:
        require(len(doc.namelist()) == 404 and set(doc.namelist()) == {*expected,"SHA256SUM"},
                "TeX resource roster")
        require(doc.read("SHA256SUM") == (FINGERPRINT+"\n").encode(), "bundle identifier")
        for name, digest in expected.items():
            require(key(doc.read(name)) == digest, "resource mismatch "+name)
    print("Verified 403 typesetting resources", FINGERPRINT)


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("bundle", type=Path, help="local resource archive")
    parser.add_argument("--resources", type=Path, help="build a new ZIP from a flat Tectonic cache")
    args = parser.parse_args()
    pins()
    if args.resources:
        assemble(args.resources,args.bundle,extra=(EXTRA, ADDED, 1))
    check(args.bundle)


if __name__ == "__main__":
    main()
