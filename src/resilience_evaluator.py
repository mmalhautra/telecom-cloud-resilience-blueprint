import json
import time
from pathlib import Path

class ResilienceEvaluator:
    def __init__(self, schema_path: str = "schemas/telecom_failure_taxonomy.json"):
        self.schema = json.loads(Path(schema_path).read_text())

    def evaluate(self, event: dict) -> dict:
        start = time.perf_counter()
        triggered = []
        for rule in self.schema["failure_modes"]:
            val = event.get(rule["metric"], 0)
            if rule["operator"] == "gt" and val > rule["threshold"]:
                triggered.append({
                    "rule_id": rule["rule_id"],
                    "code": rule["code"],
                    "remediation": rule["remediation"]
                })
        elapsed_ms = (time.perf_counter() - start) * 1000
        return {
            "event_id": event.get("event_id"),
            "status": "FAIL" if triggered else "PASS",
            "triggered_rules": triggered,
            "latency_ms": round(elapsed_ms, 4)
        }
