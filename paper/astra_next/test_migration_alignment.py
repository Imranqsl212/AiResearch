"""Cross-program agreement on full artificial schedules. No response archive is used."""
import unittest
import warnings
from .migrations import design, grade, score
from .migrations.test_migrations import dummy, event, fence
from .record import frozen, dump, obj_hash


class Alignment(unittest.TestCase):
    def test_mixed(self):
        # Fixed targets were published by the independent reader before this run.
        with warnings.catch_warnings():
            warnings.filterwarnings("ignore",category=DeprecationWarning,message="invalid escape sequence.*")
            bank = dummy()
            def serve(row):
                m = row["meta"]
                j = row["position"] % 7
                target = m["start"] ^ (j % 2)
                text = dump(dict(answer=m["labels"][target]))
                if m["mode"]=="edit":
                    text = "KEEP" if j==0 else fence(grade.excerpt(m["uid"],target,"KEEP").decode())
                text = {4:"invalid",6:fence("def other(x): return x")}.get(j,text)
                return grade.grade(row,event(text,"length" if j==5 else "stop"),bank)
            grades = {k:[serve(r) for r in frozen(design.ROSTERS/("migrate_"+k))[1]] for k in design.KEYS}
            self.assertEqual(bank.close()["distinct_insertions"],16)
            self.assertEqual(obj_hash(grades),
                             "209df19cd035c35da92de7ab91519795fe1a0aa6634444353b74367533854e17")
            fields = "rows valid identified follow kept_mass repaired_mass working_mass faulty_mass".split()
            def select(t):
                return {k:t[k] for k in fields} if "rows" in t else {k:select(v) for k,v in t.items()}
            projection = {k:select(score.summarize(v)["counts"]) for k,v in grades.items()}
            self.assertEqual(obj_hash(projection),
                             "63edcfc3d489ff67cc240bf3d1e705016453b14a29e4954a96824c97f7bba5c3")


if __name__=="__main__":
    unittest.main()
