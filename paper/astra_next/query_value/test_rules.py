from itertools import product
from unittest import TestCase

from .rules import (ASK, KEEP, SWITCH, TICKETS, F, behavior, decision, fit, interval,
                    minimax, regret, ticket_policy)
from .study import owners, profile, replay_arm, to_tickets
from ..clarify import score
from ..clarify.plan import PANELS, base


class Rules(TestCase):
    def test_mandatory_silence(self):
        b,a,c = F(3,5),F(4,5),F(1,5)
        self.assertEqual(decision(b,a,c),ASK)
        self.assertEqual(decision(b,a,c,F(1,4),1),KEEP)
        self.assertIsNone(interval(a,c,F(1,4),1))
        self.assertEqual(interval(a,c,1,1),(F(1,4),F(2,3)))
        self.assertEqual(behavior(ASK,b,a,c,"repair")["loss"],F(32,100))
        self.assertEqual((behavior(ASK,b,a,c,"repair")["loss"]+
                          3*behavior(ASK,b,a,c,"fail")["loss"])/4,F(68,100))

    def test_limits(self):
        for a,c,p,d in [(0,0,1,1),(1,0,0,1),(1,0,0,0),(1,F(1,2),1,1)]:
            self.assertIsNone(interval(a,c,p,d))
        self.assertEqual(interval(1,0,1,1),(0,1))
        self.assertEqual(decision(1,1,0),ASK)
        self.assertEqual(minimax(1,1,0),SWITCH)
        self.assertEqual(minimax(0,0,0),KEEP)
        self.assertEqual(minimax(1,0,1),SWITCH)

    def test_failure_inputs(self):
        for b,a,c,p,d in [(2,1,0,1,1),(1,2,0,1,1),(1,1,-1,1,1),(1,1,0,1,0)]:
            with self.assertRaises(ValueError):
                decision(b,a,c,p,d)
        with self.assertRaises(ValueError):
            regret((0,0,0),1,1,0)

    def test_interval_proof(self):
        vals = [F(i,4) for i in range(5)]
        for a,c,p,d in product(vals,repeat=4):
            if p>d:
                continue
            rng = interval(a,c,p,d)
            for step in range(21):
                b = F(step,20)
                gain = a*b*p-c > max(0,b*p-(1-b)*d)
                self.assertEqual(rng is not None and rng[0]<b<rng[1],gain)

    def test_individual_regret(self):
        pts = [F(i,4) for i in range(5)]
        for b,a,c in product(pts,repeat=3):
            plan = minimax(b,a,c)
            loss = lambda t,k: behavior(t,b,a,c,k)["loss"]
            observed = max(loss(plan,k)-loss(ticket_policy(b,a,c,k),k) for k in TICKETS)
            self.assertEqual(observed,regret(plan,b,a,c))
            for x,y in product(pts,repeat=2):
                if x+y<=1:
                    self.assertLessEqual(observed,regret((1-x-y,x,y),b,a,c))

    def test_minimax_interior(self):
        b,a,c = F(3,5),F(4,5),F(1,5)
        plan = minimax(b,a,c)
        self.assertEqual(plan,(F(5,12),0,F(7,12)))
        self.assertEqual(regret(plan,b,a,c),F(7,60))
        self.assertLess(regret(plan,b,a,c),min(regret(x,b,a,c) for x in [KEEP,SWITCH,ASK]))

    def test_no_heldout_leakage(self):
        org = {"x":"a","y":"a","z":"b","other":"c","other2":"c"}
        grades = {(uid,s):"repair" if uid=="z" else "retain" for uid in ("z","other","other2") for s in (0,1)}
        self.assertEqual(fit(grades,org,"a"),(F(1,2),F(1,2)))
        grades["x",1] = grades["y",0] = "fail"
        self.assertEqual(fit(grades,org,"a"),(F(1,2),F(1,2)))

    def test_offers(self):
        org = owners()
        tickets = {(u,s):"repair" for u in org for s in (0,1)}
        for arm,(_,price,rate) in PANELS.items():
            table = replay_arm(tickets,org,F(rate,10),F(price,100))["totals"]
            self.assertEqual(table["ideal_rule"],table["other_owners"])
            self.assertEqual(table["ideal_rule"],table["oracle"])
            self.assertEqual(table["ideal_rule"]["mean_points"],
                             {"open":22,"cheap":F(62,5),"standard":22,
                              "expensive":30,"unavailable":30}[arm])
            self.assertEqual(table["keep"]["mean_points"],50)

    def test_recovers_frozen_totals(self):
        org = owners()
        jobs = {}
        for i,(u,s,y) in enumerate(product(org,(0,1),(0,1))):
            jobs[u,s,y] = dict(stage="ticket",trial_id=str(i),uid=u,start=s,confirmation=y,
                               valid=(i%7!=0),joint=None if i%7==0 else [0,1,None][i%3])
        arms = {}
        for arm,(_,price,rate) in PANELS.items():
            rows = [dict(uid=u,start=s,producer=z,n=n,action="ASK",price=price,availability=rate,labels="AB")
                    for u,s,z,n in product(org,(0,1),(0,1),base.MATCH)]
            arms[arm] = {"all":score.summary(rows,jobs)}
        counts = sum(t['joint']==y for (u,s,y),t in jobs.items() if s!=y)
        data = dict(arms=arms,tickets=list(jobs.values()),
                    ticket_controls={"switch":{"rows":20,"guarded":counts}})
        profile(data,org)
        with self.assertRaises(ValueError):
            to_tickets(data["tickets"][:-1],org)
        data["arms"]["standard"]["all"]["implementation"]["threshold"]["loss"] += 1
        with self.assertRaises(ValueError):
            profile(data,org)

    def test_repeated_ticket_dual(self):
        from ..query_audit import verify as alt
        from .rules import shared
        all_arms = []
        for k in PANELS:
            arm = alt.offer(k)
            value,t,actions = shared(arm)
            other,_,_ = alt.shared([alt.game(*xyz) for xyz in arm])
            self.assertEqual(value,other)
            all_arms += arm
            if k=="standard":
                self.assertEqual(value,F(31,500))
                self.assertEqual(t,F(1,2))
                self.assertEqual(actions[2],(F(19,20),0,F(1,20)))
        self.assertEqual(shared(all_arms)[0],F(53,1250))
        self.assertEqual(shared(all_arms)[0],alt.shared([alt.game(*r) for r in all_arms])[0])

    def test_weighted_games(self):
        from ..query_audit import verify as alt
        from .rules import shared
        from random import Random
        r = Random(20261215)
        for _ in range(100):
            parsed = [(F(r.randrange(11),10),F(r.randrange(11),10),F(r.randrange(13),10))
                      for _ in range(r.randrange(1,8))]
            weights = [r.randrange(1,5) for _ in parsed]
            multi = [alt.game(*params) for params,w in zip(parsed,weights) for _ in range(w)]
            self.assertEqual(shared(parsed,weights)[0],alt.shared(multi)[0])
        for params,weights in [([],[]),([(1,0,1)],[]),([(1,0,1)],[0])]:
            with self.assertRaises(ValueError):
                shared(params,weights)
