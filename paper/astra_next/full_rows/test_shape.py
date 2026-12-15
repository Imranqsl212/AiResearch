"""Compare every ternary observed table on three coordinates against all increasing maps."""
from itertools import product
from unittest import TestCase
from unittest.mock import patch
from tempfile import TemporaryDirectory
from pathlib import Path
from hashlib import sha256
import gzip
import json

from . import design, shape, verify_shape


class Distances(TestCase):
    def test_complete_small_domain(self):
        monotone = [word for word in product("AB",repeat=8) if
                    all(word[a]<=word[b] for a,b in product(range(8),repeat=2) if a & b == a)]
        self.assertEqual(len(monotone),20)
        for table in product("AB?",repeat=8):
            y = "".join(table)
            minimum = min(sum(a != b for a,b in zip(y,z,strict=True)) for z in monotone)
            proof = shape.certificate(y)
            self.assertEqual(verify_shape.verify(y,proof,minimum),minimum)

    def test_nonlocal_violation(self):
        # No neighboring pair of observations detects the conflict.
        y = "B??????A"
        z = shape.distance(y, [i.bit_count() for i in range(8)])
        self.assertEqual(z["changes"]["increasing"],7)
        self.assertEqual(z["proof"]["pairs"],[[0,7]])
        for bad in (dict(pairs=[[0,7]]*2,increasing="A"*8),
                    dict(pairs=[[1,7]],increasing="A"*8),
                    dict(pairs=[[0,7]],increasing="BAAAAAAA"),
                    dict(pairs=[],increasing="A"*8)):
            with self.assertRaises(ValueError):
                verify_shape.verify(y,bad,7)

    def test_count_and_order_are_different(self):
        # Bit zero behaves monotonically even though Hamming weight is insufficient.
        a = shape.distance("ABABABAB",[0]*8)
        self.assertEqual(a["changes"]["increasing"],0)
        self.assertEqual(a["changes"]["matches"],2)
        self.assertEqual(a["changes"]["threshold"],2)
        # Reversed majority is perfectly determined by a count.
        b = shape.distance("BBBABAAA",[0]*8)
        self.assertEqual(b["changes"]["increasing"],4)
        self.assertEqual(b["changes"]["matches"],0)
        self.assertEqual(b["active_optimum"],8)

    def test_independent_reader(self):
        with TemporaryDirectory() as scratch, patch.object(verify_shape,"HERE",Path(scratch)):
            root = Path(scratch)
            group = {}
            for p,rows in design.plans().items():
                path = root/"rosters"/("rows_"+p)
                path.mkdir(parents=True)
                def save(name,data):
                    body = b"".join((json.dumps(r)+"\n").encode() for r in data)
                    (path/name).write_bytes(gzip.compress(body))
                save("plan.jsonl.gz",rows)
                records = []
                for i,row in enumerate(rows):
                    text = ('{"answer":"A"}','{"answer":"B"}','{"answer":"B","answer":"A"}')[i%3]
                    end = dict(trial_id=row["trial_id"],status="received",response=text,
                               response_sha256=sha256(text.encode()).hexdigest(),finish="stop")
                    records.append(end)
                save("events.jsonl.gz",(r for e in records for r in ({},e)))
                (path/"seal.json").write_text("{}")
                with patch.object(shape,"finished",return_value=({},list(zip(rows,records,strict=True)))):
                    group[p]=shape.read_profile(p)
            (root/"shape.json").write_text(json.dumps(group))
            (root/"final.json").write_text('{"full_rows":{"status":"complete"}}')
            with patch("builtins.print"):
                verify_shape.check_all()
