"""Compare the small Node replay with public data and CPython, without the scorers."""
import csv
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path
import random
import shutil
import subprocess
import tempfile
import unittest
from zipfile import ZipFile


HERE = Path(__file__).resolve().parent
ARCHIVE = HERE.parent / "paper/caller_study/output/Intent/S8_File.zip"
TABLES = HERE.parent / "paper/xq6eu_tse/results"
NODE = shutil.which("node")
SCRIPT = HERE / "xq6eu_replay.mjs"
NAMES = ("panel", "gemma", "rnj", "olmo")
ARMS = ("hidden", "stated", "posterior")


def records(name):
    with (TABLES / (name + ".csv")).open(encoding="utf-8", newline="") as source:
        return list(csv.DictReader(source))


def javascript(body):
    code = "import * as x from " + json.dumps(SCRIPT.as_uri()) + ";\n" + body
    return subprocess.check_output([NODE, "--input-type=module", "-e", code], timeout=30)


@unittest.skipUnless(NODE, "optional cross-language replay needs Node.js")
class CrossLanguage(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(subprocess.check_output([NODE, SCRIPT, "--json"], timeout=30))

    def test_python_draws(self):
        rng = random.Random(20261222)
        python = bytes(rng.randrange(30) for _ in range(300_000))
        node = javascript("process.stdout.write(x.bootstrapIndices());")
        self.assertEqual(len(python), len(node))
        self.assertTrue(python == node)
        self.assertEqual(self.data["index_sha256"], sha256(python).hexdigest())

    def test_entire_ledger(self):
        with ZipFile(ARCHIVE) as raw:
            ledger = raw.read("Statistics/Prospective/main_ledger.csv")
            self.assertEqual(self.data["replies"], len(ledger.splitlines()) - 1)
            self.assertEqual(self.data["ledger_sha256"], sha256(ledger).hexdigest())
            self.assertEqual(self.data["prompts"], 2076)
            self.assertEqual(len(self.data["commitments"]), 5)
            for file, pin in self.data["commitments"].items():
                folder = "Statistics/Panel/" if file == "panel.json" else "paper/caller_study/revision/intent/"
                self.assertEqual(sha256(raw.read(folder + file)).hexdigest(), pin)

    def test_projects(self):
        rows = records("projects")
        self.assertEqual(len(rows), 30)
        for a, b in zip(self.data["projects"], rows, strict=True):
            self.assertEqual((a["id"], a["package"]), (b["project"], b["package"]))
            self.assertEqual([a["changed"], a["bothPass"], a["shared"]],
                             [int(b[k]) for k in ("changed", "both_pass", "shared")])
            for model in NAMES:
                den = 8 * 320 * (3 if model == "panel" else 1)
                for arm in ARMS:
                    count = a[model][arm]
                    self.assertEqual(8 * count["worlds"], den)
                    self.assertAlmostEqual(100 * count["errors"] / den,
                                           float(b[f"{model}_{arm}_pct"]), delta=1e-9)
                diff = a[model]["hidden"]["errors"] - a[model]["stated"]["errors"]
                self.assertEqual(Fraction(diff, den), Fraction(b[f"{model}_delta_exact"]))

    def test_aggregate_rates_and_checks(self):
        rows = [r for r in records("risks") if r["profile"] in NAMES]
        self.assertEqual(len(rows), 12)
        for row in rows:
            name, arm = row["profile"], row["arm"]
            groups = [name] if name != "panel" else NAMES[1:]
            planned = sum(self.data["results"][g]["counts"][arm] for g in groups)
            self.assertEqual(planned, int(row["planned"]))
            self.assertEqual("0", row["invalid"])
            self.assertEqual("0", row["missing"])
            t = self.data["results"][name]["risks"][arm]
            n = t["worlds"]
            for key, value in (("risk", t["errors"] / (8*n)), ("request_match", t["requested"]/n),
                               ("check_pass", t["passed"]/n), ("false_pass", t["falsePass"]/n),
                               ("conditional", t["falsePass"]/t["passed"])):
                self.assertAlmostEqual(100 * value, float(row[key + "_pct"]), delta=1e-9)

    def test_intervals_and_directions(self):
        rows = [r for r in records("contrasts") if r["left"] == "hidden" and r["right"] == "stated"]
        self.assertCountEqual([r["profile"] for r in rows], NAMES)
        for row in rows:
            t = self.data["results"][row["profile"]]["h1"]
            for key in ("wins", "ties", "losses"):
                self.assertEqual(t[key], int(row[key]))
            for k, num in zip(("delta", "low", "high"), [t["delta"], *t["quantiles"]], strict=True):
                self.assertEqual(Fraction(num, t["denominator"]), Fraction(row["exact_" + k]))

    def test_controls_and_loader(self):
        rows = records("controls")
        self.assertEqual(len(rows), 18)
        self.assertEqual(self.data["results"]["rnj"]["loader"], "rnj-full-attention-v1")
        for row in rows:
            k = ".".join(row[field] for field in ("arm", "margin", "target"))
            t = self.data["results"][row["profile"]]["controls"][k]
            self.assertEqual((t["n"], t["correct"]), (int(row["scheduled"]), int(row["correct"])))
            self.assertEqual(t["correct"] * 4 >= 3 * t["n"], row["at_threshold"] == "True")

    def test_synthetic_cases(self):
        javascript(r"""
            import assert from 'node:assert/strict';
            for (const flip of [0, 1]) {
              assert.equal(x.decode('"A"', flip).file, flip);
              assert.equal(x.decode('" B "', flip).file, 1 - flip);
            }
            for (const raw of ['"C"', 'null', '0', '[1]', '""', '"AB"', 'broken']) {
              assert.throws(() => x.decode(raw, 1));
            }
            const exceptions = ['KeyError','ValueError'];
            const key = x.signature('demo', exceptions, ['raises','KeyError']);
            const value = x.signature('demo', exceptions, ['raises','ValueError']);
            assert.notEqual(key, value);
            assert.throws(() => x.signature('demo', exceptions, ['raises','Other']));
            assert.throws(() => x.signature('demo', [], ['value', 1, 'bad']));
            const same = [key, key], different = [key, value];
            const project = {id:'demo', calls:[different, same, ...Array(8).fill(different)]};
            assert.throws(() => x.enumerate(project, new Map()));
            const best = {get(uid) {
              const [,arm,,,obs,rate] = uid.split('.');
              return arm === 'hidden' ? 0 : Number(obs) ^ Number(rate === '1');
            }};
            const a = x.enumerate(project, best);
            assert.deepEqual(a.stated, {worlds:320, errors:256, requested:288, passed:320, falsePass:32});
            assert.equal(a.hidden.errors, 1280);
            assert.deepEqual(a.posterior, a.stated);
            project.calls[0] = same;
            const b = x.enumerate(project, {get(uid) {
              assert.equal(uid.split('.')[4], '2');
              return 0;
            }});
            assert.deepEqual(b.stated, b.hidden);
            assert.equal(b.posterior.falsePass, 160);
            project.calls.fill(same);
            const c = x.enumerate(project, {get: () => 1});
            assert.equal(c.stated.errors, 0);
            assert.equal(c.posterior.falsePass, 0);
        """)

    def test_wrong_bytes_rejected_before_parsing(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "not-s8.zip"
            with path.open("wb") as f:
                f.truncate(ARCHIVE.stat().st_size)
            p = subprocess.run([NODE, SCRIPT, "--json", path], capture_output=True, timeout=30)
            self.assertNotEqual(p.returncode, 0)
            self.assertEqual(p.stdout, b"")
            self.assertIn(b"S8 SHA-256", p.stderr)

    def test_two_file_replay(self):
        with tempfile.TemporaryDirectory() as tmp:
            script = Path(tmp) / "verify.mjs"
            shutil.copyfile(SCRIPT, script)
            before = set(Path(tmp).iterdir())
            output = subprocess.check_output([NODE, script, "--json", ARCHIVE], cwd=tmp, timeout=30)
            self.assertEqual(self.data, json.loads(output))
            self.assertEqual(before, set(Path(tmp).iterdir()))


if __name__ == "__main__":
    unittest.main()
