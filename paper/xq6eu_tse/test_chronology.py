"""Boundary and evidence tests independent of network and private files."""
import copy
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0,str(Path(__file__).resolve().parent))
from chronology import inventory, revisions, timeline
from history import checked_archive
from records import Source, HERE, REGISTERED, decode, instant, pretty


class ChronologyTests(unittest.TestCase):
    def test_inclusive_cut(self):
        a = "2026-12-22T14:24:45Z"
        b = REGISTERED
        c = "2026-12-22T14:24:46Z"
        rows = [dict(started=s,finished=t,status=state)
                for s,t,state in [(a,b,"ok"),(b,c,"other"),(b,b,"missing"),(c,c,"ok")]]
        x = inventory(rows,"now",b)
        self.assertEqual((x["finished"],x["ok"],x["other_finished"],x["in_progress"],x["future"]),(2,1,1,1,1))
        with self.assertRaises(ValueError):
            inventory([dict(started=c,finished=a,status="ok")],"bad",b)

    def test_remote_projection(self):
        doc = decode((HERE/"evidence/revisions.json").read_bytes())
        with Source() as z,checked_archive(5) as s5,checked_archive(9) as s9:
            for attack in ("hash","path","commit"):
                different = copy.deepcopy(doc)
                if attack=="hash":
                    different["files"][0]["sha256"]="0"*64
                elif attack=="path":
                    different["files"].append(different["files"][0])
                else:
                    different["files"][-1]["commit"]="0"*40
                with patch.object(Path,"read_bytes",return_value=pretty(different)),self.assertRaises(ValueError):
                    revisions(z,s5,s9,False)

    def test_known_cutoffs(self):
        with Source() as z,checked_archive(5) as s5,checked_archive(9) as s9:
            events,counts,summary = timeline(z,s5,s9)
        stamps = [instant(x["utc"]) for x in events]
        self.assertEqual(stamps,sorted(stamps))
        self.assertEqual([r["finished"] for r in counts],[373,411,426,564,700,700])
        self.assertEqual([r["ok"] for r in counts],[302,328,336,422,523,523])
        self.assertEqual(summary["api_nonempty"],summary["list_answers"]+summary["string_answers"])


if __name__=="__main__":
    unittest.main()
