"""Run API performance tests and generate NFR-ready reports.

Usage:
    python performance/run_performance_suite.py
        python performance/run_performance_suite.py \
            --config performance/perf_config.json

Optional auth token support:
    set PERF_AUTH_TOKEN=Token <your-token>
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import os
import shutil
import subprocess
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any
from urllib.parse import urlencode
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


@dataclass
class Sample:
    latency_ms: float
    status: int
    ok: bool
    error: str | None = None


@dataclass
class LighthouseResult:
    page_name: str
    url: str
    performance_score: float
    lcp_ms: float
    cls: float
    tbt_ms: float
    inp_ms: float
    overall_pass: bool
    message: str | None = None


def percentile(sorted_values: list[float], pct: float) -> float:
    if not sorted_values:
        return 0.0
    if len(sorted_values) == 1:
        return sorted_values[0]

    position = (len(sorted_values) - 1) * pct
    lower = math.floor(position)
    upper = math.ceil(position)

    if lower == upper:
        return sorted_values[lower]

    weight = position - lower
    return sorted_values[lower] * (1 - weight) + sorted_values[upper] * weight


def call_endpoint(url: str, token: str | None, timeout_s: float) -> Sample:
    headers: dict[str, str] = {}
    if token:
        headers["Authorization"] = token

    request = Request(url=url, method="GET", headers=headers)

    start = time.perf_counter()
    try:
        with urlopen(request, timeout=timeout_s) as response:
            _ = response.read()
            elapsed = (time.perf_counter() - start) * 1000
            status = int(getattr(response, "status", 200))
            ok = 200 <= status < 400
            return Sample(latency_ms=elapsed, status=status, ok=ok)
    except (HTTPError, URLError, TimeoutError, OSError) as exc:
        elapsed = (time.perf_counter() - start) * 1000
        return Sample(latency_ms=elapsed, status=0, ok=False, error=str(exc))


def run_load_test(
    full_url: str,
    token: str | None,
    requests_count: int,
    concurrency: int,
    timeout_s: float,
) -> list[Sample]:
    samples: list[Sample] = []
    with ThreadPoolExecutor(max_workers=concurrency) as pool:
        futures = [
            pool.submit(call_endpoint, full_url, token, timeout_s)
            for _ in range(requests_count)
        ]
        for future in as_completed(futures):
            samples.append(future.result())
    return samples


def summarize(samples: list[Sample], total_time_s: float) -> dict[str, Any]:
    if not samples:
        return {
            "total_requests": 0,
            "ok_requests": 0,
            "error_requests": 0,
            "error_rate_pct": 100.0,
            "throughput_rps": 0.0,
            "avg_ms": 0.0,
            "min_ms": 0.0,
            "max_ms": 0.0,
            "p90_ms": 0.0,
            "p95_ms": 0.0,
            "p99_ms": 0.0,
            "statuses": {},
            "errors": {},
        }

    latencies = sorted(sample.latency_ms for sample in samples)
    total = len(samples)
    ok_count = sum(1 for sample in samples if sample.ok)
    err_count = total - ok_count

    statuses: dict[str, int] = {}
    errors: dict[str, int] = {}

    for sample in samples:
        status_key = str(sample.status)
        statuses[status_key] = statuses.get(status_key, 0) + 1
        if sample.error:
            errors[sample.error] = errors.get(sample.error, 0) + 1

    avg_ms = sum(latencies) / total

    return {
        "total_requests": total,
        "ok_requests": ok_count,
        "error_requests": err_count,
        "error_rate_pct": round((err_count / total) * 100, 2),
        "throughput_rps": round(total / max(total_time_s, 0.0001), 2),
        "avg_ms": round(avg_ms, 2),
        "min_ms": round(latencies[0], 2),
        "max_ms": round(latencies[-1], 2),
        "p90_ms": round(percentile(latencies, 0.90), 2),
        "p95_ms": round(percentile(latencies, 0.95), 2),
        "p99_ms": round(percentile(latencies, 0.99), 2),
        "statuses": statuses,
        "errors": errors,
    }


def load_config(config_path: Path) -> dict[str, Any]:
    with config_path.open("r", encoding="utf-8") as file:
        return json.load(file)


def nfr_assessment(
    summary: dict[str, Any],
    max_p95_ms: float,
    max_error_rate_pct: float,
) -> dict[str, Any]:
    latency_pass = summary["p95_ms"] <= max_p95_ms
    errors_pass = summary["error_rate_pct"] <= max_error_rate_pct
    return {
        "latency_pass": latency_pass,
        "errors_pass": errors_pass,
        "overall_pass": latency_pass and errors_pass,
    }


def write_csv(rows: list[dict[str, Any]], out_path: Path) -> None:
    fieldnames = [
        "timestamp",
        "profile",
        "endpoint",
        "url",
        "concurrency",
        "requests",
        "throughput_rps",
        "avg_ms",
        "p90_ms",
        "p95_ms",
        "p99_ms",
        "error_rate_pct",
        "max_allowed_p95_ms",
        "max_allowed_error_rate_pct",
        "latency_pass",
        "errors_pass",
        "overall_pass",
    ]

    with out_path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        for row in rows:
            writer.writerow(row)


def write_markdown(
    rows: list[dict[str, Any]],
    profiles: list[dict[str, Any]],
    lighthouse_results: list[LighthouseResult],
    lighthouse_cfg: dict[str, Any],
    out_path: Path,
) -> None:
    lines: list[str] = []
    lines.append("# Performance Testing Report")
    lines.append("")
    lines.append(f"Generated: {datetime.now().isoformat(timespec='seconds')}")
    lines.append("")

    lines.append("## Frontend Expectations (Lighthouse)")
    lines.append("")
    if lighthouse_cfg:
        min_perf = lighthouse_cfg.get("min_performance_score", 0.8)
        max_lcp = lighthouse_cfg.get("max_lcp_ms", 2500)
        max_cls = lighthouse_cfg.get("max_cls", 0.1)
        max_tbt = lighthouse_cfg.get("max_tbt_ms", 300)
        lines.append(
            f"- Performance score >= {min_perf}"
        )
        lines.append(
            f"- LCP <= {max_lcp} ms"
        )
        lines.append(f"- CLS <= {max_cls}")
        lines.append(f"- TBT <= {max_tbt} ms")
        lines.append("")

    lines.append("## Predefined NFR Expectations")
    lines.append("")
    for profile in profiles:
        lines.append(
            f"- {profile['name']}: p95 <= {profile['max_p95_ms']} ms, "
            f"error rate <= {profile['max_error_rate_pct']}%"
        )
    lines.append("")

    grouped: dict[str, list[dict[str, Any]]] = {}
    for row in rows:
        grouped.setdefault(row["profile"], []).append(row)

    profile_rows: list[dict[str, Any]] = []
    for profile_name, profile_rows in grouped.items():
        lines.append(f"## Profile: {profile_name}")
        lines.append("")
        lines.append(
            "| Endpoint | Throughput (rps) | Avg (ms) | p95 (ms) | "
            "Error % | Status |"
        )
        lines.append("|---|---:|---:|---:|---:|---|")
        for row in profile_rows:
            status = "PASS" if row["overall_pass"] else "FAIL"
            lines.append(
                f"| {row['endpoint']} | {row['throughput_rps']} | "
                f"{row['avg_ms']} | {row['p95_ms']} | "
                f"{row['error_rate_pct']} | {status} |"
            )
        lines.append("")

    lines.append("## Lighthouse Results")
    lines.append("")
    if not lighthouse_results:
        lines.append("- Lighthouse did not run or produced no results.")
        lines.append("")
    else:
        lines.append(
            "| Page | Perf Score | LCP (ms) | CLS | TBT (ms) | "
            "INP (ms) | Status |"
        )
        lines.append("|---|---:|---:|---:|---:|---:|---|")
        for result in lighthouse_results:
            status = "PASS" if result.overall_pass else "FAIL"
            lines.append(
                f"| {result.page_name} | {result.performance_score:.2f} | "
                f"{result.lcp_ms:.0f} | {result.cls:.3f} | "
                f"{result.tbt_ms:.0f} | "
                f"{result.inp_ms:.0f} | {status} |"
            )
            if result.message:
                lines.append(f"- {result.page_name}: {result.message}")
        lines.append("")

    failing = [row for row in rows if not row["overall_pass"]]
    lines.append("## NFR Conclusion")
    lines.append("")
    if not failing:
        lines.append("- All configured endpoint/profile combinations passed.")
    else:
        lines.append(f"- {len(failing)} endpoint/profile combinations failed ")
        lines.append("  configured targets.")
        for row in failing:
            lines.append(
                f"- {row['profile']} :: {row['endpoint']} "
                f"(p95={row['p95_ms']}ms, error={row['error_rate_pct']}%)"
            )

    out_path.write_text("\n".join(lines), encoding="utf-8")


def build_url(base_url: str, path: str, params: dict[str, Any]) -> str:
    query = urlencode(params)
    root = base_url.rstrip("/")
    if query:
        return f"{root}{path}?{query}"
    return f"{root}{path}"


def write_lighthouse_csv(
    results: list[LighthouseResult],
    out_path: Path,
) -> None:
    fieldnames = [
        "page",
        "url",
        "performance_score",
        "lcp_ms",
        "cls",
        "tbt_ms",
        "inp_ms",
        "overall_pass",
        "message",
    ]
    with out_path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        for result in results:
            writer.writerow(
                {
                    "page": result.page_name,
                    "url": result.url,
                    "performance_score": result.performance_score,
                    "lcp_ms": result.lcp_ms,
                    "cls": result.cls,
                    "tbt_ms": result.tbt_ms,
                    "inp_ms": result.inp_ms,
                    "overall_pass": result.overall_pass,
                    "message": result.message or "",
                }
            )


def to_float(value: Any, default: float = 0.0) -> float:
    try:
        if value is None:
            return default
        return float(value)
    except (TypeError, ValueError):
        return default


def run_lighthouse(
    lighthouse_cfg: dict[str, Any],
    out_dir: Path,
) -> list[LighthouseResult]:
    if not lighthouse_cfg or not lighthouse_cfg.get("enabled", False):
        return []

    npx_path = shutil.which("npx")
    if not npx_path:
        return [
            LighthouseResult(
                page_name="lighthouse",
                url="",
                performance_score=0,
                lcp_ms=0,
                cls=0,
                tbt_ms=0,
                inp_ms=0,
                overall_pass=False,
                message="npx not found in PATH; Lighthouse skipped",
            )
        ]

    pages = lighthouse_cfg.get("pages", [])
    min_perf = to_float(lighthouse_cfg.get("min_performance_score", 0.8), 0.8)
    max_lcp = to_float(lighthouse_cfg.get("max_lcp_ms", 2500), 2500)
    max_cls = to_float(lighthouse_cfg.get("max_cls", 0.1), 0.1)
    max_tbt = to_float(lighthouse_cfg.get("max_tbt_ms", 300), 300)

    results: list[LighthouseResult] = []
    lh_dir = out_dir / "lighthouse"
    lh_dir.mkdir(parents=True, exist_ok=True)

    for page in pages:
        page_name = str(page.get("name", "page"))
        page_url = str(page.get("url", "")).strip()
        if not page_url:
            results.append(
                LighthouseResult(
                    page_name=page_name,
                    url=page_url,
                    performance_score=0,
                    lcp_ms=0,
                    cls=0,
                    tbt_ms=0,
                    inp_ms=0,
                    overall_pass=False,
                    message="Missing URL in lighthouse page config",
                )
            )
            continue

        out_prefix = lh_dir / page_name.replace(" ", "_").lower()

        command = [
            npx_path,
            "--yes",
            "lighthouse",
            page_url,
            "--only-categories=performance",
            "--chrome-flags=--headless=new --no-sandbox",
            "--output=json",
            "--output=html",
            "--output-path",
            str(out_prefix),
            "--quiet",
        ]

        try:
            subprocess.run(
                command,
                check=True,
                capture_output=True,
                text=True,
            )
        except subprocess.CalledProcessError as exc:
            err_text = exc.stderr or exc.stdout or "Lighthouse failed"
            results.append(
                LighthouseResult(
                    page_name=page_name,
                    url=page_url,
                    performance_score=0,
                    lcp_ms=0,
                    cls=0,
                    tbt_ms=0,
                    inp_ms=0,
                    overall_pass=False,
                    message=err_text[:300],
                )
            )
            continue

        json_path = Path(f"{out_prefix}.report.json")
        if not json_path.exists():
            json_path = Path(f"{out_prefix}.json")
        if not json_path.exists():
            results.append(
                LighthouseResult(
                    page_name=page_name,
                    url=page_url,
                    performance_score=0,
                    lcp_ms=0,
                    cls=0,
                    tbt_ms=0,
                    inp_ms=0,
                    overall_pass=False,
                    message="Lighthouse JSON output not found",
                )
            )
            continue

        payload = json.loads(json_path.read_text(encoding="utf-8"))
        categories = payload.get("categories", {})
        audits = payload.get("audits", {})

        perf = to_float(categories.get("performance", {}).get("score", 0), 0)
        lcp = to_float(
            audits.get("largest-contentful-paint", {}).get("numericValue", 0),
            0,
        )
        cls = to_float(
            audits.get("cumulative-layout-shift", {}).get("numericValue", 0),
            0,
        )
        tbt = to_float(
            audits.get("total-blocking-time", {}).get("numericValue", 0),
            0,
        )
        inp = to_float(
            audits.get("interaction-to-next-paint", {}).get("numericValue", 0),
            0,
        )

        passed = (
            perf >= min_perf
            and lcp <= max_lcp
            and cls <= max_cls
            and tbt <= max_tbt
        )

        results.append(
            LighthouseResult(
                page_name=page_name,
                url=page_url,
                performance_score=round(perf, 3),
                lcp_ms=round(lcp, 2),
                cls=round(cls, 4),
                tbt_ms=round(tbt, 2),
                inp_ms=round(inp, 2),
                overall_pass=passed,
            )
        )

    return results


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--config",
        default="performance/perf_config.json",
        help="Path to performance config JSON",
    )
    parser.add_argument(
        "--timeout",
        type=float,
        default=15.0,
        help="Per-request timeout in seconds",
    )
    parser.add_argument(
        "--skip-lighthouse",
        action="store_true",
        help="Skip Lighthouse frontend audits",
    )
    args = parser.parse_args()

    config_path = Path(args.config)
    if not config_path.exists():
        raise FileNotFoundError(f"Config file not found: {config_path}")

    config = load_config(config_path)
    base_url = config["base_url"]
    endpoints = config["endpoints"]
    profiles = config["profiles"]
    lighthouse_cfg = config.get("lighthouse", {})

    token = os.getenv("PERF_AUTH_TOKEN")

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    out_dir = Path("performance") / "reports" / timestamp
    out_dir.mkdir(parents=True, exist_ok=True)

    rows: list[dict[str, Any]] = []
    detailed: dict[str, Any] = {
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "base_url": base_url,
        "profiles": profiles,
        "results": [],
        "lighthouse": [],
    }

    print("Running performance suite...")
    print(f"Output directory: {out_dir}")

    for profile in profiles:
        profile_name = profile["name"]
        concurrency = int(profile["concurrency"])
        count = int(profile["requests_per_endpoint"])
        max_p95_ms = float(profile["max_p95_ms"])
        max_error = float(profile["max_error_rate_pct"])

        print(
            f"\nProfile '{profile_name}' "
            f"(concurrency={concurrency}, requests={count})"
        )

        for endpoint in endpoints:
            endpoint_name = endpoint["name"]
            full_url = build_url(
                base_url,
                endpoint["path"],
                endpoint.get("params", {}),
            )

            started = time.perf_counter()
            samples = run_load_test(
                full_url=full_url,
                token=token,
                requests_count=count,
                concurrency=concurrency,
                timeout_s=args.timeout,
            )
            elapsed = time.perf_counter() - started

            summary = summarize(samples, elapsed)
            assessment = nfr_assessment(summary, max_p95_ms, max_error)

            row = {
                "timestamp": timestamp,
                "profile": profile_name,
                "endpoint": endpoint_name,
                "url": full_url,
                "concurrency": concurrency,
                "requests": count,
                "throughput_rps": summary["throughput_rps"],
                "avg_ms": summary["avg_ms"],
                "p90_ms": summary["p90_ms"],
                "p95_ms": summary["p95_ms"],
                "p99_ms": summary["p99_ms"],
                "error_rate_pct": summary["error_rate_pct"],
                "max_allowed_p95_ms": max_p95_ms,
                "max_allowed_error_rate_pct": max_error,
                **assessment,
            }
            rows.append(row)

            detailed["results"].append(
                {
                    "profile": profile_name,
                    "endpoint": endpoint_name,
                    "url": full_url,
                    "summary": summary,
                    "assessment": assessment,
                }
            )

            status = "PASS" if assessment["overall_pass"] else "FAIL"
            print(
                f"  - {endpoint_name}: p95={summary['p95_ms']}ms, "
                f"error={summary['error_rate_pct']}%, status={status}"
            )

    lighthouse_results: list[LighthouseResult] = []
    if not args.skip_lighthouse:
        print("\nRunning Lighthouse audits...")
        lighthouse_results = run_lighthouse(lighthouse_cfg, out_dir)
        for result in lighthouse_results:
            status = "PASS" if result.overall_pass else "FAIL"
            print(
                f"  - {result.page_name}: perf={result.performance_score}, "
                f"LCP={result.lcp_ms}ms, CLS={result.cls}, status={status}"
            )

        detailed["lighthouse"] = [
            {
                "page": result.page_name,
                "url": result.url,
                "performance_score": result.performance_score,
                "lcp_ms": result.lcp_ms,
                "cls": result.cls,
                "tbt_ms": result.tbt_ms,
                "inp_ms": result.inp_ms,
                "overall_pass": result.overall_pass,
                "message": result.message,
            }
            for result in lighthouse_results
        ]

    json_path = out_dir / "api_results.json"
    csv_path = out_dir / "api_summary.csv"
    md_path = out_dir / "performance_report.md"
    lh_csv_path = out_dir / "lighthouse_summary.csv"

    json_path.write_text(json.dumps(detailed, indent=2), encoding="utf-8")
    write_csv(rows, csv_path)
    write_lighthouse_csv(lighthouse_results, lh_csv_path)
    write_markdown(rows, profiles, lighthouse_results, lighthouse_cfg, md_path)

    print("\nDone.")
    print(f"- JSON: {json_path}")
    print(f"- CSV:  {csv_path}")
    print(f"- LH:   {lh_csv_path}")
    print(f"- MD:   {md_path}")


if __name__ == "__main__":
    main()
