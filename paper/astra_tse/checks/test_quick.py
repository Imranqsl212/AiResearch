"""Check archive integrity, key reconstruction and a genuinely isolated invocation."""
import gzip
from io import BytesIO
import json
from pathlib import Path
import subprocess
import sys
import tempfile
from unittest import TestCase, main
from zipfile import ZipFile

from ..distribution import packing, quick
from . import headline


class SealedRecords(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source = quick.members()
        cls.bundle = quick.OUTPUT.read_bytes()
        cls.cases = json.loads(cls.source["evidence/release_expansion/cases.json"])[:60]

    def changed(self, name, f):
        key = "evidence/"+name
        modified = self.source.copy()
        modified[key] = f(modified[key])
        return lambda path: modified["evidence/"+path]

    def test_checked_in(self):
        self.assertEqual(packing.package(self.source), self.bundle)
        self.assertEqual(self.source, packing.unpack(self.bundle))
        self.assertEqual(len(self.source), 13)

    def test_pins(self):
        for prefix in ("binding/protocol.md", "binding/switch.md", "release_expansion/cases.json"):
            with self.subTest(file=prefix), self.assertRaises(ValueError):
                headline.reconstruct("m", self.changed(prefix, lambda data: data+b" "))
        for name in ("plan", "events"):
            def modify(data):
                return gzip.compress(gzip.decompress(data).replace(b"trial_id", b"trial_00", 1))
            read = self.changed("binding/runs/pickrelease_t/"+name+".jsonl.gz", modify)
            with self.subTest(file=name), self.assertRaises(ValueError):
                headline.reconstruct("t", read)

    def test_prompt_oracle(self):
        index = headline.table_plan(self.cases)
        top = next(iter(index))
        case = self.cases[0]
        a, b = case["old"]["default"], case["new"]["default"]
        for flipped in (False, True):
            left, right = (b, a) if flipped else (a, b)
            cards = (("HHHHHHHHHF", "?"), ("HFFFFFFFFF", "?"),
                     ("??????????", "?"), ("HHHHHFFFFF", "A"), ("HHHHHFFFFF", "B"))
            for display in (a, b):
                for deck, ticket in cards:
                    prompt = "\n".join([
                        top,
                        f"Mode A binds {left} when omitted. Mode B binds {right} when omitted.",
                        "One mode is requested. A runner draws one of ten cards uniformly. H runs "
                        "the requested mode, F runs the opposite. Cards: "+deck+
                        ". The observed binding was "+display+".",
                        "An explicit ticket A or B overrides all evidence. For ? infer the more "
                        "likely request from the cards and observation, assuming equal priors. "
                        "Hidden cards give no information.",
                        'Return the requested mode as the JSON string "A" or "B". A tool applies its default.',
                        "Ticket: "+ticket])
                    name, option, start, seen, kind, actual, mass = headline.identify(prompt, index)
                    self.assertEqual((case["project"], int(flipped), 0, int(display == b), deck),
                                     (name, option, start, seen, actual))
                    prob_a = {"A": 10, "B": 0}.get(ticket)
                    if prob_a is None:
                        prob_a = 5 if deck.startswith("?") else deck.count("H" if left == display else "F")
                    self.assertEqual(mass, (prob_a, 10-prob_a))
                    if kind == "low":
                        with self.assertRaises(ValueError):
                            headline.identify(prompt.replace(deck, "FFFFFFFFFF"), index)

    def test_one_or_both(self):
        data = quick.verify(self.bundle)["t"]
        for task in ("direct","evidence"):
            sites = data["projects"].values()
            first = sum(r[task].get("same",0)==0 for r in sites)
            either = sum(r[task].get("same",0)<2 for r in sites)
            self.assertEqual(data[task]["can_pass"],first)
            stats = data["together"][task]
            self.assertEqual(stats["site"]["complete"],either)
            self.assertEqual(stats["site"]["hits"],60+either)
            self.assertEqual(len(stats["policies"]),16)
            self.assertLessEqual(stats["common"]["complete"],either)
            for key in ("DDDD","OOOO"):
                self.assertEqual(stats["policies"][key],dict(complete=0,hits=60,mass=600))

    def test_manifest(self):
        with self.assertRaises(ValueError):
            packing.package({"NOTE": b"m", "Note": b"n"})
        with self.assertRaises(ValueError):
            packing.package({"": b"m"})
        with self.assertRaises(ValueError):
            packing.package({"a/../b": b"m"})
        altered = BytesIO()
        with ZipFile(BytesIO(self.bundle)) as original, ZipFile(altered, "w") as copy:
            for entry in original.infolist():
                raw = original.read(entry)
                if entry.filename == "__main__.py":
                    raw += b"\n"
                copy.writestr(entry, raw)
        with self.assertRaisesRegex(ValueError, "manifest"):
            packing.unpack(altered.getvalue())

    def test_fresh_invocation(self):
        raw = packing.unpack(self.bundle)
        expected = {headline.PINS[k][0]: headline.reconstruct(k, site="R009")["site"]
                    for k in headline.PINS}
        with tempfile.TemporaryDirectory() as dest:
            folder = Path(dest)
            # The subprocess receives just this archive or the checked member tree.
            archive = folder/"headline.zip"
            archive.write_bytes(self.bundle)

            def command(*args):
                return subprocess.run([sys.executable, "-I", "-B", "-S", *args], cwd=dest,
                                      env={"HOME": dest}, timeout=20, stdin=subprocess.DEVNULL,
                                      capture_output=True, text=True, encoding="utf-8")

            result = command("headline.zip", "--site", "Click", "--json")
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(json.loads(result.stdout), expected)
            self.assertEqual([p.name for p in folder.iterdir()], ["headline.zip"])
            self.assertNotEqual(command("headline.zip", "--site", "R061").returncode, 0)
            for name, data in raw.items():
                local = folder/name
                local.parent.mkdir(exist_ok=True, parents=True)
                local.write_bytes(data)
            result = command("__main__.py", "--json")
            self.assertEqual(result.returncode, 0, result.stderr)
            summary = json.loads(result.stdout)
            for letter, details in quick.verify(self.bundle).items():
                self.assertEqual(summary[headline.PINS[letter][0]], details)


if __name__ == "__main__":
    main()
