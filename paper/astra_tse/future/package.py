"""Build the optional offline pilot kit separately from both evidence archives."""
from argparse import ArgumentParser
from io import BytesIO
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from .schedule import digest, require

HERE = Path(__file__).resolve().parent
NAMES = ("__init__.py","grade.py","inspect_design.py","lab.py","ledger.py","power.py",
         "reader.py","schedule.py","test_pilot.py","frame.json","outcomes.json","design.json",
         "profiles.example.json","README.md","PROTOCOL.md","SCHEMA.md")


def make():
    entries = {"__main__.py":b"from pilot.lab import main\nmain()\n"}
    for name in NAMES:
        entries["pilot/"+name] = (HERE/name).read_bytes()
    entries["SHA256SUMS"] = "".join(digest(data)+"  "+name+"\n" for name,data in sorted(entries.items())).encode()
    buf = BytesIO()
    with ZipFile(buf,"w",compression=ZIP_DEFLATED,compresslevel=9) as z:
        for name,raw in sorted(entries.items()):
            item = ZipInfo(name,date_time=(2026,12,16,0,0,0))
            item.create_system = 3
            item.external_attr = 0o100644<<16
            z.writestr(item,raw,compress_type=ZIP_DEFLATED,compresslevel=9)
    with ZipFile(buf) as z:
        require(z.testzip() is None and len(z.infolist())==len(entries),"invalid pilot archive")
        for name,raw in entries.items():
            require(z.read(name)==raw,"entry mismatch")
    return buf.getvalue()


def main():
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("--write",action="store_true")
    args = cli.parse_args()
    raw = make()
    out = HERE/"caller-pilot.zip"
    if args.write:
        tmp = out.with_suffix(".tmp")
        tmp.write_bytes(raw)
        tmp.replace(out)
    require(out.read_bytes()==raw,"rebuild the instrument")
    print("Checked",out.name,len(raw),digest(raw))


if __name__ == "__main__":
    main()
