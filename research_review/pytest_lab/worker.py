"""One offline pytest invocation on one built-in SYNTHETIC DATA example."""
from contextlib import redirect_stderr, redirect_stdout
import io
import os
from pathlib import Path
import resource
import sys

if __name__ != "__main__":
    raise RuntimeError("Start through run.py")
if not (sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and
        sys.flags.optimize==0 and sys.version_info[:3]==(3,11,18)):
    raise RuntimeError("Use an isolated CPython 3.11.18")
os.umask(0o077)
resource.setrlimit(resource.RLIMIT_CPU,(10,10))
resource.setrlimit(resource.RLIMIT_FSIZE,(2**21,2**21))
BASE=Path(__file__).resolve().parent
sys.path[:0]=[str(BASE),str(BASE/"deps")]

import cases as c
import evidence as e
import oracles as o
import pytest


class Collector:
    """A closed laboratory for the test shapes in cases.py."""
    def __init__(self, sample, which, fault, observer=e.Trace):
        self.sample,self.which,self.fault=sample,which,fault
        self.observer=observer
        self.record=sample.locked(o)
        self.rows=[]
        self.reports={}
        self.chosen=self.problem=self.trace=self.exc=None

    def pytest_collection_modifyitems(self, config, items):
        r=self.record
        self.rows=[item.nodeid for item in items]
        selected=[]
        try:
            if self.fault=="path":
                r["path"]="tests/not_the_test.py"
            elif self.fault=="name":
                r["name"]="test_absent"
            elif self.fault=="row_digest":
                r["row_sha256"]="0"*64
            elif self.fault=="call_line":
                r["call_line"]+=1
            params,call=e.frozen(r,self.sample.test)
            choices=[]
            for item in items:
                if item.path!=Path.cwd()/c.TEST or item.originalname!=r["name"]:
                    continue
                spec=getattr(item,"callspec",None)
                indices=set(spec.indices.values()) if spec is not None else {None}
                if indices=={r["row"]}:
                    choices.append(item)
            e.need(len(choices)==1 and len(set(self.rows))==len(items),"unique item")
            chosen,=choices
            if self.fault=="wrong_item":
                # Both candidate rows are True/'bool', with one identical AST hash.
                chosen=items[2]
            elif self.fault=="collected_type":
                chosen.callspec.params["x"]=1
            elif self.fault=="import":
                chosen.obj.__globals__["step"]=self.sample.files
            target=e.validate_item(chosen,r,params,self.sample.test,
                                   self.sample.files()[self.which],self.which)
            self.trace=self.observer(chosen,target,r,params,call)
            self.chosen=chosen.nodeid
            selected.append(chosen)
        except e.Unknown as exc:
            self.problem=str(exc)
        removed=[item for item in items if item not in selected]
        items[:]=selected
        if removed:
            config.hook.pytest_deselected(items=removed)

    @pytest.hookimpl(tryfirst=True)
    def pytest_runtest_setup(self, item):
        if self.fault=="setup":
            pytest.fail("fabricated setup failure")
        if self.fault=="skip":
            pytest.skip("fabricated skip")

    @pytest.hookimpl(trylast=True)
    def pytest_runtest_teardown(self, item, nextitem):
        if self.fault=="teardown":
            pytest.fail("fabricated teardown failure")

    @pytest.hookimpl(wrapper=True, tryfirst=True)
    def pytest_runtest_call(self, item):
        if self.fault=="entry_type":
            item.funcargs["x"]=1
        e.need(sys.gettrace() is None,"unexpected observer")
        sys.settrace(self.trace)
        try:
            return (yield)
        finally:
            if sys.gettrace() is not self.trace:
                self.problem="observer lost"
            sys.settrace(None)

    @pytest.hookimpl(wrapper=True)
    def pytest_runtest_makereport(self, item, call):
        report=yield
        if report.when in self.reports or report.nodeid!=self.chosen or hasattr(report,"wasxfail"):
            self.problem="phase mismatch"
        self.reports[report.when]=report.outcome
        if call.when=="call" and call.excinfo is not None:
            self.exc=call.excinfo.value
        return report

    def assess(self, exit_code):
        if self.problem:
            return "uncertain",self.problem
        if "skipped" in self.reports.values():
            return "skip","skip"
        if self.reports.get("setup")!="passed":
            return "setup","setup"
        if self.reports.get("teardown")!="passed":
            return "harness","teardown"
        if list(self.reports)!=["setup","call","teardown"] or exit_code not in (0,1):
            return "harness","phase order"
        try:
            status=self.trace.verdict(self.reports["call"],self.exc)
            e.need((exit_code==0)==(status=="pass"),"process conflict")
            return status,None if status in o.ORIGIN else status
        except e.Unknown as exc:
            return "uncertain",str(exc)

    def result(self, exit_code):
        status,reason=self.assess(exit_code)
        payload=proof=None
        if status in o.ORIGIN:
            payload=self.trace.observation
            proof={k:self.record[k] for k in o.PINNED}
            proof.update(implementation_sha256=c.digest(Path(c.PATH).read_bytes()),phase="call",
                         hits=self.trace.hits,origin=o.ORIGIN[status],verified=True,
                         observation_sha256=c.digest(e.wire(payload)))
        return dict(domain=c.DOMAIN,status=status,reason=reason,records=self.reports,items=self.rows,
                    chosen=self.chosen,exit=int(exit_code),observation=payload,proof=proof,
                    hits=0 if self.trace is None else self.trace.hits)


def main():
    name,which,fault=sys.argv[1:]
    e.need(fault=="none" or (fault in c.CONTROLS and name=="equal_types" and which=="merged"),"control")
    state=None
    observer=e.Trace
    if name.startswith("state-"):
        from state_cases import CASES, StateTrace
        state=CASES[name.removeprefix("state-")]
        sample,observer=state.pair,StateTrace
    else:
        sample=c.CASES[name]
    root=Path.cwd()
    e.need(root.parent==BASE and not any(root.iterdir()), "new empty scratch required")
    for path,data in [(c.PATH,sample.files()[which]), (c.TEST,sample.test), ("pytest.ini",b"[pytest]\n")]:
        file=root/path
        file.parent.mkdir(exist_ok=True)
        with file.open("xb") as f:
            f.write(data)
    sys.path[:0]=[str(root/"src"),str(root)]
    plugin=Collector(sample,which,fault,observer)
    args=["-q","--noconftest","--assert=plain","--import-mode=importlib","-p","no:cacheprovider",
          "--disable-plugin-autoload","-s","--tb=short","--color=no","-c","pytest.ini",c.TEST]
    log=io.StringIO()
    with redirect_stdout(log),redirect_stderr(log):
        code=pytest.main(args,plugins=[plugin])
    data=plugin.result(code)
    if (code not in (0,1,5) or (not plugin.chosen and not plugin.problem)
            or (fault=="none" and data["status"]!=sample.expected[which=="merged"])):
        raise ValueError(str(data)+"\n"+log.getvalue()[-1500:])
    if state is not None:
        e.need(data["proof"] is not None,"state requires a resolved synthetic proof")
        data["lab"]=plugin.trace.synthetic_readout(state.probe)
    print(e.wire(data).decode())


main()
