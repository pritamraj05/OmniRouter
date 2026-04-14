import random
from typing import List, Dict, Optional
from .circuit_breaker import CircuitBreaker
from .provider import ProviderConfig
from omnirouter.strategy import Strategy

class Endpoint:
    def __init__(self, index: int, config: ProviderConfig):
        self.index = index
        self.config = config
        self.url = config.base_url.rstrip('/')
        self.circuit_breaker = CircuitBreaker()
        self.active_requests = 0

    @property
    def is_healthy(self) -> bool:
        return self.circuit_breaker.can_request()

class LoadBalancer:
    def __init__(self, provider_configs: List[ProviderConfig], strategy: Strategy = Strategy.ROUND_ROBIN):
        self.endpoints = [Endpoint(i, config) for i, config in enumerate(provider_configs)]
        self.strategy = strategy
        self._current_index = 0

    def get_healthy_endpoints(self) -> List[Endpoint]:
        return [ep for ep in self.endpoints if ep.is_healthy]

    def get_next_endpoint(self) -> Endpoint:
        healthy = self.get_healthy_endpoints()
        if not healthy:
            raise Exception("All AI providers are currently exhausted or dead.")

        if self.strategy == Strategy.ROUND_ROBIN:
            endpoint = healthy[self._current_index % len(healthy)]
            self._current_index += 1
            return endpoint

        elif self.strategy == Strategy.LEAST_CONNECTIONS:
            return min(healthy, key=lambda ep: ep.active_requests)

        elif self.strategy == Strategy.RANDOM:
            return random.choice(healthy)

        return healthy[0]
