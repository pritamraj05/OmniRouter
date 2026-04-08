import asyncio
import logging
from httpx import AsyncClient
from .load_balancer import LoadBalancer

logger = logging.getLogger("omnirouter.health")

class HealthChecker:
    def __init__(self, load_balancer: LoadBalancer, interval: float = 10.0):
        self.lb = load_balancer
        self.interval = interval
        self._running = False
        self._task = None

    def start(self):
        if not self._running:
            self._running = True
            self._task = asyncio.create_task(self._monitor())

    async def stop(self):
        self._running = False
        if self._task:
            self._task.cancel()
            try:
                await self._task
            except asyncio.CancelledError:
                pass

    async def _monitor(self):
        async with AsyncClient(timeout=3.0) as client:
            while self._running:
                for ep in self.lb.endpoints:
                    # Ping endpoints that might be dead
                    if not ep.is_healthy:
                        try:
                            # Typically an endpoint should implement a /health path.
                            # For pure checking, just getting the root or checking connection is a start.
                            resp = await client.head(ep.url)
                            if resp.status_code < 500:
                                ep.circuit_breaker.record_success()
                                logger.info(f"Health Monitor: Endpoint {ep.url} recovered.")
                        except Exception:
                            pass
                await asyncio.sleep(self.interval)
