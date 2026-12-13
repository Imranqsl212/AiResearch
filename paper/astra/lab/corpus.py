"""Authored adapters. Literal fixtures separate from implementation."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Case:
    project: str
    task: str
    labels: tuple
    template: str
    settings: tuple
    fixtures: tuple

    def program(self, side):
        return self.template.replace("@", self.settings[side])+"\n"


CASES = (
    Case("CPython","emit",("sort object keys","preserve insertion order"),
         "import json\ndef transform(x):\n    return json.dumps(x, sort_keys=@)", ("True","False"),
         (({"z":3,"a":2},'{"a": 2, "z": 3}','{"z": 3, "a": 2}'),
          ({"b":1,"A":0},'{"A": 0, "b": 1}','{"b": 1, "A": 0}'),
          ({},"{}","{}"),({"two":2,"one":1},'{"one": 1, "two": 2}','{"two": 2, "one": 1}'),
          ({"a":{"q":1,"k":2}},'{"a": {"k": 2, "q": 1}}','{"a": {"q": 1, "k": 2}}'))),
    Case("CPython","totals",("include opening zero","include only accumulated values"),
         "from itertools import accumulate\ndef transform(x):\n    return list(accumulate(x, initial=@))", ("0","None"),
         (([2,-1],[0,2,1],[2,1]),([],[0],[]),([-7],[0,-7],[-7]),([0,0],[0,0,0],[0,0]),
          ([3,4,-8],[0,3,7,-1],[3,7,-1]))),
    Case("CPython","row",("quote every field","quote only where needed"),
         'import csv, io\ndef transform(x):\n    buf = io.StringIO()\n    csv.writer(buf, quoting=csv.@).writerow(x)\n    return buf.getvalue()',
         ("QUOTE_ALL","QUOTE_MINIMAL"),
         ((["a","b"],'"a","b"\r\n','a,b\r\n'),(["a,b","x"],'"a,b","x"\r\n','"a,b",x\r\n'),
          ([""],'""\r\n','""\r\n'),(['a"b','c'],'"a""b","c"\r\n','"a""b",c\r\n'),
          (["","x"],'"","x"\r\n',',x\r\n'))),
    Case("SQLite","count",("count distinct non-null values","count all non-null occurrences"),
         """import sqlite3
def transform(x):
    db = sqlite3.connect(':memory:')
    db.execute('create table t(v)')
    db.executemany('insert into t values (?)', [(i,) for i in x])
    return db.execute('select count(@v) from t').fetchone()[0]""",("distinct ",""),
         (([4,4,1],2,3),([None,0,0],1,2),([],0,0),([1,None,-1],2,2),([8,8,8,8],1,4))),
    Case("NumPy","middle",("use lower middle","use higher middle"),
         "import numpy as np\ndef transform(x):\n    return int(np.quantile(x, 0.5, method='@'))", ("lower","higher"),
         (([1,5],1,5),([3,4,8,0],3,4),([2],2,2),([-2,-1],-2,-1),([1,1,1,2],1,1))),
    Case("pandas","ranks",("dense ascending ranks","minimum ascending ranks with gaps"),
         "import pandas as pd\ndef transform(x):\n    return pd.Series(x).rank(method='@').tolist()", ("dense","min"),
         (([1,1,3],[1.,1.,2.],[1.,1.,3.]),([3,1,1],[2.,1.,1.],[3.,1.,1.]),
          ([0],[1.],[1.]),([-1,0,0,6],[1.,2.,2.,3.],[1.,2.,2.,4.]),([5,5],[1.,1.],[1.,1.]))),
)
