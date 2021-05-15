import datetime as dt
import numpy as np
import pytest
from engine import estimates, posterior, synthetic, prices, run, weights, METHODS


def test_prices():
    days=[str(dt.date(2020,1,1)+dt.timedelta(days=i)) for i in range(181)]
    csv="Date,A,B\n"+"\n".join(f"{d},100,{100+i}" for i,d in enumerate(days))
    names,r=prices(csv.encode())
    assert names==["A","B"] and r.shape==(180,2) and r[0,1]==pytest.approx(.01)
    for a,b in [("A,B","A,a"),("100,100","0,100"),("100,100","NaN,100"),(days[1],days[0]),("A,B","=1,B")]:
        with pytest.raises(ValueError):
            prices(csv.replace(a,b).encode())


def test_models():
    _,x=synthetic()
    mu,s=estimates(x,.35)
    assert np.linalg.eigvalsh(s).min()>0
    assert np.diag(s)==pytest.approx(x.var(0,ddof=1)*252+1e-7)
    prior=3*s@np.ones(5)/5
    bl=posterior(s,.03)
    assert bl[0]-bl[1]==pytest.approx((prior[0]-prior[1]+.03)/2)
    for method in METHODS:
        w=weights(method,x,np.ones(5)/5,fee=50,budget=1,cap=.24)
        assert w.sum()==pytest.approx(1) and min(w)>=0 and max(w)<=.240001
        assert abs(w-.2).sum()/2<=.020001
    with pytest.raises(ValueError):
        weights("CVaR",x,np.array([1.,0,0,0,0]),turn=.01,cap=.3)


def test_parity_and_tail():
    series=np.array([[.01,0],[-.01,0],[0,.02],[0,-.02]]*50)
    prev=np.full(2,.5)
    for method in ("Risk parity","CVaR"):
        w=weights(method,series,prev,turn=1.,cap=1.)
        assert w[0]==pytest.approx(2/3,abs=.001)


def test_no_lookahead():
    _,x=synthetic(72,210)
    a=run(x);x[150:]*=-1;b=run(x)
    for k in METHODS:
        np.testing.assert_allclose(a[k]["weights"][:2],b[k]["weights"][:2])
        np.testing.assert_allclose(a[k]["path"][:31],b[k]["path"][:31])
        np.testing.assert_allclose(a[k]["risk"].sum(axis=1),1)
        assert len(a[k]["path"])==91


def test_drift_and_charges():
    x=np.zeros((181,2));x[120,0]=.2
    result=run(x,fee=100)["Equal weight"]
    assert result["turnover"][1]==pytest.approx(.6/1.1-.5)
    assert result["costs"][1]==pytest.approx(.0005)
    assert result["net"]==pytest.approx(.0995)
