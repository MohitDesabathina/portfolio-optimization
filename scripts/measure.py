import json
import os
import platform
import sys
import time
from pathlib import Path
import importlib.metadata as meta
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from engine import run, synthetic

if __name__=="__main__":
    for seed in range(100):
        _,x=synthetic(seed)
        r=run(x)
        totals={k:float(v['net']) for k,v in r.items()}
        if max(totals,key=totals.get)=="Equal weight":
            print("Equal weight wins",seed,totals)
            break
    else:
        raise RuntimeError("No winning example")
    _,x=synthetic(17,1260,8)
    raw=[]
    for i in range(20):
        start=time.perf_counter_ns()
        result=run(x)
        raw.append((time.perf_counter_ns()-start)/1e6)
        assert all(len(v['path'])==1141 for v in result.values())
    doc={"host":platform.processor(),"cores":os.cpu_count(),"os":platform.system(),"python":platform.python_version(),
         "cvxpy":meta.version("cvxpy"),"numpy":np.__version__,"seed_equal_wins":seed,"net":totals,
         "elapsed_ms":raw,"p50_p95_p99_ms":np.percentile(raw,[50,95,99]).tolist()}
    print(doc['p50_p95_p99_ms'])
    Path("docs/raw.json").write_text(json.dumps(doc,indent=2),encoding="utf8")
