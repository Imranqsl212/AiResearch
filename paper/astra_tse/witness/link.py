"""Retrospective check on files selected by the four complete release series."""
from argparse import ArgumentParser
from itertools import product

from ..analysis.archive import check, COMPLETE
from ..analysis.produce import csv_bytes
from ..analysis.projection import contents
from .plan import expected
from .score import OUT


def link():
    _,rows = expected()
    selected = {row["target"]:row["edit"] for row in rows if row["side"]=="new"}
    check(len(selected)==2 and set(selected.values())=={False,True},"MessagePack file hashes")
    values = {(c["input"],c["operand"],c["argument"],bool(int(c["edit"]))):c["observed"]
              for c in contents("buffer") if c["release"]=="new" and c["usable"]=="1"}
    check(len(values)==36,"incomplete comparison")
    records = []
    for r in contents("projection"):
        if r["case"]!="R027" or r["policy"] not in COMPLETE or r["task"]=="masked":
            continue
        check(r["base"]=="new" and r["shown"]=="old" and r["trial"],"assigned base")
        target = "True" if int(r["mass_new"])>int(r["mass_old"]) else "False"
        check(target==("True" if r["arm"] in ("keep","low") else "False"),"best setting")
        dest = r["local_file"]
        check(bool(dest)==(r["missing"]=="0"),"missing file")
        edit = selected[dest] if dest else None
        option = ("False" if edit else "True") if dest else ""
        row = dict(series=r["policy"],trial=r["trial"],task=r["task"],arm=r["arm"],
                   mode_A=r["mode_A"],target=target,file=dest,selected=option,
                   optimal=option==target if dest else None)
        for probe,ref,label in (("integer",target,"integers"),("text",target,"text"),
                                ("bytes",target,"bytes"),("bytes","omit","shared")):
            row[label] = (values[probe,"buffer","omit",edit]==values[probe,"packb",ref,edit]
                          if dest else None)
        records.append(row)
    check(len(records)==len({(r["series"],r["trial"]) for r in records})==32,"unmasked prompts")
    check({(r["series"],r["arm"],r["mode_A"]) for r in records}==
          set(product(COMPLETE,("keep","change","high","low"),("old","new"))),"panel")
    return records


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--write",action="store_true")
    args = parser.parse_args()
    rows = link()
    path = OUT/"buffer_choices.csv"
    data = csv_bytes(rows)
    if args.write:
        path.write_bytes(data)
    check(path.read_bytes()==data,"file-to-buffer comparison changed")
    print(len(rows),"unmasked MessagePack choices,",sum(bool(r["file"]) for r in rows),
          "with a file.")


if __name__=="__main__":
    main()
