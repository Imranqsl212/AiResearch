import itertools
import json
import unittest
from .toml_fixtures import strings,unique_keys,receiver,paired,tag,summaries


class FixtureTests(unittest.TestCase):
    def test_string_values_and_no_keys(self):
        s={"type":"string","value":"\r\n"}
        o={"type":s,"value":[[s],{"nested":s,"n":{"type":"integer","value":"10"}}]}
        self.assertEqual(list(strings(o)),["\r\n"]*3)
        with self.assertRaises(ValueError):
            list(strings({"type":"bad","value":"x"}))
        with self.assertRaises(ValueError):
            json.loads('{"x":1,"x":2}',object_pairs_hook=unique_keys)

    def test_non_preservation(self):
        import tomllib
        self.assertEqual(receiver(tomllib.loads,'s="a\\r\\nb"'),tag("a\r\nb"))
        self.assertEqual(receiver(tomllib.loads,'s="""a\r\nb"""'),tag("a\nb"))
        self.assertEqual(receiver(tomllib.loads,'s=false'),"type")
        self.assertTrue(receiver(tomllib.loads,'s=]').startswith("raises:"))

    def test_pairing(self):
        examples=[]
        for profile,f,m,o,r,z in itertools.product(("olmo","rnj","gemma"),"01","01","01","19","01"):
            examples.append(dict(pid="P03",arm="posterior",profile=profile,flip=f,menu=m,obs=o,rate=r,
                                 sequence=len(examples),first=z,state="valid",letter="A" if z==f else "B",physical=z))
        rows=paired(reversed(examples))
        self.assertEqual(len(rows),48)
        self.assertTrue(all((r["first_file"],r["second_file"])==(0,1) for r in rows))
        with self.assertRaises(ValueError):
            paired(examples[:-1])
        with self.assertRaises(ValueError):
            paired(examples+[examples[0]])
        examples[0]["letter"]="B"
        with self.assertRaises(ValueError):
            paired(examples)

    def test_distinct_and_repeated(self):
        groups={"a":{"p":2,"q":1},"b":{"q":1}}
        data=[dict(sha256=k,overlap=int(k=="b"),occurrences=sum(v.values()),crlf=0,wire=1,
                   tomllib_change=1,tomlkit_change=1,reader_disagreement=1,
                   tomllib_0="exact",tomllib_1="raises:Test",tomlkit_0="exact",tomlkit_1="other")
              for k,v in groups.items()]
        a,b,c,d=summaries(groups,data)
        self.assertEqual((a["distinct"],a["occurrences"],a["fixtures"],a["errors_1"]),(2,4,2,2))
        self.assertEqual((d["distinct"],d["occurrences"],d["fixtures"],d["other_1"]),(1,3,2,1))
        self.assertEqual((b["changed_occurrences"],c["changed_occurrences"]),(4,3))
