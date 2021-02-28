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


