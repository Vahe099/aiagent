from typing import List

from entities.agent_config import AgentConfig
from entities.message import Message
from use_cases.ports import LLMGateway


class OpenAIGateway(LLMGateway):
    def __init__(self, api_key: str, model: str) -> None:
        import openai
        self._client = openai.OpenAI(api_key=api_key)
        self._model = model

    @property
    def provider_name(self) -> str:
        return "openai"

    @property
    def model_name(self) -> str:
        return self._model

    def complete(self, messages: List[Message], config: AgentConfig) -> str:
        payload = [{"role": msg.role.value, "content": msg.content} for msg in messages]
        response = self._client.chat.completions.create(
            model=self._model,
            messages=payload,
            max_tokens=config.max_tokens,
            temperature=config.temperature,
        )
        return response.choices[0].message.content
