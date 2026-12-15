"""Write only a synthetic draw and a blank grade sheet to a new local directory."""
import argparse
import io
import json
from pathlib import Path

if __package__:
    from . import decision,draw,test_draw
else:
    import decision,draw,test_draw


def build(root):
    tape,frame = test_draw.ENTROPY,test_draw.RAW
    files = draw.draw(frame,tape,2,draw.digest(frame),draw.digest(tape))
    out = io.StringIO(newline="")
    decision.template(decision.roster(files["roster.csv"]),out)
    grades = out.getvalue().encode("ascii")
    roster = draw.digest(files["roster.csv"])
    result = decision.report(files["roster.csv"],grades,2,roster,5000)
    draw.require(result["decision"] is None,"no grades exist")
    root.mkdir(parents=True,exist_ok=False)
    (root/"out").mkdir()
    for filename,data in files.items():
        (root/"out"/filename).write_bytes(data)
    (root/"tape.bin").write_bytes(tape)
    (root/"synthetic.csv").write_bytes(frame)
    (root/"blank.csv").write_bytes(grades)
    return dict(frame_sha256=draw.digest(frame),tape_sha256=draw.digest(tape),
                roster_sha256=roster,simulated=True,owners=2,calls_made=0)


if __name__=="__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("new_directory",type=Path)
    print(json.dumps(build(p.parse_args().new_directory),sort_keys=True,indent=2))
