# Development notes

GitHub records December 30, 2026 (UTC) as the creation date of this repository. Earlier commit dates include reconstructed milestones and cannot establish the original development timeline.

OpenAI Codex assisted with documentation and CI configuration. See the [workflow](.github/workflows/ci.yml) for the checks it runs and [GitHub Actions](https://github.com/MohitDesabathina/portfolio-optimization/actions/workflows/ci.yml) for results by commit. The [benchmark notes](BENCHMARK.md) describe the available measurements.

## Historical log

The entries below retain the original build notes. Pending tasks, local paths and packaging results reflect those runs. Some referenced files are outside this repository. Follow the [README](README.md) for current instructions.

# 10 · Building

Read portfolio and approval row, checked that no prior directory existed and self-reviewed the design. Using an isolated pinned Python build and wheel-only dependencies.

## Model checkpoint

Pinned uv 0.14.0 in .tools, compiled universal wheel hashes, and ran setup.bat online with a verified cached CPython archive. Exit 0 including pip check. .venv/Scripts/python.exe -m pytest -q exited 0 with five tests in 12.31 s. Covered CSV shape and data rejection, covariance shrinkage, relative views, turnover, costs, drift, infeasibility, analytical risk parity and CVaR weights, and future perturbation. scripts/audit.py exited 1 after 53 package lookups. PyPI reports GHSA-rr9w-vmjp-9cg9 on Pillow 13.0.0 with no listed fixed version. Keep the finding. This app consumes numeric returns and CSV with no ImageMath operations.

## Dashboard and persistence

scripts/measure.py exited 0 for 20 runs of five strategies on 1,260 by eight synthetic returns. verify.bat fast passed eight tests including lock, crash and version checks. AppTest initially resolved the app relative to tests and failed. Fixed the path and all nine passed. Chrome debugging port discovery timed out, including with a fixed test port. Switched to the Node 24.22.3 Chrome pipe, restored the browser's normal environment and isolated its disposable profile. After noticing a clipped legend, wrapped the legend and rescaled the chart. verify.bat full exited 0 with nine tests in 5.48 s, two launches, keyboard save and narrow layout. Inspected browser-_rrets0e light, dark and mobile captures. Tables scroll horizontally on narrow screens.

## Next action

First release exited 1 in online setup after 91.042 s with WinError 206 on Streamlit's nested template data. Added a configurable shorter staging parent. Run scripts/release.ps1 -Online -StageBase ../../.. and check both isolated environments. Review the retained advisory and numerical assumptions independently.
