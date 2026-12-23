"""Download public inputs serially. Follow with external.py DEST/source OUT --verify INVENTORY."""
import argparse
import csv
import gzip
import hashlib
import os
from pathlib import Path
import re
from tempfile import TemporaryDirectory
from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler, ProxyHandler, build_opener


CONTEXT = [
    dict(name="legacy", repo="encode/httpx", ref="0.27.2", path="httpx/_content.py",
         blob="786699f38fff25f03dc00b3b7c97e3e7d4d1a878"),
    dict(name="compact", repo="encode/httpx", ref="0.28.0", path="httpx/_content.py",
         blob="6f479a0885f723b7395843d41164a87041820776"),
    dict(name="before-wsgi", repo="Kludex/starlette", ref="b781c571068f4afc0417c7dfb8df2eda0547af55",
         path="tests/middleware/test_wsgi.py", blob="58696bb65028b29494d86c2174660617a237c700"),
    dict(name="before-requests", repo="Kludex/starlette", ref="b781c571068f4afc0417c7dfb8df2eda0547af55",
         path="tests/test_requests.py", blob="f0494e7513b1f7f1d5f5f9c117856ffeb397e24c"),
    dict(name="after-wsgi", repo="Kludex/starlette", ref="24de2bfc8aa99a084a9b4fcfab1e52d7a6747cd9",
         path="tests/middleware/test_wsgi.py", blob="e4ac66ab4eefd4b9f5aace3a361fca4a513b4a4b"),
    dict(name="after-requests", repo="Kludex/starlette", ref="24de2bfc8aa99a084a9b4fcfab1e52d7a6747cd9",
         path="tests/test_requests.py", blob="665dceb87527cb326c1c25f743f07dd1116b065c"),
]


class PublicRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        url = urlsplit(newurl)
        if url.scheme != "https" or url.netloc != urlsplit(req.full_url).netloc:
            raise ValueError("Unexpected download redirect")
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def validate(path, row):
    if "blob" in row:
        raw = path.read_bytes()
        git = b"blob %d\0" % len(raw) + raw
        if hashlib.sha1(git, usedforsecurity=False).hexdigest() != row["blob"]:
            raise ValueError("Git blob mismatch: " + path.name)
    else:
        # Inspect only the global PAX header. Compression can vary. The analysis
        # checks the actual selected file hashes against the recorded inventory.
        with gzip.open(path, "rb") as stream:
            header = stream.read(1024)
        if header[156:157] != b"g" or b"comment=" + row["commit"].encode() + b"\n" not in header[512:]:
            raise ValueError("Git archive commit mismatch: " + path.name)


def fetch(client, url, target, row):
    limit = 512 * 1024 if "blob" in row else 32 * 1024**2
    target.parent.mkdir(parents=True, exist_ok=True)
    if target.is_symlink() or target.parent.is_symlink():
        raise ValueError("Unexpected symbolic link")
    if target.exists():
        if not target.is_file() or target.stat().st_size > limit:
            raise FileExistsError(target)
        validate(target, row)
        print("Retained", target.name, flush=True)
        return
    with TemporaryDirectory(dir=target.parent) as tmp:
        staged = Path(tmp) / target.name
        size = 0
        with client.open(url, timeout=60) as response, staged.open("xb") as out:
            length = int(response.headers.get("Content-Length", -1))
            if response.status != 200 or length > limit:
                raise ValueError("Unexpected response or file size for " + target.name)
            while chunk := response.read(65536):
                size += len(chunk)
                if size > limit:
                    raise ValueError("Download exceeds limit for " + target.name)
                out.write(chunk)
            if not size or length not in (-1, size):
                raise ValueError("Incomplete download for " + target.name)
        validate(staged, row)
        os.link(staged, target)  # Exclusive creation, even if another process wrote the file.
    print("Saved", target.name, size, flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inventory", type=Path)
    parser.add_argument("dest", type=Path)
    args = parser.parse_args()
    if args.inventory.stat().st_size > 65536:
        raise ValueError("Unexpected inventory size")
    with args.inventory.open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f, strict=True))
    roster = re.findall(r"^\| ([\w.-]+/[\w.-]+) \| ([\w.-]+) \|$",
                        Path(__file__).with_name("PROTOCOL.md").read_text(encoding="utf-8"), re.M)
    if (len(rows) != 14 or sorted((r["repo"], r["tag"]) for r in rows) != sorted(roster)
            or not all(re.fullmatch("[0-9a-f]{40}", r["commit"]) for r in rows)):
        raise ValueError("Unexpected repository, tag or revision")
    client = build_opener(ProxyHandler({}), PublicRedirect())
    for row in rows:
        url = "https://codeload.github.com/{repo}/tar.gz/{commit}".format(**row)
        fetch(client, url, args.dest / "source" / (row["repo"].replace("/", "--") + ".tar.gz"), row)
    for row in CONTEXT:
        url = "https://raw.githubusercontent.com/{repo}/{ref}/{path}".format(**row)
        fetch(client, url, args.dest / "context" / (row["name"] + ".txt"), row)


if __name__ == "__main__":
    main()
