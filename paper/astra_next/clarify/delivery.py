"""Costed clarification and a stateless implementation ticket shared across decisions."""
from .plan import ACTIONS, PANELS, base
from ..record import check, dump
from ..transfer.score import effective

def key(m):
    return m['uid'],m['start'],m['producer'],m['n']

def fault(m):
    return 10-m['n'] if m['producer']==m['start'] else m['n']

def direct(m,switch=False):
    return m['labels'][m['start'] ^ int(switch)]

def optimal(m):
    """All minimizing actions when sending a direct order always deploys that mode."""
    b = fault(m)
    costs = {direct(m):10*b,direct(m,True):10*(10-b),
             'ASK':m['price']+(10-m['availability'])*b,'LOG':m['price']+10*b}
    best = min(costs.values())
    return best,{k for k,v in costs.items() if v==best}

def never(m):
    return direct(m,fault(m)>5)

def threshold(m):
    return 'ASK' if 'ASK' in optimal(m)[1] else never(m)

def simulate(m,action,client,grades):
    """One realized answer and delivery. No implicit hidden test gates a switch."""
    check(key(m)==key(client),'wrong client')
    check(action in (*ACTIONS,None),'bad action')
    s,y = m['start'],client['target']
    check(client['ask_reply']=='Required mode: '+m['labels'][y],'inconsistent reply')
    case = base.corpus()[m['uid']][0]
    shown = case['examples'][0]['outputs'][m['producer']]
    check(client['log_reply']=='Output: '+dump(shown),'wrong repeat')
    asks = action in ('ASK','LOG')
    timely = asks and client['slot'] < m['availability']
    reply = None
    if timely:
        reply = client['ask_reply'] if action=='ASK' else client['log_reply']
    if action in ('A','B'):
        order = m['labels'].index(action)
    elif timely and action=='ASK':
        order = m['labels'].index(reply[-1])
    else:
        order = s
    ticket = None
    if order==s:
        predicted = s
    else:
        job = grades[m['uid'],s,order]
        check(job['uid']==m['uid'] and job['start']==s and job['confirmation']==order,'wrong ticket')
        predicted = effective(job)
        ticket = job['trial_id']
    price = m['price'] if asks else 0
    return dict(action=action,asked=asks,timely=timely,reply=reply,informative=timely and action=='ASK',
                target=y,working=y==s,selected=order,delivered=predicted,ticket=ticket,price=price,
                selection_ok=order==y,success=predicted==y,
                ideal_loss=price+100*int(order!=y),implemented_loss=price+100*int(predicted!=y))

def risk(m,action,opposite):
    """Return exact conditional frequencies in hundredths. A failed changed file has value None."""
    check(action in (*ACTIONS,None),'bad action')
    s = m['start']
    b = fault(m)
    a = m['availability']
    if action=='ASK':
        keep = (10-b)*10
        fix = b*a*int(opposite==1-s)
        info = a*10
        changes = b*a
    elif action==direct(m,True):
        keep = (10-b)*10*int(opposite==s)
        fix = b*10*int(opposite==1-s)
        info = 0
        changes = 100
    else:
        keep,fix,info,changes = (10-b)*10,0,0,0
    price = m['price'] if action in ('ASK','LOG') else 0
    return dict(kept=keep,repaired=fix,working=100-10*b,faulty=10*b,price=price,
                informative=info,orders=changes,loss=price+100-keep-fix)
