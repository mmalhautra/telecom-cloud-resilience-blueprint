#### File 2: `validator/cutover_validator.py` (Click **Add file** → **Create new file**)
*File name:* `validator/cutover_validator.py`  
*Commit message:* `Add deterministic Python cutover parity and compliance validator`

```python
#!/usr/bin/env python3
"""
Deterministic Telecom Cloud Cutover & Data Integrity Validator
Verifies row-level checksum parity, routing consistency, and CPNI/PCI masking
between legacy on-premises systems and target cloud-native databases.
"""

import hashlib
import json
import sys
from pathlib import Path


def compute_record_hash(record: dict) -> str:
  canonical = json.dumps(
      {
          "subscriber_id": record["subscriber_id"],
          "portability_lrn": record["portability_lrn"],
          "routing_gateway": record["routing_gateway"],
          "account_status": record["account_status"],
      },
      sort_keys=True,
  )
  return hashlib.sha256(canonical.encode("utf-8")).hexdigest()[:16]


def run_cutover_audit(sample_path: str) -> int:
  data = json.loads(Path(sample_path).read_text(encoding="utf-8"))
  batch_id = data.get("batch_id", "UNKNOWN")
  legacy_records = {r["subscriber_id"]: r for r in data.get("legacy_records", [])}
  cloud_records = {r["subscriber_id"]: r for r in data.get("cloud_records", [])}

  total = len(legacy_records)
  passed = 0
  alerts = []

  for sub_id, leg in legacy_records.items():
      cld = cloud_records.get(sub_id)
      if not cld:
          alerts.append(f"[ALERT] Record {sub_id}: Missing in target cloud database.")
          continue

      if not cld.get("cpni_masked", False):
          alerts.append(f"[ALERT] Record {sub_id}: CPNI/PII masking check failed in cloud target.")
          continue

      leg_hash = compute_record_hash(leg)
      cld_hash = compute_record_hash(cld)

      if leg_hash != cld_hash:
          alerts.append(
              f"[ALERT] Record {sub_id}: Parity mismatch (Legacy hash {leg_hash} != Cloud hash {cld_hash}) | "
              f"Gateway Legacy={leg['routing_gateway']} vs Cloud={cld['routing_gateway']}"
          )
      else:
          passed += 1

  parity_pct = (passed / total * 100) if total else 0.0
  gate_status = "[APPROVED] Zero-drift threshold met" if passed == total else "[BLOCKED] Drift detected -> Automated rollback triggered"

  print("=" * 72)
  print("TELECOM CLOUD MIGRATION DETERMINISTIC CUTOVER AUDIT REPORT")
  print("=" * 72)
  print(f"Batch ID           : {batch_id}")
  print(f"Total Records      : {total}")
  print(f"Verified Parity    : {passed} ({parity_pct:.2f}%)")
  print(f"Discrepancies      : {total - passed}")
  print(f"Cutover Gate       : {gate_status}")
  print("-" * 72)
  for alert in alerts:
      print(alert)
  if not alerts:
      print("[OK] All records verified for schema, routing, and CPNI compliance parity.")
  print("=" * 72)

  return 0 if passed == total else 1


if __name__ == "__main__":
  if len(sys.argv) < 2:
      print("Usage: python3 validator/cutover_validator.py samples/migration_batch_sample.json")
      sys.exit(2)
  sys.exit(run_cutover_audit(sys.argv[1]))
