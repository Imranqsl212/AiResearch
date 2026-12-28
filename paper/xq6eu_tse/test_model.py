"""Offline boundary tests for registry evidence, message framing, and repeats."""
from copy import deepcopy
from pathlib import Path
import struct
import sys
from types import SimpleNamespace
import unittest
from unittest.mock import patch

sys.path.insert(0,str(Path(__file__).resolve().parent))

from design import Task
import gguf_read as gg
import model_metadata as registry
from records import decode, HERE
from repeat_effects import counts
from token_lengths import BYTE, CounterBPE, LLAMA, completion_prefix, framing, histogram


def string(s):
    return struct.pack("<Q",len(s))+s.encode()


def small(key="key"):
    return (struct.pack("<4sIQQ",b"GGUF",3,1,2)+string(key)+struct.pack("<IIQ",9,7,3)
            +b"\x00\x01\x00"+string("name")+struct.pack("<I",8)+string("toy"))


def vocabulary(gemma):
    if gemma:
        tokens=["<bos>","a","b","▁","ab","\n","\n\n"]
        types=[3,1,1,1,1,1,1]
    else:
        tokens=["<s>","a","b","Ġ","ab","Ġa","c","abc"]
        types=[3,1,1,1,1,1,1,1]
    props=dict(tokens=tokens,token_type=types,model="gemma4" if gemma else "gpt2",pre="llama-bpe",
               scores=list(map(float,range(len(tokens)))),add_bos_token=gemma,merges=["a b","Ġ a"])
    return {"tokenizer.ggml."+k:v for k,v in props.items()}


class MetadataTests(unittest.TestCase):
    def test_exact_headers_and_duplicates(self):
        self.assertEqual(gg.parse(small()),(1,dict(key=[False,True,False],name="toy")))
        for b in (small()+b"X",small()[:-1],b"A"+small()[1:],small("name")):
            with self.assertRaises(ValueError):
                gg.parse(b)

    def test_limited_read_ahead(self):
        raw=small()+b"Z"*24
        requests=[]
        def part(a,b):
            requests.append((a,b))
            return raw[a:b+1]
        p=gg.Prefix(part)
        p.metadata()
        self.assertEqual(requests[0],(0,23))
        self.assertEqual(p.at,len(small()))
        self.assertLessEqual(requests[-1][1]+1,len(raw))
        with self.assertRaises(ValueError):
            p.take(gg.CHUNK+1)

    def test_inconsistent_content_range(self):
        resp=SimpleNamespace(returncode=0,stdout=b"abc\n200 bytes 0-2/30000000")
        with patch("gguf_read.subprocess.run",return_value=resp):
            with self.assertRaisesRegex(ValueError,"Content-Range"):
                gg.fetch("https://example.invalid",0,2,30000000)
            resp.stdout=b"abc\n206 bytes 1-3/30000000"
            with self.assertRaises(ValueError):
                gg.fetch("https://example.invalid",0,2,30000000)
            resp.stdout=b"abc\n206 bytes 0-2/30000000"
            self.assertEqual(gg.fetch("https://example.invalid",0,2,30000000),b"abc")

    def test_score_numbers_and_template_exclusion(self):
        fields=vocabulary(False)
        fields["tokenizer.chat_template"]="drop"
        obs=gg.token_fields(fields)
        self.assertNotIn("tokenizer.chat_template",obs)
        self.assertIs(type(obs["tokenizer.ggml.scores"][2]),int)
        fields["tokenizer.ggml.scores"][0]=0.25
        with self.assertRaises(ValueError):
            gg.token_fields(fields)

    def test_metadata_fingerprints(self):
        original=decode(gg.BLOBS.read_bytes())
        self.assertEqual(gg.validate(original),32038582)
        for field,value in (("first65536","0"*64),("tokenizer_info","0"*64),
                            ("mask",[0]*32),("ranges",[[0,23],[25,3000]])):
            copy=deepcopy(original)
            copy[1][field]=value
            with self.assertRaises(ValueError):
                gg.validate(copy)

    def test_drift(self):
        data=decode(registry.RECEIPT.read_bytes())
        self.assertEqual(len(registry.validate(data)),8)
        self.assertEqual(len(list(registry.facts())),13)
        next(x for x in data if x["kind"]=="params")["json_text"]+=" "
        with self.assertRaisesRegex(ValueError,"SHA-256"):
            registry.validate(data)


class CountsTests(unittest.TestCase):
    def test_bpe_pieces_and_special(self):
        o=CounterBPE(vocabulary(False))
        # The leading-space piece is absent. Rank zero merges a+b before the space+a candidate.
        self.assertEqual(o.count("<s>ab abc"),5)
        self.assertEqual(o.count("abc"),1)
        self.assertEqual(o.count("ab a"),2)
        self.assertEqual(len(set(BYTE)),256)
        self.assertEqual(LLAMA.findall("א中 ß 1234.\n"),["א中"," ß"," ","123","4",".\n"])
        with self.assertRaises(ValueError):
            o.count("λ")

    def test_gemma_boundaries(self):
        g=CounterBPE(vocabulary(True))
        prefix,suffix=framing("gemma",{})
        self.assertEqual(completion_prefix("gemma",prefix,True),"<|turn>user\n")
        self.assertEqual(g.count("<bos>ab a\n\n"),6)
        self.assertEqual(g.count("ab a\n\n"),5)
        self.assertIn("model",suffix)
        with self.assertRaises(ValueError):
            completion_prefix("gemma",prefix,False)

    def test_regression_counts(self):
        self.assertEqual(histogram([-1,0,0,1]),"-1:1 0:2 1:1")
        table=(HERE/"results/token_lengths.csv").read_text()
        self.assertIn("main,gemma,2076,0,103,357,0,8:2076,0,-1:2076,2076,0:2076",table)
        self.assertEqual(len(table.splitlines()),14)

    def test_repeat_arithmetic(self):
        c=SimpleNamespace(tests=[(0,1)]*5+[(0,0)]*3,checks=(0,0))
        t=Task("P17","stated",0,0,0,9)
        self.assertEqual(counts(c,t,0),(5,1))
        self.assertEqual(counts(c,t,1),(45,9))
        for i in (0,1):
            self.assertEqual(counts(c,t._replace(arm="hidden",rate=-1),i),(25,5))
        c.checks=(0,1)
        self.assertEqual(counts(c,t,1),(45,0))


if __name__=="__main__":
    unittest.main()
