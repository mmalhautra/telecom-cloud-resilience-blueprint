import statistics
import time
from pathlib import Path
from scripts.generate_synthetic_telemetry import generate_events
from src.resilience_evaluator import ResilienceEvaluator

def main():
    events = generate_events(count=5000, seed=42)
    evaluator = ResilienceEvaluator()
    latencies = []
    correct = 0

    t0 = time.perf_counter()
    for ev in events:
        res = evaluator.evaluate(ev)
        latencies.append(res["latency_ms"])
        predicted = res["status"] == "FAIL"
        if predicted == ev["expected_anomaly"]:
            correct += 1
    total_sec = time.perf_counter() - t0

    latencies.sort()
    p50 = statistics.median(latencies)
    p95 = latencies[int(len(latencies) * 0.95)]
    p99 = latencies[int(len(latencies) * 0.99)]
    throughput = round(len(events) / total_sec, 1)
    accuracy = round((correct / len(events)) * 100, 2)

    report = f"""# Empirical Benchmark Report (5,000 Events)

| Metric | Measured Value |
| :--- | :--- |
| Total Events Evaluated | {len(events)} |
| Classification Accuracy | {accuracy}% |
| Throughput | {throughput} events/sec |
| p50 Latency | {p50:.4f} ms |
| p95 Latency | {p95:.4f} ms |
| p99 Latency | {p99:.4f} ms |
"""
    Path("benchmarks").mkdir(exist_ok=True)
    Path("benchmarks/BENCHMARK_REPORT.md").write_text(report)
    print(report)

if __name__ == "__main__":
    main()
