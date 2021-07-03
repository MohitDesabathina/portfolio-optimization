from pathlib import Path
import os
import sqlite3
import pandas as pd
import numpy as np
import streamlit as st
from engine import run, synthetic, prices
from settings import load, save

st.set_page_config(page_title="Portfolio lab",layout="wide")
defaults=dict(seed=3,cap=70,turn=40,fee=10,budget=25,shrink=20,view=2)
db=Path(".runtime")/("test-"+os.environ["LAB_PORT"]+".db" if os.getenv("LAB_BROWSER")=="1" else "scenario.db")
if "revision" not in st.session_state:
    try:
        rev,d=load(db,defaults)
        if not (0<=d["seed"]<=99999 and 20<=d["cap"]<=100 and 0<=d["turn"]<=100 and
                0<=d["fee"]<=500 and 0<=d["budget"]<=500 and 0<=d["shrink"]<=100 and -50<=d["view"]<=50):
            raise ValueError
        st.session_state.revision=rev
        st.session_state.initial=d
    except (ValueError,sqlite3.Error,OSError):
        st.error("Settings unavailable. Preserve the original database and check the local folder.")
        st.stop()
d=st.session_state.initial
st.caption("PORTFOLIO LAB   /   LOCAL RESEARCH")
st.title("Walk-forward comparison")
st.write("Compare five allocations after trading costs. Each decision uses the preceding 120 observations and holds for up to 30.")
with st.expander("Scenario and constraints"):
    x,y,z=st.columns(3)
    seed=x.number_input("Synthetic seed",0,99999,d["seed"])
    cap=x.number_input("Maximum weight (%)",9,100,d["cap"])
    turn=y.number_input("One-way turnover limit (%)",0,100,d["turn"])
    fee=y.number_input("Cost per turnover (bp)",0,500,d["fee"])
    budget=z.number_input("Cost limit per trade date (bp)",0,500,d["budget"])
    shrink=z.number_input("Diagonal shrinkage (%)",0,100,d["shrink"])
    view=x.number_input("Annual view spread (%)",-50,50,d["view"])
    st.caption("Seed 3 was selected to illustrate equal weighting winning. Try other seeds to see estimation uncertainty.")
    upload=st.file_uploader("Optional prices CSV · Date plus 2–12 asset columns · 181–1501 rows",type="csv")
if st.button("Save synthetic settings",disabled=upload is not None or cap<20):
    try:
        st.session_state.revision=save(db,st.session_state.revision,dict(seed=seed,cap=cap,turn=turn,fee=fee,budget=budget,shrink=shrink,view=view))
        st.success("Settings saved")
    except (ValueError,sqlite3.Error,OSError):
        st.error("Could not save. Reload to check for newer settings.")
st.caption(f"Saved revision {st.session_state.revision} · "+(f"Synthetic seed {seed}" if upload is None else "Session-only price upload"))
try:
    names,x=synthetic(seed) if upload is None else prices(upload.getvalue())
    settings=dict(cap=cap/100,turn=turn/100,fee=fee,budget=budget,shrink=shrink/100,view=view/100)
    # Only reuse the latest result inside this browser session.
    cache_key=(x.shape,x.tobytes(),tuple(settings.items()))
    if st.session_state.get("allocation_key")!=cache_key:
        st.session_state.allocation_result=run(x,**settings)
        st.session_state.allocation_key=cache_key
    out=st.session_state.allocation_result
except (ValueError,ArithmeticError,np.linalg.LinAlgError) as e:
    st.warning(str(e))
    st.stop()
best=max(out,key=lambda k:out[k]["net"])
a,b,c=st.columns(3)
a.metric("Highest net return",best)
b.metric("Leading return",f'{out[best]["net"]:.2%}')
c.metric("Lead over runner-up",f'{(out[best]["net"]-sorted(v["net"] for v in out.values())[-2])*100:.2f} pp')
paths=pd.DataFrame({name:v["path"] for name,v in out.items()})
st.subheader("Growth of one unit")
import altair as alt
long=paths.rename_axis("Day").reset_index().melt("Day",var_name="Strategy",value_name="Wealth")
chart=alt.Chart(long).mark_line().encode(
    x=alt.X("Day:Q",title="Out-of-sample day"),
    y=alt.Y("Wealth:Q",title="Net wealth",scale=alt.Scale(zero=False)),
    color=alt.Color("Strategy:N",legend=alt.Legend(orient="bottom",columns=2,title=None)),
    strokeDash=alt.StrokeDash("Strategy:N",legend=None),
    tooltip=["Strategy","Day",alt.Tooltip("Wealth:Q",format=".4f")]
).properties(height=255)
st.altair_chart(chart,width="stretch")
summary=pd.DataFrame({k:{"Net return":v["net"],"Annual volatility":v["vol"],"Max drawdown":v["drawdown"],
    "Total turnover":v["turnover"].sum(),"Costs / initial wealth":v["costs"].sum()} for k,v in out.items()}).T
st.table(summary.map(lambda n:f"{n:.2%}"))
st.download_button("Download net paths",paths.to_csv(index_label="Day"),"paths.csv","text/csv")
st.subheader("Allocation at last rebalance")
selected=st.selectbox("Strategy",list(out))
result=out[selected]
with st.expander("Audit trades and fees"):
    k=st.selectbox("Last training observation",range(len(result["cutoffs"])-1,-1,-1),
        format_func=lambda i:str(result["cutoffs"][i]))
    target=result["weights"][k]
    start=result["opening"][k]
    change=target-start
    c1,c2,c3=st.columns(3)
    c1.metric("One-way turnover",f'{result["turnover"][k]:.2%}')
    c2.metric("Fee in initial units",f'{result["costs"][k]:.6f}')
    c3.metric("Effective holdings",f'{1/(target@target):.2f}')
    audit=pd.DataFrame({"After drift":start,"Target":target,"Change":change,
        "Variance share":result["risk"][k]},index=names)
    st.table(audit.map(lambda n:f"{n:.2%}"))
    st.caption("Positive changes add weight. Negative changes reduce it. Effective holdings is the inverse sum of squared weights. Variance shares may be negative for hedges.")
    report=pd.DataFrame([{"Training end":int(end),"Asset":asset,"Opening":before,
        "Target":weight,"Change":weight-before,"Variance share":risk}
        for j,end in enumerate(result["cutoffs"]) for asset,before,weight,risk in
        zip(names,result["opening"][j],result["weights"][j],result["risk"][j],strict=True)])
    st.download_button("Download rebalance history",report.to_csv(index=False),"rebalances.csv","text/csv")
st.table(pd.DataFrame({"Weight":out[selected]["weights"][-1],"Variance contribution":out[selected]["risk"][-1]},index=names).map(lambda n:f"{n:.2%}"))
st.caption(f"Black–Litterman prior uses risk aversion 3 and equal weights. The view assumes {names[0]} exceeds {names[1]} by {view} percentage points annually with equal prior and view uncertainty.")
st.write("Mean variance uses annual return minus three times annual variance. CVaR minimizes the average worst 5% daily loss. Risk parity projects an equal-risk target onto the feasible set. Contributions can differ after projection.")
st.write("Turnover is half the absolute weight change after drift. The 1/N baseline pays the same fee with no turnover or cost caps. Statistics use 252 days per year. This simulation cannot predict performance.")
