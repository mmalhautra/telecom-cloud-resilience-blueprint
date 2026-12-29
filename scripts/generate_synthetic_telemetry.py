import json
import random
from pathlib import Path

def generate_events(count: int = 1000, seed: int = 42) -> list[dict]:
    random.seed(seed)
    regions = ["us-east-1", "us-west-2", "us-central-1"]
    events = []
    for i in range(count):
        is_anomaly = random.random() < 0.15
        events.append({
            "event_id": f"TEL-{i:05d}",
            "region": random.choice(regions),
            "packet_loss_pct": round(random.uniform(16.0, 45.0), 2) if is_anomaly else round(random.uniform(0.0, 2.5), 2),
            "bgp_updates_per_min": random.randint(55, 140) if is_anomaly else random.randint(1, 15),
            "queue_depth": random.randint(5200, 9500) if is_anomaly else random.randint(100, 1200),
            "dns_ttl_sec": random.randint(120, 3600) if is_anomaly else random.randint(15, 60),
            "expected_anomaly": is_anomaly
        })
    return events

if __name__ == "__main__":
    Path("data").mkdir(exist_ok=True)
    payload = generate_events(1000)
    Path("data/sample_telemetry_1k.json").write_text(json.dumps(payload, indent=2))
    print(f"Generated {len(payload)} telemetry records with DNS TTL metrics.")
