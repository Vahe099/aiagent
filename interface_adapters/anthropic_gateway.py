import base64
import mimetypes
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

    def _encode_image(self, image_path: str) -> tuple:
        mime_type, _ = mimetypes.guess_type(image_path)
        if mime_type is None:
            mime_type = "image/jpeg"
        with open(image_path, "rb") as f:
            data = base64.b64encode(f.read()).decode("utf-8")
        return mime_type, data

    def complete(self, messages: List[Message], config: AgentConfig) -> str:
        system_content = ""
        conversation: List[dict] = []

        for msg in messages:
            if msg.role == MessageRole.SYSTEM:
                system_content = msg.content
            else:
                if msg.image_path:
                    mime_type, data = self._encode_image(msg.image_path)
                    content = [
                        {"type": "image", "source": {"type": "base64", "media_type": mime_type, "data": data}},
                        {"type": "text", "text": msg.content},
                    ]
                else:
                    content = msg.content
                conversation.append({"role": msg.role.value, "content": content})

        kwargs = dict(
            model=self._model,
            max_tokens=config.max_tokens,
            messages=conversation,
        )
        if system_content:
            kwargs["system"] = system_content

        response = self._client.messages.create(**kwargs)
        return response.content[0].text
