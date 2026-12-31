# Walk-forward measurements

Run .venv/Scripts/python.exe scripts/measure.py with OPENBLAS_NUM_THREADS=1 and OMP_NUM_THREADS=1. docs/raw.json retains CPU, versions, OS, all timings and the equal-weight case. For seed 17 and 1,260 days, eight assets, five methods and 38 rebalance dates per method, 20 runs yielded p50 1226.49 ms, p95 2069.91 ms and p99 2171.60 ms. NumPy linear percentiles. No browser rendering included.

The separate five-asset 360-day seed 3 example was deliberately selected to demonstrate an equal-weight win. Its 240 out-of-sample observations produced 28.15% net for equal weights and 27.87% for the runner-up Black–Litterman. The example is synthetic and selected, so it cannot establish general superiority.

The measurement script overwrites the [committed sample](docs/raw.json). Run it in a separate working copy to preserve the original measurements for comparison.
