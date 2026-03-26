from abc import ABC, abstractmethod
from typing import List

from entities.agent_config import AgentConfig
from entities.message import Message


class LLMGateway(ABC):
    @abstractmethod
    def complete(self, messages: List[Message], config: AgentConfig) -> str:
        ...

    @property
    @abstractmethod
    def provider_name(self) -> str:
        ...

    @property
    @abstractmethod
    def model_name(self) -> str:
        ...


class ConfigLoader(ABC):
    @abstractmethod
    def load_agent_config(self) -> AgentConfig:
        ...


class PromptsLoader(ABC):
    @abstractmethod
    def load_prompts(self) -> List[str]:
        ...
