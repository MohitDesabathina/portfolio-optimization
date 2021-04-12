"""Local portfolio experiments. Daily arithmetic returns, decimal units."""
import csv
import datetime as dt
import io
import re
import numpy as np
import cvxpy as cp

METHODS = ("Equal weight", "Mean variance", "Risk parity", "CVaR", "Black–Litterman")


def synthetic(seed=17, days=360, assets=5):
    rng = np.random.default_rng(seed)
    common = rng.normal(0.00025, 0.006, (days, 1))
    noise = rng.normal(size=(days, assets)) * np.linspace(.006, .014, assets)
    return [f"Series {i+1}" for i in range(assets)], common + noise


def prices(raw):
    if len(raw) > 2_000_000:
        raise ValueError("The upload exceeds 2 MB.")
    try:
        rows = list(csv.reader(io.StringIO(raw.decode("utf-8-sig")), strict=True))
        head, *body = rows
        names = head[1:]
        if not (181 <= len(body) <= 1501 and 2 <= len(names) <= 12
                and len(set(s.lower() for s in names)) == len(names)
                and head[0].lower() == "date"
                and all(re.fullmatch(r"[a-zA-Z][a-zA-Z0-9._ -]{0,23}", s) and s.strip()==s for s in names)):
            raise ValueError
        last = None
        array = []
        for row in body:
            if len(row) != len(head):
                raise ValueError
            date = dt.date.fromisoformat(row[0])
            if date.isoformat() != row[0] or last and last >= date:
                raise ValueError
            last = date
            array.append([float(x) for x in row[1:]])
        data = np.array(array)
        if not np.isfinite(data).all() or np.any(data <= 0):
            raise ValueError
        with np.errstate(all="raise"):
            r = data[1:] / data[:-1] - 1
        if np.any(r <= -1) or np.any(r > 10):
            raise ValueError
        return names, r
    except (ValueError, csv.Error, UnicodeError, FloatingPointError):
        raise ValueError("Use Date and 2–12 unique asset names, 181–1501 increasing ISO dates and positive prices. Check extreme jumps.") from None


def estimates(x, shrink):
    sample = np.cov(x, rowvar=False) * 252
    cov = (1-shrink)*sample + shrink*np.diag(np.diag(sample)) + np.eye(x.shape[1])*1e-7
    return x.mean(axis=0)*252, cov


def posterior(cov, view):
    n = len(cov)
    prior = 3 * cov @ np.full(n, 1/n)
    p = np.eye(n)[0] - np.eye(n)[1]
    # Prior uncertainty tau*cov, view variance tau*p'cov*p. Tau cancels.
    return prior + cov @ p * ((view - p @ prior) / (2 * p @ cov @ p))


def solve(problem, w):
    try:
        problem.solve(solver="CLARABEL")
    except cp.error.SolverError:
        raise ValueError("Solver failed. Check the input variation and constraints.") from None
    if problem.status != cp.OPTIMAL or w.value is None or not np.isfinite(w.value).all():
        raise ValueError("No optimal allocation. Relax concentration, turnover or cost limits.")
    return np.asarray(w.value).copy()


def weights(method, x, prev, cap=.7, turn=.4, fee=10., budget=25., shrink=.2, view=.02):
    n = x.shape[1]
    if method not in METHODS or not (1/n <= cap <= 1 and 0 <= turn <= 1 and
            0 <= fee <= 500 and 0 <= budget <= 500 and 0 <= shrink <= 1 and -1 <= view <= 1):
        raise ValueError("Invalid model settings or infeasible weight cap.")
    if method == METHODS[0]:
        return np.full(n, 1/n)
    mu, cov = estimates(x, shrink)
    limit = min(turn, budget/fee) if fee else turn
    if np.maximum(prev-cap, 0).sum() > limit + 1e-8:
        raise ValueError("Drift exceeds the permitted turnover. Relax the weight or turnover cap.")
    w = cp.Variable(n)
    constraints = [w >= 0, w <= cap, cp.sum(w) == 1, cp.norm1(w-prev) <= 2*limit]
    if method == "Risk parity":
        # Equal component variances at the unconstrained target, then feasible projection.
        y = cp.Variable(n)
        obj = .5 * cp.quad_form(y, cp.psd_wrap(cov)) - cp.sum(cp.log(y))
        target = solve(cp.Problem(cp.Minimize(obj)), y)
        loss = cp.sum_squares(w - target/target.sum())
    elif method == "CVaR":
        z = cp.Variable()
        loss = z + cp.sum(cp.pos(-x @ w-z))/(.05*len(x))
    else:
        if method == "Black–Litterman":
            mu = posterior(cov, view)
        loss = 3 * cp.quad_form(w, cp.psd_wrap(cov)) - mu @ w
    result = solve(cp.Problem(cp.Minimize(loss), constraints), w)
    if (result.min() < -1e-6 or result.max() > cap + 1e-6 or abs(result.sum()-1) > 1e-6 or
            abs(result-prev).sum()/2 > limit+1e-6):
        raise ValueError("Solver exceeded the requested tolerances.")
    result = np.maximum(0, result)
    return result / result.sum()


def run(x, window=120, step=30, **params):
    if x.ndim!=2 or not (2<=x.shape[1]<=12 and 60<=window<len(x) and step>=1
        and np.isfinite(x).all() and np.all(x>-1) and np.all(x<=10)):
        raise ValueError("Check return history, training period and rebalance frequency.")
    n = x.shape[1]
    output = {}
    for name in METHODS:
        prev = np.full(n, 1/n)
        nav = [1.]
        allocations, risks, changes, costs, opening = [], [], [], [], []
        for i in range(window, len(x), step):
            opening.append(prev.copy())
            train = x[i-window:i]
            target = weights(name, train, prev, **params)
            change = float(abs(prev-target).sum()/2)
            changes.append(change)
            cost = change*params.get("fee",10.)/10000
            costs.append(nav[-1]*cost)
            allocations.append(target)
            _, cov = estimates(train, params.get("shrink", .2))
            risk = target*(cov @ target)
            risks.append(risk/risk.sum())
            holdings = nav[-1]*(1-cost)*target
            for r in x[i:i+step]:
                holdings *= 1+r
                nav.append(float(holdings.sum()))
                if not np.isfinite(nav[-1]) or nav[-1] < 1e-100 or nav[-1] > 1e100:
                    raise ValueError("Extreme cumulative returns. Check the price history.")
            prev = holdings / nav[-1]
        path = np.array(nav)
        output[name] = dict(path=path, weights=np.array(allocations), risk=np.array(risks),
            opening=np.array(opening), cutoffs=np.arange(window, len(x), step),
            turnover=np.array(changes), costs=np.array(costs), net=path[-1]-1,
            vol=np.std(np.diff(path)/path[:-1],ddof=1)*np.sqrt(252) if len(path)>2 else 0.,
            drawdown=np.min(path/np.maximum.accumulate(path)-1))
    return output
