from src.resilience_evaluator import ResilienceEvaluator

def test_healthy_telemetry_passes():
    evaluator = ResilienceEvaluator()
    event = {
        "event_id": "TEL-001",
        "packet_loss_pct": 0.5,
        "bgp_updates_per_min": 5,
        "queue_depth": 300
    }
    res = evaluator.evaluate(event)
    assert res["status"] == "PASS"
    assert res["triggered_rules"] == []

def test_packet_loss_triggers_rule_tel_001():
    evaluator = ResilienceEvaluator()
    event = {
        "event_id": "TEL-002",
        "packet_loss_pct": 22.4,
        "bgp_updates_per_min": 5,
        "queue_depth": 300
    }
    res = evaluator.evaluate(event)
    assert res["status"] == "FAIL"
    assert res["triggered_rules"][0]["rule_id"] == "RULE-TEL-001"

def test_bgp_flap_triggers_rule_tel_002():
    evaluator = ResilienceEvaluator()
    event = {
        "event_id": "TEL-003",
        "packet_loss_pct": 0.2,
        "bgp_updates_per_min": 85,
        "queue_depth": 200
    }
    res = evaluator.evaluate(event)
    assert res["status"] == "FAIL"
    assert res["triggered_rules"][0]["rule_id"] == "RULE-TEL-002"

def test_empty_payload_handled_safely():
    evaluator = ResilienceEvaluator()
    res = evaluator.evaluate({})
    assert res["status"] == "PASS"

def test_dns_ttl_violation_triggers_rule_tel_005():
    evaluator = ResilienceEvaluator()
    event = {
        "event_id": "TEL-004",
        "packet_loss_pct": 0.1,
        "bgp_updates_per_min": 4,
        "queue_depth": 150,
        "dns_ttl_sec": 300
    }
    res = evaluator.evaluate(event)
    assert res["status"] == "FAIL"
    assert res["triggered_rules"][0]["rule_id"] == "RULE-TEL-005"
    assert res["triggered_rules"][0]["remediation"] == "BLOCK_DNS_CUTOVER"

def test_dns_ttl_boundary_60s_passes():
    evaluator = ResilienceEvaluator()
    event = {
        "event_id": "TEL-005",
        "packet_loss_pct": 0.1,
        "bgp_updates_per_min": 4,
        "queue_depth": 150,
        "dns_ttl_sec": 60
    }
    res = evaluator.evaluate(event)
    assert res["status"] == "PASS"
