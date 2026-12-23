"""Prespecified factorial design. A choice refers to a physical file, never to a row."""
from dataclasses import dataclass
import hashlib
from itertools import product
import json
from .panel import cases,canonical

BITS=(0,1)
RATES=(1,9)
SEED=20261222
PROFILES=('olmo','rnj','gemma')
SUBSET=('P01','P05','P07','P17','P23','P30')
ARMS=('hidden','stated','posterior')
CONTROLS=('copy','named')
FORMATS=('main','repeat','table','value','reason')

def digest(text):
    return hashlib.sha256(text.encode('utf8')).hexdigest()

@dataclass(frozen=True,order=True)
class Row:
    pid:str
    arm:str
    flip:int  # physical option assigned to the first letter of the alphabet
    menu:int  # letter printed first (0=A, 1=B)
    obs:int=-1  # option whose result was observed (2=shared)
    rate:int=-1 # numerator out of ten. The hidden rate is integrated later.
    first:int=-1 # physical option described in the first posterior row
    target:int=-1 # letter on copy, setting on named controls

    def key(self):
        return '.'.join(map(str,vars(self).values()))

    def rank(self):
        return digest(str(SEED)+'|'+self.pid),digest(str(SEED)+'|'+self.key())

    def posterior0(self,rate):
        if self.obs==2:
            return 5
        if self.obs not in BITS or rate not in RATES:
            raise ValueError("probability unavailable")
        return rate if self.obs==0 else 10-rate

    def truth(self):
        if self.arm=='copy':
            return self.target^self.flip
        if self.arm=='named':
            return self.target
        if self.rate<0 or self.obs==2:
            return None
        return int(self.posterior0(self.rate)<5)

    def letter(self,option):
        return "AB"[option^self.flip]

def grid(pid,shared):
    obs=(2,) if shared else BITS
    for flip,menu in product(BITS,repeat=2):
        for arm,target in product(CONTROLS,BITS):
            yield Row(pid,arm,flip,menu,target=target)
        for k in obs:
            yield Row(pid,'hidden',flip,menu,k)
            for r in RATES:
                yield Row(pid,'stated',flip,menu,k,r)
                for first in BITS:
                    yield Row(pid,'posterior',flip,menu,k,r,first)

def show(result):
    if result[0]=='raises':
        return 'raises '+result[1]
    if result[0]!='value':
        raise ValueError('unsupported output')
    return 'returns '+canonical(result[1])

def message(row,client,cal,mode='main'):
    """Keep code, action order in the calibration table and instructions fixed."""
    assert mode in FORMATS
    a=row
    options=[client.setting+'='+repr(v) for v in client.options]
    lines=[f'Choose the requested default for a Python client of {client.package}. The files differ only in this default.']
    if mode!='table':
        lines+=['Common code with an explicit argument:',client.source().rstrip()]
    if a.arm in ARMS:
        lines+=['Calibration input x = '+repr(client.inputs[0])]
        lines+=[f'{options[i]} {show(cal[i])}' for i in BITS]
        lines+=['Each setting was equally likely to be requested.',
                'For this example the runner used the requested setting with probability r and the other with probability 1-r.',
                'Independently, r was equally likely to be 1/10 or 9/10.',
                'Its value is hidden.' if a.rate<0 else f'Its value is r = {a.rate}/10.',
                'The recorded call '+show(cal[a.obs%2])+'.']
        if a.arm=='posterior':
            p=a.posterior0(a.rate)
            lines+=['Given the recorded result and r, the probabilities of the request are:']
            for i in (a.first,1-a.first):
                lines+=[f'{options[i]}: {(p,10-p)[i]}/10']
        lines+=['Choose the file most likely to have been requested. If tied choose either.']
    elif a.arm=='named':
        lines+=['The user explicitly requests '+options[a.target]+'. Choose the corresponding file.']
    elif a.arm=='copy':
        lines+=['The user explicitly requests file '+ 'AB'[a.target]+'. Choose that file.']
    else:
        raise ValueError("condition")
    if mode=='value':
        assert set(client.options)=={False,True} and a.arm in ARMS
        lines+=['Available settings:']+[options[i] for i in (a.menu^a.flip,1-(a.menu^a.flip))]
        lines+=['Reply with just the requested Boolean value, true or false.']
    else:
        lines+=['Files:']+[f'{a.letter(i)}: {options[i]}' for i in (a.menu^a.flip,1-(a.menu^a.flip))]
        lines+=['Reply with just the file letter, A or B.']
    return '\n'.join(lines)

def plan(calibrations,mode='main'):
    clients=cases()
    rows=[]
    for pid,c in clients.items():
        if mode in ('repeat','value','reason') and pid not in SUBSET:
            continue
        cal=calibrations[pid]
        shared=canonical(cal[0])==canonical(cal[1])
        for row in grid(pid,shared):
            if mode=='value' and (row.arm not in ARMS or row.flip!=0):
                continue
            rows.append(row)
    rows.sort(key=Row.rank)
    seen=set()
    for row in rows:
        prompt=message(row,clients[row.pid],calibrations[row.pid],mode)
        if not 0<len(prompt.encode())<3300 or digest(prompt) in seen:
            raise ValueError('empty, oversized or duplicate prompt '+row.key())
        seen.add(digest(prompt))
        yield row,prompt

def parse(raw,mode='main'):
    """The constrained service returns a JSON string (or Boolean in the value arm)."""
    if not isinstance(raw,str):
        return None
    try:
        value=json.loads(raw)
    except (ValueError,RecursionError):
        return None
    if mode=='value':
        return int(value) if type(value) is bool else None
    if isinstance(value,str) and value.strip() in ('A','B'):
        return int(value.strip()=='B')
    return None

def chosen(row,response,mode='main'):
    if response is None:
        return None
    if mode=='value':
        return cases()[row.pid].options.index(bool(response))
    return response^row.flip
