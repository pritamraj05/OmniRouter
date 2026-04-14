import os
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, status
from fastapi.responses import JSONResponse
from omnirouter.client import OmniClient
from omnirouter.core.provider import ProviderConfig, ProviderType
from omnirouter.strategy import Strategy
from omnirouter.translators import OpenAIChatCompletionRequest

load_dotenv()

app = FastAPI(title="OmniRouter Hydra Edition 🐉")

# Default Provider Configs
PROVIDERS = [
    ProviderConfig(
        name="Groq",
        provider_type=ProviderType.GROQ,
        base_url="https://api.groq.com/openai/v1/chat/completions",
        api_key_env="GROQ_API_KEY",
        default_model="llama3-8b-8192"
    ),
    ProviderConfig(
        name="Gemini",
        provider_type=ProviderType.GEMINI,
        base_url="https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
        api_key_env="GEMINI_API_KEY",
        default_model="gemini-pro"
    ),
    ProviderConfig(
        name="OpenRouter",
        provider_type=ProviderType.OPENROUTER,
        base_url="https://openrouter.ai/api/v1/chat/completions",
        api_key_env="OPENROUTER_API_KEY",
        default_model="openai/gpt-3.5-turbo",
        headers={"HTTP-Referer": "http://localhost"}
    )
]

# Initialize OmniClient
omni_client = OmniClient(provider_configs=PROVIDERS, strategy=Strategy.ROUND_ROBIN)

@app.on_event("startup")
async def startup_event():
    # Start health checks in background
    omni_client.health_checker.start()

@app.on_event("shutdown")
async def shutdown_event():
    await omni_client.health_checker.stop()
    await omni_client._client.aclose()

@app.post("/v1/chat/completions")
async def chat_completions(request: OpenAIChatCompletionRequest):
    try:
        response = await omni_client.chat_completion(request)
        return JSONResponse(content=response, status_code=status.HTTP_200_OK)
    except RuntimeError as e:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Internal Error: {e}"
        )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
