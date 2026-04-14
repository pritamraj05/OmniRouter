from .base import BaseTranslator, OpenAIChatCompletionRequest, OpenAIChatCompletionResponse
from typing import Dict, Any, List

class GeminiTranslator(BaseTranslator):
    @staticmethod
    def to_provider_request(openai_request: OpenAIChatCompletionRequest) -> Dict[str, Any]:
        gemini_contents = []
        system_instruction = None

        for msg in openai_request.get("messages", []):
            role = msg["role"]
            content = msg["content"]
            if role == "system":
                system_instruction = content
            elif role == "user":
                gemini_contents.append({"role": "user", "parts": [{"text": content}]})
            elif role == "assistant":
                gemini_contents.append({"role": "model", "parts": [{"text": content}]})

        req = {"contents": gemini_contents}
        gen_config = {}
        if "temperature" in openai_request: gen_config["temperature"] = openai_request["temperature"]
        if "max_tokens" in openai_request: gen_config["maxOutputTokens"] = openai_request["max_tokens"]
        
        if gen_config: req["generationConfig"] = gen_config
        if system_instruction: req["system_instruction"] = {"parts": [{"text": system_instruction}]}
        
        return req

    @staticmethod
    def from_provider_response(resp: Dict[str, Any]) -> OpenAIChatCompletionResponse:
        candidates = resp.get("candidates", [])
        text = ""
        if candidates:
            text = candidates[0].get("content", {}).get("parts", [{}])[0].get("text", "")
        
        usage = resp.get("usageMetadata", {})
        
        return {
            "id": "gemini-res",
            "choices": [{
                "finish_reason": "stop",
                "index": 0,
                "message": {"role": "assistant", "content": text}
            }],
            "usage": {
                "prompt_tokens": usage.get("promptTokenCount", 0),
                "completion_tokens": usage.get("candidatesTokenCount", 0),
                "total_tokens": usage.get("totalTokenCount", 0)
            }
        }
