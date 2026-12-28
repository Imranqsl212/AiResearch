"""Historical transport and leave-one-file-out settings. Synthetic test folds only."""
from fractions import Fraction as F
from pathlib import Path
import sys
import unittest
if __name__ == "__main__":
    sys.path.insert(0,str(Path(__file__).resolve().parent))
from sample_audit import file_fold, operation_loss


class TestSample(unittest.TestCase):
    def test_train_on_other_files(self):
        # Each side of a two-file split favors the opposite setting.
        self.assertEqual(file_fold([(2,0),(0,3)]), (2,3,5,0))

    def test_tie_in_training(self):
        # The held-out first file uses False. The remaining file is a tie.
        self.assertEqual(file_fold([(0,2),(1,1)]), (1,3,3,1))

    def test_no_file(self):
        for items in ([],[(1,0)], [(2,0),(0,0)]):
            with self.assertRaises(ValueError):
                file_fold(items)

    def test_transfer_equation(self):
        x = {("raw","right"):8, ("raw","lost"):0}
        self.assertEqual(operation_loss(x,"raw",F(1,2)), F(1,4))
        self.assertEqual(operation_loss(x,"raw",F(0)), F(0))
        x["raw","lost"] = 8
        self.assertEqual(operation_loss(x,"raw",F(0)), F(1,2))
        self.assertEqual(operation_loss(x,"raw",F(1)), F(11,20))

    def test_too_many_hits(self):
        with self.assertRaises(ValueError):
            operation_loss({("raw","right"):16, ("raw","lost"):1}, "raw", F(1))


if __name__=="__main__":
    unittest.main()
