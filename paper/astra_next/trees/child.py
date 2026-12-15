"""Isolated, single-use driver for selected upstream tests. Python 3.11 on Darwin."""
import ast
import contextlib
import ctypes
import doctest
import importlib
import io
import json
import os
from pathlib import Path
import resource
import sqlite3  # Load the interpreter's SQLite library before isolation for NLTK.
import socket
import sys
import traceback

def isolate(options):
    for limit, maximum in ((resource.RLIMIT_CPU, 8), (resource.RLIMIT_FSIZE, 131072),
                           (resource.RLIMIT_NOFILE, 128), (resource.RLIMIT_CORE, 0)):
        hard = resource.getrlimit(limit)[1]
        if hard != resource.RLIM_INFINITY:
            maximum = min(maximum, hard)
        resource.setrlimit(limit, (maximum, maximum))
    roots = [Path.cwd().resolve(), Path(sys.prefix).resolve(), Path(sys.base_prefix).resolve(),
             Path('/System/Library'), Path('/usr/lib'), Path('/usr/share/zoneinfo')]
    if options['core']:
        roots.append(Path(options['core']).resolve())
    profile = '(version 1)(deny default)'
    profile += '(allow file-read-metadata '+''.join('(literal '+json.dumps(str(p))+')'
                                                   for p in roots[0].parents)+')'
    profile += '(allow file-read* ' + ''.join('(subpath '+json.dumps(str(p))+')' for p in roots)
    profile += '(literal "/dev/null")(literal "/dev/urandom")(literal "/dev/random"))'
    profile += '(allow file-write* (literal "/dev/null")(subpath '+json.dumps(os.environ['TMPDIR'])+'))'
    sandbox = ctypes.CDLL('/usr/lib/libsandbox.dylib')
    err = ctypes.c_char_p()
    if sandbox.sandbox_init(profile.encode(),0,ctypes.byref(err)):
        raise RuntimeError('isolation unavailable')
    # The unrelated GUID generator in boltons reads a host name during import.
    socket.gethostname = lambda: 'fixture'
    print('ISOLATED',flush=True)

class Monitor:
    def __init__(self,options):
        self.file = os.path.abspath(options['path'])
        self.name = options['entry']
        self.records = {}
        self.active = None

    def observe(self,frame,event,arg):
        if event=='call' and self.active is not None and frame.f_code.co_name == self.name:
            if os.path.abspath(frame.f_code.co_filename)==self.file:
                self.records[self.active]['called'] = True

    def start(self,nodeid):
        if nodeid in self.records:
            raise ValueError('duplicate test')
        self.active = nodeid
        self.records[nodeid] = {'called':False,'result':'missing'}
        sys.setprofile(self.observe)

    def stop(self):
        sys.setprofile(None)
        self.active = None

    def pytest_runtest_logstart(self,nodeid,location):
        self.start(nodeid)

    def pytest_runtest_logfinish(self,nodeid,location):
        self.stop()

    def pytest_runtest_logreport(self,report):
        if report.when=='call':
            self.records[report.nodeid]['result'] = report.outcome
        elif not report.passed:
            self.records[report.nodeid]['result'] = report.when+'_'+report.outcome

def run_doc(options,monitor):
    name = options['path'][:-3].replace('/','.')
    mod = importlib.import_module(name)
    if os.path.abspath(mod.__file__) != monitor.file:
        raise RuntimeError('wrong source')
    original = ast.parse(options['original'])
    doc = ast.get_docstring(next(n for n in original.body if isinstance(n,ast.FunctionDef)))
    cases = doctest.DocTestParser().get_examples(doc)
    env = vars(mod).copy()
    for i,ex in enumerate(cases):
        one = doctest.DocTest([ex],env,options['entry'],options['path'],0,doc)
        nodeid = options['path']+'::'+options['entry']+'::'+str(i+1)
        monitor.start(nodeid)
        f,n = doctest.DocTestRunner().run(one,clear_globs=False)
        monitor.stop()
        env = one.globs
        monitor.records[nodeid]['result'] = 'failed' if f else 'passed' if n==1 else 'missing'
    return 0

def embedded(options):
    isolate(options)
    monitor = Monitor(options)
    capture = io.StringIO()
    outcome = 'ok'
    try:
        with contextlib.redirect_stdout(capture),contextlib.redirect_stderr(capture):
            import pytest
            sys.path[:0] = [os.path.abspath('src'),os.getcwd()]
            if options['core']:
                sys.path.insert(0,options['core'])
            if options['tests']:
                ret = pytest.main(['-q','--color=no','--tb=short','--assert=plain','-s',
                    '-p','no:cacheprovider','-c','pytest-selected.ini',*options['tests']],plugins=[monitor])
            else:
                ret = run_doc(options,monitor)
            if ret not in (0,1) or not monitor.records:
                outcome = 'collection'
    except BaseException:
        traceback.print_exc(file=capture)
        outcome = 'load'
    finally:
        monitor.stop()
    if options.get('debug'):
        print(capture.getvalue()[:4096],file=sys.stderr)
    print(json.dumps(dict(status=outcome, tests=monitor.records),ensure_ascii=True,sort_keys=True),flush=True)

if __name__=='__main__':
    embedded(json.loads(sys.stdin.buffer.read()))
