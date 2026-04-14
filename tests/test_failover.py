import asyncio
import os
import json
from unittest.mock import AsyncMock, MagicMock, patch
from omnirouter import OmniClient, ProviderConfig, ProviderType, Strategy

async def test_swarm_failover():
    # Setup dummy environment for testing
    os.environ["GROQ_API_KEY"] = "mock_groq"
    os.environ["GEMINI_API_KEY"] = "mock_gemini"

    providers = [
        ProviderConfig(
            name="Groq",
            provider_type=ProviderType.GROQ,
            base_url="https://api.groq.com/mock",
            api_key_env="GROQ_API_KEY",
            default_model="llama3"
        ),
        ProviderConfig(
            name="Gemini",
            provider_type=ProviderType.GEMINI,
            base_url="https://generativelanguage.googleapis.com/mock",
            api_key_env="GEMINI_API_KEY",
            default_model="gemini-pro"
        )
    ]

    client = OmniClient(provider_configs=providers, strategy=Strategy.ROUND_ROBIN)

    # Mock responses
    # 1. Groq (429 Rate Limit)
    # 2. Gemini (200 Success)
    
    mock_response_fail = MagicMock()
    mock_response_fail.status_code = 429
    
    mock_response_success = MagicMock()
    mock_response_success.status_code = 200
    mock_response_success.json.return_value = {
        "candidates": [{
            "content": {"parts": [{"text": "Success after failover!"}]},
            "finishReason": "STOP"
        }],
        "usageMetadata": {"promptTokenCount": 10, "candidatesTokenCount": 10, "totalTokenCount": 20}
    }

    with patch.object(client._client, 'post') as mock_post:
        mock_post.side_effect = [mock_response_fail, mock_response_success]
        
        request = {"messages": [{"role": "user", "content": "Hi"}], "model": "any"}
        response = await client.chat_completion(request)
        
        print(f"Test Status: {response['choices'][0]['message']['content']}")
        assert "Success" in response["choices"][0]["message"]["content"]
        
    await client._client.aclose()
    print("✅ Failover Verification Complete")

if __name__ == "__main__":
    asyncio.run(test_swarm_failover())
