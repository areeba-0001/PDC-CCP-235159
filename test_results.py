"""Independent small deterministic tests for grades, GPA rounding and ranks."""
from array import array
import unittest
from common import GRADE_INDEX,GP,accumulate,finalize
from serial import process as serial
from parallel import process as parallel
import numpy as np

class Tests(unittest.TestCase):
    def test_grade_boundaries(self):
        self.assertEqual([GP[m] for m in (100,85,84,80,79,75,74,70,69,65,64,60,59,55,54,50,49,0)],
                         [400,400,367,367,333,333,300,300,267,267,233,233,200,200,167,167,0,0])
    def test_ties_order_and_half_up(self):
        # GPA totals in hundredths: 390,375,375,360 and 301 (300.5 rounds up).
        data=(array("I",[0]),array("B",[0]),array("B",[1]),array("B",[0]),array("B",[1,1,1,1,2]))
        result=finalize(data,[(array("I",[390,375,375,360,601]),array("I",[1,1,1,1,2]),array("I",[0])*360)])
        self.assertEqual(result[0].tolist(),[390,375,375,360,301])
        self.assertEqual(result[1].tolist(),[0,1,2,3,4])
        self.assertEqual(result[2].tolist(),[1,2,2,4,1])
    def test_parallel_matches_and_counts(self):
        # Two students, interleaved five courses each; first is all A, second F.
        data=(array("I",[0,1]*5),array("B",[c for c in range(5) for _ in range(2)]),
              array("B",[(c+1)%4+1 for c in range(5) for _ in range(2)]),
              array("B",[100,0]*5),array("B",[1,1]))
        result=serial(data)
        self.assertEqual(result[0].tolist(),[400,0])
        self.assertEqual(int(result[3].sum()),10)
        for workers in (1,2,4,8):
            for a,b in zip(result,parallel(data,workers)): np.testing.assert_array_equal(a,b)

if __name__=="__main__": unittest.main()
