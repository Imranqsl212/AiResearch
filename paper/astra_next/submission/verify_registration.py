"""Check the extracted independent-registration DRAFT, then run artificial examples."""
import argparse
import hashlib
from pathlib import Path
import subprocess
import sys
import tempfile

BASE = Path(__file__).resolve().parent
STUDY = BASE/"paper"/"astra_next"
REG = STUDY/"registration"


def check(test,why):
    if not test:
        raise ValueError(why)


def summary():
    paths = sorted(p for p in BASE.rglob("*") if p.is_file() and p!=BASE/"SHA256SUMS")
    check(not any(p.is_symlink() for p in BASE.rglob("*")),"link in package")
    digests = [hashlib.sha256(p.read_bytes()).hexdigest()+"  "+p.relative_to(BASE).as_posix()+"\n"
               for p in paths]
    check("".join(digests).encode("ascii")== (BASE/"SHA256SUMS").read_bytes(),"manifest mismatch")
    print(f"Checked {len(paths)} files.")


def run(*args,cwd=BASE,capture=False):
    result = subprocess.run([sys.executable,"-B","-S",*map(str,args)],cwd=cwd,check=True,
                            stdout=subprocess.PIPE if capture else None)
    return result.stdout


def verify(full):
    summary()
    run("-m","unittest","-q","test_decision","test_draw","test_order",cwd=REG)
    run("-m","unittest","-q","paper.astra_next.power_limits.test_limits",
        "paper.astra_next.planning_audit.test_finite")
    run(STUDY/"order_check"/"verify_slots.py")
    run("-m","paper.astra_next.power_limits.geometry")
    run("-m","paper.astra_next.power_limits.sharp")
    run("-m","paper.astra_next.power_limits.report")
    run(STUDY/"planning_audit"/"verify.py","--check")
    for folder,filename in [("floor_check","records.json"),("worst_check","certificate.json"),
                            ("triple","certificate.json"),("owner_limit","certificate.json")]:
        output = run(STUDY/folder/"verify.py",capture=True)
        check(output.replace(b"\r\n",b"\n")== (STUDY/folder/filename).read_bytes(),"numerical certificate")
    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp)/"example"
        run("rehearse.py",out,cwd=REG,capture=True)
        run("draw.py",out/"synthetic.csv","--owners","2","--tape",out/"tape.bin",
            "--frame-sha256","bf14e07a9517c915e657cf2352b85c6a7c2d8759946644c778e346ee8cf1545c",
            "--tape-sha256","325818bdebc07054e1a7e269d3a6cbbe85f4b3910a05440c9cc46c0351cdef03",
            "--check",out/"out",cwd=REG)
    if full:
        run("-m","paper.astra_next.planning.power","--check")
    summary()
    print("Replayed an offline draft with no observed outcomes or external registration.")


if __name__=="__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--full",action="store_true",help="also rerun the long synthetic simulation")
    verify(p.parse_args().full)
