"""Reproducible ZIP members and manifest checks for the offline companions."""
from hashlib import sha256
from io import BytesIO
from pathlib import Path, PurePosixPath
from zipfile import ZipFile, ZipInfo, ZIP_STORED

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
STUDY = ROOT.parent / "astra_next"
WORKSPACE = ROOT.parents[1]
STAMP = (2026, 12, 16, 0, 0, 0)
MANIFEST = "SHA256SUMS"


def require(value, message):
    if not value:
        raise ValueError(message)


def key(raw):
    return sha256(raw).hexdigest()


def safe(name):
    path = PurePosixPath(name)
    require(str(path) == name and not path.is_absolute() and name not in ("", ".")
            and not set(path.parts) & {".", ".."} and not any(c in name for c in ("\\", ":", "\n", "\r"))
            and all(c.isprintable() for c in name), "invalid member "+repr(name))
    return name


def inventory(files):
    exist = set()
    records = []
    for name, binary in sorted(files.items()):
        require(safe(name).casefold() not in exist, "ambiguous ZIP member "+name)
        exist.add(name.casefold())
        require(isinstance(binary, bytes), "member must be bytes")
        records.append(key(binary)+"  "+name+"\n")
    return "".join(records).encode("utf-8")


def package(files):
    require(MANIFEST not in files and files, "reserved path or empty archive")
    members = {**files, MANIFEST: inventory(files)}
    raw = BytesIO()
    with ZipFile(raw, "w", compression=ZIP_STORED) as target:
        for name, binary in sorted(members.items()):
            element = ZipInfo(safe(name), STAMP)
            element.create_system = 3
            element.external_attr = 0o100644 << 16
            target.writestr(element, binary)
    return raw.getvalue()


def unpack(raw):
    with ZipFile(BytesIO(raw)) as archive:
        listing = archive.infolist()
        names = [entry.filename for entry in listing]
        require(names == sorted(set(names)) and MANIFEST in names, "ZIP roster")
        for entry in listing:
            require(entry.compress_type == ZIP_STORED and entry.date_time == STAMP and
                    entry.external_attr == 0o100644 << 16, "member settings "+entry.filename)
        data = {safe(name): archive.read(name) for name in names}
    manifest = data.pop(MANIFEST)
    require(inventory(data) == manifest, "manifest mismatch")
    return data


def save_or_compare(path, raw, write):
    if write:
        path.parent.mkdir(exist_ok=True, parents=True)
        tmp = path.with_name(path.name+".new")
        tmp.write_bytes(raw)
        tmp.replace(path)
    require(path.read_bytes() == raw, "different archive "+path.name)
    print(path.name, len(raw), "bytes", key(raw))
