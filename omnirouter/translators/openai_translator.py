from .base import BaseTranslator, OpenAIChatCompletionRequest, OpenAIChatCompletionResponse
from typing import Dict, Any

class OpenAITranslator(BaseTranslator):
    @staticmethod
    def to_provider_request(openai_request: OpenAIChatCompletionRequest) -> Dict[str, Any]:
        return openai_request # Already in format

    @staticmethod
    def from_provider_response(resp: Dict[str, Any]) -> OpenAIChatCompletionResponse:
        return resp # Already in format

class AnthropicTranslator(BaseTranslator):
    @staticmethod
    def to_provider_request(openai_request: OpenAIChatCompletionRequest) -> Dict[str, Any]:
        messages = []
        system = ""
        for msg in openai_request.get("messages", []):
            if msg["role"] == "system":
                system = msg["content"]
            else:
                messages.append({"role": msg["role"], "content": msg["content"]})
        
        req = {
            "model": openai_request.get("model", "claude-3-opus-20240229"),
            "messages": messages,
            "max_tokens": openai_request.get("max_tokens", 1024)
        }
        if system: req["system"] = system
        return req

    @staticmethod
    def from_provider_response(resp: Dict[str, Any]) -> OpenAIChatCompletionResponse:
        content = resp.get("content", [{}])[0].get("text", "")
        usage = resp.get("usage", {})
        return {
            "id": resp.get("id"),
            "choices": [{
                "finish_reason": "stop",
                "index": 0,
                "message": {"role": "assistant", "content": content}
            }],
            "usage": {
                "prompt_tokens": usage.get("input_tokens", 0),
                "completion_tokens": usage.get("output_tokens", 0),
                "total_tokens": usage.get("input_tokens", 0) + usage.get("output_tokens", 0)
            }
        }
