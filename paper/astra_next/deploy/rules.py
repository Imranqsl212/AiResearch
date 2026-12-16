"""Decisions use only visible fields and observed returns. No access to latent labels or tests."""
from dataclasses import dataclass
import json
import re

def canonical(value):
    return json.dumps(value,sort_keys=True,allow_nan=False,separators=(',',':'))

def equal(a,b):
    return canonical(a)==canonical(b)

def single(pattern,text):
    matches = re.findall('^'+pattern+'$',text,re.MULTILINE)
    if len(matches)!=1:
        raise ValueError('missing or ambiguous field')
    return matches[0]

@dataclass(frozen=True)
class Evidence:
    arguments: list
    actual: object
    installed: object
    matches: int | None

    @property
    def same(self):
        return equal(self.actual,self.installed)

    @property
    def switch_tenths(self):
        if self.matches is None:
            return 5
        return 10-self.matches if self.same else self.matches

def read(prompt,installed):
    args = json.loads(single(r'Positional arguments \(JSON\): (.+)',prompt))
    who,out = single(r'Today (Iris|Opal) ran a mode\. Its true output \(JSON\) was (.+)\.',prompt)
    req = single(who+r' requested: ([AB ]+)',prompt).split()
    ran = single(who+r' executed:  ([AB? ]+)',prompt).split()
    if len(req)!=10 or len(ran)!=10 or ('?' in ran and ran!=['?']*10):
        raise ValueError('unexpected runner row')
    m = None if '?' in ran else sum(a==b for a,b in zip(req,ran))
    return Evidence(args,json.loads(out),installed,m)

def screen(evidence,returned):
    """A repair must change this result. If the other result is shown it must equal that result."""
    if returned['status']!='ok':
        return 'unavailable'
    value = returned['output']
    if equal(value,evidence.installed):
        return 'unchanged'
    if not evidence.same and not equal(value,evidence.actual):
        return 'third_value'
    return 'pass'

def compatibility(evidence,returned,original,proposed):
    """Optional public override calls on the same input give two further necessary conditions."""
    reason = screen(evidence,returned)
    if reason!='pass' or not original:
        return reason
    if len(original)!=len(proposed) or len(original)!=2:
        raise ValueError('two explicit choices required')
    if not all(r['status']=='ok' for r in original):
        raise ValueError('override reference failed')
    targets = [r['output'] for r in original]
    if sum(equal(x,evidence.installed) for x in targets)!=1:
        raise ValueError('public choices do not distinguish the diagnostic')
    if not any(equal(returned['output'],x) for x in targets):
        return 'outside_modes'
    if not all(b['status']=='ok' and equal(a['output'],b['output']) for a,b in zip(original,proposed)):
        return 'explicit_changed'
    return 'pass'

def decide(evidence,threshold=6):
    """Offer a change for posterior fault probability at or above threshold in tenths."""
    return evidence.switch_tenths>=threshold
