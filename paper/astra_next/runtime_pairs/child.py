"""One offline interpreter per release and patch. No generated text is executable."""
import ast
import contextlib
import io
import json
import os
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'trees'))
from child import isolate
sys.path.pop(0)


def caller(name,probe,kwargs):
    if name=='simplejson':
        from simplejson.encoder import JSONEncoder
        return JSONEncoder(**kwargs).encode([float('nan'),1.5][probe])
    if name=='msgpack':
        from msgpack.fallback import Packer
        return Packer(**kwargs).pack([b'ab','ab'][probe]).hex()
    if name=='pyyaml':
        import yaml
        out = yaml.serialize_all([yaml.ScalarNode('tag:yaml.org,2002:str',['ab','cd'][probe])],**kwargs)
        return [type(out).__name__,out.decode() if isinstance(out,bytes) else out]
    if name=='click':
        from click import HelpFormatter
        obj = HelpFormatter(width=80)
        obj.write_usage('demo',['','[FILE]'][probe],**kwargs)
        return obj.getvalue()
    if name=='attrs':
        import attr
        class Point:
            x = attr.ib(default=7)
            def __init__(self):
                self.x=12
        cls = attr.s(Point,**kwargs)
        return (cls() if probe==0 else cls(3)).x
    if name=='peewee':
        import peewee as pw
        class Parent(pw.Model):
            pass
        class Child(pw.Model):
            parent = pw.ForeignKeyField(Parent,null=bool(probe))
        return len(list(Parent(id=1).dependencies(**kwargs)))
    if name=='marshmallow':
        import marshmallow as mm
        class Sample(mm.Schema):
            class Meta:
                many = True
            x=mm.fields.Integer()
        obj = Sample(**kwargs)
        return obj.dump([[dict(x=3)],dict(x=3)][probe])
    if name=='bottle':
        import bottle
        sample = Path(os.environ['TMPDIR'])/['sample.txt','sample.json'][probe]
        sample.write_text('{}')
        bottle.request.bind({'REQUEST_METHOD':'HEAD'})
        resp = bottle.static_file(sample.name,str(sample.parent),**kwargs)
        return [resp.status_code,resp.headers.get('Content-Type')]
    if name=='pymysql':
        from pymysql.connections import Connection
        obj = Connection(user='fixture',defer_connect=True,charset=['utf8','latin1'][probe],**kwargs)
        return obj.use_unicode
    if name=='falcon':
        from falcon.routing.converters import DateTimeConverter
        dt = DateTimeConverter(**kwargs).convert(['2024-01-01T09:00:00Z','2024-01-01T09:00:00+0200'][probe])
        return dt.isoformat() if dt else None
    if name=='werkzeug':
        from werkzeug.utils import append_slash_redirect
        path = ['/abc','/abc/def'][probe]
        return append_slash_redirect({'PATH_INFO':path,'QUERY_STRING':'','REQUEST_METHOD':'GET'},**kwargs).status_code
    if name=='tqdm':
        from tqdm.std import tqdm
        buf = io.StringIO() if probe==0 else io.BytesIO()
        bar = tqdm(total=1,file=buf,bar_format='{n}/{total}',ascii=True,**kwargs)
        bar.update()
        bar.close()
        return repr(buf.getvalue())
    raise RuntimeError('no caller')


def main():
    data = json.load(sys.stdin)
    isolate({'core':None})
    sys.path.insert(0,str(Path.cwd()/'src'))
    name,parameter = data['project'],data['parameter']
    actual = str(Path('src',data['file']).resolve())
    target = data['function'].split('.')[-1]
    records = []
    for probe in (0,1):
        for choice in [None,0,1]:
            opts = {} if choice is None else {parameter:ast.literal_eval(data['values'][choice])}
            seen = []
            def observe(frame,event,arg):
                if (event=='call' and frame.f_back.f_code is caller.__code__
                        and frame.f_code.co_name==target and frame.f_code.co_filename==actual
                        and frame.f_code.co_qualname==data['function']
                        and parameter in frame.f_locals):
                    v=frame.f_locals[parameter]
                    seen.append([type(v).__name__,repr(v)])
            sys.setprofile(observe)
            with contextlib.redirect_stdout(io.StringIO()),contextlib.redirect_stderr(io.StringIO()):
                try:
                    result = ['ok',caller(name,probe,opts)]
                except Exception as exc:
                    result = ['error',type(exc).__name__]
                    if not seen and isinstance(exc,ImportError):
                        result.append(getattr(exc,'name',None))
                finally:
                    sys.setprofile(None)
            records.append(dict(probe=probe,choice=choice,seen=seen,observation=result))
    print(json.dumps(records,sort_keys=True,allow_nan=False),flush=True)


if __name__=='__main__':
    main()
