import time
from enum import Enum

class CircuitState(Enum):
    CLOSED = "closed"       # Everything is fine
    OPEN = "open"           # Dead endpoint, do not use
    HALF_OPEN = "half_open" # Testing to see if it recovered

class CircuitBreaker:
    def __init__(self, failure_threshold: int = 3, recovery_timeout: float = 30.0):
        self.failure_threshold = failure_threshold
        self.recovery_timeout = recovery_timeout
        self.state = CircuitState.CLOSED
        self.failures = 0
        self.last_failure_time = 0.0

    def record_failure(self):
        """Records a failure and opens the circuit if threshold is exceeded."""
        self.failures += 1
        self.last_failure_time = time.time()
        if self.failures >= self.failure_threshold:
            self.state = CircuitState.OPEN

    def record_success(self):
        """Resets the circuit on successful request."""
        self.failures = 0
        self.state = CircuitState.CLOSED

    def can_request(self) -> bool:
        """Checks if a request is allowed to pass through."""
        if self.state == CircuitState.CLOSED:
            return True
        
        if self.state == CircuitState.OPEN:
            # Check if enough time passed to try again (Half-Open)
            if time.time() - self.last_failure_time > self.recovery_timeout:
                self.state = CircuitState.HALF_OPEN
                return True
            return False
            
        if self.state == CircuitState.HALF_OPEN:
            # In half-open, we only allow one test request (caller logic typically handles this)
            return True

        return False
