import asyncio
import logging
from omnirouter import OmniClient, Strategy

# Setup basic logging to see failover in action
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("omnirouter")
logger.setLevel(logging.INFO)

# Imagine these are 3 identical microservices.
# 1 and 2 are intentionally bad URLs to simulate failure.
API_ENDPOINTS = [
    "http://localhost:9991", # Dead
    "http://localhost:9992", # Dead
    "https://jsonplaceholder.typicode.com" # Alive (Mock external API)
]

async def main():
    print("🚀 Starting OmniRouter Failover Test...")
    
    # Initialize our resilient client
    async with OmniClient(
        base_urls=API_ENDPOINTS,
        strategy=Strategy.ROUND_ROBIN,
        failover=True 
    ) as client:
        
        print("\nSending request to fetch a user...")
        # Even though first 2 endpoints are dead, this will seamlessly route to the 3rd!
        response = await client.get("/users/1")
        
        if response.status_code == 200:
            print("\n✅ Success! Data perfectly retrieved:")
            print(response.json())
        else:
            print(f"❌ Failed with STATUS: {response.status_code}")

if __name__ == "__main__":
    asyncio.run(main())
