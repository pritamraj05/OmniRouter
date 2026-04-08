<h1 align="center">
  🚀 OmniRouter
</h1>

<h4 align="center">Blazing-fast, Millisecond Failover & Intelligent API Routing Library for Python.</h4>

<p align="center">
  <img alt="Python Version" src="https://img.shields.io/badge/python-3.8%2B-blue">
  <img alt="License" src="https://img.shields.io/badge/license-MIT-green">
  <img alt="Asyncio" src="https://img.shields.io/badge/Framework-Asyncio-informational">
  <img alt="Latency" src="https://img.shields.io/badge/Failover-1ms-ff69b4">
  <img alt="Stars" src="https://img.shields.io/github/stars/yourusername/OmniRouter?style=social">
</p>

## 🌟 Why OmniRouter?

Are your background jobs failing because an external API went down? Is uneven traffic distribution causing your microservices to timeout?

**OmniRouter** is designed to eliminate downtime caused by external API failures. It acts as an extremely lightweight, intelligent HTTP client wrapper that automatically routes your requests across multiple identical endpoints. If an endpoint struggles or goes down, **OmniRouter intercepts the failure and flawlessly redirects the traffic to a healthy backup in milliseconds**—so your application never skips a beat.

## ✨ Key Features

- ⚡ **Millisecond Failover:** Sub-millisecond switching to healthy endpoints upon 5xx errors or timeouts.
- 🧠 **Smart Load Balancing:** Distribute traffic using Round-Robin, Least Connectivity, or Weighted algorithms.
- 🛡️ **Circuit Breaker Pattern:** Automatically isolates dead endpoints to prevent cascading system failures.
- 🩺 **Background Health Checks:** Continuously pings APIs in the background and resuscitates endpoints once they recover.
- 🚀 **100% Asynchronous:** Built on top of `asyncio` and `httpx` for maximum high-concurrency performance.
- 🔌 **Plug & Play Integration:** Designed to gracefully wrap your existing HTTP requests with barely any code changes.

## 📦 Installation

```bash
pip install omnirouter
```
*(Note: Library under active development)*

## 💡 Quick Start

Integrating OmniRouter takes less than 3 lines of code! 

```python
import asyncio
from omnirouter import OmniClient, Strategy

# Define your resilient endpoints (e.g., primary, secondary, and fallback servers)
API_ENDPOINTS = [
    "https://api-us-east.example.com",
    "https://api-eu-west.example.com", 
    "https://api-backup.example.com"
]

async def main():
    # Initialize the client with Round-Robin strategy and Circuit Breaker enabled
    async with OmniClient(
        base_urls=API_ENDPOINTS,
        strategy=Strategy.ROUND_ROBIN,
        failover=True 
    ) as client:
        
        # Make a request!
        # If us-east is down, OmniRouter magically switches to eu-west without throwing an error!
        response = await client.get("/v1/users")
        print(response.json())

if __name__ == "__main__":
    asyncio.run(main())
```

## 🏗️ Architecture Under the Hood

The magic of OmniRouter relies on four highly optimized core engines running concurrently:

1. **Router Engine (`router.py»`)**: The asynchronous heart mapping incoming requests to healthy endpoints.
2. **Circuit Breaker (`circuit_breaker.py»`)**: Monitors HTTP status codes and latencies. If error thresholds surpass predefined limits, it trips the circuit.
3. **Health Monitor (`health_check.py»`)**: A background daemon that intermittently pings failing servers, seamlessly reintroducing them to the pool once they heal.
4. **Load Balancer (`load_balancer.py»`)**: Dynamically evaluates the current load and latency to pick the optimal server for the next request.

## 🤝 Contributing

We want OmniRouter to become the gold standard for API resilience in Python. Send us PRs, report bugs, and most importantly, **star the repository** if this project saved your production environment!

## 📜 License

MIT License - feel free to use it in your commercial and open-source projects!
