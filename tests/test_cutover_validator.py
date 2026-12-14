#!/usr/bin/env python3
"""
Unit test suite for the Deterministic Telecom Cloud Cutover Validator.
Covers zero-drift approval, routing gateway mismatch blocking, and CPNI masking enforcement.
"""

import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "validator"))
from cutover_validator import run_cutover_audit


class TestCutoverValidator(unittest.TestCase):
    def _write_temp_batch(self, payload: dict) -> str:
        tmp = tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False, encoding="utf-8")
        json.dump(payload, tmp)
        tmp.close()
        return tmp.name

    def test_zero_drift_batch_approved(self):
        payload = {
            "batch_id": "TEST-PASS-001",
            "legacy_records": [
                {
                    "subscriber_id": "SUB-9001",
                    "portability_lrn": "703-555-0100",
                    "routing_gateway": "GW-EAST-01",
                    "account_status": "ACTIVE",
                }
            ],
            "cloud_records": [
                {
                    "subscriber_id": "SUB-9001",
                    "portability_lrn": "703-555-0100",
                    "routing_gateway": "GW-EAST-01",
                    "account_status": "ACTIVE",
                    "cpni_masked": True,
                }
            ],
        }
        path = self._write_temp_batch(payload)
        self.assertEqual(run_cutover_audit(path), 0)

    def test_routing_mismatch_blocked(self):
        payload = {
            "batch_id": "TEST-FAIL-001",
            "legacy_records": [
                {
                    "subscriber_id": "SUB-9002",
                    "portability_lrn": "703-555-0101",
                    "routing_gateway": "GW-EAST-01",
                    "account_status": "ACTIVE",
                }
            ],
            "cloud_records": [
                {
                    "subscriber_id": "SUB-9002",
                    "portability_lrn": "703-555-0101",
                    "routing_gateway": "GW-WEST-09",
                    "account_status": "ACTIVE",
                    "cpni_masked": True,
                }
            ],
        }
        path = self._write_temp_batch(payload)
        self.assertEqual(run_cutover_audit(path), 1)

    def test_unmasked_cpni_blocked(self):
        payload = {
            "batch_id": "TEST-FAIL-002",
            "legacy_records": [
                {
                    "subscriber_id": "SUB-9003",
                    "portability_lrn": "703-555-0102",
                    "routing_gateway": "GW-EAST-01",
                    "account_status": "ACTIVE",
                }
            ],
            "cloud_records": [
                {
                    "subscriber_id": "SUB-9003",
                    "portability_lrn": "703-555-0102",
                    "routing_gateway": "GW-EAST-01",
                    "account_status": "ACTIVE",
                    "cpni_masked": False,
                }
            ],
        }
        path = self._write_temp_batch(payload)
        self.assertEqual(run_cutover_audit(path), 1)


if __name__ == "__main__":
    unittest.main()
