# NFR Submission: Performance Testing Report

## 1. Objective
This report provides evidence of system responsiveness, behavior under different load levels, and compliance with predefined non-functional performance expectations.

## 2. Test Scope
Performance tests were executed against backend analytics endpoints and frontend pages used in dashboard workflows.

### Backend endpoints covered
- Aggregate Stats
- Participation Trends
- Sentiment Trends
- Community Trends
- Sentiment Distribution
- Physical Distribution
- Topic Interest

### Frontend pages covered (Lighthouse)
- Dashboard Home
- Sentiment Insights
- Community Insights

## 3. Tools and Artifacts
### Tools used
- Custom API load runner (concurrency-based, percentile reporting)
- Lighthouse CLI (performance category)

### Evidence files
- API summary table: api_summary.csv
- API detailed raw results: api_results.json
- Lighthouse summary table: lighthouse_summary.csv
- Combined generated report: performance_report.md

## 4. Test Configuration
### Backend API NFR thresholds
- baseline: p95 <= 700 ms, error rate <= 1%
- expected: p95 <= 1200 ms, error rate <= 2%
- stress: p95 <= 2500 ms, error rate <= 5%

### Frontend Lighthouse thresholds
- Performance score >= 0.8
- LCP <= 2500 ms
- CLS <= 0.1
- TBT <= 300 ms

## 5. Results Summary
### API performance outcomes
- Baseline profile: 7/7 endpoints passed
- Expected profile: 7/7 endpoints passed
- Stress profile: 5/7 endpoints passed

### Stress profile failures
1. Community Trends
- p95: 2022.01 ms (passes latency threshold)
- error rate: 5.5% (fails threshold of <= 5.0%)
- Status: FAIL

2. Sentiment Distribution
- p95: 2525.18 ms (fails threshold of <= 2500 ms)
- error rate: 0.25% (passes error threshold)
- Status: FAIL

### Lighthouse outcomes
- Dashboard Home: FAIL
- Sentiment Insights: FAIL
- Community Insights: FAIL

Observed metrics (all 3 pages, approximately):
- Performance score: 0.54
- LCP: 32.9s to 33.1s
- CLS: 0.000 (pass)
- TBT: 103.5ms to 136.0ms (pass)

## 6. Interpretation Against NFR
### Requirement: system responsiveness under varying load
- Met for baseline and expected API load.
- Partially met at stress load due to 2 failing endpoint/profile combinations.

### Requirement: documented behavior under different loads
- Satisfied. Response behavior is captured across baseline, expected, and stress profiles with throughput, avg latency, p90/p95/p99, and error rates.

### Requirement: frontend responsiveness evidence
- Not met under current Lighthouse thresholds due to low performance score and very high LCP on all tested pages.

## 7. Conclusion
The system demonstrates acceptable backend responsiveness for normal and expected load, but does not fully satisfy stress-load API requirements and currently fails frontend Lighthouse performance expectations.

Overall NFR status: PARTIALLY MET

## 8. Recommended Next Actions
1. Stabilize Community Trends under stress by reducing server errors (query/index and timeout investigation).
2. Optimize Sentiment Distribution endpoint latency under high concurrency (aggregation/query plan tuning, caching).
3. Resolve frontend LCP bottlenecks (bundle reduction, render-blocking resources, API waterfall sequencing, route-level lazy loading).
4. Re-run the same suite and attach before/after evidence to demonstrate improvement.
