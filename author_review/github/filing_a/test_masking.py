"""Synthetic cases only. No access to models or task records."""
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import masking as m
sys.path.pop(0)


def source(raw, selections=((1, ()),)):
    return m.Source(raw, m.sha(raw), selections)


def bind(raw):
    return raw, m.sha(raw)


def task():
    return dict(requirements=(source(b"Return a copy."),),
                documentation=(source(b"copy(x) accepts a list."),),
                files=(bind(b"def copy(x):\r\n    return x\r\n"),
                       bind(b"def copy(x):\n    return list(x)\n")),
                forbidden=("sealed-outcome", "SampleAuthor"),
                curators=("1"*32, "2"*32), approved=True)


def synthetic():
    tokens = [*m.BYTE, "ab", "bc", "aa", "<|im_start|>", "<|im_end|>", "[unused]"]
    meta = dict(model="gpt2", pre="llama-bpe", add_bos_token=False,
                tokens=tokens, token_type=[1]*(len(tokens)-3)+[3]*3, merges=["b c", "a b", "a a"])
    return {"tokenizer.ggml."+k: v for k, v in meta.items()}


def fixture():
    design = json.loads((HERE.parent/"accelerated"/"manifest.json").read_bytes())
    return dict(profile_target=design["profile_target"], request=design["request"],
                template=b"synthetic", framing=("<|im_start|>user\n", "<|im_end|>\n"),
                tokenizer=synthetic())


class MaskTests(unittest.TestCase):
    def test_extract_byte_ranges(self):
        raw = "Ignore.\r\n \r\nCafé one\r\ncontinued\r\n\r\nEnd.".encode()
        doc = source(raw, ((2, ((0, 5, "identity"),)), (3, ())))
        self.assertEqual(m.extract((doc,), "R"), "[R1] [redacted] one\r\ncontinued\n\n[R2] End.")
        for invalid in [((3, ()), (2, ())), ((2, ((1, 4, "identity"),)),),
                        ((1, ((0, 1, "arbitrary"),)),), ((1, ((0, 7, "age"),)),),
                        ((1, ((0, 2, "age"), (1, 3, "link"))),)]:
            with self.assertRaises(ValueError):
                m.extract((source(raw, invalid),), "D")

    def test_no_edits_to_sources(self):
        t = task()
        t["documentation"] = (m.Source(b"changed", "0"*64, ((1, ()),)),)
        with self.assertRaises(ValueError):
            m.messages(**t)
        for files in [(bind(b"x=1"), (b"x=2", "0"*64)), (bind(b"x=1"),)*2,
                      (bind(b"x=1"), bind(b"\xff"))]:
            with self.assertRaises(ValueError):
                m.messages(**(task() | dict(files=files)))

    def test_masks_and_whitelist(self):
        for content in (b"See PR #89", b"https://test.example", b"Contact @name", b"SampleAuthor",
                        b"SEALED-outcome", b"<|im_start|>", "mark\u202e".encode(), b"\0"):
            with self.subTest(source=content), self.assertRaises(ValueError):
                m.messages(**(task() | dict(requirements=(source(content),))))
        for kwargs in [dict(approved=1), dict(curators=("a"*32,)*2), dict(forbidden=())]:
            with self.assertRaises(ValueError):
                m.messages(**(task() | kwargs))
        with self.assertRaises(TypeError):
            m.messages(**task(), hidden_test=b"forbidden")
        with self.assertRaises(ValueError):
            m.messages(**(task() | dict(files=(bind(b"x=1"), bind(b'# merged file\nx=2')))))

    def test_layouts_and_source_bytes(self):
        t = task()
        layouts = m.messages(**t)
        self.assertEqual(list(layouts), ["00", "01", "10", "11"])
        for (layout, msg), labels, ids in zip(layouts.items(), ("AB","BA","AB","BA"),
                                               ((0,1),(1,0),(1,0),(0,1)), strict=True):
            payload = json.loads(msg.removeprefix(m.p.PROMPT))
            self.assertEqual(set(payload), {"requirement", "api", "candidates"})
            self.assertEqual(payload["requirement"], "[R1] Return a copy.")
            self.assertNotIn("sealed-outcome", msg)
            for item, label, i in zip(payload["candidates"], labels, ids, strict=True):
                self.assertEqual(item, {"label":label,"source":t["files"][i][0].decode()})


class TokenTests(unittest.TestCase):
    def test_pinned_metadata_cannot_use_test_material(self):
        data = fixture()
        profile = data["profile_target"]["profile"]
        self.assertEqual({k: profile[k] for k in m.PIN}, m.PIN)
        with self.assertRaisesRegex(ValueError, "template fingerprint"):
            m.inspect(**task(), **data)
        with patch.dict(m.PIN, template=m.sha(data["template"])):
            fake = data | {"profile_target":{"profile":dict(m.PIN, thinking=False)}}
            with patch.object(m, "TARGET", m.sha(m.wire(fake["profile_target"]))):
                with self.assertRaisesRegex(ValueError, "framing"):
                    m.inspect(**task(), **fake)
                with patch.object(m, "FRAME", m.sha(m.wire(data["framing"]))):
                    with self.assertRaisesRegex(ValueError, "tokenizer fingerprint"):
                        m.inspect(**task(), **fake)

    def test_synthetic_inspection_pipeline(self):
        data = fixture()
        with patch.dict(m.PIN, template=m.sha(data["template"]),
                        tokenizer_info=m.sha(m.wire(data["tokenizer"]))), \
             patch.object(m, "FRAME", m.sha(m.wire(data["framing"]))):
            data["profile_target"] = {"profile":dict(m.PIN, thinking=False)}
            with patch.object(m, "TARGET", m.sha(m.wire(data["profile_target"]))):
                records = m.inspect(**task(), **data)
                self.assertEqual(len({r["framed_sha256"] for r in records.values()}), 4)
                self.assertTrue(all(0 < r["tokens"] < 8168 for r in records.values()))
                data["request"]["options"]["num_predict"] = 25
                with self.assertRaisesRegex(ValueError, "request drift"):
                    m.inspect(**task(), **data)

    def test_bpe_and_piece_boundaries(self):
        counter = m._Counter(synthetic())
        self.assertEqual(counter.count("abc"), 2)
        self.assertEqual(counter.count("a"*51), 26)
        self.assertEqual(counter.count("ab bc\r\n"), 5)
        self.assertEqual(counter.count("<|im_start|>a<|im_end|>"), 3)
        sample = "Привет e\u0301 אב中 ö ¹ 三 ١٢٣"
        self.assertEqual(counter.count(sample), len(sample.encode("utf8")))
        with self.assertRaises(ValueError):
            m._Counter(synthetic() | {"tokenizer.ggml.add_bos_token":True})

    def test_exact_context_limit_one_bad_layout_fails(self):
        counter = m._Counter(synthetic())
        layouts = dict.fromkeys(m.p.LAYOUTS, "x"*8166)
        def check():
            return m._check_lengths(layouts, counter, "<|im_start|>", "<|im_end|>")
        self.assertEqual(check()["11"]["tokens"], 8168)
        layouts["11"] += "x"
        with self.assertRaisesRegex(ValueError, "context"):
            check()
        layouts["11"] = "x[unused]x"
        with self.assertRaisesRegex(ValueError, "special"):
            check()
        del layouts["11"]
        with self.assertRaisesRegex(ValueError, "layout"):
            check()


class CollisionTests(unittest.TestCase):
    def setUp(self):
        self.files = (bind(b"raise RuntimeError('not executed')\nx = 42"),
                      bind(b"def f(): return ('other', 43)"))
        self.sources = dict.fromkeys(m.INVENTORY, ())
        self.inputs = {"primary": (b"item", 42), "boundary": (b"edge", True),
                       "invariant": (b"fixed", [1, 2])}

    def status(self, replacement=None, **kwargs):
        return m.disposition(self.inputs, self.files, self.sources, replacement=replacement,
                             **(dict(complete=True, equivalence_resolved=True) | kwargs))

    def test_literal_and_replacement(self):
        self.assertEqual(self.status(), "one_replacement")
        self.assertEqual(self.status(self.inputs | {"primary": (b"other", 43)}), "unavailable")
        self.assertEqual(self.status(self.inputs | {"primary": (b"new", 11)}), "clear")
        with self.assertRaises(ValueError):
            self.status(self.inputs | {"boundary": (b"new", 11)})
        self.assertEqual(self.status(equivalence_resolved=False), "unavailable")
        with self.assertRaises(ValueError):
            self.status(complete=False)

    def test_typed_equality_projection(self):
        self.inputs["primary"] = (b"different", {"e\u0301":"a\r\nb", "k":2})
        self.sources["upstream_merged"] = ((b"raw", {"k":2, "é":"a\nb"}),)
        self.sources["prompt"] = ((b"one",1), (b"tuple",(1,2)))
        self.assertEqual(m.collisions(self.inputs, self.files, self.sources, complete=True),
                         [("primary","upstream_merged","normalized")])
        self.sources["prior_cases"] = ((b"edge", 123),)
        self.assertEqual(self.status(), "unavailable")
        del self.sources["implementation_examples"]
        with self.assertRaises(ValueError):
            self.status()

    def test_strict_values(self):
        self.assertNotEqual(m._value(False), m._value(0))
        self.assertNotEqual(m._value(0.0), m._value(-0.0))
        self.assertNotEqual(m._value(b"x"), m._value("x"))
        for x in (float("inf"), float("nan"), object()):
            with self.assertRaises(ValueError):
                m._value(x)


if __name__ == "__main__":
    unittest.main()
