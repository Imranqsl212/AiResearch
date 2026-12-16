"""An independent reader of the buffer receipts, joins and all 54 test comparisons."""
from collections import Counter
import csv
import gzip
from hashlib import sha256
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
SAVED = ROOT/"witness"/"calls.jsonl.gz"
START = "bcde9fd438c940ed0c7067ab4f2fe4a09d89d2bbe0044b6dc626413841abf0c6"
FINAL = "e0ad646af7bae49c34bf9994099f02c2f208c569e3257f69aee933f8107de94d"


def digest(obj):
    compact = json.dumps(obj,ensure_ascii=False,separators=(",",":"),sort_keys=True).encode()
    return sha256(compact).hexdigest()


def table(name):
    with (ROOT/"results"/(name+".csv")).open(encoding="utf-8",newline="") as f:
        return list(csv.DictReader(f))


class Buffer(unittest.TestCase):
    def test_released_operands(self):
        plan = json.loads((ROOT/"witness"/"design.json").read_bytes())
        self.assertEqual(digest(plan),START)
        chain = START
        raw = [json.loads(b) for b in gzip.decompress(SAVED.read_bytes()).splitlines()]
        details = table("buffer")
        self.assertEqual((len(raw),len(details)),(72,72))
        observed = {}
        for i,((sent,finished),record) in enumerate(zip(raw,details,strict=True),1):
            data,call = sent["task"],finished["call"]
            self.assertEqual((i,sent["previous"],finished["start"]),(data["position"],chain,digest(sent)))
            self.assertEqual([call[k] for k in ("probe","choice","route")],
                             [data[k] for k in ("probe","choice","route")])
            chain = digest(finished)
            base = data["variant"]
            default = {"new":True,"new_patch":False,"old":False,"old_patch":True}[base]
            requested = data["choice"]
            setting = default if requested is None else (False,True)[requested]
            self.assertIs(call["python_packer"],True)
            self.assertEqual(call["seen"],[[data["route"],"bool",str(setting)]])
            encoded = ("920102","9201a132","9201c40132" if setting else "9201a132")[data["probe"]]
            self.assertEqual(call["observation"],["ok","bytes",encoded])
            self.assertEqual((record["observed"],record["expected"],record["agrees"]),(encoded,encoded,"1"))
            tag = ("integer","text","bytes")[data["probe"]]
            arg = "omit" if requested is None else str(setting)
            observed[base,tag,data["route"],arg] = encoded
        self.assertEqual(chain,FINAL)
        self.assertEqual(len(observed),72)
        comparisons = table("buffer_checks")
        self.assertEqual(len(comparisons),54)
        keys = set()
        for r in comparisons:
            op = r["release"],r["input"],r["buffer"],r["packb"]
            keys.add(op)
            status = []
            for suffix in ("","_patch"):
                file = op[0]+suffix
                passes = observed[file,op[1],"buffer",op[2]]==observed[file,op[1],"packb",op[3]]
                status.append(int(passes))
            self.assertEqual(status,[int(r["original_pass"]),int(r["edited_pass"])])
            self.assertEqual(int(r["detects"]),sum(status)%2)
            self.assertEqual(status[0]!=status[1],op[1]=="bytes" and ((op[2]=="omit") != (op[3]=="omit")))
        self.assertEqual(len(keys),54)

    def test_assignment_link(self):
        expected = {}
        for pair in table("pairs"):
            if (pair["case"]!="R027" or pair["scoring"]!="primary" or pair["series"]=="release_c"):
                continue
            self.assertEqual((pair["installed"],pair["shown"]),("new","old"))
            for lr in ("left","right"):
                val = pair[lr+"_binding"]
                answer = {"old":"False","new":"True","invalid":""}[val]
                goal = {"old":"False","new":"True"}[pair[lr+"_target"]]
                key = pair["series"],pair[lr+"_id"]
                self.assertNotIn(key,expected)
                expected[key] = goal,answer
        rows = table("buffer_choices")
        self.assertEqual((len(rows),len(expected)),(32,32))
        usable = 0
        hits = Counter()
        for row in rows:
            goal,val = expected.pop((row["series"],row["trial"]))
            self.assertEqual((goal,val),(row["target"],row["selected"]))
            self.assertEqual(bool(val),bool(row["file"]))
            if val:
                usable += 1
                hits[row["series"],row["task"]] += int(goal==val)
            for k in ("integers","text","shared"):
                self.assertEqual(row[k],"1" if val else "")
            for k in ("bytes","optimal"):
                self.assertEqual(row[k],str(int(goal==val)) if val else "")
        self.assertEqual(usable,24)
        self.assertEqual((hits["pickrelease_t","direct"],hits["pickrelease_t","evidence"]),(4,2))
