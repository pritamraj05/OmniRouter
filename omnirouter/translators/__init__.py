from .base import OpenAIChatCompletionRequest, OpenAIChatCompletionResponse
from .gemini import GeminiTranslator
from .openai_translator import OpenAITranslator, AnthropicTranslator
from ..core.provider import ProviderType

def get_translator(provider_type: ProviderType):
    if provider_type == ProviderType.GEMINI:
        return GeminiTranslator
    elif provider_type == ProviderType.ANTHROPIC:
        return AnthropicTranslator
    else:
        return OpenAITranslator
