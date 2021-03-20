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


