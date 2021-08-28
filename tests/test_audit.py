import numpy as np
from engine import synthetic, run

def test_audit_reconciles_drift_and_fees_including_partial_period():
    _,x=synthetic(7,days=127,assets=3)
    for r in run(x,window=90,step=30,fee=20).values():
        np.testing.assert_array_equal(r["cutoffs"],[90,120])
        np.testing.assert_allclose(r["opening"][0],1/3)
        held=r["weights"][0]*np.prod(1+x[90:120],axis=0)
        np.testing.assert_allclose(r["opening"][1],held/held.sum())
        delta=r["weights"]-r["opening"]
        np.testing.assert_allclose(delta.sum(axis=1),0,atol=1e-9)
        turnover=np.abs(delta).sum(axis=1)/2
        np.testing.assert_allclose(r["costs"],r["path"][[0,30]]*turnover*.002)
        np.testing.assert_allclose(r["risk"].sum(axis=1),1)
