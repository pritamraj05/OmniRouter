import random
from typing import List, Dict
from .circuit_breaker import CircuitBreaker
from omnirouter.strategy import Strategy

class Endpoint:
    def __init__(self, index: int, url: str):
        self.index = index
        self.url = url
        self.circuit_breaker = CircuitBreaker()
        self.active_requests = 0

    @property
    def is_healthy(self) -> bool:
        return self.circuit_breaker.can_request()

class LoadBalancer:
    def __init__(self, base_urls: List[str], strategy: Strategy = Strategy.ROUND_ROBIN):
        self.endpoints = [Endpoint(i, url.rstrip('/')) for i, url in enumerate(base_urls)]
        self.strategy = strategy
        self._current_index = 0

    def get_healthy_endpoints(self) -> List[Endpoint]:
        return [ep for ep in self.endpoints if ep.is_healthy]

    def get_next_endpoint(self) -> Endpoint:
        healthy = self.get_healthy_endpoints()
        if not healthy:
            raise Exception("All endpoints are exhausted or open (dead).")

        if self.strategy == Strategy.ROUND_ROBIN:
            endpoint = healthy[self._current_index % len(healthy)]
            self._current_index += 1
            return endpoint

        elif self.strategy == Strategy.LEAST_CONNECTIONS:
            return min(healthy, key=lambda ep: ep.active_requests)

        elif self.strategy == Strategy.RANDOM:
            return random.choice(healthy)

        return healthy[0]
