"""Build a deterministic, code-free work packet. Does not read submitted reviews."""
import csv
import hashlib
import io
import json
from pathlib import Path
import sys
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

HERE = Path(__file__).resolve().parent
BASE = HERE.parents[1] / "astra_tse"
ARCHIVE = HERE / "check-calculation.zip"


def material():
    files = {"README.ru.md": (HERE/"README.ru.md").read_bytes(),
             "frame.json": (BASE/"future/frame.json").read_bytes(),
             "holdout_calls.csv": (BASE/"results/holdout_calls.csv").read_bytes()}
    inputs = list(csv.DictReader(io.StringIO(files["holdout_calls.csv"].decode())))
    if len(inputs) != 336 or len(json.loads(files["frame.json"])) != 14:
        raise ValueError("unexpected inputs")
    files["SHA256SUMS"] = "".join(f"{hashlib.sha256(b).hexdigest()}  {k}\n" for k,b in files.items()).encode()
    out = io.BytesIO()
    with ZipFile(out,"w") as z:
        for name,b in files.items():
            z.writestr(ZipInfo(name), b, compress_type=ZIP_DEFLATED, compresslevel=9)
    return out.getvalue()


if __name__=="__main__":
    data = material()
    if sys.argv[1:] == ["--write"]:
        ARCHIVE.write_bytes(data)
    if ARCHIVE.read_bytes()!=data:
        raise ValueError("changed review packet")
    print(hashlib.sha256(data).hexdigest(), ARCHIVE.name)
