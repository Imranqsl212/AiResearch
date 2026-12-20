"""Build the offline example viewer from recorded program results only."""
from argparse import ArgumentParser
import json

from .attainable import recount
from .design import HERE, cases
from .execute import panels, validated_calls
from .guard import check
from .impact import policy
from .source_index import validate
from .upstream.run import read
from .upstream.select import stored

OUT = HERE/"output/callers.html"
HTML = HERE/"manuscript/callers.html"

# Descriptions of the arguments in one_call.caller. These labels never enter scoring.
INPUTS = {
    "click":("build, width 64", "report, width 31", "rename, width 27", "extract, width 55"),
    "falcon":("2001-01-01T00:00:00Z", "2015-06-30T23:59:01+0000",
              "2019-03-14T15:09:26-03:30", "2020-02-30T00:01:00Z"),
    "marshmallow":('[{"x":"42"}]', '{"x":-10,"y":1}', '[{"y":0},{"x":-12}]', '{"x":"5"}'),
    "msgpack":(r"b'\x00\xff'", "'λ' repeated 16 times", "{'bytes': b'xyz'}", "[0, -1, 65536]"),
    "peewee":("Nullable, required, nullable", "Required, nullable, required",
              "Three required relations", "Three nullable relations"),
    "pymysql":("latin2", "cp1250", "cp1251", "gbk"),
    "simplejson":('{"ok":[0, NaN]}', "-1.25", "[-Infinity, 7]", '{"x":[]}'),
}


def make():
    _,calls = validated_calls()
    _,units,source = read()
    _,_,fresh = policy(calls)
    checks = {(r["panel"],r["package"],r["destination"],r["probe"]):r
              for r in recount("new",calls,fresh)+recount("source",source,units)}
    locs = {(x["case"],x["base"]):x for x in validate()}
    src = {(x["project"],x["variant"],x["probe"],x["setting"]):x["result"] for x in source}
    frames = {}
    for key,values in panels(calls).items():
        c = cases()[key]
        site,side = key.split("-")
        pkg = c["package"]
        other = "new" if side=="old" else "old"
        pts = []
        def add(label,index,title,a,b):
            counts = checks.pop((label,pkg,side,index))
            pts.append(dict(panel=label,probe=index,title=title,reference=a,files=b,
                            worlds=[counts[k] for k in ("fixed","informed","reversed")]))
        for i,trial in enumerate(values):
            add("new",i,INPUTS[pkg][i],trial["expected"],trial["available"])
        for r in stored():
            if r["project"]==pkg:
                i = r["probe"]
                add("source",i,r["value"],
                    [src[pkg,other,i,choice] for choice in (side,other)],
                    [src[pkg,v,i,"omit"] for v in (side,side+"_patch")])
        loc = locs[site,side]
        check(loc["value"]==c["values"][0] and loc["version"]==c["dst"],"file labels")
        frames[key] = dict(name=pkg,parameter=c["parameter"],function=c["function"],
                           ref=c["ref"],dst=c["dst"],settings=c["values"],probes=c["probes"],
                           display=c["results"],loss=c["loss"],tests=pts,
                           source=loc["module"]+" (line "+str(loc["default_line"])+")")
    check(len(frames)==14 and not checks,"caller walkthrough coverage")
    return dict(sorted(frames.items()))


def generate():
    raw = json.dumps(make(),ensure_ascii=True,separators=(",",":")).replace("<",r"\u003c")
    template = HTML.read_text(encoding="utf-8")
    check(template.count("{{DATA}}")==1,"template")
    return template.replace("{{DATA}}",raw).encode()


if __name__=="__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--write",action="store_true")
    args = parser.parse_args()
    content = generate()
    if args.write:
        OUT.parent.mkdir(exist_ok=True)
        OUT.write_bytes(content)
    check(content==OUT.read_bytes(),"viewer differs")
    print(OUT.name,len(content),"bytes")
