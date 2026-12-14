#!/usr/bin/env python3
"""
Empirical Performance & Drift-Detection Benchmark for Telecom Cutover Validator.
Generates 10,000 synthetic telecom subscriber/routing records with controlled
anomalies (routing drift and unmasked CPNI) and measures audit latency & recall.
"""

import json
import sys
import tempfile
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "validator"))
from cutover_validator import compute_record_hash


def generate_synthetic_batch(num_records: int = 10000, injected_anomalies: int = 25) -> dict:
    legacy = []
    cloud = []
    gateways = ["GW-EAST-01", "GW-EAST-02", "GW-CENTRAL-01", "GW-WEST-01"]

    for i in range(num_records):
        sub_id = f"SUB-{100000 + i}"
        lrn = f"703-555-{i % 10000:04d}"
        gw = gateways[i % len(gateways)]
        status = "ACTIVE" if i % 15 != 0 else "SUSPENDED"

        legacy.append({
            "subscriber_id": sub_id,
            "portability_lrn": lrn,
            "routing_gateway": gw,
            "account_status": status,
        })

        # Inject controlled anomalies into the first N records
        if i < injected_anomalies:
            if i % 2 == 0:
                # Routing gateway drift
                cloud.append({
                    "subscriber_id": sub_id,
                    "portability_lrn": lrn,
                    "routing_gateway": "GW-DRIFT-99",
                    "account_status": status,
                    "cpni_masked": True,
                })
            else:
                # Unmasked CPNI compliance violation
                cloud.append({
                    "subscriber_id": sub_id,
                    "portability_lrn": lrn,
                    "routing_gateway": gw,
                    "account_status": status,
                    "cpni_masked": False,
                })
        else:
            cloud.append({
                "subscriber_id": sub_id,
                "portability_lrn": lrn,
                "routing_gateway": gw,
                "account_status": status,
                "cpni_masked": True,
            })

    return {
        "batch_id": f"BENCH-TEL-{num_records}",
        "legacy_records": legacy,
        "cloud_records": cloud,
    }


def execute_benchmark(num_records: int = 10000, injected_anomalies: int = 25) -> None:
    batch = generate_synthetic_batch(num_records, injected_anomalies)
    legacy_map = {r["subscriber_id"]: r for r in batch["legacy_records"]}
    cloud_map = {r["subscriber_id"]: r for r in batch["cloud_records"]}

    start_time = time.perf_counter()
    detected = 0
    for sub_id, leg in legacy_map.items():
        cld = cloud_map.get(sub_id)
        if not cld or not cld.get("cpni_masked", False):
            detected += 1
            continue
        if compute_record_hash(leg) != compute_record_hash(cld):
            detected += 1
    elapsed = time.perf_counter() - start_time

    throughput = num_records / elapsed if elapsed > 0 else 0.0
    recall = (detected / injected_anomalies * 100.0) if injected_anomalies else 100.0

    print("=" * 72)
    print("TELECOM CUTOVER VALIDATOR — EMPIRICAL PERFORMANCE BENCHMARK")
    print("=" * 72)
    print(f"Total Records Audited    : {num_records:,}")
    print(f"Injected Anomalies       : {injected_anomalies}")
    print(f"Anomalies Detected       : {detected} ({recall:.2f}% Recall)")
    print(f"Total Execution Time     : {elapsed:.4f} seconds")
    print(f"Audit Throughput         : {throughput:,.0f} records/second")
    print("=" * 72)


if __name__ == "__main__":
    execute_benchmark(10000, 25)
