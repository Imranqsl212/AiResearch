"""Derive the four worked decisions by enumerating the possible outcomes."""
from argparse import ArgumentParser
from fractions import Fraction as F
import json
from pathlib import Path

from ..record import check, dump, ROOT

HERE=Path(__file__).resolve().parent
ACTIONS=("KEEP","SWITCH","ASK")
SCENARIOS=((4,100,45),(6,100,45),(6,100,5),(6,50,45))
TITLE="Should the sorter keep both eights?"


def outcomes(matches,delivery,fee):
    check(type(matches) is int and 0<=matches<=10 and type(delivery) is int and
          0<=delivery<=100 and type(fee) is int and fee>=0,"scenario")
    total=[F(0)]*3
    mass=0
    # Equal prior. Only branches where B was displayed survive.
    for goal in ("A","B"):
        for i in range(10):
            if (i<matches)!=(goal=="B"):
                continue
            for timely in (False,True):
                for works in (False,True):
                    w=F(4 if timely else 1,50)*F(delivery if works else 100-delivery,100)
                    mass+=w
                    switch="B" if works else None
                    answers=("A",switch,switch if timely and goal=="B" else "A")
                    for j,answer in enumerate(answers):
                        total[j]+=w*(100*(answer!=goal)+fee*(j==2))
    check(mass==1,"posterior mass")
    return tuple(total)


def data():
    rows=[]
    for m,d,c in SCENARIOS:
        costs=outcomes(m,d,c)
        check(all(x.denominator==1 for x in costs) and costs.count(min(costs))==1,"worked cases")
        rows.append([f"{m}/10",f"{d}%",str(c),*map(str,costs),ACTIONS[costs.index(min(costs))]])
    transfer=json.loads((ROOT/"transfer/results.json").read_bytes())["by_profile"]
    hit=[]
    for k in ("t","g"):
        row=[]
        for mode in ("one","edit"):
            x=transfer[k]["interfaces"][mode]["guarded"]["confirmed"]
            check(x["rows"]==80 and x["faulty_mass"]==400 and x["repaired_mass"]%10==0,
                  "change orders")
            row.append(x["repaired_mass"]//10)
        hit.append(row)
    check(hit==[[22,0],[9,0]],"request transfer")
    return dict(
        title=TITLE,
        opening="Your sorter keeps repeated values. A log shows only one copy of 8. Is the missing copy a defect, or did the customer ask for a unique index?",
        example=[["Input","Installed sorter","Logged output"],
                 ["[8, −2, 8]","[−2, 8, 8]","[−2, 8]"]],
        authority="Who chose the program that ran?",
        source="A client can specify the expected output. Here the runner only reports what it executed. Find out how it picked the program before treating that output as a test.",
        history="Each of ten cards tells the runner to follow the request (a match) or run the other program. The log covers all ten. Today it draws one uniformly. If both requests are equally likely and the installed code gives no clue, six matches mean a 60% chance the client wants the index.",
        question="Which action has the lowest expected cost?",
        assumptions="Keep the sorter, switch to the index, or ask. A wrong result costs 100 points. Pay the fee whenever you ask. The client replies correctly before the deadline in 80% of cases. On timeout, keep the sorter. A failed edit breaks both behaviors.",
        header=["Matches","Edit works","Fee","Keep","Switch","Ask","Best action"],
        rows=rows,
        example_cost="In the third row, pay 5 to ask. A timeout costs another 100 only when the client needs the index. The expected cost is 5 + 0.20 × 0.60 × 100 = 17. In the final row a switch succeeds only half the time, so keeping the sorter is safer.",
        lesson="What to check before merging",
        action="Ask what should happen on [8, 8]. Pass the answer to the editor and turn it into a test. Check the delivered file. Count repairs and damage to working code separately.",
        measured=(f"In a ten-project Python pilot, simulated clients requested a change in 40 cases per model. "
                  f"Qwen3 selected the requested mode in {hit[0][0]} cases and Granite in {hit[1][0]}. Asked to replace the function, "
                  "neither delivered a single repair. The sorter costs above are illustrative."),
        sources="Try demo/index.html to vary the costs. See Table 6 in the paper for the Python pilot."
    )


def markdown(d):
    def table(rows):
        header,*body=rows
        return "\n".join("| "+" | ".join(row)+" |" for row in (header,["---"]*len(header),*body))
    return "\n\n".join(["# "+d["title"],d["opening"],table(d["example"]),
        "## "+d["authority"],d["source"],d["history"],"## "+d["question"],d["assumptions"],
        table([d["header"],*d["rows"]]),d["example_cost"],"## "+d["lesson"],d["action"],
        d["measured"],d["sources"].replace("demo/index.html","[the demo](../demo/index.html)")
        .replace("Table 6 in the paper","[Table 6 in the paper](../output/pdf/blind.pdf)")])+"\n"


def verify(write=False):
    d=data()
    for name,raw in (("values.json",dump(d)+"\n"),("developer.md",markdown(d))):
        path=HERE/name
        if write:
            path.write_bytes(raw.encode())
        check(path.read_bytes()==raw.encode(),"developer note drift "+name)
    return d


if __name__=="__main__":
    p=ArgumentParser(description=__doc__)
    p.add_argument("--write",action="store_true")
    print(verify(p.parse_args().write)["rows"])
