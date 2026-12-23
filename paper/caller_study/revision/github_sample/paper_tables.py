"""Recreate the three expanded manuscript tables from the score summary."""
from pathlib import Path
import argparse
import json
from .report import FRAME, table, num


def format_tables(summary):
    frames=summary["frames"]
    selection=[]
    errors=[]
    outputs=[]
    for key,description in FRAME.items():
        label=f"{description} ({key})"
        x=frames[key]
        flow=x["flow"]
        if not flow["attempted"]:
            selection.append([label,flow["selected"],0,0,"—","—","—"])
            continue
        a=x["A"]
        selection.append([label,flow["selected"],flow["attempted"],flow["scans"],
                          a["with_any"],a["projects"],a["unique"]])
        if not (a["projects"]<=a["with_any"]<=flow["tests"]["nonempty"]<=
                flow["scans"]<=flow["selected"]):
            raise ValueError("inconsistent project counts")
        if (sum(a[s] for s in ("both_right","neither_right","gained","lost"))!=a["unique"]
                or a["improved"]+a["equal"]+a["worse"]!=a["projects"]):
            raise ValueError("inconsistent pair counts")
        errors.append([label,num(a["L_pct"]),num(a["C_pct"]),num(a["adaptive_pct"]),
                       num(a["oracle_pct"]),num(a["mean_reduction_pp"]),a["nonzero"]])
        for subset,name in (("tests","Test"),("other","Other")):
            c=x["C"][subset]
            outputs.append([label,name,c["operations"],c["projects"],f'{c["inputs"]:,}',
                            num(c["old_pct"]),num(c["project_pct"])])
    return (
        table(["Sample","Selected","Tried","Scanned","Any","Eligible","Fixtures"],selection),
        table(["Sample","Legacy","Compact","Local","Minimum","Gain (pp)","Nonzero"],errors),
        table(["Sample","Paths","APIs","Projects","Inputs","Original","Source"],outputs)
    )


def create(source):
    return format_tables(json.loads((source/"summary.json").read_bytes()))


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("results",type=Path)
    print("\n\n".join(create(p.parse_args().results)))
