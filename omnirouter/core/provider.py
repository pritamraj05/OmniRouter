from enum import Enum
from typing import Optional, Dict, Any

class ProviderType(Enum):
    GROQ = "groq"
    GEMINI = "gemini"
    OPENROUTER = "openai" # OpenRouter is OpenAI compatible
    ANTHROPIC = "anthropic"
    OPENAI = "openai"

class ProviderConfig:
    def __init__(
        self,
        name: str,
        provider_type: ProviderType,
        base_url: str,
        api_key_env: str,
        default_model: str,
        headers: Optional[Dict[str, str]] = None
    ):
        self.name = name
        self.provider_type = provider_type
        self.base_url = base_url
        self.api_key_env = api_key_env
        self.default_model = default_model
        self.headers = headers or {}
