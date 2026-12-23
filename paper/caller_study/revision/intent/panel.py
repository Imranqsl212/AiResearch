"""Fixed library panel. Positions are calibration, one check, then eight test inputs.

The single check is hand-written. It does not model a distribution of tests.
Test inputs cover selected examples and boundaries, not requests in logs.
"""
from dataclasses import dataclass,asdict
import json
from pathlib import Path
from textwrap import indent

ROOT=Path(__file__).parent

@dataclass(frozen=True)
class Client:
    package: str
    imports: str
    setting: str
    options: tuple
    body: str
    inputs: list
    exceptions: tuple=()
    def source(self, option=None):
        default="" if option is None else "="+repr(self.options[option])
        return (self.imports+"\n\ndef run(x, "+self.setting+default+"):\n"+
                indent(self.body," "*4)+"\n")

def fixed():
    flags=(False,True)
    yield Client("natsort","from natsort import natsorted","reverse",flags,
        "return natsorted(x, reverse=reverse)",
        [["v10","v2"],["v1"],[],["v2","v11","v1"],["x","x"],["3","2"],["a","b","c"],
         ["p02","p2","p1"],["x100","x0"],["z","a","m"]])
    yield Client("humanfriendly","from humanfriendly import format_size","binary",flags,
        "return format_size(x, binary=binary)",
        [2048,32,0,1,999,1000,1024,1048576,10**9,2**40])
    yield Client("tomli-w","import tomli_w","multiline_strings",flags,
        "return tomli_w.dumps({'s': x}, multiline_strings=multiline_strings)",
        ["a\nb","short","","a\n","\nx","two\nnew\nlines","one\tword","a\r\nb",'q"\nx',"\\path\n2"])
    yield Client("tomlkit","import tomlkit","sort_keys",flags,
        "return tomlkit.dumps(x, sort_keys=sort_keys)",
        [{"z":1,"a":2},{"z":2,"b":3},{},{"e":2},{"a":1,"b":0},{"c":1,"a":2,"b":0},
         {"Z":1,"A":3},{"t":{"z":1,"x":2}},{"y":1,"x":"str"},{"b":2,"a":4,"c":1}])
    yield Client("json5","import json5","quote_keys",flags,
        "return json5.dumps(x, quote_keys=quote_keys)",
        [{"two words":0},{"user":1},{},{"name":"cat"},{"a-b":2},{"y":{"key":1}},
         {"k":1,"v":2},{"2":5},{"n":None},{"_x":True}])
    yield Client("tinycss2","from tinycss2 import parse_stylesheet, serialize","skip_comments",flags,
        "return serialize(parse_stylesheet(x, skip_comments=skip_comments))",
        ["/*a*/p{}","p{}","","/**/","p{/*inside*/}","b{}/*c*/","/*a*/ /*b*/",
         "x{color:red}","@media all{}","/*first*/h1{}/*last*/"])
    yield Client("html5lib","import html5lib","omit_optional_tags",(True,False),
        "return html5lib.serialize(html5lib.parse(x), omit_optional_tags=omit_optional_tags)",
        ["<p>Hi</p>","hello","","<br>","<ul><li>A<li>B</ul>","<title>Title</title>",
         "<em>a</em>","<table><tr><td>c</table>","<p>x<p>y","<!--a--><h1>T</h1>"])
    yield Client("markdownify","from markdownify import markdownify","heading_style",
        ("underlined","atx"),"return markdownify(x, heading_style=heading_style)",
        ["<h1>Hello</h1>","<b>Hi</b>","<h1>A</h1>","<h2>B</h2>","<h3>C</h3>","Text",
         "<h2>Two words</h2>","<h1>Header</h1><p>Body</p>","<h4>Four</h4>","<h1>123</h1>"])
    yield Client("idna","from idna import uts46_remap","transitional",flags,
        "return uts46_remap(x, transitional=transitional)",
        ["straße","abc","faß","normal","ς","οδός","é","a\u200db","ßß","MÜNCHEN"])
    yield Client("w3lib","from w3lib.url import canonicalize_url","keep_fragments",flags,
        "return canonicalize_url(x, keep_fragments=keep_fragments)",
        ["https://example.org/"+s for s in ("a","b#top","","a#B","?b=1&a=2#s","index.html",
                                            "#part","b?q=1","d#e-f","r#two%20words")])
    yield Client("polyline","import polyline","geojson",flags,
        "return polyline.encode(x, geojson=geojson)",
        [[[1,2]],[[0,0]],[[3,3]],[[1,0]],[[0,1],[1,0]],[[-1,2]],[[1.25,1.5]],
         [[0,0],[1,1]],[[3,-2],[0,0]],[[5,7],[5,7]]])
    yield Client("haversine","from haversine import haversine","unit",("km","mi"),
        "return round(haversine((0,0), tuple(x), unit=unit), 6)",
        [[0,1],[1,0],[0,0],[0,2],[1,1],[45,10],[90,0],[0,180],[-10,-1],[0,0.01]])
    yield Client("pathvalidate","from pathvalidate import sanitize_filename","replacement_text",
        ("","_"),"return sanitize_filename(x, replacement_text=replacement_text, platform='universal')",
        ["a:b","plain.txt","q?x.txt","a/b","ab","x*y","one two","a<>b","a|b","ok.md"])
    yield Client("webcolors","from webcolors import name_to_hex","spec",("css3","css21"),
        "return name_to_hex(x, spec=spec)",
        ["aliceblue","red","blue","navy","tomato","gold","indigo","silver","salmon","lavender"],
        ("ValueError",))
    yield Client("pyfiglet","from pyfiglet import figlet_format","font",("standard","small"),
        "return figlet_format(x, font=font)",
        ["I","O","A","B","Hi","12","?","Z","i","7"])
    yield Client("python-dotenv","from dotenv import dotenv_values\nfrom io import StringIO",
        "interpolate",(True,False),
        "return dict(dotenv_values(stream=StringIO(x), interpolate=interpolate))",
        ["A=x\nB="+d for d in ("${A}","y","$A","${A}!","1","${A}${A}","x","v${A}","${A}/t","")])
    yield Client("parse","from parse import parse","case_sensitive",flags,
        "ans = parse('ID-{:d}', x, case_sensitive=case_sensitive)\nreturn ans.fixed if ans else None",
        ["id-1","ID-2","id-5","ID-7","Id-0","iD-99","item","Id-23","ID-00","id-44"])
    yield Client("semver","from semver import Version","optional_minor_and_patch",flags,
        "return str(Version.parse(x, optional_minor_and_patch=optional_minor_and_patch))",
        ["1.2","1.2.3","2","2.0","0.0.1","5.6.7","10.4","3.1.0-alpha","1","0.1"],
        ("ValueError",))
    yield Client("dictdiffer","from dictdiffer import diff","expand",flags,
        "return list(diff({}, x, expand=expand))",
        [{"a":1,"b":2},{"x":1},{},{"x":3,"y":0},{"a":True},{"a":2,"b":0,"c":3},
         {"new":[1,2]},{"n":1,"b":False},{"a":None,"t":"a"},{"key":"value"}])
    yield Client("hjson","import hjson","sort_keys",flags,
        "return hjson.dumps(x, sort_keys=sort_keys)",
        [{"z":0,"a":1},{"b":1,"a":2},{},{"a":3},{"z":"x","a":0},{"b":1,"c":2},
         {"q":1,"b":2,"a":3},{"t":{"b":1,"a":4}},{"b":None,"a":True},{"y":0,"x":0}])
    yield Client("flatten-dict","from flatten_dict import flatten","reducer",("dot","underscore"),
        "return flatten(x, reducer=reducer)",
        [{"a":{"b":1}},{"n":0},{},{"x":{"y":2}},{"a":{"b":{"c":3}}},{"root":{"z":0,"p":1}},
         {"z":True},{"a":{"p":0},"b":1},{"user":{"name":"Q"}},{"k":"v"}])
    yield Client("dicttoxml","from dicttoxml import dicttoxml","attr_type",(True,False),
        "return dicttoxml(x, attr_type=attr_type, xml_declaration=False).decode('utf8')",
        [{"x":1},{},{"v":0},{"a":"a"},{"t":True},{"x":[1,2]},{"n":None},{"a":{}},
         {"b":{"x":1}},{"q":0.5}])
    yield Client("pypinyin","from pypinyin import lazy_pinyin, Style","tones",flags,
        "return lazy_pinyin(x, style=Style.TONE3 if tones else Style.NORMAL)",
        ["中","A","水","山","你好","北京","abc","一","大","123"])
    yield Client("python-bidi","from bidi.algorithm import get_display","base_dir",("L","R"),
        "return get_display(x, base_dir=base_dir)",
        ["a אב","abc","x א","אב z","xy","אבג","a 1 ב","1 א","ת p 2","3"])
    yield Client("prettytable","from prettytable import PrettyTable","sortby",(None,"score"),
        "t = PrettyTable(['score'])\nfor v in x:\n    t.add_row([v])\nreturn t.get_string(sortby=sortby)",
        [[1,2],[2,1],[3],[3,2,1],[1,3,2],[4,4],[5,2],[0,1,2],[7,0,1],[8,8,2]])
    yield Client("texttable","from texttable import Texttable","precision",(2,4),
        "t = Texttable()\nt.set_precision(precision)\nt.set_cols_dtype(['f'])\nt.add_row([x])\nreturn t.draw()",
        [1.23456,0.25,0,2,0.333333,-1.1,9.99999,0.0001,3.14159,10.45])
    yield Client("iso8601","from iso8601 import parse_date, UTC","assume_utc",(True,False),
        "return parse_date(x, default_timezone=UTC if assume_utc else None).isoformat()",
        ["2020-02-01","2020-02-01T08:00Z","2000-01-01","2000-01-02T01:02:03","2024-02-29",
         "2023-05-06T08:00+02:00","2020-12-24T00:00:00Z","2010-01-02T10:30","2018-09-09","2020-01-01T01:00-03:00"])
    yield Client("url-normalize","from url_normalize import url_normalize","default_scheme",("https","http"),
        "return url_normalize(x, default_scheme=default_scheme)",
        ["example.org","https://example.org/a","http://example.org","example.org/docs","example.org/a?x=2",
         "example.org:8000","example.org#b","ftp://example.org/a","example.net","www.example.com/q"])
    yield Client("sqlglot","from sqlglot import transpile","identify",flags,
        "return transpile(x, identify=identify)[0]",
        ["SELECT a","SELECT 1","SELECT x FROM t","SELECT 2","SELECT a, b","SELECT SUM(x) FROM v",
         "SELECT 1 AS y","SELECT 'a'","SELECT * FROM users","SELECT col AS val"])
    yield Client("roman","from roman import fromRoman","special_case",(True,False),
        "return fromRoman(x, special_case=special_case)",
        ["N","IV","n","I","XI","LX","CC","M","IX","XIV"],("InvalidRomanNumeralError",))

def cases():
    return {f'P{num:02}':obj for num,obj in enumerate(fixed(),1)}

def info():
    return {k:asdict(v) for k,v in cases().items()}

def canonical(x):
    # Dict insertion order is part of the payload for several serializers.
    return json.dumps(x,ensure_ascii=True,allow_nan=False,separators=(',',':'))

def files(root):
    for pid,c in cases().items():
        for opt in (None,0,1):
            source=c.source(opt)
            path=root/pid/('explicit.py' if opt is None else f'client{opt}.py')
            path.parent.mkdir(parents=True,exist_ok=True)
            path.write_text(source,encoding='utf8')
        (root/pid/'split.json').write_text(canonical({'calibration':c.inputs[0],
                  'check':c.inputs[1],'withheld':c.inputs[2:]})+'\n',encoding='ascii')
if __name__=='__main__':
    import sys
    files(Path(sys.argv[1]))
