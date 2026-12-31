# Portfolio Optimization Lab

Compare five allocation strategies, including risk parity and Black–Litterman, on rolling windows. Follow the drifted holdings into each rebalance to see how turnover limits and fees change the portfolio.

[Implementation](engine.py) · [Tests](tests/test_audit.py) · [Specification](SPEC.md) · [Screenshot](docs/light.png) · [CI runs](https://github.com/MohitDesabathina/portfolio-optimization/actions/workflows/ci.yml)

[Regression test](https://github.com/MohitDesabathina/portfolio-optimization/blob/731c8423c6ad46c189a7e186f6f33a670d3063db/tests/test_audit.py#L4) · Reconcile portfolio drift and fees through the last partial rebalancing period.

> **Project history.** Published on GitHub in December 2026. The commit history includes reconstructed milestones. [Development notes](STATUS.md) explain the dates and the scope of the tests.

Select a strategy and open **Audit trades and fees**. Each cutoff is the last training return
number (one-based). The opening mix includes drift. Allocation changes are fractions of
wealth before the fee adjustment. Fees are in units of the initial portfolio. The export
includes every rebalance. The effective count describes weight concentration only.
Uploaded series may have selection and survivorship bias. Use adjusted prices and a
point-in-time universe. Fees omit impact and spreads beyond the supplied allowance.

Synthetic experiments and local CSV analysis. No live feeds, recommendations or trades.

## Local installation

On Windows x64 run setup.bat online then run.bat. Open http://127.0.0.1:8810/ and stop with Ctrl+C. Run verify.bat fast or verify.bat full. For macOS use sh setup.sh online, sh run.sh and sh verify.sh full. Both macOS targets are unverified and depend on compatible wheels. Full checks require Chrome and Node 24.22.3 on PATH for the DevTools pipe. No Node package installation is needed.

For offline setup copy .tools/cache/runtime and .tools/cache/wheels from a verified installation on the same platform into matching paths in a fresh extraction and pass offline to setup. Setup verifies the archive before extraction, builds a virtual environment and installs from a hash-locked wheel cache. Run the PowerShell 7 release script from the project directory with -Online for clean source checks. On Windows use -StageBase with a short existing working directory for test extractions and keep the absolute installation path under 100 characters when long paths are disabled. It retains fresh installations, stage logs and hashes under .runtime.

Only save synthetic settings. Settings live in .runtime/scenario.db. Keep the loopback server private. Anyone with local access can modify settings. If a save conflicts, reload before retrying. Preserve a damaged settings file and use a fresh directory for recovery.

## Experiment

Seed 3 illustrates a baseline win. Vary the synthetic seed or upload a local UTF-8 CSV headed Date followed by unique asset names. Provide 181–1501 rows of aligned positive adjusted prices with ascending ISO dates. Uploaded values are used in the session only. The date labels are validated and observations are treated as consecutive trading days. No missing-day adjustments. Do not upload sensitive information.

Training uses the last 120 observations before each 30-day holding period. The first holding is funded from equal weights. Returns compound with drift and one-way turnover costs. The reported costs sum charges in initial wealth units. Volatility assumes 252 observations a year. Estimation error, assumed relative views and constrained projection can change the ranking. See SPEC.md and tests/test_engine.py.
