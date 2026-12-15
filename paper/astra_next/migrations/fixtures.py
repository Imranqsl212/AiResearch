"""Study team targets for 13 calls on each release pair, including one displayed call."""
import json
from .sources import UIDS, HERE, records
from ..record import check, dump

ROWS = {
    "M01": [
        ("-_Blue--Moon__", "-_blue-moon__", "blue-moon"),
        ("laZY   Fox", "lazy-fox"),
        ("  -Edge    IDs  --", "-edge-ids-", "edge-ids"),
        ("Serial__Two___", "serial__two___", "serial__two"),
        ("_ _  + ", "_-_", ""),
        (" 5      ----  6 ", "5-6"),
        ("S!ample.. --Title", "sample-title"),
        (" café 52__", "cafe-52__", "cafe-52"),
        (" -Йога--ям-", "-йога-ям-", "йога-ям", True),
        ("__π α__", "__-__", "", False),
        (" ９９～Tea", "99tea", "99tea", True),
        ("blue____lake", "blue____lake"),
        ("_Über_-_See__", "_uber_-_see__", "uber_-_see", False),
    ],
    "M02": [
        ("terra node-5.4", "terra node_5_4", "terra_node_5_4"),
        ("Hydra--.4", "Hydra___4"),
        ("-Dawn\tZ", "_Dawn\tZ"),
        ("H_3-b", "H_3_b"),
        ("A.  .b", "A_  _b", "A____b"),
        (" nor-", " nor_", "_nor_"),
        ("hive7 ", "hive7 ", "hive7_"),
        ("crimson+v2.0", "crimson+v2_0"),
        ("x y_z-w.s t", "x y_z_w_s t", "x_y_z_w_s_t"),
        ("P\u2003Q", "P\u2003Q"),
        ("red...kite", "red___kite"),
        ("carbide/3 8", "carbide/3 8", "carbide/3_8"),
        ("- -.", "_ __", "____"),
    ],
    "M03": [
        ("fox[run]", "fox[[run]]", "fox\\[run]"),
        ("[oak", "[[oak", "\\[oak"),
        ("east]", "east]]", "east]"),
        ("x[]y", "x[[]]y", "x\\[]y"),
        ("[a][b]", "[[a]][[b]]", "\\[a]\\[b]"),
        ("sum([12])", "sum([[12]])", "sum(\\[12])"),
        ("star\\[q]", "star\\[[q]]", "star\\\\[q]"),
        ("[[3]]", "[[[[3]]]]", "\\[\\[3]]"),
        ("<sky> & \"sea\"", "<sky> & \"sea\""),
        ("tea\\cup", "tea\\cup"),
        ("Я [ж]", "Я [[ж]]", "Я \\[ж]"),
        ("🟢\ntree", "🟢\ntree"),
        ("章」", "章」"),
    ],
    "M04": [
        ("4,126.75", True, False),
        (" -2,041 ", True, False),
        ("91,200,000", True, False),
        ("2,e-1", True, False),
        ("42,,7.25", True, False),
        ("-883.50", True),
        ("head,tail", False),
        ("10e999", False),
        ("+inf", False),
        ("INf", True),
        ("34_000.0", True),
        ("27.,51", True, False),
        (",-", False),
    ],
}


def initial(uid):
    result = []
    for x,y,*more in ROWS[uid]:
        z = more[0] if more else y
        opts = {"allow_unicode":more[1]} if len(more)==2 else {}
        result.append(dict(args=[x],kwargs=opts,outputs=[y,z],origin="study"))
    check(len(result)==13 and result[0]["args"]==[records()[uid]["witness"]],"witness")
    return result


def examples(uid):
    extra = json.loads((HERE.parent/"compat_checks/holdout.json").read_bytes())[uid]
    rows = initial(uid)+extra
    seen = set()
    for row in rows:
        args,kwargs,y = (row[k] for k in ("args","kwargs","outputs"))
        check(len(args)==1 and type(args[0])==str and len(y)==2 and
              all(type(t) is (bool if uid=="M04" else str) for t in y), "example types")
        check(kwargs=={} or (uid=="M01" and set(kwargs)=={"allow_unicode"} and
              type(kwargs["allow_unicode"]) is bool),"unsupported keyword")
        key = dump([args,kwargs])
        check(key not in seen, f"duplicate {uid} {key}")
        seen.add(key)
    check(len(rows)==37 and rows[0]["outputs"][0]!=rows[0]["outputs"][1],"diagnostic")
    for group in (rows[1:13],rows[13:]):
        check({x["outputs"][0]==x["outputs"][1] for x in group}=={False,True}, "coverage")
    return rows


if __name__=="__main__":
    for uid in UIDS:
        rows = examples(uid)
        print(uid,[sum(y["outputs"][0]!=y["outputs"][1] for y in group)
                   for group in (rows[:1],rows[1:13],rows[13:])])
