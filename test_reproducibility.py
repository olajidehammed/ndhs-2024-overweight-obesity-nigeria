import unittest
import sys
from pathlib import Path
import numpy as np
import pandas as pd
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'code'))
from multinomial_logit import multinomial_logit_full_design

class ReproducibilityTests(unittest.TestCase):
    def test_weight_scaling(self):
        rng = np.random.default_rng(42)
        n = 1200
        x = np.c_[np.ones(n), rng.normal(size=n)]
        p = np.c_[np.ones(n), np.exp(x @ np.array([[.1,-.2],[.4,-.3]]))]
        p /= p.sum(1)[:,None]
        y = np.eye(3)[[rng.choice(3,p=q) for q in p],1:]
        w = rng.uniform(.5,2,n)
        c = np.repeat(np.arange(60),20)
        a = multinomial_logit_full_design(x,y,w,c,c//6)
        b = multinomial_logit_full_design(x,y,7*w,c,c//6)
        np.testing.assert_allclose(a[0],b[0],atol=1e-10)
        np.testing.assert_allclose(a[1],b[1],atol=1e-10)
        self.assertGreater(np.linalg.eigvalsh(a[1]).min(),0)
    def test_saved_holm(self):
        t = pd.read_csv(ROOT/'results/table2_main_model.csv')
        self.assertEqual(len(t),25)
        self.assertTrue(t.term.is_unique)
        p = t.Wald_p.to_numpy(); order = np.argsort(p)
        expected = np.empty_like(p)
        expected[order] = np.minimum(1,np.maximum.accumulate(p[order]*np.arange(len(p),0,-1)))
        np.testing.assert_allclose(t.Wald_p_Holm,expected,atol=1e-14)
        c = pd.read_csv(ROOT/'results/python_model_coefficients_unrounded.csv')
        self.assertEqual(len(c),50)
        self.assertFalse(c.duplicated(['term','outcome']).any())

if __name__ == '__main__': unittest.main()
