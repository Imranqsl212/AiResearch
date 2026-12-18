"""Build two blank reading packets or compare separately returned CSVs. No transport."""
from argparse import ArgumentParser
from collections import Counter
import csv
from io import StringIO
import json
from pathlib import Path
from tokenize import generate_tokens

from ..distribution.packing import ROOT, STUDY, key, package, require, unpack

HERE = Path(__file__).resolve().parent
SEED = "default-review/v1/2026-12-17"
ROSTER = ROOT/"results"/"installations.csv"
CASES = STUDY/"release_expansion"/"cases.json"
FIELDS = ("item","first","second","reason")
RATINGS = ("credible","unclear","implausible")
READERS = ("a","b")


def digest(*parts):
    return key("/".join((SEED,*parts)).encode("utf-8"))


def source():
    with ROSTER.open(encoding="utf-8",newline="") as f:
        sites = list(csv.DictReader(f))
    raw = json.loads(CASES.read_bytes())
    selected = {r["case"] for r in sites}
    matched = [c for c in raw if c["id"] in selected]
    by_id = {c["id"]:c for c in matched}
    require(len(matched)==len(by_id),"duplicate site")
    require(len(sites)==len({r["case"] for r in sites})==len(by_id)==60 and
            set(by_id)=={r["case"] for r in sites},"site inventory")
    panel = {}
    for row in sites:
        uid = row["case"]
        c = by_id[uid]
        require(c["project"]==row["project"] and c["function"]==row["function"]
                and c["parameter"]==row["parameter"] and row["base"] in ("old","new"),"site mismatch")
        base = c[row["base"]]
        other = c["old" if row["base"]=="new" else "new"]
        require(base["default"]!=other["default"],"duplicate option")
        panel[uid] = dict(name=c["project"],fn=c["function"],signature=base["signature"],
                          param=c["parameter"],keep=base["default"],switch=other["default"])
    return panel


def layout(panel,reader):
    require(reader in READERS,"unknown form")
    first = set(sorted(panel,key=lambda x:digest("balance",x))[:len(panel)//2])
    order = sorted(panel,key=lambda x:digest("order",reader,x))
    result = {}
    for uid in order:
        token = "P"+digest("code",reader,uid)[:10].upper()
        keep_first = (uid in first)==(reader=="a")
        require(token not in result,"ambiguous code")
        result[token]=(uid,("keep","switch") if keep_first else ("switch","keep"))
    return result


def sheet(names,records):
    out=StringIO()
    writer=csv.writer(out,lineterminator="\n")
    writer.writerow(names)
    writer.writerows(records)
    return out.getvalue().encode("utf-8")


def readable(declaration,limit=76):
    """Break only after comma tokens. Preserve spaces and punctuation inside literals."""
    commas = [t.end[1] for t in generate_tokens(StringIO(declaration).readline)
              if t.string=="," and declaration[t.end[1]:].startswith(" ")]
    lines = []
    start = 0
    while True:
        indent = "    " if start else ""
        stop = start+limit-len(indent)
        if len(declaration)<=stop:
            lines.append(indent+declaration[start:])
            break
        fits = [pos for pos in commas if start<pos<stop]
        require(fits,"parameter wider than the booklet")
        i = fits[-1]
        lines.append(indent+declaration[start:i])
        start = i+1
    return "\n".join(lines)


def packet(panel,keys):
    content=["# Python maintenance requests",
             "Use the instructions and blank answer sheet that accompany this booklet."]
    for token,(uid,roles) in keys.items():
        s = panel[uid]
        content += ["## "+token+" · "+s["name"],
                    "Installed declaration\n\n~~~text\n"+readable(s["fn"]+s["signature"])+"\n~~~"]
        for position,role in zip(("First","Second"),roles):
            content.append(f'**{position} request.** When a caller omits `{s["param"]}`, '
                           f'the default argument must be `{s[role]}`.')
    return {"instructions.md":(HERE/"instructions.md").read_bytes(),
            "booklet.md":("\n\n".join(content)+"\n").encode("utf-8"),
            "answers.csv":sheet(FIELDS,((code,"","","") for code in keys))}


def build():
    panel = source()
    output = {}
    rows = []
    for reader in READERS:
        keys = layout(panel,reader)
        files = packet(panel,keys)
        raw = package(files)
        require(unpack(raw)==files,"packet verification")
        output["reader-"+reader+".zip"] = raw
        rows.extend((reader,token,uid,*roles) for token,(uid,roles) in keys.items())
    require(len({r[1] for r in rows})==120,"overlapping item identifiers")
    output["key.csv"] = sheet(("reader","item","case","first","second"),rows)
    return output


def read_answers(raw, keys):
    """Do not display, process as code or release the optional free text."""
    stream = csv.reader(StringIO(raw.decode("utf-8-sig"),newline=""),strict=True)
    require(tuple(next(stream,()))==FIELDS,"answer columns")
    seen = set()
    marks = {}
    for row in stream:
        require(len(row)==len(FIELDS),"answer fields")
        token,a,b,_ = row
        require(token in keys and token not in seen,"wrong or duplicate item")
        seen.add(token)
        uid,roles = keys[token]
        for role,rating in zip(roles,(a,b)):
            value = rating.strip().casefold()
            require(value in (*RATINGS,"skip",""),"unknown rating")
            marks[uid,role] = value
    require(seen==set(keys),"return must preserve rows, including blanks")
    return marks


def compare(left,right):
    require(left.keys()==right.keys(),"incompatible panels")
    out = {}
    for role in ("keep","switch"):
        pairs = [(left[k],right[k]) for k in left if k[1]==role]
        n = len(pairs)
        require(n>0,"no items")
        valid = Counter((a,b) for a,b in pairs if a in RATINGS and b in RATINGS)
        matrix = [[valid[a,b] for b in RATINGS] for a in RATINGS]
        count = valid.total()
        same = sum(valid[r,r] for r in RATINGS)
        expected = sum(sum(line)*sum(col) for line,col in zip(matrix,zip(*matrix)))
        divisor = count*count-expected
        out[role] = dict(items=n,paired=count,excluded=n-count,agreements=same,
            agreement=same/count if count else None,
            kappa=(same*count-expected)/divisor if divisor else None,
            row_and_column_labels=RATINGS,reader_a_by_reader_b=matrix,
            missing_by_reader=[sum(z[i]=="" for z in pairs) for i in (0,1)],
            skipped_by_reader=[sum(z[i]=="skip" for z in pairs) for i in (0,1)])
    union = {uid for uid,_ in left}
    both = sum(all(left[c,a] in RATINGS and right[c,a] in RATINGS for a in ("keep","switch"))
               for c in union)
    out["all_four_judgments"] = both
    out["sites"] = len(union)
    out["usable_pairs"] = out["keep"]["paired"]+out["switch"]["paired"]
    return out


def main():
    parser = ArgumentParser(description=__doc__)
    opts = parser.add_mutually_exclusive_group()
    opts.add_argument("--write",action="store_true")
    opts.add_argument("--compare",nargs=2,type=Path,metavar=("READER_A","READER_B"))
    args = parser.parse_args()
    for name,data in build().items():
        target = HERE/name
        if args.write:
            target.write_bytes(data)
        require(target.read_bytes()==data,"packet mismatch "+name)
    if args.compare:
        data = [read_answers(path.read_bytes(),layout(source(),reader))
                for reader,path in zip(READERS,args.compare)]
        print(json.dumps(compare(*data),indent=2))
    else:
        print("Checked two blank forms of 60 packages each. No responses collected.")


if __name__ == "__main__":
    main()
