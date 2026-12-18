from src.circuit_breaker import AdaptiveCircuitBreaker

def test_circuit_breaker_trips_after_threshold():
    cb = AdaptiveCircuitBreaker(failure_threshold=3)
    assert cb.record_result("FAIL") == "CLOSED"
    assert cb.record_result("FAIL") == "CLOSED"
    assert cb.record_result("FAIL") == "OPEN"

def test_circuit_breaker_recovers_on_pass():
    cb = AdaptiveCircuitBreaker(failure_threshold=2)
    cb.record_result("FAIL")
    cb.record_result("FAIL")
    assert cb.state == "OPEN"
    assert cb.record_result("PASS") == "CLOSED"
