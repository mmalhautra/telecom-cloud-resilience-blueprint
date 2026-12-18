class AdaptiveCircuitBreaker:
    def __init__(self, failure_threshold: int = 3):
        self.failure_threshold = failure_threshold
        self.consecutive_failures = 0
        self.state = "CLOSED"

    def record_result(self, status: str) -> str:
        if status == "FAIL":
            self.consecutive_failures += 1
            if self.consecutive_failures >= self.failure_threshold:
                self.state = "OPEN"
        else:
            self.consecutive_failures = 0
            self.state = "CLOSED"
        return self.state
