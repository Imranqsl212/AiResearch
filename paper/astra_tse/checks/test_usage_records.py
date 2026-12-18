"""Cross-check the test-source counts from the ledger and original, ungraded replies."""
from collections import Counter, defaultdict
import csv
import json
from pathlib import Path
import unittest

from . import recount

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT/"results"


class Usage(unittest.TestCase):
    def test_frame_and_replies(self):
        items = [json.loads(b) for b in (ROOT/"test_usage/locations.jsonl").read_bytes().splitlines()]
        sites = json.loads((recount.BASE/"release_expansion/cases.json").read_bytes())[:60]
        all_ids = {x["id"] for x in sites}
        sheet = json.loads((RESULTS/"test_usage.json").read_bytes())
        with (RESULTS/"test_usage.csv").open(encoding="utf-8",newline="") as handle:
            per_site = {row["case"]:row for row in csv.DictReader(handle)}
        self.assertEqual(set(per_site),all_ids)
        for panel in ("old","new","pooled"):
            records = [e for e in items if panel in ("pooled",e["side"])]
            calls = [(e["case"],k["choice"]) for e in records for m in e["records"] for k in m["calls"]]
            old = {k for k,v in calls if v=="old"}
            new = {k for k,v in calls if v=="new"}
            self.assertEqual(sheet[panel]["both"],len(old&new))
            self.assertEqual(sheet[panel]["old_only"],len(old-new))
            self.assertEqual(sheet[panel]["new_only"],len(new-old))
            self.assertEqual(sheet[panel]["either"],len(old|new))
            self.assertEqual(sheet[panel]["calls"],len(calls))
            self.assertEqual(sheet[panel]["matches"],len({k for k,_ in calls}))
            self.assertEqual(sheet[panel]["tests"],sum(r["files"]["tests"] for r in records))
            self.assertEqual(sheet[panel]["releases_with_tests"],sum(r["files"]["tests"]>0 for r in records))
            if panel!="pooled":
                for side in ("old","new"):
                    counts = Counter(k for k,v in calls if v==side)
                    for c in all_ids:
                        self.assertEqual(int(per_site[c][side+"_in_"+panel]),counts[c])
        keep = {k for k,v in calls if v in ("old","new")}
        two = {k for k,v in calls if v=="old"} & {k for k,v in calls if v=="new"}
        self.assertEqual(two,{"R011"})
        self.assertEqual({k for k in all_ids if per_site[k]["both"]=="1"},two)
        groups = {"all":all_ids,"either":keep,"both":two,"neither":all_ids-keep}
        self.assertEqual({k:sorted(v) for k,v in groups.items()},sheet["selection"])
        headers = {f"Edit only the Python default for {c['parameter']} in {c['function']}{c[v]['signature']}.":
                   (c,v) for c in sites for v in ("old","new")}
        saved = json.loads((RESULTS/"shard.json").read_bytes())
        refs = {(row["series"],row["trial"]):row for row in saved["links"]}
        self.assertEqual(len(refs),32)
        raw_passes = defaultdict(set)
        for profile in ("release_t","release_m","pickrelease_m","pickrelease_t"):
            plan,replies,_ = recount.read_wave(profile)
            panels = defaultdict(dict)
            for row in plan:
                item,base,modes,display,arm,target = recount.context(row["prompt"],headers)
                if arm=="mask":
                    continue
                cid = item["id"]
                choice = replies[row["trial_id"]]
                actual = recount.decode(choice,modes,item["parameter"],item["function"],
                                         "letter" if profile.startswith("pick") else "strict")
                task = "direct" if arm in ("keep","change") else "evidence"
                panels[task,cid,modes["A"]][arm] = (actual==target,choice)
                if cid in two:
                    link = refs.pop((profile,row["trial_id"]))
                    self.assertEqual((link["choice"],link["target"],link["task"],link["arm"]),
                                     ("invalid" if actual=="X" else actual,target,task,arm))
                    self.assertEqual(link["omission_membership"],actual==target)
                    self.assertEqual(link["omission_size"],None if actual=="X" else True)
            for group,ids in groups.items():
                for task in ("direct","evidence"):
                    hits = Counter()
                    same = 0
                    for (kind,cid,label),pair in panels.items():
                        if cid in ids and task==kind:
                            self.assertEqual(len(pair),2)
                            hits[cid] += sum(v for v,_ in pair.values())
                            same += len({txt for _,txt in pair.values()})==1
                    if task=="direct" and group=="all":
                        raw_passes[profile].update(c for c,v in hits.items() if v==4)
                    self.assertEqual(sheet["series"][group][profile][task],
                                     dict(installed=len(ids),passes=sum(n==4 for n in hits.values()),
                                          replies=len(ids)*4,hits=hits.total(),pairs=len(ids)*2,same=same))
        self.assertFalse(refs)
        for cohort,ids in groups.items():
            categories = {k:[] for k in ("both","letter_only","literal_only","neither")}
            for cid in sorted(ids):
                code = 2*int(cid in raw_passes["pickrelease_t"])+int(cid in raw_passes["release_t"])
                categories[("neither","literal_only","letter_only","both")[code]].append(cid)
            self.assertEqual(categories,sheet["qwen_concordance"][cohort])
