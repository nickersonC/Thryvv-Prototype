# Performance Test Suite

This suite generates API responsiveness evidence for NFR reporting.
It can also run Lighthouse audits in the same execution.

## What it produces

Each run generates a timestamped folder under:

- performance/reports/<timestamp>/api_results.json
- performance/reports/<timestamp>/api_summary.csv
- performance/reports/<timestamp>/performance_report.md
- performance/reports/<timestamp>/lighthouse_summary.csv
- performance/reports/<timestamp>/lighthouse/\*.html
- performance/reports/<timestamp>/lighthouse/\*.json

The markdown report is presentation-ready for your NFR section.

## Prerequisites

1. Backend server running at the configured base URL.
2. Frontend server running (default config points to http://localhost:5173).
3. Node.js and `npx` available in PATH (required for Lighthouse).
4. Seeded data available in the database.
5. Python environment activated.

## Run

From backend folder:

```powershell
python performance/run_performance_suite.py
```

Skip Lighthouse if needed:

```powershell
python performance/run_performance_suite.py --skip-lighthouse
```

Or with explicit config:

```powershell
python performance/run_performance_suite.py --config performance/perf_config.json
```

## Optional company-scoped token

Some endpoints support company-scoped filtering via Authorization header.
Set this environment variable before running:

```powershell
$env:PERF_AUTH_TOKEN = "Token <your-token>"
```

## Configure NFR thresholds and workloads

Edit performance/perf_config.json:

- profiles[].max_p95_ms
- profiles[].max_error_rate_pct
- profiles[].concurrency
- profiles[].requests_per_endpoint
- endpoints[]
- lighthouse.enabled
- lighthouse.pages[]
- lighthouse performance thresholds

## Suggested report workflow

1. Run baseline profile.
2. Run expected profile.
3. Run stress profile.
4. Attach generated markdown + CSV + JSON as evidence.
5. In your NFR write-up, map each profile threshold to pass/fail output.
