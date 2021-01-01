# 10 · Portfolio lab

Educational simulation on seeded synthetic daily returns or a CSV of adjusted prices supplied locally. No live asset data, recommendations, brokerage or orders. Model error can dominate. Always identify when equal weight achieves a higher net result.

## Acceptance

* Python 3.14, CVXPY, NumPy, Streamlit. Parse UTF-8 CSV with increasing unique ISO dates and 2–12 unique assets. Require finite positive numeric prices, aligned histories and 180–1,500 returns. Limit file size and reject missing, duplicate, unsorted or invalid values. Never save an upload or log file contents.
* Fit on trailing windows only. Compare shrinkage mean-variance, equal risk contributions, empirical 95% CVaR, Black–Litterman with a stated relative view and equal weight. Validate convex solver status, long-only weights, concentration, one-way turnover and linear trading cost caps. Reject infeasible inputs and explain constrained risk parity deviations.
* Use daily marked-to-market holdings, net transaction costs and drifting pre-trade weights. Report out-of-sample total return, annualized volatility, drawdown, turnover and costs per method. Include a reproducible case where equal weighting wins and a future-perturbation test for leakage. Expose assumptions, risk contributions, weights, net paths and downloadable results.
* Keep only synthetic scenario settings in local SQLite. Use transactions, validate schema, reject unsuitable stores and test rollback, concurrent writes and interrupted processes. Offer keyboard operation, light/dark and narrow layout checks, an offline launcher and restart verification.
* Pin runtime archives, hash-lock wheels, retain audit and licenses, deterministic clean source ZIP and before/after manifests. Benchmark populated portfolios with raw timing distributions and host details. Fast suite under 60 s. Provide Windows and macOS counterparts with truthful support.

## Self-review

The baseline starts equal and pays the same unit cost as active strategies. It rebalances to equal at each boundary without the active turnover cap. Never use realized returns from the evaluation window to fit a portfolio. A tight cap may conflict with drift and needs an explicit failure. A projected risk-parity allocation may have unequal risk contributions. A relative view and its uncertainty are model assumptions.
