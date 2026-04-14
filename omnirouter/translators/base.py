from typing import TypedDict, List, Dict, Optional, Union, Any

class OpenAIMessage(TypedDict):
    role: str
    content: str

class OpenAIChatCompletionRequest(TypedDict, total=False):
    messages: List[OpenAIMessage]
    model: str
    temperature: Optional[float]
    top_p: Optional[float]
    max_tokens: Optional[int]
    stream: Optional[bool]

class OpenAIUsage(TypedDict):
    prompt_tokens: int
    completion_tokens: int
    total_tokens: int

class OpenAIResponseChoiceMessage(TypedDict):
    role: str
    content: Optional[str]

class OpenAIResponseChoice(TypedDict):
    finish_reason: str
    index: int
    message: OpenAIResponseChoiceMessage

class OpenAIChatCompletionResponse(TypedDict, total=False):
    id: str
    choices: List[OpenAIResponseChoice]
    created: int
    model: str
    object: str
    usage: OpenAIUsage

class BaseTranslator:
    @staticmethod
    def to_provider_request(openai_request: OpenAIChatCompletionRequest) -> Dict[str, Any]:
        raise NotImplementedError()

    @staticmethod
    def from_provider_response(provider_response: Dict[str, Any]) -> OpenAIChatCompletionResponse:
        raise NotImplementedError()
