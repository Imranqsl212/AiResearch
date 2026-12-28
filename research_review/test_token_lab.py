"""SYNTHETIC DATA. No access to model files, staged sources, engines or networks."""
import itertools
from pathlib import Path
from random import Random
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parent))
import token_lab as t


class Streams(unittest.TestCase):
    def test_byte_table(self):
        self.assertEqual(t.word(bytes(range(256))), "".join(t.tokens.BYTE))

    def test_unicode_boundaries_without_regex(self):
        alphabet = " \n\r\t'e3ß中𝟛\u0301!"
        for n in range(1,5):
            for chars in itertools.product(alphabet, repeat=n):
                s = "".join(chars)
                shadow = "".join(t.tokens._shadow(c) for c in s)
                actual = [s[m.start():m.end()] for m in t.tokens.SPLIT.finditer(shadow)]
                self.assertEqual(list(t.segments(s)), actual, s)

    def test_known_overlap_and_special_ids(self):
        meta = t.toy()
        self.assertEqual(t.trace("abc",meta), [("abc",(256,99))])
        self.assertEqual(t.trace("aaa",meta), [("aaa",(259,))])
        self.assertEqual(t.trace("aaaa",meta), [("aaaa",(258,258))])
        self.assertEqual(t.trace(t.START+t.END,meta),
                         [(t.START,(266,)),(t.END,(267,))])
        self.assertEqual(t.trace("abc",t.toy(extra=[b"abc"])), [("abc",(266,))])

    def test_equal_length_wrong_merge_priority(self):
        meta = t.toy()
        swapped = meta | {"merges": [meta["merges"][1],meta["merges"][0],*meta["merges"][2:]]}
        other = t.trace("abc",swapped)
        self.assertEqual(other, [("abc",(97,257))])
        self.assertEqual(t.tokens._Counter(meta).count("abc"),
                         t.tokens._Counter(swapped).count("abc"))
        with self.assertRaisesRegex(ValueError,"IDs disagree"):
            t.verify_stream("abc",other,meta)

    def test_equal_length_corrupt_vocabulary_order(self):
        meta = t.toy()
        names = meta["tokens"].copy()
        names[97],names[98] = names[98],names[97]
        other = t.trace("a", meta | {"tokens": names})
        with self.assertRaisesRegex(ValueError,"IDs disagree"):
            t.verify_stream("a", other, meta)

    def test_unambiguous_frame_and_marker_roles(self):
        meta = t.toy()
        transcript = t.PREFIX + "a" + t.SUFFIX
        observed = t.trace(transcript,meta)
        self.assertIn(266,t.verify_stream(transcript,observed,meta))
        with self.assertRaisesRegex(ValueError,"framing"):
            t.verify_stream(t.PREFIX+"b"+t.SUFFIX,observed,meta)
        # Splitting a single control into its correct bytes also changes IDs.
        with self.assertRaisesRegex(ValueError,"IDs disagree"):
            t.verify_stream(t.START,[(t.START,tuple(t.START.encode()))],meta)

    def test_special_marker_or_missing_layout(self):
        for symbol in (t.START,t.END):
            msgs = t.displays()
            msgs["withheld","01"] += symbol
            with self.assertRaisesRegex(ValueError,"special marker"):
                t.audit(msgs)
        del msgs["withheld","01"]
        with self.assertRaisesRegex(ValueError,"missing layout"):
            t.audit(msgs)

    def test_roundtrip_variable_length_and_escapes(self):
        atoms = ("a","ab","bc","aab","'Re","'LL","'ſ"," x","ß","Ⅳ","』","é","\\",
                 "\r\n "," \n\r","\t!","ß","µ","ñ","ய","😀","中","𝟛","12345","🚀","\x00",
                 "00","🧩"," ","\u3000",t.START,t.END,"<|im_st",']"},',']"}]}')
        generator = Random(20261228)
        meta = t.toy()
        for _ in range(512):
            text = "".join(generator.choices(atoms,k=generator.randrange(48)))
            ids = t.verify_stream(text,t.trace(text,meta),meta)
            self.assertEqual(len(ids), t.tokens._Counter(meta).count(text))

    def test_malformed_parts_do_not_change_profiler(self):
        meta = t.toy()
        meta["tokens"][97] = "unrelated"
        self.assertIsNone(sys.getprofile())
        with self.assertRaisesRegex(ValueError,"fallback"):
            t.trace("a",meta)
        self.assertIsNone(sys.getprofile())

    def test_longest_special_first(self):
        meta = t.toy()
        meta["tokens"].append(t.START+"xx")
        meta["token_type"].append(3)
        s = t.START + "xx" + t.END
        self.assertEqual(t.verify_stream(s,t.trace(s,meta),meta),(268,267))

    def test_eight_way_decision_keeps_whole_task(self):
        out = t.exercise()
        self.assertEqual(out["origin"],"SYNTHETIC DATA")
        self.assertFalse(out["permit_acquisition"] or out["host_verified"])
        self.assertTrue(out["boundary"]["all_fit"])
        self.assertFalse(out["extra"]["all_fit"])
        self.assertEqual(list(out["boundary"]["counts"].values()),
                         [8168,8167,8167,8168,539,538,538,539])
        self.assertEqual(list(out["extra"]["counts"].values()),
                         [8169,8168,8168,8169,539,538,538,539])


if __name__ == "__main__":
    unittest.main()
