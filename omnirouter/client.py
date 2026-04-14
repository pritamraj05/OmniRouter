import httpx
import logging
import os
from typing import List, Optional, Any, Dict
from .core.load_balancer import LoadBalancer
from .core.health_check import HealthChecker
from .core.provider import ProviderConfig, ProviderType
from .translators import get_translator, OpenAIChatCompletionRequest, OpenAIChatCompletionResponse
from .strategy import Strategy

logger = logging.getLogger("omnirouter.client")

class OmniClient:
    def __init__(
        self,
        provider_configs: List[ProviderConfig],
        strategy: Strategy = Strategy.ROUND_ROBIN,
        failover: bool = True,
        max_retries: int = None,
        timeout: float = 10.0
    ):
        if not provider_configs:
            raise ValueError("provider_configs cannot be empty")
            
        self.lb = LoadBalancer(provider_configs=provider_configs, strategy=strategy)
        self.failover = failover
        self.max_retries = max_retries if max_retries is not None else len(provider_configs)
        self.timeout = timeout
        
        self.health_checker = HealthChecker(self.lb)
        self._client = httpx.AsyncClient(timeout=self.timeout)

    async def __aenter__(self):
        self.health_checker.start()
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        await self.health_checker.stop()
        await self._client.aclose()

    async def chat_completion(self, request: OpenAIChatCompletionRequest) -> OpenAIChatCompletionResponse:
        attempts = 0
        last_exception = None

        while attempts < self.max_retries:
            try:
                endpoint = self.lb.get_next_endpoint()
            except Exception as e:
                raise RuntimeError("OmniRouter: All AI providers are currently down or exhausted.") from e

            config = endpoint.config
            api_key = os.getenv(config.api_key_env)
            
            if not api_key:
                logger.error(f"Missing API key for {config.name} ({config.api_key_env})")
                attempts += 1
                continue

            # 1. Translate request
            translator = get_translator(config.provider_type)
            provider_req = translator.to_provider_request(request)
            
            # Use default model if not in request
            if "model" not in provider_req:
                provider_req["model"] = config.default_model

            # 2. Build Request
            url = endpoint.url
            headers = {
                "Content-Type": "application/json",
                **config.headers
            }

            # Handle Provider specific auth
            if config.provider_type == ProviderType.GEMINI:
                url = f"{url}?key={api_key}"
            elif config.provider_type == ProviderType.ANTHROPIC:
                headers["X-Api-Key"] = api_key
                headers["anthropic-version"] = "2023-06-01"
            else:
                headers["Authorization"] = f"Bearer {api_key}"

            endpoint.active_requests += 1
            try:
                response = await self._client.post(url, headers=headers, json=provider_req)

                if response.status_code == 200:
                    endpoint.circuit_breaker.record_success()
                    # 3. Translate response back
                    return translator.from_provider_response(response.json())
                
                elif response.status_code == 429 or response.status_code >= 500:
                    endpoint.circuit_breaker.record_failure()
                    logger.warning(f"Provider {config.name} failed with status {response.status_code}. Retrying...")
                    if self.failover:
                        attempts += 1
                        continue
                else:
                    logger.error(f"Provider {config.name} returned unhandled error {response.status_code}: {response.text}")
                    attempts += 1
                    continue

            except (httpx.ConnectError, httpx.TimeoutException) as e:
                endpoint.circuit_breaker.record_failure()
                last_exception = e
                logger.warning(f"Provider {config.name} unreachable: {e}")
                if self.failover:
                    attempts += 1
                    continue
            finally:
                endpoint.active_requests -= 1

        raise RuntimeError(f"OmniRouter: Swarm failed after {self.max_retries} provider attempts. Last error: {last_exception}")
