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


