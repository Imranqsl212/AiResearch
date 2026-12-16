"""Run the standalone verifier on the sealed files and in-memory corruptions."""
import gzip
from pathlib import Path
import runpy
from types import SimpleNamespace
import unittest
from unittest.mock import patch


v = SimpleNamespace(**runpy.run_path(str(Path(__file__).with_name("verify.py"))))
IMPORT = "js_import/receipt.json.gz"
RESULTS = "js_import/results.json"
GRADES = "js_transfer/grades_t.json.gz"
NINTH = "js_compat/secondary.json.gz"


def reseal(data):
    obj = dict(data=data, sha256=v.digest(v.encode(data)))
    return gzip.compress((v.encode(obj) + "\n").encode())


class TestImportAudit(unittest.TestCase):
    def rejects(self, message, replacements):
        original = Path.read_bytes

        def read(path):
            name = str(path.relative_to(v.ROOT))
            return replacements[name] if name in replacements else original(path)

        with patch.object(Path, "read_bytes", read), self.assertRaisesRegex(ValueError, message):
            v.audit()

    def test_replay(self):
        result = v.audit()
        cells = [g["all"] for g in result["profiles"].values()]
        self.assertEqual(sum(c["n"] for c in cells), 560)
        self.assertEqual(sum(c["wrapped"] for c in cells), 66)

    def test_exact_trigger_and_import(self):
        body = v.PREFIX + "  return x;\n}\n"
        line = 'import lib from "lib";'
        installed = line + "\n\nother text\n"
        source = v.delivered("```js\n" + body + "```", "stop")
        self.assertEqual(v.restore(source, installed), line + "\n\n" + body)
        for other in (None, " " + body, body.replace("\n", "\r\n"), installed):
            self.assertIsNone(v.restore(other, installed))
        with self.assertRaisesRegex(ValueError, "incomplete"):
            v.delivered("KEEP", "length")
        with self.assertRaisesRegex(ValueError, "invalid"):
            v.delivered("```js\na\n```\n```js\nb\n```", "stop")

    def test_input_order_and_json_types(self):
        a, b = {"tags": {"z": 1, "a": True}}, {"tags": {"a": True, "z": 1}}
        args = ("runner", "binary", "C23", "source")
        self.assertNotEqual(v.execution_id(*args, a), v.execution_id(*args, b))
        v.same(a, b, "output key order")
        with self.assertRaisesRegex(ValueError, "types"):
            v.same(True, 1, "types")
        with self.assertRaisesRegex(ValueError, "duplicate"):
            v.read('{"trial": 1, "trial": 2}')

    def test_lost_or_changed_execution(self):
        data = v.receipt(v.ROOT / IMPORT)
        key, value = data["entries"].popitem()
        self.rejects("missing execution", {IMPORT: reseal(data)})
        data["entries"][key] = value
        data["entries"]["0" * 64] = value
        self.rejects("unused execution", {IMPORT: reseal(data)})

    def test_conflicting_return(self):
        data = v.receipt(v.ROOT / IMPORT)
        shared = data["entries"].keys() & v.receipt(v.ROOT / NINTH)["entries"].keys()
        data["entries"][min(shared)]["output"] = "replacement"
        self.rejects("reference bytes|conflicting executions", {IMPORT: reseal(data)})

    def test_wrong_answer_still_wrong(self):
        data = v.receipt(v.ROOT / IMPORT)
        entry = next(x for x in data["entries"].values() if x["output"] == "hue%5B%5D=red&hue%5B%5D=tan")
        entry["output"] = "a different wrong answer"
        self.rejects("raw returns changed", {IMPORT: reseal(data)})

    def test_reply_and_grade_disagree(self):
        data = v.receipt(v.ROOT / GRADES)
        row = next(g for g in data["grades"] if "source_sha256" in g)
        row["source_sha256"] = "f" * 64
        self.rejects("primary edit grade", {GRADES: reseal(data)})

    def test_altered_reply(self):
        path = "runs/js_transfer_t/events.jsonl.gz"
        events = gzip.decompress((v.ROOT / path).read_bytes())
        changed = events.replace(b"export async", b" export async", 1)
        self.assertNotEqual(changed, events)
        self.rejects("event seal", {path: gzip.compress(changed)})

    def test_changed_primary_binding(self):
        data = v.receipt(v.ROOT / IMPORT)
        data["binding"]["g"]["grades_sha256"] = data["binding"]["t"]["grades_sha256"]
        self.rejects("import binding", {IMPORT: reseal(data)})

    def test_result_attached_to_another_trial(self):
        data = v.receipt(v.ROOT / IMPORT)
        links = data["trials"]
        a = next(iter(links))
        b = next(k for k in links if links[k]["source"] != links[a]["source"])
        links[a], links[b] = links[b], links[a]
        self.rejects("import trial links", {IMPORT: reseal(data)})

    def test_shifted_ninth_link(self):
        data = v.receipt(v.ROOT / NINTH)
        next(iter(data["trials"].values()))["key"] = "0" * 64
        self.rejects("ninth trial links", {NINTH: reseal(data)})

    def test_rewritten_reports(self):
        data = v.receipt(v.ROOT / IMPORT)
        data["report"]["profiles"]["t"]["tasks"]["C23"]["restored"][0] += 1
        replacements = {RESULTS: v.encode(data["report"]).encode()}
        self.rejects("published report", replacements)
        replacements[IMPORT] = reseal(data)
        self.rejects("embedded report", replacements)


if __name__ == "__main__":
    unittest.main()
