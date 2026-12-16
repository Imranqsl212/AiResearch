"""One previously unused caller input. Enter isolation before adding third-party source."""
import ast
import contextlib
import io
import json
from pathlib import Path
import runpy
import sys

ORIGINAL = Path(__file__).resolve().parents[2]/"astra_next"/"runtime_pairs"/"child.py"


def caller(name,probe,kwargs):
    if name == "click":
        from click import HelpFormatter
        cmd, args, width = (
            ("tool", "[--format json] PATH", 72),
            ("copy", "SOURCE DESTINATION [--preserve] [--dry-run] [--verbose]", 36),
            ("list", "[RÉPERTOIRE]...", 50),
            ("long-command-name", "", 42),
        )[probe]
        output = HelpFormatter(width=width)
        output.write_usage(cmd,args,**kwargs)
        return output.getvalue()
    if name == "falcon":
        from falcon.routing.converters import DateTimeConverter
        stamp = ("2020-02-29T23:30:00-0430", "2022-07-02T01:02:03+05:45",
                 "2021-09-30T06:00:00", "2023-03-01T00:00:00.125Z")[probe]
        value = DateTimeConverter(**kwargs).convert(stamp)
        return value.isoformat() if value else None
    if name == "marshmallow":
        import marshmallow as mm
        class Sample(mm.Schema):
            class Meta:
                many = True
            x = mm.fields.Integer()
        item = ([],[{"x":7},{"x":-5}],{"y":10},[{},{"x":0}])[probe]
        return Sample(**kwargs).dump(item)
    if name == "msgpack":
        from msgpack.fallback import Packer
        item = ([b"x","x"],"m"*32,b"",{"k":[1,2,3]})[probe]
        return Packer(**kwargs).pack(item).hex()
    if name == "peewee":
        import peewee as pw
        class Parent(pw.Model):
            pass
        nullable = ((),(True,False),(True,True),(False,False))[probe]
        models = []
        for j,flag in enumerate(nullable):
            field = pw.ForeignKeyField(Parent,null=flag)
            models.append(type("Link"+str(j),(pw.Model,),{"parent":field}))
        return len(list(Parent(id=1).dependencies(**kwargs)))
    if name == "pymysql":
        from pymysql.connections import Connection
        options = ({},{"charset":"utf8mb4"},{"charset":"ascii"},{"charset":"binary"})[probe]
        conn = Connection(user="fixture",defer_connect=True,**options,**kwargs)
        return conn.use_unicode
    if name == "simplejson":
        from simplejson.encoder import JSONEncoder
        value = ([float("inf")],{"k":-float("inf")},[-0.0,0.0],{"k":[2,3.5]})[probe]
        return JSONEncoder(**kwargs).encode(value)
    raise ValueError("unknown package")


def main():
    isolate = runpy.run_path(str(ORIGINAL))["isolate"]
    data = json.load(sys.stdin)
    isolate({"core":None})
    if data == {"preflight":True}:
        print('{"ready":true}',flush=True)
        return
    sys.path.insert(0,str(Path.cwd()/"src"))
    key = data["parameter"]
    file = str(Path("src",data["file"]).resolve())
    probe, choice = data["probe"],data["choice"]
    arguments = {} if choice is None else {key:ast.literal_eval(data["values"][choice])}
    seen = []
    def observe(frame,event,arg):
        if (event=="call" and frame.f_back.f_code is caller.__code__
                and frame.f_code.co_filename==file and frame.f_code.co_qualname==data["function"]
                and key in frame.f_locals):
            v = frame.f_locals[key]
            seen.append([type(v).__name__,repr(v)])
    with contextlib.redirect_stdout(io.StringIO()),contextlib.redirect_stderr(io.StringIO()):
        sys.setprofile(observe)
        try:
            result = ["ok",caller(data["project"],probe,arguments)]
        except Exception as exc:
            result = ["error",type(exc).__name__]
            if not seen and isinstance(exc,ImportError):
                result.append(getattr(exc,"name",None))
        finally:
            sys.setprofile(None)
    print(json.dumps([dict(probe=probe,choice=choice,seen=seen,observation=result)],
                     sort_keys=True,allow_nan=False),flush=True)


if __name__=="__main__":
    main()
