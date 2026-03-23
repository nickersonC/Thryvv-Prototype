# Performance Testing Report

Generated: 2026-03-22T22:50:49

## Frontend Expectations (Lighthouse)

- Performance score >= 0.8
- LCP <= 2500 ms
- CLS <= 0.1
- TBT <= 300 ms

## Predefined NFR Expectations

- baseline: p95 <= 700 ms, error rate <= 1%
- expected: p95 <= 1200 ms, error rate <= 2%
- stress: p95 <= 2500 ms, error rate <= 5%

## Profile: baseline

| Endpoint | Throughput (rps) | Avg (ms) | p95 (ms) | Error % | Status |
|---|---:|---:|---:|---:|---|
| Aggregate Stats | 54.29 | 88.7 | 203.51 | 0.0 | PASS |
| Participation Trends | 21.05 | 225.66 | 260.21 | 0.0 | PASS |
| Sentiment Trends | 26.14 | 186.34 | 209.86 | 0.0 | PASS |
| Community Trends | 55.19 | 88.07 | 104.4 | 0.0 | PASS |
| Sentiment Distribution | 15.46 | 312.56 | 336.13 | 0.0 | PASS |
| Physical Distribution | 23.87 | 202.12 | 228.47 | 0.0 | PASS |
| Topic Interest | 51.62 | 91.62 | 111.84 | 0.0 | PASS |

## Profile: expected

| Endpoint | Throughput (rps) | Avg (ms) | p95 (ms) | Error % | Status |
|---|---:|---:|---:|---:|---|
| Aggregate Stats | 124.98 | 152.56 | 201.03 | 0.0 | PASS |
| Participation Trends | 48.69 | 397.84 | 624.25 | 0.0 | PASS |
| Sentiment Trends | 56.95 | 335.76 | 558.26 | 0.0 | PASS |
| Community Trends | 84.67 | 178.38 | 281.1 | 0.0 | PASS |
| Sentiment Distribution | 32.93 | 589.49 | 881.7 | 0.0 | PASS |
| Physical Distribution | 56.02 | 344.54 | 522.62 | 0.0 | PASS |
| Topic Interest | 107.89 | 175.3 | 256.52 | 0.0 | PASS |

## Profile: stress

| Endpoint | Throughput (rps) | Avg (ms) | p95 (ms) | Error % | Status |
|---|---:|---:|---:|---:|---|
| Aggregate Stats | 125.02 | 354.17 | 1198.67 | 2.75 | PASS |
| Participation Trends | 49.27 | 986.03 | 2460.55 | 0.0 | PASS |
| Sentiment Trends | 59.6 | 789.49 | 2012.55 | 3.25 | PASS |
| Community Trends | 93.28 | 428.77 | 2022.01 | 5.5 | FAIL |
| Sentiment Distribution | 35.45 | 1364.14 | 2525.18 | 0.25 | FAIL |
| Physical Distribution | 54.66 | 869.69 | 2049.63 | 0.75 | PASS |
| Topic Interest | 95.06 | 433.43 | 2016.85 | 4.25 | PASS |

## Lighthouse Results

| Page | Perf Score | LCP (ms) | CLS | TBT (ms) | INP (ms) | Status |
|---|---:|---:|---:|---:|---:|---|
| Dashboard Home | 0.54 | 32923 | 0.000 | 104 | 0 | FAIL |
| Sentiment Insights | 0.54 | 33016 | 0.000 | 122 | 0 | FAIL |
| Community Insights | 0.54 | 33070 | 0.000 | 136 | 0 | FAIL |

## NFR Conclusion

- 2 endpoint/profile combinations failed 
  configured targets.
- stress :: Community Trends (p95=2022.01ms, error=5.5%)
- stress :: Sentiment Distribution (p95=2525.18ms, error=0.25%)