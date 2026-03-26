import base64
import mimetypes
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

    def _encode_image(self, image_path: str) -> tuple:
        mime_type, _ = mimetypes.guess_type(image_path)
        if mime_type is None:
            mime_type = "image/jpeg"
        with open(image_path, "rb") as f:
            data = base64.b64encode(f.read()).decode("utf-8")
        return mime_type, data

    def complete(self, messages: List[Message], config: AgentConfig) -> str:
        payload = []
        for msg in messages:
            if msg.image_path:
                mime_type, data = self._encode_image(msg.image_path)
                content = [
                    {"type": "text", "text": msg.content},
                    {"type": "image_url", "image_url": {"url": f"data:{mime_type};base64,{data}"}},
                ]
            else:
                content = msg.content
            payload.append({"role": msg.role.value, "content": content})

        response = self._client.chat.completions.create(
            model=self._model,
            messages=payload,
            max_tokens=config.max_tokens,
            temperature=config.temperature,
        )
        return response.choices[0].message.content
