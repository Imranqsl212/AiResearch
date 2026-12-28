"""SYNTHETIC DATA. Partial observations of fixed pairs of invented functions."""
from dataclasses import dataclass
from cases import Example, single
from evidence import need, Trace, wire
from mutable_state import capture, post_state, readout


@dataclass(frozen=True)
class Scenario:
    pair: Example
    probe: tuple
    # First view at which the two files should be distinguishable in this lab.
    difference: str


def pair(a,b,check,write,read,first="after",both="pass"):
    return Scenario(Example(a,b,single("assert "+check),(both,both)), (write,read), first)


CASES={
    "return_input":pair("return x","return x.copy()","step([1]) == [1]",
                        ("out",),("arg",)),
    "nested":pair("return {'y':x['r']}","return {'y':x['r'][:]}",
                  "step({'r': []}) == {'y': []}",("out","y"),("arg","r")),
    "through_tuple":pair("return x[0]","return list(x[0])","step(([],)) == []",
                         ("out",),("arg",0)),
    "two_outputs":pair("a=[]\nreturn [a,a]","return [[],[]]","step(0) == [[1],[1]]",
                       ("out",0),("out",1),both="assertion"),
    "two_inputs":pair("x[1]=x[0]\nreturn True","return True","step([[],[]])",
                      ("arg",0),("arg",1)),
    "dict":pair("return x['key']","return dict(x['key'])","step({'key':{}}) == {}",
                ("arg","key"),("out",)),
    # Entry roots are numbered in preorder. For [[]], the root is 0 and its child is 1.
    "replace":pair("return []","x[0]=[]\nreturn []","step([[]]) == []",
                   ("arg",0),("prior",1),"retained"),
    "pop_and_change":pair("x.pop().append(1)\nreturn True","x.pop()\nreturn True",
                          "step([[]])",None,("prior",1),"retained"),
    "pop_and_return":pair("return x.pop()","return x.pop().copy()","step([[]]) == []",
                          ("out",),("prior",1),"retained"),
    "new_allocation":pair("return list(x)","return x.copy()","step([1]) == [1]",
                          ("out",),("arg",),"same"),
    "same_links":pair("return [x,x]","b=x\nreturn [x,b]","step([]) == [[],[]]",
                      ("out",0),("arg",),"same"),
    "value":pair("return [x]","return [x+1]","step(1)",None,("out",),"typed"),
}


class StateTrace(Trace):
    """Keep a narrow laboratory extension separate from the value-only proof."""
    def capture(self,frame,event,arg):
        super().capture(frame,event,arg)
        if frame.f_code is not self.code:
            return
        if event=="call":
            self.initial,self.objects=capture(self.entry)
        elif event=="return" and self.returned:
            self.result=arg
            self.end=post_state(self.objects,self.entry,self.result)

    def synthetic_readout(self,probe):
        need(self.returned and not self.error and self.hits==self.test_entries==1,
             "a single supported return is required")
        need(wire(self.end)==wire(post_state(self.objects,self.entry,self.result)),
             "state changed during assertion or teardown")
        # This mutation happens strictly after pytest.main has returned. It does
        # not feed the judged test, its proof or the snapshot observed on return.
        observed=readout(probe,self.objects,self.entry,self.result)
        return dict(graph={"before":self.initial,**self.end},caller=observed)
