"""Check the trace payload at its HTML boundary without a browser."""
from fractions import Fraction as F
from html.parser import HTMLParser
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parent))

from records import HERE, Source, decode, instant, sha
from reviewer import html, integrity, payload, safe_script, SOURCE


class Markup(HTMLParser):
    def __init__(self):
        super().__init__()
        self.elements=[]
        self.ids=set()
        self.duplicates=[]
        self.urls=[]

    def handle_starttag(self,tag,attrs):
        attrs=dict(attrs)
        self.elements.append((tag,attrs))
        key=attrs.get("id")
        if key in self.ids:
            self.duplicates.append(key)
        if key:
            self.ids.add(key)
        self.urls.extend(attrs[k] for k in ("src","href","action") if k in attrs)


class Embedding(unittest.TestCase):
    def test_delimiters(self):
        blob={"v":"</script>\n<script>void 0</script><!--&-->\u2028\u2029","key":"\t'\""}
        text=safe_script(blob)
        self.assertNotIn("<",text)
        self.assertNotIn("&",text)
        self.assertEqual(decode(text),blob)
        m=Markup()
        m.feed(html(blob).decode())
        self.assertEqual(sum(t=="script" for t,_ in m.elements),2)
        self.assertEqual(m.duplicates,[])
        self.assertEqual(m.urls,["#work"])
        self.assertIn("work",m.ids)

    def test_local_only(self):
        text=html({}).decode()
        for path,kind in (("layout.css","style"),("decisions.js","script")):
            content=(SOURCE/path).read_text(encoding="utf8")
            self.assertIn(kind+"-src '"+integrity(content)+"'",text)
        self.assertIn("default-src 'none'",text)
        self.assertIn("connect-src 'none'",text)
        self.assertNotIn("unsafe-inline",text)
        for word in (".innerHTML","document.write(",".outerHTML","fetch(","XMLHttpRequest"):
            self.assertNotIn(word,text)

    def test_recover_text(self):
        data={"c":"\u2028","v":["\r\n","\\r\\n",0,False,True,"\\",None,{}]}
        raw=html(data).decode().split('id="evidence">')[1].split("</script>")[0]
        self.assertEqual(data,decode(raw))


class TraceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with Source() as src:
            cls.data=payload(src)

    def test_example(self):
        proj=self.data["projects"]["P03"]
        self.assertEqual(proj["inputs"][7],'"a\\r\\nb"')
        self.assertFalse(decode(proj["calls"][7]["read"])["native_equal"])
        self.assertEqual(proj["pair"],["olmo",1683,1727])
        for i,reply,chosen,loss in ((1686,'"A"',0,F(3,40)),(1689,'"B"',1,F(27,40))):
            journal=self.data["lanes"]["main"]["olmo"]
            start,terminal,choice,score=journal["records"][i-1]
            self.assertEqual(decode(terminal)["result"]["reply"],reply)
            self.assertEqual(decode(start)["i"],i)
            self.assertEqual(decode(terminal)["start"],sha(start.encode()))
            self.assertEqual(choice,chosen)
            self.assertEqual(F(score[1]),loss)

    def test_replay_is_later_and_separate(self):
        direct=self.data["replay"]
        data=direct["text"].encode()
        self.assertEqual(data,(HERE/"evidence/dispatch.jsonl").read_bytes())
        self.assertEqual(sha(data),direct["digest"])
        positions=set()
        adjusted=0
        for i,line in enumerate(data.splitlines(),1):
            batch=decode(line)
            self.assertLess(instant("2026-12-22T21:30:00Z"),instant(batch["started"]))
            self.assertLessEqual(instant(batch["started"]),instant(batch["ended"]))
            if i<=3:
                self.assertEqual((batch["profile"],batch["exit"]),("core",1))
                continue
            profile=batch["profile"]
            rows=self.data["lanes"]["main"][profile]["records"]
            for n,file,ids in batch["report"]["decisions"]:
                self.assertNotIn((profile,n),positions)
                positions.add((profile,n))
                self.assertEqual(file,rows[n-1][2])
                self.assertIsNotNone(rows[n-1][3])
                self.assertEqual(len(ids),9)
                adjusted+=profile=="rnj"
        self.assertEqual(len(positions),direct["count"])
        self.assertEqual((len(positions),adjusted),(4788,1596))

    def test_validity_and_controls(self):
        total=invalid=main=controls=0
        for mode,channels in self.data["lanes"].items():
            for k,c in channels.items():
                self.assertEqual(len(c["records"]),len(self.data["schedules"][mode]))
                for a,b,choice,score in c["records"]:
                    total+=1
                    main+=mode=="main"
                    controls+=mode=="main" and score is None
                    if choice is None:
                        self.assertEqual((mode,k),("reason","think"))
                        invalid+=1
                        if score:
                            self.assertEqual(score[1:],["1","0","0"])
        self.assertEqual((total,invalid,main,controls),(14534,394,6228,1440))


if __name__=="__main__":
    unittest.main()
