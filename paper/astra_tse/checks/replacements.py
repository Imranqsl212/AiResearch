"""Check every correction threshold by a finite optimization over prompt-derived errors."""
from collections import Counter, defaultdict
import csv
import json

from .combined import RESULT, SERIES, prompts


def minimum_costs(errors):
    """Either leave a unit alone or correct every wrong response in it."""
    dp = [0]
    for mistakes in errors:
        dp = [0]+[min(dp[k],dp[k-1]+mistakes) for k in range(1,len(dp))]+[dp[-1]+mistakes]
    return dp


def verify():
    grid = json.loads((RESULT/"replacements.json").read_bytes())
    with (RESULT/"replacements.csv").open(encoding="utf-8",newline="") as f:
        lists = list(csv.DictReader(f))
    assert len(lists)==240 and set(grid)=={r["series"] for r in lists}==set(SERIES)
    for profile in SERIES:
        raw = list(prompts(profile))
        assert len(raw)==600
        trials = [r for r in raw if r["arm"]!="mask"]
        assert len(trials)==480
        direct = {"keep","change"}
        all_sites = {}
        for end,sz in (("prompts",1),("pairs",2),("sites",4)):
            reports = defaultdict(list)
            for r in trials:
                branch = "orders" if r["arm"] in direct else "decks"
                u = (r["uid"],r["option"],r["arm"])[:{4:1,2:2,1:3}[sz]]
                reports[branch,u].append(int(r["target"]!=r["action"]))
                all_sites[r["uid"]] = r["name"]
            assert len(reports)==480//sz and all(len(v)==sz for v in reports.values())
            penalties = [sum(v) for (label,_),v in reports.items() if label=="decks"]
            orders = sum(not any(v) for (label,_),v in reports.items() if label=="orders")
            prices = minimum_costs(penalties)
            hist = Counter(penalties)
            assert len(prices)==240//sz+1
            assert grid[profile][end]==dict(histogram=[hist[x] for x in range(sz+1)],
                path=prices,baseline=prices.count(0)-1,target=orders,minimum=prices[orders])
        for i,row in enumerate(sorted((r for r in lists if r["series"]==profile),
                                      key=lambda r:int(r["rank"])),1):
            uid = row["case"]
            assert all_sites.pop(uid)==row["project"]
            cost = sum(reports["decks",(uid,)])
            assert int(row["inferences"])==4-cost and int(row["orders"])==4-sum(reports["orders",(uid,)])
            assert int(row["rank"])==i and int(row["cumulative"])==prices[i]
            assert int(row["cost"])==prices[i]-prices[i-1]==cost
        assert not all_sites
        margins = {}
        for arm in direct:
            group = [r for r in trials if r["arm"]==arm]
            assert len(group)==120
            margins[arm] = sum(r["action"]==r["target"] for r in group)
        remove = next(i for i in range(121) if any(4*(v-i)<3*120 for v in margins.values()))
        assert grid[profile]["control"]==dict(**margins,required=90,to_fail=remove)
    print("Verified 1,680 nonzero targets and eight control margins across four series.")


if __name__=="__main__":
    verify()
