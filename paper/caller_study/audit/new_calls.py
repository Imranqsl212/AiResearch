"""Produce a code-free packet from the second input panel and verify a returned CSV."""
from argparse import ArgumentParser
import csv
from io import BytesIO,StringIO
import json
from pathlib import Path
from zipfile import ZIP_DEFLATED,ZipFile,ZipInfo
from .check import compare,plan,check_return
from .packet import HERE,BASE
from ..analyze import csv_content
from ..execute import validated_calls
from ..guard import check
from ..transport import sha

TARGET = HERE/"check-new-calls.zip"


def package():
    _,table = validated_calls()
    text = (HERE/"README.ru.md").read_text()
    text = text.replace("## Вход","Это второй набор проверочных входов. Если ранее был получен другой архив, храните результаты раздельно. Номера входов повторяются, сами входы различаются.\n\n## Вход")
    inputs = {"README.ru.md":text.encode(),"frame.json":(BASE/"future/frame.json").read_bytes(),
              "holdout_calls.csv":csv_content(table)}
    inputs["SHA256SUMS"] = "".join(sha(v)+"  "+k+"\n" for k,v in inputs.items()).encode()
    raw = BytesIO()
    with ZipFile(raw,"w") as z:
        for k,v in inputs.items():
            z.writestr(ZipInfo(k),v,compress_type=ZIP_DEFLATED,compresslevel=9)
    with ZipFile(raw) as z:
        check(set(z.namelist())==set(inputs) and z.testzip() is None,"packet")
        new = compare(plan(json.loads(z.read("frame.json"))),
                      csv.DictReader(StringIO(z.read("holdout_calls.csv").decode())))
        check(len(new)==15 and new==compare(plan(json.loads(inputs["frame.json"])),table),
              "receipt conversion")
    return raw.getvalue(),new


if __name__=="__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("--write",action="store_true")
    p.add_argument("--csv",type=Path)
    opts = p.parse_args()
    raw,truth = package()
    if opts.write and not TARGET.exists():
        TARGET.write_bytes(raw)
    check(TARGET.read_bytes()==raw,"changed packet")
    print("Internal consistency only",TARGET.name,sha(raw))
    if opts.csv:
        differences = check_return(opts.csv,truth)
        print("CSV disagreement cells",differences)
        raise SystemExit(bool(differences))
