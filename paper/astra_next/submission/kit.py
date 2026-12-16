"""Export an outcome-free rehearsal from a closed list and test the extracted archive."""
import argparse
from hashlib import sha256
import io
from pathlib import Path, PurePosixPath
import posixpath
import re
import subprocess
import sys
import tempfile
import zipfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
STEM = "paper/astra_next/"
FILES = {
    ".":"__init__.py record.py",
    "registration":"__init__.py README.md DRAW.md ORDER.md test_order.py prior.json decision.py draw.py rehearse.py "
                   "test_decision.py test_draw.py roster.template.csv grades.template.csv",
    "planning":"__init__.py README.md pilot.py power.py tables.py synthetic.md",
    "planning_audit":"__init__.py README.md tables.md verify.py test_finite.py",
    "power_limits":"__init__.py README.md bounds.json controls.py overlap.py bernoulli.py report.py test_limits.py "
                   "sharp.py integer.json geometry.py geometry.json",
    "triple":"README.md verify.py certificate.json",
    "owner_limit":"README.md fourier.md certificate.json verify.py kernels.py curves.py enclose.py",
    "worst_check":"verify.py certificate.json README.md",
    "floor_check":"verify.py records.json README.md",
    "order_check":"verify_slots.py",
}
LINK = re.compile(r"\[([^\]\n]+)\]\(([^()\n]+)\)")


def check(test,why):
    if not test:
        raise ValueError(why)


def source(path):
    p = ROOT/path
    check(p.is_file() and not p.is_symlink() and p.resolve().is_relative_to(ROOT),path)
    return p.read_bytes()


def adapt(name,value,files):
    # Convert only pointers into omitted study materials to plain references.
    parent = posixpath.dirname(name)
    def link(m):
        label,url = m.groups()
        if url.startswith(("https://","#")):
            return m.group()
        destination = posixpath.normpath(posixpath.join(parent,url.split("#")[0]))
        if destination in files:
            return m.group()
        part = destination.removeprefix(STEM)
        check(part in {"transfer/README.md","transfer/plan.py","transfer/score.py","human/README.md",
                       "paper/astra/design/PREREGISTRATION.md","upstream/README.md","planning/test_power.py"},
              "unexpected missing link "+part)
        return label+" (full study, "+part+")"
    if name.endswith("/planning/README.md"):
        a = value.index("## Reproduce the calculations offline")
        b = value.index("## Unit of inference",a)
        value = value[:a]+("## Replay this design\\n\\nFrom the extracted root use "
                           "python3 -I -B -S verify.py --full. "
                           "This design copy omits calibrated results and their readers’ tests.\\n\\n").replace("\\n","\n")+value[b:]
    return LINK.sub(link,value)


def members():
    files = {}
    for section,items in FILES.items():
        for name in items.split():
            path = str(PurePosixPath(section,name))
            files[STEM+path] = source(path)
    files["README.md"] = source("submission/start-registration.md")
    files["verify.py"] = source("submission/verify_registration.py")
    files["commitments.json"] = source("submission/commitments.json")
    files["deviations.csv"] = b"date_utc,issue,affected_units,decision,decision_utc,impact,record_sha256\n"
    for stage in ("blind","audit"):
        files["review/"+stage+".md"] = source("human/"+stage+".md")
        for csv in (ROOT/"human"/"packets"/stage/"r1").glob("*.csv"):
            key = "review/"+stage+csv.name.removeprefix("r1")
            check(key in ("review/blind.csv","review/audit.csv","review/audit-calls.csv"),key)
            files[key] = csv.read_bytes().splitlines()[0]+b"\n"
    check({"review/blind.csv","review/audit.csv","review/audit-calls.csv"}<=files.keys(),"blank review")
    for name,raw in files.items():
        if name.endswith(".md"):
            files[name] = adapt(name,raw.decode(),files).encode()
        check(b"/Users/" not in raw and b"/private/" not in raw,"local path")
    files["SHA256SUMS"] = "".join(sha256(files[k]).hexdigest()+"  "+k+"\n"
                                    for k in sorted(files)).encode("ascii")
    return files


def encode():
    buf = io.BytesIO()
    with zipfile.ZipFile(buf,"w") as archive:
        for name,data in sorted(members().items()):
            record = zipfile.ZipInfo(name,(2026,12,16,0,0,0))
            record.create_system=3
            record.external_attr=0o100644<<16
            archive.writestr(record,data,compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
    return buf.getvalue()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write",action="store_true")
    parser.add_argument("--full",action="store_true")
    opt = parser.parse_args()
    path = HERE/"registration-draft.zip"
    data = encode() if opt.write else path.read_bytes()
    with tempfile.TemporaryDirectory() as tmp,zipfile.ZipFile(io.BytesIO(data)) as z:
        wanted = members()
        check(z.namelist()==sorted(wanted) and z.testzip() is None,"kit members")
        for name,v in wanted.items():
            check(z.read(name)==v and not PurePosixPath(name).is_absolute() and
                  ".." not in PurePosixPath(name).parts and "\\" not in name,name)
        z.extractall(tmp)
        subprocess.run([sys.executable,"-I","-B","-S","verify.py",*(["--full"] if opt.full else [])],
                       cwd=tmp,check=True)
    if opt.write:
        path.write_bytes(data)
    print(path.name,len(wanted),len(data),sha256(data).hexdigest())


if __name__=="__main__":
    main()
