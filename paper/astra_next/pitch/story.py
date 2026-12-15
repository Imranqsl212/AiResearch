"""One short reading of the near-tie result. Count actual fixed-display decisions."""
from pathlib import Path
import json
from ..record import ROOT,check

HERE = Path(__file__).resolve().parent
MODEL_NAMES = {"q":"Qwen2.5-Coder 1.5B","g":"Granite 4 Micro","t":"Qwen3 4B"}
# End frame and spoken alternative. The clip carries all meaning on screen.
CUES = [
    (165,"The build dropped a duplicate eight. Should we put it back?"),
    (360,"A keeps duplicates. B removes them. Assume equally likely goals and equally costly mistakes."),
    (555,"The runner draws a random card. Four honor the request. B ran. Keep A."),
    (750,"Swap two letters. Six cards now match. Choose B. The output stays the same."),
    (990,"On four tasks, three local models chose the lower-risk program about half the time."),
    (1185,"Replacing code with known outputs helped Qwen3 on ninety-seven decisions and hurt on ninety-eight."),
    (1350,"Hold the output fixed. Count gains and losses separately.")
]


def source():
    read = lambda path:json.loads((ROOT/path).read_bytes())
    panel = read("readout/panel.json")
    detail = read("panel.json")
    second = read("recount_panel/results.json")
    values = []
    for key,name in MODEL_NAMES.items():
        n = panel[key]["views"]["code"]["agree"]
        summary = detail[key]["decks"]["code"]["overall"]
        check(summary["optimum"]==n and summary["valid"]==summary["n"]==960,"panel coverage")
        values.append([name,n])
    shifts = panel["t"]["matched"]["map"]
    other = second["profiles"]["panel_t"]["paired"]["code_raw_to_map_raw"]
    check(shifts["n"]==other["n"]==960 and other["delta_agree"]==shifts["up"]-shifts["down"]
          and other["disagree_both_valid"]==shifts["up"]+shifts["down"],"matched pair totals")
    check([n for _,n in values]==[480,487,482] and
          [shifts["up"],shifts["down"]]==[97,98],"revise pitch script")
    cards = read("balanced_history/schedules.json")
    req = cards["requested"]
    group = cards["blocks"]["cycle40"]
    dist = lambda x,y:sum(i!=j for i,j in zip(x,y,strict=True))
    d,a,b = min((dist(x,y),x,y) for x in group if dist(x,req)==6
                  for y in group if dist(y,req)==4)
    check(d==2 and all(z.count("A")==z.count("B")==5 for z in (req,a,b)),"swap")
    nums = [8,-2,8]
    return dict(request=req,executed=[a,b],input=nums,programs=[sorted(nums),sorted(set(nums))],
                matches=[10-dist(req,z) for z in [a,b]],changes=[i for i in range(10) if a[i]!=b[i]],
                values=values,total=960,up=shifts["up"],down=shifts["down"])


def script():
    def stamp(frame):
        t = frame/30
        return f"{int(t)//60}:{t%60:04.1f}"
    rows = ["# Spoken alternative for the 45-second clip",
            "The video carries its argument in the frames. The audio uses brief pitched cues. "
            "The following optional voice part is unrecorded."]
    then = 0
    for until,words in CUES:
        rows.append(f"**{stamp(then)}–{stamp(until)}**   {words}")
        then = until
    d = source()
    rows.append("## Exact values on screen")
    rows.append("Sorted list A gives −2, 8, 8. Unique keys B gives −2, 8. "
                "Both histories show the latter. The requests are "+d["request"]+". "
                "The first history reports "+d["executed"][0]+", and the second reports "+
                d["executed"][1]+". The chances of wanting B are 40% and 60% respectively, "
                "conditional on the stated draw rule, equal prior odds and a log identifying B.")
    rows.append("The worked histories exchange columns seven and nine. Each card was observed once in this illustration. "
                "A new uniform draw honors the request on matching cards and does the opposite otherwise.")
    rows.append("Lower-risk choices per 960 with code shown. "+
                ", ".join(f"{model} made {n}" for model,n in d["values"])+
                ". Always keeping the installed program gives 480. "
                "Switching Qwen3 to the output map changed 195 decisions in all.")
    rows.append("The four-task panel counts decisions aligned with the lower expected loss. "
                "We did not observe customer preferences. "
                "See the [paired counts](../readout/panel.md) and [model identifiers](../profiles.py).")
    return "\n\n".join(rows)+"\n"


if __name__=="__main__":
    print(source())
    check((HERE/"script.md").read_text()==script(),"script drift")
