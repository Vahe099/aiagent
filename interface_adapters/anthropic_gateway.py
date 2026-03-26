from typing import List

from entities.agent_config import AgentConfig
from entities.message import Message, MessageRole
from use_cases.ports import LLMGateway


class AnthropicGateway(LLMGateway):
    def __init__(self, api_key: str, model: str) -> None:
        import anthropic
        self._client = anthropic.Anthropic(api_key=api_key)
        self._model = model

    @property
    def provider_name(self) -> str:
        return "anthropic"

    @property
    def model_name(self) -> str:
        return self._model

    def complete(self, messages: List[Message], config: AgentConfig) -> str:
        system_content = ""
        conversation: List[dict] = []

        for msg in messages:
            if msg.role == MessageRole.SYSTEM:
                system_content = msg.content
            else:
                conversation.append({"role": msg.role.value, "content": msg.content})

        kwargs = dict(
            model=self._model,
            max_tokens=config.max_tokens,
            messages=conversation,
        )
        if system_content:
            kwargs["system"] = system_content

        response = self._client.messages.create(**kwargs)
        return response.content[0].text
