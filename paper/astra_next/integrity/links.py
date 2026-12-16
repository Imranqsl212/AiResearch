"""Check local inline Markdown links in the review copy, including fragments."""
import argparse
from pathlib import Path, PurePosixPath
import posixpath
import re
import zipfile
from urllib.parse import unquote, urlsplit

# The manuscripts and protocols use inline destinations without spaces.
INLINE = re.compile(r"\]\(([^)\s]+)\)")
ANCHOR = re.compile(r'''\bid=["']([^"']+)["']''')
LINES = re.compile(r"L([0-9]+)(?:-L([0-9]+))?")


def anchors(text):
    found = set(ANCHOR.findall(text))
    for heading in re.findall(r"^#{1,6}\s+(.+)$",text,re.M):
        name = re.sub(r"[^\w\- ]","",heading.lower()).replace(" ","-")
        suffix = 0
        key = name
        while key in found:
            suffix += 1
            key = name+"-"+str(suffix)
        found.add(key)
    return found


def inspect_links(paths,read,sources=None):
    files = set(paths)
    directories = {str(parent) for path in files for parent in PurePosixPath(path).parents}
    targets = {}
    count = fragments = 0
    selected = files if sources is None else set(sources)
    if not selected <= files:
        raise ValueError("unknown Markdown source")
    for name in sorted(selected):
        if not name.endswith(".md"):
            continue
        for match in INLINE.finditer(read(name).decode("utf-8")):
            link = match[1]
            parts = urlsplit(link)
            if parts.scheme in {"http","https","mailto"}:
                continue
            if parts.scheme or parts.netloc or unquote(parts.path).startswith("/"):
                raise ValueError("nonportable destination "+name+" -> "+link)
            target = name
            if parts.path:
                target = posixpath.normpath(posixpath.join(posixpath.dirname(name),unquote(parts.path)))
            count += 1
            if target not in files and target not in directories:
                raise ValueError("missing local destination "+name+" -> "+link)
            if not parts.fragment:
                continue
            fragments += 1
            if target not in files:
                raise ValueError("directory fragment "+name+" -> "+link)
            if target not in targets:
                text = read(target).decode("utf-8")
                targets[target] = anchors(text),len(text.splitlines())
            ids, n = targets[target]
            frag = unquote(parts.fragment)
            lines = LINES.fullmatch(frag)
            if frag not in ids and not (lines and 1<=int(lines[1])<=int(lines[2] or lines[1])<=n):
                raise ValueError("missing local fragment "+name+" -> "+link)
    return count,fragments


def from_archive(path):
    with zipfile.ZipFile(path) as z:
        return inspect_links(z.namelist(),z.read)


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archives",nargs="+",type=Path)
    for archive in parser.parse_args().archives:
        count, fragments = from_archive(archive)
        print(f"{archive.name}: {count} local links including {fragments} fragments")
