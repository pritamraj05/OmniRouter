import httpx
import logging
from typing import List, Optional, Any
from .core.load_balancer import LoadBalancer
from .core.health_check import HealthChecker
from .strategy import Strategy

logger = logging.getLogger("omnirouter.client")

class OmniClient:
    def __init__(
        self,
        base_urls: List[str],
        strategy: Strategy = Strategy.ROUND_ROBIN,
        failover: bool = True,
        max_retries: int = 3,
        timeout: float = 5.0
    ):
        if not base_urls:
            raise ValueError("base_urls cannot be empty")
            
        self.lb = LoadBalancer(base_urls=base_urls, strategy=strategy)
        self.failover = failover
        self.max_retries = max_retries
        self.timeout = timeout
        
        self.health_checker = HealthChecker(self.lb)
        self._client = httpx.AsyncClient(timeout=self.timeout)

    async def __aenter__(self):
        self.health_checker.start()
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        await self.health_checker.stop()
        await self._client.aclose()

    async def request(self, method: str, url: str, **kwargs) -> httpx.Response:
        attempts = 0
        last_exception = None

        while attempts < self.max_retries:
            try:
                # 1. Get an endpoint
                endpoint = self.lb.get_next_endpoint()
            except Exception as e:
                # All points dead
                raise RuntimeError("OmniRouter: All endpoints are currently down.") from e

            # 2. Build full URL
            full_url = f"{endpoint.url}{url}"
            endpoint.active_requests += 1

            try:
                # 3. Execute request
                response = await self._client.request(method, full_url, **kwargs)

                # 4. Success criteria (2xx, 3xx, 4xx are usually not server failures)
                if response.status_code >= 500:
                    endpoint.circuit_breaker.record_failure()
                    logger.warning(f"Endpoint {endpoint.url} failed with status {response.status_code}")
                    if self.failover:
                        attempts += 1
                        continue # Try next endpoint instantly
                else:
                    endpoint.circuit_breaker.record_success()
                    return response

            except (httpx.ConnectError, httpx.TimeoutException) as e:
                # Connection or timeout -> server might be down
                endpoint.circuit_breaker.record_failure()
                last_exception = e
                logger.warning(f"Endpoint {endpoint.url} unreachable: {e}")
                if self.failover:
                    attempts += 1
                    continue
            finally:
                endpoint.active_requests -= 1

        raise RuntimeError(f"OmniRouter: Request failed after {self.max_retries} attempts. Last error: {last_exception}")

    async def get(self, url: str, **kwargs) -> httpx.Response:
        return await self.request("GET", url, **kwargs)

    async def post(self, url: str, **kwargs) -> httpx.Response:
        return await self.request("POST", url, **kwargs)
        
    async def put(self, url: str, **kwargs) -> httpx.Response:
        return await self.request("PUT", url, **kwargs)
        
    async def delete(self, url: str, **kwargs) -> httpx.Response:
        return await self.request("DELETE", url, **kwargs)
